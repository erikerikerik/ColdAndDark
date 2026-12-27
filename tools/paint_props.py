#!/usr/bin/env python3
"""Hi-res everything that is not a room wall: her, the hull, lift shafts, consoles, the reactor hall,
and Erik's own 2016 paintings (tree, coolant loop, command pod) at full size.

    python3 tools/paint_props.py [folder with the 2016 files]     # without the folder the paintings are left alone
"""
import json, math, sys, pathlib
import cv2, numpy as np
from PIL import Image
import scenes
from light import Scene
from paint_rooms import Hi, S, SYS, LAMPS
from layouts import *
OUT = ROOT / "art/hi"; OUT.mkdir(exist_ok=True)
def save(im, name): im = Image.fromarray(im) if isinstance(im, np.ndarray) else im; im.save(OUT / f"{name}.png")
def white(s, w, h, p=2.6): s.lamp(w * .35, -h * .25, 60, (255, 246, 230), p, max(w, h) * 3 + 120); s.lamp(w * 1.1, h * .4, 70, (130, 160, 220), p * .35, max(w, h) * 3 + 120)
# her
for part in ("body", "wheel", "chair"):
    s = Scene(48, 48, S, 5); scenes.her(s, 20, 40, part=part, z=2); white(s, 48, 48, 1.7); save(s.render((.16, .16, .2), alpha=True, colors=72), f"hero_{part}")
for k, reach in enumerate((0, .5, 1)):
    s = Scene(64, 26, S, 5); scenes.crawl(s, 34, 24, reach); white(s, 64, 26, 1.7); save(s.render((.16, .16, .2), alpha=True, colors=64), f"hero_crawl_{k}")
# hull: a 64x64 plate pattern that repeats, then 16 edge tiles (bit 1 up, 2 right, 4 down, 8 left)
s = Scene(128, 72, S, 7); s.box(0, 0, 128, 72, (40, 46, 56), z=0, t=.1)
for ox in (0, 64):
    for x, y, a, b, k in ((0, 0, 40, 24, 1), (40, 0, 24, 40, .86), (0, 24, 24, 40, .92), (24, 24, 16, 16, 1.2), (24, 40, 40, 24, 1.04)):
        s.box(ox + x + .4, y + .4, a - .8, b - .8, tuple(int(v * k) for v in (74, 84, 100)), r=1, z=0, t=2, bev=1.1, tex="metal", gloss=.5); s.bolts([(ox + x + u, y + v) for u in (4, a - 4) for v in (4, b - 4)], .9)
        if a > 30: s.groove((ox + x + 10, y + b / 2), (ox + x + a - 10, y + b / 2), .5, .8)
s.box(0, 64, 128, 8, (62, 70, 84), z=0, t=1, tex="metal")
for i in range(16):
    x = i * 8; e = dict(z=1, t=2.6, bev=1.2, tex="metal", gloss=.8); c = (128, 142, 162)
    if i & 4: s.box(x, 69.6, 8, 2.4, (70, 80, 96), **e)
    if i & 2: s.box(x + 5.6, 64, 2.4, 8, c, **e)
    if i & 8: s.box(x, 64, 2.4, 8, c, **e)
    if i & 1: s.box(x, 64, 8, 2.8, (160, 176, 198), **e)
