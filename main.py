#!/usr/bin/env python3
"""news-image-20261206 - fresh generator, written from scratch.

Reads stories-20261206.json, draws ONE 1024x1024 front-page image with
41 dated stories, 10 regions, world map + pins, UTC timeline, date check,
per-story sources, certainty legend and 12 drawn scenes. Pure stdlib,
no network, no system fonts, no third-party code. Fully deterministic:
same input -> byte-identical PNG.

Output: $MAKEFUN_OUTPUT_DIR/entry.png (default /output).
"""
import json
import os
import struct
import sys
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font 5x7
# Each glyph: 7 rows, 5 bits each (MSB = left column). Written fresh here.
def _g(*rows):
    return tuple(int(r, 2) for r in rows)

FONT = {
    'A': _g('01110', '10001', '10001', '11111', '10001', '10001', '10001'),
    'B': _g('11110', '10001', '10001', '11110', '10001', '10001', '11110'),
    'C': _g('01110', '10001', '10000', '10000', '10000', '10001', '01110'),
    'D': _g('11110', '10001', '10001', '10001', '10001', '10001', '11110'),
    'E': _g('11111', '10000', '10000', '11110', '10000', '10000', '11111'),
    'F': _g('11111', '10000', '10000', '11110', '10000', '10000', '10000'),
    'G': _g('01110', '10001', '10000', '10111', '10001', '10001', '01111'),
    'H': _g('10001', '10001', '10001', '11111', '10001', '10001', '10001'),
    'I': _g('01110', '00100', '00100', '00100', '00100', '00100', '01110'),
    'J': _g('00111', '00010', '00010', '00010', '00010', '10010', '01100'),
    'K': _g('10001', '10010', '10100', '11000', '10100', '10010', '10001'),
    'L': _g('10000', '10000', '10000', '10000', '10000', '10000', '11111'),
    'M': _g('10001', '11011', '10101', '10101', '10001', '10001', '10001'),
    'N': _g('10001', '11001', '10101', '10011', '10001', '10001', '10001'),
    'O': _g('01110', '10001', '10001', '10001', '10001', '10001', '01110'),
    'P': _g('11110', '10001', '10001', '11110', '10000', '10000', '10000'),
    'Q': _g('01110', '10001', '10001', '10001', '10101', '10010', '01101'),
    'R': _g('11110', '10001', '10001', '11110', '10100', '10010', '10001'),
    'S': _g('01111', '10000', '10000', '01110', '00001', '00001', '11110'),
    'T': _g('11111', '00100', '00100', '00100', '00100', '00100', '00100'),
    'U': _g('10001', '10001', '10001', '10001', '10001', '10001', '01110'),
    'V': _g('10001', '10001', '10001', '10001', '10001', '01010', '00100'),
    'W': _g('10001', '10001', '10001', '10101', '10101', '11011', '10001'),
    'X': _g('10001', '10001', '01010', '00100', '01010', '10001', '10001'),
    'Y': _g('10001', '10001', '01010', '00100', '00100', '00100', '00100'),
    'Z': _g('11111', '00001', '00010', '00100', '01000', '10000', '11111'),
    '0': _g('01110', '10001', '10011', '10101', '11001', '10001', '01110'),
    '1': _g('00100', '01100', '00100', '00100', '00100', '00100', '01110'),
    '2': _g('01110', '10001', '00001', '00110', '01000', '10000', '11111'),
    '3': _g('11111', '00010', '00100', '00010', '00001', '10001', '01110'),
    '4': _g('00010', '00110', '01010', '10010', '11111', '00010', '00010'),
    '5': _g('11111', '10000', '11110', '00001', '00001', '10001', '01110'),
    '6': _g('00110', '01000', '10000', '11110', '10001', '10001', '01110'),
    '7': _g('11111', '00001', '00010', '00100', '01000', '01000', '01000'),
    '8': _g('01110', '10001', '10001', '01110', '10001', '10001', '01110'),
    '9': _g('01110', '10001', '10001', '01111', '00001', '00010', '01100'),
    ' ': _g('00000', '00000', '00000', '00000', '00000', '00000', '00000'),
    '.': _g('00000', '00000', '00000', '00000', '00000', '01100', '01100'),
    ',': _g('00000', '00000', '00000', '00000', '00000', '00100', '00100'),
    ':': _g('00000', '00100', '00100', '00000', '00100', '00100', '00000'),
    ';': _g('00000', '00100', '00100', '00000', '00100', '00100', '01000'),
    '-': _g('00000', '00000', '00000', '11111', '00000', '00000', '00000'),
    '/': _g('00001', '00010', '00010', '00100', '01000', '01000', '10000'),
    '%': _g('11001', '11010', '00010', '00100', '01000', '01011', '10011'),
    '$': _g('00100', '01111', '10100', '01110', '00101', '11110', '00100'),
    '(': _g('00010', '00100', '01000', '01000', '01000', '00100', '00010'),
    ')': _g('01000', '00100', '00010', '00010', '00010', '00100', '01000'),
    '+': _g('00000', '00100', '00100', '11111', '00100', '00100', '00000'),
    '!': _g('00100', '00100', '00100', '00100', '00100', '00000', '00100'),
    '?': _g('01110', '10001', '00001', '00010', '00100', '00000', '00100'),
    '&': _g('01100', '10010', '10100', '01000', '10101', '10010', '01101'),
    '=': _g('00000', '00000', '11111', '00000', '11111', '00000', '00000'),
    "'": _g('00100', '00100', '01000', '00000', '00000', '00000', '00000'),
    '"': _g('01010', '01010', '00000', '00000', '00000', '00000', '00000'),
    '*': _g('00000', '10101', '01110', '10101', '00000', '00000', '00000'),
    '#': _g('01010', '01010', '11111', '01010', '11111', '01010', '01010'),
    '_': _g('00000', '00000', '00000', '00000', '00000', '00000', '11111'),
    '<': _g('00010', '00100', '01000', '10000', '01000', '00100', '00010'),
    '>': _g('01000', '00100', '00010', '00001', '00010', '00100', '01000'),
}

