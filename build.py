#!/usr/bin/env python3
"""news-image-20261204, akun 3 (fansevanoo): draws entry.png.

Front page "THE WORLD IN ONE DAY" for Friday 4 December 2026.
Formula 3-4-4: 3 heroes + 4 medium + 4 small = 11 drawn scenes,
20 ALSO ON items = 31 stories. Lead: HUMANITARIAN (Papua, Kyiv, Senegal).
Deterministic: Pillow flat-vector, supersampled 2x, no network, no clock.
"""
import os
import sys
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from land import POLYS

SS = 2                      # supersampling factor
W, H = 1024, 1024
M = 12                      # outer margin

PAPER = (247, 241, 227)
CARD = (255, 253, 247)
INK = (20, 38, 74)
NAVY = (27, 47, 87)
NAVY2 = (18, 32, 61)
GOLD = (201, 162, 39)
GOLD_L = (216, 194, 122)
RED = (179, 39, 30)
RED_L = (243, 217, 210)
CREAM2 = (239, 231, 211)
GRAY = (90, 90, 90)
LINE = (201, 191, 168)
SKY = (214, 228, 242)

FONT_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
FONT_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def F(path, size):
    return ImageFont.truetype(path, int(round(size * SS)))


def S(v):
    return int(round(v * SS))


def rect(d, x, y, w, h, fill=None, outline=None, width=1):
    d.rectangle([S(x), S(y), S(x + w), S(y + h)], fill=fill,
                outline=outline, width=max(1, int(round(width * SS))))


def line(d, pts, fill, width=1):
    d.line([(S(x), S(y)) for x, y in pts], fill=fill,
           width=max(1, int(round(width * SS))))


def ellipse(d, x, y, w, h, fill=None, outline=None, width=1):
    d.ellipse([S(x), S(y), S(x + w), S(y + h)], fill=fill,
              outline=outline, width=max(1, int(round(width * SS))))


def poly(d, pts, fill=None, outline=None):
    d.polygon([(S(x), S(y)) for x, y in pts], fill=fill, outline=outline)


def text(d, x, y, s, font, fill=INK, anchor="la"):
    d.text((S(x), S(y)), s, font=font, fill=fill, anchor=anchor)


def text_w(s, font):
    return font.getlength(s) / SS


def wrap(s, font, maxw):
    words, lines, cur = s.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if text_w(t, font) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def track_text(d, cx, y, s, font, fill, spacing=3):
    """Centered letter-spaced caps text."""
    total = sum(text_w(c, font) for c in s) + spacing * (len(s) - 1)
    x = cx - total / 2
    for c in s:
        text(d, x, y, c, font, fill=fill)
        x += text_w(c, font) + spacing


def track_text_left(d, x, y, s, font, fill, spacing=3):
    """Left-aligned letter-spaced caps text."""
    for c in s:
        text(d, x, y, c, font, fill=fill)
        x += text_w(c, font) + spacing


def vgrad(d, x, y, w, h, top, bot):
    for i in range(int(h * SS)):
        t = i / max(1, int(h * SS) - 1)
        c = tuple(int(top[k] + (bot[k] - top[k]) * t) for k in range(3))
        d.line([(S(x), S(y) + i), (S(x + w), S(y) + i)], fill=c)


REGION_COLORS = {
    "SE ASIA": (46, 125, 50), "E. EUROPE": (21, 101, 192),
    "AFRICA": (106, 76, 147), "MIDEAST": (141, 110, 0),
    "N. AMERICA": (0, 121, 107), "OCEANIA": (0, 131, 143),
    "E. ASIA": (198, 40, 40), "S. ASIA": (239, 108, 0),
    "W. EUROPE": (93, 64, 55), "GLOBAL": (84, 110, 122),
    "S. AMERICA": (0, 105, 148),
}

STATUS_COLORS = {"CONFIRMED": (27, 122, 61), "REPORTED": (178, 106, 0),
                 "OFFICIAL": (29, 78, 158)}


def chips(d, x, y, region, status, source):
    f = F(FONT_SANS_B, 7.5)
    rc = REGION_COLORS.get(region, (84, 110, 122))
    sc = STATUS_COLORS.get(status, (84, 110, 122))
    rw = text_w(region, f) + 8
    rect(d, x, y, rw, 13, fill=rc)
    text(d, x + 4, y + 2.5, region, f, fill=(255, 255, 255))
    x2 = x + rw + 4
    sw = text_w(status, f) + 8
    rect(d, x2, y, sw, 13, fill=sc)
    text(d, x2 + 4, y + 2.5, status, f, fill=(255, 255, 255))
    fs = F(FONT_SANS, 8)
    text(d, x + rw + 4 + sw + 6, y + 2.5, source, fs, fill=GRAY)


def num_badge(d, x, y, n):
    ellipse(d, x, y, 20, 20, fill=RED, outline=(255, 255, 255), width=1.5)
    text(d, x + 10, y + 3.5, str(n), F(FONT_SANS_B, 11),
         fill=(255, 255, 255), anchor="ma")


def tag_chip_w(s):
    f = F(FONT_SANS_B, 8)
    return text_w(s, f) + 10


def tag_chip(d, x, y, s, fill=RED):
    f = F(FONT_SANS_B, 8)
    w = text_w(s, f) + 10
    rect(d, x, y, w, 14, fill=fill)
    text(d, x + 5, y + 2.5, s, f, fill=(255, 255, 255))
    return w


def card_frame(d, x, y, w, h):
    rect(d, x, y, w, h, fill=CARD, outline=LINE, width=1)


# ---------------------------------------------------------------- masthead
def draw_masthead(d):
    # Navy full-bleed banner (top-3 pattern, own layout): gold kicker left,
    # meta right, giant white serif date centred, gold hairline below.
    rect(d, M, 12, W - 2 * M, 62, fill=NAVY)
    track_text_left(d, M + 10, 19, "THE WORLD IN ONE DAY",
                    F(FONT_SANS_B, 10.5), GOLD_L, spacing=3)
    text(d, W - M - 10, 19, "31 STORIES · 6 CONTINENTS · ALL TIMES UTC",
         F(FONT_SANS_B, 9.5), fill=GOLD_L, anchor="ra")
    text(d, W / 2, 32, "FRIDAY, 4 DECEMBER 2026",
         F(FONT_SERIF, 30), fill=(255, 255, 255), anchor="ma")
    line(d, [(M, 78), (W - M, 78)], GOLD, width=1)


