// The Hangar: every agent as an animated pixel character. Click one to go to it.
// Sits in the sidebar above Power Tools' own lists, which keep doing their jobs.
// It sizes its own block to fit, puts the number of agents waiting on the Dock icon,
// and the casting it keeps (shared "hangar.cast") is what holonet-toast speaks with.

import { View, div, image } from "gpui-kit";
import { v_flex, h_flex } from "gpui-base";
import { agents, terminals, settings, theme, shared, setShared, run, layout, setBadge, checking, appHome, readTextFile, writeTextFile, hc } from "herdr";
import { asksYou, summaryOf, needCount, sortByAttention, groupOfAgent, countStops } from "./attention.js";
import { castFor, heroOf, moodOf } from "./casting.js";

const BLOCK_ID = "hangar";
// Herdr draws one picture per layout node, so the hangar swaps it with the appearance:
// the desert planet by day, hyperspace by night. It edits the layout file's image path only.
const LAYOUT = "star-wars";
const BACKDROP = { day: "backgrounds/star-wars/day-town.png", night: "backgrounds/star-wars/night.png" };
const SPRITE_SIZE = 36;
const TILE_W = 44;
const TILE_H = 48;
const HEADER = 26;
const PAD = 16;
const EMPTY_H = 24;
const STEP_PERIOD = 800;
const IDLE_PERIOD = 1800;
// Loops only ease; swinging far past 0..1 makes the opacity cross over in about one frame: a crisp swap.
const SWAP_LOW = -6;
const SWAP_HIGH = 7;

function find(node, id) {
  if (node?.id === id) return node;
  for (const child of node?.children ?? []) {
    const found = find(child, id);
    if (found) return found;
  }
  return null;
}

const path = (key) => `mods/hangar/sprites/${key}.svg`;

function twoFrames(first, second, period) {
  return div().relative().w(SPRITE_SIZE).h(SPRITE_SIZE).flex_none()
    .child(image(path(first)).w(SPRITE_SIZE).h(SPRITE_SIZE)
      .loop("opacity", { from: SWAP_HIGH, to: SWAP_LOW, period, easing: "linear" }))
    .child(image(path(second)).absolute().top(0).left(0).w(SPRITE_SIZE).h(SPRITE_SIZE)
      .loop("opacity", { from: SWAP_LOW, to: SWAP_HIGH, period, easing: "linear" }));
}

function sprite(base, status) {
  if (status === "working") return twoFrames(`${base}-work`, `${base}-work-2`, STEP_PERIOD);
  if (status === "idle") return twoFrames(`${base}-idle`, `${base}-idle-2`, IDLE_PERIOD);
  const key = status === "blocked" || status === "done" ? `${base}-${status}` : base;
  return image(path(key)).w(SPRITE_SIZE).h(SPRITE_SIZE).flex_none();
}

export default class Hangar extends View {
  init(_props, cx) {
    // Moods move on with time (in hyperspace after 10 minutes), so look again now and then.
    cx.timer.every(30000, (cx) => cx.notify());
    // attention: which finished agents end on a question (read from their screens), and how
    // often each stopped for a permission prompt. Shared so the bay and toasts agree.
    this.screens = {};
    this.queue = [];
    this.stops = { stops: {}, last: {} };
  }

  // Read the screen of each done or idle agent once per change of state; working ones ask nothing.
  readScreens(list, cx) {
    if (checking()) return;
    let changed = false;
    const live = new Set(list.map((a) => a.address));
    for (const addr of Object.keys(this.screens)) if (!live.has(addr)) { delete this.screens[addr]; changed = true; }
    for (const a of list) {
      const key = `${a.status === "idle" ? "done" : a.status}:${a.since ?? ""}`;
      if (a.status !== "done" && a.status !== "idle") {
        if (this.screens[a.address]?.asks) changed = true;
        this.screens[a.address] = { key, asks: false };
      } else if (this.screens[a.address]?.key !== key && this.screens[a.address]?.want !== key) {
        this.screens[a.address] = { key: null, asks: this.screens[a.address]?.asks ?? false, want: key };
        this.queue.push(a.address);
      }
    }
    if (changed) this.publish();
    if (this.queue.length && !this.reading) {
      this.reading = true;
      cx.spawn(async (task) => {
        try {
          while (this.queue.length) {
            const addr = this.queue.shift();
            if (this.screens[addr]) this.screens[addr].queued = this.screens[addr].want;
            let asks = false;
            try { const r = await hc(["read", addr]); asks = r.code === 0 && asksYou(r.stdout); } catch {}
            const rec = this.screens[addr];
            if (rec && rec.want) this.screens[addr] = rec.queued === rec.want ? { key: rec.want, asks } : { ...rec, asks };
            this.publish();
            task.notify();
          }
        } finally {
          this.reading = false;
          task.notify();
        }
      });
    }
  }

