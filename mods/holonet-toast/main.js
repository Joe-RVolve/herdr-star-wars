// Holonet toasts: a clone of Power Tools' toast-names (itself a clone of Herdr's toast), so Hide Names
// still works. Added: an agent's "finished" and "needs you" toasts speak in its Hangar character's
// voice with its sprite, and when Herdr is in the background the same words go to a macOS banner
// (terminal-notifier, else osascript) or notify-send on Linux.
// How notifications look. Anything can post one with notify({ title, body,
// level, icon, action }); replace this mod to restyle them all. Click to
// run its action (e.g. go to the agent) and dismiss it.
//
// A clone of Herdr's `toast` (version 0.1.18), chosen by the layout's root `"toast"`. Changes, each
// marked "names:": while shared `names.hidden` is on, the title and body are drawn with made-up
// names (names.js), and a machine's login command is drawn with a made-up machine while Copy copies
// the real one; and a tooltip holds a text too long for the card, since Herdr gives a toast mod
// not its own the fixed 340x72 card, where a body shows its first line only.

import { View, div, image } from "gpui-kit";
import { v_flex, h_flex } from "gpui-base";
import { props, closeOverlay, run, theme, shared, spaces, machines, panes, terminals, agents, home, exec, window, appHome, checking, hc, playSound } from "herdr";
import { asksYou } from "./attention.js";
import { heroOf as castOf } from "./casting.js";
// names: made-up names while shared `names.hidden` is on.
import * as alias from "./alias.js";
import * as names from "./names.js";

// Herdr's own agent toasts read "<program> finished" or "<program> needs you".
const AGENT_TOAST = /^(.+) (finished|needs you)$/;
const POSE = { finished: "done", "needs you": "blocked" };
const LINES = {
  knight: { done: (n) => `${n}: mission complete. The Force was with us`, blocked: (n) => `${n} senses a disturbance and needs you` },
  sith: { done: (n) => `${n}: all proceeds according to my design`, blocked: (n) => `${n} demands your attention` },
  pilot: { done: (n) => `${n} is back on the deck, run complete`, blocked: (n) => `${n}: requesting clearance to proceed` },
  smuggler: { done: (n) => `${n} made the run, in record time`, blocked: (n) => `${n} won't fly further without your call` },
  hunter: { done: (n) => `${n} has delivered the bounty`, blocked: (n) => `${n} awaits your terms` },
  trooper: { done: (n) => `${n}: sector secured`, blocked: (n) => `${n}: halt! Orders needed` },
  wookiee: { done: (n) => `${n} roars in triumph`, blocked: (n) => `${n} growls for your help` },
  protocol: { done: (n) => `${n}: we're finished! How wonderful`, blocked: (n) => `${n}: oh dear, I need your assistance` },
  astromech: { done: (n) => `${n} whistles happily: task done`, blocked: (n) => `${n} beeps urgently for you` },
  darklord: { done: (n) => `${n}: the task is complete. Impressive. Most impressive`, blocked: (n) => `${n} finds your lack of answers disturbing` },
  emperor: { done: (n) => `${n}: everything has gone as I foresaw`, blocked: (n) => `${n} summons you` },
  princess: { done: (n) => `${n}: the plans are delivered`, blocked: (n) => `${n}: help me, you're my only hope` },
  ewok: { done: (n) => `${n} dances a victory dance`, blocked: (n) => `${n} chatters for your help` },
  balldroid: { done: (n) => `${n} rolls a happy circle: done`, blocked: (n) => `${n} bleeps and waits for you` },
  powerdroid: { done: (n) => `${n}: gonk. Fully charged, task done`, blocked: (n) => `${n}: gonk? Needs your input` },
  yoda: { done: (n) => `Finished, the task is. Pleased, ${n} is`, blocked: (n) => `Your help, ${n} needs. Hmm` },
  mandalorian: { done: (n) => `${n}: the job is done. This is the way`, blocked: (n) => `${n} waits for your word` },
  gungan: { done: (n) => `${n}: wesa done! Bombad`, blocked: (n) => `${n}: meesa need yousa help` },
};

