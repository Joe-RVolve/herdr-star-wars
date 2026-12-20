"""Draws the two backdrops and the layout preview.

- day.png: a desert planet under twin suns (light theme).
- night.png: the jump to hyperspace (dark theme).
The hangar mod swaps them when the appearance changes.
Run: python3 tools/backdrop.py
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from png import write_png  # noqa: E402
import sprites  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
W, H = 2400, 1400


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


class Canvas:
    def __init__(self, w, h, color=(0, 0, 0)):
        self.w, self.h = w, h
        self.buf = bytearray(bytes(color) * (w * h))

    def get(self, x, y):
        i = (y * self.w + x) * 3
        return self.buf[i], self.buf[i + 1], self.buf[i + 2]

    def set(self, x, y, c):
        i = (y * self.w + x) * 3
        self.buf[i:i + 3] = bytes(c)

    def blend(self, x, y, c, a):
        if 0 <= x < self.w and 0 <= y < self.h and a > 0:
            self.set(x, y, mix(self.get(x, y), c, min(1.0, a)))

    def rows(self):
        out = []
        for y in range(self.h):
            row = self.buf[y * self.w * 3:(y + 1) * self.w * 3]
            rgba = bytearray(self.w * 4)
            rgba[0::4], rgba[1::4], rgba[2::4] = row[0::3], row[1::3], row[2::3]
            rgba[3::4] = b"\xff" * self.w
            out.append(bytes(rgba))
        return out


def fill_poly(c, pts, color, a=1.0):
    """Scanline fill of a polygon given in pixels."""
    ys = [p[1] for p in pts]
    for y in range(max(0, int(min(ys))), min(c.h, int(max(ys)) + 1)):
        xs = []
        n = len(pts)
        for i in range(n):
            (x1, y1), (x2, y2) = pts[i], pts[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for k in range(0, len(xs) - 1, 2):
            for x in range(max(0, int(xs[k])), min(c.w, int(xs[k + 1]) + 1)):
                c.blend(x, y, color, a)


def fill_ellipse(c, cx, cy, rx, ry, color, a=1.0, top_only=False):
    for y in range(int(cy - ry), int(cy + (0 if top_only else ry)) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                c.blend(x, y, color, a)


def line(c, x0, y0, x1, y1, color, a, width=1):
    steps = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for i in range(steps):
        t = i / max(1, steps - 1)
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        for dx in range(width):
            for dy in range(width):
                c.blend(int(x) + dx, int(y) + dy, color, a)


def rect(c, x0, y0, x1, y1, color, a=1.0):
    fill_poly(c, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], color, a)


def shaded_dome(c, cx, cy, rx, ry, base, light, dark_side):
    """A dome lit from the left: bright on the sun side, shaded away from it."""
    for y in range(int(cy - ry), int(cy) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            nx, ny = (x - cx) / rx, (y - cy) / ry
            if nx * nx + ny * ny <= 1:
                t = (nx + 1) / 2
                col = mix(light, base, min(1.0, t * 1.6)) if t < 0.62 else mix(base, dark_side, (t - 0.62) / 0.38)
                c.blend(x, y, col, 1.0)


def arch(c, x0, x1, y_bottom, height, color, a=1.0):
    r = (x1 - x0) / 2
    rect(c, x0, y_bottom - height + r, x1, y_bottom, color, a)
    fill_ellipse(c, x0 + r, y_bottom - height + r, r, r, color, a, top_only=True)


def day(w=W, h=H, s=1.0):
    """A desert spaceport street at dusk: adobe walls and domes, arched doors, rooftop
    antennas and vaporators, a pod and a droid, long shadows on the sand. Kept light so
    dark text stays readable over it."""
    c = Canvas(w, h)
    sky = [(0.0, rgb("#e6d6c8")), (0.35, rgb("#f0dcc0")), (0.62, rgb("#f6d2a0")), (0.75, rgb("#f4c892"))]
    ground_y = 0.80 * h
    for y in range(h):
        f = y / h
        if y >= ground_y:
            col = mix(rgb("#ecd2b0"), rgb("#e2c098"), (y - ground_y) / (h - ground_y))
        else:
            col = sky[-1][1]
            for (f0, c0), (f1, c1) in zip(sky, sky[1:]):
                if f0 <= f <= f1:
                    col = mix(c0, c1, (f - f0) / (f1 - f0))
                    break
        c.buf[y * w * 3:(y + 1) * w * 3] = bytes(col) * w
    # Twin suns low on the left, their light raking across the street.
    for sx, sy, r, core, glow in ((0.10, 0.50, 52, "#fff4dc", "#ffd894"), (0.165, 0.56, 32, "#ffd8a8", "#ffa868")):
        cx, cy, rr = int(sx * w), int(sy * h), r * s
        reach = rr * 6
        for y in range(max(0, int(cy - reach)), min(h, int(cy + reach))):
            for x in range(max(0, int(cx - reach)), min(w, int(cx + reach))):
                d = math.hypot(x - cx, y - cy)
                if d <= rr:
                    c.blend(x, y, rgb(core), 0.97)
                elif d < reach:
                    c.blend(x, y, rgb(glow), 0.45 * (1 - (d - rr) / (reach - rr)) ** 2.2)
    G = ground_y
    haze = rgb("#e4c8a8")
    # Far town in the haze: domes, towers and thin spires.
    for fx, r, tower in ((0.62, 60, 0), (0.70, 40, 150), (0.76, 70, 0), (0.84, 24, 260), (0.88, 50, 0),
                         (0.93, 18, 330), (0.97, 44, 120), (0.30, 50, 0), (0.36, 22, 200)):
        px = fx * w
        base_y = G - 120 * s
        if tower:
            rect(c, px - r * s * 0.5, base_y - tower * s, px + r * s * 0.5, base_y + 2, haze, 0.9)
            fill_ellipse(c, px, base_y - tower * s, r * s * 0.5, r * s * 0.4, haze, 0.9, top_only=True)
            line(c, px, base_y - tower * s - r * s * 0.4, px, base_y - tower * s - r * s * 0.4 - 60 * s, haze, 0.9, max(1, int(3 * s)))
        else:
            fill_ellipse(c, px, base_y, r * s, r * s * 0.7, haze, 0.9, top_only=True)
    rect(c, 0, G - 122 * s, w, G, haze, 0.55)
    # Vaporators and antennas behind the roofs.
    pole = rgb("#b89070")
    for vx, tall in ((0.27, 330), (0.56, 300), (0.585, 260), (0.48, 380)):
        px, top = vx * w, G - tall * s
        rect(c, px - 3 * s, top, px + 3 * s, G - 150 * s, pole, 0.95)
        for k, half in ((0.2, 14), (0.45, 10), (0.7, 16)):
            yy = top + (tall - 150) * s * k
            rect(c, px - half * s, yy, px + half * s, yy + 5 * s, pole, 0.95)

    wall, wall_lit, wall_dark = rgb("#e6c49c"), rgb("#f4dcb8"), rgb("#cfa47a")
    door, trim = rgb("#a87c58"), rgb("#d8b08a")

    def block(x0, x1, top, lit_face=0.12):
        rect(c, x0, top, x1, G, wall)
        rect(c, x0, top, x0 + (x1 - x0) * lit_face, G, wall_lit)
        rect(c, x0, top, x1, top + 10 * s, trim)
        # Weathering: a darker band along the foot of the wall.
        for y in range(int(G - 30 * s), int(G)):
            for x in range(int(x0), int(x1)):
                c.blend(x, y, wall_dark, 0.35 * (y - (G - 30 * s)) / (30 * s))

    # Left: a small dome and a low wall.
    shaded_dome(c, 0.05 * w, G, 150 * s, 170 * s, wall, wall_lit, wall_dark)
    block(0.07 * w, 0.20 * w, G - 230 * s)
    arch(c, 0.115 * w, 0.145 * w, G, 150 * s, door)
    # Center-left: the tall block with the main arched doorway, a sign and a roof vent.
    block(0.19 * w, 0.43 * w, G - 380 * s, 0.08)
    arch(c, 0.28 * w, 0.33 * w, G - 10 * s, 250 * s, wall_dark)
    arch(c, 0.29 * w, 0.32 * w, G, 220 * s, door)
    rect(c, 0.285 * w, G - 290 * s, 0.325 * w, G - 262 * s, rgb("#f8ecd8"))
    rect(c, 0.215 * w, G - 440 * s, 0.26 * w, G - 380 * s, wall_dark)
    for k in range(5):
        rect(c, 0.22 * w, G - (430 - k * 11) * s, 0.255 * w, G - (426 - k * 11) * s, wall)
    rect(c, 0.37 * w, G - 300 * s, 0.395 * w, G - 270 * s, door)
    line(c, 0.40 * w, G - 380 * s, 0.40 * w, G - 520 * s, pole, 0.95, max(1, int(3 * s)))
    line(c, 0.39 * w, G - 500 * s, 0.41 * w, G - 500 * s, pole, 0.95, max(1, int(3 * s)))
    # Center-right: the great dome with a box room on its shoulder, a door and a grille.
    rect(c, 0.585 * w, G - 470 * s, 0.645 * w, G - 280 * s, wall_dark)
    rect(c, 0.59 * w, G - 465 * s, 0.64 * w, G - 285 * s, wall)
    for k in range(4):
        rect(c, 0.598 * w, G - (450 - k * 18) * s, 0.632 * w, G - (444 - k * 18) * s, wall_dark)
    shaded_dome(c, 0.55 * w, G, 260 * s, 400 * s, wall, wall_lit, wall_dark)
    block(0.43 * w, 0.47 * w, G - 200 * s)
    arch(c, 0.61 * w, 0.64 * w, G, 190 * s, door)
    for k in range(6):
        rect(c, 0.55 * w, G - (250 - k * 16) * s, 0.585 * w, G - (244 - k * 16) * s, wall_dark)
    # Right: a lower block with boxes and a cylinder tank beside it.
    block(0.66 * w, 0.80 * w, G - 250 * s, 0.1)
    arch(c, 0.70 * w, 0.725 * w, G, 160 * s, door)
    rect(c, 0.76 * w, G - 200 * s, 0.785 * w, G - 170 * s, door)
    shaded_dome(c, 0.86 * w, G, 90 * s, 110 * s, wall, wall_lit, wall_dark)
    rect(c, 0.91 * w, G - 150 * s, 0.98 * w, G, wall_dark)
    rect(c, 0.915 * w, G - 145 * s, 0.975 * w, G, wall)
    # Long shadows stretching right, away from the suns.
    shadow = rgb("#c49a74")
    for x0, x1 in ((0.07, 0.20), (0.19, 0.43), (0.43, 0.81), (0.66, 0.80)):
        fill_poly(c, [(x0 * w, G), (x1 * w, G), (x1 * w + 180 * s, G + 70 * s), (x0 * w + 180 * s, G + 70 * s)], shadow, 0.18)
    # The pod in the street: a banded sphere on short legs.
    pcx, pcy, pr = 0.50 * w, G + 30 * s, 95 * s
    fill_ellipse(c, pcx + 120 * s, G + 70 * s, 170 * s, 22 * s, shadow, 0.45)
    shaded_dome(c, pcx, pcy - 10 * s, pr, pr * 0.95, rgb("#ece0d0"), rgb("#fbf4ea"), rgb("#c8b8a4"))
    for y in range(int(pcy - 10 * s), int(pcy + pr * 0.55)):
        dy = (y - (pcy - 10 * s)) / (pr * 0.95)
        half = pr * math.sqrt(max(0.0, 1 - dy * dy))
        for x in range(int(pcx - half), int(pcx + half) + 1):
            band = int((x - pcx + pr) / (14 * s)) % 2
            c.blend(x, y, rgb("#d8c4a8") if band else rgb("#b89a7a"), 0.95)
    fill_ellipse(c, pcx + 25 * s, pcy - 45 * s, 26 * s, 22 * s, rgb("#8a7a6a"), 0.95)
    rect(c, pcx - 60 * s, pcy - 30 * s, pcx - 20 * s, pcy - 18 * s, rgb("#c0503a"), 0.8)
    for lx in (-50, 40):
        rect(c, pcx + lx * s, pcy + pr * 0.5, pcx + (lx + 10) * s, pcy + pr * 0.75, rgb("#8a7a6a"))
    # An astromech droid on the left, and a second one by the right wall.
    for dx, scale in ((0.135 * w, 1.0), (0.83 * w, 0.75)):
        ds = s * scale
        fill_ellipse(c, dx + 50 * ds, G + 40 * ds, 70 * ds, 10 * ds, shadow, 0.45)
        rect(c, dx - 26 * ds, G - 70 * ds, dx + 26 * ds, G, rgb("#d8d4cc"))
        rect(c, dx - 16 * ds, G - 55 * ds, dx + 16 * ds, G - 40 * ds, rgb("#5a7aa8"))
        shaded_dome(c, dx, G - 70 * ds, 26 * ds, 24 * ds, rgb("#d8dce4"), rgb("#f4f6fa"), rgb("#a8acb8"))
        fill_ellipse(c, dx + 4 * ds, G - 80 * ds, 5 * ds, 5 * ds, rgb("#2a2a30"))
        for sx in (-34, 26):
            rect(c, dx + sx * ds, G - 60 * ds, dx + (sx + 8) * ds, G + 4 * ds, rgb("#c8c4bc"))
    # Pebbles and grit on the street.
    rnd = random.Random(5)
    for _ in range(int(900 * s)):
        x, y = rnd.randrange(w), int(G + rnd.random() ** 0.7 * (h - G - 2))
        r = rnd.choice((1, 1, 2, 3)) * max(1, int(s * 1.5)) if s >= 0.5 else 1
        fill_ellipse(c, x, y, r, r * 0.7, rgb("#c8a682") if rnd.random() < 0.6 else rgb("#f6e6cc"), 0.6)
    return c


def night(w=W, h=H, s=1.0, seed=11):
    """The jump to hyperspace: streaks rushing out from the center, faint where text sits."""
    c = Canvas(w, h)
    cx, cy = w * 0.5, h * 0.46
    far = math.hypot(w, h) / 2
    inner, outer = rgb("#0d1430"), rgb("#05070d")
    for y in range(h):
        for x in range(w):
            c.set(x, y, mix(inner, outer, min(1.0, math.hypot(x - cx, y - cy) / far) ** 0.7))
    rnd = random.Random(seed)
    for _ in range(int(1100 * (s if s < 1 else 1))):
        ang = rnd.random() * math.tau
        r0 = far * (0.08 + rnd.random() ** 1.6 * 0.7)
        r1 = r0 + far * (0.12 + rnd.random() * 0.5)
        color = mix((255, 255, 255), rgb(rnd.choice(["#9cc8ff", "#c8dcff", "#7aa8ff"])), rnd.random())
        peak = 0.25 + rnd.random() * 0.55
        width = 1 if rnd.random() < 0.7 else 2
        steps = int((r1 - r0) / max(0.6, 0.6 / s))
        for i in range(steps):
            t = i / max(1, steps)
            r = r0 + (r1 - r0) * t
            # Fainter near the middle, brighter as it rushes out; tapered at both ends.
            a = peak * (r / far) ** 1.2 * math.sin(math.pi * t) ** 0.6
            x, y = int(cx + math.cos(ang) * r), int(cy + math.sin(ang) * r)
            for dx in range(width):
                c.blend(x + dx, y, color, a)
    return c


def bay(w=2400, h=260):
    """The hangar bay strip: steel wall, ribs, ceiling lights and a marked deck."""
    c = Canvas(w, h)
    floor = int(h * 0.94)  # deck kept to the bottom edge, under the labels and progress bars
    for y in range(h):
        col = mix(rgb("#2c313c"), rgb("#1f232b"), y / floor) if y < floor else mix(rgb("#3a3f4a"), rgb("#2e323b"), (y - floor) / (h - floor))
        c.buf[y * w * 3:(y + 1) * w * 3] = bytes(col) * w
    for x in range(0, w, 140):                       # wall ribs
        for y in range(0, floor):
            for dx in range(10):
                c.blend(x + dx, y, rgb("#383e4a") if dx < 7 else rgb("#191c22"), 0.9)
    for y in (int(h * 0.30), int(h * 0.55)):          # panel seams
        for x in range(w):
            c.blend(x, y, rgb("#171a20"), 0.7)
    for x in range(70, w, 280):                       # ceiling lights and their glow
        for y in range(0, 10):
            for dx in range(-36, 36):
                c.blend(x + dx, y, rgb("#cfe4ff"), 0.85)
        for y in range(10, 90):
            for dx in range(-70, 70):
                c.blend(x + dx, y, rgb("#8fb4d8"), 0.10 * (1 - (y - 10) / 80) * (1 - abs(dx) / 70))
    for x in range(w):                                # hazard edge on the deck
        for y in range(floor, floor + 6):
            c.set(x, y, rgb("#d8a830") if ((x + y) // 14) % 2 == 0 else rgb("#22252c"))
    return c


if __name__ == "__main__":
    out = os.path.join(ROOT, "backgrounds", "star-wars")
    os.makedirs(out, exist_ok=True)
    # Versioned names: Herdr caches pictures by path, so a redrawn scene needs a new name.
    for name, make in (("day-town", day), ("night", night)):
        img = make()
        write_png(os.path.join(out, f"{name}.png"), W, H, img.rows())
        print("ok", name, file=sys.stderr)
    strip = bay()
    write_png(os.path.join(out, "bay-2.png"), strip.w, strip.h, strip.rows())
    print("ok bay", file=sys.stderr)
    # Preview: night on the left half, day on the right, the cast in front.
    pw, ph = 480, 300
    pre = Canvas(pw, ph)
    n, d = night(pw, ph, s=pw / W), day(pw, ph, s=pw / W)
    for y in range(ph):
        for x in range(pw):
            pre.set(x, y, n.get(x, y) if x < pw // 2 else d.get(x, y))
    table = sprites.all_sprites()
    lineup = ["sith-work", "trooper", "astromech-work", "knight-work-2", "pilot-work-2", "smuggler", "wookiee", "protocol", "hunter"]
    x0 = (pw - len(lineup) * 50) // 2
    for k, key in enumerate(lineup):
        grid, pal = table[key]
        for gy, row in enumerate(grid):
            for gx, ch in enumerate(row):
                if ch != ".":
                    for sy in range(2):
                        for sx in range(2):
                            pre.set(x0 + k * 50 + gx * 2 + sx, 200 + gy * 2 + sy, rgb(pal[ch]))
    write_png(os.path.join(ROOT, "layouts", "star-wars.png"), pw, ph, pre.rows())
    print("ok preview", file=sys.stderr)