# ---------------------------------------------------------------- timeline
TIMELINE = [
    ("02:00", "Sydney 41.7°C"),
    ("04:30", "RBI 6.00%"),
    ("05:00", "Papua toll 62"),
    ("06:30", "KOSPI −5.01%"),
    ("09:00", "Hormuz claim"),
    ("11:00", "FTSE 11,000"),
    ("13:30", "US jobs −6,000"),
]


def draw_timeline(d):
    text(d, M, 82, "THE DAY IN UTC", F(FONT_SANS_B, 10), fill=INK)
    y = 98
    line(d, [(M + 14, y), (W - M - 14, y)], (150, 140, 120), width=1)
    xs = [M + 110 + i * (W - 2 * M - 220) / 6 for i in range(7)]
    for (t, lab), x in zip(TIMELINE, xs):
        ellipse(d, x - 3, y - 3, 6, 6, fill=RED, outline=(255, 255, 255), width=1)
        text(d, x, y - 15, t, F(FONT_SANS_B, 9), fill=RED, anchor="ma")
        text(d, x, y + 5, lab, F(FONT_SANS, 8), fill=INK, anchor="ma")


# ---------------------------------------------------------------- numbers
NUMBERS = [
    ("62", "DEAD IN PAPUA RIOTS"),
    ("200+", "FEARED DEAD OFF SENEGAL"),
    ("−6,000", "US PAYROLLS"),
    ("−5.01%", "KOSPI"),
    ("14M", "WOOLWORTHS RECORDS"),
    ("41.7°C", "SYDNEY HEAT"),
]


def draw_numbers(d):
    y, h = 114, 46
    rect(d, M, y, W - 2 * M, h, fill=NAVY)
    cw = (W - 2 * M) / 6
    for i, (num, lab) in enumerate(NUMBERS):
        x = M + i * cw
        if i:
            line(d, [(x, y + 7), (x, y + h - 7)], (90, 105, 140), width=1)
        text(d, x + cw / 2, y + 5, num, F(FONT_SANS_B, 24),
             fill=(255, 255, 255), anchor="ma")
        text(d, x + cw / 2, y + 31, lab, F(FONT_SANS_B, 8),
             fill=GOLD_L, anchor="ma")


# ---------------------------------------------------------------- scenes
def scene_papua(d, x, y, w, h):
    """Hero 1: Papua highlands village, tents, red-cross flag, smoke."""
    vgrad(d, x, y, w, h, (191, 227, 240), (234, 244, 248))
    ellipse(d, x + w - 52, y + 8, 34, 34, fill=(255, 214, 106))
    # far ridge, mid ridge, near ridge
    poly(d, [(x, y + 52), (x + 70, y + 30), (x + 150, y + 50),
             (x + 230, y + 28), (x + w, y + 48), (x + w, y + h), (x, y + h)],
         fill=(91, 127, 94))
    poly(d, [(x, y + 66), (x + 90, y + 44), (x + 180, y + 62),
             (x + 260, y + 46), (x + w, y + 64), (x + w, y + h), (x, y + h)],
         fill=(62, 107, 69))
    poly(d, [(x, y + 82), (x + 110, y + 62), (x + 220, y + 78),
             (x + w, y + 68), (x + w, y + h), (x, y + h)],
         fill=(44, 82, 51))
    # pines
    for px, ph in [(x + 18, 26), (x + 268, 30), (x + 292, 22)]:
        poly(d, [(px, y + h - 34 - ph), (px - 9, y + h - 34),
                 (px + 9, y + h - 34)], fill=(30, 66, 38))
        rect(d, px - 1, y + h - 34, 3, 8, fill=(90, 60, 35))
    # houses with lit windows
    for hx, hw, hh, roof in [(x + 48, 44, 22, (176, 74, 47)),
                             (x + 108, 38, 18, (138, 59, 42)),
                             (x + 196, 42, 20, (176, 74, 47))]:
        by = y + h - 26 - hh
        rect(d, hx, by, hw, hh, fill=(242, 227, 198))
        poly(d, [(hx - 4, by), (hx + hw / 2, by - 10), (hx + hw + 4, by)],
             fill=roof)
        rect(d, hx + 6, by + 7, 8, 7, fill=(255, 215, 106))
        rect(d, hx + hw - 15, by + 7, 8, 7, fill=(255, 215, 106))
    # church, white with cross
    cx = x + 158
    rect(d, cx, y + h - 52, 30, 26, fill=(250, 248, 240))
    poly(d, [(cx - 3, y + h - 52), (cx + 15, y + h - 64),
             (cx + 33, y + h - 52)], fill=(120, 70, 50))
    rect(d, cx + 13, y + h - 74, 4, 10, fill=(90, 60, 35))
    rect(d, cx + 10, y + h - 71, 10, 3, fill=(90, 60, 35))
    rect(d, cx + 12, y + h - 44, 7, 9, fill=(255, 215, 106))
    # tents: first is a bigger medical tent (red cross on its face)
    tx = x + 228
    poly(d, [(tx, y + h - 26), (tx + 17, y + h - 50),
             (tx + 34, y + h - 26)], fill=(245, 240, 224),
         outline=(120, 110, 90))
    line(d, [(tx + 17, y + h - 50), (tx + 17, y + h - 26)],
         (90, 80, 60), width=1)
    rect(d, tx + 15, y + h - 44, 4, 12, fill=(200, 30, 25))
    rect(d, tx + 11, y + h - 40, 12, 4, fill=(200, 30, 25))
    tx = x + 268
    poly(d, [(tx, y + h - 26), (tx + 13, y + h - 44),
             (tx + 26, y + h - 26)], fill=(245, 240, 224),
         outline=(120, 110, 90))
    line(d, [(tx + 13, y + h - 44), (tx + 13, y + h - 26)],
         (90, 80, 60), width=1)
    # red-cross flag, larger, with a clear thick cross + waving edge
    fx = x + 298
    line(d, [(fx, y + 24), (fx, y + h - 26)], (70, 60, 50), width=2)
    poly(d, [(fx, y + 24), (fx + 26, y + 26), (fx + 26, y + 40),
             (fx, y + 38)], fill=(255, 255, 255), outline=(180, 40, 30))
    rect(d, fx + 11, y + 26, 5, 12, fill=(200, 30, 25))
    rect(d, fx + 5, y + 29, 17, 5, fill=(200, 30, 25))
    # smoke plumes
    for sx, sy, sr in [(x + 66, y + 30, 7), (x + 80, y + 22, 9),
                       (x + 210, y + 34, 6), (x + 222, y + 26, 8)]:
        ellipse(d, sx, sy, sr, sr, fill=(200, 200, 200))
    # crowd silhouettes
    for px in (x + 96, x + 104, x + 112, x + 244, x + 252):
        ellipse(d, px, y + h - 34, 5, 5, fill=(40, 40, 40))
        rect(d, px - 1, y + h - 29, 7, 8, fill=(40, 40, 40))
    # birds
    for bx, by in [(x + 130, y + 16), (x + 146, y + 22), (x + 238, y + 14)]:
        line(d, [(bx, by), (bx + 5, by - 3), (bx + 10, by)], (60, 60, 60), width=1)


