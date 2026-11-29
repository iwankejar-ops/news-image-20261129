#!/usr/bin/env python3
"""Draw the news-image entry for Sunday 29 November 2026.

A one-page newspaper front page summing up the day in six verified
stories, drawn with pure Pillow: no downloaded images, no network.
Output: entry.png, 1024x1024, under 1 MiB. Deterministic.
"""

import math

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (248, 244, 236)
NAVY = (18, 36, 60)
GOLD = (198, 158, 38)
INK = (24, 24, 24)
GREY = (74, 70, 62)
CARD = (255, 255, 255)
EDGE = (214, 208, 194)

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"


def load(name, size):
    return ImageFont.truetype(FONT_DIR + name, size)


KICKER = load("DejaVuSans-Bold.ttf", 24)
DATELINE = load("DejaVuSans-Bold.ttf", 52)
SUBHEAD = load("DejaVuSans.ttf", 23)
TAG = load("DejaVuSans-Bold.ttf", 19)
HEADLINE = load("DejaVuSans-Bold.ttf", 28)
SUMMARY = load("DejaVuSans.ttf", 20)
ALSO = load("DejaVuSans-Bold.ttf", 19)
SOURCE = load("DejaVuSans.ttf", 17)

# (region, accent, headline, summary, icon)
STORIES = [
    ("TAIWAN", (104, 64, 196),
     "KMT sweeps Taiwan local polls",
     "Wins 11 of 22 posts; nuclear vote passes with 62% yes.",
     "ballot"),
    ("SPAIN", (178, 34, 34),
     "Spain votes in snap election",
     "38.7m voters decide 350 seats; 176 for a majority.",
     "box"),
    ("AFGHANISTAN", (146, 26, 18),
     "Blast beside Afghan school kills 10",
     "110 hurt in Kunar, most of them children.",
     "burst"),
    ("STRAIT OF HORMUZ", (13, 110, 138),
     "Two tankers hit mines, catch fire",
     "Blasts near Khasab port stoke Gulf fears.",
     "ship"),
    ("CALIFORNIA", (214, 98, 0),
     "5.0 quake rattles Los Angeles",
     "Tremors felt across the city; smoke at El Segundo refinery.",
     "quake"),
    ("GAZA", (5, 112, 66),
     "Gaza buries two MSF staff",
     "Killed outside a Gaza City clinic; MSF toll now 17.",
     "cross"),
]