s.lights.append((40, -400, 900, np.array((.9, 1, 1.15), np.float32) * .42, 4000)); im = s.render((.05, .055, .075), colors=48); im[:64 * S, 64 * S:] = im[:64 * S, :64 * S]; save(im, "hull")
# lift shaft, repeats every 32
s = Scene(48, 96, S, 3); s.box(0, 0, 48, 96, (34, 38, 46), z=0, t=.1, tex="metal")
for y in range(0, 96, 32): s.box(4, y + 13, 40, 5, (70, 78, 90), z=0, t=2, bev=1, tex="metal", gloss=.6); s.tube([(6, y), (42, y + 14)], 1.6, (58, 64, 74), z=0); s.tube([(6, y + 32), (42, y + 18)], 1.6, (58, 64, 74), z=0); s.box(22.5, y + 2, 3, 9, (201, 162, 39), z=1, t=1)
for x in (0, 43): s.box(x, 0, 5, 96, (120, 132, 148), z=1, t=4, bev=1.6, tex="metal", gloss=.8)
s.lights.append((24, -300, 500, np.array((1, 1, 1), np.float32) * .6, 2600)); im = s.render((.13, .14, .17), colors=40)[32 * S:64 * S]; a = np.full((*im.shape[:2], 1), 205, np.uint8); a[:, :5 * S] = 255; a[:, 43 * S:] = 255; save(np.dstack([im, a]), "shaft")
# console
s = Scene(34, 40, S, 8); s.box(13, 20, 8, 19, (74, 82, 94), z=0, t=5, prof="round", tex="metal", gloss=.6); s.box(8, 36, 18, 4, (60, 66, 76), r=1, z=2, t=3); s.poly([(2, 4), (32, 4), (30, 23), (4, 23)], (112, 122, 136), z=3, t=5, bev=2, tex="metal", gloss=.6); s.poly([(5, 7), (29, 7), (27.6, 17), (6.4, 17)], (12, 18, 24), z=8, t=-2, bev=.6, gloss=1)
for k in range(5): s.box(8 + k * 4, 19, 2.6, 2, [(190, 50, 36), (201, 162, 39), (120, 132, 148)][k % 3], z=8, t=1)
white(s, 34, 40, .9); save(s.render((.14, .14, .18), alpha=True, colors=40), "console")
# the hand wheel, bolted to the back wall: mount with gauge, the wheel, a box for two batteries, a battery
s = Scene(36, 44, S, 21); s.box(4, 8, 28, 32, (86, 94, 106), r=2, z=0, t=3, bev=1.4, tex="metal", gloss=.5); s.bolts([(x, y) for x in (6.6, 29.4) for y in (13.4, 37)], 1.2); s.box(12, 12, 12, 26, (92, 82, 74), r=1, z=3, t=3, bev=1.4, tex="rust", gloss=.4)
s.box(3, 0, 30, 10, (168, 52, 36), r=1.6, z=3, t=5, bev=1.6, wear=1.2); s.box(4.8, 2.4, 26.4, 4.4, (14, 16, 20), z=8, t=-1.4, bev=.6); s.disc(18, 25, 6, (92, 100, 112), z=5, t=4, tex="metal", gloss=.6)
white(s, 36, 44, .62); save(s.render((.13, .13, .16), alpha=True, colors=56), "spinner_mount")
s = Scene(30, 20, S, 24); s.box(0, 0, 30, 20, (112, 104, 62), r=1.5, z=0, t=5, bev=1.6, wear=1.4); s.bolts([(2.2, 2), (27.8, 2), (2.2, 18), (27.8, 18)], .8)
for x in (3.4, 15.4): s.box(x, 3, 11.4, 14.2, (16, 18, 22), z=5, t=-3, bev=1); s.box(x + 2, 4.4, 1.6, 2, (201, 162, 39), z=2, t=.8, tex="metal"); s.box(x + 7.4, 4.4, 1.6, 2, (201, 162, 39), z=2, t=.8, tex="metal")
white(s, 30, 20, .62); save(s.render((.13, .13, .16), alpha=True, colors=40), "spinner_box")
# her own room only: rollers in the floor that she backs the chair onto
s = Scene(64, 24, S, 25); s.poly([(0, 24), (10, 15), (54, 15), (64, 24)], (92, 100, 112), z=0, t=5, bev=2, tex="metal", gloss=.6); s.box(12, 16.4, 40, 6, (18, 20, 24), z=5, t=-3, bev=1)
for x in (21, 41): s.disc(x, 18.6, 5, (150, 160, 176), z=3, t=6, bev=3, tex="metal", gloss=.9); s.disc(x, 18.6, 1.6, (60, 64, 72), z=9, t=1)
s.box(1, 21, 8, 3, (201, 162, 39), z=5, t=.4, wear=1.4); s.box(55, 21, 8, 3, (201, 162, 39), z=5, t=.4, wear=1.4); s.box(50, 4, 9, 13, (168, 52, 36), r=1, z=4, t=5, bev=1.4, wear=1.2); s.disc(54.5, 8, 2.4, (222, 220, 206), z=9, t=.6)
white(s, 64, 24, .7); save(s.render((.13, .13, .16), alpha=True, colors=48), "rollers")
# Jefferies tubes: four different 160-long sections, a ladder, a hatch
from dress import WIRES
for k in range(4):
    s = Scene(160, 40, S, 60 + k); r = s.r; U = lambda a, b: float(r.uniform(a, b)); mt = dict(tex="metal", gloss=.55); s.box(0, 0, 160, 40, (70, 72, 78), z=0, t=.1, tex="metal")
    for y, d, c in ((6.5, 4.4, (74, 104, 168)), (11.6, 2.8, (150, 62, 44)), (15, 2, (206, 164, 44))): s.tube([(0, y), (160, y)], d, c, z=1, tex="paint", wear=1.2, gloss=.6); [s.box(U(4, 152), y - d * .7, 3, d * 1.4, (112, 122, 136), z=2, t=d * .6, prof="round", **mt) for _ in range(2)]
    for x in ((18, 74, 131), (34, 96, 150), (9, 62, 118), (46, 88, 140))[k]: s.box(x, 0, 6.6, 36, (104, 100, 88), z=2, t=6, bev=2, tex="paint", wear=1.5); s.bolts([(x + 3.3, y) for y in (4, 12, 20, 28)], 1)
    for _ in range(6):
        x, a, b = U(2, 140), U(8, 20), U(6, 12); y = U(18, 32 - b)
        if r.random() < .5: s.box(x, y, a, b, (96, 100, 108), r=1, z=1, t=2.4, bev=.8, tex="paint", wear=1.3); [s.box(x + 2, q, a - 4, 1.2, (18, 20, 24), rel=True, t=-1.4, bev=.4) for q in np.arange(y + 2, y + b - 1.6, 2.4)]
        else: s.box(x, y, a * .7, b, (112, 118, 128), r=1, z=1, t=4, bev=1.2, **mt); s.disc(x + 2.6, y + 2.6, .8, [(90, 220, 110), (240, 170, 50), (200, 50, 36)][int(r.integers(3))], z=6, t=.5, emit=2); s.cable(x + 4, y, x + U(-16, 20), 16, 2, .9, WIRES[int(r.integers(6))], z=3)
    for _ in range(3): x = U(-10, 120); c = WIRES[int(r.integers(6))]; s.cable(x, 17, x + U(30, 60), U(16, 20), U(3, 8), 1, c, z=6)
    s.box(0, 35, 160, 5, (84, 90, 100), z=4, t=5, bev=1.4, **mt); [s.box(x, 36.4, 5, 2.4, (20, 22, 26), rel=True, t=-1.6, bev=.5) for x in range(2, 160, 8)]; s.box(0, 0, 160, 2, (50, 54, 62), z=5, t=4, bev=1, **mt)
    if k in (0, 2): x = 100 if k == 0 else 30; s.box(x, 2, 18, 2.4, (255, 190, 110), z=9, t=1, emit=2.6); s.lamp(x + 9, 6, 22, (255, 180, 100), 2.4, 90); s.cone(x + 9, 4, 9, .8, 32, (255, 180, 100), .10)
    s.lamp(80, -30, 60, (150, 180, 230), 1.1, 200); s.stain(U(0, 160), U(0, 40), 40, 20, amt=.6); save(s.render((.10, .11, .14), colors=64), f"tube_{k}")
