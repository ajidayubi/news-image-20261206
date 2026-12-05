#!/usr/bin/env python3
"""The World Today - Sunday 6 December 2026, in one image.

A program that draws a newspaper front page (PNG, 1024x1024) summing up
the world news of Sunday 6 December 2026: one lead story plus five
smaller stories, each naming its source and its date, plus an "In Brief"
strip.  Every story below was reported on 6 December 2026 by the source
named beside it; the program runs with no network, so the news it draws
is carried in this file itself.

Pure Python standard library only: the page is rasterised onto a byte
buffer, the letters are drawn from a small single-stroke vector font
defined here, and the PNG is encoded with zlib.  Nothing is installed,
nothing is fetched, nothing is read from outside this file.

Run:  python3 main.py
Writes: $MAKEFUN_OUTPUT_DIR/entry.png, else /output/entry.png,
        else ./entry.png next to this file.
"""

import os
import struct
import sys
import zlib

W, H = 1024, 1024
PAPER = (253, 251, 243)
INK = (18, 18, 18)
RED = (139, 26, 26)
GREY = (90, 90, 90)
RULE = (40, 40, 40)

# ---------------------------------------------------------------- font
# Single-stroke vector font.  Each glyph is a tuple of strokes; each
# stroke is a tuple of (x, y) points on a grid where x runs 0..6 and
# y runs 0..10 for capitals (baseline y=10), lowercase sit on the same
# baseline with x-height y=7, descenders reach y=13.  A one-point
# stroke renders as a dot.  Drawn at cap height S pixels, one grid
# unit is S/10 pixels.

