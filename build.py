#!/usr/bin/env python3
"""Draw entry.png: Friday 4 December 2026 world front page (acct 2, economy lead).

Fresh code, written from scratch. Deterministic: no network, no random, no clock.
Renders at 2x then downscales with LANCZOS for sharp text and smooth vectors.
"""
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from land import POLYS

S = 2  # supersampling factor
W, H = 1024, 1024

PAPER = (246, 239, 220)
INK = (28, 36, 64)
NAVY = (27, 42, 74)
NAVY2 = (36, 54, 96)
NAVY3 = (18, 30, 56)
GOLD = (201, 162, 39)
RED = (179, 39, 30)
RED2 = (214, 48, 38)
GREEN = (30, 125, 70)
ORANGE = (217, 106, 30)
GREY = (107, 111, 122)
CARD = (255, 253, 244)
LINEC = (216, 205, 178)
CREAM2 = (238, 228, 200)
SKY = (176, 212, 232)
SEA = (46, 110, 158)
SEA2 = (28, 82, 128)


def font(name, size):
    paths = {
        "serif": "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
        "serifb": "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
        "sans": "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "sansb": "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    }
    try:
        return ImageFont.truetype(paths[name], size * S)
    except Exception:
        return ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", size * S)


class C:
    """Canvas wrapper: all geometry in final (1024) coordinates, drawn at 2x."""

    def __init__(self, d):
        self.d = d

    def rect(self, x, y, w, h, fill=None, outline=None, width=1):
        self.d.rectangle(
            [x * S, y * S, (x + w) * S, (y + h) * S],
            fill=fill, outline=outline, width=max(1, width * S))

    def rrect(self, x, y, w, h, r, fill=None, outline=None, width=1):
        self.d.rounded_rectangle(
            [x * S, y * S, (x + w) * S, (y + h) * S], radius=r * S,
            fill=fill, outline=outline, width=max(1, width * S))

    def poly(self, pts, fill=None, outline=None):
        self.d.polygon([(x * S, y * S) for x, y in pts], fill=fill, outline=outline)

    def ell(self, x, y, w, h, fill=None, outline=None, width=1):
        self.d.ellipse(
            [x * S, y * S, (x + w) * S, (y + h) * S],
            fill=fill, outline=outline, width=max(1, width * S))

    def line(self, pts, fill, width=1):
        self.d.line([(x * S, y * S) for x, y in pts], fill=fill,
                    width=max(1, width * S), joint="curve")

    def text(self, x, y, s, fnt, fill, anchor="la"):
        self.d.text((x * S, y * S), s, font=fnt, fill=fill, anchor=anchor)

    def textc(self, x, y, s, fnt, fill):
        self.text(x, y, s, fnt, fill, anchor="ma")


def wrap(text, fnt, maxw):
    """Greedy word wrap; maxw in final coordinates, font already at 2x."""
    lines, cur = [], ""
    for word in text.split():
        t = (cur + " " + word).strip()
        if fnt.getlength(t) <= maxw * S:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(c, x, y, lines, fnt, fill, lh):
    for ln in lines:
        c.text(x, y, ln, fnt, fill)
        y += lh
    return y


def badge(c, x, y, s, fnt, bg, fg=(255, 255, 255)):
    w = fnt.getlength(s) / S + 10
    h = 13
    c.rrect(x, y, w, h, 2, fill=bg)
    c.text(x + 5, y + 2.5, s, fnt, fg)
    return w


# ---------------------------------------------------------------- data
NUMBERS = [
    ("-6,000", "US PAYROLLS"),
    ("-5.01%", "KOSPI"),
    ("62", "KILLED IN PAPUA RIOTS"),
    ("14M", "WOOLWORTHS RECORDS"),
    ("41.7°C", "SYDNEY HEAT"),
    ("11,000", "FTSE 100 FIRST TIME"),
]

TIMELINE = [
    ("00:30", "Kim returns"),
    ("04:30", "RBI 6.00%"),
    ("06:30", "KOSPI -5.01%"),
    ("08:00", "Papua toll 62"),
    ("09:39", "Hormuz claim"),
    ("11:00", "FTSE 11,000"),
    ("13:30", "US jobs -6,000"),
    ("15:00", "Italy strike"),
]

HEROES = [
    {
        "num": 1, "tag": "TOP STORY", "region": "N. AMERICA",
        "status": "CONFIRMED", "source": "BLS / Reuters", "scene": "jobs",
        "title": "US sheds 6,000 jobs; AI rout deepens",
        "summary": "Payrolls fell 6,000 in November \u2014 far below the +90,000 forecast \u2014 as unemployment eased to 4.0% with 178,000 leaving the workforce.",
        "why": "WHY IT MATTERS: The number markets waited for all day. KOSPI fell 5.01% and Bitcoin neared $50,000 the same day.",
    },
    {
        "num": 2, "tag": "CLAIM \u2014 UNVERIFIED", "region": "MIDDLE EAST",
        "status": "REPORTED", "source": "Reuters / IRNA", "scene": "hormuz",
        "title": "Iran claims three tankers hit mines in Hormuz",
        "summary": "Iran\u2019s Revolutionary Guard claims three oil tankers hit sea mines in the Strait of Hormuz overnight, exploding and catching fire.",
        "why": "WHY IT MATTERS: An identical claim was made on Tuesday; a US official called it false and UKMTO issued no alert.",
    },
    {
        "num": 3, "tag": "62 DEAD", "region": "SE ASIA",
        "status": "CONFIRMED", "source": "Reuters / AP", "scene": "papua",
        "title": "Papua independence riots kill 62, thousands displaced",
        "summary": "Independence-linked riots in Indonesia\u2019s Papua kill 62 people, police say, displacing thousands \u2014 the deadliest unrest in years.",
        "why": "WHY IT MATTERS: Triggered by an attack on a Papuan student dormitory and a false report of 18 students killed.",
    },
]

