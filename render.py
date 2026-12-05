#!/usr/bin/env python3
"""Render entry.png for make.fun news-image-20261205.

Draws "5 DECEMBER 2026 — THE DAY THE MAP MOVED": a one-image summary of
Saturday 5 December 2026 world news (Kyiv strikes, Gaza floods, Bitcoin
crash), with a schematic world map as the hero, a diagonal "-15% IN A DAY"
band, three story panels, a UTC timeline and a sources footer.

Pure Python 3 standard library only (zlib, struct). The PNG encoder and the
5x7 bitmap font below were written from scratch for this entry: no Pillow,
no numpy, no external assets. Run:  python3 render.py  -> writes entry.png
beside this file (1024x1024, under 1 MiB).
"""

import math
import os
import struct
import sys
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------------------
# 5x7 bitmap font, drawn from scratch for this entry.
# Each glyph is 7 rows of 5 cells; '#' is ink, '.' is blank.
# ---------------------------------------------------------------------------
FONT = {
    'A': ("..#..", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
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
    '0': (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    '1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    '3': ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    '4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    '7': ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    '8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
}

FONT.update({
    'a': (".....", ".....", ".####", "....#", ".####", "#...#", ".####"),
    'b': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    'c': (".....", ".....", ".####", "#....", "#....", "#....", ".####"),
    'd': ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    'e': (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    'f': ("..##.", ".#..#", ".#...", "###..", ".#...", ".#...", ".#..."),
    'g': (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    'h': ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    'i': ("..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."),
    'j': ("...#.", ".....", "..##.", "...#.", "...#.", "...#.", "...#.", "##..."),
    'k': ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    'l': (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    'm': (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    'n': (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    'o': (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    'p': (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
    'q': (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    'r': (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    's': (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    't': (".#...", ".#...", "###..", ".#...", ".#...", ".#...", "..##."),
    'u': (".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"),
    'v': (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'w': (".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
    'x': (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    'y': (".....", ".....", "#...#", "#...#", "#...#", ".####", "....#"),
    'z': (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    ' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    '.': (".....", ".....", ".....", ".....", ".....", ".....", ".##.."),
    ',': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ':': (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ';': (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    '!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
    '-': (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    '\u2013': (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    '\u2014': (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    '(': ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ')': (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    '%': ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.##.", "#..##"),
    '$': ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    '+': (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    '/': ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    '=': (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    '&': (".###.", "#...#", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    '\u2022': (".....", ".....", ".###.", ".###.", ".###.", ".....", "....."),
    '\u00b0': (".##..", "#..#.", ".##..", ".....", ".....", ".....", "....."),
    '*': (".....", "#...#", ".#.#.", "#####", ".#.#.", "#...#", "....."),
    '_': (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
    '>': ("#....", ".#...", "..#..", "...#.", "..#..", ".#...", "#...."),
    '<': ("....#", "...#.", "..#..", ".#...", "..#..", "...#.", "....#"),
    '@': (".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".###."),
    '#': (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
})

# Fix the two glyphs that need 8 rows back to 7 (j, g descenders).
FONT['j'] = ("...#.", ".....", "..##.", "...#.", "...#.", "...#.", "##...")
FONT['g'] = (".....", ".....", ".####", "#...#", "#...#", ".####", ".###.")
FONT['y'] = (".....", ".....", "#...#", "#...#", "#...#", ".####", ".###.")


def text_width(s, scale):
    """Pixel width of string s at the given integer scale."""
    return len(s) * 6 * scale - scale if s else 0


# ---------------------------------------------------------------------------
# Canvas: an RGB image buffer with small drawing primitives.
# ---------------------------------------------------------------------------
class Canvas:
    def __init__(self, w, h, bg=(255, 255, 255)):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def _idx(self, x, y):
        return (y * self.w + x) * 3

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = self._idx(x, y)
            self.px[i:i + 3] = bytes(color)

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = self._idx(x, y)
            return tuple(self.px[i:i + 3])
        return (255, 255, 255)

    def blend(self, x, y, color, alpha):
        """Alpha-blend color over the pixel at x, y (alpha 0..1)."""
        if 0 <= x < self.w and 0 <= y < self.h:
            i = self._idx(x, y)
            for c in range(3):
                self.px[i + c] = int(self.px[i + c] * (1 - alpha)
                                    + color[c] * alpha + 0.5)

    def fill(self, color):
        self.px = bytearray(bytes(color) * (self.w * self.h))

    def rect(self, x0, y0, x1, y1, color, alpha=None):
        x0 = max(0, x0); y0 = max(0, y0)
        x1 = min(self.w, x1); y1 = min(self.h, y1)
        for y in range(y0, y1):
            for x in range(x0, x1):
                if alpha is None:
                    self.set(x, y, color)
                else:
                    self.blend(x, y, color, alpha)

    def hline(self, x0, x1, y, color, thick=1):
        for t in range(thick):
            self.rect(x0, y + t, x1, y + t + 1, color)

    def vline(self, x, y0, y1, color, thick=1):
        for t in range(thick):
            self.rect(x + t, y0, x + t + 1, y1, color)

    def line(self, x0, y0, x1, y1, color, thick=1):
        """Bresenham line with square brush of side `thick`."""
        dx = abs(x1 - x0); sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0); sy = 1 if y0 < y1 else -1
        err = dx + dy
        r = thick // 2
        while True:
            self.rect(x0 - r, y0 - r, x0 - r + thick, y0 - r + thick, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy; x0 += sx
            if e2 <= dx:
                err += dx; y0 += sy

    def circle(self, cx, cy, r, color, fill=True, alpha=None):
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                d2 = (x - cx) ** 2 + (y - cy) ** 2
                if fill:
                    if d2 <= r * r:
                        if alpha is None:
                            self.set(x, y, color)
                        else:
                            self.blend(x, y, color, alpha)
                else:
                    if (r - 1) ** 2 < d2 <= r * r:
                        if alpha is None:
                            self.set(x, y, color)
                        else:
                            self.blend(x, y, color, alpha)

    def ring(self, cx, cy, r, color, thick=2, alpha=None):
        for y in range(cy - r - thick, cy + r + thick + 1):
            for x in range(cx - r - thick, cx + r + thick + 1):
                d = math.hypot(x - cx, y - cy)
                if r - thick / 2 <= d <= r + thick / 2:
                    if alpha is None:
                        self.set(x, y, color)
                    else:
                        self.blend(x, y, color, alpha)

    def polygon(self, pts, color, alpha=None):
        """Scanline fill of a simple polygon (list of (x, y))."""
        if not pts:
            return
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                xa, xb = int(math.ceil(xs[i])), int(math.floor(xs[i + 1]))
                for x in range(max(0, xa), min(self.w, xb + 1)):
                    if alpha is None:
                        self.set(x, y, color)
                    else:
                        self.blend(x, y, color, alpha)

    def polyline(self, pts, color, thick=1):
        for a, b in zip(pts, pts[1:]):
            self.line(a[0], a[1], b[0], b[1], color, thick)

    def draw_text(self, x, y, s, scale, color):
        """Draw string s with its top-left at (x, y). Unknown chars -> space."""
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[' '])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == '#':
                        self.rect(cx + col * scale, y + row * scale,
                                  cx + (col + 1) * scale, y + (row + 1) * scale,
                                  color)
            cx += 6 * scale
        return cx

    def text(self, x, y, s, scale, color, align='left'):
        """Draw text; align left/center/right around x."""
        w = text_width(s, scale)
        if align == 'center':
            x -= w // 2
        elif align == 'right':
            x -= w
        return self.draw_text(x, y, s, scale, color)


def wrap_text(s, scale, max_w):
    """Greedy word wrap; returns list of lines fitting max_w pixels."""
    lines, cur = [], ""
    for word in s.split(" "):
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_rotated_text(cv, cx, cy, s, scale, color, angle_deg):
    """Render text onto a temp canvas, then blit it rotated about (cx, cy)."""
    w = text_width(s, scale)
    h = 7 * scale
    pad = 6
    tmp = Canvas(w + 2 * pad, h + 2 * pad, bg=(255, 255, 255))
    tmp.draw_text(pad, pad, s, scale, (0, 0, 0))
    # ink mask: pixels that are not white
    ink = [[tmp.get(x, y) != (255, 255, 255)
            for x in range(tmp.w)] for y in range(tmp.h)]
    th = math.radians(angle_deg)
    cos_t, sin_t = math.cos(th), math.sin(th)
    # destination bounding box of the rotated temp canvas
    corners = [(-tmp.w / 2, -tmp.h / 2), (tmp.w / 2, -tmp.h / 2),
               (tmp.w / 2, tmp.h / 2), (-tmp.w / 2, tmp.h / 2)]
    rot = [(x * cos_t - y * sin_t, x * sin_t + y * cos_t) for x, y in corners]
    xs = [p[0] for p in rot]; ys = [p[1] for p in rot]
    x0, x1 = int(cx + min(xs)), int(cx + max(xs)) + 1
    y0, y1 = int(cy + min(ys)), int(cy + max(ys)) + 1
    for dy in range(y0, y1):
        for dx in range(x0, x1):
            # inverse rotate destination offset back into source coords
            ox, oy = dx - cx, dy - cy
            sx = ox * cos_t + oy * sin_t + tmp.w / 2
            sy = -ox * sin_t + oy * cos_t + tmp.h / 2
            ix, iy = int(sx), int(sy)
            if 0 <= ix < tmp.w and 0 <= iy < tmp.h and ink[iy][ix]:
                cv.set(dx, dy, color)


def rotated_rect_points(cx, cy, length, width, angle_deg):
    """Corner points of a rectangle centred at (cx, cy), rotated by angle."""
    th = math.radians(angle_deg)
    cos_t, sin_t = math.cos(th), math.sin(th)
    hl, hw = length / 2, width / 2
    pts = []
    for sx, sy in ((-hl, -hw), (hl, -hw), (hl, hw), (-hl, hw)):
        pts.append((cx + sx * cos_t - sy * sin_t,
                    cy + sx * sin_t + sy * cos_t))
    return [(int(round(x)), int(round(y))) for x, y in pts]


# ---------------------------------------------------------------------------
# PNG encoder: RGB, 8-bit, no interlace, filter 0, zlib level 9.
# ---------------------------------------------------------------------------
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(cv, path):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)  # filter: None
        raw += cv.px[y * stride:(y + 1) * stride]
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0))
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ---------------------------------------------------------------------------
# Schematic world map: continents as (lon, lat) polygons, equirectangular.
# ---------------------------------------------------------------------------
CONTINENTS = [
    # North America
    [(-168, 65), (-155, 71), (-140, 70), (-125, 70), (-110, 68), (-95, 69),
     (-85, 66), (-78, 62), (-68, 58), (-60, 55), (-55, 52), (-60, 47),
     (-65, 44), (-70, 42), (-75, 38), (-80, 32), (-81, 26), (-84, 30),
     (-90, 29), (-97, 26), (-97, 22), (-94, 17), (-90, 14), (-85, 11),
     (-80, 8), (-77, 7), (-80, 10), (-85, 13), (-90, 16), (-95, 19),
     (-100, 21), (-105, 20), (-110, 24), (-114, 28), (-120, 34),
     (-124, 42), (-125, 49), (-130, 55), (-140, 60), (-155, 58),
     (-165, 60), (-168, 65)],
    # Greenland
    [(-58, 64), (-45, 60), (-35, 62), (-25, 70), (-20, 74), (-30, 78),
     (-45, 80), (-58, 76), (-60, 70)],
    # South America
    [(-77, 7), (-72, 11), (-64, 10), (-60, 8), (-52, 5), (-50, 0),
     (-44, -3), (-38, -5), (-35, -9), (-38, -15), (-40, -22), (-48, -28),
     (-53, -33), (-58, -38), (-62, -41), (-65, -45), (-68, -50),
     (-70, -54), (-73, -50), (-73, -44), (-72, -37), (-70, -30),
     (-70, -20), (-75, -15), (-78, -10), (-80, -5), (-81, 0), (-79, 4)],
    # Europe
    [(-10, 36), (-9, 43), (-2, 48), (-5, 50), (0, 51), (3, 53), (8, 57),
     (10, 59), (18, 56), (21, 55), (24, 59), (28, 60), (30, 62), (32, 70),
     (40, 68), (44, 66), (40, 60), (35, 55), (30, 50), (28, 45), (23, 40),
     (22, 37), (26, 38), (30, 36), (26, 35), (22, 37), (18, 40), (12, 44),
     (8, 44), (3, 42), (0, 38), (-2, 37), (-6, 36), (-9, 37)],
    # Africa
    [(-17, 15), (-16, 20), (-10, 28), (-5, 35), (0, 36), (10, 37),
     (20, 32), (30, 31), (32, 28), (35, 24), (38, 20), (40, 15), (43, 11),
     (48, 11), (51, 10), (48, 5), (42, 0), (40, -5), (40, -10), (36, -18),
     (33, -26), (28, -33), (20, -35), (17, -32), (14, -25), (12, -18),
     (13, -12), (9, -1), (9, 4), (4, 6), (-8, 5), (-13, 8), (-17, 12)],
    # Asia
    [(40, 68), (50, 70), (60, 70), (70, 72), (80, 73), (90, 75), (100, 77),
     (110, 74), (120, 73), (130, 72), (140, 72), (150, 70), (160, 66),
     (162, 60), (158, 55), (160, 52), (155, 50), (150, 59), (142, 55),
     (140, 50), (138, 45), (135, 43), (130, 42), (127, 40), (126, 38),
     (122, 38), (120, 35), (118, 30), (115, 25), (110, 20), (108, 18),
     (105, 10), (103, 8), (100, 8), (98, 12), (95, 16), (92, 20), (90, 22),
     (88, 22), (85, 19), (80, 15), (77, 8), (75, 12), (72, 20), (70, 23),
     (66, 25), (62, 25), (58, 26), (55, 26), (52, 28), (50, 30), (48, 30),
     (44, 29), (42, 27), (40, 25), (38, 20), (35, 28), (36, 36), (36, 42),
     (40, 45), (42, 50), (40, 55), (38, 60), (40, 68)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (120, -34), (124, -33), (129, -32),
     (132, -32), (135, -35), (138, -35), (140, -38), (142, -39), (145, -38),
     (147, -39), (150, -37), (153, -32), (153, -27), (151, -24), (146, -19),
     (142, -15), (142, -11), (137, -12), (135, -15), (132, -12), (130, -13),
     (126, -14), (122, -17), (118, -20), (114, -22)],
    # United Kingdom
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51),
     (-2, 50)],
    # Japan
    [(130, 31), (132, 33), (134, 34), (137, 35), (139, 37), (140, 39),
     (141, 41), (143, 42), (145, 44), (142, 44), (140, 40), (139, 36),
     (136, 34), (133, 34), (131, 33)],
    # Madagascar
    [(44, -16), (47, -15), (50, -16), (49, -20), (47, -25), (44, -25),
     (43, -20)],
    # New Zealand
    [(167, -45), (170, -42), (173, -40), (176, -38), (178, -37),
     (175, -40), (172, -43), (168, -46)],
    # Indonesia: Sumatra, Borneo, Java, New Guinea
    [(95, 5), (100, 0), (104, -3), (106, -6), (103, -4), (98, 2)],
    [(109, 1), (113, 4), (117, 6), (119, 1), (117, -3), (112, -3),
     (109, -1)],
    [(105, -6), (110, -7), (114, -8), (114, -9), (108, -8), (105, -7)],
    [(131, -1), (136, -2), (141, -3), (146, -6), (150, -9), (147, -9),
     (142, -8), (138, -7), (134, -4), (131, -2)],
]

# ---------------------------------------------------------------------------
# Palette and layout.
# ---------------------------------------------------------------------------
BLACK = (17, 17, 17)
WHITE = (255, 255, 255)
RED = (204, 17, 34)
DARKRED = (160, 10, 25)
LAND = (201, 216, 236)
LAND_EDGE = (110, 143, 184)
GRID = (232, 232, 232)
GRAY = (102, 102, 102)
INK = (34, 34, 34)

MAP_X0, MAP_Y0, MAP_X1, MAP_Y1 = 36, 176, 988, 520


def project(lon, lat):
    x = MAP_X0 + (lon + 180.0) / 360.0 * (MAP_X1 - MAP_X0)
    y = MAP_Y0 + (78.0 - lat) / 136.0 * (MAP_Y1 - MAP_Y0)
    return int(round(x)), int(round(y))


def marker(cv, x, y, label, label_side):
    """Pulsing marker: concentric rings + red dot + white label chip."""
    cv.ring(x, y, 24, RED, thick=2, alpha=0.45)
    cv.ring(x, y, 15, RED, thick=2, alpha=0.7)
    cv.circle(x, y, 8, WHITE)
    cv.circle(x, y, 6, RED)
    cv.circle(x, y, 2, WHITE)
    w = text_width(label, 3)
    if label_side == 'above':
        lx, ly = x - w // 2, y - 52
    elif label_side == 'left':
        lx, ly = x - w - 22, y - 10
    else:
        lx, ly = x + 22, y - 10
    cv.rect(lx - 6, ly - 5, lx + w + 6, ly + 21 + 5, WHITE)
    cv.rect(lx - 6, ly - 5, lx + w + 6, ly - 3, BLACK)
    cv.draw_text(lx, ly, label, 3, BLACK)


def draw_map(cv):
    cv.rect(MAP_X0, MAP_Y0, MAP_X1, MAP_Y1, WHITE)
    # faint graticule every 30 degrees
    for lon in range(-150, 181, 30):
        x, _ = project(lon, 0)
        cv.vline(x, MAP_Y0, MAP_Y1, GRID)
    for lat in range(60, -61, -30):
        _, y = project(0, lat)
        cv.hline(MAP_X0, MAP_X1, y, GRID)
    # continents
    for poly in CONTINENTS:
        pts = [project(lon, lat) for lon, lat in poly]
        cv.polygon(pts, LAND)
        cv.polyline(pts + [pts[0]], LAND_EDGE, 2)
    # frame
    cv.rect(MAP_X0, MAP_Y0, MAP_X1, MAP_Y0 + 3, BLACK)
    cv.rect(MAP_X0, MAP_Y1 - 3, MAP_X1, MAP_Y1, BLACK)
    cv.rect(MAP_X0, MAP_Y0, MAP_X0 + 3, MAP_Y1, BLACK)
    cv.rect(MAP_X1 - 3, MAP_Y0, MAP_X1, MAP_Y1, BLACK)


def draw_btc_chart(cv):
    """Mini BTC chart in the Indian Ocean: price breaks the $45,000 line."""
    x0, y0, x1, y1 = 590, 422, 810, 518
    cv.rect(x0, y0, x1, y1, WHITE)
    cv.rect(x0, y0, x1, y0 + 2, BLACK)
    cv.rect(x0, y1 - 2, x1, y1, BLACK)
    cv.rect(x0, y0, x0 + 2, y1, BLACK)
    cv.rect(x1 - 2, y0, x1, y1, BLACK)
    cv.draw_text(x0 + 10, y0 + 8, "BITCOIN - USD", 2, RED)
    # dashed $45,000 line
    ly = y0 + 48
    for x in range(x0 + 10, x1 - 10, 10):
        cv.hline(x, min(x + 6, x1 - 10), ly, BLACK, 2)
    cv.draw_text(x1 - 62, ly - 20, "$45,000", 2, BLACK)
    # falling price line, breaking through the dashed line
    pts = [(x0 + 10, y0 + 30), (x0 + 60, y0 + 36), (x0 + 105, y0 + 44),
           (x0 + 150, y0 + 58), (x0 + 185, y0 + 74), (x0 + 210, y0 + 88)]
    cv.polyline(pts, RED, 4)
    cv.circle(pts[-1][0], pts[-1][1], 5, RED)
    cv.draw_text(x0 + 10, y1 - 18, "$42,000 LOW", 2, RED)


def draw_panel(cv, x0, y0, w, h, kicker, big, head, caption):
    cv.rect(x0, y0, x0 + w, y0 + 6, BLACK)
    cv.draw_text(x0 + 4, y0 + 18, kicker, 3, RED)
    cv.draw_text(x0 + 4, y0 + 52, big, 5, BLACK)
    hy = y0 + 108
    for line in head:
        cv.draw_text(x0 + 4, hy, line, 4, BLACK)
        hy += 32
    cy = hy + 8
    inner = w - 8
    for line in wrap_text(caption, 3, inner):
        cv.draw_text(x0 + 4, cy, line, 3, INK)
        cy += 21


def build():
    cv = Canvas(W, H, WHITE)

    # --- masthead ---------------------------------------------------------
    cv.rect(0, 0, W, 120, BLACK)
    cv.text(W // 2, 26, "5 DECEMBER 2026", 10, WHITE, align='center')
    cv.rect(0, 120, W, 127, RED)
    cv.text(W // 2, 138, "SATURDAY - THE DAY THE MAP MOVED", 3, BLACK,
            align='center')

    # --- world map hero ---------------------------------------------------
    draw_map(cv)
    kx, ky = project(30.5, 50.45)    # Kyiv
    gx, gy = project(34.45, 31.5)    # Gaza
    marker(cv, kx, ky, "KYIV - 25 KILLED", 'above')
    marker(cv, gx, gy, "GAZA - CAMPS FLOODED", 'left')
    draw_btc_chart(cv)

    # --- WOW: diagonal band "-15% IN A DAY" ------------------------------
    band_pts = rotated_rect_points(512, 400, 1150, 72, -14)
    cv.polygon(band_pts, RED, alpha=0.93)
    draw_rotated_text(cv, 512, 400, "-15% IN A DAY", 6, WHITE, -14)

    # --- three story panels ----------------------------------------------
    pw, gap = 312, 12
    panels = [
        ("KYIV, UKRAINE", "25 KILLED", ["RUSSIA HITS", "KYIV"],
         "Strikes kill 25; embassy damaged. Berlin summons envoy."),
        ("GAZA, PALESTINE", "FLOODED", ["WINTER STORM", "FLOODS CAMPS"],
         "Storms flood Gaza camps. Families wade through water."),
        ("CRYPTO MARKETS", "$42K LOW", ["BTC CRASHES", "BELOW $45K"],
         "BTC below $45,000, down 15%. Record $715.6M ETF outflow."),
    ]
    py = 544
    for i, (kicker, big, head, caption) in enumerate(panels):
        draw_panel(cv, 36 + i * (pw + gap), py, pw, 316,
                   kicker, big, head, caption)

    # --- also strip --------------------------------------------------------
    cv.text(W // 2, 874,
            "ALSO: Sarov blast kills 5 \u2022 Bolton jailed 6 months \u2022 "
            "RBI rate 6% \u2022 Papua toll 62",
            2, GRAY, align='center')

    # --- UTC timeline ------------------------------------------------------
    ty = 908
    cv.rect(36, ty, 988, ty + 56, WHITE)
    cv.hline(36, 988, ty, BLACK, 2)
    cv.hline(36, 988, ty + 55, BLACK, 2)
    cv.draw_text(48, ty + 4, "UTC", 3, RED)
    cv.draw_text(48, ty + 28, "TIMELINE", 3, RED)
    cols = [("00:01", "$45,290"), ("00:08", "$44,877"),
            ("02:10", "$43,931"), ("DAY LOW", "$42,000")]
    for i, (t, p) in enumerate(cols):
        cx = 268 + i * 180
        cv.vline(cx - 62, ty + 6, ty + 50, GRID, 2)
        cv.text(cx, ty + 4, t, 3, BLACK, align='center')
        cv.text(cx, ty + 28, p, 3, RED, align='center')

    # --- footer ------------------------------------------------------------
    cv.text(W // 2, 984,
            "Sources: WSJ - TokenPost - Al Jazeera - CoinGecko - Finnhub "
            "- 5 December 2026",
            2, GRAY, align='center')
    return cv


def main():
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "entry.png")
    cv = build()
    n = write_png(cv, out)
    print(f"wrote {out} ({cv.w}x{cv.h}, {n} bytes)")
    if n > 1048576:
        print("ERROR: over the 1 MiB cap", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
