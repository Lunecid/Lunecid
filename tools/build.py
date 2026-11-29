#!/usr/bin/env python3
"""Draws the pixel-art SVGs used by the profile README.

Run from the repository root:  python tools/build.py

Everything is drawn on a small unit grid (one unit = one "dot") and shown at
twice that size, so a 420-unit-wide screen is 840 px wide in the README.
Text uses the 5x7 bitmap font defined below; no font file is needed.
To change what a screen says, edit the content in the functions at the bottom
and run the script again.
"""
from __future__ import annotations

import math
import random
from contextlib import contextmanager
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"

# Palette: moonlight over a night sky, after Van Gogh's The Starry Night.
BG, PANEL, FRAME = "#0A0D17", "#121829", "#222A40"
HAIR = "#2A3552"                                   # hairlines
TEXT, MUTED, WHITE = "#E4E9F2", "#8C96AB", "#F7F9FC"
ACCENT, ACCENT_D = "#EADFAE", "#4A5C8A"            # moonlight cream, and the steel blue it casts
GOLD, GOLD_L, GOLD_D = "#E6BA57", "#F7E2A6", "#8C6A24"
BRONZE, BRONZE_L, BRONZE_D = "#BF8A58", "#E0B88F", "#75502A"
# Night-sky brush strokes, darkest first. The dim set sits behind text; the vivid set is for the portrait.
NIGHT = ["#0F1524", "#121C33", "#162646", "#1C335E", "#27477F", "#3560A0"]
NIGHT_VIVID = ["#101A3A", "#162758", "#1D3676", "#274A96", "#3C68B4", "#6C93CC"]
HALO = ["#2E2C1C", "#4A4520", "#7A6A22", "#B8941C"]
HALO_VIVID = ["#5A5426", "#8A7A2A", "#C9A227", "#F5B301", "#FFE07A"]

# 5x7 bitmap font. Each glyph is seven rows; each row is a 5-bit number (16 = leftmost dot).
FONT = {
    " ": [0, 0, 0, 0, 0, 0, 0],
    "A": [14, 17, 17, 31, 17, 17, 17], "B": [30, 17, 17, 30, 17, 17, 30],
    "C": [14, 17, 16, 16, 16, 17, 14], "D": [30, 17, 17, 17, 17, 17, 30],
    "E": [31, 16, 16, 30, 16, 16, 31], "F": [31, 16, 16, 30, 16, 16, 16],
    "G": [14, 17, 16, 23, 17, 17, 15], "H": [17, 17, 17, 31, 17, 17, 17],
    "I": [14, 4, 4, 4, 4, 4, 14], "J": [7, 2, 2, 2, 2, 18, 12],
    "K": [17, 18, 20, 24, 20, 18, 17], "L": [16, 16, 16, 16, 16, 16, 31],
    "M": [17, 27, 21, 21, 17, 17, 17], "N": [17, 25, 21, 19, 17, 17, 17],
    "O": [14, 17, 17, 17, 17, 17, 14], "P": [30, 17, 17, 30, 16, 16, 16],
    "Q": [14, 17, 17, 17, 21, 18, 13], "R": [30, 17, 17, 30, 20, 18, 17],
    "S": [15, 16, 16, 14, 1, 1, 30], "T": [31, 4, 4, 4, 4, 4, 4],
    "U": [17, 17, 17, 17, 17, 17, 14], "V": [17, 17, 17, 17, 17, 10, 4],
    "W": [17, 17, 17, 21, 21, 27, 17], "X": [17, 17, 10, 4, 10, 17, 17],
    "Y": [17, 17, 10, 4, 4, 4, 4], "Z": [31, 1, 2, 4, 8, 16, 31],
    "0": [14, 17, 19, 21, 25, 17, 14], "1": [4, 12, 4, 4, 4, 4, 14],
    "2": [14, 17, 1, 2, 4, 8, 31], "3": [30, 1, 1, 14, 1, 1, 30],
    "4": [2, 6, 10, 18, 31, 2, 2], "5": [31, 16, 30, 1, 1, 17, 14],
    "6": [6, 8, 16, 30, 17, 17, 14], "7": [31, 1, 2, 4, 8, 8, 8],
    "8": [14, 17, 17, 14, 17, 17, 14], "9": [14, 17, 17, 15, 1, 2, 12],
    ".": [0, 0, 0, 0, 0, 12, 12], ",": [0, 0, 0, 0, 12, 4, 8],
    ":": [0, 12, 12, 0, 12, 12, 0], "-": [0, 0, 0, 14, 0, 0, 0],
    "+": [0, 4, 4, 31, 4, 4, 0], "/": [1, 1, 2, 4, 8, 16, 16],
    "'": [4, 4, 8, 0, 0, 0, 0], "!": [4, 4, 4, 4, 4, 0, 4],
    "(": [2, 4, 8, 8, 8, 4, 2], ")": [8, 4, 2, 2, 2, 4, 8],
    "~": [0, 0, 8, 21, 2, 0, 0],
    "·": [0, 0, 0, 6, 6, 0, 0],            # middle dot
    "×": [0, 17, 10, 4, 10, 17, 0],        # multiplication sign
    "→": [0, 4, 2, 31, 2, 4, 0],
    "▶": [16, 24, 28, 30, 28, 24, 16],     # menu cursor
    "★": [4, 4, 31, 14, 14, 27, 17],
}