const toastTerminal = (p) => (AGENT_TOAST.test(p.title ?? "") && p.action?.name === "agent.focus" ? p.action.args?.terminal : null);

// asks: a "finished" agent whose last reply is a question for you (attention.js) gets the
// "needs you" pose and words, and its own alarm.
// The Grand Master speaks in his own order, and never the same way twice in a row.
const YODA = {
  done: [
    (n) => `Done, this task is. Rest now, ${n} may`,
    (n) => `Finished, ${n} has. Good work, this is`,
    (n) => `Complete, the mission is. Proud, ${n} is`,
    (n) => `Hmm. Done already? Quick, ${n} was`,
    (n) => `Built, the ship is. Fly now, it will`,
  ],
  blocked: [
    (n) => `Your OK, ${n} needs. Wait, it will`,
    (n) => `Stuck, ${n} is. Help, you must`,
    (n) => `Permission, ${n} seeks. Hmm`,
    (n) => `Blocked, the path is. Open it, only you can`,
  ],
  ask: [
    (n) => `A question, ${n} has. Answer, you must`,
    (n) => `Choose, you must. Waiting, ${n} is`,
    (n) => `Hmm. Your answer, ${n} seeks`,
    (n) => `Decide, a Jedi must. Waiting on you, ${n} is`,
    (n) => `Patient, ${n} is. But forever? No`,
  ],
};
// One pick per toast: the same toast keeps its line through every redraw.
function pick(lines, seed) {
  let h = 0;
  for (const c of String(seed)) h = (h * 31 + c.charCodeAt(0)) >>> 0;
  return lines[h % lines.length];
}

function heroToast(p, asks) {
  const event = AGENT_TOAST.exec(p.title ?? "");
  const terminal = toastTerminal(p);
  const who = event && terminal ? castOf(terminal, shared) : null;
  if (!who) return null;
  const question = asks && event[2] === "finished";
  const pose = question ? "blocked" : POSE[event[2]];
  const what = question ? `${event[1]} has a question for you` : event[1];
  return {
    title: (who.hero === "yoda" ? pick(YODA[question ? "ask" : pose], `${p.overlay ?? ""}${terminal}${p.title}`)(who.name) : null)
      ?? LINES[who.hero]?.[pose]?.(who.name) ?? `${who.name}: ${question ? "asks you" : event[2]}`,
    body: p.body ? `${what} · ${p.body}` : what,
    icon: `mods/hangar/sprites/${who.sprite}-${pose}.svg`,
    banner: `mods/hangar/banners/${who.sprite}-${pose}.png`,
  };
}

// Title and body go in as arguments, never into the script text, so quotes in them stay inert.
const OSASCRIPT = ["-e", "on run argv", "-e", "display notification (item 2 of argv) with title (item 1 of argv)", "-e", "end run"];
const fail = (tool) => (r) => { if (r.code !== 0) console.error(`System notification failed (${tool} ${r.code}): ${r.stderr}`); };

function postToSystem(platform, title, body, picture) {
  if (platform === "macos") {
    const img = picture ? ["-contentImage", `${appHome()}/${picture}`] : [];
    exec("terminal-notifier", ["-title", title, "-message", body || " ", "-activate", "dev.herdr.app", ...img]).then(
      fail("terminal-notifier"),
      () => exec("osascript", [...OSASCRIPT, title, body || " "]).then(fail("osascript"), (e) => console.error(String(e))),
    );
  } else if (platform === "linux") {
    const icon = picture ? ["-i", `${appHome()}/${picture}`] : [];
    exec("notify-send", ["-a", "Herdr", ...icon, title, body]).then(fail("notify-send"), (e) => console.error(String(e)));
  }
}

const DOT = { error: "blocked", warning: "working", success: "done", info: "accent" };

