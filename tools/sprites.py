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
        "j": "#f0c8a0", "Z": "#9fb8ff", "!": "#ff3b30", "y": "#f5c542", "Y": "#c8901a", "r": "#d8402a",
        "~": "#8a8f9a", "*": "#fff2a0"}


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


DARKLORD = ["..oooooo..", ".oNNNNNNo.", "oNNNNNNNNo", "oNvvNNvvNo", "oNvvNNvvNo",
            "oNNNqqNNNo", "oNNqqqqNNo", "NNNqqqqNNN", "NNNNqqNNNN", "oooooooooo"]
PRINCESS = ["..oooooo..", ".ohhhhhho.", "ohhhhhhhho", "hhssssssoh", "hhksssskhh",
            "hhsssssshh", "ohssmmssho", ".osssssso.", "..oooooo..", "...oTTo..."]
EWOK = ["..E....E..", ".oEEEEEEo.", "oEEEEEEEEo", "oEffffffEo", "oFfkffkfFo",
        "oFffnnffFo", "oFffffffFo", ".oFFFFFFo.", "..oFFFFo..", "...oFFo..."]
BALL = ["." * 24] * 6 + [pad(r, 6) for r in [
    "....oooo....", "...oWWkWo...", "...oOOOOo...", "....oooo....", "..oooooooo..", ".oWWOOOOWWo.",
    "oWWOWWWWOWWo", "oWOWWkkWWOWo", "oWOWkPPkWOWo", "oWOWkPPkWOWo", "oWOWWkkWWOWo", "oWWOWWWWOWWo",
    ".oWWOOOOWWo.", "..oooooooo.."]] + ["." * 24] * 4
POWER = ["." * 24] * 5 + [pad(r, 6) for r in [
    "..oooooooo..", ".oGGGGGGGGo.", ".oGkkGGkkGo.", ".oGGGGGGGGo.", "oGGGGGGGGGGo", "oGPPPPPPPPGo",
    "oGGGGGGGGGGo", "oGPPPPPPPPGo", "oGGGGGGGGGGo", "oGPPPPPPPPGo", "oGGGGGGGGGGo", ".oooooooooo.",
    "..oLo..oLo..", "..oLo..oLo..", ".ooLo..oLoo.", ".oooo..oooo."]] + ["." * 24] * 3
YODA = ["..........", "..........", "...oooo...", "..oGGGGo..", "ooGgGGgGoo", "GGkGGGGkGG", "oGGGGGGGGo",
        ".oGGmmGGo.", "..oGGGGo..", "...oRRo..."]
MANDO = ["..oooooo..", ".oGGGGGGo.", "oGGGGGGGGo", "oGkkkkkkGo", "oGGGkkGGGo",
         "oGGGkkGGGo", "oGgGkkGgGo", "oGGGGGGGGo", ".oGGGGGGo.", "..oooooo.."]
GUNGAN = ["..kk..kk..", "..QQ..QQ..", ".oQQQQQQo.", "oQQQQQQQQo", "QQQqqqqQQQ",
          "QQqqqqqqQQ", "QQ.qqqq.QQ", "QQ......QQ", "QQ......QQ", "Q........Q"]
FORCE_ARM = [(18, 13, "o"), (19, 13, "o"), (18, 14, "A"), (19, 14, "A"), (20, 14, "j"), (18, 15, "o"), (19, 15, "o")]
FORCE_1 = [(21, 13, "Z"), (22, 14, "U"), (23, 13, "Z"), (21, 15, "U"), (22, 16, "Z")]
FORCE_2 = [(21, 14, "U"), (22, 13, "Z"), (23, 15, "U"), (22, 15, "Z"), (23, 12, "U")]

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
# Hangar bay poses: a tool held out to the ship, and a hand raised for help.
FIX = [(18, 13, "o"), (19, 13, "o"), (18, 14, "A"), (19, 14, "A"), (20, 14, "j"), (18, 15, "o"), (19, 15, "o"),
       (21, 14, "~"), (22, 14, "~"), (22, 13, "~")]