def scene_kyiv(d, x, y, w, h):
    """Hero 2: Kyiv at night, golden domes, candles, half-mast flag."""
    vgrad(d, x, y, w, h, (22, 35, 63), (14, 24, 48))
    for sx, sy in [(x + 20, y + 10), (x + 60, y + 22), (x + 110, y + 8),
                   (x + 180, y + 14), (x + 240, y + 9), (x + 290, y + 20),
                   (x + 150, y + 26), (x + 210, y + 30)]:
        ellipse(d, sx, sy, 2, 2, fill=(255, 255, 220))
    ellipse(d, x + w - 46, y + 8, 26, 26, fill=(240, 230, 190))
    ellipse(d, x + w - 38, y + 6, 22, 22, fill=(22, 35, 63))
    # skyline
    for bx, bw, bh in [(x + 6, 34, 52), (x + 46, 28, 64), (x + 80, 40, 44),
                       (x + 250, 36, 56), (x + 292, 30, 62)]:
        rect(d, bx, y + h - 26 - bh, bw, bh, fill=(30, 46, 77))
        for wy in range(0, bh - 8, 12):
            for wx in range(5, bw - 6, 11):
                if (wx + wy) % 22 == 5:
                    rect(d, bx + wx, y + h - 26 - bh + 5 + wy, 4, 5,
                         fill=(255, 215, 106))
    # golden-domed church
    cx = x + 138
    rect(d, cx, y + h - 62, 56, 36, fill=(240, 236, 226))
    ellipse(d, cx + 8, y + h - 78, 16, 16, fill=(232, 184, 58))
    ellipse(d, cx + 32, y + h - 74, 14, 13, fill=(232, 184, 58))
    rect(d, cx + 14, y + h - 88, 3, 8, fill=(232, 184, 58))
    rect(d, cx + 11, y + h - 85, 9, 2, fill=(232, 184, 58))
    rect(d, cx + 24, y + h - 46, 8, 12, fill=(255, 215, 106))
    rect(d, cx + 40, y + h - 46, 8, 12, fill=(200, 190, 160))
    # half-mast flag
    fx = x + 216
    line(d, [(fx, y + 18), (fx, y + h - 26)], (200, 200, 200), width=2)
    rect(d, fx, y + 30, 26, 9, fill=(0, 87, 183))
    rect(d, fx, y + 39, 26, 9, fill=(255, 215, 0))
    # candles: brass saucer + thin ivory stick + wick + small teardrop flame
    # (V2: real candles, not light bulbs — small glow, small flame)
    for cxx, ch in [(x + 96, 22), (x + 112, 28), (x + 128, 20)]:
        base = y + h - 26
        top = base - ch
        ellipse(d, cxx - 7, top - 13, 14, 12, fill=(255, 196, 90))
        ellipse(d, cxx - 3, top - 9, 6, 8, fill=(255, 140, 40))
        ellipse(d, cxx - 1, top - 7, 2, 4, fill=(255, 230, 150))
        line(d, [(cxx, top - 3), (cxx, top)], (60, 40, 20), width=1)
        rect(d, cxx - 2, top, 4, ch, fill=(250, 246, 235))
        rect(d, cxx - 2, top, 4, 2, fill=(235, 225, 205))
        ellipse(d, cxx - 6, base - 2, 12, 4, fill=(200, 160, 60))
        rect(d, cxx - 6, base - 3, 12, 2, fill=(180, 140, 50))
    # bare tree
    tx = x + 306
    line(d, [(tx, y + h - 26), (tx, y + h - 58)], (20, 20, 20), width=2)
    line(d, [(tx, y + h - 44), (tx - 10, y + h - 56)], (20, 20, 20), width=1)
    line(d, [(tx, y + h - 48), (tx + 9, y + h - 60)], (20, 20, 20), width=1)