# Icons. '.' is empty; every other letter is looked up in a palette.
PAL = {"T": TEXT, "W": WHITE, "M": MUTED, "L": ACCENT, "D": ACCENT_D, "G": GOLD, "w": GOLD_L, "g": GOLD_D, "F": FRAME}
PAL_BRONZE = {**PAL, "G": BRONZE, "w": BRONZE_L, "g": BRONZE_D}

SWORDS = ["T.........T", "TT.......TT", ".TT.....TT.", "..TT...TT..", "...TT.TT...", "....TTT....",
          "...TT.TT...", "G.TT...TT.G", "GGT.....TGG", ".GG.....GG.", "G.G.....G.G"]
SHIELD = ["LLLLLLLLLLL", "L.........L", "L....G....L", "L....G....L", "L....G....L", "L....G....L",
          ".L.......L.", ".L...G...L.", "..L.....L..", "...LL.LL...", ".....L....."]
SCOOTER = [".......TTT.", "........T..", "........T..", ".......T...", ".......T...", "......T....",
           "TTTTTTT....", ".LL....LL..", "L..L..L..L.", "L..L..L..L.", ".LL....LL.."]
PIN = ["...GGGGG...", "..GGGGGGG..", ".GGG...GGG.", ".GG.....GG.", ".GG.....GG.", ".GGG...GGG.",
       "..GGGGGGG..", "...GGGGG...", "....GGG....", ".....G.....", "..........."]
TROPHY = ["..GGGGGGGGG..", "GGGwGGGGGGGGG", "G.GwGGGGGGG.G", "G.GwGGGGGGG.G", "G.GGGGGGGGG.G", ".GGGGGGGGGGG.",
          "...GGGGGGG...", "....GGGGG....", "......G......", "......G......", "....ggggg....", "...ggggggg..."]

STYLE = (
    "<style>"
    ".b{animation:b 1.2s steps(1,end) infinite}"
    ".t1{animation:t 3.1s steps(1,end) infinite}"
    ".t2{animation:t 4.3s steps(1,end) 1.3s infinite}"
    "@keyframes b{50%{opacity:0}}"
    "@keyframes t{0%,72%{opacity:1}80%{opacity:.2}88%{opacity:1}}"
    "@media (prefers-reduced-motion:reduce){.b,.t1,.t2{animation:none}}"
    "</style>"
)


def tw(s: str, scale: int = 1) -> int:
    """Width of a string in units."""
    return (len(s) * 6 - 1) * scale


def num(v: float) -> str:
    return f"{v:g}"