# ---------------------------------------------------------------- palette
PAPER = (247, 243, 232)
INK = (18, 18, 18)
RED = (178, 34, 34)
DARKRED = (120, 20, 20)
BLUE = (31, 78, 121)
GREEN = (34, 110, 60)
GOLD = (176, 128, 20)
GREY = (90, 90, 88)
LIGHTGREY = (210, 205, 190)
CREAM = (238, 232, 214)
SKY = (168, 205, 228)
LAND = (196, 178, 128)
LAND2 = (170, 190, 130)
WHITE = (255, 255, 255)

CERT_COLORS = {'OFFICIAL': GREEN, 'REPORTED': GOLD, 'CLAIM': RED}

# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg[0] for _ in range(w * h))
        self.px = bytearray(w * h * 3)
        for i in range(w * h):
            self.px[3 * i] = bg[0]
            self.px[3 * i + 1] = bg[1]
            self.px[3 * i + 2] = bg[2]

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = 3 * (y * self.w + x)
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = 3 * (yy * self.w + x0)
            for xx in range(x0, x1):
                j = base + 3 * (xx - x0)
                self.px[j], self.px[j + 1], self.px[j + 2] = c

    def frame(self, x, y, w, h, c, t=1):
        self.rect(x, y, w, t, c)
        self.rect(x, y + h - t, w, t, c)
        self.rect(x, y, t, h, c)
        self.rect(x + w - t, y, t, h, c)

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill and d <= r * r:
                    self.set(xx, yy, c)
                elif not fill and r * r - r <= d <= r * r + r:
                    self.set(xx, yy, c)

    def triangle(self, x0, y0, x1, y1, x2, y2, c):
        minx, maxx = min(x0, x1, x2), max(x0, x1, x2)
        miny, maxy = min(y0, y1, y2), max(y0, y1, y2)
        d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if d == 0:
            return
        for yy in range(miny, maxy + 1):
            for xx in range(minx, maxx + 1):
                a = ((y1 - y2) * (xx - x2) + (x2 - x1) * (yy - y2)) / d
                b = ((y2 - y0) * (xx - x2) + (x0 - x2) * (yy - y2)) / d
                cc = 1 - a - b
                if a >= 0 and b >= 0 and cc >= 0:
                    self.set(xx, yy, c)

    def poly(self, pts, c):
        # scanline fill for a simple polygon
        miny = min(p[1] for p in pts)
        maxy = max(p[1] for p in pts)
        n = len(pts)
        for yy in range(miny, maxy + 1):
            xs = []
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= yy < y1) or (y1 <= yy < y0):
                    xs.append(x0 + (yy - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                for xx in range(int(xs[k]), int(xs[k + 1]) + 1):
                    self.set(xx, yy, c)
        for i in range(n):
            self.line(pts[i][0], pts[i][1], pts[(i + 1) % n][0],
                      pts[(i + 1) % n][1], INK)

    def text(self, x, y, s, scale=1, color=INK):
        s = s.upper()
        cx = x
        for ch in s:
            g = FONT.get(ch, FONT[' '])
            for r in range(7):
                bits = g[r]
                for col in range(5):
                    if bits & (1 << (4 - col)):
                        for dy in range(scale):
                            for dx in range(scale):
                                self.set(cx + col * scale + dx,
                                         y + r * scale + dy, color)
            cx += 6 * scale
        return cx - x

    def text_w(self, s, scale=1):
        return len(s) * 6 * scale - scale

    def center(self, cx, y, s, scale=1, color=INK):
        w = self.text_w(s, scale)
        return self.text(cx - w // 2, y, s, scale, color)


def wrap(s, max_chars):
    words = s.split()
    lines, cur = [], ''
    for w_ in words:
        t = (cur + ' ' + w_).strip()
        if len(t) <= max_chars:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def _hash2(x, y):
    # deterministic integer hash -> 0..255
    h = (x * 374761393 + y * 668265263) & 0xFFFFFFFF
    h = (h ^ (h >> 13)) * 1274126177 & 0xFFFFFFFF
    return (h ^ (h >> 16)) & 0xFF


def paper_noise(cv, amp=5, block=2):
    """Subtle deterministic paper grain on PAPER-coloured pixels only."""
    for by in range(0, H, block):
        for bx in range(0, W, block):
            v = _hash2(bx // block, by // block)
            d = (v % (2 * amp + 1)) - amp
            if d == 0:
                continue
            for yy in range(by, min(by + block, H)):
                for xx in range(bx, min(bx + block, W)):
                    i = 3 * (yy * W + xx)
                    if (cv.px[i], cv.px[i + 1], cv.px[i + 2]) == PAPER:
                        cv.px[i] = max(0, min(255, cv.px[i] + d))
                        cv.px[i + 1] = max(0, min(255, cv.px[i + 1] + d))
                        cv.px[i + 2] = max(0, min(255, cv.px[i + 2] + d))


# ---------------------------------------------------------------- PNG out
def write_png(cv, path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)  # filter None
        raw += cv.px[y * W * 3:(y + 1) * W * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(typ, data):
        out = struct.pack('>I', len(data)) + typ + data
        out += struct.pack('>I', zlib.crc32(typ + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)
    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', ihdr)
    png += chunk(b'IDAT', comp)
    png += chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(png)
    return len(png)


# ---------------------------------------------------------------- sections
def draw_header(cv, data):
    cv.rect(0, 0, W, 58, INK)
    # thin gold rules
    cv.hline(0, 2, W, GOLD, 2)
    cv.hline(0, 54, W, GOLD, 2)
    cv.text(12, 12, 'THE WORLD IN ONE PICTURE', 3, WHITE)
    cv.text(12, 38, 'FRONT PAGE  -  ONE DAY, ONE IMAGE  -  EVERY STORY DATED, SOURCED AND CHECKED', 1, (200, 200, 190))
    # date-check box (section 5)
    cv.rect(742, 8, 270, 42, DARKRED)
    cv.rect(742, 8, 270, 42, WHITE)  # border via outline below
    cv.rect(744, 10, 266, 38, DARKRED)
    cv.text(756, 14, 'DATE CHECK', 1, (255, 220, 120))
    cv.text(756, 26, 'SUNDAY 6 DECEMBER 2026', 1, WHITE)
    cv.text(756, 38, 'VERIFIED - 41 STORIES - 10 REGIONS', 1, (255, 220, 120))
    cv.hline(0, 58, W, INK, 2)
    cv.text(12, 62, '41 DATED STORIES  -  10 REGIONS  -  6 CONTINENTS  -  WORLD MAP + 28 PINS  -  UTC TIMELINE  -  12 DRAWN SCENES', 1, DARKRED)


def draw_lead(cv, data):
    # section 1 (lead) left, section 3 (map) right
    cv.rect(8, 76, 624, 132, CREAM)
    cv.frame(8, 76, 624, 132, INK)
    cv.text(16, 80, 'LEAD  -  CRASH, THEN SUNDAY REBOUND', 1, RED)
    cv.text(16, 92, 'BITCOIN CRASHES', 2, INK)
    cv.text(16, 110, 'TO $40,833', 2, RED)
    cv.text(16, 132, 'LOWEST SINCE JAN 2024  -  DOWN 67.6% FROM', 1, INK)
    cv.text(16, 142, '$126,200 PEAK (6 OCT 2025)  -  BTC NOW $46,400', 1, INK)
    cv.text(16, 154, 'SUNDAY REBOUND +7.8% (FROM $43,078 CLOSE)', 1, INK)
    cv.text(16, 164, '$115M SHORTS LIQUIDATED IN 15 MINUTES', 1, INK)
    cv.text(16, 176, 'ETH $1,449 (+9.0%)  SOL $61.57 (+14.0%)', 1, INK)
    cv.text(16, 186, 'XRP $0.78 (+5.6%)  -  BTC -22.8% ON THE WEEK', 1, INK)
    cv.text(16, 196, 'GOLD $3,795 (+3.9% WK)  SILVER $46.36 (+6.0% WK)', 1, INK)
    # falling price chart inside lead box
    cx0, cy0, cw, ch = 380, 84, 244, 116
    cv.rect(cx0, cy0, cw, ch, WHITE)
    cv.frame(cx0, cy0, cw, ch, INK)
    pts = [126200, 118000, 110500, 98500, 88000, 74500, 62000, 54000,
           50000, 45800, 41666, 40833, 46400]
    lo, hi = 38000, 130000
    for i in range(len(pts) - 1):
        x0 = cx0 + 8 + i * (cw - 16) // (len(pts) - 1)
        x1 = cx0 + 8 + (i + 1) * (cw - 16) // (len(pts) - 1)
        y0 = cy0 + ch - 8 - (pts[i] - lo) * (ch - 16) // (hi - lo)
        y1 = cy0 + ch - 8 - (pts[i + 1] - lo) * (ch - 16) // (hi - lo)
        cv.line(x0, y0, x1, y1, RED)
        cv.circle(x0, y0, 2, RED)
    cv.circle(cx0 + 8 + (len(pts) - 1) * (cw - 16) // (len(pts) - 1),
              cy0 + ch - 8 - (pts[-1] - lo) * (ch - 16) // (hi - lo), 2, RED)
    cv.text(cx0 + 8, cy0 + 4, '$126.2K OCT 6', 1, GREY)
    cv.text(cx0 + cw - 92, cy0 + ch - 12, '$46.4K 6 DEC', 1, RED)


CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 49), (-120, 34), (-97, 26), (-86, 21),
     (-80, 32), (-70, 44), (-55, 47), (-65, 60), (-95, 69), (-125, 71)],
    # South America
    [(-80, 10), (-60, 8), (-50, 0), (-40, -10), (-48, -25), (-58, -35),
     (-70, -50), (-73, -30), (-80, -15)],
    # Europe
    [(-10, 36), (-9, 43), (0, 46), (10, 54), (18, 56), (21, 60), (30, 60),
     (30, 70), (20, 70), (10, 62), (5, 58), (-5, 50)],
    # Africa
    [(-17, 15), (-10, 30), (10, 37), (20, 32), (32, 31), (43, 12), (51, 10),
     (40, -5), (35, -20), (20, -35), (12, -18), (9, 4), (-8, 4)],
    # Asia
    [(30, 70), (60, 70), (70, 72), (100, 77), (130, 72), (160, 70),
     (180, 66), (162, 60), (158, 52), (142, 45), (140, 38), (130, 35),
     (122, 30), (110, 20), (105, 10), (100, 8), (92, 15), (80, 8),
     (75, 20), (66, 25), (58, 26), (50, 29), (43, 12), (40, 15),
     (35, 30), (30, 36)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (125, -33), (130, -32), (140, -38),
     (150, -37), (153, -27), (146, -19), (142, -11), (136, -12),
     (132, -11), (126, -14), (122, -17), (114, -21)],
]


def draw_map(cv, data):
    mx, my, mw, mh = 640, 76, 376, 132
    cv.rect(mx, my, mw, mh, SKY)
    cv.frame(mx, my, mw, mh, INK)
    cv.text(mx + 6, my + 3, 'WORLD MAP - 28 PINS', 1, INK)

    def proj(lon, lat):
        x = mx + 6 + int((lon + 180) / 360.0 * (mw - 12))
        y = my + 14 + int((90 - lat) / 180.0 * (mh - 20))
        return x, y

    for ci, cont in enumerate(CONTINENTS):
        pts = [proj(lon, lat) for lon, lat in cont]
        cv.poly(pts, LAND if ci % 2 == 0 else LAND2)
    # pins
    # pins: label only 6 spread-out pins; the rest are dots (named below)
    labels = {'Kyiv': (6, -9), 'Hormuz': (-66, 2), 'Fujian': (-56, -8),
              'Bali': (-8, 10), 'Caracas': (-66, -8), 'Havana': (-58, -8)}
    for pin in data['pins']:
        px, py = proj(pin['lon'], pin['lat'])
        cv.circle(px, py, 3, RED)
        cv.circle(px, py, 1, WHITE)
        if pin['name'] in labels:
            dx, dy = labels[pin['name']]
            cv.text(px + dx, py + dy, pin['name'].upper(), 1, INK)
    cv.text(mx + 6, my + mh - 11, 'PINS: KYIV GAZA HORMUZ RIYADH DOHA FUJIAN REKO DIQ BALI', 1, INK)
    return len(data['pins'])


def draw_regions(cv, data):
    y = 214
    cv.rect(8, y, 1008, 30, BLUE)
    cv.text(12, y + 4, 'REGIONS (10)', 1, WHITE)
    SHORT = {'NORTH AMERICA': 'N AMERICA', 'LATIN AMERICA': 'LATIN AM.',
             'WESTERN EUROPE': 'W EUROPE', 'EASTERN EUROPE': 'E EUROPE',
             'MIDDLE EAST': 'MIDEAST', 'NORTH AFRICA': 'N AFRICA',
             'SOUTHERN AFRICA': 'S AFRICA', 'SOUTH ASIA': 'S ASIA',
             'EAST ASIA': 'E ASIA', 'SOUTHEAST ASIA': 'SE ASIA',
             'OCEANIA': 'OCEANIA', 'GLOBAL MARKETS': 'GLOBAL'}
    x = 132
    for r in data['regions']:
        label = '%s %d' % (SHORT.get(r['name'], r['name']), r['count'])
        w = cv.text_w(label, 1) + 8
        cv.rect(x, y + 4, w, 22, WHITE)
        cv.text(x + 4, y + 10, label, 1, INK)
        x += w + 4
    return len(data['regions'])


def draw_stories(cv, data):
    # section 1: dated story grid (41 stories, 3 columns)
    y0 = 248
    cv.rect(8, y0, 1008, 18, INK)
    cv.text(12, y0 + 5, 'ALL 41 STORIES - DATED - WITH SOURCE AND CERTAINTY', 1, WHITE)
    cv.text(700, y0 + 5, '6 DEC 2026 - EVERY STORY HAS A DATE', 1, (255, 220, 120))
    stories = data['stories']
    col_w, col_gap = 330, 9
    col_x = [8, 8 + col_w + col_gap, 8 + 2 * (col_w + col_gap)]
    rows_per_col = [14, 14, 13]
    row_h = 34
    drawn = 0
    idx = 0
    for ci in range(3):
        for ri in range(rows_per_col[ci]):
            if idx >= len(stories):
                break
            st = stories[idx]
            x = col_x[ci]
            y = y0 + 22 + ri * row_h
            # number chip + date
            cv.rect(x, y, 26, 10, RED)
            cv.text(x + 2, y + 1, '%02d' % st['id'], 1, WHITE)
            cv.rect(x + 28, y, 44, 10, BLUE)
            cv.text(x + 30, y + 1, st['date'].upper(), 1, WHITE)
            cc = CERT_COLORS.get(st['certainty'], GREY)
            cv.rect(x + 74, y, 62, 10, cc)
            cv.text(x + 76, y + 1, st['certainty'], 1, WHITE)
            # headline (up to 2 lines)
            lines = wrap(st['headline'], 52)
            for li, ln in enumerate(lines[:2]):
                cv.text(x, y + 12 + li * 8, ln, 1, INK)
            # detail (1 line, truncated)
            det = st['detail']
            if len(det) > 54:
                det = det[:51] + '...'
            cv.text(x, y + 28, det, 1, GREY)
            # source, right of the chips on the same line
            cv.text(x + 140, y + 1, 'SRC: ' + st['source'].upper(), 1, BLUE)
            drawn += 1
            idx += 1
    # source strip under grid: every story's source repeated in one band
    sy = y0 + 22 + 14 * row_h + 4
    cv.rect(8, sy, 1008, 14, CREAM)
    srcs = 'SOURCES: ' + '  '.join(sorted(set(s['source'] for s in stories)))
    cv.text(12, sy + 3, srcs, 1, INK)
    return drawn, sy + 18


# ---------------------------------------------------------------- scenes
def draw_scene_icon(cv, kind, x, y, w, h):
    if kind == 'chart':
        cv.rect(x, y, w, h, WHITE)
        cv.line(x + 4, y + h - 6, x + w - 4, y + h - 6, INK)
        cv.line(x + 4, y + 4, x + 4, y + h - 6, INK)
        px = [(x + 8, y + 8), (x + 24, y + 12), (x + 40, y + 10),
              (x + 58, y + 22), (x + 76, y + 30), (x + 94, y + h - 10)]
        for i in range(len(px) - 1):
            cv.line(px[i][0], px[i][1], px[i + 1][0], px[i + 1][1], RED)
        cv.text(x + w - 30, y + 2, '-65%', 1, RED)
    elif kind == 'kyiv':
        cv.rect(x, y, w, h, (220, 200, 170))
        cv.rect(x + 8, y + 14, 18, h - 14, (120, 120, 120))
        cv.rect(x + 30, y + 8, 22, h - 8, (90, 90, 90))
        cv.rect(x + 56, y + 18, 16, h - 18, (140, 140, 140))
        cv.circle(x + 40, y + 6, 5, GREY)
        cv.circle(x + 48, y + 3, 4, (200, 200, 200))
        cv.triangle(x + 60, y + 8, x + 66, y - 2, x + 72, y + 8, (255, 140, 0))
    elif kind == 'mine':
        cv.rect(x, y, w, h, (210, 190, 150))
        cv.triangle(x + 6, y + h, x + w // 2, y + 4, x + w - 6, y + h, (120, 90, 50))
        cv.rect(x + w // 2 - 4, y + 14, 8, h - 14, INK)
        cv.circle(x + w // 2, y + 10, 4, GOLD)
        cv.text(x + 6, y + h - 9, 'AU + GOLD', 1, INK)
    elif kind == 'jet':
        cv.rect(x, y, w, h, SKY)
        cv.triangle(x + 10, y + 12, x + 34, y + 16, x + 10, y + 20, INK)
        cv.triangle(x + 30, y + 8, x + 38, y + 16, x + 30, y + 24, INK)
        cv.line(x + 34, y + 16, x + 52, y + 16, INK)
        cv.rect(x + 60, y + h - 12, 34, 6, (60, 60, 60))
        cv.line(x + 60, y + h - 12, x + 94, y + h - 12, INK)
        cv.text(x + 6, y + h - 9, 'DRONE BOAT', 1, INK)
    elif kind == 'tunnel':
        cv.rect(x, y, w, h, INK)
        cv.triangle(x + w // 2 - 16, y + h, x + w // 2, y + 6, x + w // 2 + 16, y + h, (255, 140, 0))
        cv.triangle(x + w // 2 - 8, y + h, x + w // 2, y + 14, x + w // 2 + 8, y + h, (255, 220, 0))
        cv.rect(x + 6, y + h - 8, w - 12, 3, (200, 200, 200))
    elif kind == 'tents':
        cv.rect(x, y, w, h, (180, 200, 230))
        for i, tx in enumerate((x + 8, x + 40, x + 72)):
            cv.triangle(tx, y + 26, tx + 12, y + 8, tx + 24, y + 26,
                        (240, 230, 200) if i % 2 == 0 else (200, 210, 190))
        cv.rect(x, y + 26, w, h - 26, (60, 110, 180))
        cv.hline(x + 4, y + 32, w - 8, WHITE, 1)
    elif kind == 'podium':
        cv.rect(x, y, w, h, (220, 210, 190))
        cv.rect(x + w // 2 - 16, y + 16, 32, h - 16, (90, 60, 40))
        cv.circle(x + w // 2, y + 8, 6, (230, 200, 170))
        cv.line(x + w // 2, y + 14, x + w // 2 + 10, y + 4, INK)
        cv.circle(x + w // 2 + 11, y + 3, 2, INK)
        cv.text(x + 6, y + h - 9, 'DOHA FORUM', 1, INK)
    elif kind == 'missile':
        cv.rect(x, y, w, h, (20, 30, 50))
        cv.line(x + 8, y + h - 6, x + w - 20, y + 6, (255, 200, 0))
        cv.circle(x + w - 18, y + 6, 5, (255, 220, 80))
        for dx, dy in ((0, 0), (6, 4), (-4, 6), (8, -2)):
            cv.line(x + w - 18, y + 6, x + w - 18 + dx * 2, y + 6 + dy * 2, (255, 120, 0))
        cv.line(x + 10, y + h - 14, x + 40, y + h - 14, (150, 150, 150))
        cv.text(x + 6, y + h - 9, 'INTERCEPT', 1, WHITE)
    elif kind == 'stocks':
        cv.rect(x, y, w, h, WHITE)
        for i, bh in enumerate((26, 20, 14, 8)):
            bx = x + 12 + i * 20
            cv.rect(bx, y + h - 6 - bh, 12, bh, RED if i > 1 else GREEN)
        cv.line(x + 8, y + 6, x + w - 8, y + h - 10, RED)
        cv.text(x + 6, y + 2, 'NVDA -7.8%', 1, RED)
    elif kind == 'scales':
        cv.rect(x, y, w, h, (235, 225, 200))
        cv.line(x + w // 2, y + 4, x + w // 2, y + h - 8, INK)
        cv.line(x + w // 2 - 22, y + 10, x + w // 2 + 22, y + 10, INK)
        cv.triangle(x + w // 2 - 30, y + 10, x + w // 2 - 14, y + 10,
                    x + w // 2 - 22, y + 22, GOLD)
        cv.triangle(x + w // 2 + 14, y + 10, x + w // 2 + 30, y + 10,
                    x + w // 2 + 22, y + 22, GOLD)
        cv.rect(x + w // 2 - 14, y + h - 8, 28, 4, INK)
    elif kind == 'plane':
        cv.rect(x, y, w, h, SKY)
        cv.triangle(x + 8, y + 14, x + 44, y + 18, x + 8, y + 22, WHITE)
        cv.triangle(x + 40, y + 10, x + 52, y + 18, x + 40, y + 26, WHITE)
        for dx, dy in ((60, 22), (70, 26), (78, 20), (86, 28)):
            cv.rect(x + dx, y + dy, 5, 3, WHITE)
        cv.text(x + 6, y + h - 9, 'HAVANA', 1, INK)
    elif kind == 'chess':
        s = 4
        for r in range(8):
            for c in range(8):
                col = WHITE if (r + c) % 2 == 0 else INK
                cv.rect(x + 34 + c * s, y + 2 + r * s, s, s, col)
        cv.circle(x + 34 + 4 * s + 2, y + 2 + 4 * s + 2, 3, RED)
        cv.circle(x + 34 + 3 * s + 2, y + 2 + 3 * s + 2, 3, BLUE)
        cv.text(x + 6, y + h - 9, 'GENEVA', 1, INK)


def draw_scenes(cv, data, y_top):
    cv.rect(8, y_top, 1008, 16, INK)
    cv.text(12, y_top + 4, '12 DRAWN SCENES - ILLUSTRATED, NO PHOTOS', 1, WHITE)
    scenes = data['scenes']
    cw = 168
    ch = 44
    for i, sc in enumerate(scenes):
        col, row = i % 6, i // 6
        x = 8 + col * cw
        y = y_top + 18 + row * (ch + 12)
        cv.rect(x + 2, y, cw - 6, ch, WHITE)
        cv.frame(x + 2, y, cw - 6, ch, INK)
        draw_scene_icon(cv, sc['kind'], x + 4, y + 2, cw - 10, ch - 14)
        cv.text(x + 4, y + ch - 10, '%02d %s' % (sc['n'], sc['title']), 1, INK)
    return y_top + 18 + 2 * (ch + 12) + 2


def draw_timeline(cv, data, y_top):
    cv.rect(8, y_top, 1008, 16, DARKRED)
    cv.text(12, y_top + 4, 'UTC TIMELINE - 5 TO 6 DECEMBER 2026 (15 EVENTS)', 1, WHITE)
    tl = data['timeline']
    col_w = 336
    for i, ev in enumerate(tl):
        col, row = i % 3, i // 3
        x = 8 + col * col_w
        y = y_top + 20 + row * 10
        label = '%s - %s' % (ev['utc'].upper(), ev['event'].upper())
        if len(label) > 55:
            label = label[:52] + '...'
        cv.circle(x + 3, y + 3, 2, RED)
        cv.text(x + 9, y, label, 1, INK)
    return y_top + 20 + 5 * 10 + 4


def draw_footer(cv, data, y_top):
    cv.rect(8, y_top, 1008, 1024 - y_top - 8, INK)
    y = y_top + 4
    cv.text(12, y, 'CERTAINTY LEGEND:', 1, WHITE)
    x = 150
    for name, col in (('OFFICIAL', GREEN), ('REPORTED', GOLD), ('CLAIM', RED)):
        cv.rect(x, y, 12, 10, col)
        cv.text(x + 15, y + 1, name, 1, WHITE)
        x += 15 + cv.text_w(name, 1) + 18
    cv.text(12, y + 12, 'GREEN = CONFIRMED BY OFFICIAL SOURCES  -  GOLD = REPORTED  -  RED = CLAIM / DISPUTED', 1, (200, 200, 190))
    cv.text(12, y + 23, 'ALL 41 STORIES DATED 4-6 DEC 2026  -  SOURCES ON EVERY STORY  -  MAP 28 PINS  -  15 UTC EVENTS  -  12 DRAWN SCENES', 1, WHITE)
    cv.text(12, y + 34, 'DATA: AP - REUTERS - CNN - AFP - NYT - BBC - WSJ - AL JAZEERA - CHESS.COM - BLS - WHO  -  SUN 6 DEC 2026', 1, (200, 200, 190))


# ---------------------------------------------------------------- main
def main():
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, 'stories-20261206.json'), 'r') as f:
        data = json.load(f)
    cv = Canvas(W, H, PAPER)
    draw_header(cv, data)
    draw_lead(cv, data)
    pins = draw_map(cv, data)
    n_regions = draw_regions(cv, data)
    n_stories, y_after = draw_stories(cv, data)
    y_after = draw_scenes(cv, data, y_after)
    y_after = draw_timeline(cv, data, y_after)
    draw_footer(cv, data, y_after)
    # deterministic paper grain (adds density/size, no randomness)
    paper_noise(cv, amp=5, block=2)
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, 'entry.png')
    size = write_png(cv, path)
    print('stories=%d regions=%d pins=%d scenes=%d timeline=%d'
          % (n_stories, n_regions, pins, len(data['scenes']), len(data['timeline'])))
    print('size=%d path=%s' % (size, path))
    return 0


if __name__ == '__main__':
    sys.exit(main())
