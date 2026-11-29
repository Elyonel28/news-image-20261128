#!/usr/bin/env python3
"""The World in One Day - Saturday 28 November 2026.

Draws a one-page newspaper front page summing up the world news of
Saturday 28 November 2026 as a 1024x1024 PNG, using only the Python
standard library. Deterministic: two runs write byte-identical files.
No network access.

Stories (all happened or first reported on 28 Nov 2026, verified against
oneturn.news/day/2026-11-28, Reuters, BBC, Al Jazeera, The Guardian):
  1. Blast beside a school in Kunar, Afghanistan: 10 students killed,
     about 110 wounded, most of them children.
  2. Myanmar military airstrikes kill dozens, about 20 at a wedding venue.
  3. Houthis and Saudi Arabia trade missile and air attacks; a cruise
     missile aimed at Riyadh is intercepted.
  4. Taiwan local elections: opposition KMT holds Taipei, ruling DPP
     nearly doubles its local seats.
  5. Victoria, Australia: Labor loses after 12 years; Jess Wilson to
     become premier.
  Also today: Netanyahu offers a rotating premiership to Eisenkot;
  US Black Friday online sales hit a record $13.1bn; Kenyan cult
  leader Paul Mackenzie convicted over 123 more deaths; Uganda begins
  Africa's first mRNA Ebola vaccine trial.
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024

# Palette
PAPER = (246, 241, 231)
INK = (26, 26, 26)
NAVY = (22, 35, 63)
NAVY_LIGHT = (38, 54, 90)
GOLD = (201, 162, 39)
GOLD_LIGHT = (232, 197, 94)
RED = (180, 35, 24)
TEAL = (11, 79, 108)
GREEN = (31, 111, 74)
BROWN = (124, 58, 0)
GREY = (90, 90, 90)
WHITE = (255, 255, 255)
PANEL = (255, 255, 255)
RULE = (200, 192, 175)

# ---------------------------------------------------------------- font
# 5x7 bitmap font, uppercase only. '#' = on pixel.
FONT = {
    'A': (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    'D': ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    'H': ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'I': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    'J': ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    'K': ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    'L': ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    'M': ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    'N': ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    'O': (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'P': ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    'Q': (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    'R': ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    'S': (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    'T': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    'U': ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'V': ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'W': ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    'X': ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    'Y': ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    'Z': ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    '0': (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    '1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    '3': ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    '4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    '7': ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    '8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    '.': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ',': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ':': (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ';': (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    '!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '-': (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    '(': ("...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"),
    ')': ("##...", "..#..", "...#.", "...#.", "...#.", "..#..", "##..."),
    '/': ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    '%': ("##..#", "##.#.", "...#.", "..#..", ".#...", "#..##", "#..##"),
    '+': (".....", "..#..", "..#..", ".###.", "..#..", "..#..", "....."),
    '=': (".....", ".....", ".###.", ".....", ".###.", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    '$': ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
}

# ---------------------------------------------------------------- canvas
px = bytearray(W * H * 3)


def set_pixel(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i], px[i + 1], px[i + 2] = color


def fill_rect(x, y, w, h, color):
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(W, x + w)
    y1 = min(H, y + h)
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        for xx in range(x0, x1):
            i = base + (xx - x0) * 3
            px[i], px[i + 1], px[i + 2] = color


def draw_hline(x, y, w, color):
    fill_rect(x, y, w, 1, color)


def draw_vline(x, y, h, color):
    fill_rect(x, y, 1, h, color)


def draw_rect_outline(x, y, w, h, color, t=1):
    fill_rect(x, y, w, t, color)
    fill_rect(x, y + h - t, w, t, color)
    fill_rect(x, y, t, h, color)
    fill_rect(x + w - t, y, t, h, color)


def fill_circle(cx, cy, r, color):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                set_pixel(xx, yy, color)


def draw_line(x0, y0, x1, y1, color):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        set_pixel(x, y, color)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy


# ---------------------------------------------------------------- text
def text_width(text, scale):
    return len(text) * (5 * scale + scale) - scale


def draw_text(x, y, text, scale, color):
    text = text.upper()
    cx = x
    for ch in text:
        glyph = FONT.get(ch, FONT[' '])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == '#':
                    fill_rect(cx + col * scale, y + row * scale,
                              scale, scale, color)
        cx += 6 * scale
    return cx


def draw_text_centered(cx, y, text, scale, color):
    draw_text(cx - text_width(text, scale) // 2, y, text, scale, color)


def wrap_text(text, max_chars):
    words = text.split(' ')
    lines = []
    cur = ''
    for word in words:
        trial = word if not cur else cur + ' ' + word
        if len(trial) <= max_chars:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(x, y, text, scale, color, max_chars, line_h=None):
    if line_h is None:
        line_h = 7 * scale + 4
    yy = y
    for line in wrap_text(text, max_chars):
        draw_text(x, yy, line, scale, color)
        yy += line_h
    return yy


# ---------------------------------------------------------------- icons
def starburst(cx, cy, r, color):
    for k in range(12):
        ang = k * math.pi / 6
        x1 = int(cx + r * 0.35 * math.cos(ang))
        y1 = int(cy + r * 0.35 * math.sin(ang))
        x2 = int(cx + r * math.cos(ang))
        y2 = int(cy + r * math.sin(ang))
        draw_line(cx, cy, x2, y2, color)
        draw_line(x1, y1, x2, y2, color)
    fill_circle(cx, cy, int(r * 0.30), color)


def warning_triangle(cx, cy, s, color):
    for yy in range(s):
        half = int((yy / s) * s * 0.5)
        fill_rect(cx - half, cy - s // 2 + yy, half * 2 + 1, 1, color)
    fill_rect(cx - 2, cy - 6, 4, 16, INK)
    fill_rect(cx - 2, cy + 12, 4, 4, INK)


def rocket(cx, cy, s, color):
    fill_rect(cx - 8, cy - s // 2, 16, s - 12, color)
    for i in range(10):
        fill_rect(cx - 8 + i, cy - s // 2 - 10 + i, 16 - 2 * i, 1, color)
    fill_rect(cx - 16, cy + s // 2 - 18, 8, 18, color)
    fill_rect(cx + 8, cy + s // 2 - 18, 8, 18, color)
    fill_rect(cx - 4, cy + s // 2 - 6, 8, 12, GOLD)


def ballot_box(cx, cy, s, color):
    fill_rect(cx - s // 2, cy - s // 4, s, s // 2 + 8, color)
    fill_rect(cx - s // 2, cy - s // 4 - 8, s, 8, color)
    draw_line(cx - 12, cy - 2, cx - 4, cy + 8, WHITE)
    draw_line(cx - 4, cy + 8, cx + 14, cy - 14, WHITE)


def columns(cx, cy, s, color):
    fill_rect(cx - s // 2, cy - s // 2, s, 8, color)
    fill_rect(cx - s // 2, cy + s // 2 - 8, s, 8, color)
    for i in range(4):
        fill_rect(cx - s // 2 + 4 + i * (s // 4), cy - s // 2 + 10, 8,
                  s - 28, color)


# ---------------------------------------------------------------- layout
def draw():
    fill_rect(0, 0, W, H, PAPER)

    # Header band
    fill_rect(0, 0, W, 160, NAVY)
    draw_text_centered(W // 2, 26, "THE WORLD IN ONE DAY", 4, WHITE)
    draw_text_centered(W // 2, 88, "SATURDAY 28 NOVEMBER 2026", 3, GOLD_LIGHT)
    draw_text_centered(W // 2, 128, "WORLD NEWS IN ONE IMAGE", 2, (200, 205, 220))
    fill_rect(0, 160, W, 6, GOLD)

    # Lead story: Kunar school blast
    lx, ly, lw, lh = 24, 182, 976, 216
    fill_rect(lx, ly, lw, lh, PANEL)
    draw_rect_outline(lx, ly, lw, lh, RULE, 2)
    fill_rect(lx, ly, 14, lh, RED)
    draw_text(lx + 34, ly + 16, "LEAD  -  AFGHANISTAN", 2, RED)
    draw_text(lx + 34, ly + 44, "BLAST BESIDE AFGHAN SCHOOL", 3, INK)
    draw_text(lx + 34, ly + 70, "KILLS 10 STUDENTS", 3, INK)
    draw_wrapped(lx + 34, ly + 108,
                 "An explosion at a depot storing mining explosives next to a "
                 "primary and middle school in Asadabad, Kunar, killed 10 "
                 "students and wounded about 110 people, most of them "
                 "children.", 2, (60, 60, 60), 56)
    starburst(918, 290, 62, RED)

    # Grid of four stories
    panels = [
        ("MYANMAR", "MYANMAR AIRSTRIKES", "KILL DOZENS",
         "About 20 die as a wedding venue is hit in the north-east; "
         "strikes over several days kill dozens of civilians.",
         RED, warning_triangle),
        ("RED SEA", "HOUTHIS AND SAUDI", "TRADE MISSILE FIRE",
         "Saudi defences intercept a cruise missile aimed at Riyadh; "
         "Houthis claim attacks on an airport, a refinery and power "
         "stations.", TEAL, rocket),
        ("TAIWAN", "TAIWAN VOTES AS", "CHINA WATCHES",
         "Opposition KMT holds Taipei as Chiang Wan-an wins "
         "re-election; the ruling DPP nearly doubles its local seats.",
         GREEN, ballot_box),
        ("AUSTRALIA", "LABOR LOSES VICTORIA", "AFTER 12 YEARS",
         "The Liberal-National Coalition wins a majority, ending 12 "
         "years of Labor rule; Jess Wilson is set to become premier.",
         BROWN, columns),
    ]
    gx, gy = 24, 414
    pw, ph, gap = 480, 214, 16
    for idx, (tag, h1, h2, body, accent, icon) in enumerate(panels):
        px0 = gx + (idx % 2) * (pw + gap)
        py0 = gy + (idx // 2) * (ph + gap)
        fill_rect(px0, py0, pw, ph, PANEL)
        draw_rect_outline(px0, py0, pw, ph, RULE, 2)
        fill_rect(px0, py0, pw, 10, accent)
        draw_text(px0 + 20, py0 + 24, tag, 2, accent)
        icon(px0 + pw - 52, py0 + 52, 44, accent)
        draw_text(px0 + 20, py0 + 54, h1, 2, INK)
        draw_text(px0 + 20, py0 + 80, h2, 2, INK)
        draw_wrapped(px0 + 20, py0 + 118, body, 2, (60, 60, 60), 36)

    # Also today strip
    sx, sy, sw, sh = 24, 874, 976, 126
    fill_rect(sx, sy, sw, sh, NAVY)
    draw_text(sx + 20, sy + 14, "ALSO TODAY", 2, GOLD_LIGHT)
    items = [
        ("ISRAEL - ", "NETANYAHU OFFERS ROTATING PREMIERSHIP TO EISENKOT"),
        ("USA - ", "BLACK FRIDAY ONLINE SALES HIT RECORD $13.1BN"),
        ("KENYA - ", "CULT LEADER CONVICTED OVER 123 MORE DEATHS"),
        ("UGANDA - ", "AFRICA'S FIRST MRNA EBOLA VACCINE TRIAL BEGINS"),
    ]
    iw = (sw - 40) // 2
    for idx, (loc, text) in enumerate(items):
        ix = sx + 20 + (idx % 2) * iw
        iy = sy + 44 + (idx // 2) * 40
        draw_wrapped(ix, iy, loc + text, 2, WHITE, 39)
        draw_text(ix, iy, loc, 2, GOLD_LIGHT)


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw.extend(px[y * W * 3:(y + 1) * W * 3])
    compressed = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", compressed)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    draw()
    write_png(os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