class Canvas:
    """Collects rectangles and writes them as one <path> per run of the same colour."""

    def __init__(self, w: int, h: int, title: str):
        self.w, self.h, self.title = w, h, title
        self.groups: list[tuple[str | None, list]] = [(None, [])]

    @property
    def ops(self) -> list:
        return self.groups[-1][1]

    @contextmanager
    def anim(self, cls: str):
        """Everything drawn inside goes into an animated group (b = blink, t1/t2 = twinkle)."""
        self.groups.append((cls, []))
        yield
        self.groups.append((None, []))

    def rect(self, x, y, w, h, color):
        if w <= 0 or h <= 0:
            return
        frag = f"M{num(x)} {num(y)}h{num(w)}v{num(h)}h{num(-w)}z"
        if self.ops and len(self.ops[-1]) == 2 and self.ops[-1][0] == color:
            self.ops[-1][1].append(frag)
        else:
            self.ops.append([color, [frag]])

    def stroke(self, color, d, width):
        """Horizontal runs drawn as one stroked path (much smaller than a rectangle per dot)."""
        self.ops.append([color, [d], width])

    def text(self, x, y, s, color, scale=1):
        for i, ch in enumerate(s):
            for r, bits in enumerate(FONT[ch]):
                run = None
                for b in range(6):
                    on = b < 5 and bits & (16 >> b)
                    if on and run is None:
                        run = b
                    elif not on and run is not None:
                        self.rect(x + (i * 6 + run) * scale, y + r * scale, (b - run) * scale, scale, color)
                        run = None
        return tw(s, scale)

    def bitmap(self, x, y, rows, pal, scale=1):
        assert len({len(r) for r in rows}) == 1, "bitmap rows must have the same length"
        for key in sorted({ch for row in rows for ch in row} - {"."}):
            for r, row in enumerate(rows):
                c = 0
                while c < len(row):
                    if row[c] != key:
                        c += 1
                        continue
                    e = c
                    while e < len(row) and row[e] == key:
                        e += 1
                    self.rect(x + c * scale, y + r * scale, (e - c) * scale, scale, pal[key])
                    c = e

    def box(self, x, y, w, h, line, fill=None, t=1):
        """Outlined box with one-dot notched corners."""
        if fill:
            self.rect(x + t, y + t, w - 2 * t, h - 2 * t, fill)
        self.rect(x + t, y, w - 2 * t, t, line)
        self.rect(x + t, y + h - t, w - 2 * t, t, line)
        self.rect(x, y + t, t, h - 2 * t, line)
        self.rect(x + w - t, y + t, t, h - 2 * t, line)

    def window(self, w, h):
        """The game window: a white 2-dot frame with a lime hairline inside."""
        self.box(0, 0, w, h, TEXT, BG, t=2)
        self.box(4, 4, w - 8, h - 8, HAIR)

    def tab(self, x, y, label, fg=BG, bg=ACCENT):
        w = tw(label) + 8
        self.rect(x, y, w, 11, bg)
        self.text(x + 4, y + 2, label, fg)
        return w

    def tag(self, x, y, label, color, filled=False):
        """Small label box. x is the RIGHT edge. Returns the left edge."""
        w = tw(label) + 8
        x0 = x - w
        if filled:
            self.rect(x0, y, w, 11, color)
            self.text(x0 + 4, y + 2, label, BG)
        else:
            self.box(x0, y, w, 11, color)
            self.text(x0 + 4, y + 2, label, color)
        return x0

    def dots(self, x, y, w, color=HAIR):
        for i in range(x, x + w, 4):
            self.rect(i, y, min(2, x + w - i), 1, color)

    def vdots(self, x, y, h, color=HAIR):
        for i in range(y, y + h, 4):
            self.rect(x, i, 1, min(2, y + h - i), color)

    def svg(self) -> str:
        animated = any(cls for cls, ops in self.groups if ops)
        parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
            f'width="{self.w * 2}" height="{self.h * 2}" role="img" aria-label="{self.title}">',
            f"<title>{self.title}</title>",
        ]
        if animated:
            parts.append(STYLE)
        for cls, ops in self.groups:
            if not ops:
                continue
            if cls:
                parts.append(f'<g class="{cls}">')
            for op in ops:
                d = "".join(op[1])
                if len(op) == 3:
                    parts.append(f'<path fill="none" stroke="{op[0]}" stroke-width="{op[2]}" d="{d}"/>')
                else:
                    parts.append(f'<path fill="{op[0]}" d="{d}"/>')
            if cls:
                parts.append("</g>")
        parts.append("</svg>")
        return "".join(parts) + "\n"

    def save(self, name: str):
        OUT.mkdir(exist_ok=True)
        (OUT / name).write_text(self.svg(), encoding="utf-8", newline="\n")