s = Scene(20, 32, S, 70)
for x in (2, 15): s.tube([(x + 1.5, -4), (x + 1.5, 36)], 3, (150, 124, 60), z=3, tex="paint", wear=1.4, gloss=.6)
for y in (4, 12, 20, 28): s.tube([(3, y), (17, y)], 2, (150, 158, 172), z=2)
s.lights.append((-60, -40, 90, np.ones(3, np.float32) * .9, 500)); save(s.render((.12, .12, .15), alpha=True, colors=32), "ladder")
s = Scene(36, 10, S, 71); s.box(0, 1, 36, 8, (201, 162, 39), r=1, z=0, t=3, bev=1, wear=1.3); s.box(4, 2.6, 28, 4.8, (46, 50, 58), z=3, t=-1.6, bev=.8, tex="metal"); s.tube([(13, 5), (23, 5)], 1.4, (190, 198, 210), z=4); [s.poly([(x, 1.4), (x + 2, 1.4), (x + .6, 2.4), (x - 1.4, 2.4)], (24, 24, 26), z=3, t=.2) for x in range(3, 34, 4)]; white(s, 36, 10, .8); save(s.render((.14, .14, .17), alpha=True, colors=32), "hatch")
s = Scene(30, 30, S, 22); s.ring(15, 15, 12, 2.8, (196, 58, 38), z=2, t=3, prof="round", gloss=.7, wear=1)
for a in (0, 2.094, 4.189): s.tube([(15, 15), (15 + 11.4 * math.cos(a), 15 + 11.4 * math.sin(a))], 2, (120, 130, 146), z=2)
s.disc(15, 15, 3.4, (150, 160, 176), z=3, t=3, prof="round", tex="metal", gloss=.8); s.disc(15 + 12, 15, 2.3, (32, 30, 32), z=5, t=3.4, prof="round", gloss=.5); s.lights.append((15, 15, 70, np.ones(3, np.float32) * .34, 240)); save(s.render((.17, .17, .2), alpha=True, colors=48), "spinner_wheel")
s = Scene(12, 14, S, 23); s.box(1, 2.4, 10, 11.4, (58, 124, 84), r=1, z=0, t=5, bev=1.4, wear=.8, gloss=.5); s.box(1, 5.4, 10, 3.2, (228, 220, 190), z=5, t=.2, wear=1); s.box(5.4, 5.8, 1.2, 2.4, (190, 50, 36), z=5.4, t=.1); s.box(4.8, 6.4, 2.4, 1.2, (190, 50, 36), z=5.4, t=.1)
for x in (2.4, 7.4): s.box(x, .4, 2.2, 2.6, (201, 162, 39), z=1, t=2, tex="metal", gloss=.9)
white(s, 12, 14, .6); save(s.render((.15, .15, .18), alpha=True, colors=32), "battery")
# reactor hall: the wall, then the machinery in front of the plasma
hist = history(json.load(open(ROOT / "data/ship.json"))); W, H = 648, 576
scenes.SPIN[414] = json.load(open(ROOT / "data/layout.json"))["414"]["spin"]; r = Hi(414, W, H, "plant", False, [h for h in hist[414] if h[0] == "burn"][:0], SYS["power"]); r.finish_up(); r.stain(560, 560, 120, 40, amt=.6); r.stain(60, 40, 90, 60, amt=.5); im = r.render(r.tint); (ROOT / "art/rooms_hi").mkdir(exist_ok=True); Image.fromarray(im).quantize(96, dither=0).save(ROOT / "art/rooms_hi/414.png"); Image.fromarray(im).resize((W, H), Image.BOX).save(ROOT / "art/rooms/414.png")
s = Scene(W, H, S, 14); c = 205; A, B_, D = (96, 106, 120), (126, 138, 154), (62, 70, 82); m = dict(tex="metal", gloss=.65)
for side in (-1, 1): x = c + side * 68 - 8; s.box(x, 20, 16, H - 40, A, z=2, t=8, bev=3, **m); s.bolts([(x + 8, y) for y in range(42, H - 40, 24)], 1.8); s.groove((x + 3, 30), (x + 3, H - 60), .5); s.groove((x + 13, 30), (x + 13, H - 60), .5)
for i in range(5): s.box(c - 80 + i * 34, 0, 14, 14, D, z=4, t=8, prof="round", **m)
s.box(c - 64, 36, 128, 18, D, r=2, z=6, t=6, **m); s.box(c - 92, 9, 184, 31, A, r=3, z=8, t=9, bev=4, **m); s.bolts([(c - 84 + k * 14, 34) for k in range(13)], 1.6); s.box(c - 40, 15, 80, 10, (201, 162, 39), z=17, t=.4, wear=1.4)
s.box(c - 70, H - 63, 140, 20, D, r=2, z=6, t=6, **m); s.box(c - 98, H - 47, 196, 40, A, r=3, z=8, t=10, bev=5, **m); s.bolts([(c - 88 + k * 16, H - 40) for k in range(12)], 1.6)
for i in range(12): x = c - 94 + i * 16; s.poly([(x, H - 18), (x + 8, H - 18), (x + 3, H - 10), (x - 5, H - 10)], (201, 162, 39) if i % 2 == 0 else (24, 24, 26), z=18, t=.3, wear=1.2)
for y in (112, 266, 432):
    s.box(c - 86, y, 172, 26, A, r=3, z=10, t=9, bev=4, **m); s.box(c - 78, y + 7, 156, 11, (18, 20, 24), z=19, t=-2, bev=.8); s.bolts([(c + k, y + q) for k in (-82, 82) for q in (5, 21)], 1.6); s.box(c - 52, y - 8, 12, 9, D, z=9, t=6, prof="round", **m); s.box(c + 40, y + 25, 12, 9, D, z=9, t=6, prof="round", **m)
