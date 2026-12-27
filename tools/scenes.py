"""Hand-set hi-res rooms and the shared walls, floor, screens and rubble."""
import math, numpy as np, cv2
from dress import dress
SPIN = {}      # room number -> where its hand wheel hangs, filled in by paint_rooms.py
DRY = [False]  # True while paint_rooms.py is only asking what is in the way

def out(s, *a): return s if DRY[0] else s.render(*a)
def clad(s, fin, n, deck):
    dress(s, fin, n, deck, SPIN.get(n)); s.a[:] = False   # from here on, s.a marks furniture
from light import Scene
ST, DK, WH = (120, 128, 140), (44, 48, 56), (214, 220, 224)
def shell(s, wall, floor, kind):
    w, h, r = s.w, s.h, s.r; B = h - 46
    s.box(0, 0, w, h, wall, z=0, t=.1, tex="paint", wear=.3)
    if kind == "tile":
        for x in range(0, w + 1, 10): s.groove((x, 10), (x, B - 2), .35, .7, .6)
        for y in range(18, B, 10): s.groove((0, y), (w, y), .35, .7, .6)
        for _ in range(26): x, y = int(r.integers(0, w // 10)) * 10, 18 + int(r.integers(0, (B - 20) // 10)) * 10; s.box(x + .5, y + .5, 9, 9, tuple(int(v * r.uniform(.72, 1.05)) for v in wall), z=r.uniform(-.2, .7), t=.4, bev=.6, gloss=.7)
        x, y = int(r.integers(1, w // 10 - 4)), int(r.integers(4, 9))                                   # a patch where tiles fell off, somewhere new each time
        for _ in range(int(r.integers(4, 12))): s.box(x * 10 + .4, 18 + y * 10 + .4, 9.2, 9.2, (62, 58, 56), z=-1.6, t=.4, bev=.4, gloss=.05, tex="rust"); x, y = min(w // 10 - 1, max(0, x + int(r.integers(-1, 2)))), min(10, max(1, y + int(r.integers(-1, 2))))
        s.box(0, B - 18, w, 3, (40, 140, 150), z=.4, t=.8, gloss=.6)
    if kind == "panel":
        for x in range(0, w, 54): s.box(x, 0, 10, B, tuple(int(v * .8) for v in wall), z=0, t=3, bev=1.4, tex="metal", gloss=.4); s.bolts([(x + 5, y) for y in range(20, B, 14)], .8)
    if kind == "wood":
        for x in range(0, w, 13): s.box(x + .3, B - 56, 12.4, 56, (112, 72, 46), z=.6, t=.8, bev=.8, tex="wood", gloss=.3)
        s.box(0, B - 60, w, 4, (136, 90, 56), z=1, t=1.6, tex="wood", gloss=.4)
    if kind == "hall":
        for x in range(10, w - 60, 104): s.poly([(x+12,24),(x+80,24),(x+94,38),(x+94,92),(x+80,106),(x+12,106),(x-2,92),(x-2,38)], tuple(min(255, int(v * 1.25)) for v in wall), z=0, t=2.4, bev=1.4, tex="metal"); s.poly([(x+15,28),(x+77,28),(x+90,41),(x+90,89),(x+77,102),(x+15,102),(x+2,89),(x+2,41)], tuple(int(v * .7) for v in wall), z=2.4, t=-4.6, bev=5, tex="metal")
    if kind == "slat":
        for x in range(0, w, 32): s.box(x, 10, 4, B - 10, tuple(int(v * .7) for v in wall), z=0, t=2.6, tex="wood")
        for y in range(40, B, 46): s.groove((0, y), (w, y), .5, .8, .7)
    if kind == "grid":
        for x in range(0, w, 40): s.box(x + .5, 14, 39, B - 18, tuple(int(v * r.uniform(.85, 1.12)) for v in wall), r=2, z=0, t=1.6, bev=1, tex="metal", gloss=.35); s.bolts([(x + 4, 18), (x + 36, 18), (x + 4, B - 9), (x + 36, B - 9)], .8)
    if kind == "ribs":
        for x in range(0, w, 10): s.box(x, 10, 5, B - 10, wall, z=0, t=2.6, bev=2.2, tex="paint", wear=.9)
        s.box(0, B - 9, w, 8, (206, 164, 44), z=2.6, t=.5, tex="paint", wear=1)
        for x in range(-8, w, 20): s.poly([(x, B - 1), (x + 9, B - 1), (x + 17, B - 9), (x + 8, B - 9)], (24, 22, 20), z=3.1, t=.1, bev=.2)
    s.box(0, 0, w, 9, DK, z=3, t=5, bev=2, tex="metal"); s.box(0, 9, w, 2.4, ST, z=2, t=2, tex="metal", gloss=.6)
    s.poly([(0, B), (w, B), (w, B + 18), (0, B + 18)], tuple(int(v * .62) for v in wall), z=1, t=5, bev=17, tex="metal", gloss=.4)   # sloped skirting, from the hallway render
    for x in range(0, w, 40): s.groove((x, B), (x, B + 18), .5, 1.2)
    s.box(0, B + 17, w, 29, floor, z=5, t=7, bev=26, tex="paint", wear=.9, gloss=.5)
    for y in (23, 30, 38): s.box(0, B + y, w, 1.4, ST, rel=True, t=.9, bev=.5, tex="metal", gloss=.8)
    for x in range(12, w, 34): s.groove((x, B + 18), (x - (w / 2 - x) * .06, h), .4, .9)
def rubble(s, n, x0, x1, cols, zz=13):
    for _ in range(n):
        x, y, a = s.r.uniform(x0, x1), s.r.uniform(s.h - 16, s.h - 3), s.r.uniform(1, 5); th = s.r.uniform(0, 6.3, 5); th.sort()
        s.poly([(x + a * math.cos(t) * 1.3, y + a * .7 * math.sin(t)) for t in th], cols[int(s.r.integers(len(cols)))], z=zz, t=2, bev=.8, gloss=.3)
def screen(s, x, y, w, h, col, kind="ecg"):
    s.box(x, y, w, h, (52, 58, 66), r=1, z=7, t=3, tex="metal", gloss=.5); s.box(x + 1.6, y + 1.6, w - 3.2, h - 3.2, (10, 26, 32), rel=True, t=-1, bev=.4, gloss=.9)
    if kind == "ecg": p = [(x + 3 + k * (w - 6) / 30, y + h * .45 - {14: 5, 15: -4, 16: 2, 6: 2}.get(k, 0) * h / 16) for k in range(31)]; s.tube(p, .45, col, rel=True, t=.2, emit=2.4)
    for k in range(3): s.box(x + 3, y + h - 7 + k * 1.6, s.r.uniform(.2, .8) * (w - 7), .6, col, rel=True, t=.1, emit=1.3)
def her(s, x, y=171, face=1, z=17, part='both'):
    X = lambda a: x + a * face; o = dict(z=z); Y = lambda b: y - 36 + b
    if part != 'body':
        s.ring(X(1), Y(26), 9.3, 1.5, (54, 56, 62), prof="round", t=1.4, **o); s.ring(X(1), Y(26), 7.7, .5, (196, 204, 214), z=z, t=.8, tex="metal", gloss=1)
        for a in range(0, 180, 24): c, d = 7.6 * math.cos(math.radians(a)), 7.6 * math.sin(math.radians(a)); s.tube([(X(1 - c), Y(26 - d)), (X(1 + c), Y(26 + d))], .28, (170, 178, 190), z=z)
    if part == 'wheel': return
    if part != 'her':
        s.tube([(X(-7), Y(8.5)), (X(-4.6), Y(9)), (X(-3.4), Y(24.5)), (X(9.5), Y(24.5)), (X(12), Y(32))], .9, (150, 158, 170), z=z + 1)
        s.box(min(X(-4.5), X(-3)), Y(11), 1.5, 13, (40, 44, 54), z=z + 1, t=1, tex="cloth")
    if part == 'chair':
        s.disc(X(12.4), Y(33.2), 2, (54, 56, 62), z=z + 2, t=1, prof='round'); return
    s.tube([(X(1), Y(22)), (X(9.5), Y(22.2))], 4.6, (56, 70, 100), z=z + 1, tex="cloth", gloss=.05); s.tube([(X(9.6), Y(22.5)), (X(11), Y(31))], 3.3, (50, 62, 90), z=z + 1, tex="cloth", gloss=.05)
    s.poly([(X(9.4), Y(31)), (X(12.4), Y(31)), (X(15.4), Y(33.4)), (X(15.2), Y(34.6)), (X(9.6), Y(34.6))], (38, 36, 40), z=z + 1, t=2.4, bev=1.4)
    s.poly([(X(-3), Y(10.5)), (X(2.6), Y(9.6)), (X(4.4), Y(14)), (X(3.8), Y(22.4)), (X(-2.6), Y(22.8))], (214, 112, 46), z=z + 2, t=3, bev=2.6, tex="cloth", gloss=.08)
    s.tube([(X(-.6), Y(11.8)), (X(.4), Y(17.6)), (X(6), Y(19))], 2.7, (190, 94, 38), z=z + 4, tex="cloth", gloss=.05); s.disc(X(7), Y(19.1), 1.35, (222, 168, 132), z=z + 4, t=1.4, prof="round", tex="cloth", gloss=.1)
    s.tube([(X(.6), Y(10.6)), (X(1), Y(8))], 2.2, (206, 150, 116), z=z + 2, tex="cloth", gloss=.1)
    m = s.M(); cv2.ellipse(m, tuple(s.P((X(1.6), Y(5)))[0]), (int(3.1 * s.S), int(3.9 * s.S)), 0, 0, 360, 1, -1); s.put(m, (226, 172, 136), z=z + 3, t=3, prof="round", gloss=.12, tex="none")
    s.poly([(X(4.4), Y(4.8)), (X(5.6), Y(6.2)), (X(4.4), Y(6.6))], (226, 172, 136), z=z + 4, t=1, bev=.5, tex="none"); s.box(min(X(3), X(3.9)), Y(4.6), .9, .8, (26, 22, 24), rel=True, t=.1)
    s.poly([(X(4.6), Y(2.9)), (X(3), Y(-.4)), (X(-.6), Y(-.8)), (X(-3), Y(1.6)), (X(-3.6), Y(8)), (X(-2.8), Y(13)), (X(-.6), Y(12)), (X(-.4), Y(6.4)), (X(1), Y(5)), (X(1.8), Y(3))], (74, 40, 30), z=z + 5, t=2.2, bev=1.8, tex="cloth", gloss=.3)
    s.disc(X(12.4), Y(33.2), 2, (54, 56, 62), z=z + 2, t=1, prof="round")
def bunk(s, x, c1, c2, mess):
    for px in (x, x + 60): s.box(px, 66, 3.4, 102, (92, 62, 44), z=12, t=4, prof="round", tex="wood", gloss=.4); s.disc(px + 1.7, 65, 2.6, (150, 104, 66), z=13, t=3, prof="round")
    for y, c in ((96, c1), (138, c2)):
        s.box(x + 2, y + 8, 60, 5, (120, 80, 52), z=9, t=6, tex="wood", gloss=.4); s.box(x + 3, y + 1, 58, 8, (212, 204, 186), r=2, z=8, t=6, bev=3, tex="cloth", gloss=.05)
        s.box(x + 5, y - 4, 15, 7, (232, 228, 216), r=3, z=10, t=5, bev=3.4, tex="cloth", gloss=.05)
        q = [(x + 20, y - 1), (x + 34, y - 3.4), (x + 48, y - 1.6), (x + 61, y - 2), (x + 62, y + 8), (x + 56, y + (20 if mess else 9)), (x + 44, y + (15 if mess else 9)), (x + 22, y + 8)]; s.poly(q, c, z=13, t=4, bev=3, tex="cloth", gloss=.06)
        for i in range(3): s.groove((x + 26 + i * 11, y - 1), (x + 28 + i * 11, y + 8), .5, .7, .75)
    for i in range(6): s.box(x + 52, 78 + i * 15, 9, 1.6, (150, 104, 66), z=17, t=2, tex="wood")
def r104(S):
    s = Scene(320, 176, S, 4); shell(s, (150, 168, 172), (104, 116, 120), "tile"); clad(s, "med", 104, 1); s.text("104", 14, 52, 30, (24, 92, 104)); s.box(14, 58, 70, 2.6, (20, 170, 190), z=.4, t=.5, emit=.25)
    # cabinet of bottles
    s.box(252, 24, 58, 62, (178, 188, 190), z=2, t=8, r=1); s.box(255, 27, 52, 56, (30, 40, 46), rel=True, t=-6, bev=.8)
    for y in (44, 62, 80):
        s.box(255, y, 52, 1.8, (170, 180, 184), z=5, t=4, tex="metal", gloss=.7); x = 257
        while x < 302:
            a, b = s.r.uniform(2.6, 5), s.r.uniform(6, 13); c = [(180, 60, 40), (40, 130, 150), (210, 160, 60), (216, 220, 214), (70, 130, 80)][int(s.r.integers(5))]
            if s.r.random() < .78: s.box(x, y - b, a, b, c, r=.8, z=5, t=2.4, prof="round", gloss=.9); s.box(x + a * .25, y - b - 1.6, a * .5, 1.8, (230, 232, 230), z=5, t=1.6); s.box(x + .3, y - b * .6, a - .6, b * .3, (226, 226, 216), rel=True, t=.1)
            x += a + s.r.uniform(.6, 2.6)
    s.poly([(262, 30), (268, 30), (278, 82), (272, 82)], (150, 170, 176), rel=True, t=.05, gloss=1)
    # scanner arch and bed
    s.ring(176, 118, 40, 10, (206, 214, 216), 180, 360, z=4, t=7, bev=3, gloss=.6); s.ring(176, 118, 40, 1.4, (60, 230, 240), 184, 356, z=11, t=.4, emit=2.6)
    for x in (131, 211): s.box(x, 114, 10, 50, (190, 198, 202), r=1, z=5, t=7, bev=2.4); s.groove((x, 134), (x + 10, 134), .5)
    s.bolts([(176 + 40 * math.cos(math.radians(a)), 118 + 40 * math.sin(math.radians(a)) - 3.4 * 0) for a in (200, 226, 314, 340)], 1.1)
    s.box(168, 136, 16, 30, (110, 118, 128), z=10, t=5, prof="round", tex="metal", gloss=.6); s.box(158, 163, 36, 5, (90, 98, 108), r=1, z=11, t=4)
    s.box(136, 127, 80, 9, (196, 204, 208), r=2, z=12, t=5, bev=2); s.box(138, 121, 76, 7.4, (60, 128, 136), r=3, z=13, t=5, bev=3, tex="cloth", gloss=.15); s.box(140, 116, 17, 7, (224, 226, 220), r=3, z=15, t=4, bev=3, tex="cloth"); 
    for x in (168, 190): s.box(x, 120.4, 3.4, 9.4, (110, 60, 36), z=18, t=1, tex="cloth")
    # IV stand
    s.tube([(226, 168), (226, 74), (234, 74)], 1.2, (190, 196, 204), z=13); s.box(231, 76, 7, 12, (150, 200, 210), r=2, z=13, t=3, prof="round", gloss=1); s.cable(234, 88, 208, 124, 14, .6, (170, 210, 220), z=18)
    # med robot in its dock
    s.box(262, 94, 46, 72, (74, 82, 92), r=2, z=4, t=9, bev=2.4, tex="metal"); s.box(266, 98, 38, 64, (36, 42, 50), rel=True, t=-4, bev=1); s.box(268, 96, 34, 1.6, (255, 150, 40), rel=True, t=.6, emit=1.6)
    s.box(274, 126, 22, 30, (212, 216, 214), r=6, z=11, t=9, bev=8, gloss=.6); s.disc(285, 114, 11.5, (218, 222, 220), z=11, t=11, prof="round", gloss=.7); s.disc(282, 114, 6, (18, 24, 30), z=21, t=1.4, prof="round", gloss=1); s.disc(281, 114, 2.6, (255, 170, 60), z=22.4, t=.6, emit=3)
    s.poly([(276, 105.4), (289, 104), (289, 107), (277, 109.4)], (150, 158, 160), z=21, t=1.6)                                   # one heavy eyelid: unimpressed
    s.tube([(275, 131), (266, 140), (270, 150)], 3.4, (120, 128, 138), z=15); s.tube([(295, 131), (302, 142), (297, 151)], 3.4, (120, 128, 138), z=15); s.box(281, 134, 8, 8, (190, 40, 34), rel=True, t=.4); s.box(284, 135.4, 2, 5.2, WH, rel=True, t=.1); s.box(282.4, 137, 5.2, 2, WH, rel=True, t=.1)
    s.box(276, 157, 18, 8, (60, 66, 74), r=2, z=12, t=7, prof="round")
    screen(s, 94, 84, 30, 24, (60, 240, 200)); s.tube([(109, 84), (109, 70), (98, 70)], 1.6, ST, z=4); s.cable(60, 10, 96, 90, 22, 1.2); 
    # trolley
    s.box(20, 126, 44, 3, (190, 198, 202), z=12, t=3, tex="metal", gloss=.8); s.box(20, 148, 44, 3, (170, 178, 182), z=12, t=3, tex="metal", gloss=.8)
    for x in (22, 60): s.tube([(x, 128), (x, 166)], 1.4, (180, 186, 194), z=12); s.disc(x, 168, 2.4, (30, 30, 34), z=13, t=2, prof="round")
    s.box(26, 119, 14, 7, (190, 196, 200), r=1, z=14, t=4, tex="metal", gloss=.9); s.box(46, 121, 12, 5, (214, 60, 44), r=1, z=14, t=4); s.box(28, 141, 22, 7, (222, 224, 216), r=2, z=14, t=4, tex="cloth")
    # lamps: one works, one hangs dead
    s.box(156, 10, 42, 5, (170, 178, 182), r=1, z=8, t=5); s.box(158, 14, 38, 2, (235, 250, 255), z=11, t=1, emit=4)
    s.poly([(62, 12), (98, 24), (96, 30), (60, 18)], (130, 138, 142), z=9, t=4); s.cable(66, 8, 70, 16, 4, .9); s.poly([(63, 17.6), (96, 28.6), (95, 30.6), (62, 19.6)], (90, 96, 100), z=12, t=1, gloss=.9)
    s.stain(10, 140, 60, 50, amt=.6); s.stain(320, 10, 90, 40, amt=.6); s.stain(150, 30, 26, 60, (.16, .09, .05), .5); s.stain(118, 166, 22, 6, (.2, .02, .02), .8)
    rubble(s, 34, 14, 170, [(170, 184, 188), (120, 130, 134), (62, 58, 56)])
    s.lamp(177, 18, 46, (225, 242, 255), 3.6, 210); s.lamp(177, 112, 34, (60, 220, 235), .9, 70); s.lamp(281, 116, 40, (255, 160, 60), .9, 52); s.lamp(109, 96, 30, (60, 240, 200), .6, 44); s.lamp(30, 60, 60, (90, 120, 170), .5, 200)
    s.cone(177, 15, 19, .62, 150, (190, 225, 255), .1); return out(s, (.10, .13, .17))
def r518(S):
    PET = []
    s = Scene(320, 176, S, 9); shell(s, (92, 82, 74), (84, 76, 70), "panel"); clad(s, "plant", 518, 5); s.text("518", 14, 62, 30, (240, 226, 200), .7); s.box(14, 68, 70, 2.6, (190, 40, 24), z=.6, t=.5)
    for y, c, w in ((16, (120, 84, 54), 7), (27, (84, 92, 104), 5)): s.tube([(0, y), (w and 126, y)], w, c, z=5, tex="rust"); s.tube([(268, y), (320, y + 3)], w, c, z=5, tex="rust"); [s.box(x, y - w * .7, 6, w * 1.4, ST, z=6, t=w * .6, prof="round", tex="metal") for x in (24, 92, 290)]
    s.tube([(126, 16), (134, 18), (140, 30)], 6, (110, 70, 44), z=5, tex="rust")
    for x in (130, 272): s.box(x, 136, 26, 32, (70, 74, 82), z=6, t=9, bev=3, tex="rust")
    m = s.M(); cv2.rectangle(m, (150 * S, 28 * S), (280 * S, 150 * S), 1, -1); cv2.ellipse(m, (150 * S, 89 * S), (30 * S, 61 * S), 0, 0, 360, 1, -1); cv2.ellipse(m, (280 * S, 89 * S), (30 * S, 61 * S), 0, 0, 360, 1, -1)
    s.put(m, (176, 104, 46), z=5, t=26, prof="round", tex="rust", gloss=.45, wear=1)
    for x in (152, 215, 278): s.box(x - 4, 28, 8, 122, (128, 80, 44), rel=True, t=2, bev=1.6, tex="rust"); s.bolts([(x, y) for y in range(34, 150, 9)], 1.2, (150, 120, 90))
    a = np.linspace(0, 2 * np.pi, 27)[:-1]; rad = np.where(np.arange(26) % 2, s.r.uniform(26, 33, 26), s.r.uniform(40, 56, 26)); pts = [(218 + r * math.cos(t) * 1.15, 88 + r * math.sin(t) * .88) for r, t in zip(rad, a)]
    s.poly([(218 + (x - 218) * 1.1, 88 + (y - 88) * 1.1) for x, y in pts], (96, 58, 36), rel=True, t=1.5, bev=3, tex="rust")
    s.poly(pts, (16, 11, 10), z=2, t=1, bev=2, gloss=0, tex="cloth")
    for r_, z_ in ((22, 4), (13, 5)): s.ring(218, 90, r_, 2.4, (90, 60, 44), z=z_, t=2, prof="round", tex="rust")
    for _ in range(230): x, y = s.r.normal(218, 11), 112 - abs(s.r.normal(0, 13)); s.disc(x, y, s.r.uniform(.3, 1.5), [(255, 90, 20), (255, 160, 40), (200, 40, 14)][int(s.r.integers(3))], z=5, t=.6, emit=s.r.uniform(1, 3.6))
    s.poly([(166, 46), (177, 66), (155, 66)], (232, 180, 40), z=27.6, t=.4, tex="paint", wear=1.4); s.box(165.2, 53, 1.7, 7, (20, 18, 16), rel=True, t=.1); s.box(165.2, 61.4, 1.7, 1.7, (20, 18, 16), rel=True, t=.1)
    for i in range(0, 26, 2):                                      # steel petals peeled outward, painted after the soot
        x, y = pts[i]; p, n = pts[i - 1], pts[(i + 1) % 26]; k = s.r.uniform(.98, 1.3); PET.append(([p, (218 + (x - 218) * k, 88 + (y - 88) * k), n], s.r.uniform(.8, 1.15)))
    for x0, x1, y1, sg in ((100, 128, 74, 6), (150, 172, 40, 18), (262, 296, 62, 14), (300, 306, 96, 3), (40, 96, 36, 14)): s.cable(x0, 8, x1, y1, sg, 1.5, z=26); s.disc(x1, y1, 1, (255, 200, 90), z=27, t=.5, emit=2.5 if y1 > 60 else 0)
    for x, y in [(306, 97), (128, 75)]: 
        for _ in range(16): d = s.r.uniform(1, 13); t = s.r.uniform(.2, 2.9); s.tube([(x + d * math.cos(t), y + d * math.sin(t) + d * d * .05), (x + (d + 2) * math.cos(t), y + (d + 2) * math.sin(t) + (d + 2) ** 2 * .05)], .35, (255, 220, 130), z=28, emit=3)
    s.stain(218, 88, 92, 74, amt=.95); s.stain(218, 14, 120, 34, amt=1); s.stain(200, 172, 150, 18, amt=.8)
    for p, k in PET: s.poly(p, (int(196 * k), int(122 * k), int(66 * k)), z=26, t=9, bev=10, tex='metal', gloss=.9); s.stain(20, 150, 50, 40, amt=.6)
    s.poly([(120, 172), (150, 150), (168, 153), (176, 173)], (120, 74, 42), z=16, t=8, bev=7, tex="rust", gloss=.5); s.poly([(244, 173), (262, 156), (286, 162), (292, 174)], (110, 68, 40), z=16, t=7, bev=6, tex="rust", gloss=.5)
    rubble(s, 80, 100, 312, [(110, 74, 50), (70, 60, 54), (120, 124, 130), (40, 34, 32)], 14)
    s.lamp(218, 96, 46, (255, 120, 40), 4.6, 190); s.lamp(218, 104, 14, (255, 90, 20), 3, 60); s.lamp(306, 97, 40, (255, 210, 130), 1.3, 70); s.lamp(128, 72, 40, (255, 210, 130), 1.1, 66); s.lamp(20, 20, 60, (130, 165, 230), 2.4, 260); s.lamp(300, 6, 70, (130, 160, 220), 1.5, 240)
    s.cone(36, 9, 6, .5, 170, (120, 160, 230), .07); return out(s, (.045, .05, .075))
def r304(S):
    s = Scene(320, 176, S, 6); shell(s, (150, 112, 88), (118, 62, 52), "wood"); clad(s, "home", 304, 3); s.text("304", 14, 52, 30, (70, 40, 30)); s.box(14, 58, 70, 2.6, (200, 60, 200), z=.4, t=.5, emit=.15)
    # porthole
    s.disc(214, 42, 22, (120, 104, 84), z=1, t=5, bev=3, tex="metal", gloss=.7); s.disc(214, 42, 17, (8, 12, 30), z=1, t=.4, bev=.5, gloss=.9); s.bolts([(214 + 19.6 * math.cos(a), 42 + 19.6 * math.sin(a)) for a in np.linspace(0, 6.28, 11)[:-1]], 1.1)
    for _ in range(46): a, d = s.r.uniform(0, 6.28), 16 * math.sqrt(s.r.random()); s.disc(214 + d * math.cos(a), 42 + d * math.sin(a), s.r.choice([.13, .13, .26, .4]), (220, 230, 255), rel=True, t=0, emit=s.r.uniform(.6, 2.6))
    m = s.M(); cv2.circle(m, (222 * S, 54 * S), 13 * S, 1, -1); k = s.M(); cv2.circle(k, (214 * S, 42 * S), int(16.6 * S), 1, -1); s.put(m & k, (196, 130, 84), z=1.4, t=1.5, prof="round", tex="cloth", emit=.35)
    bunk(s, 110, (178, 84, 48), (54, 104, 128), True); bunk(s, 246, (86, 116, 70), (170, 62, 66), False)
    # desk, lamp, drawings, books
    s.box(182, 124, 56, 4, (150, 100, 62), z=12, t=5, tex="wood", gloss=.5); s.box(184, 128, 4, 40, (110, 72, 46), z=12, t=4, tex="wood"); s.box(216, 128, 20, 38, (130, 86, 54), z=11, t=5, tex="wood"); [(s.box(218, 131 + k * 12, 16, 10, (146, 98, 60), z=15, t=1.4, tex="wood"), s.disc(226, 136 + k * 12, 1, (220, 190, 110), rel=True, t=1, prof="round")) for k in range(3)]
    s.tube([(192, 124), (192, 112), (200, 104)], 1.1, (60, 60, 66), z=16); s.disc(192, 123.6, 4, (60, 60, 66), z=16, t=2, prof="round"); s.poly([(197, 106), (204, 100), (211, 108), (203, 114)], (60, 150, 130), z=16, t=5, bev=4, gloss=.7); s.disc(206.6, 111, 2.6, (255, 226, 160), z=19, t=1, prof="round", emit=4)
    for k, (c, a) in enumerate([((170, 50, 44), 12), ((50, 90, 140), 14), ((210, 170, 80), 10), ((70, 120, 80), 13)]): s.box(218 + k * 3.6, 124 - a, 3.3, a, c, z=14, t=3, gloss=.2)
    for x, y, t in ((180, 80, 0), (198, 84, 1), (222, 78, 2)):
        s.box(x, y, 14, 17, (236, 230, 210), z=1.5, t=.5, bev=.4, tex="cloth", gloss=.05); s.box(x + 5, y - 1, 4, 2.4, (200, 190, 120), z=2, t=.4)
        if t == 0: s.disc(x + 7, y + 7, 3.4, (240, 190, 50), rel=True, t=.1); s.box(x + 2, y + 12, 10, 1.4, (70, 150, 70), rel=True, t=.1)
        if t == 1: s.poly([(x + 7, y + 2), (x + 10, y + 7), (x + 10, y + 12), (x + 4, y + 12), (x + 4, y + 7)], (200, 60, 50), rel=True, t=.1); s.poly([(x + 5, y + 12), (x + 9, y + 12), (x + 7, y + 16)], (250, 170, 50), rel=True, t=.1)
        if t == 2: [s.box(x + 3 + i * 4, y + 6 + i % 2 * 2, 1.2, 7, c, rel=True, t=.1) for i, c in enumerate([(60, 80, 160), (200, 70, 110), (80, 140, 80)])]; [s.disc(x + 3.6 + i * 4, y + 5 + i % 2 * 2, 1.4, (226, 176, 140), rel=True, t=.1) for i in range(3)]
    for i in range(13):                                            # bunting
        x = 112 + i * 15.6; y = 17 + 7 * math.sin(i / 12 * math.pi) * (1 if i % 12 else 0); s.poly([(x, y), (x + 10, y + .6), (x + 5, y + 11)], [(206, 60, 48), (230, 180, 60), (50, 150, 160), (90, 150, 80), (190, 80, 150)][i % 5], z=6, t=1.4, bev=1, tex="cloth", gloss=.05)
    s.cable(110, 16, 306, 16, 8, .5, (220, 210, 190), z=7)
    # toys and a suitcase
    for x, y, c in ((40, 162, (200, 60, 50)), (49, 162, (60, 110, 170)), (44.5, 153, (226, 176, 60))): s.box(x, y, 8.4, 8.4, c, r=.8, z=16, t=5, bev=1.4, tex="wood", gloss=.5)
    s.disc(176, 167, 5, (206, 60, 50), z=16, t=5, prof="round", gloss=.9); s.box(171.4, 166, 9.4, 1.8, (236, 226, 200), rel=True, t=.1)
    s.disc(28, 158, 6, (158, 108, 66), z=16, t=5, prof="round", tex="cloth", gloss=.02); s.disc(28, 149, 4.8, (170, 118, 74), z=17, t=4.6, prof="round", tex="cloth", gloss=.02); [s.disc(28 + d, 145, 1.9, (158, 108, 66), z=17, t=2, prof="round", tex="cloth") for d in (-4, 4)]; [s.disc(28 + d, 148.4, .6, (20, 16, 14), rel=True, t=.4, gloss=1) for d in (-1.7, 1.7)]; s.disc(28, 151, 1.7, (214, 176, 130), rel=True, t=.8, prof="round"); [s.disc(28 + d, 164, 2.6, (150, 100, 60), z=18, t=3, prof="round", tex="cloth") for d in (-4.6, 4.6)]
    s.box(206, 156, 1, 1, (0, 0, 0)); s.stain(0, 120, 44, 80, amt=.5); s.stain(310, 0, 60, 60, amt=.6); s.stain(160, 74, 26, 40, (.1, .06, .03), .4)
    rubble(s, 12, 60, 170, [(150, 112, 88), (90, 62, 46)])
    s.lamp(208, 112, 34, (255, 196, 110), 3.6, 150); s.lamp(214, 42, 36, (150, 170, 240), .8, 90); s.lamp(40, 20, 70, (120, 130, 200), .75, 220); s.lamp(300, 30, 60, (255, 170, 110), .5, 150)
    return out(s, (.085, .075, .10))

def crawl(s, x, y, reach):
    """Her on her elbows, facing right. reach 0..1 is where she is in the pull."""
    J, P, SK, HA, o = (214, 112, 46), (56, 70, 100), (226, 172, 136), (74, 40, 30), dict(tex="cloth", gloss=.06); f = reach * 7
    s.tube([(x - 22, y - 2.4), (x - 12, y - 3), (x - 3, y - 4.6)], 4, tuple(int(v * .8) for v in P), z=2, **o); s.tube([(x - 24, y - 1.8), (x - 13, y - 2.4), (x - 2, y - 4)], 4.2, P, z=3, **o); s.box(x - 28, y - 4.6, 5.4, 4.6, (38, 36, 40), r=1.4, z=4, t=3)
    s.tube([(x + 9, y - 8), (x + 13 - f * .4, y - 3), (x + 19 - f, y - 1.6)], 2.6, tuple(int(v * .8) for v in J), z=2, **o); s.disc(x + 20 - f, y - 1.6, 1.4, SK, z=2, t=1.4, prof="round", tex="cloth")
    s.poly([(x - 4, y - 7), (x + 6, y - 11), (x + 12, y - 11), (x + 13, y - 6.4), (x + 6, y - 3), (x - 4, y - 1.6)], J, z=5, t=4, bev=3, **o)
    s.tube([(x + 10, y - 8.4), (x + 11 + f * .5, y - 2.6), (x + 16 + f, y - 1.5)], 2.8, J, z=8, **o); s.disc(x + 17.4 + f, y - 1.5, 1.5, SK, z=8, t=1.5, prof="round", tex="cloth")
    s.disc(x + 16.6, y - 13, 3.6, SK, z=7, t=3, prof="round", gloss=.12, tex="none"); s.poly([(x + 19.6, y - 13.4), (x + 21, y - 12), (x + 19.8, y - 11.6)], SK, z=8, t=1, bev=.5, tex="none"); s.box(x + 18, y - 14, .9, .8, (26, 22, 24), rel=True, t=.1)
    s.poly([(x + 19.4, y - 15.4), (x + 17.6, y - 18), (x + 13.4, y - 17.6), (x + 11.4, y - 14), (x + 11, y - 7.6), (x + 13, y - 6.6), (x + 14.8, y - 11), (x + 16.4, y - 14)], HA, z=9, t=2.2, bev=1.6, tex="cloth", gloss=.3)
