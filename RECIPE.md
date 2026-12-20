# Star Wars

A Star Wars look for Herdr, built on top of Herdr Power Tools. Every agent is a pixel character. In a Hangar Bay strip above the terminals, each one builds its own ship while it works, raises a hand when it needs you, and launches when it is done. A desert spaceport by day and hyperspace by night show through see-through terminals. Unofficial fan project, not affiliated with Lucasfilm or Disney.

![Star Wars](preview.png)

![Star Wars at night](preview-night.png)

**Needs [Herdr Power Tools](https://github.com/stefanoginella/herdr-powertools) installed first.** This layout is `herdr-powertools.json` with Star Wars pieces added, so it uses Power Tools' mods (`spaces-sidebar`, `mark-agents-unread`, `file-explorer`, `git-panel`, `hide-names`, `toast-names` and the rest).

## What you see

Left to right, top to bottom:

- **Sidebar (Power Tools):** its own lists, plus a **Hangar** block after `usage-side`: a "HANGAR" header (10.5px, semibold) with counts ("2 mission complete · 5 on patrol"), then one 44x48px tile per agent with a 36px sprite and an 18x3px status bar. The block sizes itself to fit and hides below 160px wide.
- **Hangar Bay (128px, above the terminals):** a dark steel hangar (`backgrounds/star-wars/bay-2.png`: `#2c313c` to `#1f232b` wall, ribs every 140px, ceiling lights, a yellow and black `#d8a830` deck stripe on the bottom edge). A "HANGAR BAY" title, then one bay per agent: its character (36px) beside its ship (120x60px, or 80x40px above 6 agents), name, state label, a 4px progress bar and the time worked. Text is `#e8eaf0` and `#9aa0b0` whatever the theme.
- **Terminals:** `terminal_opacity` 0.2 over `main`'s backdrop. By day: a desert spaceport street at dusk (adobe walls and domes, arched doors, vaporators, a banded pod, two droids, twin suns). By night: a hyperspace jump.
- **Themes:** `rebel` (light, accent `#c8501a`, background `#f3ead8`) and `empire` (dark, accent `#ff3b30`, background `#0c0e14`).

**Cast (18, all in both modes):** Jedi Knight, Sith Lord, Rebel Pilot, Smuggler, Bounty Hunter, Stormtrooper, Wookiee, Protocol Droid, Astromech, Dark Lord, The Emperor, Rebel Princess, Ewok, Ball Droid, Power Droid, Grand Master, Mandalorian, Gungan. Each has a rare palette swap (10% chance) with its own name.

**Ships:** X-wing (Jedi, Grand Master, Pilot, Princess, Astromech, Ball Droid), TIE fighter (Stormtrooper, Sith), Star Destroyer (Dark Lord), Death Star (Emperor), light fighter (everyone else).

## How it behaves

- **Working:** in the bay the agent holds a tool to its ship and sparks fly. The ship is built over time worked: stage 0 yellow frame, then parts at 3, 8, 15 and 30 minutes, painted at stage 4. The bar fills over 45 minutes. In the sidebar, sabers swing, blasters fire, droids blink and the Emperor throws lightning; the mood moves from "On patrol" to "In hyperspace" (10 min), "In the Outer Rim" (30 min), "Beyond the Unknown Regions" (60 min).
- **Blocked:** the agent waves a raised hand, a red **?** flashes (opacity 0.25 to 1, 900ms), the bay gets a red border and moves to the front, and the title reads "N waiting on you". The time-worked clock stops until it works again. The count goes on the Dock badge.
- **Done:** the ship lifts off its gear with engines lit (the Death Star fires a green beam), the label reads "Ready to launch", and the toast speaks the character's line with a medal sprite and a system banner.
- **Idle:** eyes closed, a small Z or spark.
- **Click** a bay or a tile to focus that agent. **Hover** shows name, mood, ship and time worked.
- A new job (working after done or idle) starts a new ship. Each agent keeps its character; while any character is unused, a repeat swaps to a free one.

## Built from

- **Layout:** `herdr-powertools.json` with: `title` "Star Wars", `preview`, `cloned_from {name: "main", version}`, `theme {light: "rebel", dark: "empire"}`, `toast` "holonet-toast", `terminal_opacity` 0.2. A `hangar` block (`{mod: "hangar"}`) after `usage-side`. `main` wrapped in a `column` `deck`: first a block `hangar-bay` (128px, background `bay-2.png` cover, `{mod: "hangar-bay"}`), then `main` with `background {image: "backgrounds/star-wars/day-town.png", fit: "cover"}` and pane background `#00000000`.
- **`hangar`:** `agents()`, `terminals()`, `shared`/`setShared` for the cast (`hangar.cast`, `hangar.rare` by terminal address, `casting.js`), `run("agent.focus")`, `run("layout.resize")` to fit, `setBadge`. It swaps day and night by rewriting the image path in `layouts/star-wars.json` with `writeTextFile` compare-and-swap when `settings().dark` changes, only if the image shown is one of its two.
- **`hangar-bay`:** `bay.js` holds the rules (stage, progress, time worked per agent, pose, ship kind); `main.js` draws. Sprites come from `mods/hangar/sprites/`, ships from `mods/hangar-bay/ships/v2/<character>-<0..5>.svg`.
- **`holonet-toast`:** a copy of Power Tools' `toast-names` (Hide Names keeps working) with character lines, a 28px sprite, and a system banner via `terminal-notifier` (falls back to `osascript`; `notify-send` on Linux) when the window is not active. **It runs those programs.**
- **Art:** all generated by `tools/` in Python with no libraries: `sprites.py` (24x24 grids at 36px, poses base, work, work-2, idle, idle-2, blocked, done, fix, fix-2, help, help-2, plus rare), `ships.py` (40x20 grids at 120x60, 6 stages), `backdrop.py` (day, night, bay strip), `preview.py`, `sounds.py` (MP3 via `lame`).
- **Outside the layout:** `settings.json` `sounds.done` / `sounds.blocked`, and `layouts.star-wars` copied from `layouts.herdr-powertools`. `install.sh` does all of it, with backups.

## Watch out

- Herdr caches pictures by path: a redrawn picture needs a new file name (hence `day-town.png`, `bay-2.png`, `ships/v2/`).
- Two-frame animation: stack two images and loop opacity from 7 to -6 and back, so the swap is crisp, not a fade.
- Herdr gives each agent's state and when it began, not how far its task is. Progress is time worked, kept per agent in the mod, and resets when Herdr reloads the mod.
- The bay is one row; with many agents the right end is cut off, which is why waiting and working agents sort first.
- `cloned_from` needs a `version`, or Herdr refuses the layout. Sounds must be MP3, and they apply in every layout.
- Power Tools updates change `herdr-powertools.json`, not this layout.

## Done when

- `herdr-app check` passes for `mods/hangar`, `mods/hangar-bay` and `mods/holonet-toast`, and `node --test tests/` passes (13 tests).
- Every agent shows in the sidebar Hangar and in the bay with its own character; clicking either focuses that agent.
- A working agent's ship gains a stage as minutes pass; a blocked agent waves with a flashing **?** and sorts first; a done agent's ship lifts off.
- Switching to dark appearance swaps the backdrop to hyperspace, and back.
