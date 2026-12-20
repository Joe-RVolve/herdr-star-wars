import { test } from "node:test";
import assert from "node:assert/strict";
import { stageOf, progressOf, track, poseOf, workedFor, clock, shipNameOf, SHIP_OF } from "../mods/hangar-bay/bay.js";
import { ROSTER } from "../mods/hangar/casting.js";
import { readFileSync } from "node:fs";

const MIN = 60 * 1000;

test("the ship grows with time worked and launches when done", () => {
  assert.equal(stageOf("working", 0), 0);
  assert.equal(stageOf("working", 5 * MIN), 1);
  assert.equal(stageOf("working", 10 * MIN), 2);
  assert.equal(stageOf("working", 20 * MIN), 3);
  assert.equal(stageOf("working", 45 * MIN), 4);
  assert.equal(stageOf("blocked", 20 * MIN), 3);
  assert.equal(stageOf("done", 0), 5);
});

test("progress fills over 45 minutes and is full when done", () => {
  assert.equal(progressOf("working", 0), 0);
  assert.equal(progressOf("working", 90 * MIN), 1);
  assert.ok(Math.abs(progressOf("working", 22.5 * MIN) - 0.5) < 1e-9);
  assert.equal(progressOf("done", 0), 1);
});

test("time worked survives a pause for help and resets on a new job", () => {
  let r = track(undefined, { status: "working", since: 0 }, 0);
  r = track(r, { status: "working", since: 0 }, 10 * MIN);
  assert.equal(workedFor(r, 10 * MIN), 10 * MIN);
  r = track(r, { status: "blocked", since: 10 * MIN }, 12 * MIN);
  assert.equal(workedFor(r, 30 * MIN), 10 * MIN, "the clock stops while waiting on Joe");
  r = track(r, { status: "working", since: 30 * MIN }, 30 * MIN);
  assert.equal(workedFor(r, 35 * MIN), 15 * MIN, "and picks up again after");
  r = track(r, { status: "done", since: 35 * MIN }, 36 * MIN);
  r = track(r, { status: "working", since: 50 * MIN }, 50 * MIN);
  assert.equal(workedFor(r, 51 * MIN), 1 * MIN, "a new job starts a new ship");
});

test("an agent already working when the bay opens counts from its start", () => {
  const r = track(undefined, { status: "working", since: 0 }, 20 * MIN);
  assert.equal(workedFor(r, 20 * MIN), 20 * MIN);
});

test("each state has its own pose", () => {
  assert.deepEqual(poseOf("pilot", "working"), ["pilot-fix", "pilot-fix-2"]);
  assert.deepEqual(poseOf("pilot", "blocked"), ["pilot-help", "pilot-help-2"]);
  assert.deepEqual(poseOf("pilot", "idle"), ["pilot-idle", "pilot-idle-2"]);
  assert.deepEqual(poseOf("pilot", "done"), ["pilot-done"]);
});

test("the clock reads short", () => {
  assert.equal(clock(20 * 1000), "<1m");
  assert.equal(clock(12 * MIN), "12m");
  assert.equal(clock(65 * MIN), "1h 05m");
});

test("every character builds a ship, and the art script agrees on which", () => {
  for (const hero of ROSTER) assert.ok(SHIP_OF[hero], hero);
  assert.equal(shipNameOf("darklord"), "Star Destroyer");
  assert.equal(shipNameOf("emperor"), "Death Star");
  assert.equal(shipNameOf("trooper"), "TIE fighter");
  assert.equal(shipNameOf("pilot"), "X-wing");
  const py = readFileSync(new URL("../tools/ships.py", import.meta.url), "utf8");
  for (const [hero, kind] of Object.entries(SHIP_OF)) assert.match(py, new RegExp(`"${hero}": "${kind}"`), hero);
});