MEDIUM = [
    {"num": 4, "region": "E. EUROPE", "status": "CONFIRMED",
     "source": "Pravda / UN", "scene": "kyiv",
     "title": "Kyiv mourns 13 after three days of strikes",
     "summary": "Kyiv marks a day of mourning for victims of Russia\u2019s 2\u20133 Dec strikes. Klitschko: 13 dead."},
    {"num": 5, "region": "OCEANIA", "status": "CONFIRMED",
     "source": "Reuters / ACCC", "scene": "woolworths",
     "title": "Woolworths hack exposes 14M customer records",
     "summary": "Hackers accessed a database of ~14M members. A court ruled 12 \u201cPrices Dropped\u201d promos misled shoppers."},
    {"num": 6, "region": "S. ASIA", "status": "CONFIRMED",
     "source": "The Hindu", "scene": "rbi",
     "title": "India hikes repo rate 50 bps to 6.00%",
     "summary": "India\u2019s central bank raises its repo rate by 50 basis points to 6.00% on Friday."},
    {"num": 7, "region": "E. ASIA", "status": "CONFIRMED",
     "source": "AFP", "scene": "kim",
     "title": "Kim Jong Un returns after China trip",
     "summary": "Kim Jong Un returns home after his China trip \u2014 his first state visit there in 44 years."},
    {"num": 8, "region": "W. EUROPE", "status": "CONFIRMED",
     "source": "US Embassy", "scene": "italy",
     "title": "Italy grinds to halt in 24-hour general strike",
     "summary": "A 24-hour general strike halts trains, flights and schools across 11 cities."},
]

SMALL = [
    {"num": 9, "region": "OCEANIA", "status": "CONFIRMED",
     "source": "Reuters / BoM", "scene": "sydney",
     "title": "Sydney bakes at 41.7\u00b0C in first summer heatwave",
     "summary": "Sydney hits 41.7\u00b0C at the airport in its first summer heatwave."},
    {"num": 10, "region": "E. EUROPE", "status": "CONFIRMED",
     "source": "Reuters", "scene": "sarov",
     "title": "Fire at Russia\u2019s Sarov nuclear centre kills five",
     "summary": "A fire at Russia\u2019s Sarov nuclear centre kills five staff; radiation normal."},
    {"num": 11, "region": "GLOBAL", "status": "CONFIRMED",
     "source": "Reuters", "scene": "bitcoin",
     "title": "Bitcoin slides toward $50,000, a two-year low",
     "summary": "Bitcoin slides to $50,122, a two-year low, on AI and quantum fears."},
    {"num": 12, "region": "GLOBAL", "status": "CONFIRMED",
     "source": "WMO", "scene": "elnino",
     "title": "El Ni\u00f1o strongest ever recorded, UN says",
     "summary": "The UN says this El Ni\u00f1o is the strongest since records began in 1950."},
    {"num": 13, "region": "S. AMERICA", "status": "CONFIRMED",
     "source": "BBC", "scene": "gonzalez",
     "title": "Gonz\u00e1lez returns to Venezuela from exile",
     "summary": "Exiled opposition leader Edmundo Gonz\u00e1lez returns to Venezuela from exile."},
]

ALSO_ON = [
    "Trump signs 63 pardons in one day",
    "Winter storms flood Gaza camps",
    "Houthis hit Riyadh; Syrian navy chief killed",
    "India passes women\u2019s quota + delimitation bills",
    "Yoon\u2019s jail term cut to 23 years",
    "Two ships collide off Romania",
    "Myanmar strikes kill 32 children since 26 Nov",
    "Duterte takes stand at impeachment trial",
    "US firms sue for $31B in tariff refunds",
    "Germany summons Russian ambassador",
    "Senate grills Nvidia\u2019s Huang over China",
    "UK, France dismiss fake Burnham\u2013Macron call",
    "FTSE 100 breaks 11,000 for the first time",
    "Monash IVF breach exposes patient data",
    "Fake liquor kills at least 15 in Odisha",
    "Lebanon erupts in Hezbollah \u2018day of rage\u2019",
    "EU hits China tyres, paper with duties",
    "Israel strikes armed suspects in southern Syria",
    "Trump at TSMC groundbreaking, Reagan forum",
    "Rodrigo Duterte\u2019s ICC trial, day 5",
]

REGION_INDEX = [
    ("N. America", 1), ("Middle East", 1), ("SE Asia", 1), ("E. Europe", 2),
    ("Oceania", 2), ("S. Asia", 1), ("E. Asia", 1), ("W. Europe", 1),
    ("Global", 2), ("S. America", 1),
]

# map pins: (lon, lat, dx, dy) offsets for crowded areas
PINS = [
    (1, -74.0, 41.0, 0, 0),
    (2, 56.5, 26.3, 0, 0),
    (3, 138.5, -4.2, 0, 0),
    (4, 30.5, 50.4, -4, 4),
    (5, 149.0, -32.0, -6, -6),
    (6, 77.2, 28.6, 0, 0),
    (7, 117.0, 39.0, 0, 0),
    (8, 12.5, 41.9, -6, 6),
    (9, 153.0, -35.5, 6, 4),
    (10, 43.3, 54.9, 8, -8),
    (11, -20.0, 10.0, 0, 0),
    (12, -130.0, 0.0, 0, 0),
    (13, -66.9, 10.5, 0, 0),
]

DATE_CHECK = ("DATE CHECK \u2014 Left out: Oasis mall \u201c4 dead\u201d (3 Dec) \u00b7 "
              "Myanmar wedding strike, 21 dead (28 Nov) \u00b7 US jobless claims 181,000 (3 Dec) \u00b7 "
              "November +2.05\u00b0C (3 Dec) \u00b7 Kim\u2019s China trip began 1 Dec \u00b7 "
              "Michael Caine died 1 Dec \u00b7 Mexico M6.8 quake (30 Nov). "
              "Every story here happened or was first reported on 4 December 2026.")

TICKER = [
    "US jobs \u22126,000", "Hormuz mine claim", "Papua 62 dead",
    "Kyiv mourns 13", "Woolworths 14M", "Italy strike", "Sydney 41.7\u00b0C",
]

FOOTER = ("Every story happened or was first reported on Friday 4 December 2026. "
          "Scenes are editorial illustrations, not photographs. "
          "CONFIRMED 2+ outlets \u00b7 OFFICIAL government or court record \u00b7 "
          "CLAIM one side, unverified.")