def sky(wc, hc, *, seed, swirls, stars, ramp, halo, level, step=3, dash=(3, 6)):
    """A night sky made of short dashes that follow a swirling flow, after Van Gogh's brushwork.

    Works on a grid of wc x hc cells and returns {(col, row): colour}.
    swirls: (col, row, radius, spin) whirlpools.  stars: (col, row, radius) centres the dashes circle around.
    level: 0..1 brightness, a number or a function of (col, row); it picks how far up the ramp a dash may go.
    """
    rnd = random.Random(seed)

    def flow(px, py):
        a = 0.45 * math.sin(px / 11 + 0.7) + 0.3 * math.sin(py / 6 + px / 23)
        vx, vy = math.cos(a), math.sin(a)
        for cx, cy, r, spin in swirls:
            dx, dy = px - cx, py - cy
            d = math.hypot(dx, dy) or 1e-6
            w = 5 * math.exp(-((d / (r * 1.5)) ** 2))
            vx += w * (-dy / d * spin - 0.22 * dx / d)
            vy += w * (dx / d * spin - 0.22 * dy / d)
        for cx, cy, r in stars:
            dx, dy = px - cx, py - cy
            d = math.hypot(dx, dy) or 1e-6
            w = 6 * math.exp(-((d / (r * 1.3)) ** 2))
            vx += w * -dy / d
            vy += w * dx / d
        n = math.hypot(vx, vy) or 1e-6
        return vx / n, vy / n

    def glow(px, py):
        return max((math.exp(-((math.hypot(px - cx, py - cy) / r) ** 2)) for cx, cy, r in stars), default=0.0)

    def pick(colors, t):
        return colors[max(0, min(len(colors) - 1, int(t * len(colors))))]

    seeds = [(gx + rnd.uniform(0, step), gy + rnd.uniform(0, step))
             for gy in range(0, hc, step) for gx in range(0, wc, step)]
    rnd.shuffle(seeds)
    grid = {}
    for px, py in seeds:
        lv = level(px, py) if callable(level) else level
        g = glow(px, py)
        if g > 0.22:
            color = pick(halo, g * (0.4 + 0.6 * lv) + rnd.uniform(-0.12, 0.12))
        else:
            color = pick(ramp, lv + rnd.uniform(-0.18, 0.18))
        for _ in range(rnd.randint(*dash)):
            cell = (math.floor(px), math.floor(py))
            if 0 <= cell[0] < wc and 0 <= cell[1] < hc:
                grid[cell] = color
            vx, vy = flow(px, py)
            px, py = px + vx, py + vy
    return grid


def paint(c: "Canvas", grid, x0, y0, order, size=2):
    """Draw a cell grid. Cells are `size` units; each run of same-coloured cells in a row is one stroke segment."""
    for color in order:
        rows = {}
        for (cx, cy), col in grid.items():
            if col == color:
                rows.setdefault(cy, []).append(cx)
        d = []
        for cy in sorted(rows):
            xs = sorted(rows[cy])
            start = prev = xs[0]
            end = None                      # right edge of the previous run in this row
            for cx in xs[1:] + [None]:
                if cx is not None and cx == prev + 1:
                    prev = cx
                    continue
                if end is None:
                    d.append(f"M{x0 + start * size} {num(y0 + cy * size + size / 2)}")
                else:
                    d.append(f"m{(start - end) * size} 0")
                d.append(f"h{(prev - start + 1) * size}")
                end = prev + 1
                start = prev = cx
        if d:
            c.stroke(color, "".join(d), size)


