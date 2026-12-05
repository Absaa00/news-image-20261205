#!/usr/bin/env python3
"""news-image-20261205: one front page summing up Saturday 5 December 2026.

A dense multi-panel newspaper front page: 8 real stories from 5 Dec 2026,
each with a verified number (25 killed in Kyiv, 62 dead in Papua, Bitcoin
under $50,000, 41-move chess draw, $2.8B UN appeal, 66 cheetahs, El Nino
into 2027, jet over Havana). Stdlib only, no network, deterministic:
two runs write identical bytes to /output/entry.png (1024x1024, <=1 MiB).
"""
import os
import struct
import zlib
from math import sqrt

W, H = 1024, 1024

# ---------------------------------------------------------------- canvas
px = bytearray(W * H * 3)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i], px[i + 1], px[i + 2] = c


def rect(x, y, w, h, c):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            put(xx, yy, c)


def hline(x, y, w, c):
    for xx in range(x, x + w):
        put(xx, y, c)


def vline(x, y, h, c):
    for yy in range(y, y + h):
        put(x, yy, c)


def line(x0, y0, x1, y1, c):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        put(x0, y0, c)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def circle(cx, cy, r, c, fill=True):
    if fill:
        for dy in range(-r, r + 1):
            dx = int(sqrt(max(0, r * r - dy * dy)))
            for xx in range(cx - dx, cx + dx + 1):
                put(xx, cy + dy, c)
    else:
        for a in range(360):
            import math
            put(int(cx + r * math.cos(math.radians(a))),
                int(cy + r * math.sin(math.radians(a))), c)


def tri(x0, y0, x1, y1, x2, y2, c):
    def sign(ax, ay, bx, by, cx, cy):
        return (ax - cx) * (by - cy) - (bx - cx) * (ay - cy)

    d = sign(x0, y0, x1, y1, x2, y2)
    if d == 0:
        return
    for yy in range(min(y0, y1, y2), max(y0, y1, y2) + 1):
        for xx in range(min(x0, x1, x2), max(x0, x1, x2) + 1):
            s1 = sign(xx, yy, x0, y0, x1, y1)
            s2 = sign(xx, yy, x1, y1, x2, y2)
            s3 = sign(xx, yy, x2, y2, x0, y0)
            if (d > 0 and s1 >= 0 and s2 >= 0 and s3 >= 0) or \
               (d < 0 and s1 <= 0 and s2 <= 0 and s3 <= 0):
                put(xx, yy, c)


# ---------------------------------------------------------------- 5x7 font
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '+': ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    '*': ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
    '>': ("10000", "01000", "00100", "00010", "00100", "01000", "10000"),
    '<': ("00001", "00010", "00100", "01000", "00100", "00010", "00001"),
}


