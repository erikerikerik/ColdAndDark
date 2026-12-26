#!/usr/bin/env python3
"""Draws the placeholder pixel tiles. Wall shape comes from test_hallway.png (2016):
three clipped-corner recesses per wall, a sloped skirting, and floor rails."""
import pathlib, random
from PIL import Image, ImageDraw
A = pathlib.Path(__file__).resolve().parent.parent / "art"
C = dict(k=(12, 14, 18), d=(30, 34, 41), m=(42, 47, 56), l=(58, 65, 76), h=(84, 93, 106), r=(74, 52, 42))
def octa(d, x, y, w, h, c, fill): d.polygon([(x+c,y),(x+w-c,y),(x+w,y+c),(x+w,y+h-c),(x+w-c,y+h),(x+c,y+h),(x,y+h-c),(x,y+c)], fill=fill)
def wall(seed):
    rnd = random.Random(seed); im = Image.new("RGB", (320, 176), C["m"]); d = ImageDraw.Draw(im)
    for y in range(0, 176, 2):                                  # dithered falloff, light from above
        for x in range((y // 2) % 2 * 2, 320, 4):
            if rnd.random() < y / 230: im.putpixel((x, y), C["d"])
    d.rectangle((0, 0, 319, 9), fill=C["k"]); d.rectangle((0, 10, 319, 12), fill=C["l"])
    for i in range(3):
        x = 10 + i * 104; octa(d, x, 26, 92, 78, 14, C["h"]); octa(d, x + 1, 27, 91, 77, 14, C["k"]); octa(d, x + 4, 30, 85, 71, 12, C["d"])
        if seed == 1 and i == 1 or seed == 2 and i != 1:        # panel torn off: pipes and loose cable
            octa(d, x + 8, 34, 76, 62, 10, C["k"])
            for k in range(3): d.line((x + 12, 46 + k * 14, x + 80, 46 + k * 14), fill=C["r"] if k == 1 else C["l"], width=3)
            d.line((x + 30, 40, x + 38, 62, x + 34, 100, x + 42, 122), fill=C["h"])
        for px, py in ((x + 6, 20), (x + 86, 20), (x + 6, 109), (x + 86, 109)): d.rectangle((px, py, px + 1, py + 1), fill=C["l"])
    d.rectangle((0, 116, 319, 117), fill=C["k"]); d.rectangle((0, 118, 319, 146), fill=C["l"])   # sloped skirting
    for x in range(0, 320, 40): d.line((x, 118, x, 146), fill=C["m"])
    d.rectangle((0, 147, 319, 156), fill=C["d"]); d.rectangle((0, 157, 319, 175), fill=C["m"])     # floor
    d.line((0, 157, 319, 157), fill=C["h"]); d.line((0, 163, 319, 163), fill=C["k"]); d.line((0, 170, 319, 170), fill=C["k"])
    for _ in range((0, 5, 9)[seed]):                            # grime and scorch
        x, y, r = rnd.randrange(320), rnd.randrange(20, 176), rnd.randrange(6, 22)
        for _ in range(r * r):
            a, b = int(rnd.gauss(x, r / 2)), int(rnd.gauss(y, r / 2))
            if 0 <= a < 320 and 12 < b < 176: im.putpixel((a, b), C["k"])
    return im
w = Image.new("RGB", (320 * 3, 176))
for s in range(3): wall(s).save(A / f"wall_{s}.png")
# hull: 8 rows of plate (64x64, repeats), then one row of 16 edge tiles (bit 1 up, 2 right, 4 down, 8 left)
h = Image.new("RGB", (128, 72), (17, 20, 26)); d = ImageDraw.Draw(h); rnd = random.Random(7)
for x, y, a, b in ((0, 0, 40, 24), (40, 0, 24, 40), (0, 24, 24, 40), (24, 24, 16, 16), (24, 40, 40, 24)):
    t = rnd.choice(((33, 38, 48), (37, 43, 54), (30, 34, 43))); d.rectangle((x, y, x + a - 1, y + b - 1), fill=t)
    d.line((x, y, x + a - 1, y), fill=(48, 55, 68)); d.line((x, y + b - 1, x + a - 1, y + b - 1), fill=(19, 22, 28)); d.line((x + a - 1, y, x + a - 1, y + b - 1), fill=(19, 22, 28))
    d.point([(x + 3, y + 3), (x + a - 4, y + 3), (x + 3, y + b - 4), (x + a - 4, y + b - 4)], fill=(62, 71, 86))
for i in range(16):
    x = i * 8; d.rectangle((x, 64, x + 7, 71), fill=(36, 42, 53))
    if i & 4: d.rectangle((x, 70, x + 7, 71), fill=(46, 53, 65))
    if i & 2: d.rectangle((x + 6, 64, x + 7, 71), fill=(66, 76, 91))
    if i & 8: d.rectangle((x, 64, x + 1, 71), fill=(66, 76, 91))
    if i & 1: d.rectangle((x, 64, x + 7, 65), fill=(104, 118, 138))
h.save(A / "hull.png")
# wheelchair hero, 40px tall seated = placeholder
P = {"h": (58, 36, 30), "s": (222, 170, 136), "j": (214, 122, 58), "p": (62, 74, 98), "w": (190, 200, 212), "k": (24, 27, 33), "c": (110, 122, 140)}
hero = Image.new("RGBA", (36, 36)); d = ImageDraw.Draw(hero)
d.rectangle((11, 0, 19, 4), fill=P["h"]); d.rectangle((10, 2, 13, 9), fill=P["h"]); d.rectangle((14, 4, 20, 9), fill=P["s"]); d.point((18, 6), fill=P["k"])
d.rectangle((11, 10, 19, 20), fill=P["j"]); d.rectangle((17, 13, 24, 15), fill=P["j"]); d.rectangle((24, 13, 26, 15), fill=P["s"])
d.rectangle((12, 20, 25, 23), fill=P["p"]); d.rectangle((23, 23, 26, 31), fill=P["p"]); d.rectangle((23, 31, 29, 33), fill=P["k"])
d.rectangle((8, 9, 9, 24), fill=P["c"]); d.rectangle((5, 9, 8, 10), fill=P["c"]); d.rectangle((9, 24, 24, 25), fill=P["c"])
d.ellipse((4, 17, 22, 35), outline=P["w"], width=2); d.line((13, 18, 13, 34), fill=P["c"]); d.line((5, 26, 21, 26), fill=P["c"]); d.ellipse((24, 30, 29, 35), outline=P["w"])
hero.save(A / "hero_chair.png")