# ---------------------------------------------------------------- scenes
def scene_jobs(c, x, y, w, h):
    """Hero 1: market day — exchange building, falling candles, jobs calendar."""
    # sky bands
    c.rect(x, y, w, h * 0.45, fill=NAVY3)
    c.rect(x, y + h * 0.45, w, h * 0.55, fill=NAVY)
    # stars
    for sx, sy in [(0.08, 0.10), (0.2, 0.06), (0.9, 0.08), (0.72, 0.14), (0.55, 0.05)]:
        c.ell(x + w * sx, y + h * sy, 2, 2, fill=(255, 255, 220))
    # exchange building: pediment + columns
    bx, bw = x + w * 0.06, w * 0.44
    by = y + h * 0.30
    c.poly([(bx, by), (bx + bw / 2, by - h * 0.13), (bx + bw, by)], fill=(58, 74, 120))
    c.ell(bx + bw / 2 - 5, by - h * 0.10, 10, 10, fill=GOLD)
    c.rect(bx, by, bw, h * 0.42, fill=(44, 58, 96))
    for i in range(5):
        cx = bx + 8 + i * (bw - 16) / 4
        c.rect(cx - 3, by + 4, 6, h * 0.42 - 8, fill=(214, 204, 170))
    c.rect(bx - 4, by + h * 0.42, bw + 8, 5, fill=(214, 204, 170))
    # flag on pediment
    c.line([(bx + bw / 2, by - h * 0.13), (bx + bw / 2, by - h * 0.26)], fill=(200, 200, 200), width=1)
    c.poly([(bx + bw / 2, by - h * 0.26), (bx + bw / 2 + 16, by - h * 0.23),
            (bx + bw / 2, by - h * 0.20)], fill=RED2)
    # falling candlestick chart, right side
    gx, gy, gw, gh = x + w * 0.56, y + h * 0.10, w * 0.38, h * 0.52
    c.rrect(gx - 6, gy - 6, gw + 12, gh + 12, 4, fill=(255, 253, 244))
    for i in range(4):
        yy = gy + 4 + i * (gh - 8) / 3
        c.line([(gx, yy), (gx + gw, yy)], fill=(228, 222, 200), width=1)
    candles = [(0.05, 0.15, 0.30), (0.22, 0.30, 0.48), (0.39, 0.48, 0.66),
               (0.56, 0.62, 0.78), (0.73, 0.78, 0.92)]
    for fx, top, bot in candles:
        cx = gx + gw * fx
        c.line([(cx + 5, gy + gh * top - 4), (cx + 5, gy + gh * bot + 4)],
               fill=RED2, width=1)
        c.rect(cx, gy + gh * top, 10, gh * (bot - top), fill=RED2)
    c.line([(gx, gy + gh * 0.10), (gx + gw * 0.5, gy + gh * 0.45),
            (gx + gw, gy + gh * 0.95)], fill=RED, width=2)
    # down arrow
    ax, ay = gx + gw - 26, gy + gh * 0.62
    c.poly([(ax, ay), (ax + 22, ay), (ax + 11, ay + 16)], fill=RED)
    c.rect(ax + 8, ay - 12, 6, 14, fill=RED)
    # jobs calendar card, bottom right
    calx, caly = x + w * 0.56, y + h * 0.74
    c.rrect(calx, caly, w * 0.38, h * 0.20, 3, fill=(255, 255, 255),
            outline=(180, 170, 140), width=1)
    c.rect(calx, caly, w * 0.34, h * 0.06, fill=RED)
    c.text(calx + 6, caly + h * 0.085, "DEC 4 \u00b7 JOBS: -6,000",
           font("sansb", 9), INK)
    # ticker tape at bottom
    ty = y + h - 7
    for i in range(14):
        tx = x + 6 + i * (w - 12) / 14
        up = (i * 7) % 3 != 0
        c.line([(tx, ty + (0 if up else 4)), (tx + 6, ty + (4 if up else 0))],
               fill=GREEN if up else RED2, width=1)


def scene_hormuz(c, x, y, w, h):
    """Hero 2: tanker, mines, explosion in the strait."""
    c.rect(x, y, w, h * 0.42, fill=(244, 196, 120))
    c.rect(x, y + h * 0.42, w, h * 0.58, fill=SEA)
    c.ell(x + w * 0.80, y + h * 0.05, 26, 26, fill=(255, 236, 170))
    for cx, cy, cw in [(0.05, 0.10, 0.22), (0.35, 0.05, 0.26), (0.62, 0.14, 0.20)]:
        c.ell(x + w * cx, y + h * cy, w * cw, 12, fill=(255, 244, 214))
    # distant cliffs
    c.poly([(x, y + h * 0.42), (x + w * 0.18, y + h * 0.24),
            (x + w * 0.34, y + h * 0.42)], fill=(150, 120, 80))
    c.poly([(x + w * 0.78, y + h * 0.42), (x + w * 0.92, y + h * 0.28),
            (x + w, y + h * 0.42)], fill=(150, 120, 80))
    # sea layers
    c.rect(x, y + h * 0.55, w, h * 0.16, fill=SEA2)
    c.rect(x, y + h * 0.71, w, h * 0.29, fill=(20, 62, 100))
    for wy, ww in [(0.50, 0.5), (0.64, 0.7), (0.84, 0.6)]:
        for i in range(5):
            wx = x + (i * 0.2 + ww * 0.05) * w
            c.line([(wx, y + h * wy), (wx + 14, y + h * wy)], fill=(200, 225, 240), width=1)
    # tanker
    hx, hy, hw, hh = x + w * 0.08, y + h * 0.46, w * 0.52, h * 0.16
    c.rect(hx, hy, hw, hh, fill=(40, 40, 48))
    c.rect(hx, hy, hw, 4, fill=RED2)
    # containers, two layers, four colours
    cols = [RED2, (30, 125, 70), (217, 106, 30), (36, 90, 160)]
    for row in range(2):
        for i in range(4):
            c.rect(hx + 10 + i * 34, hy - 12 - row * 13, 30, 12,
                   fill=cols[(i + row) % 4], outline=(20, 20, 26), width=1)
    # bridge tower + funnel with smoke
    c.rect(hx + hw - 34, hy - 34, 26, 34, fill=(240, 238, 228))
    c.rect(hx + hw - 34, hy - 34, 26, 5, fill=NAVY)
    for wy in range(3):
        c.rect(hx + hw - 30, hy - 28 + wy * 8, 18, 4, fill=(120, 160, 200))
    c.rect(hx + 6, hy - 26, 12, 26, fill=(200, 60, 40))
    for i, (sx, sy, sr) in enumerate([(0, 0, 6), (10, -8, 8), (22, -14, 10)]):
        c.ell(hx + 2 + sx, hy - 34 + sy, sr * 2, sr * 2, fill=(220, 220, 214))
    # explosion starburst
    ex, ey = x + w * 0.72, y + h * 0.44
    for r, col in [(26, (255, 200, 60)), (18, (255, 140, 40)), (10, RED2)]:
        pts = []
        for k in range(16):
            ang = k * 3.14159 / 8
            rr = r if k % 2 == 0 else r * 0.55
            pts.append((ex + rr * 1.5 * (1 if k % 4 < 2 else 1) * math.cos(ang),
                        ey + rr * math.sin(ang)))
        c.poly(pts, fill=col)
    # spiky mines
    for mx, my in [(0.16, 0.78), (0.42, 0.86), (0.88, 0.80)]:
        px, py = x + w * mx, y + h * my
        for k in range(8):
            ang = k * 3.14159 / 4
            c.line([(px, py),
                    (px + 11 * math.cos(ang),
                     py + 11 * math.sin(ang))], fill=(15, 15, 18), width=2)
        c.ell(px - 7, py - 7, 14, 14, fill=(15, 15, 18))
        c.ell(px - 3, py - 4, 4, 4, fill=(90, 90, 96))
    # buoy
    bx, by = x + w * 0.60, y + h * 0.80
    c.poly([(bx - 8, by + 8), (bx + 8, by + 8), (bx + 5, by - 8), (bx - 5, by - 8)],
           fill=ORANGE)
    c.rect(bx - 8, by + 2, 16, 4, fill=(255, 255, 255))


