// The Hangar Bay: a strip above the terminals where every agent builds its own starfighter.
// The ship grows with the time the agent has spent working (frame, hull, wings, engines, paint)
// and lifts off when the agent is done. An agent that needs you puts down its tools and waves.
// Idle agents doze or tinker. Click a bay to go to that agent.
// Characters come from the sidebar hangar's casting (shared "hangar.cast"), so they match.

import { View, div, image } from "gpui-kit";
import { v_flex, h_flex } from "gpui-base";
import { agents, shared, run, theme } from "herdr";
import { heroOf, moodOf } from "./casting.js";
import { summaryOf, needCount, sortByAttention, groupOfAgent } from "./attention.js";
import { track, workedFor, stageOf, progressOf, poseOf, clock, shipNameOf } from "./bay.js";

const SPRITE = 36;
const WORK_PERIOD = 700;
const HELP_PERIOD = 600;
const IDLE_PERIOD = 1800;
const FLASH_PERIOD = 900;
const SWAP_LOW = -6;
const SWAP_HIGH = 7;
const INK = "#e8eaf0";
const DIM = "#9aa0b0";
const ALERT = "#ff5a4a";
const STATUS_COLOR = { working: "#6ab8ff", blocked: ALERT, done: "#7ad08a", idle: "#8a8f9a" };
const HERO_OF_SPRITE = (s) => s.replace(/-rare$/, "");

const charPath = (key) => `mods/hangar/sprites/${key}.svg`;
const shipPath = (hero, stage) => `mods/hangar-bay/ships/v2/${hero}-${stage}.svg`;

function frames(keys, period) {
  if (keys.length === 1) return image(charPath(keys[0])).w(SPRITE).h(SPRITE);
  return div().relative().w(SPRITE).h(SPRITE)
    .child(image(charPath(keys[0])).w(SPRITE).h(SPRITE)
      .loop("opacity", { from: SWAP_HIGH, to: SWAP_LOW, period, easing: "linear" }))
    .child(image(charPath(keys[1])).absolute().top(0).left(0).w(SPRITE).h(SPRITE)
      .loop("opacity", { from: SWAP_LOW, to: SWAP_HIGH, period, easing: "linear" }));
}

export default class HangarBay extends View {
  init(_props, cx) {
    this.records = {};
    // Ships grow with time, so look again every 20 seconds.
    cx.timer.every(20000, (cx) => cx.notify());
  }

  render(cx) {
    const t = theme();
    const list = agents();
    const now = Date.now();
    const seen = {};
    for (const a of list) seen[a.address] = track(this.records[a.address], a, now);
    this.records = seen;

    // Who needs you first (a permission prompt or a question), then finished, then busy ones.
    const asks = shared("attention.asks") ?? {};
    const stops = shared("attention.stops") ?? {};
    const shown = sortByAttention(list, asks);
    const big = list.length <= 6;
    const shipW = big ? 120 : 80;
    const shipH = big ? 60 : 40;
    const bayW = shipW + 46;
    const sceneH = shipH + 8;
    const waiting = needCount(list, asks);

    const bay = (a) => {
      const who = heroOf(a.address, shared);
      const worked = workedFor(seen[a.address], now);
      const stage = stageOf(a.status, worked);
      const hero = who ? HERO_OF_SPRITE(who.sprite) : "astromech";
      const needs = groupOfAgent(a, asks) === "needs";
      const asking = needs && a.status !== "blocked";
      const pose = needs ? "blocked" : a.status;
      const period = a.status === "working" ? WORK_PERIOD : needs ? HELP_PERIOD : IDLE_PERIOD;
      const name = who?.name ?? a.tab_name ?? "Agent";
      const label = asking ? "Asks you" : a.status === "blocked" ? "Needs OK" : a.status === "done" ? "Ready to launch" :
        a.status === "idle" ? "Standing by" : `Stage ${stage + 1}/5`;
      const tip = [`${name} · ${asking ? "has a question for you" : a.status === "blocked" ? "waiting for your OK" : moodOf(a.status, worked)}`,
        `Building a ${shipNameOf(hero)} · worked ${clock(worked)}`,
        stops[a.address] ? `Stopped for permission ${stops[a.address]}× this session` : null,
        [a.space_name, a.tab_name].filter(Boolean).join(" · ")].filter(Boolean).join("\n");
      const color = STATUS_COLOR[pose] ?? DIM;
      const scene = div().relative().w(bayW).h(sceneH).flex_none()
        .child(image(shipPath(hero, stage)).absolute().left(bayW - shipW).top(a.status === "done" ? 0 : sceneH - shipH)
          .w(shipW).h(shipH))
        .child(div().absolute().left(2).top(sceneH - SPRITE).child(who ? frames(poseOf(who.sprite, pose), period) : div()))
        .when(needs, (el) => el.child(
          div().absolute().left(24).top(Math.max(0, sceneH - SPRITE - 18)).w(16).h(16).rounded(8).bg(ALERT)
            .flex().items_center().justify_center().text_size(11).font_semibold().text_color("#ffffff").child("?")
            .loop("opacity", { from: 0.25, to: 1, period: FLASH_PERIOD })));
      return v_flex()
        .id(`bay-${a.address}`)
        .w(bayW).flex_none().gap(2).p(4).rounded(6)
        .when(a.focused, (el) => el.bg("#ffffff1a"))
        .when(needs, (el) => el.border_1().border_color(ALERT))
        .hover((s) => s.bg("#ffffff14"))
        .cursor_pointer()
        .tooltip(tip)
        .on_click(() => run("agent.focus", { terminal: a.address }))
        .child(scene)
        .child(h_flex().gap(4).items_center()
          .child(div().flex_1().min_w(0).truncate().text_size(10.5).font_semibold().text_color(INK).child(name))
          .child(div().flex_none().text_size(10).text_color(needs ? ALERT : DIM).child(label)))
        .child(h_flex().gap(4).items_center()
          .child(div().flex_1().h(4).rounded(2).bg("#ffffff22")
            .child(div().h(4).rounded(2).bg(color).w(Math.max(2, Math.round((bayW - 44) * progressOf(a.status, worked))))))
          .child(div().flex_none().w(36).text_size(9.5).text_color(DIM).child(clock(worked))));
    };

    const summary = summaryOf(list, asks);
    const title = summary ? `HANGAR BAY · ${summary}` : "HANGAR BAY";
    return v_flex().size_full().px(12).pt(4).gap(2).overflow_hidden()
      .child(div().flex_none().text_size(10).font_semibold().text_color(waiting ? ALERT : DIM).child(title))
      .when(list.length > 0, (el) => el.child(h_flex().gap(6).items_end().children(shown.map(bay))))
      .when(list.length === 0, (el) => el.child(div().text_size(11).text_color(DIM)
        .child("Bay empty. Start an agent and it gets a ship to build.")));
  }
}
