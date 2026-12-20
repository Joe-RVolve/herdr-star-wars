"""Writes the hangar-bay ships, in six build stages each:
0 bare frame, 1-4 parts going on, 4 painted, 5 launched (engines lit).
Each character builds one kind: a light fighter, an X-wing, a TIE fighter, a Star Destroyer
or a Death Star. Original pixel art, 40x20 grids drawn at 120x60. Run: python3 tools/ships.py
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from png import write_png, hex_rgba  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT_DIR = os.path.join(ROOT, "mods", "hangar-bay", "ships", "v2")  # versioned: Herdr caches by path
W, H = 40, 20
SCALE = 3
STAGES = 6

# Keep in step with SHIP_OF in mods/hangar-bay/bay.js.
SHIP_OF = {"knight": "xwing", "pilot": "xwing", "princess": "xwing", "astromech": "xwing", "balldroid": "xwing",
           "trooper": "tie", "sith": "tie", "darklord": "destroyer", "emperor": "deathstar",
           "smuggler": "fighter", "hunter": "fighter", "wookiee": "fighter", "ewok": "fighter",
           "protocol": "fighter", "powerdroid": "fighter",
           "yoda": "xwing", "mandalorian": "fighter", "gungan": "fighter"}
# Paint per character.
STRIPE = {"knight": "#4a88d8", "sith": "#d83a2a", "pilot": "#e06a1e", "smuggler": "#c89a5a", "hunter": "#5f7a4a",
          "trooper": "#6a6a72", "wookiee": "#8a5a2a", "protocol": "#e0b040", "astromech": "#2f5fb8",
          "darklord": "#2a2a30", "emperor": "#8a1a1a", "princess": "#b8a8d8", "ewok": "#7a5a3a", "balldroid": "#e8782a",
          "powerdroid": "#8a8f7a", "yoda": "#8aa85a", "mandalorian": "#9aa0aa", "gungan": "#e0a060"}
COLORS = {"o": "#1c1e26", "h": "#d4d8e0", "H": "#a8adb8", "w": "#b8bcc8", "e": "#55585f", "n": "#33353c",
          "c": "#3a6a9a", "C": "#9cc8f0", "f": "#e0b030", "F": "#3a3a40", "G": "#bfe4ff", "g": "#6ab8ff",
          "d": "#3a3d48", "y": "#ffe08a", "Z": "#7aff7a", "z": "#d0ffd0"}


def box(x0, y0, x1, y1, k, edge="o"):
    return [(x, y, edge if edge and (x in (x0, x1) or y in (y0, y1)) else k)
            for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]


def outline_of(points, k="f"):
    """Just the border pixels of a shape: the scaffold before the plating goes on."""
    s = {(x, y) for x, y, _ in points}
    return [(x, y, k) for x, y in s if any((x + dx, y + dy) not in s for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))]


def gear_two(a=12, b=28):
    return [(x, y, "F") for x in (a, b) for y in range(15, 19)] + \
           [(x, 19, "F") for x in list(range(a - 2, a + 3)) + list(range(b - 2, b + 3))]


# ---------- the light fighter (the first design) ----------
def fighter():
    def span(x):
        top, bottom = 9, 14
        if x > 30:
            top += (x - 30 + 1) // 2
            bottom -= (x - 30) // 3
        return top, bottom
    hull = []
    for x in range(6, 38):
        top, bottom = span(x)
        for y in range(top, bottom + 1):
            edge = y in (top, bottom) or x in (6, 37)
            hull.append((x, y, "o" if edge else ("H" if y >= bottom - 1 else "h")))
    wings = []
    for y in range(3, 9):
        x0, x1 = 8 + (9 - y) // 2, 18 - (9 - y)
        wings += [(x, y, "o" if x in (x0, x1) or y == 3 else "w") for x in range(x0, x1 + 1)]
    for y in range(15, 18):
        x0, x1 = 9 + (y - 15), 16 - (y - 15)
        wings += [(x, y, "o" if x in (x0, x1) or y == 17 else "w") for x in range(x0, x1 + 1)]
    engines = box(2, 9, 7, 14, "e") + [(x, y, "n") for x in range(0, 2) for y in range(10, 14)]
    cockpit = []
    for x in range(22, 30):
        h = 3 - abs(x - 25) // 2 if x < 29 else 1
        cockpit += [(x, y, "o" if y == 9 - h else ("C" if x == 24 and y == 10 - h else "c")) for y in range(9 - h, 9)]
    paint = [(x, 11, "p") for x in range(9, 31)] + [(x, 12, "p") for x in range(9, 29)] + \
            [(x, 4, "p") for x in range(13, 16)] + [(x, 5, "p") for x in range(12, 15)]
    glow = [(x, y, "g") for x in range(0, 2) for y in range(10, 14)] + [(0, 11, "G"), (0, 12, "G")]
    return dict(gear=gear_two(), frame=outline_of(hull), parts=[hull, wings, engines + cockpit, paint], glow=glow, lift=True)


# ---------- X-wing: long nose, wings in an X, four engines, cannons on the wingtips ----------
def xwing():
    body = []
    for x in range(8, 39):
        top, bottom = (8, 12) if x < 30 else (8 + (x - 29) // 2, 12 - (x - 29) // 3)
        if top > bottom:
            continue
        body += [(x, y, "o" if y in (top, bottom) or x == 8 else "h") for y in range(top, bottom + 1)]
    wings = []
    for k in range(7):
        x0 = 10 - k // 2
        wings += [(x, 8 - k, "o" if x in (x0, x0 + 6) else "w") for x in range(x0, x0 + 7)]
        wings += [(x, 12 + k, "o" if x in (x0, x0 + 6) else "w") for x in range(x0, x0 + 7)]
    engines = box(4, 5, 11, 7, "e") + box(4, 13, 11, 15, "e") + [(3, y, "n") for y in (6, 14)]
    cannons = [(x, 2, "F") for x in range(7, 27)] + [(x, 18, "F") for x in range(7, 27)]
    cockpit = [(x, 7, "c") for x in range(20, 26)] + [(x, 6, "o") for x in range(21, 25)] + [(21, 7, "C")]
    paint = [(x, 10, "p") for x in range(12, 32)] + [(x, 3, "p") for x in range(8, 13)] + [(x, 17, "p") for x in range(8, 13)]
    glow = [(3, 6, "G"), (2, 6, "g"), (3, 14, "G"), (2, 14, "g"), (1, 6, "g"), (1, 14, "g")]
    gear = [(x, y, "F") for x in (14, 30) for y in (12, 13)] + [(x, 19, "F") for x in range(28, 33)] + \
           [(30, y, "F") for y in range(14, 19)]
    return dict(gear=gear, frame=outline_of(body) + outline_of(wings), parts=[body, wings, engines + cannons + cockpit, paint],
                glow=glow, lift=True)


# ---------- TIE fighter: a ball cockpit between two six-sided wing panels, hung from a rack ----------
def tie():
    ball = [(x, y, "o" if (x - 20) ** 2 + (y - 10) ** 2 > 12 else "h")
            for x in range(15, 26) for y in range(5, 16) if (x - 20) ** 2 + (y - 10) ** 2 <= 20]
    window = [(x, y, "n" if (x + y) % 2 else "e") for x in range(18, 23) for y in range(8, 13)
              if (x - 20) ** 2 + (y - 10) ** 2 <= 5] + [(20, 10, "c")]
    struts = box(11, 9, 15, 11, "H") + box(25, 9, 29, 11, "H")
    panels = []
    for cx in (9, 31):
        for y in range(0, 20):
            half = min(3, 1 + min(y, 19 - y) // 2)
            for x in range(cx - half, cx + half + 1):
                edge = abs(x - cx) == half or y in (0, 19)
                panels.append((x, y, "o" if edge else "d"))
    paint = [(x, y, "p") for x, y, k in panels if k == "d" and (y % 4 == 2 or x in (9, 31))]
    glow = [(20, 10, "y"), (19, 10, "y"), (21, 10, "y")]
    rack = [(x, 0, "F") for x in range(13, 28)] + [(20, y, "F") for y in range(1, 5)]
    return dict(gear=rack, frame=outline_of(panels) + outline_of(ball), parts=[ball + window, struts, panels, paint],
                glow=glow, lift=False)


# ---------- Star Destroyer: a long wedge with stepped decks and a bridge tower ----------
def destroyer():
    hull = []
    for x in range(2, 39):
        top = 8 + (x - 2) * 6 // 36
        for y in range(top, 15):
            hull.append((x, y, "o" if y in (top, 14) or x == 2 else ("H" if y > 12 else "h")))
    decks = box(5, 6, 20, 11, "h") + box(8, 4, 16, 6, "H")
    tower = box(10, 2, 14, 4, "h") + [(9, 1, "o"), (10, 1, "o"), (14, 1, "o"), (15, 1, "o"), (12, 1, "e")] + \
            [(x, 0, "e") for x in (9, 10, 14, 15)] + [(x, 3, "c") for x in range(11, 14)]
    engines = box(0, 9, 2, 13, "n", edge=None)
    paint = [(x, 12, "p") for x in range(5, 34)] + [(x, 10, "y") for x in range(6, 30, 4)]
    glow = [(x, y, "g") for x in (0, 1) for y in range(9, 14)] + [(0, 11, "G")]
    gear = [(x, y, "F") for x in (10, 30) for y in range(15, 19)] + [(x, 19, "F") for x in range(6, 35)]
    return dict(gear=gear, frame=outline_of(hull) + outline_of(decks), parts=[hull, decks + tower, engines, paint],
                glow=glow, lift=True)


# ---------- Death Star: a lattice sphere, plated from the bottom up, then the dish ----------
def deathstar():
    cx, cy, r = 20, 10, 9
    inside = [(x, y) for x in range(cx - r, cx + r + 1) for y in range(cy - r, cy + r + 1)
              if (x - cx) ** 2 + (y - cy) ** 2 <= r * r + 2]
    lattice = outline_of([(x, y, "f") for x, y in inside]) + \
              [(x, y, "f") for x, y in inside if y in (5, 10, 15) or x in (14, 20, 26)]
    def plate(rows):
        return [(x, y, "o" if (x - cx) ** 2 + (y - cy) ** 2 > (r - 1) ** 2 else ("H" if x > cx + 3 else "h"))
                for x, y in inside if rows(y)]
    lower = plate(lambda y: y >= cy)
    upper = plate(lambda y: y < cy) + [(x, cy, "e") for x, y in inside if y == cy]
    dish = [(x, y, "n" if (x - 15) ** 2 + (y - 6) ** 2 <= 1 else "e")
            for x in range(12, 19) for y in range(3, 10) if (x - 15) ** 2 + (y - 6) ** 2 <= 6]
    paint = [(x, y, "p") for x, y in inside if (x * 7 + y * 3) % 11 == 0 and (x - 15) ** 2 + (y - 6) ** 2 > 6] + \
            [(x, y, "y") for x, y in inside if (x * 5 + y * 13) % 17 == 0 and (x - 15) ** 2 + (y - 6) ** 2 > 6]
    glow = [(15, 6, "z")] + [(x, 6, "Z" if x % 2 else "z") for x in range(30, 40)] + \
           [(x, y, "Z") for x, y in ((16, 6), (17, 6), (18, 6), (29, 6))]
    pylon = [(20, 19, "F"), (19, 19, "F"), (21, 19, "F")]
    return dict(gear=pylon, frame=lattice, parts=[lattice + lower, upper, dish, paint], glow=glow, lift=False,
                keep_frame=True)


TYPES = {"fighter": fighter, "xwing": xwing, "tie": tie, "destroyer": destroyer, "deathstar": deathstar}


def stage_grid(kind, stage):
    t = TYPES[kind]()
    if stage == 0:
        plan = [t["gear"], t["frame"]]
    elif stage < 5:
        plan = [t["gear"]] + t["parts"][:stage]
    else:
        plan = ([] if t["lift"] else [t["gear"]]) + t["parts"] + [t["glow"]]
    grid = [["."] * W for _ in range(H)]
    for layer in plan:
        for x, y, k in layer:
            if 0 <= x < W and 0 <= y < H:
                grid[y][x] = k
    if stage == 5 and t["lift"]:  # off its gear, hovering
        grid = grid[2:] + [["."] * W, ["."] * W]
    return ["".join(r) for r in grid]


def svg(rows, pal):
    rects = []
    for y, row in enumerate(rows):
        x = 0
        while x < W:
            c, run = row[x], 1
            while x + run < W and row[x + run] == c:
                run += 1
            if c != ".":
                rects.append(f'<rect x="{x}" y="{y}" width="{run}" height="1" fill="{pal[c]}"/>')
            x += run
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W * SCALE}" '
            f'height="{H * SCALE}" shape-rendering="crispEdges">' + "".join(rects) + "</svg>\n")


if __name__ == "__main__":
    os.makedirs(OUT_DIR, exist_ok=True)
    assert set(SHIP_OF) == set(STRIPE), set(SHIP_OF) ^ set(STRIPE)
    sheet, bg = [], hex_rgba("#20222c")
    shown = set()
    for name, stripe in STRIPE.items():
        pal = {**COLORS, "p": stripe}
        strips = [stage_grid(SHIP_OF[name], s) for s in range(STAGES)]
        for stage, rows in enumerate(strips):
            missing = {c for r in rows for c in r if c != "." and c not in pal}
            assert not missing, f"{name}-{stage}: no color for {missing}"
            with open(os.path.join(OUT_DIR, f"{name}-{stage}.svg"), "w") as f:
                f.write(svg(rows, pal))
        if SHIP_OF[name] in shown:
            continue
        shown.add(SHIP_OF[name])
        for y in range(H):
            for _ in range(4):
                sheet.append(b"".join(bg * 8 + b"".join((hex_rgba(pal[c]) if c != "." else bg) * 4 for c in s[y])
                                      for s in strips))
        sheet.extend([bg * ((W * 4 + 8) * STAGES)] * 8)
    write_png(os.path.join(ROOT, "docs", "ships-sheet.png"), (W * 4 + 8) * STAGES, len(sheet), sheet)
    print("ok", len(STRIPE) * STAGES, "ships,", len(TYPES), "kinds", file=sys.stderr)