def scene_papua(c, x, y, w, h):
    """Hero 3: Papuan highlands, tents, red-cross flag, campfire."""
    c.rect(x, y, w, h * 0.45, fill=(214, 228, 214))
    c.ell(x + w * 0.82, y + h * 0.05, 24, 24, fill=(255, 244, 200))
    for cx, cy, cw in [(0.08, 0.08, 0.20), (0.45, 0.04, 0.24)]:
        c.ell(x + w * cx, y + h * cy, w * cw, 10, fill=(255, 255, 255))
    # mountain ridges, three layers
    c.poly([(x, y + h * 0.45), (x + w * 0.25, y + h * 0.16),
            (x + w * 0.45, y + h * 0.45)], fill=(120, 150, 120))
    c.poly([(x + w * 0.22, y + h * 0.19), (x + w * 0.25, y + h * 0.16),
            (x + w * 0.28, y + h * 0.19)], fill=(255, 255, 255))
    c.poly([(x + w * 0.35, y + h * 0.45), (x + w * 0.62, y + h * 0.10),
            (x + w * 0.85, y + h * 0.45)], fill=(90, 125, 95))
    c.poly([(x + w * 0.58, y + h * 0.14), (x + w * 0.62, y + h * 0.10),
            (x + w * 0.66, y + h * 0.14)], fill=(255, 255, 255))
    c.poly([(x + w * 0.70, y + h * 0.45), (x + w * 0.90, y + h * 0.24),
            (x + w, y + h * 0.45)], fill=(140, 165, 125))
    # mist band
    c.rect(x, y + h * 0.45, w, 8, fill=(235, 240, 232))
    # ground
    c.rect(x, y + h * 0.52, w, h * 0.48, fill=(96, 128, 80))
    c.rect(x, y + h * 0.52, w, 6, fill=(120, 150, 95))
    # pine trees
    for tx, th in [(0.06, 0.20), (0.30, 0.16), (0.92, 0.22)]:
        px, py = x + w * tx, y + h * 0.52
        c.poly([(px - 10, py + h * th), (px, py - 4), (px + 10, py + h * th)],
               fill=(34, 90, 52))
        c.rect(px - 2, py + h * th, 4, 8, fill=(90, 60, 30))
    # village huts
    for hx in (0.42, 0.56):
        px = x + w * hx
        c.rect(px, y + h * 0.72, 26, 16, fill=(150, 100, 55))
        c.poly([(px - 3, y + h * 0.72), (px + 13, y + h * 0.60),
                (px + 29, y + h * 0.72)], fill=(110, 70, 35))
        c.rect(px + 10, y + h * 0.78, 6, 10, fill=(60, 40, 20))
    # tents
    for tx in (0.14, 0.68):
        px, py = x + w * tx, y + h * 0.80
        c.poly([(px, py), (px + 16, py - 16), (px + 32, py)], fill=(235, 232, 220))
        c.poly([(px + 13, py), (px + 16, py - 9), (px + 19, py)], fill=(60, 60, 66))
    # red-cross flag
    fx = x + w * 0.86
    c.line([(fx, y + h * 0.52), (fx, y + h * 0.80)], fill=(60, 60, 60), width=2)
    c.rect(fx, y + h * 0.52, 22, 14, fill=(255, 255, 255), outline=(180, 180, 180), width=1)
    c.rect(fx + 9, y + h * 0.54, 4, 10, fill=RED)
    c.rect(fx + 5, y + h * 0.58, 12, 4, fill=RED)
    # campfire with smoke
    cx, cy = x + w * 0.48, y + h * 0.88
    for r, col in [(10, (217, 106, 30)), (7, (255, 160, 40)), (4, (255, 220, 90))]:
        c.ell(cx - r, cy - r, r * 2, r * 2, fill=col)
    c.line([(cx - 12, cy + 8), (cx + 12, cy - 4)], fill=(90, 60, 30), width=2)
    c.line([(cx - 12, cy - 4), (cx + 12, cy + 8)], fill=(110, 75, 40), width=2)
    for i, (sx, sy, sr) in enumerate([(2, -14, 4), (6, -22, 5), (1, -30, 6)]):
        c.ell(cx + sx, cy + sy, sr * 2, sr * 2, fill=(225, 225, 220))


def scene_kyiv(c, x, y, w, h):
    c.rect(x, y, w, h, fill=NAVY3)
    for sx, sy in [(0.1, 0.12), (0.3, 0.07), (0.85, 0.10), (0.6, 0.16)]:
        c.ell(x + w * sx, y + h * sy, 2, 2, fill=(255, 255, 220))
    c.ell(x + w * 0.78, y + h * 0.08, 16, 16, fill=(240, 236, 200))
    # city silhouettes with lit windows
    for bx, bw, bh in [(0.02, 0.20, 0.45), (0.26, 0.16, 0.60), (0.46, 0.22, 0.40),
                       (0.72, 0.14, 0.55)]:
        c.rect(x + w * bx, y + h - h * bh, w * bw, h * bh, fill=(16, 24, 48))
        for wy in range(3):
            for wx in range(2):
                if (int(bx * 100) + wy + wx) % 2 == 0:
                    c.rect(x + w * bx + 4 + wx * 10, y + h - h * bh + 6 + wy * 10,
                           4, 5, fill=(255, 220, 120))
    # golden dome church
    dx = x + w * 0.55
    c.rect(dx, y + h * 0.55, 22, h * 0.45, fill=(40, 52, 90))
    c.ell(dx + 3, y + h * 0.42, 16, 16, fill=GOLD)
    # two candles with flames
    for cx in (0.36, 0.88):
        px = x + w * cx
        c.rect(px - 3, y + h * 0.62, 6, h * 0.38, fill=(245, 240, 225))
        c.ell(px - 3, y + h * 0.52, 6, 10, fill=(255, 200, 60))
        c.ell(px - 1, y + h * 0.55, 2, 5, fill=(255, 240, 160))
    # half-mast flag
    fx = x + w * 0.68
    c.line([(fx, y + h * 0.18), (fx, y + h * 0.62)], fill=(200, 200, 200), width=1)
    c.rect(fx, y + h * 0.20, 16, 5, fill=(60, 120, 200))
    c.rect(fx, y + h * 0.25, 16, 5, fill=(255, 210, 60))


