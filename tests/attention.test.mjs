import { test } from "node:test";
import assert from "node:assert/strict";
import { asksYou, lastReply, groupOf, summaryOf, sortByAttention, countStops } from "../mods/hangar/attention.js";

const box = ["────────────────────", "❯ ", "────────────────────", "", "  ⏵⏵ auto mode on (shift+tab to cycle)"];
const screen = (...reply) => [ "❯ an earlier question from Joe", "", ...reply, "", "✻ Cogitated for 2m · done 6:06 PM",
  "Context █████░░░ 17% · ok", "5-hour  █░░░ 3%", "Weekly  ███ 22%", ...box ].join("\n");

test("a reply with Joe's answer marker asks for him", () => {
  assert.equal(asksYou(screen("⏺ Joe, two options.", "  👉 Your answer:", "", "  Joe does:", "  1. Answer A or B.")), true);
});

test("a reply that ends on a question asks for him", () => {
  assert.equal(asksYou(screen("⏺ The draft is ready.", "  Should I send it to Sam?")), true);
});

test("a finished reply with no question does not", () => {
  assert.equal(asksYou(screen("⏺ Joe, it's pushed.", "  Joe does: nothing", "  Claude does:", "  1. Pushed it.")), false);
});

test("a question Joe already answered does not count", () => {
  const text = ["⏺ Old reply.", "  👉 Your answer:", "❯ A", "⏺ Done: pushed it.", ...box].join("\n");
  assert.equal(asksYou(text), false);
});

test("Joe's own question in the prompt line is not the agent asking", () => {
  const text = ["⏺ Fixed.", "❯ why is it blue?", ...box].join("\n");
  assert.equal(asksYou(text), false);
});

test("a draft Joe is typing in the input box does not hide the question", () => {
  const text = ["⏺ Pick one.", "  👉 Your answer:", "────────", "❯ I think we should", "  go with", "────────"].join("\n");
  assert.equal(asksYou(text), true);
});

test("a screen without Claude Code's box still works", () => {
  assert.equal(asksYou("codex> done\nWant me to open a PR?"), true);
  assert.equal(asksYou("all tests passed"), false);
  assert.equal(asksYou(""), false);
  assert.equal(asksYou(null), false);
});

test("a recap that says Joe answers next asks for him", () => {
  const text = ["⏺ Done with the fix.", "", "※ recap: Claude fixed the tax bug and PR #1921 is ready. Next, Joe merges it",
    "  or tells Claude to, and answers A, B or Other on #1920.", ...box].join("\n");
  assert.equal(asksYou(text), true);
});

test("a recap where Claude acts next does not", () => {
  const text = ["⏺ Started.", "※ recap: the import runs. Next, Claude checks the logs and reports back.", ...box].join("\n");
  assert.equal(asksYou(text), false);
});

test("status lines after a reply do not hide its question", () => {
  const text = ["⏺ Pick one?", "∷ Compacted while idle, before the prompt cache expired", "✔ Update installed · Restart to update", ...box].join("\n");
  assert.equal(asksYou(text), true);
});

test("lastReply drops the status lines", () => {
  const r = lastReply(screen("⏺ Hi."));
  assert.ok(r.every((l) => !/Context|5-hour|Weekly|Cogitated|auto mode/.test(l)));
});

test("groups: permission stops and questions need Joe, done is finished", () => {
  assert.equal(groupOf("blocked", false), "needs");
  assert.equal(groupOf("done", true), "needs");
  assert.equal(groupOf("idle", true), "needs");
  assert.equal(groupOf("done", false), "finished");
  assert.equal(groupOf("working", true), "working");
  assert.equal(groupOf("idle", false), "idle");
});

test("summary counts each group, needs first", () => {
  const list = [
    { address: "a", status: "blocked" }, { address: "b", status: "done" }, { address: "c", status: "done" },
    { address: "d", status: "working" }, { address: "e", status: "idle" },
  ];
  assert.equal(summaryOf(list, { c: true }), "2 need you · 1 finished · 1 working · 1 standing by");
  assert.equal(summaryOf([], {}), "");
});

test("sort puts needs first, then finished, working, idle", () => {
  const list = [
    { address: "i", status: "idle", since: 1 }, { address: "w", status: "working", since: 1 },
    { address: "f", status: "done", since: 1 }, { address: "q", status: "done", since: 2 }, { address: "b", status: "blocked", since: 3 },
  ];
  assert.deepEqual(sortByAttention(list, { q: true }).map((a) => a.address), ["q", "b", "f", "w", "i"]);
});

test("countStops counts each move into blocked once", () => {
  let s = countStops({}, {}, [{ address: "a", status: "working" }]);
  s = countStops(s.stops, s.last, [{ address: "a", status: "blocked" }]);
  s = countStops(s.stops, s.last, [{ address: "a", status: "blocked" }]);
  s = countStops(s.stops, s.last, [{ address: "a", status: "working" }]);
  s = countStops(s.stops, s.last, [{ address: "a", status: "blocked" }]);
  assert.equal(s.stops.a, 2);
});

test("every mod ships the same attention.js", async () => {
  const { readFile } = await import("node:fs/promises");
  const read = (m) => readFile(new URL(`../mods/${m}/attention.js`, import.meta.url), "utf8");
  const [a, b, c] = await Promise.all(["hangar", "hangar-bay", "holonet-toast"].map(read));
  assert.equal(a, b);
  assert.equal(a, c);
});
