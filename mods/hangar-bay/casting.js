// Who each agent is. Shared with holonet-toast through shared state.

export const LIGHT_SIDE = ["knight", "pilot", "smuggler", "hunter", "wookiee", "protocol", "astromech",
  "princess", "ewok", "balldroid", "powerdroid", "yoda", "mandalorian", "gungan"];
export const DARK_SIDE = ["sith", "trooper", "darklord", "emperor"];
// Everyone serves in both appearances, so a big fleet repeats nobody until all 18 are cast.
export const ROSTER = [...LIGHT_SIDE, ...DARK_SIDE];
export const NAMES = {
  knight: "Jedi Knight", sith: "Sith Lord", pilot: "Rebel Pilot", smuggler: "Smuggler", hunter: "Bounty Hunter",
  trooper: "Stormtrooper", wookiee: "Wookiee", protocol: "Protocol Droid", astromech: "Astromech",
  darklord: "Dark Lord", emperor: "The Emperor", princess: "Rebel Princess", ewok: "Ewok", balldroid: "Ball Droid",
  powerdroid: "Power Droid", yoda: "Grand Master", mandalorian: "Mandalorian", gungan: "Gungan",
};
export const RARE_NAMES = {
  knight: "Jedi Master", sith: "Sith Inquisitor", pilot: "Gold Squadron Leader", smuggler: "The Gambler",
  hunter: "Chrome Hunter", trooper: "Shadow Trooper", wookiee: "Elder Wookiee", protocol: "Silver Protocol Droid",
  astromech: "Red Astromech", darklord: "Chrome Dark Lord", emperor: "Crimson Emperor", princess: "Senator Princess",
  ewok: "Ewok Chief", balldroid: "Shadow Ball Droid", powerdroid: "Rusty Power Droid",
  yoda: "Ancient Grand Master", mandalorian: "Gilded Mandalorian", gungan: "Gungan General",
};
export const RARE_CHANCE = 0.1;
export const CAST_KEY = "hangar.cast";
export const RARE_KEY = "hangar.rare";

const MINUTE = 60000;
export const MOOD = { working: "On patrol", idle: "Standing by", done: "Mission complete", blocked: "Awaiting orders" };
// Longest first: the first stage the agent has worked past names its mood.
const STAGES = [
  { after: 60 * MINUTE, mood: "Beyond the Unknown Regions" },
  { after: 30 * MINUTE, mood: "In the Outer Rim" },
  { after: 10 * MINUTE, mood: "In hyperspace" },
];
export const moodOf = (status, workingFor) =>
  status === "working" ? (STAGES.find((s) => workingFor >= s.after)?.mood ?? MOOD.working) : (MOOD[status] ?? "");

// A random pick among the least-cast characters: everyone gets a turn before anyone repeats.
export function pickHero(pool, taken, random = Math.random) {
  const uses = (hero) => taken.filter((h) => h === hero).length;
  const fewest = Math.min(...pool.map(uses));
  const choices = pool.filter((hero) => uses(hero) === fewest);
  return choices[Math.floor(random() * choices.length)];
}

const KNOWN = new Set(ROSTER);

// Each agent keeps the character it got first. Only a fresh casting may draw a rare edition.
export function castFor(list, all, dark, shared, setShared, random = Math.random) {
  const cast = { ...(shared(CAST_KEY) ?? {}) };
  const rare = { ...(shared(RARE_KEY) ?? {}) };
  let changed = false;
  let rareChanged = false;
  // terminals() is empty right after a start: pruning then would recast everyone.
  if (all.length) {
    const alive = new Set(all.filter((t) => t.state === "live").map((t) => t.address));
    for (const a of Object.keys(cast)) if (!alive.has(a)) { delete cast[a]; changed = true; }
    for (const a of Object.keys(rare)) if (!alive.has(a)) { delete rare[a]; rareChanged = true; }
  }
  for (const a of list) {
    if (KNOWN.has(cast[a.address])) continue;
    const taken = list.map((b) => cast[b.address]).filter(Boolean);
    const hero = pickHero(ROSTER, taken, random);
    cast[a.address] = hero;
    changed = true;
    if (random() < RARE_CHANCE) { rare[a.address] = true; rareChanged = true; }
    else if (rare[a.address]) { delete rare[a.address]; rareChanged = true; }
  }
  // No repeats while a character sits unused: a later duplicate swaps to a free one.
  const free = ROSTER.filter((h) => !list.some((b) => cast[b.address] === h));
  const seen = new Set();
  for (const a of list) {
    const hero = cast[a.address];
    if (!seen.has(hero)) { seen.add(hero); continue; }
    if (!free.length) break;
    const pick = free.splice(Math.floor(random() * free.length), 1)[0];
    cast[a.address] = pick;
    seen.add(pick);
    changed = true;
  }
  if (changed) setShared(CAST_KEY, cast);
  if (rareChanged) setShared(RARE_KEY, rare);
  return { cast, rare };
}

// { hero, sprite, name } for a terminal, or null when it has no character yet.
export function heroOf(address, shared) {
  const hero = shared(CAST_KEY)?.[address];
  if (!KNOWN.has(hero)) return null;
  const isRare = shared(RARE_KEY)?.[address] === true;
  return { hero, sprite: isRare ? `${hero}-rare` : hero, name: isRare ? RARE_NAMES[hero] : NAMES[hero] };
}