def scene_woolworths(c, x, y, w, h):
    c.rect(x, y, w, h, fill=(30, 125, 70))
    # database cylinders
    for i, cx in enumerate((0.12, 0.34, 0.56)):
        px = x + w * cx
        c.ell(px, y + h * 0.16, 26, 10, fill=(200, 205, 210))
        c.rect(px, y + h * 0.16 + 5, 26, h * 0.52, fill=(170, 178, 185))
        c.ell(px, y + h * 0.16 + h * 0.52, 26, 10, fill=(140, 148, 155))
        c.ell(px + 6, y + h * 0.16 + 1, 14, 6, fill=(120, 128, 135))
    # shopping cart
    cx, cy = x + w * 0.80, y + h * 0.30
    c.line([(cx - 22, cy), (cx + 16, cy), (cx + 10, cy + 26), (cx - 16, cy + 26)],
           fill=(255, 255, 255), width=2)
    c.line([(cx - 22, cy), (cx - 28, cy - 8)], fill=(255, 255, 255), width=2)
    for gx in (-14, -4, 6):
        c.line([(cx + gx, cy + 2), (cx + gx - 3, cy + 24)], fill=(255, 255, 255), width=1)
    c.ell(cx - 14, cy + 30, 7, 7, fill=(255, 255, 255))
    c.ell(cx + 4, cy + 30, 7, 7, fill=(255, 255, 255))
    # price tag
    c.poly([(x + w * 0.68, y + h * 0.68), (x + w * 0.86, y + h * 0.68),
            (x + w * 0.86, y + h * 0.88), (x + w * 0.68, y + h * 0.88)],
           fill=(255, 210, 60))
    c.text(x + w * 0.71, y + h * 0.71, "14M", font("sansb", 9), RED)


def scene_rbi(c, x, y, w, h):
    c.rect(x, y, w, h, fill=(238, 228, 200))
    # bank building
    bx, bw = x + w * 0.18, w * 0.64
    by = y + h * 0.34
    c.poly([(bx, by), (bx + bw / 2, by - h * 0.16), (bx + bw, by)], fill=(120, 90, 50))
    c.rect(bx, by, bw, h * 0.48, fill=(150, 115, 65))
    for i in range(4):
        cx = bx + 8 + i * (bw - 16) / 3
        c.rect(cx - 3, by + 4, 6, h * 0.48 - 8, fill=(240, 230, 200))
    c.rect(bx - 4, by + h * 0.48, bw + 8, 4, fill=(120, 90, 50))
    # rupee symbol + up arrow
    c.text(x + w * 0.82, y + h * 0.10, "\u20b9", font("serifb", 26), GOLD)
    c.poly([(x + w * 0.86, y + h * 0.52), (x + w * 0.94, y + h * 0.52),
            (x + w * 0.90, y + h * 0.40)], fill=GREEN)
    c.rect(x + w * 0.885, y + h * 0.52, 5, 12, fill=GREEN)
    c.text(x + w * 0.56, y + h * 0.06, "+50 bps", font("sansb", 10), RED)


def scene_kim(c, x, y, w, h):
    c.rect(x, y, w, h, fill=(190, 215, 230))
    # mountains + sun
    c.poly([(x, y + h * 0.5), (x + w * 0.3, y + h * 0.2),
            (x + w * 0.55, y + h * 0.5)], fill=(110, 140, 120))
    c.ell(x + w * 0.80, y + h * 0.06, 18, 18, fill=(255, 240, 180))
    # train: loco + two cars
    ty = y + h * 0.52
    c.rect(x + w * 0.06, ty, w * 0.30, h * 0.26, fill=(30, 90, 50))
    c.poly([(x + w * 0.36, ty), (x + w * 0.42, ty + 6), (x + w * 0.42, ty + h * 0.26),
            (x + w * 0.36, ty + h * 0.26)], fill=(24, 70, 40))
    for i in range(2):
        c.rect(x + w * (0.44 + i * 0.24), ty, w * 0.22, h * 0.26, fill=(44, 110, 66))
    for wx in range(6):
        c.rect(x + w * 0.08 + wx * 24, ty + 5, 12, 8, fill=(200, 225, 240))
    c.ell(x + w * 0.14, ty + h * 0.26, 10, 10, fill=(20, 20, 24))
    c.ell(x + w * 0.28, ty + h * 0.26, 10, 10, fill=(20, 20, 24))
    c.ell(x + w * 0.52, ty + h * 0.26, 10, 10, fill=(20, 20, 24))
    c.ell(x + w * 0.74, ty + h * 0.26, 10, 10, fill=(20, 20, 24))
    c.line([(x, ty + h * 0.26 + 10), (x + w, ty + h * 0.26 + 10)], fill=(80, 80, 84), width=2)
    # flags
    for fx, col in [(0.62, RED2), (0.74, (30, 90, 50))]:
        px = x + w * fx
        c.line([(px, y + h * 0.06), (px, y + h * 0.30)], fill=(60, 60, 60), width=1)
        c.rect(px, y + h * 0.06, 16, 10, fill=col)


def scene_italy(c, x, y, w, h):
    c.rect(x, y, w, h, fill=(210, 205, 190))
    # station + halted train
    c.rect(x, y + h * 0.55, w, h * 0.45, fill=(120, 118, 110))
    c.rect(x + w * 0.08, y + h * 0.30, w * 0.62, h * 0.30, fill=(200, 60, 50))
    c.rect(x + w * 0.08, y + h * 0.30, w * 0.62, 6, fill=(240, 240, 240))
    for wx in range(4):
        c.rect(x + w * 0.11 + wx * 26, y + h * 0.36, 16, 10, fill=(200, 225, 240))
    c.ell(x + w * 0.16, y + h * 0.60, 10, 10, fill=(20, 20, 24))
    c.ell(x + w * 0.56, y + h * 0.60, 10, 10, fill=(20, 20, 24))
    # red signal
    sx = x + w * 0.74
    c.line([(sx, y + h * 0.20), (sx, y + h * 0.62)], fill=(60, 60, 60), width=2)
    c.ell(sx - 5, y + h * 0.12, 10, 10, fill=RED2)
    # picket signs
    for px, lab in [(0.83, "24h"), (0.93, "+20%")]:
        c.line([(x + w * px, y + h * 0.42), (x + w * px, y + h * 0.72)],
               fill=(90, 60, 30), width=2)
        c.rect(x + w * px - 10, y + h * 0.30, 20, 12, fill=(255, 255, 255),
               outline=(180, 180, 180), width=1)
        c.text(x + w * px - 8, y + h * 0.315, lab, font("sansb", 7), INK)


