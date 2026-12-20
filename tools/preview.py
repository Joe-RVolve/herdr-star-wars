"""Draws preview.png for the Herdr gallery: a clean demo of the layout, made from the
layout's own art (no real terminals, names or text). Run: python3 tools/preview.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from png import write_png  # noqa: E402
import backdrop  # noqa: E402
import sprites  # noqa: E402
import ships  # noqa: E402
from backdrop import Canvas, rgb, mix  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
PW, PH = 1600, 1000
SIDE = 300
BAY_H = 200


def stamp(c, grid, pal, x0, y0, scale):
    for gy, row in enumerate(grid):
        for gx, ch in enumerate(row):
            if ch == ".":
                continue
            col = rgb(pal[ch])
            for sy in range(scale):
                for sx in range(scale):
                    x, y = x0 + gx * scale + sx, y0 + gy * scale + sy
                    if 0 <= x < c.w and 0 <= y < c.h:
                        c.set(x, y, col)


def rect(c, x0, y0, x1, y1, col, a=1.0):
    for y in range(max(0, y0), min(c.h, y1)):
        for x in range(max(0, x0), min(c.w, x1)):
            c.blend(x, y, col, a)


def paste(c, src, x0, y0):
    for y in range(src.h):
        c.buf[((y0 + y) * c.w + x0) * 3:((y0 + y) * c.w + x0 + src.w) * 3] = src.buf[y * src.w * 3:(y + 1) * src.w * 3]


THEMES = {
    "day": {"bg": "#f3ead8", "side": "#efe4cf", "list": "#d8ccb4", "ink": "#5a4a3a", "idle": "#b8ae9c", "veil": "#f3ead8"},
    "night": {"bg": "#0c0e14", "side": "#11141c", "list": "#2a2f3c", "ink": "#c8ccd8", "idle": "#4a4f5c", "veil": "#0c0e14"},
}


def main(mode="day"):
    th = THEMES[mode]
    c = Canvas(PW, PH, rgb(th["bg"]))
    table = sprites.all_sprites()
    # Sidebar: the Hangar, all 15 characters in their poses.
    rect(c, 0, 0, SIDE, PH, rgb(th["side"]))
    cast = ["protocol-work", "pilot", "hunter-idle", "knight-work-2", "princess", "astromech-work", "powerdroid",
            "smuggler-done", "wookiee-work", "trooper-blocked", "emperor-work", "sith-idle", "ewok-work-2",
            "darklord-work", "balldroid", "yoda-work-2", "mandalorian-idle", "gungan-work"]
    for i, key in enumerate(cast):
        grid, pal = table[key]
        x, y = 24 + (i % 5) * 54, 50 + (i // 5) * 66
        stamp(c, grid, pal, x, y, 2)
        bar = {"blocked": "#c8501a", "done": "#3a8a4a", "work": "#2f5fb8"}
        tone = next((v for k, v in bar.items() if k in key), th["idle"])
        rect(c, x + 12, y + 52, x + 36, y + 56, rgb(tone))
    for k in range(7):  # list rows below, as plain bars
        rect(c, 24, 340 + k * 44, 24 + 180 - (k * 23) % 70, 352 + k * 44, rgb(th["list"]))
    # Main: the day scene behind see-through terminals.
    make = backdrop.day if mode == "day" else backdrop.night
    scene = make(PW - SIDE, PH - BAY_H, s=(PW - SIDE) / backdrop.W * 1.4)
    paste(c, scene, SIDE, BAY_H)
    rect(c, SIDE, BAY_H, PW, PH, rgb(th["veil"]), 0.2)
    rect(c, SIDE, BAY_H, PW, BAY_H + 40, rgb(th["side"]), 0.85)
    for k, wdt in enumerate((420, 610, 380, 700, 300, 520)):  # terminal lines, no real text
        rect(c, SIDE + 30, BAY_H + 80 + k * 34, SIDE + 30 + wdt, BAY_H + 94 + k * 34, rgb(th["ink"]), 0.55)
    # Top: the Hangar Bay strip, one bay per state.
    strip = backdrop.bay(PW - SIDE, BAY_H)
    paste(c, strip, SIDE, 0)
    bays = [("trooper", "help-2", 2, "#ff5a4a", 0.30), ("yoda", "fix-2", 3, "#6ab8ff", 0.55),
            ("darklord", "fix", 2, "#6ab8ff", 0.40), ("emperor", "done", 5, "#7ad08a", 1.0),
            ("mandalorian", "fix-2", 1, "#6ab8ff", 0.15), ("sith", "fix", 4, "#6ab8ff", 0.80)]
    bw = (PW - SIDE - 20) // len(bays)
    for i, (hero, pose, stage, color, prog) in enumerate(bays):
        x0 = SIDE + 14 + i * bw
        grid = ships.stage_grid(ships.SHIP_OF[hero], stage)
        stamp(c, grid, {**ships.COLORS, "p": ships.STRIPE[hero]}, x0 + 50, 40 if stage == 5 else 56, 4)
        g, pal = table[f"{hero}-{pose}"]
        stamp(c, g, pal, x0, 64, 3)
        if pose.startswith("help"):
            for y in range(36, 60):
                for x in range(x0 + 36, x0 + 60):
                    if (x - x0 - 48) ** 2 + (y - 48) ** 2 <= 144:
                        c.set(x, y, rgb("#ff5a4a"))
            rect(c, x0 + 46, 41, x0 + 50, 51, rgb("#ffffff"))
            rect(c, x0 + 46, 53, x0 + 50, 56, rgb("#ffffff"))
            for y in range(4, BAY_H - 16):  # red border
                for x in (x0 - 6, x0 - 5, x0 + bw - 12, x0 + bw - 11):
                    c.set(x, y, rgb("#ff5a4a"))
            for x in range(x0 - 6, x0 + bw - 10):
                for y in (4, 5, BAY_H - 17, BAY_H - 16):
                    c.set(x, y, rgb("#ff5a4a"))
        rect(c, x0, 150, x0 + bw - 70, 156, rgb("#55596a"))
        rect(c, x0, 150, x0 + int((bw - 70) * prog), 156, rgb(color))
        rect(c, x0, 132, x0 + 70, 140, rgb("#c8ccd8"), 0.8)
    name = "preview.png" if mode == "day" else "preview-night.png"
    write_png(os.path.join(ROOT, name), PW, PH, c.rows())
    print("ok", name, file=sys.stderr)


if __name__ == "__main__":
    main("day")
    main("night")
