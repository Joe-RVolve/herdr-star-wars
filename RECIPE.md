# Star Wars (on Power Tools)

## Built from

- **Layout:** `herdr-powertools.json` with these changes only:
  - root: `title` "Star Wars", `preview` `layouts/star-wars.png`, `theme` `{light: "rebel", dark: "empire"}`, `toast` "holonet-toast", `terminal_opacity` 0.2.
  - a `hangar` block (`{ "mod": "hangar" }`, 82 px to start) right after `usage-side` in the sidebar. The mod resizes it to fit its tiles, and to 0 on the rail.
  - `main`: `background` is `{ "image": "backgrounds/star-wars/day-town.png", "fit": "cover" }` and the pane `background` is `#00000000`, so the scene shows through the terminals.
- **Backdrop swap:** Herdr has one picture per node, so `hangar` rewrites only the image path in `layouts/star-wars.json` (day-town.png or night.png) when `settings().dark` changes, with `writeTextFile` compare-and-swap. It leaves any other image alone.
- **`hangar`:** casting kept in shared `hangar.cast` / `hangar.rare` by terminal address (`casting.js`). Two-frame animations swap two stacked images with an opacity loop from 7 to -6.
- **`holonet-toast`:** a clone of Power Tools' `toast-names` (Hide Names keeps working) with the character lines, a 28 px sprite and system banners from `init()`.
- **Outside the layout:** `settings.json` `sounds.done` / `sounds.blocked`, and `layouts.star-wars` copied from `layouts.herdr-powertools`.

## Watch out

- The sounds in `settings.json` apply in every layout.
- Power Tools updates change `herdr-powertools.json`, not this layout. Re-derive it when Power Tools adds blocks.
- `cloned_from` needs a `version`, or Herdr refuses the layout.

## Done when

- `herdr-app check mods/hangar` and `mods/holonet-toast` pass, and `node --test tests/` passes.
- The Hangar shows every agent, animates working and idle ones, and a click goes to the agent.
- A finished agent's toast shows its character's line and medal sprite.