FIX_SPARK = [(23, 12, "*"), (23, 14, "y"), (22, 12, "y"), (23, 13, "*")]
WAVE = [(18, 14, "A"), (18, 13, "A"), (19, 12, "A"), (19, 11, "A"), (20, 10, "A"), (20, 9, "A"), (21, 8, "j"),
        (21, 7, "j"), (22, 7, "j"), (22, 8, "j")]
ASTRO_FIX = [(18, 15, "L"), (19, 15, "L"), (20, 15, "~")]
ASTRO_SPARK = [(21, 14, "*"), (21, 16, "y"), (22, 15, "*")]
ASTRO_HELP = [(18, y, "L") for y in range(9, 15)] + [(18, 8, "R")]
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
    "darklord": humanoid(DARKLORD, {"N": "#16161a", "v": "#3a3f48", "q": "#8a8f9a", "T": "#1a1a1e", "A": "#141418",
                                    "b": "#9aa0aa", "j": "#141418", "K": "#3a3f48", "L": "#141418", "B": "#0a0a0c",
                                    "i": "#b8bcc8", "k": "#3a3f48"}, "saber"),
    "emperor": humanoid(HOOD, {"H": "#141418", "T": "#1e1e24", "A": "#141418", "b": "#2a2a30", "j": "#d8d0c8",
                               "s": "#d8d0c8", "S": "#a89e94", "k": "#f5c518", "K": "#8a8078", "m": "#6a6058",
                               "L": "#141418", "B": "#0a0a10", "U": "#6ab8ff"}, "force"),
    "princess": humanoid(PRINCESS, {"h": "#5a3a1e", "T": "#f4f2ec", "A": "#ecebe4", "b": "#b8bcc8", "j": "#f0c8a0",
                                    "L": "#f4f2ec", "B": "#c8c8c0", "g": "#3a3a44"}, "gun"),
    "ewok": humanoid(EWOK, {"E": "#8a6a4a", "F": "#6a4a2a", "f": "#9a7a58", "n": "#2a1a10", "T": "#6a4a2a",
                            "A": "#5a3e22", "b": "#8a6a4a", "j": "#5a3e22", "K": "#5a3e22", "L": "#5a3e22",
                            "B": "#3a2a18", "g": "#7a5a3a"}, "bow"),
    "balldroid": (BALL, {**BASE, "W": "#f2f0ea", "O": "#e8782a", "P": "#8a8f9a", "L": "#e2e4ec", "k": "#1b1b22",
                         "K": "#55555f"}, "lights"),
    "powerdroid": (POWER, {**BASE, "G": "#8a8f7a", "P": "#55585f", "L": "#55585f", "k": "#1b1b22", "K": "#3a3a40"},
                   "lights"),
    "yoda": humanoid(YODA, {"G": "#8aa85a", "g": "#a8c47a", "k": "#1b1b22", "K": "#5a7a3a", "m": "#5a7a3a",
                            "R": "#c8b48a", "T": "#c8b48a", "A": "#8a6a48", "b": "#6a4a2a", "j": "#8aa85a",
                            "L": "#8a6a48", "B": "#5a3a1e", "i": "#b8bcc8"}, "saber"),
    "mandalorian": humanoid(MANDO, {"G": "#b8bcc8", "g": "#8a8f9a", "k": "#141418", "K": "#55585f", "T": "#9aa0aa",
                                    "A": "#6a5a48", "b": "#5a3a1e", "j": "#3a3a40", "L": "#6a6a5a", "B": "#3a3a30"}, "gun"),
    "gungan": humanoid(GUNGAN, {"Q": "#e0a060", "q": "#c8884a", "k": "#1b1b22", "K": "#8a5a30", "T": "#8a7a5a",
                                "A": "#e0a060", "b": "#5a4a3a", "j": "#e0a060", "L": "#6a5a3a", "B": "#c8884a",
                                "g": "#7a5a3a", "n": "#6ab8ff"}, "bow"),
}
CHARS["yoda"] = (build(YODA, TORSO, ROBE_LEGS), CHARS["yoda"][1], "saber")
CHARS["darklord"] = (put(build(DARKLORD, TORSO, ROBE_LEGS), [(10, 14, "!"), (11, 14, "Z"), (12, 14, "y")]),
                     CHARS["darklord"][1], "saber")