def backdrop(c: "Canvas", w, h, seed, focus=None):
    """A faint sky behind a window's content. `focus` (col, row) adds one soft swirl there."""
    wc, hc = (w - 12) // 2, (h - 12) // 2
    if focus:
        fx, fy = focus
        level = lambda px, py: 0.08 + 0.34 * math.exp(-(((px - fx) / 30) ** 2 + ((py - fy) / 20) ** 2))
        swirls = [(fx, fy, 8, 1)]
    else:
        level, swirls = 0.1, []
    paint(c, sky(wc, hc, seed=seed, swirls=swirls, stars=[], ramp=NIGHT, halo=HALO, level=level, step=4), 6, 6, NIGHT)


def star(c: "Canvas", x, y, core, arms, size=2):
    """A plus-shaped star; (x, y) is the top-left of its centre cell."""
    c.rect(x - size, y, size * 3, size, arms)
    c.rect(x, y - size, size, size * 3, arms)
    c.rect(x, y, size, size, core)


def moon(size: int = 22) -> list[str]:
    """A crescent moon: one disc with a second, offset disc cut out of it."""
    R = size / 2 - 0.5
    cx = cy = (size - 1) / 2
    r2, ox, oy = R * 0.86, cx + R * 0.46, cy - R * 0.20
    rows = []
    for y in range(size):
        row = ""
        for x in range(size):
            d1, d2 = math.hypot(x - cx, y - cy), math.hypot(x - ox, y - oy)
            if d1 > R or d2 <= r2:
                row += "."
            elif d1 > R - 1.4 and (x - cx) + (y - cy) > R * 0.35:
                row += "g"          # shaded lower rim
            elif d2 < r2 + 1.3 and y < cy + 1:
                row += "w"          # lit inner edge
            else:
                row += "G"
        rows.append(row)
    return rows


def portrait(c: Canvas, x, y, w, h):
    """A small Starry Night: crescent moon, swirling sky, a cypress, and a bar chart for the village."""
    c.rect(x, y, w, h, HAIR)
    c.rect(x + 1, y + 1, w - 2, h - 2, "#0C1330")
    ox, oy = x + 1, y + 1                       # the picture inside the border
    wc, hc = (w - 2) // 2, (h - 2) // 2         # in 2-unit cells
    stars = [(6, 6, 3.2), (15, 17, 2.4), (31, 33, 3.0), (20, 37, 2.2)]
    moon_at = (26.5, 12.5, 11)                  # the moon's halo behaves like a big star
    grid = sky(wc, hc, seed=11, swirls=[(10, 28, 6, 1)], stars=stars + [moon_at],
               ramp=NIGHT_VIVID, halo=HALO_VIVID, level=0.62, step=2)
    paint(c, grid, ox, oy, NIGHT_VIVID + HALO_VIVID)

    # hills, then the village as a rising bar chart
    for col in range(wc):
        top = round(hc - 20 + 2.2 * math.sin(col / 5.5 + 0.6) + 1.2 * math.sin(col / 2.3))
        c.rect(ox + col * 2, oy + top * 2, 2, (hc - top) * 2, "#0B1126")
    heights = [9, 15, 12, 21, 17, 27, 23, 33, 40]
    for i, bh in enumerate(heights):
        bx, by, last = x + 3 + i * 8, y + h - 1 - bh, i == len(heights) - 1
        c.rect(bx, by, 6, bh, ACCENT_D if last else "#18233F")
        c.rect(bx, by, 6, 1, ACCENT if last else "#6C93CC")
    for wx, wy in [(29, 104), (37, 110), (45, 98), (46, 108), (53, 104), (61, 94), (62, 106), (69, 100)]:
        c.rect(x + wx, y + wy, 1, 2, GOLD)      # lit windows

    # the cypress in the foreground
    for row in range(21, hc):
        half = 0.6 + (row - 21) * 0.095
        mid = 4.2 + 0.9 * math.sin(row / 3.4)
        left, right = max(0, round(mid - half)), round(mid + half)
        c.rect(ox + left * 2, oy + row * 2, (right - left + 1) * 2, 2, "#06100B")
        if row % 3 == 0 and right - left >= 2:
            c.rect(ox + (left + 1) * 2, oy + row * 2, 2, 2, "#14281C")

    # the crescent sits on a disc of dark sky so its shape reads inside the halo
    mcx, mcy, mr = 26.5, 12.5, 9.6
    for row in range(hc):
        half = mr * mr - (row + 0.5 - mcy) ** 2
        if half > 0:
            left, right = math.ceil(mcx - math.sqrt(half) - 0.5), math.floor(mcx + math.sqrt(half) - 0.5)
            c.rect(ox + left * 2, oy + row * 2, (right - left + 1) * 2, 2, "#13204A")
    c.bitmap(ox + 35, oy + 7, moon(18), {"G": "#F4E3A1", "w": "#FFF6D6", "g": "#D9A441"}, 2)
    for cls, (sx, sy, _r) in zip(("t1", "t2", "t1", "t2"), stars):
        with c.anim(cls):
            star(c, ox + sx * 2, oy + sy * 2, GOLD_L, GOLD)