GLYPHS = {
    "A": (((0, 10), (3, 0), (6, 10)), ((1, 7), (5, 7))),
    "B": (((0, 10), (0, 0), (4, 0), (6, 2), (4, 5), (0, 5)),
          ((0, 5), (4, 5), (6, 7), (4, 10), (0, 10))),
    "C": (((6, 2), (4, 0), (1, 0), (0, 2), (0, 8), (1, 10), (4, 10), (6, 8)),),
    "D": (((0, 10), (0, 0), (4, 0), (6, 2), (6, 8), (4, 10), (0, 10)),),
    "E": (((6, 0), (0, 0), (0, 10), (6, 10)), ((0, 5), (4, 5))),
    "F": (((0, 10), (0, 0), (6, 0)), ((0, 5), (4, 5))),
    "G": (((6, 2), (4, 0), (1, 0), (0, 2), (0, 8), (1, 10), (4, 10),
           (6, 8), (6, 5), (3, 5)),),
    "H": (((0, 10), (0, 0)), ((6, 10), (6, 0)), ((0, 5), (6, 5))),
    "I": (((3, 0), (3, 10)), ((1, 0), (5, 0)), ((1, 10), (5, 10))),
    "J": (((6, 0), (6, 8), (4, 10), (1, 10), (0, 8)),),
    "K": (((0, 10), (0, 0)), ((6, 0), (0, 5), (6, 10))),
    "L": (((0, 0), (0, 10), (6, 10)),),
    "M": (((0, 10), (0, 0), (3, 7), (6, 0), (6, 10)),),
    "N": (((0, 10), (0, 0), (6, 10), (6, 0)),),
    "O": (((1, 0), (5, 0), (6, 2), (6, 8), (5, 10), (1, 10), (0, 8), (0, 2), (1, 0)),),
    "P": (((0, 10), (0, 0), (5, 0), (6, 2), (5, 5), (0, 5)),),
    "Q": (((1, 0), (5, 0), (6, 2), (6, 8), (5, 10), (1, 10), (0, 8), (0, 2), (1, 0)),
          ((4, 7), (6, 10))),
    "R": (((0, 10), (0, 0), (5, 0), (6, 2), (5, 5), (0, 5)), ((3, 5), (6, 10))),
    "S": (((6, 2), (5, 0), (1, 0), (0, 2), (0, 4), (6, 6), (6, 8), (5, 10), (1, 10), (0, 8)),),
    "T": (((0, 0), (6, 0)), ((3, 0), (3, 10))),
    "U": (((0, 0), (0, 8), (1, 10), (5, 10), (6, 8), (6, 0)),),
    "V": (((0, 0), (3, 10), (6, 0)),),
    "W": (((0, 0), (2, 10), (3, 4), (4, 10), (6, 0)),),
    "X": (((0, 0), (6, 10)), ((6, 0), (0, 10))),
    "Y": (((0, 0), (3, 5), (6, 0)), ((3, 5), (3, 10))),
    "Z": (((0, 0), (6, 0), (0, 10), (6, 10)),),
    "a": (((1, 7), (5, 7), (6, 8), (6, 10), (5, 11), (1, 11), (0, 10), (0, 8), (1, 7)),
          ((6, 7), (6, 11))),
    "b": (((0, 0), (0, 11)),
          ((0, 8), (1, 7), (5, 7), (6, 8), (6, 10), (5, 11), (1, 11), (0, 10))),
    "c": (((6, 8), (5, 7), (1, 7), (0, 8), (0, 10), (1, 11), (5, 11), (6, 10)),),
    "d": (((6, 0), (6, 11)),
          ((6, 8), (5, 7), (1, 7), (0, 8), (0, 10), (1, 11), (5, 11), (6, 10))),
    "e": (((5, 7), (1, 7), (0, 8), (0, 10), (1, 11), (5, 11), (6, 10), (6, 9), (0, 9)),),
    "f": (((4, 1), (2, 0), (1, 2), (1, 11)), ((0, 4), (4, 4))),
    "g": (((6, 7), (5, 7), (1, 7), (0, 8), (0, 10), (1, 11), (5, 11), (6, 10),
           (6, 12), (5, 13), (1, 13), (0, 12)),),
    "h": (((0, 0), (0, 11)), ((0, 7), (1, 7), (5, 7), (6, 8), (6, 11))),
    "i": (((2, 7), (2, 11)), ((2, 3), (2, 3))),
    "j": (((4, 7), (4, 12), (3, 13), (1, 13), (0, 12)), ((4, 3), (4, 3))),
    "k": (((0, 0), (0, 11)), ((5, 7), (0, 9), (5, 11))),
    "l": (((2, 0), (2, 11)),),
    "m": (((0, 11), (0, 7), (2, 7), (2, 11)), ((2, 7), (4, 7), (5, 8), (5, 11))),
    "n": (((0, 11), (0, 7), (1, 7), (5, 7), (6, 8), (6, 11)),),
    "o": (((1, 7), (5, 7), (6, 8), (6, 10), (5, 11), (1, 11), (0, 10), (0, 8), (1, 7)),),
    "p": (((0, 7), (0, 13)),
          ((0, 8), (1, 7), (5, 7), (6, 8), (6, 10), (5, 11), (1, 11), (0, 10))),
    "q": (((6, 7), (6, 13)),
          ((6, 8), (5, 7), (1, 7), (0, 8), (0, 10), (1, 11), (5, 11), (6, 10))),
    "r": (((0, 11), (0, 7)), ((0, 7), (1, 7), (4, 7), (5, 8))),
    "s": (((5, 8), (4, 7), (2, 7), (1, 8), (0, 9), (6, 10), (6, 11), (5, 11), (2, 11), (1, 10)),),
    "t": (((2, 0), (2, 11)), ((0, 3), (4, 3)), ((1, 11), (3, 11))),
    "u": (((0, 7), (0, 10), (1, 11), (5, 11), (6, 10), (6, 7)),),
    "v": (((0, 7), (3, 11), (6, 7)),),
    "w": (((0, 7), (1, 11), (3, 8), (5, 11), (6, 7)),),
    "x": (((0, 7), (6, 11)), ((6, 7), (0, 11))),
    "y": (((0, 7), (3, 11), (6, 7)), ((3, 11), (3, 13), (2, 13), (0, 12))),
    "z": (((0, 7), (6, 7), (0, 11), (6, 11)),),
    "0": (((1, 0), (5, 0), (6, 2), (6, 8), (5, 10), (1, 10), (0, 8), (0, 2), (1, 0)),),
    "1": (((1, 2), (3, 0), (3, 10)), ((1, 10), (5, 10))),
    "2": (((0, 2), (1, 0), (5, 0), (6, 2), (6, 4), (0, 10), (6, 10)),),
    "3": (((0, 2), (1, 0), (5, 0), (6, 2), (6, 4), (4, 5), (6, 6), (6, 8), (5, 10), (1, 10), (0, 8)),),
    "4": (((0, 7), (4, 0), (4, 10)), ((0, 7), (5, 7))),
    "5": (((6, 0), (0, 0), (0, 5), (4, 5), (6, 7), (6, 8), (5, 10), (1, 10), (0, 8)),),
    "6": (((5, 0), (1, 0), (0, 2), (0, 8), (1, 10), (5, 10), (6, 8), (6, 6), (5, 5), (1, 5), (0, 6)),),
    "7": (((0, 0), (6, 0), (3, 10)),),
    "8": (((1, 0), (5, 0), (6, 2), (6, 4), (5, 5), (1, 5), (0, 4), (0, 2), (1, 0)),
          ((1, 5), (5, 5), (6, 6), (6, 8), (5, 10), (1, 10), (0, 8), (0, 6), (1, 5))),
    "9": (((6, 4), (6, 2), (5, 0), (1, 0), (0, 2), (0, 4), (1, 5), (5, 5), (6, 6),
           (6, 8), (5, 10), (1, 10), (0, 8)),),
    ".": (((2, 10), (2, 10)),),
    ",": (((2, 10), (2, 10)), ((2, 11), (1, 13))),
    ":": (((2, 3), (2, 3)), ((2, 8), (2, 8))),
    ";": (((2, 8), (2, 8)), ((2, 9), (1, 12))),
    "!": (((2, 0), (2, 8)), ((2, 10), (2, 10))),
    "?": (((1, 2), (1, 0), (5, 0), (6, 2), (6, 4), (4, 6), (2, 6), (2, 8)),
          ((2, 10), (2, 10))),
    "'": (((2, 0), (1, 3)),),
    '"': (((1, 0), (0, 3)), ((4, 0), (3, 3))),
    "(": (((4, 0), (2, 2), (2, 8), (4, 10)),),
    ")": (((2, 0), (4, 2), (4, 8), (2, 10)),),
    "-": (((0, 5), (6, 5)),),
    "/": (((5, 0), (1, 10)),),
    "$": (((3, 0), (3, 10)),
          ((5, 2), (4, 0), (1, 0), (0, 2), (0, 4), (6, 6), (6, 8), (5, 10), (1, 10), (0, 8))),
    "%": (((0, 0), (6, 10)),
          ((1, 0), (3, 0), (4, 1), (4, 2), (3, 3), (1, 3), (0, 2), (0, 1), (1, 0)),
          ((3, 7), (5, 7), (6, 8), (6, 9), (5, 10), (3, 10), (2, 9), (2, 8), (3, 7))),
    "+": (((3, 2), (3, 8)), ((0, 5), (6, 5))),
    "=": (((0, 4), (6, 4)), ((0, 7), (6, 7))),
    "*": (((3, 0), (3, 7)), ((0, 2), (6, 5)), ((6, 2), (0, 5))),
    "#": (((2, 0), (2, 10)), ((4, 0), (4, 10)), ((0, 3), (6, 3)), ((0, 7), (6, 7))),
    "_": (((0, 10), (6, 10)),),
    "|": (((3, 0), (3, 10)),),
}