def wrap(text, fnt, width):
    """Greedy word wrap; returns lines that fit width."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if fnt.getlength(trial) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def icon_ballot(d, cx, cy, s, col):
    # a ballot paper dropping into a box, with a tick
    d.rectangle([cx - 13 * s, cy - 30 * s, cx + 13 * s, cy - 4 * s],
                outline=col, width=max(3, int(4 * s)))
    d.line([cx - 8 * s, cy - 17 * s, cx - 2 * s, cy - 11 * s,
            cx + 8 * s, cy - 23 * s], fill=col,
           width=max(3, int(4 * s)), joint="curve")
    d.rectangle([cx - 27 * s, cy - 4 * s, cx + 27 * s, cy + 28 * s],
                outline=col, width=max(3, int(5 * s)))
    d.line([cx - 19 * s, cy - 4 * s, cx + 19 * s, cy - 4 * s],
           fill=col, width=max(3, int(5 * s)))


def icon_box(d, cx, cy, s, col):
    # ballot box with a paper slip going in
    d.rectangle([cx - 26 * s, cy - 2 * s, cx + 26 * s, cy + 28 * s],
                outline=col, width=max(3, int(5 * s)))
    d.line([cx - 18 * s, cy - 2 * s, cx + 18 * s, cy - 2 * s],
           fill=col, width=max(3, int(5 * s)))
    d.rectangle([cx - 12 * s, cy - 32 * s, cx + 12 * s, cy - 2 * s],
                outline=col, width=max(3, int(4 * s)))
    d.line([cx - 7 * s, cy - 17 * s, cx + 7 * s, cy - 17 * s],
           fill=col, width=max(3, int(3 * s)))
    d.line([cx - 7 * s, cy - 11 * s, cx + 7 * s, cy - 11 * s],
           fill=col, width=max(3, int(3 * s)))


def icon_burst(d, cx, cy, s, col):
    pts = []
    for i in range(24):
        ang = math.pi * i / 12
        r = 34 * s if i % 2 == 0 else 15 * s
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    d.polygon(pts, fill=col)
    d.ellipse([cx - 10 * s, cy - 10 * s, cx + 10 * s, cy + 10 * s],
              fill=(255, 255, 255))


def icon_ship(d, cx, cy, s, col):
    # tanker hull on waves, with a smoke plume
    d.polygon([(cx - 30 * s, cy + 2 * s), (cx + 30 * s, cy + 2 * s),
               (cx + 22 * s, cy + 18 * s), (cx - 22 * s, cy + 18 * s)],
              fill=col)
    d.rectangle([cx - 12 * s, cy - 14 * s, cx + 2 * s, cy + 2 * s],
                fill=col)
    d.line([cx + 14 * s, cy - 14 * s, cx + 14 * s, cy + 2 * s],
           fill=col, width=max(3, int(4 * s)))
    for dx in (-32, 0, 32):
        d.arc([cx + dx * s - 14 * s, cy + 20 * s,
               cx + dx * s + 14 * s, cy + 34 * s],
              start=0, end=180, fill=col, width=max(3, int(4 * s)))
    d.ellipse([cx + 4 * s, cy - 30 * s, cx + 16 * s, cy - 18 * s],
              fill=(255, 214, 64))


def icon_quake(d, cx, cy, s, col):
    # zigzag ground crack with a shaking building
    d.rectangle([cx - 24 * s, cy - 28 * s, cx - 4 * s, cy + 6 * s],
                outline=col, width=max(3, int(4 * s)))
    d.rectangle([cx + 4 * s, cy - 18 * s, cx + 24 * s, cy + 6 * s],
                outline=col, width=max(3, int(4 * s)))
    pts = [(cx - 34 * s, cy + 22 * s), (cx - 18 * s, cy + 12 * s),
           (cx - 6 * s, cy + 24 * s), (cx + 8 * s, cy + 12 * s),
           (cx + 20 * s, cy + 24 * s), (cx + 34 * s, cy + 14 * s)]
    d.line(pts, fill=col, width=max(3, int(5 * s)), joint="curve")


def icon_cross(d, cx, cy, s, col):
    d.rectangle([cx - 9 * s, cy - 28 * s, cx + 9 * s, cy + 28 * s],
                fill=col)
    d.rectangle([cx - 28 * s, cy - 9 * s, cx + 28 * s, cy + 9 * s],
                fill=col)


ICONS = {"ballot": icon_ballot, "box": icon_box, "burst": icon_burst,
         "ship": icon_ship, "quake": icon_quake, "cross": icon_cross}


def draw_panel(d, x, y, w, h, region, color, headline, summary, icon):
    d.rounded_rectangle([x, y, x + w, y + h], radius=10,
                        fill=CARD, outline=EDGE, width=2)
    d.rounded_rectangle([x, y, x + w, y + 8], radius=4, fill=color)
    d.rectangle([x, y + 4, x + w, y + 8], fill=color)
    ccx, ccy, r = x + 56, y + 56, 38
    d.ellipse([ccx - r, ccy - r, ccx + r, ccy + r], fill=color)
    ICONS[icon](d, ccx, ccy, 0.8, (255, 255, 255))
    d.text((x + 112, y + 32), region, font=TAG, fill=color)
    ty = y + 112
    for ln in wrap(headline, HEADLINE, w - 48)[:2]:
        d.text((x + 24, ty), ln, font=HEADLINE, fill=INK)
        ty += 35
    for ln in wrap(summary, SUMMARY, w - 48)[:2]:
        d.text((x + 24, ty + 6), ln, font=SUMMARY, fill=GREY)
        ty += 26


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    # masthead
    d.rectangle([0, 0, W, 150], fill=NAVY)
    d.rectangle([0, 150, W, 154], fill=GOLD)
    d.text((W // 2, 24), "THE WORLD IN ONE IMAGE", font=KICKER,
           fill=GOLD, anchor="ma")
    d.text((W // 2, 54), "SUNDAY, 29 NOVEMBER 2026", font=DATELINE,
           fill=(255, 255, 255), anchor="ma")
    d.text((W // 2, 120), "Six stories that defined the day",
           font=SUBHEAD, fill=(198, 205, 218), anchor="ma")
    # story grid: 2 columns x 3 rows
    gx, gy = 20, 166
    gw = (W - 2 * gx - 12) // 2
    gh = 250
    for i, (region, color, head, summ, icon) in enumerate(STORIES):
        px = gx + (i % 2) * (gw + 12)
        py = gy + (i // 2) * (gh + 12)
        draw_panel(d, px, py, gw, gh, region, color, head, summ, icon)
    # also-ran strip (two short lines so nothing is clipped) + sources
    d.text((W // 2, 950),
           "Also: Spain reaches the Davis Cup final  ·  Netanyahu offers "
           "rival Eisenkot the PM chair first",
           font=ALSO, fill=INK, anchor="ma")
    d.text((W // 2, 974),
           "US Air Force cloud breached  ·  New Zealand election ends "
           "in deadlock",
           font=ALSO, fill=INK, anchor="ma")
    d.text((W // 2, 998),
           "Sources: Reuters  ·  AP  ·  NYT  ·  BBC  —  29 November 2026",
           font=SOURCE, fill=GREY, anchor="ma")
    img.save("entry.png", optimize=True)
    import os
    size = os.path.getsize("entry.png")
    assert img.size == (1024, 1024), img.size
    assert size <= 1024 * 1024, size
    print("saved entry.png (%d bytes)" % size)


if __name__ == "__main__":
    main()