# --------------------------------------------------------------------------- screens

def hero():
    W, H = 420, 212
    c = Canvas(W, H, "Player profile: Lunecid (Seongeun Baek), game data analyst and researcher")
    c.window(W, H)
    stars = [(160, 18, 5), (194, 20, 6), (176, 68, 5), (150, 39, 3.5)]
    grid = sky(204, 100, seed=7, swirls=[(176, 41, 12, 1), (197, 58, 6, -1)], stars=stars, ramp=NIGHT, halo=HALO,
               level=lambda px, py: 0.13 + 0.87 * math.exp(-(((px - 178) / 30) ** 2 + ((py - 40) / 36) ** 2)))
    paint(c, grid, 6, 6, NIGHT + HALO)
    for sx, sy, _r in stars:
        star(c, 6 + sx * 2, 6 + sy * 2, "#E8C24A", HALO[3])
    c.tab(12, 12, "PLAYER PROFILE")
    site = "LUNECID.GITHUB.IO"
    c.text(408 - tw(site), 14, site, MUTED)
    with c.anim("b"):
        c.text(408 - tw(site) - 9, 14, "▶", ACCENT)

    portrait(c, 12, 30, 76, 120)

    c.text(102, 32, "LUNECID", ACCENT_D, 5)
    c.text(100, 30, "LUNECID", ACCENT, 5)
    c.text(100, 74, "SEONGEUN BAEK", WHITE, 2)
    for i, (key, value) in enumerate([
        ("CLASS", "GAME DATA ANALYST"),
        ("GUILD", "PNU DATALAB"),
        ("STAGE", "M.S. → 2027.02"),
    ]):
        y = 98 + i * 18
        c.text(100, y + 7, key, MUTED)
        c.text(138, y, value, TEXT, 2)

    c.dots(12, 158, 396)
    with c.anim("b"):
        c.text(14, 166, "▶", ACCENT, 2)
    c.text(30, 166, "IEEE COG 2026 · ORAL · MADRID", WHITE, 2)
    c.text(14, 186, "★", GOLD, 2)
    c.text(30, 186, "TOP EXCELLENCE AWARD ×2", GOLD, 2)
    c.save("hero.svg")


def button(name: str, label: str, primary=False, cursor=False, w=100):
    c = Canvas(w, 22, label)
    c.rect(2, 20, w - 3, 2, ACCENT_D if primary else HAIR)   # the button's shadow
    c.box(0, 0, w, 20, ACCENT, ACCENT if primary else BG)
    ink = BG if primary else ACCENT
    full = ("▶ " + label) if cursor else label
    x = (w - tw(full)) // 2
    if cursor:
        with c.anim("b"):
            c.text(x, 6, "▶", ink)
        x += 12
    c.text(x, 6, label, ink)
    c.save(name)