def scene_senegal(d, x, y, w, h):
    """Hero 3: Senegal migrant boat at sunset, waves, life ring."""
    vgrad(d, x, y, w, h, (247, 178, 103), (224, 120, 86))
    ellipse(d, x + w - 70, y + 12, 40, 40, fill=(255, 209, 102))
    ellipse(d, x + 30, y + 18, 26, 9, fill=(240, 180, 130))
    ellipse(d, x + 90, y + 10, 34, 10, fill=(240, 180, 130))
    ellipse(d, x + 200, y + 22, 28, 8, fill=(240, 180, 130))
    # shore town silhouette, far left
    poly(d, [(x, y + 58), (x + 14, y + 48), (x + 30, y + 58),
             (x + 44, y + 50), (x + 58, y + 58), (x, y + 58)],
         fill=(120, 70, 80))
    # sea
    rect(d, x, y + 58, w, h - 58, fill=(46, 110, 142))
    for wy, ww in [(y + 66, 60), (y + 80, 90), (y + 94, 120)]:
        line(d, [(x + 8, wy), (x + 8 + ww, wy)], (180, 215, 230), width=1.5)
        line(d, [(x + w - 100, wy + 4), (x + w - 20, wy + 4)],
             (180, 215, 230), width=1.5)
    # wooden pirogue with detailed passengers (heads + coloured torsos)
    bx, by = x + 96, y + 66
    poly(d, [(bx, by), (bx + 150, by), (bx + 132, by + 16), (bx + 18, by + 16)],
         fill=(122, 74, 43))
    rect(d, bx + 8, by - 4, 134, 5, fill=(90, 54, 32))
    line(d, [(bx + 14, by + 8), (bx + 136, by + 8)], (90, 54, 32), width=1)
    line(d, [(bx + 20, by + 13), (bx + 130, by + 13)], (90, 54, 32), width=1)
    shirts = [(30, 90, 140), (40, 140, 70), (220, 120, 40), (240, 240, 240),
              (200, 60, 60), (90, 60, 140)]
    for i, px in enumerate(range(bx + 22, bx + 138, 20)):
        col = shirts[i % len(shirts)]
        ellipse(d, px, by - 15, 8, 8, fill=(70, 48, 32))
        poly(d, [(px - 2, by - 7), (px + 10, by - 7), (px + 8, by + 3),
                 (px, by + 3)], fill=col)
        if i in (1, 4):
            line(d, [(px + 8, by - 5), (px + 16, by - 12)], (70, 48, 32),
                 width=1.5)
    # oar at the stern
    line(d, [(bx + 6, by - 2), (bx - 12, by - 22)], (90, 54, 32), width=2)
    ellipse(d, bx - 14, by - 26, 6, 9, fill=(110, 70, 40))
    # distant second pirogue, small silhouette
    sx2, sy2 = x + 16, y + 62
    poly(d, [(sx2, sy2), (sx2 + 44, sy2), (sx2 + 38, sy2 + 6),
             (sx2 + 6, sy2 + 6)], fill=(90, 55, 60))
    for px in range(sx2 + 10, sx2 + 40, 12):
        ellipse(d, px, sy2 - 6, 5, 5, fill=(60, 40, 45))
    # sun reflection path on the sea
    for ry in range(y + 72, y + h - 4, 8):
        rw = 46 - (ry - (y + 72)) // 4
        line(d, [(x + w - 50 - rw // 2, ry), (x + w - 50 + rw // 2, ry)],
             (255, 200, 120), width=1)
    # life ring floating
    rx, ry = x + 268, y + 70
    ellipse(d, rx, ry, 18, 18, fill=(255, 255, 255), outline=(200, 40, 30), width=3)
    ellipse(d, rx + 6, ry + 6, 6, 6, fill=(46, 110, 142))
    # birds
    for bx2, by2 in [(x + 40, y + 30), (x + 56, y + 36), (x + 250, y + 28)]:
        line(d, [(bx2, by2), (bx2 + 5, by2 - 3), (bx2 + 10, by2)],
             (80, 50, 60), width=1)


def scene_hormuz(d, x, y, w, h):
    """Medium 4: tanker, spiky mines, explosion."""
    vgrad(d, x, y, w, h, (242, 216, 167), (232, 184, 120))
    rect(d, x, y + h - 26, w, 26, fill=(46, 110, 142))
    line(d, [(x, y + h - 18), (x + w, y + h - 18)], (180, 215, 230), width=1)
    # tanker
    tx, ty = x + 14, y + h - 44
    rect(d, tx, ty, 120, 18, fill=(58, 46, 46))
    rect(d, tx + 4, ty - 12, 26, 12, fill=(192, 57, 43))
    rect(d, tx + 34, ty - 12, 26, 12, fill=(46, 134, 193))
    rect(d, tx + 64, ty - 12, 26, 12, fill=(230, 126, 34))
    rect(d, tx + 96, ty - 22, 22, 22, fill=(250, 248, 240))
    rect(d, tx + 100, ty - 28, 6, 6, fill=(120, 120, 120))
    # spiky mines
    for mx, my in [(x + 158, y + h - 22), (x + 196, y + h - 16)]:
        for ang in range(0, 360, 45):
            import math as _m
            dx, dy = 7 * _m.cos(_m.radians(ang)), 7 * _m.sin(_m.radians(ang))
            line(d, [(mx, my), (mx + dx, my + dy)], (20, 20, 20), width=1.5)
        ellipse(d, mx - 6, my - 6, 12, 12, fill=(30, 30, 30))
    # explosion burst
    ex, ey = x + 216, y + 16
    for r, c in [(16, (255, 140, 40)), (11, (255, 200, 60)), (6, (255, 240, 140))]:
        poly(d, [(ex, ey - r), (ex + r * 0.6, ey - r * 0.6), (ex + r, ey),
                 (ex + r * 0.6, ey + r * 0.6), (ex, ey + r),
                 (ex - r * 0.6, ey + r * 0.6), (ex - r, ey),
                 (ex - r * 0.6, ey - r * 0.6)], fill=c)
    ellipse(d, x + 196, y + 8, 16, 10, fill=(180, 180, 180))
    ellipse(d, x + 214, y + 4, 20, 12, fill=(200, 200, 200))
    # distant second tanker silhouette + gulls
    rect(d, x + 8, y + 26, 44, 7, fill=(90, 85, 95))
    rect(d, x + 36, y + 20, 12, 6, fill=(240, 240, 240))
    for gx, gy in [(x + 120, y + 6), (x + 136, y + 12)]:
        line(d, [(gx, gy), (gx + 4, gy - 2), (gx + 8, gy)], (70, 70, 70), width=1)


def scene_jobs(d, x, y, w, h):
    """Medium 5: exchange building + falling candlesticks + jobs calendar."""
    rect(d, x, y, w, h, fill=NAVY)
    # building columns
    bx, by = x + 10, y + 12
    poly(d, [(bx, by), (bx + 62, by), (bx + 56, by + 12), (bx + 6, by + 12)],
         fill=(240, 236, 226))
    for cx in range(bx + 10, bx + 58, 13):
        rect(d, cx, by + 14, 5, 26, fill=(240, 236, 226))
    rect(d, bx, by + 42, 62, 4, fill=(240, 236, 226))
    # falling candlesticks
    for i, (cx, top, bot, col) in enumerate([
            (x + 92, y + 14, y + 30, (220, 60, 50)), (x + 112, y + 20, y + 40, (220, 60, 50)),
            (x + 132, y + 28, y + 48, (220, 60, 50)), (x + 152, y + 36, y + 54, (220, 60, 50))]):
        line(d, [(cx + 5, top - 4), (cx + 5, bot + 4)], col, width=1)
        rect(d, cx, top, 10, bot - top, fill=col)
    line(d, [(x + 88, y + 10), (x + 170, y + 56)], (255, 215, 106), width=2)
    poly(d, [(x + 170, y + 56), (x + 162, y + 52), (x + 170, y + 48)], fill=(255, 215, 106))
    # calendar card
    kx, ky = x + 182, y + 10
    rect(d, kx, ky, 54, 44, fill=(255, 255, 255))
    rect(d, kx, ky, 54, 12, fill=RED)
    text(d, kx + 27, ky + 1, "DEC 4", F(FONT_SANS_B, 8),
         fill=(255, 255, 255), anchor="ma")
    text(d, kx + 27, ky + 16, "−6,000", F(FONT_SANS_B, 12),
         fill=RED, anchor="ma")
    text(d, kx + 27, ky + 32, "JOBS", F(FONT_SANS_B, 8), fill=INK, anchor="ma")


def scene_woolworths(d, x, y, w, h):
    """Medium 6: shopping cart + database servers."""
    rect(d, x, y, w, h, fill=(220, 238, 220))
    # servers
    for i, sx in enumerate([x + 16, x + 52, x + 88]):
        rect(d, sx, y + 14, 30, 40, fill=(154, 165, 177), outline=(90, 100, 110))
        for ly in (y + 20, y + 30, y + 40):
            line(d, [(sx + 5, ly), (sx + 25, ly)], (70, 80, 90), width=1)
        ellipse(d, sx + 5, y + 46, 4, 4, fill=(27, 122, 61))
        ellipse(d, sx + 13, y + 46, 4, 4, fill=(200, 40, 30))
    # cart (V2: shifted left so the "14M" label clears the basket)
    cx, cy = x + 128, y + 16
    line(d, [(cx, cy + 6), (cx + 70, cy + 6), (cx + 64, cy + 30),
             (cx + 8, cy + 30), (cx, cy + 6)], (27, 94, 32), width=2)
    for lx in range(cx + 12, cx + 66, 12):
        line(d, [(lx, cy + 8), (lx - 3, cy + 28)], (27, 94, 32), width=1)
    line(d, [(cx - 10, cy), (cx, cy + 6)], (27, 94, 32), width=2)
    ellipse(d, cx + 18, cy + 36, 8, 8, fill=(27, 94, 32))
    ellipse(d, cx + 52, cy + 36, 8, 8, fill=(27, 94, 32))
    # padlock on the cart (no cards or passwords taken)
    rect(d, cx + 30, cy + 12, 12, 10, fill=(255, 200, 60), outline=(120, 90, 0))
    line(d, [(cx + 33, cy + 12), (cx + 33, cy + 8), (cx + 39, cy + 8),
             (cx + 39, cy + 12)], (120, 90, 0), width=2)
    text(d, x + w - 14, y + 8, "14M", F(FONT_SANS_B, 20), fill=(27, 94, 32), anchor="ra")


def scene_kospi(d, x, y, w, h):
    """Medium 7: skyline + plunging red chart."""
    vgrad(d, x, y, w, h, (220, 233, 245), (200, 218, 238))
    for bx, bw, bh in [(x + 8, 22, 34), (x + 34, 18, 44), (x + 56, 26, 28),
                       (x + 196, 20, 40), (x + 220, 24, 30), (x + 76, 14, 22)]:
        rect(d, bx, y + h - 10 - bh, bw, bh, fill=(90, 110, 135))
        for wy in range(4, bh - 4, 9):
            rect(d, bx + 4, y + h - 10 - bh + wy, 4, 4, fill=(255, 215, 106))
    pts = [(x + 92, y + 12), (x + 118, y + 22), (x + 144, y + 18),
           (x + 168, y + 34), (x + 188, y + 48)]
    line(d, pts, RED, width=3)
    poly(d, [(x + 188, y + 48), (x + 180, y + 44), (x + 186, y + 40)],
         fill=RED)
    for (px, py) in pts:
        ellipse(d, px - 3, py - 3, 6, 6, fill=RED, outline=(255, 255, 255), width=1)
    text(d, x + 140, y + 52, "−5.01%", F(FONT_SANS_B, 13), fill=RED, anchor="ma")


def scene_rbi(d, x, y, w, h):
    """Small 8: bank + green up arrow (V2: fills 68px)."""
    rect(d, x, y, w, h, fill=(238, 232, 214))
    bx = x + 12
    poly(d, [(bx, y + 8), (bx + 62, y + 8), (bx + 54, y + 18), (bx + 8, y + 18)],
         fill=(180, 160, 110))
    rect(d, bx + 26, y + 2, 10, 6, fill=(180, 160, 110))
    for cx in range(bx + 10, bx + 56, 12):
        rect(d, cx, y + 20, 6, 26, fill=(220, 205, 160))
    rect(d, bx, y + 46, 62, 4, fill=(180, 160, 110))
    rect(d, bx - 4, y + 50, 70, 4, fill=(200, 185, 140))
    rect(d, bx - 8, y + 54, 78, 4, fill=(215, 200, 160))
    line(d, [(x, y + h - 2), (x + w, y + h - 2)], (180, 160, 110), width=1)
    line(d, [(x + 108, y + 52), (x + 108, y + 18)], (27, 122, 61), width=4)
    poly(d, [(x + 108, y + 10), (x + 98, y + 24), (x + 118, y + 24)], fill=(27, 122, 61))
    text(d, x + 128, y + 14, "+50 bps", F(FONT_SANS_B, 13), fill=(27, 122, 61))
    text(d, x + 128, y + 32, "to 6.00%", F(FONT_SANS, 10), fill=INK)
    text(d, x + 128, y + 48, "RBI · 6.00%", F(FONT_SANS_B, 9), fill=(120, 100, 60))


def scene_sydney(d, x, y, w, h):
    """Small 9: blazing sun + thermometer + skyline (V2: fills 68px)."""
    vgrad(d, x, y, w, h, (255, 214, 130), (255, 170, 90))
    ellipse(d, x + 16, y + 8, 36, 36, fill=(255, 120, 40))
    for ang in range(0, 360, 30):
        import math as _m
        dx, dy = 24 * _m.cos(_m.radians(ang)), 24 * _m.sin(_m.radians(ang))
        line(d, [(x + 34 + dx * 0.75, y + 26 + dy * 0.75),
                 (x + 34 + dx, y + 26 + dy)], (255, 120, 40), width=2)
    for bx, bw, bh in [(x + 66, 16, 26), (x + 86, 12, 34), (x + 102, 20, 22),
                       (x + 126, 14, 30)]:
        rect(d, bx, y + h - 4 - bh, bw, bh, fill=(120, 70, 50))
        for wy in range(5, bh - 5, 9):
            rect(d, bx + 4, y + h - 4 - bh + wy, 4, 4, fill=(255, 215, 106))
    # heat haze
    for hx in range(x + 8, x + 130, 18):
        line(d, [(hx, y + h - 8), (hx + 4, y + h - 12), (hx + 8, y + h - 8)],
             (200, 90, 40), width=1)
    # thermometer
    tx = x + 152
    ellipse(d, tx, y + 30, 14, 14, fill=(255, 255, 255), outline=RED, width=1.5)
    rect(d, tx + 5, y + 8, 4, 24, fill=(255, 255, 255), outline=RED, width=1)
    rect(d, tx + 6, y + 18, 2, 14, fill=RED)
    ellipse(d, tx + 2, y + 32, 10, 10, fill=RED)
    text(d, x + 176, y + 12, "41.7°C", F(FONT_SANS_B, 14), fill=(160, 30, 20))
    text(d, x + 176, y + 30, "airport", F(FONT_SANS, 9), fill=INK)
    text(d, x + 176, y + 46, "1st heatwave", F(FONT_SANS, 8), fill=(120, 60, 30))


def scene_italy(d, x, y, w, h):
    """Small 10: red-white train + station sign (V2: fills 68px)."""
    rect(d, x, y, w, h, fill=(222, 232, 240))
    # platform + rails
    rect(d, x, y + 52, w, 6, fill=(190, 195, 200))
    line(d, [(x, y + 58), (x + w, y + 58)], (80, 80, 80), width=2)
    line(d, [(x, y + 62), (x + w, y + 62)], (120, 120, 120), width=1)
    # two-car train
    tx, ty = x + 10, y + 12
    for cx in (tx, tx + 72):
        rect(d, cx, ty, 66, 26, fill=(200, 40, 35))
        rect(d, cx, ty + 26, 66, 5, fill=(240, 240, 240))
        for wx in range(cx + 6, cx + 60, 16):
            rect(d, wx, ty + 6, 10, 11, fill=(200, 225, 240))
        ellipse(d, cx + 14, ty + 34, 8, 8, fill=(40, 40, 40))
        ellipse(d, cx + 46, ty + 34, 8, 8, fill=(40, 40, 40))
    # signal pole, red light
    line(d, [(x + 168, y + 14), (x + 168, y + 52)], (60, 60, 60), width=2)
    ellipse(d, x + 164, y + 8, 8, 8, fill=RED, outline=(60, 60, 60), width=1)
    # station sign
    rect(d, x + 182, y + 8, 56, 22, fill=(255, 255, 255), outline=INK, width=1)
    text(d, x + 210, y + 11, "24H STRIKE", F(FONT_SANS_B, 9), fill=RED, anchor="ma")
    text(d, x + 210, y + 34, "11 cities", F(FONT_SANS, 9), fill=INK, anchor="ma")
    text(d, x + 210, y + 47, "trains halted", F(FONT_SANS, 8), fill=GRAY, anchor="ma")


def scene_kim(d, x, y, w, h):
    """Small 11: armoured train + flags + mountains (V2: fills 68px)."""
    vgrad(d, x, y, w, h, (190, 210, 225), (215, 228, 238))
    poly(d, [(x, y + h), (x + 60, y + 8), (x + 130, y + h)], fill=(120, 140, 155))
    poly(d, [(x + 52, y + 16), (x + 60, y + 8), (x + 68, y + 16)],
         fill=(255, 255, 255))
    poly(d, [(x + 100, y + h), (x + 170, y + 14), (x + 230, y + h)],
         fill=(100, 120, 138))
    poly(d, [(x + 162, y + 22), (x + 170, y + 14), (x + 178, y + 22)],
         fill=(255, 255, 255))
    # pines at the edges
    for px, ph in [(x + 6, 18), (x + 236, 20)]:
        poly(d, [(px, y + h - 14 - ph), (px - 7, y + h - 14),
                 (px + 7, y + h - 14)], fill=(40, 80, 55))
    # armoured train
    tx, ty = x + 20, y + 22
    for i, c in enumerate([(45, 90, 60), (45, 90, 60), (60, 110, 75)]):
        rect(d, tx + i * 52, ty, 50, 18, fill=c, outline=(30, 60, 40))
        rect(d, tx + i * 52 + 8, ty + 5, 12, 7, fill=(255, 215, 106))
        rect(d, tx + i * 52 + 28, ty + 5, 12, 7, fill=(255, 215, 106))
        ellipse(d, tx + i * 52 + 10, ty + 20, 6, 6, fill=(30, 30, 30))
        ellipse(d, tx + i * 52 + 34, ty + 20, 6, 6, fill=(30, 30, 30))
    line(d, [(x, ty + 28), (x + w, ty + 28)], (70, 70, 70), width=2)
    # flags, larger
    for fx, col in [(x + 196, (0, 60, 180)), (x + 218, (222, 41, 16))]:
        line(d, [(fx, y + 10), (fx, y + 36)], (90, 90, 90), width=1.5)
        rect(d, fx, y + 10, 18, 11, fill=col)


# ---------------------------------------------------------------- cards
def hero_card(d, x, y, w, h, n, scene, title, summary, why, region, status,
              source, chip=None):
    card_frame(d, x, y, w, h)
    ih = 90
    scene(d, x + 1, y + 1, w - 2, ih)
    num_badge(d, x + 8, y + 8, n)
    if chip:
        cw = tag_chip_w(chip)
        tag_chip(d, x + w - cw - 8, y + 8, chip)
    ty = y + ih + 6
    tf = F(FONT_SANS_B, 14.5)
    tlines = wrap(title, tf, w - 16)
    for i, ln in enumerate(tlines[:2]):
        text(d, x + 8, ty + i * 17, ln, tf, fill=INK)
    sy = ty + 17 * len(tlines[:2]) + 2
    sf = F(FONT_SANS, 9.5)
    slines = wrap(summary, sf, w - 16)
    for i, ln in enumerate(slines[:2]):
        text(d, x + 8, sy + i * 11.5, ln, sf, fill=(58, 58, 58))
    wy = y + h - 58
    rect(d, x + 8, wy, w - 16, 36, fill=(250, 238, 200), outline=(220, 200, 140))
    wf = F(FONT_SANS, 8.5)
    wlines = wrap("WHY IT MATTERS: " + why, wf, w - 28)
    for i, ln in enumerate(wlines[:2]):
        text(d, x + 14, wy + 4 + i * 11, ln, wf, fill=(90, 70, 20))
    chips(d, x + 8, y + h - 16, region, status, source)


def med_card(d, x, y, w, h, n, scene, title, summary, region, status,
             source, chip=None):
    card_frame(d, x, y, w, h)
    ih = 68
    scene(d, x + 1, y + 1, w - 2, ih)
    num_badge(d, x + 8, y + 8, n)
    if chip:
        cw = tag_chip_w(chip)
        tag_chip(d, x + w - cw - 8, y + 8, chip)
    ty = y + ih + 5
    tf = F(FONT_SANS_B, 11.5)
    tlines = wrap(title, tf, w - 16)
    for i, ln in enumerate(tlines[:2]):
        text(d, x + 8, ty + i * 13.5, ln, tf, fill=INK)
    sy = ty + 13.5 * len(tlines[:2]) + 1
    sf = F(FONT_SANS, 9)
    slines = wrap(summary, sf, w - 16)
    for i, ln in enumerate(slines[:2]):
        text(d, x + 8, sy + i * 11, ln, sf, fill=(58, 58, 58))
    chips(d, x + 8, y + h - 17, region, status, source)


def small_card(d, x, y, w, h, n, scene, title, summary, region, status, source):
    # V2: same height + same inner layout as med_card (image 68, title 11.5,
    # summary 9, chips at h-17) — all 8 non-hero scenes uniform.
    card_frame(d, x, y, w, h)
    ih = 68
    scene(d, x + 1, y + 1, w - 2, ih)
    num_badge(d, x + 8, y + 8, n)
    ty = y + ih + 5
    tf = F(FONT_SANS_B, 11.5)
    tlines = wrap(title, tf, w - 16)
    for i, ln in enumerate(tlines[:2]):
        text(d, x + 8, ty + i * 13.5, ln, tf, fill=INK)
    sy = ty + 13.5 * len(tlines[:2]) + 1
    sf = F(FONT_SANS, 9)
    slines = wrap(summary, sf, w - 16)
    for i, ln in enumerate(slines[:2]):
        text(d, x + 8, sy + i * 11, ln, sf, fill=(58, 58, 58))
    chips(d, x + 8, y + h - 17, region, status, source)


# ---------------------------------------------------------------- map
PINS = [
    (1, 141, -4), (2, 30.5, 50.4), (3, -17.3, 14.7), (4, 56.5, 26.5),
    (5, -77, 39), (6, 151, -33.9), (7, 127, 37.5), (8, 77.2, 28.6),
    (9, 151, -33.9), (10, 12.5, 41.9), (11, 116.4, 39.9),
]
PIN_OFF = {6: (0, 7), 9: (9, -7), 7: (7, 5), 11: (-8, -6), 2: (0, -3)}
REGION_INDEX = [
    ("Middle East", 6, "MIDEAST"), ("W. Europe", 4, "W. EUROPE"),
    ("SE Asia", 3, "SE ASIA"), ("E. Europe", 3, "E. EUROPE"),
    ("N. America", 3, "N. AMERICA"), ("Oceania", 3, "OCEANIA"),
    ("Global", 3, "GLOBAL"), ("E. Asia", 2, "E. ASIA"),
    ("S. Asia", 2, "S. ASIA"), ("Africa", 1, "AFRICA"),
    ("S. America", 1, "S. AMERICA"),
]


def draw_map_panel(d, x, y, w, h):
    card_frame(d, x, y, w, h)
    text(d, x + w / 2, y + 6, "WHERE IT HAPPENED",
         F(FONT_SANS_B, 12), fill=INK, anchor="ma")
    mx, my, mw, mh = x + 8, y + 26, w - 16, 148
    rect(d, mx, my, mw, mh, fill=(220, 232, 242), outline=LINE, width=1)
    for gx in range(1, 6):
        line(d, [(mx + mw * gx / 6, my), (mx + mw * gx / 6, my + mh)],
             (200, 214, 228), width=0.75)
    for gy in range(1, 4):
        line(d, [(mx, my + mh * gy / 4), (mx + mw, my + mh * gy / 4)],
             (200, 214, 228), width=0.75)

    def proj(lon, lat):
        lat = max(-60.0, min(84.0, lat))
        return (mx + (lon + 180) / 360 * mw,
                my + (84 - lat) / 144 * mh)

    for p in POLYS:
        pts = [proj(lon, lat) for lon, lat in p]
        d.polygon([(S(px), S(py)) for px, py in pts],
                  fill=(232, 220, 192), outline=(185, 167, 124))
    for n, lon, lat in PINS:
        px, py = proj(lon, lat)
        ox, oy = PIN_OFF.get(n, (0, 0))
        px, py = px + ox, py + oy
        ellipse(d, px - 7, py - 7, 14, 14, fill=RED, outline=(255, 255, 255),
                width=1.5)
        text(d, px, py - 5.5, str(n), F(FONT_SANS_B, 8),
             fill=(255, 255, 255), anchor="ma")
    iy = y + 180
    text(d, x + 8, iy, "REGION INDEX", F(FONT_SANS_B, 8.5), fill=INK)
    f = F(FONT_SANS, 9)
    for i, (name, cnt, reg) in enumerate(REGION_INDEX):
        col, row = divmod(i, 6)
        ex = x + 8 + col * 168
        ey = iy + 12 + row * 11.5
        ellipse(d, ex, ey + 1, 7, 7, fill=REGION_COLORS[reg])
        text(d, ex + 11, ey, f"{name} {cnt}", f, fill=INK)


ALSO_ON = [
    (12, "Sarov nuclear-centre fire kills five (reported Fri)"),
    (13, "FTSE 100 tops 11,000 for the first time"),
    (14, "El Niño may be strongest in 70 years"),
    (15, "Gaza floods wreck 2,800 tents; boy drowns"),
    (16, "Houthi missile debris falls in Riyadh"),
    (17, "Paris hosts Russia shadow-fleet talks"),
    (18, "Duterte ICC trial, day 5: Alston testifies"),
    (19, "Sara Duterte takes stand at impeachment trial"),
    (20, "Huang: chips smuggled to Senate; Lutnick subpoenaed"),
    (21, "Bitcoin hits two-year low, ~$50,122"),
    (22, "Monash IVF data breach exposed"),
    (23, "Kyiv & Dnipro power plants hit; 10 killed"),
    (24, "Israeli strike kills 2 MSF staff in Gaza"),
    (25, "OECD warns of AI-driven crash risk"),
    (26, "Extreme weather to cost Europe €112bn in 2026"),
    (27, "Trump: new Israeli strike on Iran “makes sense”"),
    (28, "Netanyahu agrees Oct 7 probe by named judge"),
    (29, "Trump backs Nvidia chief Huang after hearing"),
    (30, "Sensex rebounds 430 after RBI hike"),
    (31, "Mercosur summit: Milei takes presidency"),
]


def draw_also_on(d, x, y, w, h):
    card_frame(d, x, y, w, h)
    text(d, x + w / 2, y + 6, "ALSO ON 4 DECEMBER",
         F(FONT_SANS_B, 12), fill=INK, anchor="ma")
    f = F(FONT_SANS, 9.5)
    fb = F(FONT_SANS_B, 9.5)
    colw = (w - 24) / 2
    for i, (n, s) in enumerate(ALSO_ON):
        col, row = divmod(i, 10)
        ix = x + 12 + col * (colw + 8)
        iy = y + 27 + row * 23
        text(d, ix, iy, f"{n}.", fb, fill=RED)
        lines = wrap(s, f, colw - 24)
        for j, ln in enumerate(lines[:2]):
            text(d, ix + 24, iy + j * 11.5, ln, f, fill=INK)


DATE_CHECK = ("Left out: Oasis mall “4 dead” (3 Dec) · Myanmar wedding strike, "
              "21 dead (28 Nov) · US jobless claims 181,000 (28 Nov) · November "
              "+2.05°C (3 Dec) · Kim’s China trip began 1 Dec · Michael Caine "
              "died 1 Dec · Mexico M6.8 quake (30 Nov) · Trump pardons 63 "
              "(3 Dec) · González returns (3 Dec). Every story here happened "
              "or was first reported on 4 December 2026.")


def draw_bottom(d):
    y = 970
    rect(d, M, y, W - 2 * M, 26, fill=RED_L, outline=(200, 120, 110), width=1)
    f = F(FONT_SANS, 9)
    fb = F(FONT_SANS_B, 9)
    text(d, M + 8, y + 3, "DATE CHECK — ", fb, fill=RED)
    lw = text_w("DATE CHECK — ", fb)
    lines = wrap(DATE_CHECK, f, W - 2 * M - 16 - lw)
    for i, ln in enumerate(lines[:2]):
        text(d, M + 8 + lw, y + 3 + i * 10.5, ln, f, fill=(90, 30, 25))
    text(d, W / 2, 1002,
         "Every story happened or was first reported on Friday 4 December 2026.  "
         "Sources: Reuters, AP, AFP, BBC, The Hindu, BLS, WMO, UN HRMMU, KCNA, "
         "Guardian, Antara.",
         F(FONT_SANS, 8), fill=GRAY, anchor="ma")


# ---------------------------------------------------------------- build
def build():
    img = Image.new("RGB", (W * SS, H * SS), PAPER)
    d = ImageDraw.Draw(img)
    # Double gold frame: outer 2px + inner hairline (layered, top-3 style).
    rect(d, 5, 5, W - 10, H - 10, outline=GOLD, width=2)
    rect(d, 9, 9, W - 18, H - 18, outline=GOLD, width=0.75)
    draw_masthead(d)
    draw_timeline(d)
    draw_numbers(d)
    hx, hw, hh = M, 328, 214
    hero_card(d, hx, 164, hw, hh, 1, scene_papua,
              "Papua riots kill 62, thousands displaced",
              "Independence-linked riots kill 62 people, police count 11,111 displaced.",
              "Deadliest unrest of the day; most victims in one event on 4 Dec.",
              "SE ASIA", "CONFIRMED", "Reuters / AFP", chip="62 DEAD")
    hero_card(d, hx + 336, 164, hw, hh, 2, scene_kyiv,
              "Kyiv mourns 13 after three days of strikes",
              "Kyiv marks a day of mourning for the victims of Russia’s 2–3 Dec strikes.",
              "33 civilians killed in three days across Ukraine; air defences strained.",
              "E. EUROPE", "CONFIRMED", "BBC / Reuters", chip="13 DEAD")
    hero_card(d, hx + 672, 164, hw, hh, 3, scene_senegal,
              "Migrant boat fails off Senegal; 200+ feared dead",
              "Of 395 aboard a boat from Bargny, 171 survived; Bargny mourns.",
              "Biggest migration tragedy of the day; barely covered elsewhere.",
              "AFRICA", "REPORTED", "Senegal press", chip="200+ FEARED DEAD")
    mx, mw, mh = M, 247, 160
    med_card(d, mx, 382, mw, mh, 4, scene_hormuz,
             "Iran claims three tankers hit mines in Hormuz",
             "IRGC Navy claims three tankers hit sea mines; two more turned back.",
             "MIDEAST", "REPORTED", "Reuters / IRNA", chip="CLAIM — UNVERIFIED")
    med_card(d, mx + 255, 382, mw, mh, 5, scene_jobs,
             "US sheds 6,000 jobs; unemployment 4.0%",
             "Payrolls fell 6,000 in November, far below a +90,000 forecast.",
             "N. AMERICA", "OFFICIAL", "BLS / Reuters")
    med_card(d, mx + 510, 382, mw, mh, 6, scene_woolworths,
             "Woolworths hack exposes 14M customer records",
             "Hackers accessed a database of ~14M records; no cards or passwords.",
             "OCEANIA", "CONFIRMED", "Reuters / CNA")
    med_card(d, mx + 765, 382, mw, mh, 7, scene_kospi,
             "KOSPI plunges 5.01% in AI rout",
             "Seoul’s KOSPI fell 5.01%, Nikkei −2.70%, as AI shares sold off.",
             "E. ASIA", "CONFIRMED", "Reuters")
    sx, sw, sh = M, 247, 160
    small_card(d, sx, 546, sw, sh, 8, scene_rbi,
               "India hikes repo rate 50 bps to 6.00%",
               "RBI raises its repo rate 50 bps, more than the 25 bps expected.",
               "S. ASIA", "OFFICIAL", "The Hindu")
    small_card(d, sx + 255, 546, sw, sh, 9, scene_sydney,
               "Sydney bakes at 41.7°C in first summer heatwave",
               "Sydney hits 41.7°C at the airport in its first summer heatwave.",
               "OCEANIA", "CONFIRMED", "Reuters / BoM")
    small_card(d, sx + 510, 546, sw, sh, 10, scene_italy,
               "Italy grinds to halt in 24-hour general strike",
               "A 24-hour general strike halts trains, flights and schools across 11 cities.",
               "W. EUROPE", "CONFIRMED", "Reuters")
    small_card(d, sx + 765, 546, sw, sh, 11, scene_kim,
               "Kim Jong Un returns after China trip",
               "Kim Jong Un returns home after his China trip — his first state visit in 44 years.",
               "E. ASIA", "CONFIRMED", "KCNA")
    draw_map_panel(d, M, 710, 340, 256)
    draw_also_on(d, 360, 710, 652, 256)
    draw_bottom(d)
    return img.resize((W, H), Image.LANCZOS)


def main():
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    build().save(out, "PNG", optimize=True)
    print("wrote", out)


if __name__ == "__main__":
    main()