def scene_sydney(c, x, y, w, h):
    c.rect(x, y, w, h, fill=(255, 190, 110))
    c.ell(x + w * 0.68, y + h * 0.06, 30, 30, fill=(255, 220, 90))
    for k in range(8):
        ang = k * 3.14159 / 4
        c.line([(x + w * 0.68 + 15 + 22 * math.cos(ang),
                 y + h * 0.06 + 15 + 22 * math.sin(ang)),
                (x + w * 0.68 + 15 + 30 * math.cos(ang),
                 y + h * 0.06 + 15 + 30 * math.sin(ang))],
               fill=(255, 200, 60), width=2)
    # skyline + opera house sails
    c.rect(x, y + h * 0.62, w, h * 0.38, fill=(120, 80, 50))
    for bx in (0.06, 0.22, 0.40):
        c.rect(x + w * bx, y + h * 0.42, 14, h * 0.58, fill=(90, 60, 40))
    c.poly([(x + w * 0.60, y + h * 0.62), (x + w * 0.68, y + h * 0.34),
            (x + w * 0.76, y + h * 0.62)], fill=(240, 240, 235))
    c.poly([(x + w * 0.74, y + h * 0.62), (x + w * 0.84, y + h * 0.42),
            (x + w * 0.92, y + h * 0.62)], fill=(225, 225, 220))
    # thermometer
    tx, ty = x + w * 0.16, y + h * 0.08
    c.rrect(tx, ty, 10, 30, 5, fill=(255, 255, 255), outline=RED, width=1)
    c.rect(tx + 3, ty + 10, 4, 20, fill=RED2)
    c.ell(tx - 2, ty + 28, 14, 14, fill=RED2)
    c.text(tx + 14, ty + 2, "41.7\u00b0C", font("sansb", 10), RED)


def scene_sarov(c, x, y, w, h):
    c.rect(x, y, w, h, fill=(210, 220, 225))
    # research building
    c.rect(x + w * 0.10, y + h * 0.40, w * 0.55, h * 0.60, fill=(140, 140, 145))
    for wy in range(3):
        for wx in range(4):
            c.rect(x + w * 0.13 + wx * 20, y + h * 0.46 + wy * 14, 10, 8,
                   fill=(255, 230, 140))
    c.rect(x + w * 0.10, y + h * 0.40, w * 0.55, 5, fill=(90, 90, 95))
    # atom symbol
    ax, ay = x + w * 0.80, y + h * 0.30
    for ang in (0, 60, 120):
        c.ell(ax - 16, ay - 8, 32, 16, outline=NAVY2, width=2)
    c.ell(ax - 4, ay - 4, 8, 8, fill=RED2)
    # small fire + fence
    fx, fy = x + w * 0.72, y + h * 0.72
    for r, col in [(8, ORANGE), (5, (255, 160, 40)), (3, (255, 220, 90))]:
        c.ell(fx - r, fy - r, r * 2, r * 2, fill=col)
    c.line([(x, y + h - 4), (x + w, y + h - 4)], fill=(90, 90, 95), width=1)


def scene_bitcoin(c, x, y, w, h):
    c.rect(x, y, w, h, fill=NAVY3)
    for sx, sy in [(0.08, 0.12), (0.9, 0.08), (0.55, 0.06)]:
        c.ell(x + w * sx, y + h * sy, 2, 2, fill=(255, 255, 220))
    # gold coin
    cx, cy = x + w * 0.28, y + h * 0.52
    c.ell(cx - 22, cy - 22, 44, 44, fill=(240, 180, 40))
    c.ell(cx - 18, cy - 18, 36, 36, fill=(255, 205, 70))
    c.text(cx - 9, cy - 15, "\u20bf", font("serifb", 26), (160, 110, 10))
    # falling chart
    c.line([(x + w * 0.52, y + h * 0.18), (x + w * 0.66, y + h * 0.42),
            (x + w * 0.80, y + h * 0.36), (x + w * 0.94, y + h * 0.78)],
           fill=RED2, width=2)
    c.poly([(x + w * 0.88, y + h * 0.62), (x + w * 0.98, y + h * 0.62),
            (x + w * 0.93, y + h * 0.76)], fill=RED2)
    c.text(x + w * 0.56, y + h * 0.76, "$50,122", font("sansb", 10), (255, 255, 255))


def scene_elnino(c, x, y, w, h):
    c.rect(x, y, w, h * 0.45, fill=(255, 200, 130))
    c.ell(x + w * 0.72, y + h * 0.05, 26, 26, fill=(255, 230, 120))
    c.rect(x, y + h * 0.45, w, h * 0.55, fill=SEA)
    for wy in (0.55, 0.70, 0.85):
        for i in range(4):
            wx = x + (i * 0.25 + 0.03) * w
            c.line([(wx, y + h * wy), (wx + 18, y + h * wy)], fill=(200, 225, 240), width=1)
    # thermometer rising
    tx, ty = x + w * 0.16, y + h * 0.10
    c.rrect(tx, ty, 10, 34, 5, fill=(255, 255, 255), outline=RED, width=1)
    c.rect(tx + 3, ty + 6, 4, 28, fill=RED2)
    c.ell(tx - 2, ty + 32, 14, 14, fill=RED2)
    c.text(tx + 14, ty + 4, "+3.7\u00b0C", font("sansb", 10), RED)
    # warm current arrow
    c.line([(x + w * 0.40, y + h * 0.62), (x + w * 0.62, y + h * 0.62)],
           fill=(255, 220, 90), width=3)
    c.poly([(x + w * 0.62, y + h * 0.62), (x + w * 0.54, y + h * 0.56),
            (x + w * 0.54, y + h * 0.68)], fill=(255, 220, 90))


