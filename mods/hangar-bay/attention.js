// Which agents need you. Herdr reports "blocked" when an agent stops for a permission prompt,
// but an agent that ends its turn with a question reports "done", the same as finished work.
// So read the agent's screen: its latest reply asks you when it has the "Your answer:" marker
// or ends on a question. Pure, so the tests run it; every mod ships the same copy.

const RULE = /^\s*─{6,}\s*$/;
const PROMPT = /^\s*[❯›>] ?/;
const REPLY = /^\s*⏺/;
const CHROME = /^\s*(Context|5-hour|Weekly)\s|^\s*(✻|✢|✶|✳|✽|∷|✔ Update|⏵⏵|new task\?)|Jump to bottom|^\s*⎿/;
// Claude Code's idle recap ("※ recap: … Next, Joe answers …") can replace the question on screen.
const RECAP = /※ recap:([\s\S]*?)(?:\n\s*\n|$)/;
const NEXT_IS_YOU = /Next,\s+(?!Claude\b)[^.]*?\b(answers?|picks?|repl(?:y|ies)|says?|chooses?|confirms?|decides?|approves?|signs?|merges?|tells?)\b/i;
const MARKER = /Your answer:?/;
const QUESTION = /\?[\s"'`)\]*_]*$/;

// The latest reply's lines: above Claude Code's input box, below the last message you sent.
export function lastReply(text) {
  const lines = String(text ?? "").split("\n");
  const rules = [];
  lines.forEach((l, i) => { if (RULE.test(l)) rules.push(i); });
  const end = rules.length >= 2 ? rules[rules.length - 2] : lines.length;
  let start = 0;
  for (let i = end - 1; i >= 0; i--) {
    if (PROMPT.test(lines[i])) { start = i + 1; break; }
  }
  // A long message you sent wraps onto indented lines; the reply proper starts at its first ⏺.
  const first = lines.slice(start, end).findIndex((l) => REPLY.test(l));
  if (first > 0) start += first;
  return lines.slice(start, end).filter((l) => !CHROME.test(l));
}

export function asksYou(text) {
  if (!text) return false;
  const all = lastReply(text);
  const recap = RECAP.exec(all.join("\n"));
  if (recap && NEXT_IS_YOU.test(recap[1].replace(/\s+/g, " "))) return true;
  const reply = recap ? all.slice(0, all.findIndex((l) => l.includes("※ recap:"))) : all;
  if (reply.some((l) => MARKER.test(l))) return true;
  return reply.map((l) => l.trim()).filter(Boolean).slice(-3).some((l) => QUESTION.test(l));
}

// needs: waiting on you (a permission prompt or a question); finished: done, nothing asked.
export function groupOf(status, asks) {
  if (status === "blocked") return "needs";
  if ((status === "done" || status === "idle") && asks) return "needs";
  if (status === "done") return "finished";
  if (status === "working") return "working";
  return "idle";
}

const ORDER = { needs: 0, finished: 1, working: 2, idle: 3 };
const WORDS = [["needs", "need you"], ["finished", "finished"], ["working", "working"], ["idle", "standing by"]];

export const groupOfAgent = (a, asks) => groupOf(a.status, Boolean(asks?.[a.address]));

export function summaryOf(list, asks) {
  const count = { needs: 0, finished: 0, working: 0, idle: 0 };
  for (const a of list) count[groupOfAgent(a, asks)]++;
  return WORDS.filter(([g]) => count[g] > 0).map(([g, w]) => `${count[g]} ${w}`).join(" · ");
}

export function needCount(list, asks) {
  return list.filter((a) => groupOfAgent(a, asks) === "needs").length;
}

// Needs first, then finished, working, idle; inside a group, the one waiting longest first.
export function sortByAttention(list, asks) {
  return [...list].sort((a, b) =>
    ORDER[groupOfAgent(a, asks)] - ORDER[groupOfAgent(b, asks)] || (a.since ?? 0) - (b.since ?? 0));
}

// How many times each agent stopped for a permission prompt (each move into "blocked").
export function countStops(stops, last, list) {
  const next = { ...stops };
  const seen = {};
  for (const a of list) {
    if (a.status === "blocked" && last[a.address] && last[a.address] !== "blocked") next[a.address] = (next[a.address] ?? 0) + 1;
    seen[a.address] = a.status;
  }
  return { stops: next, last: seen };
}