def quest_log():
    W, H = 420, 142
    c = Canvas(W, H, "Quest log: research")
    c.window(W, H)
    backdrop(c, W, H, 21, focus=(178, 58))
    c.tab(12, 12, "QUEST LOG")
    c.text(408 - tw("RESEARCH"), 14, "RESEARCH", MUTED)

    c.bitmap(14, 34, SWORDS, PAL, 2)
    c.text(46, 32, "LOL ENGAGEMENT PREDICTION", WHITE, 2)
    c.text(46, 51, "IEEE COG 2026 · ORAL · FIRST AUTHOR", ACCENT)
    c.tag(408, 33, "CLEAR", ACCENT, filled=True)
    for i, (value, label) in enumerate([("206,442", "MATCHES"), ("~1M", "ENGAGEMENTS"), ("0.675", "HOLDOUT AUC")]):
        x = 46 + i * 123
        c.rect(x, 66, 116, 36, PANEL)
        c.rect(x, 66, 2, 36, GOLD)
        c.text(x + 9, 72, value, GOLD, 2)
        c.text(x + 9, 90, label, MUTED)

    c.dots(12, 110, 396)
    x0 = c.tag(51, 118, "  NOW", GOLD)
    with c.anim("b"):
        c.rect(x0 + 4, 121, 5, 5, GOLD)
    c.text(58, 120, "PUBG SURVIVAL MODELING  ·  M.S. THESIS", TEXT)
    c.save("quest-log.svg")


def trophy_room():
    W, H = 420, 130
    c = Canvas(W, H, "Trophy room: awards")
    c.window(W, H)
    backdrop(c, W, H, 22)
    c.tab(12, 12, "TROPHY ROOM")
    c.text(408 - tw("AWARDS"), 14, "AWARDS", MUTED)
    cols = [
        ("2025", PAL, GOLD, ["TOP EXCELLENCE AWARD", "MAYOR OF BUSAN AWARD", "BIG DATA CONTEST"]),
        ("2024", PAL_BRONZE, BRONZE, ["ENCOURAGEMENT AWARD", "5TH CDS BIG DATA", "COMPETITION"]),
        ("2024", PAL, GOLD, ["TOP EXCELLENCE AWARD", "MULTICAMPUS", "K-DIGITAL TRAINING"]),
    ]
    for i, (year, pal, color, lines) in enumerate(cols):
        cx = 78 + i * 132
        c.bitmap(cx - 19, 30, TROPHY, pal, 3)
        c.text(cx - tw(year, 2) // 2, 72, year, color, 2)
        for j, line in enumerate(lines):
            c.text(cx - tw(line) // 2, 92 + j * 10, line, TEXT if j == 0 else MUTED)
        if i:
            c.vdots(12 + i * 132, 30, 90)
    c.save("trophy-room.svg")


def strip(name: str, label: str, right: str):
    """A section header without a window: a lime tab, a dotted rule and a muted word."""
    W = 420
    c = Canvas(W, 13, label)
    w = c.tab(0, 1, label)
    rw = tw(right)
    c.dots(w + 6, 6, W - w - rw - 14, MUTED)
    c.text(W - rw, 3, right, MUTED)
    c.save(name)


def card(name: str, icon, title: str, tags: str, tag: str, tag_color: str):
    W, H = 420, 40
    c = Canvas(W, H, title.title())
    c.box(0, 0, W, H, ACCENT_D, BG)
    c.rect(0, 1, 2, H - 2, ACCENT)
    c.bitmap(12, 9, icon, PAL, 2)
    c.text(44, 8, title, WHITE, 2)
    c.text(44, 26, tags, MUTED)
    c.tag(410, 7, tag, tag_color)
    c.text(403, 26, "▶", ACCENT)
    c.save(name)


def main():
    hero()
    button("menu-portfolio.svg", "PORTFOLIO", primary=True, cursor=True)
    button("btn-mail.svg", "MAIL")
    button("btn-instagram.svg", "INSTAGRAM")
    quest_log()
    trophy_room()
    strip("head-stages.svg", "STAGE SELECT", "PROJECTS")
    card("stage-school-zone.svg", SHIELD, "SCHOOL ZONE BLINDSPOTS", "XGBOOST · SPATIAL CV · QGIS · RECALL 0.87", "★ MAYOR AWARD", GOLD)
    card("stage-kickkick.svg", SCOOTER, "KICKKICK PARK", "DJANGO · TABLEAU · 5-PERSON TEAM", "★ TOP AWARD", GOLD)
    card("stage-startup.svg", PIN, "YOUTH STARTUP LOCATION", "EDA · DATA ENGINEERING · 4-PERSON TEAM", "PUBLIC DATA", MUTED)
    print(f"wrote {len(list(OUT.glob('*.svg')))} files to {OUT}")


if __name__ == "__main__":
    main()