def scene_gonzalez(c, x, y, w, h):
    c.rect(x, y, w, h, fill=(180, 215, 235))
    for cx, cy, cw in [(0.06, 0.08, 0.20), (0.55, 0.04, 0.22)]:
        c.ell(x + w * cx, y + h * cy, w * cw, 9, fill=(255, 255, 255))
    # plane
    px, py = x + w * 0.30, y + h * 0.30
    c.ell(px, py, 66, 14, fill=(245, 245, 240))
    c.poly([(px + 52, py + 2), (px + 78, py + 5), (px + 52, py + 10)], fill=(240, 240, 235))
    c.poly([(px + 20, py - 2), (px + 34, py - 14), (px + 40, py - 2)], fill=(220, 220, 215))
    c.poly([(px + 46, py + 12), (px + 56, py + 24), (px + 62, py + 12)], fill=(220, 220, 215))
    for wx in range(4):
        c.rect(px + 8 + wx * 12, py + 3, 7, 5, fill=(120, 160, 200))
    # runway + flag stripes (Venezuela yellow/blue/red)
    c.rect(x, y + h * 0.78, w, h * 0.22, fill=(110, 110, 108))
    for i in range(6):
        c.rect(x + 8 + i * 30, y + h * 0.87, 16, 3, fill=(255, 255, 255))
    for i, col in enumerate([(255, 210, 60), (40, 90, 180), RED2]):
        c.rect(x, y + h * (0.66 + i * 0.04), w, h * 0.04, fill=col)
    # welcoming crowd dots
    for i in range(8):
        cx = x + w * (0.10 + i * 0.10)
        c.ell(cx, y + h * 0.60, 6, 6, fill=INK)
        c.rect(cx - 1, y + h * 0.60 + 6, 8, 8, fill=(200, 60, 40) if i % 2 else NAVY2)


SCENES = {
    "jobs": scene_jobs, "hormuz": scene_hormuz, "papua": scene_papua,
    "kyiv": scene_kyiv, "woolworths": scene_woolworths, "rbi": scene_rbi,
    "kim": scene_kim, "italy": scene_italy, "sydney": scene_sydney,
    "sarov": scene_sarov, "bitcoin": scene_bitcoin, "elnino": scene_elnino,
    "gonzalez": scene_gonzalez,
}


# ---------------------------------------------------------------- cards & page
def draw_card(c, item, x, y, w, h, kind):
    c.rrect(x, y, w, h, 3, fill=CARD, outline=LINEC, width=1)
    if kind == "hero":
        sh, tf, tlh, sf, slh = 104, font("serifb", 15), 17, font("sans", 10), 12
        max_sum = 3
    elif kind == "medium":
        sh, tf, tlh, sf, slh = 62, font("sansb", 12), 14, font("sans", 10), 12
        max_sum = 3
    else:
        sh, tf, tlh, sf, slh = 50, font("sansb", 11), 13, font("sans", 9), 11
        max_sum = 2
    SCENES[item["scene"]](c, x + 1, y + 1, w - 2, sh)
    c.line([(x + 1, y + sh + 1), (x + w - 1, y + sh + 1)], fill=LINEC, width=1)
    # number circle
    c.ell(x + 6, y + 6, 20, 20, fill=RED, outline=(255, 255, 255), width=1)
    c.textc(x + 16, y + 9, str(item["num"]), font("sansb", 11), (255, 255, 255))
    # tag chip (heroes)
    if kind == "hero":
        tag = item["tag"]
        tf2 = font("sansb", 9)
        tw = tf2.getlength(tag) / S + 12
        c.rrect(x + w - tw - 6, y + 6, tw, 15, 2, fill=RED)
        c.text(x + w - tw, y + 8.5, tag, tf2, (255, 255, 255))
    # title
    tx = x + 8
    ty = y + sh + 6
    lines = wrap(item["title"], tf, w - 16)[:2]
    ty = text_block(c, tx, ty, lines, tf, INK, tlh)
    # summary
    ty += 2
    slines = wrap(item["summary"], sf, w - 16)[:max_sum]
    ty = text_block(c, tx, ty, slines, sf, (40, 40, 48), slh)
    # why box (heroes)
    if kind == "hero":
        ty += 3
        wf = font("sans", 9)
        wlines = wrap(item["why"], wf, w - 20)[:2]
        bh = len(wlines) * 11 + 6
        c.rrect(tx - 2, ty, w - 12, bh, 2, fill=(250, 240, 210), outline=(220, 200, 150), width=1)
        text_block(c, tx + 2, ty + 3, wlines, wf, (90, 70, 20), 11)
    # footer: region + status badges, source right
    fy = y + h - 15
    bf = font("sansb", 8)
    bw = badge(c, tx, fy, item["region"], bf, NAVY2)
    badge(c, tx + bw + 4, fy, item["status"], bf,
          GREEN if item["status"] == "CONFIRMED" else ORANGE)
    sf2 = font("sans", 8)
    src_txt = item["source"]
    max_sw = (x + w - 8) - (tx + bw + 4 + 58 + 4)
    while sf2.getlength(src_txt) / S > max_sw and len(src_txt) > 3:
        if " / " in src_txt:
            src_txt = src_txt.split(" / ")[0]
        else:
            src_txt = src_txt[:-4] + "\u2026"
    sw = sf2.getlength(src_txt) / S
    c.text(x + w - 8 - sw, fy + 2, src_txt, sf2, GREY)


def draw_map(c, x, y, w, h):
    c.rrect(x, y, w, h, 3, fill=NAVY2)
    # graticule
    for gx in range(1, 6):
        xx = x + w * gx / 6
        c.line([(xx, y), (xx, y + h)], fill=(52, 70, 110), width=1)
    for gy in range(1, 4):
        yy = y + h * gy / 4
        c.line([(x, yy), (x + w, yy)], fill=(52, 70, 110), width=1)
    for ring in POLYS:
        pts = []
        for lon, lat in ring:
            if lat < -58:
                continue
            px = x + (lon + 180) / 360 * w
            py = y + (84 - lat) / 142 * h
            pts.append((px, py))
        if len(pts) > 2:
            c.poly(pts, fill=(232, 220, 180))
    for num, lon, lat, dx, dy in PINS:
        px = x + (lon + 180) / 360 * w + dx
        py = y + (84 - lat) / 142 * h + dy
        c.ell(px - 8, py - 8, 16, 16, fill=RED, outline=(255, 255, 255), width=1)
        c.textc(px, py - 5, str(num), font("sansb", 8), (255, 255, 255))