# Advance width in grid units.  Most glyphs are 7 wide; narrow ones less.
NARROW = {"i": 4, "l": 4, "j": 4, ".": 4, ",": 4, ":": 4, ";": 4, "'": 3,
          "!": 4, "|": 4, " ": 4, "-": 5, "(": 4, ")": 4, "t": 5, "f": 5,
          "r": 5, "1": 5}
WIDE = {"m": 9, "M": 9, "W": 9, "w": 8, "%": 9}


def char_advance(ch):
    if ch in NARROW:
        return NARROW[ch]
    if ch in WIDE:
        return WIDE[ch]
    return 7


def text_width(text, size):
    """Width in pixels of text drawn at cap height `size`."""
    scale = size / 10.0
    return sum(char_advance(c) for c in text) * scale


def wrap_text(text, size, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if text_width(trial, size) <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    """An RGB pixel buffer with tiny drawing primitives."""

    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def fill_rect(self, x0, y0, x1, y1, color):
        x0 = max(0, int(x0)); y0 = max(0, int(y0))
        x1 = min(self.w, int(x1)); y1 = min(self.h, int(y1))
        for y in range(y0, y1):
            i = (y * self.w + x0) * 3
            row = bytes(color) * (x1 - x0)
            self.px[i:i + len(row)] = row

    def disc(self, cx, cy, r, color):
        r = int(r)
        for y in range(cy - r, cy + r + 1):
            dy = y - cy
            dx = int((r * r - dy * dy) ** 0.5) if r * r >= dy * dy else 0
            self.fill_rect(cx - dx, y, cx + dx + 1, y + 1, color)

    def line(self, x0, y0, x1, y1, color, w=1):
        x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        steps = max(dx, dy, 1)
        r = max(1, w // 2)
        for s in range(steps + 1):
            t = s / steps
            self.disc(int(x0 + (x1 - x0) * t), int(y0 + (y1 - y0) * t), r, color)

    def polyline(self, points, color, w=1):
        for a, b in zip(points, points[1:]):
            self.line(a[0], a[1], b[0], b[1], color, w)

    def polygon(self, points, color):
        """Scanline fill of a simple polygon."""
        if len(points) < 3:
            return
        ys = [p[1] for p in points]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            xs = []
            n = len(points)
            for k in range(n):
                x0, y0 = points[k]
                x1, y1 = points[(k + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    t = (y - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for a, b in zip(xs[::2], xs[1::2]):
                self.fill_rect(int(a), y, int(b) + 1, y + 1, color)

    def ellipse(self, cx, cy, rx, ry, color):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = 1.0 - ((y - cy) / ry) ** 2 if ry else 0
            if t < 0:
                continue
            dx = int(rx * t ** 0.5)
            self.fill_rect(cx - dx, y, cx + dx + 1, y + 1, color)

    # ------------------------------------------------------------ text
    def draw_glyph(self, ch, x, baseline, size, color):
        """Draw one glyph; x is the left edge, baseline the baseline y.
        Returns the advance in pixels."""
        scale = size / 10.0
        w = max(1, int(round(size * 0.12)))
        strokes = GLYPHS.get(ch)
        if strokes:
            for stroke in strokes:
                if len(stroke) == 1:
                    gx, gy = stroke[0]
                    self.disc(int(x + gx * scale),
                              int(baseline - (10 - gy) * scale), max(1, w // 2), color)
                else:
                    pts = [(x + gx * scale, baseline - (10 - gy) * scale)
                           for gx, gy in stroke]
                    self.polyline(pts, color, w)
        return char_advance(ch) * scale

    def draw_text(self, x, baseline, text, size, color, align="left"):
        """Draw text; x is the anchor (left edge, or centre when align
        is 'center').  Returns the width drawn."""
        width = text_width(text, size)
        if align == "center":
            x = x - width / 2.0
        cx = x
        for ch in text:
            cx += self.draw_glyph(ch, cx, baseline, size, color)
        return width

    def draw_para(self, x, y, width, text, size, color, leading=None):
        """Draw wrapped text starting at top y; returns the y just
        below the last line's descenders."""
        if leading is None:
            leading = int(size * 1.45)
        lines = wrap_text(text, size, width)
        baseline = y + size
        for line in lines:
            self.draw_text(x, baseline, line, size, color)
            baseline += leading
        return baseline - leading + int(size * 0.35)


def png_bytes(cv):
    """Encode the canvas as a PNG (colour type 2, filter 0 rows)."""
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]

    def chunk(kind, data):
        body = kind + data
        return (struct.pack(">I", len(data)) + body +
                struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))


# ---------------------------------------------------------------- scenes
def scene_box(cv, x, y, w, h, bg):
    cv.fill_rect(x, y, x + w, y + h, bg)
    cv.fill_rect(x, y, x + w, y + 1, INK)
    cv.fill_rect(x, y + h - 1, x + w, y + h, INK)
    cv.fill_rect(x, y, x + 1, y + h, INK)
    cv.fill_rect(x + w - 1, y, x + w, y + h, INK)


def scene_ballot(cv, x, y, w, h):
    """A voting drum with a marble dropping in, and a ballot box."""
    scene_box(cv, x, y, w, h, (220, 233, 242))
    cv.disc(x + int(w * 0.82), y + int(h * 0.22), 13, (247, 214, 90))
    cv.fill_rect(x, y + int(h * 0.72), x + w, y + h, (230, 223, 201))
    # steel drum: body, rim and marble slot
    dx, dy, dw, dh = x + int(w * 0.14), y + int(h * 0.30), int(w * 0.30), int(h * 0.52)
    cv.fill_rect(dx, dy, dx + dw, dy + dh, (46, 125, 79))
    cv.ellipse(dx + dw // 2, dy, dw // 2, 8, (120, 170, 185))
    cv.fill_rect(dx + dw // 2 - 16, dy - 1, dx + dw // 2 + 16, dy + 3, (18, 18, 18))
    cv.line(dx + 4, dy + dh // 3, dx + dw - 4, dy + dh // 3, (120, 170, 185), 2)
    # marble falling into the drum
    cv.disc(dx + dw // 2, dy - 16, 7, (255, 255, 255))
    cv.disc(dx + dw // 2 - 2, dy - 18, 2, (200, 200, 200))
    # ballot box with a paper slip
    bx, by, bw, bh = x + int(w * 0.58), y + int(h * 0.48), int(w * 0.30), int(h * 0.34)
    cv.fill_rect(bx, by, bx + bw, by + bh, (138, 90, 48))
    cv.fill_rect(bx + bw // 2 - 14, by, bx + bw // 2 + 14, by + 4, (18, 18, 18))
    cv.polygon([(bx + 8, by - 18), (bx + 26, by - 18), (bx + 26, by + 2), (bx + 8, by + 2)],
               (255, 255, 255))
    cv.line(bx + 12, by - 12, bx + 22, by - 12, (90, 90, 90), 1)
    cv.line(bx + 12, by - 7, bx + 22, by - 7, (90, 90, 90), 1)


def scene_market(cv, x, y, w, h):
    """A night-session chart: bars and a rising line under a moon."""
    scene_box(cv, x, y, w, h, (253, 243, 207))
    cv.disc(x + int(w * 0.86), y + int(h * 0.20), 11, (240, 200, 60))
    cv.disc(x + int(w * 0.86) - 4, y + int(h * 0.20) - 3, 9, (253, 243, 207))
    base = y + h - 14
    for i in range(5):
        bx = x + 14 + i * (w - 28) // 5
        cv.line(bx, y + 10, bx, base, (210, 200, 160), 1)
    bars = [0.30, 0.42, 0.36, 0.58, 0.78]
    bw = (w - 40) // 7
    for i, f in enumerate(bars):
        bx = x + 18 + i * (bw + 6)
        bh = int((h - 40) * f)
        cv.fill_rect(bx, base - bh, bx + bw, base, (38, 120, 70) if i % 2 == 0 else (200, 90, 40))
    pts = [(x + 16, base - int((h - 40) * 0.28)),
           (x + int(w * 0.30), base - int((h - 40) * 0.44)),
           (x + int(w * 0.52), base - int((h - 40) * 0.38)),
           (x + int(w * 0.74), base - int((h - 40) * 0.62)),
           (x + w - 16, base - int((h - 40) * 0.80))]
    cv.polyline(pts, (18, 90, 50), 3)
    ex, ey = pts[-1]
    cv.polygon([(ex, ey - 8), (ex + 12, ey), (ex, ey + 2)], (18, 90, 50))


def scene_palace(cv, x, y, w, h):
    """A Thai temple with tiered golden roofs under the sun."""
    scene_box(cv, x, y, w, h, (246, 227, 184))
    cv.disc(x + int(w * 0.80), y + int(h * 0.22), 12, (242, 190, 60))
    cv.fill_rect(x, y + int(h * 0.78), x + w, y + h, (214, 190, 150))
    cx = x + w // 2
    # central spire
    cv.polygon([(cx - 26, y + int(h * 0.78)), (cx, y + int(h * 0.12)), (cx + 26, y + int(h * 0.78))],
               (198, 138, 45))
    cv.fill_rect(cx - 2, y + int(h * 0.12) - 8, cx + 3, y + int(h * 0.12) + 2, (140, 90, 20))
    # tiered roofs left and right
    for s, sx in ((-1, cx - 52), (1, cx + 52)):
        for tier in range(3):
            tw = 34 - tier * 8
            ty = y + int(h * 0.78) - tier * 16
            cv.polygon([(sx - tw, ty), (sx, ty - 14), (sx + tw, ty)], (170, 110, 30))
            cv.fill_rect(sx - tw, ty, sx + tw, ty + 4, (120, 70, 20))
    cv.fill_rect(x + int(w * 0.10), y + int(h * 0.78), x + int(w * 0.90), y + int(h * 0.82), (120, 70, 20))


def scene_storm(cv, x, y, w, h):
    """A dark cloud, lightning and rain over flat land."""
    scene_box(cv, x, y, w, h, (201, 214, 226))
    cv.fill_rect(x, y + int(h * 0.80), x + w, y + h, (120, 140, 110))
    cv.fill_rect(x + int(w * 0.22), y + int(h * 0.26), x + int(w * 0.74), y + int(h * 0.50),
                 (70, 90, 112))
    cv.disc(x + int(w * 0.26), y + int(h * 0.38), 16, (70, 90, 112))
    cv.disc(x + int(w * 0.48), y + int(h * 0.32), 20, (70, 90, 112))
    cv.disc(x + int(w * 0.70), y + int(h * 0.38), 16, (70, 90, 112))
    cv.polygon([(x + int(w * 0.48), y + int(h * 0.48)), (x + int(w * 0.42), y + int(h * 0.68)),
                (x + int(w * 0.50), y + int(h * 0.68)), (x + int(w * 0.44), y + int(h * 0.86)),
                (x + int(w * 0.56), y + int(h * 0.60)), (x + int(w * 0.49), y + int(h * 0.60))],
               (240, 189, 0))
    for i in range(5):
        rx = x + 16 + i * (w - 32) // 5
        cv.line(rx, y + int(h * 0.58), rx - 6, y + int(h * 0.74), (74, 107, 138), 2)


def scene_bali(cv, x, y, w, h):
    """A split temple gate on the Bali coast, sun over the sea."""
    scene_box(cv, x, y, w, h, (183, 223, 232))
    cv.disc(x + int(w * 0.78), y + int(h * 0.24), 13, (245, 200, 70))
    cv.fill_rect(x, y + int(h * 0.62), x + w, y + h, (46, 127, 158))
    for i in range(3):
        wy = y + int(h * (0.70 + i * 0.10))
        cv.line(x + 8 + i * 10, wy, x + w - 8 - i * 10, wy, (220, 240, 245), 2)
    # two stepped gate towers
    for sx in (x + int(w * 0.22), x + int(w * 0.62)):
        tw = 26
        for tier in range(4):
            ty = y + int(h * 0.62) - tier * 12
            cv.fill_rect(sx - tw + tier * 5, ty - 12, sx + tw - tier * 5, ty, (138, 109, 75))
        cv.fill_rect(sx - 4, y + int(h * 0.62) - 56, sx + 5, y + int(h * 0.62) - 48, (90, 60, 30))


def scene_chess(cv, x, y, w, h):
    """A wide chessboard strip with a white king and a black pawn."""
    scene_box(cv, x, y, w, h, (240, 217, 181))
    sq = h // 2
    bw = sq * 8
    bx, by = x + (w - bw) // 2, y
    for r in range(2):
        for c in range(8):
            if (r + c) % 2:
                cv.fill_rect(bx + c * sq, by + r * sq, bx + (c + 1) * sq, by + (r + 1) * sq,
                             (181, 136, 99))
    # white king on the left, black pawn on the right
    kx, ky = bx + sq * 2 + sq // 2, y + h
    cv.disc(kx, ky - sq - 6, 10, (255, 255, 255))
    cv.line(kx, ky - sq - 14, kx, ky - sq + 4, (255, 255, 255), 4)
    cv.line(kx - 8, ky - sq - 6, kx + 8, ky - sq - 6, (255, 255, 255), 4)
    cv.polygon([(kx - 13, ky), (kx + 13, ky), (kx + 8, ky - sq + 2),
                (kx - 8, ky - sq + 2)], (255, 255, 255))
    px, py = bx + sq * 5 + sq // 2, y + h
    cv.disc(px, py - sq // 2 - 4, 8, (30, 30, 30))
    cv.polygon([(px - 12, py), (px + 12, py), (px + 7, py - sq // 2),
                (px - 7, py - sq // 2)], (30, 30, 30))


SCENES = {"ballot": scene_ballot, "market": scene_market, "palace": scene_palace,
          "storm": scene_storm, "bali": scene_bali, "chess": scene_chess}

# ---------------------------------------------------------------- stories
# Every story was reported on Sunday 6 December 2026 by the source named.
LEAD = {
    "kicker": "THE GAMBIA VOTES",
    "headline": "Gambia counts votes as Barrow seeks a third term",
    "deck": "Marbles in drums decide a presidency, and the count runs into Sunday night.",
    "body": ("Gambians voted on Saturday in a presidential election, dropping marbles "
             "into steel drums to choose their next leader. President Adama Barrow, in "
             "office since 2017, seeks a third five-year term against six challengers, "
             "led by former vice-president Ousainou Darboe. Polls closed at 5 p.m., and "
             "the electoral commission is expected to announce the result on Sunday night."),
    "source": "REUTERS - BANJUL - 6 DECEMBER 2026",
    "scene": "ballot",
}

CARDS = [
    {"kicker": "MARKETS", "scene": "market",
     "headline": "Nasdaq opens all night as global trading hours begin",
     "body": ("The Nasdaq Stock Market starts Global Trading Hours on Sunday, with a night "
              "session from 9 p.m. to 3:55 a.m. Eastern, Sunday to Thursday, answering "
              "demand from investors worldwide."),
     "source": "NASDAQ - 6 DECEMBER 2026"},
    {"kicker": "THAILAND", "scene": "palace",
     "headline": "Grand Palace shuts for royal cremation rehearsal",
     "body": ("Bangkok's Grand Palace and the Temple of the Emerald Buddha close on Sunday "
              "for a full rehearsal of the processions for the royal cremation of Queen "
              "Sirikit, the Queen Mother."),
     "source": "THE NATION - BANGKOK - 6 DECEMBER 2026"},
    {"kicker": "WEATHER", "scene": "storm",
     "headline": "Mississippi braces for tornadoes and 70 mph winds",
     "body": ("A cold front sweeps Mississippi on Sunday, bringing severe storms, strong "
              "tornadoes and gusts up to 70 mph."),
     "source": "NATIONAL WEATHER SERVICE - 6 DECEMBER 2026"},
    {"kicker": "ASIA", "scene": "bali",
     "headline": "Indonesia pitches a $194bn pipeline in Bali",
     "body": ("Indonesia showcased a $194-billion investment pipeline at the first New Asia "
              "Forum in Bali, courting global investors."),
     "source": "NEW ASIA FORUM - BALI - 6 DECEMBER 2026"},
    {"kicker": "SPORT", "scene": "chess",
     "headline": "Gukesh holds firm in world title game eight",
     "body": ("D. Gukesh drew the eighth game against Javokhir Sindarov, keeping the World "
              "Chess Championship match level."),
     "source": "WORLD CHESS CHAMPIONSHIP - 6 DECEMBER 2026"},
]

BRIEFS = [
    ("Henna recognised by UNESCO as Intangible Cultural Heritage; India's total reaches 17.",
     "UNESCO - 6 DECEMBER 2026"),
    ("KL Rahul named India's ODI vice-captain for the Sri Lanka series, replacing Shreyas Iyer.",
     "THE DAILY JAGRAN - 6 DECEMBER 2026"),
    ("PM Modi attends the police chiefs' conference in Tirupati, Andhra Pradesh.",
     "THE DAILY JAGRAN - 6 DECEMBER 2026"),
]


# ---------------------------------------------------------------- layout
MX = 36                      # left margin; content runs MX .. W-MX
CW = W - 2 * MX              # content width: 952


def rule(cv, y, weight=1):
    cv.fill_rect(MX, y, W - MX, y + weight, RULE)
    return y + weight


def draw_card(cv, x, y, w, card, scene_h, head_size, body_size):
    SCENES[card["scene"]](cv, x, y, w, scene_h)
    yy = y + scene_h + 7
    kicker_size = 12
    cv.draw_text(x, yy + kicker_size, card["kicker"], kicker_size, RED)
    yy += kicker_size + 5
    for line in wrap_text(card["headline"], head_size, w):
        cv.draw_text(x, yy + head_size, line, head_size, INK)
        yy += int(head_size * 1.28)
    yy += 2
    yy = cv.draw_para(x, yy, w, card["body"], body_size, INK)
    yy += 5
    cv.draw_text(x, yy + 11, card["source"], 11, GREY)
    return yy + 15


def draw_lead(cv, y):
    cv.draw_text(MX, y + 15, LEAD["kicker"], 15, RED)
    yy = y + 15 + 10
    for line in wrap_text(LEAD["headline"], 30, CW):
        cv.draw_text(MX, yy + 30, line, 30, INK)
        yy += 38
    yy += 4
    cv.draw_text(MX, yy + 17, LEAD["deck"], 17, GREY)
    yy += 17 + 10
    top = yy
    end = cv.draw_para(MX, top, 600, LEAD["body"], 14, INK)
    SCENES[LEAD["scene"]](cv, 660, top, 328, 150)
    cv.draw_text(MX, end + 4 + 12, LEAD["source"], 12, GREY)
    return max(end + 4 + 12 + 6, top + 150)


def build():
    cv = Canvas(W, H, PAPER)
    y = 26
    rule(cv, y, 1)
    y += 10
    cv.draw_text(W // 2, y + 48, "THE WORLD TODAY", 48, INK, align="center")
    y += 48 + 10
    cv.draw_text(W // 2, y + 13,
                 "SUNDAY, 6 DECEMBER 2026  |  ONE DAY, ONE PAGE  |  THE WORLD IN BRIEF",
                 13, GREY, align="center")
    y += 13 + 8
    rule(cv, y, 3)
    y += 3 + 2
    rule(cv, y, 1)
    y += 1 + 10

    y = draw_lead(cv, y)
    y += 10
    rule(cv, y, 2)
    y += 2 + 10

    # Row of two medium cards.
    row_y = y
    end1 = draw_card(cv, MX, row_y, 466, CARDS[0], 76, 20, 13)
    end2 = draw_card(cv, MX + 486, row_y, 466, CARDS[1], 76, 20, 13)
    y = max(end1, end2) + 6
    rule(cv, y, 1)
    y += 1 + 8

    # Row of three small cards.
    row_y = y
    ends = []
    for i, card in enumerate(CARDS[2:]):
        ends.append(draw_card(cv, MX + i * 324, row_y, 304, card, 66, 17, 12))
    y = max(ends) + 6
    rule(cv, y, 1)
    y += 1 + 6

    # In Brief strip: one line each.
    cv.draw_text(MX, y + 12, "IN BRIEF", 12, RED)
    y += 12 + 4
    for text, source in BRIEFS:
        line = text + " (" + source + ")"
        cv.draw_text(MX, y + 12, line, 12, INK)
        y += 16
    y += 2
    rule(cv, y, 1)
    y += 1 + 5
    cv.draw_text(MX, y + 11,
                 "Sources: Reuters, Nasdaq, The Nation, National Weather Service, "
                 "New Asia Forum, UNESCO, World Chess Championship.", 11, GREY)
    y += 15
    cv.draw_text(MX, y + 11,
                 "Every story on this page was reported on Sunday 6 December 2026.",
                 11, GREY)
    y += 11
    if y > H - 8:
        print("WARNING: layout overflows by %d px" % (y - (H - 8)), file=sys.stderr)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    if not os.path.isdir(out_dir):
        out_dir = os.path.dirname(os.path.abspath(__file__))
    cv = build()
    data = png_bytes(cv)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print("wrote %s (%d bytes, %dx%d)" % (path, len(data), W, H))
    if len(data) > 1048576:
        print("WARNING: over the 1 MiB gate", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