for i, x in enumerate((536, 574, 611)):                                    # three coolant tanks
    s.tube([(x, 340), (x, 396)], 14, (64, 84, 190), z=2); s.box(x - 17.5, 36, 35, 314, (112, 124, 140), r=9, z=3, t=15, prof="round", tex="paint", gloss=.7, wear=.9); s.box(x - 12, 24, 24, 16, D, r=2, z=8, t=8, prof="round", **m); s.box(x - 11, 344, 22, 16, D, r=2, z=8, t=8, prof="round", **m)
    for y in (58, 196, 332): s.box(x - 18.4, y, 36.8, 6, B_, z=12, t=7, prof="round", **m)
    s.box(x - 6, 68, 12, 124, D, r=2, z=17, t=2, **m); s.box(x - 6, 206, 12, 118, D, r=2, z=17, t=2, **m); s.box(x - 4, 70, 8, 252, (12, 16, 22), r=2, z=18, t=-1, bev=.6, gloss=1); s.box(x + 8, 196, 7, 9, (226, 222, 200), z=17, t=.2, wear=1.4)
s.tube([(265, 198), (521, 198)], 15, (120, 40, 30), z=2, tex="paint", wear=1.2)          # hot return pipe
for x in (278, 360, 440, 512): s.box(x, 186, 13, 24, A, z=8, t=7, prof="round", **m); s.bolts([(x + 6.5, 190), (x + 6.5, 206)], 1.2)
for x in (320, 400, 480): s.box(x, 160, 5, 30, D, z=1, t=3, **m)
s.tube([(292, 540), (400, 540)], 20, (74, 86, 200), z=6, tex="paint", wear=1); s.box(300, 527, 10, 26, A, z=12, t=8, prof="round", **m); s.box(352, 527, 10, 26, A, z=12, t=8, prof="round", **m); s.box(396, 558, 40, 12, D, z=4, t=6, **m)
s.cable(352, 8, 318, 174, 26, 3, (24, 24, 28), z=14)
s.lamp(330, 10, 120, (255, 232, 200), 2.6, 640); s.lamp(620, 60, 110, (190, 210, 255), 1.6, 460); s.lamp(20, 200, 110, (190, 200, 230), 1.3, 460); s.lamp(400, 560, 100, (255, 210, 160), 1.1, 380); save(Image.fromarray(s.render((.08, .085, .105), alpha=True, colors=80)), "reactor_machine")
s = Scene(40, 40, S, 2); s.disc(20, 20, 18, B_, z=0, t=5, bev=2, **m); s.bolts([(20 + 16 * math.cos(a), 20 + 16 * math.sin(a)) for a in np.linspace(0, 6.28, 9)[:-1]], 1); s.disc(20, 20, 13.4, (22, 24, 30), z=5, t=-3, bev=1); white(s, 40, 40, .7); save(s.render((.12, .12, .15), alpha=True, colors=40), "pump_case")
s = Scene(40, 40, S, 2); [s.poly([(20 + 2.4 * math.cos(a - 1.2), 20 + 2.4 * math.sin(a - 1.2)), (20 + 12.4 * math.cos(a - .1), 20 + 12.4 * math.sin(a - .1)), (20 + 12.4 * math.cos(a + .42), 20 + 12.4 * math.sin(a + .42)), (20 + 2.4 * math.cos(a + 1.2), 20 + 2.4 * math.sin(a + 1.2))], (170, 184, 204), z=1, t=2, bev=1.6, **m) for a in np.linspace(0, 6.283, 6)[:-1]]; s.disc(20, 20, 4, (201, 162, 39), z=3, t=3, prof="round"); s.lights.append((20, 20, 60, np.ones(3, np.float32) * .5, 200)); save(s.render((.15, .15, .18), alpha=True, colors=32), "pump_blades")
# things to pick up for the first goal: a fuel can, a fuse, a cutting torch
s = Scene(26, 28, S, 5); s.box(3, 7, 20, 20, (186, 52, 36), r=2, z=0, t=8, bev=3, tex="paint", wear=1.4, gloss=.6); s.tube([(6, 7), (7, 3), (16, 3), (17, 7)], 2, (160, 40, 30), z=3); s.tube([(20, 8), (24, 3)], 3, D, z=4); [s.groove(a, b, .8, 1.2) for a, b in (((6, 11), (20, 24)), ((20, 11), (6, 24)))]; s.box(9, 14, 8, 6, (232, 206, 96), z=8, t=.4); white(s, 26, 28, .8); save(s.render((.16, .15, .15), alpha=True, colors=40), "fuel")
s = Scene(22, 12, S, 6); s.box(2, 3, 18, 7, (214, 220, 214), r=1, z=0, t=5, prof="round", gloss=1); s.box(1, 2, 5, 9, (206, 164, 78), r=1, z=1, t=6, prof="round", **m); s.box(16, 2, 5, 9, (206, 164, 78), r=1, z=1, t=6, prof="round", **m); s.box(8, 5, 6, 2.4, (190, 50, 36), z=6, t=.4); white(s, 22, 12, .8); save(s.render((.16, .15, .15), alpha=True, colors=32), "fuse")
s = Scene(34, 22, S, 7); s.box(3, 11, 20, 10, (206, 150, 44), r=3, z=0, t=8, prof="round", tex="paint", wear=1, gloss=.7); s.box(22, 13, 4, 6, D, r=1, z=1, t=5, prof="round", **m); s.tube([(24, 14), (20, 5), (28, 4), (32, 8)], 1.8, (40, 42, 48), z=6); s.tube([(12, 7), (26, 3)], 3, STEEL if "STEEL" in globals() else (150, 160, 172), z=9, **m); s.disc(12, 7, 1.6, (90, 160, 255), z=12, t=1, emit=1.2); white(s, 34, 22, .8); save(s.render((.16, .15, .15), alpha=True, colors=40), "torch")
# Erik's paintings at full size
if len(sys.argv) > 1:
    from psd_tools import PSDImage
    src = pathlib.Path(sys.argv[1])
    def layers(f, names):
        p = PSDImage.open(f); cv = Image.new("RGBA", p.size, (0, 0, 0, 0))
        for l in p:
            if l.name in names: i = np.array(l.topil().convert("RGBA")).astype(float); i[..., 3] *= l.opacity / 255; t = Image.new("RGBA", p.size, (0, 0, 0, 0)); t.paste(Image.fromarray(i.astype(np.uint8)), l.bbox[:2]); cv.alpha_composite(t)
        return cv
    t = layers(src / "tree_room.psd", ("Layer 7", "Layer 6", "Layer 3", "Layer 4", "Layer 5")); t.paste((0, 0, 0, 0), (0, 0, 4000, 1060)); t.paste((0, 0, 0, 0), (0, 0, 1600, 3000)); t = t.crop(t.getchannel("A").point(lambda v: 255 if v > 110 else 0).getbbox()); old = Image.open(ROOT / "art/tree.png").size; save(t.resize((old[0] * 3, old[1] * 3), Image.LANCZOS), "tree"); print("tree", t.size, old)
    t = layers(src / "engine.psd", ("Pipes blue", "blue pipe knuckles")); t = t.crop(t.getbbox()); old = Image.open(ROOT / "art/coolant_loop.png"); a = np.array(old.resize((old.width * 4, old.height * 4), Image.BICUBIC).getchannel("A")); big = t.resize((old.width * 4, old.height * 4), Image.LANCZOS)
    bg = Image.fromarray(np.dstack([np.full(a.shape, v, np.uint8) for v in (150, 176, 208)] + [np.where(a > 127, 255, 0).astype(np.uint8)])); bg.alpha_composite(big); save(bg, "coolant_loop"); print("loop", t.size, old.size)
    ship = Image.open(ROOT / "art/4k_ship.jpg").convert("RGB"); save(ship.crop((4703, 761, 4989, 976)).resize((424 * 3, 320 * 3), Image.LANCZOS), "pod")
