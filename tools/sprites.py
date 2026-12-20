"""Writes every agent sprite (SVG), notification banner (PNG) and a contact sheet.

Original pixel art of space-opera archetypes. Agents are 24x24 grids drawn at 36px.
Run: python3 tools/sprites.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from png import write_png, hex_rgba  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT_DIR = os.path.join(ROOT, "mods", "hangar", "sprites")
BANNER_DIR = os.path.join(ROOT, "mods", "hangar", "banners")
SIZE = 24
DISPLAY = 36  # must match SPRITE_SIZE in hangar/main.js

OUTLINE = "#14121a"
BASE = {"o": OUTLINE, "s": "#f0c8a0", "S": "#c99a74", "k": "#1b1b22", "K": "#a8785a", "m": "#a8604a",
        "j": "#f0c8a0", "Z": "#9fb8ff", "!": "#ff3b30", "y": "#f5c542", "Y": "#c8901a", "r": "#d8402a"}


def pad(piece, left):
    w = len(piece)
    assert left + w <= SIZE, piece
    return "." * left + piece + "." * (SIZE - left - w)


def build(head, torso, legs):
    rows = ["." * SIZE, "." * SIZE]
    rows += [pad(r, 7) for r in head]          # rows 2..11
    rows += [pad(r, 6) for r in torso]         # rows 12..18
    rows += [pad(r, 6) for r in legs]          # rows 19..23
    assert len(rows) == SIZE, len(rows)
    for r in rows:
        assert len(r) == SIZE, r
    return rows


def put(rows, points):
    out = [list(r) for r in rows]
    for x, y, c in points:
        out[y][x] = c
    return ["".join(r) for r in out]


def swap(rows, a, b):
    return [r.replace(a, b) for r in rows]


# ---------- heads (10 wide, 10 tall) ----------
HOOD = ["..oooooo..", ".oHHHHHHo.", "oHHHHHHHHo", "oHHssssHHo", "oHskssksHo",
        "oHssssssHo", "oHssmmssHo", "oHHssssHHo", ".oHHHHHHo.", "..oHHHHo.."]
PILOT = ["..oooooo..", ".oWWWWWWo.", "oWWWrrWWWo", "oWWWWWWWWo", "oWssssssWo",
         "oWskssksWo", "oWssssssWo", "oWssmmssWo", ".oossssoo.", "..oooooo.."]
HAIR = ["..oooooo..", ".ohhhhhho.", "ohhhhhhhho", "ohssssssho", "osksssskso",
        "osssssssso", "osssmmssso", ".osssssso.", "..oooooo..", "...osso..."]
VISOR = ["..oooooo..", ".oGGGGGGo.", "oGGGGGGGGo", "oGkkkkkkGo", "oGGGkkGGGo",
         "oGGGkkGGGo", "oGGGkkGGGo", "oGGGGGGGGo", ".oGGGGGGo.", "..oooooo.."]
TROOPER = ["..oooooo..", ".oWWWWWWo.", "oWWWWWWWWo", "oWWWWWWWWo", "oWkkWWkkWo",
           "oWkkWWkkWo", "oWWWggWWWo", "oWgWggWgWo", ".oWWWWWWo.", "..oooooo.."]
FUR = ["..oooooo..", ".oFFFFFFo.", "oFFFFFFFFo", "oFfFFFFfFo", "oFkfFFfkFo",
       "oFFFFFFFFo", "oFFfnnfFFo", "oFFFFFFFFo", "oFFFFFFFFo", ".oFFFFFFo."]
DROID = ["..oooooo..", ".oGGGGGGo.", "oGGGGGGGGo", "oGgGGGGgGo", "oGkkGGkkGo",
         "oGkkGGkkGo", "oGGGGGGGGo", "oGGGooGGGo", ".oGGGGGGo.", "..ooGGoo.."]

# ---------- torso (12 wide, 7 tall) and legs (12 wide, 5 tall) ----------
TORSO = ["..ooTTTToo..", ".oAATTTTAAo.", "oAAATTTTAAAo", "oAAoTTTToAAo",
         "oAAobbbboAAo", "ojjoTTTTojjo", ".oo.TTTT.oo."]
LEGS = ["...oLLoLLo..", "...oLLoLLo..", "...oLLoLLo..", "..oBBBoBBBo.", "..ooooooooo."]
ROBE_LEGS = ["..oAAAAAAo..", "..oAAAAAAo..", ".oAAAAAAAAo.", ".oBBBooBBBo.", ".oooo..oooo."]

# hands: 'h' in torso = glove/hand color key per character
# ---------- astromech (full grid) ----------
ASTRO = ["." * 24] * 4 + [pad(r, 6) for r in [
    "............", "....oooo....", "..ooDDDDoo..", ".oDDkDDPDDo.", ".oPPDDDDPPo.", ".oDDDDDDDDo.",
    ".oooooooooo.", "o.oWWWWWWo.o", "oLoWPPPPWoLo", "oLoWWWWWWoLo", "oLoWPWWPWoLo", "oLoWPWWPWoLo",
    "oLoWWWWWWoLo", "oLoWWPPWWoLo", "oLoWWWWWWoLo", "oLo.oWWo.oLo", "oLo.oooo.oLo", "oLLo....oLLo",
    "oLLLo..oLLLo", "oooooooooooo"]]
ASTRO = ASTRO[:24]

SABER_HILT = [(17, 17, "i"), (17, 18, "i")]
SABER_UP = [(17, 16, "i"), (17, 17, "i")] + [(17, y, "B") for y in range(5, 16)] + [(18, y, "b") for y in range(6, 15)]
SABER_SWING = [(17, 16, "i"), (18, 15, "i")] + [(x, y, "B") for x, y in
               [(18, 14), (19, 13), (19, 12), (20, 11), (20, 10), (21, 9), (21, 8), (22, 7), (22, 6), (23, 5)]] + \
              [(x, y, "b") for x, y in [(19, 14), (20, 12), (21, 10), (22, 8), (23, 6)]]
GUN_DOWN = [(17, 17, "g"), (18, 17, "g"), (17, 18, "g")]
GUN_UP = [(17, 15, "g"), (18, 15, "g"), (19, 15, "g"), (17, 16, "g")]
BOLT = [(20, 15, "x"), (21, 15, "X"), (22, 15, "X"), (23, 15, "x")]
BOW_DOWN = [(17, 16, "g"), (17, 17, "g"), (18, 17, "g"), (17, 18, "g"), (16, 17, "n")]
BOW_UP = [(17, 14, "g"), (18, 14, "g"), (19, 14, "g"), (20, 14, "g"), (19, 13, "n"), (19, 15, "n"), (17, 15, "g")]
BOW_BOLT = [(21, 14, "x"), (22, 14, "X"), (23, 14, "X")]
ARM_LEFT_UP = [(5, y, "A") for y in range(9, 15)] + [(4, y, "o") for y in range(9, 15)] + [(5, 8, "j")]
ARM_RIGHT_UP = [(18, y, "A") for y in range(9, 15)] + [(19, y, "o") for y in range(9, 15)] + [(18, 8, "j")]
ZZZ = [(18, 1, "Z"), (19, 1, "Z"), (20, 1, "Z"), (19, 2, "Z"), (18, 3, "Z"), (19, 3, "Z"), (20, 3, "Z")]
SPARK = [(19, 2, "Z"), (18, 3, "Z"), (20, 3, "Z"), (19, 4, "Z"), (21, 1, "Z")]

BADGES = {
    "blocked": ([".!!.", ".!!.", ".!!.", "....", ".!!."], {}),
    "done": (["r..r", ".rr.", ".yy.", "yYYy", ".yy."], {}),
}

# name: (rows, palette, weapon kind)
CAST = {}


def humanoid(head, palette, kind, legs=LEGS):
    CAST_ROWS = build(head, TORSO, legs)
    return CAST_ROWS, {**BASE, **palette}, kind


CHARS = {
    "knight": humanoid(HOOD, {"H": "#8a5a32", "T": "#e8dcc0", "A": "#8a5a32", "b": "#5a3a1e", 
                               "L": "#6a4428", "B": "#3a2a1a", "i": "#b8bcc8", "BL": ""}, "saber"),
    "sith": humanoid(HOOD, {"H": "#1a1a22", "T": "#2a2a36", "A": "#1a1a22", "b": "#55555f", "j": "#2a2a36", "K": "#5a5050",
                             "s": "#c8c0c0", "S": "#9a9090", "k": "#f5c518", "L": "#1a1a22", "B": "#0a0a10",
                             "i": "#b8bcc8"}, "saber"),
    "pilot": humanoid(PILOT, {"W": "#eeeeee", "T": "#e06a1e", "A": "#e06a1e", "b": "#3a3a3a", "j": "#2a2a2a",
                              "L": "#e06a1e", "B": "#2a2a2a", "g": "#3a3a44"}, "gun"),
    "smuggler": humanoid(HAIR, {"h": "#5a3a1e", "T": "#f2f0e8", "A": "#2a2a30", "b": "#7a5a3a",
                                "L": "#2a3a5a", "B": "#3a2a1a", "g": "#3a3a44"}, "gun"),
    "hunter": humanoid(VISOR, {"G": "#5f7a4a", "k": "#0e0e12", "T": "#8a8a6a", "A": "#7a6a4a", "b": "#5a3a1e",
                               "j": "#3a3a30", "K": "#2e3a28", "L": "#6a6a4a", "B": "#3a3a30", "g": "#3a3a44"}, "gun"),
    "trooper": humanoid(TROOPER, {"W": "#f2f2f2", "k": "#141418", "g": "#3a3a44", "T": "#f2f2f2", "A": "#e2e2e2",
                                  "b": "#2a2a2e", "j": "#2a2a2e", "K": "#6a6a72", "L": "#f2f2f2", "B": "#2a2a2e"}, "gun"),
    "wookiee": humanoid(FUR, {"F": "#7a4e2a", "f": "#5a3618", "n": "#2a1a10", "k": "#1b1b22", "T": "#7a4e2a",
                              "A": "#6a4220", "b": "#3a2a1a", "j": "#5a3618", "K": "#5a3618", "L": "#6a4220", "B": "#4a2e14",
                              "g": "#5a5a62"}, "bow"),
    "protocol": humanoid(DROID, {"G": "#e0b040", "g": "#a8801a", "k": "#fff2a0", "T": "#e0b040", "A": "#d4a434",
                                 "b": "#9aa0aa", "j": "#c8962a", "K": "#8a6a20", "L": "#d4a434", "B": "#a8801a"}, "arms"),
    "astromech": (ASTRO, {**BASE, "D": "#c8ccd8", "W": "#f2f2f6", "P": "#2f5fb8", "L": "#e2e4ec", "K": "#55555f",
                          "k": "#1b1b22"}, "lights"),
}
# The knight's leg row uses robe legs.
CHARS["knight"] = (build(HOOD, TORSO, ROBE_LEGS), CHARS["knight"][1], "saber")
CHARS["wookiee"] = (put(CHARS["wookiee"][0], [(9, 12, "q"), (10, 13, "q"), (11, 14, "q"), (12, 15, "q"), (13, 16, "q")]),
                    {**CHARS["wookiee"][1], "q": "#2a2a30"}, "bow")
CHARS["sith"] = (build(HOOD, TORSO, ROBE_LEGS), CHARS["sith"][1], "saber")

SABER = {"knight": ("#4aa8ff", "#c8e6ff"), "sith": ("#ff2a2a", "#ffc0c0")}
BOLTS = {"X": "#ff5a3a", "x": "#ffc8a0"}

# Rare editions: palette swaps.
RARE = {
    "knight": {"H": "#d8d0bc", "A": "#d8d0bc", "T": "#f4efe2", "saber": ("#5ae05a", "#d0ffd0")},
    "sith": {"H": "#5a1010", "A": "#5a1010", "T": "#3a0a0a", "saber": ("#c040ff", "#f0d0ff")},
    "pilot": {"T": "#d8a830", "A": "#d8a830", "L": "#d8a830", "r": "#d8a830"},
    "smuggler": {"A": "#2a4a8a", "T": "#f4e6c8", "L": "#3a2a1a", "j": "#1a1a1a"},
    "hunter": {"G": "#b8bcc8", "T": "#9aa0aa", "A": "#8a8f9a", "L": "#8a8f9a"},
    "trooper": {"W": "#2a2a30", "T": "#2a2a30", "A": "#1e1e24", "L": "#2a2a30", "k": "#ff3b30", "g": "#55555f"},
    "wookiee": {"F": "#b8b0a4", "f": "#8a8278", "T": "#b8b0a4", "A": "#a8a094", "L": "#a8a094"},
    "protocol": {"G": "#c8ccd8", "g": "#8a8f9a", "T": "#c8ccd8", "A": "#b8bcc8", "L": "#b8bcc8", "B": "#8a8f9a",
                 "j": "#9aa0aa"},
    "astromech": {"P": "#c8302a"},
}


def poses(name, rows, palette, kind):
    pal = dict(palette)
    pal.update(BOLTS)
    if kind == "saber":
        blade, glow = SABER[name] if not pal.get("_saber") else pal["_saber"]
        pal.update({"B": pal.get("B"), "b": pal.get("b")})
    out = {}
    if kind == "saber":
        blade, glow = pal.pop("_saber", None) or SABER[name]
        # Blade keys must not clash with body keys: use 'E' (blade) and 'e' (glow).
        sabers = {"down": SABER_HILT, "up": [(x, y, {"B": "E", "b": "e"}.get(c, c)) for x, y, c in SABER_UP],
                  "swing": [(x, y, {"B": "E", "b": "e"}.get(c, c)) for x, y, c in SABER_SWING]}
        pal.update({"E": blade, "e": glow})
        base = put(rows, sabers["down"])
        out["base"] = base
        out["work"] = put(rows, sabers["up"])
        out["work-2"] = put(rows, sabers["swing"])
        idle_extra = SPARK
    elif kind == "gun":
        out["base"] = put(rows, GUN_DOWN)
        out["work"] = put(rows, GUN_UP)
        out["work-2"] = put(rows, GUN_UP + BOLT)
        idle_extra = ZZZ
    elif kind == "bow":
        out["base"] = put(rows, BOW_DOWN)
        out["work"] = put(rows, BOW_UP)
        out["work-2"] = put(rows, BOW_UP + BOW_BOLT)
        idle_extra = ZZZ
    elif kind == "arms":
        out["base"] = rows
        out["work"] = put(rows, ARM_RIGHT_UP)
        out["work-2"] = put(rows, ARM_LEFT_UP)
        idle_extra = ZZZ
    else:  # astromech lights
        pal.update({"R": "#ff3b30", "U": "#6ab8ff"})
        out["base"] = rows
        out["work"] = swap(rows, "k", "R")
        out["work-2"] = swap(swap(rows, "k", "U"), "P", "U")
        idle_extra = ZZZ
    closed = swap(out["base"], "k", "K")
    out["idle"] = closed
    out["idle-2"] = put(closed, idle_extra)
    for badge, (mark, colors) in BADGES.items():
        b = out["base"]
        for y, line in enumerate(mark):
            for x, c in enumerate(line):
                assert c == "." or b[y][x] == ".", f"{badge} badge covers {name} at {x},{y}"
        pts = [(x, y, c) for y, line in enumerate(mark) for x, c in enumerate(line) if c != "."]
        out[badge] = put(b, pts)
    return out, pal


def svg(rows, palette):
    rects = []
    for y, row in enumerate(rows):
        x = 0
        while x < SIZE:
            c = row[x]
            run = 1
            while x + run < SIZE and row[x + run] == c:
                run += 1
            if c != ".":
                rects.append(f'<rect x="{x}" y="{y}" width="{run}" height="1" fill="{palette[c]}"/>')
            x += run
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" width="{DISPLAY}" '
            f'height="{DISPLAY}" shape-rendering="crispEdges">' + "".join(rects) + "</svg>\n")


def raster(rows, palette, scale, bg=None):
    out = []
    for row in rows:
        line = b"".join((hex_rgba(palette[c]) if c != "." else (bg or b"\x00\x00\x00\x00")) * scale for c in row)
        out.extend([line] * scale)
    return out


def all_sprites():
    table = {}
    for name, (rows, palette, kind) in CHARS.items():
        for edition in ("", "-rare"):
            pal = dict(palette)
            if edition:
                swapd = dict(RARE[name])
                if "saber" in swapd:
                    pal["_saber"] = swapd.pop("saber")
                pal.update(swapd)
            ps, full = poses(name, rows, pal, kind)
            for pose, grid in ps.items():
                key = f"{name}{edition}" + ("" if pose == "base" else f"-{pose}")
                table[key] = (grid, full)
    return table


if __name__ == "__main__":
    table = all_sprites()
    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(BANNER_DIR, exist_ok=True)
    for key, (grid, pal) in table.items():
        missing = {c for r in grid for c in r if c != "." and c not in pal}
        assert not missing, f"{key}: no color for {missing}"
        with open(os.path.join(OUT_DIR, key + ".svg"), "w") as f:
            f.write(svg(grid, pal))
        if key.endswith("-blocked") or key.endswith("-done"):
            write_png(os.path.join(BANNER_DIR, key + ".png"), SIZE * 5, SIZE * 5, raster(grid, pal, 5))
    # Contact sheet for review: every pose of every character.
    names = list(CHARS)
    pose_names = ["", "-work", "-work-2", "-idle", "-idle-2", "-blocked", "-done"]
    scale, cell = 4, SIZE * 4 + 8
    sheet_rows = []
    bg = hex_rgba("#20222c")
    for edition in ("", "-rare"):
        for n in names:
            strips = [raster(table[n + edition + p][0], table[n + edition + p][1], scale, bg) for p in pose_names]
            for y in range(SIZE * scale):
                line = b"".join(bg * 8 + s[y] for s in strips)
                sheet_rows.append(line)
            sheet_rows.extend([bg * (cell * len(pose_names))] * 8)
    write_png(os.path.join(ROOT, "docs", "contact-sheet.png"), cell * len(pose_names), len(sheet_rows), sheet_rows)
    print("ok", len(table), "sprites", file=sys.stderr)