  publish() {
    const asks = Object.fromEntries(Object.entries(this.screens).filter(([, r]) => r.asks).map(([k]) => [k, true]));
    if (JSON.stringify(asks) !== JSON.stringify(shared("attention.asks") ?? {})) setShared("attention.asks", asks);
  }

  showWaiting(n) {
    if (checking()) return;
    const badge = n > 0 ? String(n) : null;
    if (badge === this.badge) return;
    this.badge = badge;
    setBadge(badge);
  }

  async close() {
    if (this.badge) setBadge(null);
  }

  // Grow or shrink the block to fit the tiles, after this render ends, and only when it differs.
  fit(want, cx) {
    if (checking() || this.resizing) return;
    const node = find(layout(), BLOCK_ID);
    if (!node || node.size?.px === want) return;
    this.resizing = true;
    cx.spawn(async (task) => {
      try {
        await task.sleep(0);
        const now = find(layout(), BLOCK_ID);
        if (now && now.size?.px !== want) run("layout.resize", { id: BLOCK_ID, px: want });
      } finally {
        this.resizing = false;
      }
    });
  }

  syncBackdrop(cx) {
    if (checking() || this.backdropPending || shared("layout") !== LAYOUT) return;
    const want = settings().dark ? BACKDROP.night : BACKDROP.day;
    const shown = find(layout(), "main")?.background?.image;
    // No image of ours shown: someone changed the backdrop on purpose; leave it.
    if (shown === want || !Object.values(BACKDROP).includes(shown)) return;
    this.backdropPending = true;
    cx.spawn(async () => {
      try {
        const path = `${appHome()}/layouts/${LAYOUT}.json`;
        const text = await readTextFile(path);
        if (text && text.includes(JSON.stringify(shown))) {
          await writeTextFile(path, text.replace(JSON.stringify(shown), JSON.stringify(want)), text);
        }
      } catch (e) {
        console.warn(`hangar: could not swap the backdrop: ${e}`);
      } finally {
        this.backdropPending = false;
      }
    });
  }

  render(cx) {
    const t = theme();
    const list = agents();
    this.syncBackdrop(cx);
    castFor(list, terminals(), settings().dark === true, shared, setShared);
    this.readScreens(list, cx);
    const asks = shared("attention.asks") ?? {};
    if (!checking()) {
      const next = countStops(this.stops.stops, this.stops.last, list);
      if (JSON.stringify(next.stops) !== JSON.stringify(this.stops.stops)) setShared("attention.stops", next.stops);
      this.stops = next;
    }
    this.showWaiting(needCount(list, asks));
    const shown = sortByAttention(list, asks);
    // An agent that asks you looks like one that needs you.
    const look = (a) => (groupOfAgent(a, asks) === "needs" ? "blocked" : a.status);

    const width = find(layout(), "sidebar")?.size?.px ?? 268;
    const narrow = width < 160;
    const perRow = Math.max(1, Math.floor((width - PAD * 2) / TILE_W));
    const rows = Math.ceil(list.length / perRow);
    this.fit(narrow ? 0 : HEADER + (rows ? rows * TILE_H : EMPTY_H) + PAD, cx);
    if (narrow) return div();

    const now = Date.now();
    const summary = summaryOf(list, asks);

    const tile = (a) => {
      const who = heroOf(a.address, shared);
      const mood = asks[a.address] ? "has a question for you" : moodOf(a.status, a.since ? now - a.since : 0);
      const tip = [who ? `${who.name} · ${mood}` : mood, [a.space_name, a.tab_name].filter(Boolean).join(" · ")]
        .filter(Boolean).join("\n");
      return v_flex()
        .id(`hangar-${a.address}`)
        .w(TILE_W).h(TILE_H)
        .items_center().justify_center().gap(3)
        .rounded(6)
        .when(a.focused, (el) => el.bg(t.selected))
        .hover((s) => s.bg(t.hover))
        .cursor_pointer()
        .tooltip(tip)
        .on_click(() => run("agent.focus", { terminal: a.address }))
        .child(who ? sprite(who.sprite, look(a)) : div().size(SPRITE_SIZE))
        .child(div().w(18).h(3).rounded(2).bg(t[look(a)] ?? t.dim));
    };

    return v_flex()
      .size_full()
      .px(PAD)
      .child(h_flex().h(HEADER).flex_none().gap(8).items_center()
        .child(div().flex_none().text_size(10.5).font_semibold().text_color(t.dim).child("HANGAR"))
        .child(div().flex_1().min_w(0).truncate().text_size(11).text_color(
          needCount(list, asks) > 0 ? t.blocked : t.muted)
          .child(summary || "All quiet in the hangar")))
      .when(list.length > 0, (el) => el.child(h_flex().flex_wrap().children(shown.map(tile))))
      .when(list.length === 0, (el) => el.child(div().h(EMPTY_H).text_size(11).text_color(t.dim)
        .child("No ships launched yet")));
  }
}