CHARS["emperor"] = (build(HOOD, TORSO, ROBE_LEGS), CHARS["emperor"][1], "force")
CHARS["princess"] = (build(PRINCESS, TORSO, ROBE_LEGS), CHARS["princess"][1], "gun")
# The knight's leg row uses robe legs.
CHARS["knight"] = (build(HOOD, TORSO, ROBE_LEGS), CHARS["knight"][1], "saber")
CHARS["wookiee"] = (put(CHARS["wookiee"][0], [(9, 12, "q"), (10, 13, "q"), (11, 14, "q"), (12, 15, "q"), (13, 16, "q")]),
                    {**CHARS["wookiee"][1], "q": "#2a2a30"}, "bow")
CHARS["sith"] = (build(HOOD, TORSO, ROBE_LEGS), CHARS["sith"][1], "saber")

SABER = {"knight": ("#4aa8ff", "#c8e6ff"), "sith": ("#ff2a2a", "#ffc0c0"), "darklord": ("#ff2a2a", "#ffc0c0"), "yoda": ("#5ae05a", "#d0ffd0")}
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
    "darklord": {"N": "#8a8f9a", "v": "#1b1b22", "q": "#55585f", "T": "#2a2a30", "A": "#2a2a30"},
    "emperor": {"H": "#8a1a1a", "A": "#8a1a1a", "T": "#6a1010", "L": "#8a1a1a"},
    "princess": {"T": "#b8a8d8", "A": "#a898c8", "L": "#b8a8d8", "h": "#2a1a10"},
    "ewok": {"E": "#d8d0c0", "F": "#4a3a2a", "T": "#4a3a2a", "A": "#3a2a1a"},
    "balldroid": {"O": "#2a2a30", "W": "#3a3a42", "P": "#d8402a"},
    "powerdroid": {"G": "#a8603a", "P": "#6a3a20"},
    "yoda": {"T": "#ece6d8", "A": "#c8c0b0", "L": "#c8c0b0", "R": "#ece6d8", "saber": ("#4aa8ff", "#c8e6ff")},
    "mandalorian": {"G": "#d8b040", "g": "#a8801a", "T": "#d8b040"},
    "gungan": {"Q": "#7a9ac8", "q": "#5a7aa8", "A": "#7a9ac8", "j": "#7a9ac8", "B": "#5a7aa8", "T": "#6a5a8a"},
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
    elif kind == "force":
        pal.setdefault("U", "#6ab8ff")
        out["base"] = rows
        out["work"] = put(rows, FORCE_ARM + FORCE_1)
        out["work-2"] = put(rows, FORCE_ARM + FORCE_2)
        idle_extra = ZZZ
    else:  # droids: lights
        pal.update({"R": "#ff3b30", "U": "#6ab8ff"})
        out["base"] = rows
        out["work"] = swap(rows, "k", "R")
        out["work-2"] = swap(swap(rows, "k", "U"), "P", "U")
        idle_extra = ZZZ
    if kind == "lights":
        out["fix"] = put(rows, ASTRO_FIX)
        out["fix-2"] = put(rows, ASTRO_FIX + ASTRO_SPARK)
        out["help"] = put(swap(rows, "k", "R"), ASTRO_HELP)
        out["help-2"] = put(rows, ASTRO_HELP[:-1] + [(18, 8, "y")])
    else:
        out["fix"] = put(rows, FIX)
        out["fix-2"] = put(rows, FIX + FIX_SPARK)
        out["help"] = put(rows, ARM_RIGHT_UP + [(18, 7, "j"), (19, 7, "j"), (19, 8, "j"), (18, 6, "o"), (19, 6, "o")])
        out["help-2"] = put(rows, WAVE)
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
    pose_names = ["", "-work", "-work-2", "-idle", "-idle-2", "-blocked", "-done", "-fix", "-fix-2", "-help", "-help-2"]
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