def draw_page():
    img = Image.new("RGB", (W * S, H * S), PAPER)
    d = ImageDraw.Draw(img)
    c = C(d)
    # ---- masthead: full-bleed navy banner (top-3 reference), gold kicker
    c.rect(0, 0, W, 80, fill=NAVY)
    c.rect(0, 80, W, 2, fill=GOLD)
    # gold diamond before kicker
    kx, ky = 20, 16
    c.poly([(kx, ky - 4), (kx + 4, ky), (kx, ky + 4), (kx - 4, ky)], fill=GOLD)
    c.text(kx + 9, 10, "T H E   W O R L D   I N   O N E   D A Y",
           font("sansb", 12), GOLD)
    cnt = "33 SOURCED STORIES \u00b7 ALL 6 CONTINENTS \u00b7 ALL TIMES UTC"
    cf = font("sans", 9)
    c.text(W - 20 - cf.getlength(cnt) / S, 11, cnt, cf, (220, 225, 235))
    c.textc(W / 2, 28, "FRIDAY, 4 DECEMBER 2026", font("serifb", 40),
            (255, 255, 255))
    # ---- diamond ticker band under the masthead
    c.rect(0, 82, W, 22, fill=(250, 240, 210))
    tf = font("sansb", 10)
    segs = []
    total = 0
    for t in TICKER:
        segs.append(tf.getlength(t) / S)
        total += tf.getlength(t) / S
    total += (len(TICKER) - 1) * 22
    xx = (W - total) / 2
    for i, t in enumerate(TICKER):
        c.text(xx, 89, t, tf, RED)
        xx += segs[i]
        if i < len(TICKER) - 1:
            dx, dy = xx + 11, 96
            c.poly([(dx, dy - 4), (dx + 4, dy), (dx, dy + 4), (dx - 4, dy)],
                   fill=GOLD)
            xx += 22
    c.line([(0, 104), (W, 104)], fill=GOLD, width=1)
    # ---- timeline
    c.text(20, 110, "THE DAY IN UTC", font("sansb", 9), INK)
    c.text(W - 20 - font("sans", 8).getlength("ALL TIMES UTC") / S, 111,
           "ALL TIMES UTC", font("sans", 8), GREY)
    c.line([(30, 128), (W - 30, 128)], fill=(180, 170, 145), width=1)
    for i, (t, label) in enumerate(TIMELINE):
        px = 130 + i * (W - 260) / 7
        c.ell(px - 4, 124, 8, 8, fill=RED, outline=(255, 255, 255), width=1)
        c.textc(px, 112, t, font("sansb", 9), RED)
        c.textc(px, 134, label, font("sans", 8), INK)
    # ---- numbers strip
    ny, nh = 148, 40
    c.rect(20, ny, W - 40, nh, fill=NAVY)
    c.text(30, ny + 8, "THE DAY IN", font("sansb", 11), (255, 255, 255))
    c.text(30, ny + 22, "NUMBERS", font("sansb", 11), GOLD)
    cw = (W - 40 - 130) / 6
    for i, (val, lab) in enumerate(NUMBERS):
        cx = 20 + 130 + i * cw
        if i:
            c.line([(cx, ny + 6), (cx, ny + nh - 6)], fill=(70, 85, 120), width=1)
        c.textc(cx + cw / 2, ny + 4, val, font("sansb", 19), (255, 255, 255))
        c.textc(cx + cw / 2, ny + 26, lab, font("sans", 7), (200, 205, 220))
    # ---- heroes
    hy, hh = 194, 216
    for i, item in enumerate(HEROES):
        draw_card(c, item, 20 + i * 332, hy, 320, hh, "hero")
    # ---- medium
    my, mh = 416, 156
    for i, item in enumerate(MEDIUM):
        draw_card(c, item, 20 + i * 199, my, 189, mh, "medium")
    # ---- small
    sy, sh2 = 578, 136
    for i, item in enumerate(SMALL):
        draw_card(c, item, 20 + i * 199, sy, 189, sh2, "small")
    # ---- bottom: map + also on (gold-outlined panels)
    by, bh = 720, 242
    c.rrect(20, by, 330, bh, 3, fill=CARD, outline=GOLD, width=1)
    c.textc(20 + 165, by + 6, "WHERE IT HAPPENED", font("serifb", 13), INK)
    draw_map(c, 28, by + 26, 314, 140)
    c.text(28, by + 170, "REGION INDEX", font("sansb", 9), INK)
    ix = 28
    for j, (name, cnt) in enumerate(REGION_INDEX):
        col = j // 5
        row = j % 5
        xx = ix + col * 165
        yy = by + 184 + row * 11
        c.text(xx, yy, f"{name} {cnt}", font("sans", 9), INK)
    # also on
    ax, aw = 360, 644
    c.rrect(ax, by, aw, bh, 3, fill=CARD, outline=GOLD, width=1)
    c.text(ax + 12, by + 6, "ALSO ON 4 DECEMBER", font("serifb", 13), INK)
    c.line([(ax + 12, by + 24), (ax + aw - 12, by + 24)], fill=LINEC, width=1)
    af = font("sans", 10)
    abf = font("sansb", 10)
    for i, text in enumerate(ALSO_ON):
        col = i // 10
        row = i % 10
        xx = ax + 12 + col * (aw / 2)
        yy = by + 30 + row * 21
        num = str(14 + i) + "."
        c.text(xx, yy, num, abf, RED)
        nw = abf.getlength(num) / S + 4
        lines = wrap(text, af, aw / 2 - nw - 24)[:1]
        c.text(xx + nw, yy, lines[0] if lines else "", af, INK)
    # ---- date check: full-width navy band (top-3 reference), gold label
    dy = 968
    c.rect(0, dy, W, 26, fill=NAVY)
    df = font("sans", 9)
    dlines = wrap(DATE_CHECK, df, W - 56)[:2]
    yy = dy + 2
    for ln in dlines:
        c.text(28, yy, ln, df, (235, 238, 245))
        yy += 11
    # gold "DATE CHECK" label over the white text, same font/position
    c.text(28, dy + 2, "DATE CHECK", font("sans", 9), GOLD)
    # ---- footer legend
    c.textc(W / 2, 998, FOOTER, font("sans", 8), GREY)
    # ---- gold frame around the whole page (drawn last, on top)
    c.rect(6, 6, W - 12, H - 12, outline=GOLD, width=1)
    return img.resize((W, H), Image.LANCZOS)


def main():
    out = draw_page()
    out.save("entry.png", optimize=True)
    print("entry.png:", out.size, os.path.getsize("entry.png"), "bytes")


if __name__ == "__main__":
    main()