def text_w(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(x, y, s, c, scale=1):
    cx = x
    for ch in s.upper():
        g = FONT.get(ch, FONT[' '])
        for r, row in enumerate(g):
            for col, bit in enumerate(row):
                if bit == '1':
                    rect(cx + col * scale, y + r * scale, scale, scale, c)
        cx += 6 * scale


def wrap(s, max_w, scale):
    words = s.split(' ')
    lines, cur = [], ''
    for w_ in words:
        t = (cur + ' ' + w_).strip()
        if text_w(t, scale) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- palette
PAPER = (247, 243, 234)
INK = (20, 20, 24)
NAVY = (20, 33, 61)
RED = (155, 34, 38)
GOLD = (180, 83, 9)
WHITE = (255, 255, 255)
GREY = (90, 90, 96)
LIGHT = (232, 226, 214)

# ---------------------------------------------------------------- stories
# (number, kicker, colour, headline, body, pictogram)
STORIES = [
    ("1", "UKRAINE - WAR", RED,
     "25 KILLED AS STRIKES HIT KYIV",
     "Russian missiles kill 25 and damage the German embassy in Kyiv. "
     "Germany summons the Russian ambassador.",
     "blast"),
    ("2", "CUBA - AIRSPACE", (29, 53, 87),
     "JET OVER HAVANA SPARKS ROW",
     "Cuba condemns a flagrant airspace violation after a military jet "
     "flies over Havana.",
     "jet"),
    ("3", "PAPUA - UNREST", (108, 88, 76),
     "62 KILLED IN PAPUA UNREST",
     "Indonesian police report at least 62 people killed as unrest "
     "spreads across Papua.",
     "mountain"),
    ("4", "GAZA - WINTER RAINS", (15, 118, 110),
     "RAINS FLOOD GAZA CAMPS",
     "Heavy winter rain floods displacement camps, worsening life for "
     "families already displaced.",
     "rain"),
    ("5", "MARKETS - MONEY", (21, 128, 61),
     "BITCOIN SLIDES BELOW $50,000",
     "Crypto fear hits a record low as Bitcoin falls under $50,000. "
     "India's RBI lifts its repo rate to 6%.",
     "chart"),
    ("6", "CHESS - WORLD TITLE", (31, 41, 55),
     "GUKESH HELD: 41-MOVE DRAW",
     "Game 9 of the World Chess Championship ends in a draw. Sindarov "
     "keeps a two-point lead.",
     "chess"),
    ("7", "CLIMATE - EL NINO", (3, 105, 161),
     "EL NINO TO LAST INTO 2027",
     "WMO warns the supersized El Nino will persist into 2027. The UN "
     "seeks $2.8 billion for the Horn of Africa.",
     "sun"),
    ("8", "INDIA - WILDLIFE", (180, 83, 9),
     "4 CUBS LIFT CHEETAHS TO 66",
     "A Botswana-born cheetah gives birth to four cubs at Kuno. Today "
     "is World Soil Day.",
     "paw"),
]


def pictogram(kind, x, y, c):
    """Simple geometric pictogram inside a 96x96 box at (x, y)."""
    if kind == "blast":
        for bx in (0, 26, 52):
            rect(x + bx, y + 58, 20, 38, c)
        for bx in (0, 26, 52):
            for wy in (66, 78):
                rect(x + bx + 5, y + wy, 10, 6, PAPER)
        cx, cy = x + 48, y + 30
        for dx, dy in [(0, -26), (18, -18), (26, 0), (18, 18), (0, 26),
                       (-18, 18), (-26, 0), (-18, -18), (9, -24), (-9, -24),
                       (24, -9), (24, 9), (-24, 9), (-24, -9)]:
            line(cx, cy, cx + dx, cy + dy, c)
        circle(cx, cy, 8, c)
    elif kind == "jet":
        tri(x + 8, y + 42, x + 88, y + 48, x + 8, y + 54, c)
        tri(x + 34, y + 28, x + 56, y + 44, x + 40, y + 46, c)
        tri(x + 34, y + 68, x + 56, y + 52, x + 40, y + 50, c)
        tri(x + 8, y + 34, x + 20, y + 42, x + 8, y + 44, c)
        circle(x + 70, y + 46, 3, PAPER)
        for i in range(5):
            hline(x + 8 + i * 16, y + 78, 10, c)
    elif kind == "mountain":
        tri(x + 4, y + 90, x + 48, y + 12, x + 92, y + 90, c)
        tri(x + 36, y + 36, x + 48, y + 12, x + 60, y + 36, WHITE)
        tri(x + 70, y + 22, x + 78, y + 10, x + 86, y + 22, c)
        rect(x + 76, y + 22, 4, 12, c)
        circle(x + 78, y + 12, 5, c)
    elif kind == "rain":
        for i in range(4):
            line(x + 10 + i * 22, y + 8, x + 4 + i * 22, y + 30, c)
        tri(x + 6, y + 88, x + 30, y + 44, x + 54, y + 88, c)
        tri(x + 50, y + 88, x + 70, y + 54, x + 90, y + 88, c)
        rect(x + 26, y + 68, 8, 20, PAPER)
    elif kind == "chart":
        pts = [(8, 20), (26, 34), (40, 26), (58, 52), (74, 66), (88, 84)]
        for a, b in zip(pts, pts[1:]):
            line(x + a[0], y + a[1], x + b[0], y + b[1], c)
            line(x + a[0], y + a[1] + 1, x + b[0], y + b[1] + 1, c)
        line(x + 80, y + 84, x + 88, y + 84, c)
        line(x + 88, y + 76, x + 88, y + 84, c)
        circle(x + 20, y + 74, 14, c)
        draw_text(x + 15, y + 70, "$", WHITE, 1)
    elif kind == "chess":
        s = 11
        for r in range(8):
            for col in range(8):
                if (r + col) % 2 == 0:
                    rect(x + 4 + col * s, y + 4 + r * s, s, s, c)
        circle(x + 4 + 2 * s + 5, y + 4 + 1 * s + 5, 5, RED)
        circle(x + 4 + 5 * s + 5, y + 4 + 6 * s + 5, 5, RED)
    elif kind == "sun":
        circle(x + 48, y + 34, 18, c)
        for dx, dy in [(0, -30), (21, -21), (30, 0), (21, 21), (0, 30),
                       (-21, 21), (-30, 0), (-21, -21)]:
            line(x + 48, y + 34, x + 48 + dx, y + 34 + dy, c)
        for i, yy in enumerate((66, 76, 86)):
            for xx in range(8, 88, 16):
                hline(x + xx, y + yy, 10, c)
    elif kind == "paw":
        circle(x + 48, y + 62, 18, c)
        for dx, dy in [(-26, -18), (-9, -26), (9, -26), (26, -18)]:
            circle(x + 48 + dx, y + 62 + dy, 8, c)


def draw_panel(s, px0, py0):
    num, kicker, col, headline, body, pic = s
    pw, ph = 496, 190
    rect(px0, py0, pw, ph, WHITE)
    rect(px0, py0, pw, 2, col)
    rect(px0, py0 + ph - 2, pw, 2, col)
    rect(px0, py0, 2, ph, col)
    rect(px0 + pw - 2, py0, 2, ph, col)
    # kicker strip
    rect(px0 + 2, py0 + 2, pw - 4, 32, col)
    circle(px0 + 22, py0 + 18, 11, WHITE)
    draw_text(px0 + 18, py0 + 14, num, col, 1)
    draw_text(px0 + 42, py0 + 13, kicker, WHITE, 2)
    # pictogram right
    pictogram(pic, px0 + 388, py0 + 48, col)
    vline(px0 + 380, py0 + 44, 132, LIGHT)
    # headline + body
    lines = wrap(headline, 330, 2)
    yy = py0 + 46
    for ln in lines[:2]:
        draw_text(px0 + 14, yy, ln, INK, 2)
        yy += 17
    yy += 4
    for ln in wrap(body, 330, 1)[:6]:
        draw_text(px0 + 14, yy, ln, (45, 45, 52), 1)
        yy += 11


def main():
    rect(0, 0, W, H, PAPER)
    # masthead
    rect(0, 0, W, 118, NAVY)
    rect(0, 118, W, 4, RED)
    title = "THE WORLD IN ONE DAY"
    draw_text((W - text_w(title, 5)) // 2, 22, title, WHITE, 5)
    date = "SATURDAY 5 DECEMBER 2026"
    draw_text((W - text_w(date, 2)) // 2, 72, date, (200, 205, 220), 2)
    draw_text((W - text_w("8 STORIES - 6 CONTINENTS - 1 DAY", 1)) // 2,
              100, "8 STORIES - 6 CONTINENTS - 1 DAY", (240, 196, 90), 1)
    # sub-bar
    sub = "25 KILLED IN KYIV  *  62 DEAD IN PAPUA  *  BITCOIN BELOW $50,000  *  $2.8B AID APPEAL"
    draw_text((W - text_w(sub, 1)) // 2, 132, sub, RED, 1)
    # panels grid: 2 cols x 4 rows
    for i, s in enumerate(STORIES):
        px0 = 16 + (i % 2) * (496 + 16)
        py0 = 158 + (i // 2) * (190 + 10)
        draw_panel(s, px0, py0)
    # footer
    rect(0, 958, W, 66, NAVY)
    f1 = "5 DECEMBER 2026 - 8 STORIES - 25 KYIV - 62 PAPUA - $50K BITCOIN - 41 MOVES - $2.8B AID - 66 CHEETAHS"
    draw_text((W - text_w(f1, 1)) // 2, 974, f1, WHITE, 1)
    f2 = "SOURCES: REUTERS - AL JAZEERA - BBC - THE HINDU - WMO - RBI - WORLD SOIL DAY"
    draw_text((W - text_w(f2, 1)) // 2, 996, f2, (170, 175, 190), 1)

    # ---- write PNG (stdlib only, deterministic) ----
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw.extend(px[y * W * 3:(y + 1) * W * 3])
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    out = os.environ.get("ENTRY_OUTPUT", "/output/entry.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "wb") as f:
        f.write(png)
    print("wrote", out, len(png), "bytes")


if __name__ == "__main__":
    main()
