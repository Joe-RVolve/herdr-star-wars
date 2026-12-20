// Pure rules for the hangar bay: how far along each agent's starfighter is.
// Herdr says what state an agent is in and since when, not how close its task is to done,
// so the ship tracks time spent working: the clock stops while it waits on you.

const MINUTE = 60 * 1000;
export const FULL_BUILD = 45 * MINUTE;
// Minutes worked before each build stage: frame, hull, wings, engines + cockpit, paint.
const STAGE_AFTER = [0, 3, 8, 15, 30];
export const LAUNCHED = 5;

export function stageOf(status, worked) {
  if (status === "done") return LAUNCHED;
  let stage = 0;
  STAGE_AFTER.forEach((after, i) => { if (worked >= after * MINUTE) stage = i; });
  return stage;
}

export const progressOf = (status, worked) => (status === "done" ? 1 : Math.min(1, worked / FULL_BUILD));

// One record per agent: { status, worked, runStart }. A new job (working after done or idle) starts over.
export function track(prev, agent, now) {
  const since = agent.since ?? now;
  const status = agent.status;
  if (!prev) return { status, worked: 0, runStart: status === "working" ? since : null };
  let { worked, runStart } = prev;
  if (status === "working" && prev.status !== "working") {
    if (prev.status !== "blocked") worked = 0;
    runStart = since;
  } else if (status !== "working" && prev.status === "working" && runStart != null) {
    worked += Math.max(0, since - runStart);
    runStart = null;
  }
  return { status, worked, runStart };
}

export const workedFor = (rec, now) => rec.worked + (rec.runStart != null ? Math.max(0, now - rec.runStart) : 0);

export function poseOf(sprite, status) {
  if (status === "working") return [`${sprite}-fix`, `${sprite}-fix-2`];
  if (status === "blocked") return [`${sprite}-help`, `${sprite}-help-2`];
  if (status === "idle") return [`${sprite}-idle`, `${sprite}-idle-2`];
  return [`${sprite}-${status === "done" ? "done" : "idle"}`];
}

export function clock(ms) {
  const m = Math.floor(ms / MINUTE);
  if (m < 1) return "<1m";
  if (m < 60) return `${m}m`;
  return `${Math.floor(m / 60)}h ${String(m % 60).padStart(2, "0")}m`;
}

// Which ship each character builds. Keep in step with SHIP_OF in tools/ships.py.
const SHIP_NAME = { fighter: "Light fighter", xwing: "X-wing", tie: "TIE fighter", destroyer: "Star Destroyer", deathstar: "Death Star" };
export const SHIP_OF = {
  knight: "xwing", pilot: "xwing", princess: "xwing", astromech: "xwing", balldroid: "xwing",
  trooper: "tie", sith: "tie", darklord: "destroyer", emperor: "deathstar",
  smuggler: "fighter", hunter: "fighter", wookiee: "fighter", ewok: "fighter", protocol: "fighter", powerdroid: "fighter",
  yoda: "xwing", mandalorian: "fighter", gungan: "fighter",
};
export const shipNameOf = (hero) => SHIP_NAME[SHIP_OF[hero] ?? "fighter"];
