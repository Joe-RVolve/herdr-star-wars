import { test } from "node:test";
import assert from "node:assert/strict";
import { castFor, heroOf, pickHero, moodOf, LIGHT_SIDE, DARK_SIDE, ROSTER, CAST_KEY, RARE_KEY } from "../mods/hangar/casting.js";

const store = () => { const s = {}; return [(k) => s[k], (k, v) => { s[k] = v; }, s]; };
const live = (...addrs) => addrs.map((address) => ({ address, state: "live" }));

test("every character gets a turn before anyone repeats", () => {
  const taken = [];
  for (let i = 0; i < LIGHT_SIDE.length; i++) taken.push(pickHero(LIGHT_SIDE, taken));
  assert.equal(new Set(taken).size, LIGHT_SIDE.length);
});

test("all 18 characters serve in either appearance before anyone repeats", () => {
  for (const dark of [false, true]) {
    const [get, set] = store();
    const list = Array.from({ length: ROSTER.length }, (_, i) => ({ address: "t" + i }));
    const { cast } = castFor(list, [], dark, get, set);
    assert.equal(new Set(Object.values(cast)).size, ROSTER.length);
  }
  assert.equal(ROSTER.length, 18);
  for (const hero of ["darklord", "emperor", "princess", "ewok", "balldroid", "powerdroid", "trooper", "yoda", "mandalorian", "gungan"]) {
    assert.ok(ROSTER.includes(hero), hero);
  }
});

test("an agent keeps its character, and gone terminals are pruned", () => {
  const [get, set, s] = store();
  castFor([{ address: "t1" }, { address: "t2" }], live("t1", "t2"), false, get, set);
  const first = s[CAST_KEY].t1;
  castFor([{ address: "t1" }], live("t1"), false, get, set);
  assert.equal(s[CAST_KEY].t1, first);
  assert.equal(s[CAST_KEY].t2, undefined);
});

test("a rare draw shows its rare name and sprite", () => {
  const [get, set] = store();
  castFor([{ address: "t1" }], [], false, get, set, () => 0);
  assert.equal(get(RARE_KEY).t1, true);
  const who = heroOf("t1", get);
  assert.match(who.sprite, /-rare$/);
  assert.notEqual(who.name, undefined);
});

test("moods follow how long an agent has worked", () => {
  assert.equal(moodOf("working", 0), "On patrol");
  assert.equal(moodOf("working", 11 * 60000), "In hyperspace");
  assert.equal(moodOf("working", 61 * 60000), "Beyond the Unknown Regions");
  assert.equal(moodOf("blocked", 0), "Awaiting orders");
});

test("repeats swap to unused characters, and the first of each keeps theirs", () => {
  const [get, set, s] = store();
  s[CAST_KEY] = { t1: "astromech", t2: "astromech", t3: "astromech", t4: "knight" };
  const list = ["t1", "t2", "t3", "t4"].map((address) => ({ address }));
  const { cast } = castFor(list, live("t1", "t2", "t3", "t4"), false, get, set);
  assert.equal(cast.t1, "astromech");
  assert.equal(cast.t4, "knight");
  assert.equal(new Set(Object.values(cast)).size, 4);
});