export default class Toast extends View {
  // init, not render: from another macOS Space the window may not draw, so render may not run.
  init(_props, cx) {
    if (checking()) return;
    const raw = props() ?? {};
    const terminal = toastTerminal(raw);
    if (!terminal || !/ finished$/.test(raw.title ?? "")) return this.banner(false);
    // A finished agent may have finished on a question: read its screen before speaking.
    cx.spawn(async (task) => {
      let asks = false;
      try { const r = await hc(["read", terminal]); asks = r.code === 0 && asksYou(r.stdout); } catch {}
      this.asks = asks;
      this.banner(asks);
      // Herdr already plays the "done" jump; the saber follows it, so a question sounds different.
      if (asks) { await task.sleep(1100); playSound("mods/hangar/sounds/ask-saber.mp3"); }
      task.notify();
    });
  }

  banner(asks) {
    const w = window();
    if (!w || w.active) return;
    const raw = props() ?? {};
    const hero = heroToast(raw, asks);
    // Names stay hidden on the system banner too while Hide Names is on.
    if (shared("names.hidden") === true && !hero) return;
    const p = { ...raw, ...hero };
    postToSystem(w.platform, p.title ?? "Herdr", p.body ?? "", hero?.banner);
  }

  render(cx) {
    const t = theme();
    const raw = props() ?? {};
    const hero = heroToast(raw, this.asks);
    const p = { ...raw, ...hero };
    const login = /^([a-z0-9][a-z0-9_.-]{0,31}) needs login; run hc machine login \1$/.exec(p.body ?? "");
    const command = login ? `hc machine login ${login[1]}` : null;
    // names: what is drawn; the action and the copied command stay real.
    const hidden = shared("names.hidden") === true;
    const say = hidden
      ? names.shown(p, { spaces: spaces(), machines: machines(), panes: panes(), terminals: terminals(), agents: agents(), home: home() })
      : { title: p.title ?? "", body: p.body ?? "" };
    const machine = login && hidden ? alias.machine(login[1]) : login?.[1];
    const drawn = login ? `hc machine login ${machine}` : null;
    // names: the card cuts a long text, so a hover shows all of it.
    const long = (s) => s.includes("\n") || s.length > 40;
    const cut = !p.fitHeight && !login && (long(say.title) || long(say.body));
    const text = (value) => p.fitHeight
      ? div().child(value)
      : div().truncate().child(typeof value === "string" ? value.split("\n", 1)[0] : value);
    return h_flex()
      .id("toast")
      .when(p.fitHeight, (el) => el.w_full().min_h(70).flex_none().py(12))
      .when(!p.fitHeight, (el) => el.size_full())
      .when(cut, (el) => el.tooltip([say.title, say.body].filter(Boolean).join("\n")))
      .px(18)
      .gap(12)
      .items_center()
      .bg(t.popover)
      .cursor_pointer()
      .hover((s) => s.bg(t.hover))
      .on_click(() => {
        if (p.action?.name) run(p.action.name, p.action.args ?? {});
        closeOverlay(p.overlay);
      })
      .child(p.icon ? image(p.icon).w(hero ? 28 : 18).h(hero ? 28 : 18).flex_none() : div().size(8).rounded(4).flex_none().bg(t[DOT[p.level] ?? "accent"]))
      .child(
        v_flex()
          .flex_1()
          .overflow_hidden()
          .child(text(login ? `${machine} needs a login: run` : say.title).font_semibold().text_size(13).text_color(t.foreground))
          .when(!login && Boolean(say.body), (el) => el.child(text(say.body).text_size(12).text_color(t.muted)))
          .when(Boolean(login), (el) => el.child(h_flex().gap(8).items_center()
            .child(div().flex_1().min_w(0).truncate().tooltip(drawn).text_size(12).text_color(t.muted).child(drawn))
            .child(div().id("toast-login-copy").flex_none().px(6).py(3).rounded(4).bg(t.raised)
              .text_size(12).text_color(t.foreground).cursor_pointer().hover(s => s.bg(t.hover))
              .on_click((_e, cx) => { cx.stop_propagation(); cx.write_to_clipboard(command); this.copied = true; cx.notify(); })
              .child(this.copied ? "Copied" : "Copy")))),
      );
  }
}
