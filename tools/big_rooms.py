"""The big hand-set rooms: mess hall 407, captain's quarters 011, captain's mess 013, and the five-floor science deck 012."""
import math, numpy as np, cv2
import scenes
from scenes import shell, screen, rubble, out, ST, DK, WH
from dress import dress
from light import Scene

WOOD, OAK, BRASS, LEAF = (118, 74, 46), (150, 100, 62), (206, 164, 78), [(58, 140, 58), (88, 170, 70), (44, 104, 48)]

def start(w, h, S, seed, wall, floor, kind, fin, n, deck, number, spin=None, dense=1.0):
    s = Scene(w, h, S, seed); shell(s, wall, floor, kind); dress(s, fin, n, deck, spin, number, dense); s.a[:] = False; return s
def label(s, t, x, y, ink, stripe, size=30): s.text(t, x, y, size, ink); s.box(x, y + size * .2, size * 2.4, 2.6, stripe, z=.6, t=.5, emit=.2)
def sheen(s, pts, amt=.16, col=(.75, .88, .95)): m = s.M(); cv2.fillPoly(m, [s.P(*pts)], 1); k = m > 0; s.alb[k] = s.alb[k] * (1 - amt) + np.array(col, np.float32) * amt; s.e[k] += np.array(col, np.float32) * amt * .12
def strip(s, x, w, y=10, col=(255, 214, 160), power=2.6, rad=230): s.box(x - w / 2 - 2, y, w + 4, 4, (150, 154, 158), r=1, z=8, t=5, tex="metal"); s.box(x - w / 2, y + 3, w, 1.8, col, z=11, t=1, emit=3.6); s.lamp(x, y + 7, 40, col, power, rad); s.cone(x, y + 4, w / 2, .55, 150, col, .05)
def pendant(s, x, y, top=9, col=(255, 206, 130), k=1.0, power=2.6, rad=150):
    s.tube([(x, top), (x, y - 8 * k)], .9, (30, 30, 34), z=20); s.poly([(x - 13 * k, y), (x + 13 * k, y), (x + 5 * k, y - 11 * k), (x - 5 * k, y - 11 * k)], (150, 60, 44), z=20, t=6, bev=4, gloss=.7); s.box(x - 9 * k, y - .6, 18 * k, 2, col, z=24, t=1, emit=3.6); s.lamp(x, y + 5, 34, col, power, rad); s.cone(x, y, 9 * k, .7, 90, col, .07)
def stars(s, x0, y0, x1, y1, n, z):
    for _ in range(n): s.disc(s.r.uniform(x0, x1), s.r.uniform(y0, y1), s.r.choice([.13, .13, .26, .4]), (220, 230, 255), z=z, t=0, emit=s.r.uniform(.6, 2.6))
def root(s, x, y, a, w, n, z, bounds, kids=.16, leaf=0.0, down=.06, col=(116, 80, 48)):
    """One root and its side roots. a = heading, 90 degrees is straight down. Roots never climb."""
    q = [(x, y)]; x0, y0, x1, y1 = bounds; more = []; lv = []
    for i in range(n):
        a += s.r.uniform(-.34, .34) + (math.pi / 2 - a) * down; a = min(max(a, .04), math.pi - .04); x += 5 * math.cos(a); y += 5 * math.sin(a)
        if not (x0 < x < x1 and y0 < y < y1): break
        q.append((x, y))
        if w > 1 and s.r.random() < kids: more.append((x, y, a + s.r.choice([-1, 1]) * s.r.uniform(.5, 1.1), w * .6, int((n - i) * .8)))
        if s.r.random() < leaf: lv.append((x, y, s.r.uniform(0, 6.28)))
    if len(q) < 2: return
    for x_, y_, a_, w_, n_ in more: root(s, x_, y_, a_, w_, n_, z - .6, bounds, kids * .7, leaf, down, col)
    third = max(1, len(q) // 3); c = tuple(int(v * s.r.uniform(.85, 1.15)) for v in col)
    for i, f in ((0, 1), (third, .76), (third * 2, .5)): s.tube(q[i:i + third + 2], max(.6, w * f), c, z=z, tex="wood", gloss=.2) if len(q[i:i + third + 2]) > 1 else None
    for x_, y_, t in lv: r = s.r.uniform(1.6, 3.6); s.poly([(x_, y_), (x_ + r * math.cos(t - .5), y_ + r * math.sin(t - .5)), (x_ + r * 1.9 * math.cos(t), y_ + r * 1.9 * math.sin(t)), (x_ + r * math.cos(t + .5), y_ + r * math.sin(t + .5))], LEAF[int(s.r.integers(3))], z=z + 3, t=1.2, bev=.8, tex="cloth", gloss=.3)
def plate(s, x, y, z=26): s.box(x - 5, y - 1.4, 10, 1.6, (232, 228, 216), r=.6, z=z, t=2, gloss=.8)
def mug(s, x, y, c, z=26): s.box(x - 1.8, y - 5, 3.6, 5, c, r=.6, z=z, t=2.4, prof="round", gloss=.8); s.ring(x + 2.4, y - 2.6, 1.3, .6, c, z=z, t=1)
def glass(s, x, y, z=26, c=(150, 40, 50)): s.tube([(x, y), (x, y - 4)], .6, (210, 224, 230), z=z); s.box(x - 1.6, y - 8, 3.2, 4.4, (196, 214, 222), r=1.2, z=z, t=1.6, prof="round", gloss=1); s.box(x - 1.2, y - 6, 2.4, 2, c, z=z + 1, t=.6, gloss=1)
def chair(s, x, y, face, c=(140, 52, 48), z=16): s.box(x - 7, y - 19, 14, 3.6, c, r=1, z=z, t=4, tex="cloth", gloss=.1); [s.box(x + k, y - 16, 2, 16, WOOD, z=z - 1, t=2.4, prof="round", tex="wood") for k in (-6, 4)]; b = -8 if face > 0 else 5.6; s.box(x + b, y - 42, 2.6, 26, WOOD, r=1, z=z, t=3.4, prof="round", tex="wood", gloss=.5); s.box(x + b + (.6 if face > 0 else -.6), y - 39, 2.6, 15, c, r=1, z=z + 2, t=2, tex="cloth")
def frame(s, x, y, w, h, c=BRASS, b=5, z=3): 
    for a in ((x - b, y - b, w + 2 * b, b), (x - b, y + h, w + 2 * b, b), (x - b, y, b, h), (x + w, y, b, h)): s.box(*a, c, z=z, t=4, bev=2, tex="metal" if c is BRASS else "wood", gloss=.7)

# ---------------------------------------------------------------------------- 407
def r407(S):
    w, h = 656, 216; F = h - 8; s = start(w, h, S, 47, (150, 112, 88), (110, 58, 48), "wood", "home", 407, 4, (548, 18, 640, 66), scenes.SPIN.get(407), .8)
    x0, y0, x1, y1 = 22, 20, 530, 138; bays = 6; bw = (x1 - x0) / bays; r = s.r
    # behind the glass: wet earth, the taproot straight under the trunk, and the basin it drinks from
    s.box(x0, y0, x1 - x0, y1 - y0, (44, 34, 28), z=-9, t=.2, tex="rust", gloss=.1)
    for _ in range(170): s.disc(r.uniform(x0 + 3, x1 - 3), r.uniform(y0 + 3, y1 - 4), r.uniform(1, 5), [(66, 50, 38), (54, 42, 32), (84, 70, 56), (40, 50, 34)][int(r.integers(4))], z=-9, t=2, prof="round", gloss=.12, tex="cloth")
    box = (x0 + 2, y0 - 6, x1 - 2, y1 - 6)
    for k in range(9): root(s, r.uniform(x0 + 200, x1 - 10), y0 - 2, math.pi / 2 + r.uniform(-.5, .5), r.uniform(1.4, 3), 24, -8.4, box, .1, .03, col=(92, 66, 44))
    for x, a, th in ((150, 2.75, 7), (188, .30, 8), (158, 2.3, 10), (180, .8, 11), (164, 1.95, 9), (176, 1.15, 9), (168, 1.57, 19)): root(s, x, y0 - 4, a, th, 74, -5, box, .10, .06, .022, (142, 98, 58))
    for x, a, th in ((330, 1.9, 6), (400, 1.3, 7), (470, 1.7, 5), (60, 1.4, 5)): root(s, x, y0 - 4, a, th, 40, -5.5, box, .15, .10, .03)
    wy = 119; s.box(x0, wy, x1 - x0, y1 - wy, (34, 84, 128), z=-3, t=.4, gloss=1, tex="cloth", emit=.22); s.box(x0, wy, x1 - x0, .9, (170, 226, 240), z=-2.4, t=.3, emit=.7)
    for _ in range(46): x = r.uniform(x0 + 4, x1 - 24); s.box(x, r.uniform(wy + 3, y1 - 2), r.uniform(5, 22), .5, (120, 190, 214), z=-2.6, t=.1, emit=.5)
    for x in np.linspace(x0 + 34, x1 - 34, 7): s.box(x - 9, y1 - 4, 18, 2, (190, 255, 170), z=-2, t=.6, emit=1.8); s.lamp(x, y1 - 8, 12, (170, 255, 150), 1.7, 96)
    s.lamp(170, 34, 16, (255, 214, 140), 2.2, 130); s.lamp(410, 34, 16, (255, 214, 140), 1.6, 120)
    pts = [(x, y0 + 15 + 11 * math.sin(x / 21) + 5 * math.sin(x / 8.3)) for x in range(x0 + 8, x1 - 6, 4)]; s.tube(pts, .6, (30, 30, 26), z=2)          # the crew strung lights through the roots
    for i, (x, y) in enumerate(pts[::4]):
        if r.random() < .82: s.disc(x, y + 2, 1.5, [(255, 206, 110), (255, 150, 80), (255, 236, 180)][i % 3], z=3, t=1, prof="round", emit=3.4); i % 3 == 0 and s.lamp(x, y + 2, 9, (255, 196, 110), .7, 34)
    # the glass itself, one broken pane, and a proper picture frame around it all
    for k in range(bays):
        a = x0 + k * bw
        if k != 4: sheen(s, [(a + 12, y0), (a + 30, y0), (a + 8, y1), (a - 6 if k else a, y1)], .13); sheen(s, [(a + 38, y0), (a + 43, y0), (a + 22, y1), (a + 17, y1)], .10)
    a = x0 + 4 * bw; cx, cy = a + 46, 84
    for t in np.linspace(0, 6.28, 14)[:-1]: q = t + r.uniform(-.2, .2); L = r.uniform(24, 58); s.tube([(cx + 11 * math.cos(q), cy + 11 * math.sin(q)), (min(a + bw - 3, max(a + 3, cx + L * math.cos(q))), min(y1 - 2, max(y0 + 2, cy + L * math.sin(q))))], .35, (206, 226, 232), z=2.2, t=.2, emit=.35)
    for t in np.linspace(0, 6.28, 11)[:-1]: s.poly([(cx + 10 * math.cos(t), cy + 10 * math.sin(t)), (cx + 19 * math.cos(t + .3), cy + 19 * math.sin(t + .3)), (cx + 19 * math.cos(t - .12), cy + 19 * math.sin(t - .12))], (176, 204, 212), z=2, t=.6, bev=.4, gloss=1)
    for k in range(1, bays): s.box(x0 + k * bw - 3, y0, 6, y1 - y0, WOOD, z=3, t=5, bev=2.4, tex="wood", gloss=.5); s.bolts([(x0 + k * bw, y0 + 6), (x0 + k * bw, y1 - 6)], 1.1, BRASS)
    frame(s, x0, y0, x1 - x0, y1 - y0, OAK, 8); frame(s, x0 - 1.5, y0 - 1.5, x1 - x0 + 3, y1 - y0 + 3, BRASS, 1.6, 7.2)
    for k in range(bays): a = x0 + (k + .5) * bw; s.box(a - 13, y1 + 1.4, 26, 5.4, BRASS, r=.6, z=7, t=1, bev=.5, tex="metal", gloss=.9); s.groove((a - 9, y1 + 3.2), (a + 9, y1 + 3.2), .4, .3); s.groove((a - 6, y1 + 5), (a + 5, y1 + 5), .4, .3)
    # number, serving hatch, menu
    label(s, "407", 552, 52, (56, 34, 26), (220, 50, 230)); s.box(552, 74, 84, 46, (38, 34, 32), z=2, t=-3, bev=1); frame(s, 552, 74, 84, 46, OAK, 4); s.box(556, 78, 34, 22, (28, 40, 36), z=1, t=1); [s.box(559, 81 + j * 4, r.uniform(12, 26), .9, (214, 220, 206), z=2.2, t=.1) for j in range(4)]
    for x in (600, 612, 624): s.tube([(x, 74), (x, 84)], .8, ST, z=4); s.disc(x, 90, 5, (120, 74, 50), z=4, t=3, tex="metal", gloss=.8)
    s.box(546, 122, 96, 5, (170, 178, 186), z=10, t=7, tex="metal", gloss=.8); s.box(550, 127, 88, F - 127, (128, 92, 68), z=8, t=5, bev=2, tex="wood", gloss=.4); [s.box(554 + k * 21, 134, 18, F - 142, (146, 106, 76), z=13, t=1.6, bev=1.4, tex="wood") for k in range(4)]
    for x, c in ((560, (190, 196, 200)), (580, (190, 196, 200)), (602, (176, 60, 44))): s.box(x, 112, 15, 10, c, r=2, z=14, t=5, prof="round", tex="metal", gloss=.9); s.box(x + 5, 110, 5, 2.4, DK, z=17, t=2)
    [plate(s, 626, 122 - k * 1.7, 16) for k in range(6)]
    # tables: people left in a hurry, a long time ago
    for t, x in enumerate((36, 176, 390)):
        L = 122; y = 172
        s.box(x + 6, 190, L - 12, 4, (96, 60, 40), z=12, t=6, tex="wood", gloss=.4); [s.box(q, 193, 4, F - 192, DK, z=11, t=4, tex="metal") for q in (x + 16, x + L - 20)]
        for q in (x + 26, x + L - 34): s.box(q, y + 5, 8, F - y - 4, (70, 76, 86), z=18, t=5, prof="round", tex="metal", gloss=.6); s.box(q - 8, F - 3, 24, 4, (70, 76, 86), r=1, z=18, t=4, tex="metal")
        s.box(x, y, L, 6.4, OAK, r=1, z=20, t=8, bev=2.4, tex="wood", gloss=.6)
        for k in range(5):
            q = x + 13 + k * 24
            if r.random() < .8: plate(s, q, y)
            if r.random() < .75: mug(s, q + 9, y, [(60, 110, 150), (190, 70, 50), (226, 222, 208), (90, 130, 80)][int(r.integers(4))])
        pendant(s, x + L / 2, 142 if t != 1 else 145, 9, power=2.5, rad=140)
    s.box(228, 168.6, 9, 3.4, (226, 222, 208), z=27, t=2, prof="round", gloss=.8); s.stain(246, 175, 10, 3, (.16, .08, .04), .7)               # a tipped mug
    for k, (cx_, c) in enumerate(((86, (200, 50, 44)), (92, (236, 230, 216)), (97, (40, 44, 52)))): s.poly([(cx_, 171), (cx_ + 5, 170), (cx_ + 6, 171.6), (cx_ + 1, 172)], c, z=28, t=.6, bev=.3)
    # the roots that did not stay decor: out through the broken pane, over the last table, across the floor
    keep = (4, 24, w - 4, F + 2); cx, cy = x0 + 4 * bw + 46, 86
    for a_, th, n in ((1.9, 6.5, 44), (1.2, 5.5, 40), (2.5, 4.4, 34), (.7, 4.2, 40), (1.6, 3.4, 30), (.3, 3, 20), (2.9, 2.8, 18)): root(s, cx + r.uniform(-7, 7), cy + r.uniform(-6, 6), a_, th, n, 27, keep, .13, .30, .05)
    for x in (418, 470, 494): root(s, x, F - 6, r.choice([.1, 3.0]), 3, 34, 27, (300, 160, w - 6, F + 1), .1, .4, .0)
    s.lamp(452, 128, 70, (255, 206, 140), 3.0, 170); s.lamp(500, 70, 60, (190, 240, 200), 1.3, 150)
    rubble(s, 26, 384, 470, [(186, 208, 214), (150, 176, 186), (92, 66, 46)], 28)
    for x in (470,): s.box(x, F - 6, 50, 5, (96, 60, 40), z=24, t=5, tex="wood"); [s.box(q, F - 18, 3.6, 13, DK, z=23, t=3, tex="metal") for q in (x + 8, x + 38)]                       # bench on its back
    top = int((h - 9) * S); n = s.H - top; s.alb[top:] = s.alb[top:] * .4 + np.array((.05, .12, .18), np.float32); s.z[top:] = np.maximum(s.z[top:], 12) * .3 + 20 + s.n2[top:]; s.g[top:] = 1                           # the basin overflows: a skin of water
    s.lamp(596, 60, 40, (255, 210, 150), 2.0, 120); strip(s, 596, 40, col=(255, 210, 150), power=1.6, rad=150); s.stain(0, 200, 60, 50, amt=.5); s.stain(w, 0, 80, 40, amt=.5); s.stain(cx, 160, 40, 30, (.05, .08, .08), .5)
    return out(s, (.085, .08, .095))

# ---------------------------------------------------------------------------- 011
def ship_model(s, x, y, k, c, z):
    """The Asclepius herself, in brass, from the outline of the drawing."""
    q = [(0, 20), (2, 14), (30, 14), (62, 12), (84, 10), (84, 4), (76, 2), (76, 0), (100, 0), (101, 4), (91, 5), (92, 10), (102, 10), (108, 7), (116, 10), (134, 10), (142, 14), (144, 18), (134, 24), (126, 32), (122, 24), (98, 24), (96, 34), (92, 42), (88, 34), (84, 26), (40, 25), (34, 34), (30, 25), (16, 23), (13, 29), (10, 23)]
    s.poly([(x + a * k, y + b * k) for a, b in q], c, z=z, t=4, bev=2, tex="metal", gloss=.95)
def window(s, x, y, w, h, n, arch=False):
    s.box(x, y, w, h, (6, 9, 22), z=-4, t=.2, gloss=.9); stars(s, x + 2, y + 2, x + w - 2, y + h - 2, n, -3.6)
    m = s.M(); cv2.circle(m, (int((x + w * .72) * s.S), int((y + h * 1.25) * s.S)), int(h * .8 * s.S), 1, -1); k = s.M(); cv2.rectangle(k, (int(x * s.S), int(y * s.S)), (int((x + w) * s.S) - 1, int((y + h) * s.S) - 1), 1, -1); s.put(m & k, (90, 120, 150), z=-3.6, t=2.6, prof="round", tex="cloth", emit=.45, gloss=.05)
    sheen(s, [(x + w * .12, y), (x + w * .2, y), (x + w * .1, y + h), (x + w * .02, y + h)], .08); s.lamp(x + w * .6, y + h * .6, 22, (150, 184, 240), .9, w * .9)
def r011(S):
    w, h = 384, 176; F = h - 8; s = start(w, h, S, 11, (128, 74, 64), (70, 50, 62), "wood", "home", 11, 0, (8, 18, 98, 66), scenes.SPIN.get(11), .5); r = s.r
    label(s, "011", 14, 52, (240, 214, 170), (220, 50, 230))
    window(s, 236, 22, 116, 50, 90); [s.box(236 + k * 38.7 - 1.5, 22, 3, 50, BRASS, z=3, t=3, tex="metal", gloss=.8) for k in (1, 2)]; frame(s, 236, 22, 116, 50, BRASS, 4)
    for x in (222, 354): s.poly([(x, 16), (x + 14, 16), (x + 12, 60), (x + 14, 96), (x, 96), (x + 2, 60)], (120, 34, 44), z=8, t=4, bev=3, tex="cloth", gloss=.05); [s.groove((x + k, 18), (x + k, 94), .5, 1.4) for k in (4, 8, 11)]
    # the big bed, made
    s.box(256, 96, 8, F - 96, WOOD, r=1, z=12, t=6, tex="wood", gloss=.6); s.box(262, 104, 3, 40, OAK, z=12, t=5, tex="wood"); s.box(258, 144, 104, 14, (92, 56, 38), z=12, t=8, tex="wood", gloss=.5); [s.box(x, 156, 6, F - 156, WOOD, z=11, t=5, tex="wood") for x in (262, 352)]
    s.box(264, 130, 96, 15, (214, 206, 190), r=4, z=14, t=7, bev=4, tex="cloth", gloss=.05); s.box(268, 121, 24, 11, (236, 232, 220), r=4, z=16, t=6, bev=5, tex="cloth", gloss=.05); s.poly([(292, 126), (362, 124), (364, 150), (290, 149)], (44, 60, 104), z=18, t=5, bev=4, tex="cloth", gloss=.06); s.box(296, 128, 66, 3, BRASS, z=22, t=.6, tex="cloth"); [s.groove((306 + i * 14, 127), (308 + i * 14, 148), .5, .8, .75) for i in range(4)]
    # desk with a lamp, a letter, and the ship in a glass case above it
    s.box(116, 122, 92, 5, OAK, z=14, t=7, bev=2, tex="wood", gloss=.8); [s.box(x, 127, 26, F - 127, WOOD, z=12, t=6, tex="wood", gloss=.6) for x in (118, 180)]; [(s.box(x + 3, 130 + j * 12, 20, 10, (136, 88, 54), z=18, t=1.6, tex="wood"), s.disc(x + 13, 135 + j * 12, 1.1, BRASS, z=20, t=1, prof="round")) for x in (118, 180) for j in range(3)]
    s.box(130, 111, 5, 11, BRASS, z=18, t=4, prof="round", tex="metal", gloss=.9); s.poly([(121, 111), (144, 111), (139, 102), (126, 102)], (40, 110, 76), z=19, t=5, bev=4, gloss=.9); s.box(124, 111, 17, 1.4, (255, 220, 150), z=22, t=1, emit=3.4); s.lamp(132, 116, 30, (255, 206, 130), 3.2, 130)
    s.poly([(152, 120), (168, 119), (170, 122), (153, 122.4)], (236, 230, 210), z=22, t=.5, bev=.3); s.tube([(172, 119), (180, 121)], .8, BRASS, z=22); s.box(186, 112, 6, 10, (170, 104, 50), r=1.4, z=18, t=3, prof="round", gloss=1); s.box(187.6, 108, 2.8, 4, (214, 224, 230), z=18, t=2, prof="round", gloss=1); s.box(195, 117, 4, 5, (210, 224, 230), z=18, t=2, prof="round", gloss=1)
    s.box(114, 24, 96, 48, (34, 28, 34), z=1, t=1, tex="cloth"); ship_model(s, 119, 34, .6, BRASS, 4); frame(s, 114, 24, 96, 48, OAK, 4); sheen(s, [(126, 24), (138, 24), (126, 72), (114, 72)], .12); s.lamp(162, 26, 14, (255, 220, 160), 1.3, 60)
    s.box(148, 77, 28, 5, BRASS, r=.6, z=2, t=1, tex="metal", gloss=.9)
    # chair pushed back, the good safe, the books
    s.tube([(152, F), (152, 148)], 3, DK, z=22); s.box(140, 144, 24, 5, (104, 40, 38), r=2, z=24, t=5, bev=3, tex="cloth"); s.box(160, 114, 6, 32, (104, 40, 38), r=3, z=24, t=5, bev=3, tex="cloth"); [s.disc(152 + k, F - 1, 2, (30, 30, 34), z=23, t=2, prof="round") for k in (-9, 9)]; s.tube([(143, F - 3), (161, F - 3)], 2, DK, z=23)
    s.box(20, 118, 44, F - 118, (58, 64, 72), r=2, z=8, t=9, bev=2, tex="metal", gloss=.6); s.box(25, 123, 34, F - 129, (84, 92, 104), r=1, z=17, t=2, tex="metal", gloss=.7); s.disc(42, 142, 7, BRASS, z=19, t=3, tex="metal", gloss=.9); s.disc(42, 142, 3, DK, z=22, t=1); s.tube([(52, 134), (52, 152)], 2, BRASS, z=19)
    s.box(18, 80, 74, 4, WOOD, z=4, t=9, tex="wood", gloss=.6); x = 21
    while x < 86: a, b = r.uniform(2.6, 5), r.uniform(9, 13); s.box(x, 80 - b, a, b, [(110, 34, 38), (40, 60, 90), (60, 84, 58), (150, 116, 60), (60, 50, 50)][int(r.integers(5))], z=6, t=4, gloss=.3); s.box(x + .6, 80 - b * .7, a - 1.2, .8, BRASS, z=10, t=.2); x += a + (.4 if r.random() < .85 else 5)
    s.box(100, F - 1, 150, 4, (112, 40, 46), r=1, z=14, t=.6, tex="cloth"); s.box(104, F, 142, 1, BRASS, z=15, t=.2, tex="cloth")
    strip(s, 62, 34, power=1.9); strip(s, 218, 26, power=1.6); s.stain(384, 176, 60, 50, amt=.5); s.stain(0, 176, 50, 40, amt=.5); s.stain(212, 10, 30, 60, (.1, .06, .03), .4)
    return out(s, (.085, .075, .10))

# ---------------------------------------------------------------------------- 013
def r013(S):
    w, h = 440, 176; F = h - 8; s = start(w, h, S, 13, (74, 92, 84), (84, 52, 44), "wood", "home", 13, 0, (8, 18, 98, 66), scenes.SPIN.get(13), .5); r = s.r
    label(s, "013", 14, 52, (236, 214, 170), (220, 50, 230))
    window(s, 134, 22, 196, 54, 150); [s.box(134 + k * 49 - 1.5, 22, 3, 54, BRASS, z=3, t=3, tex="metal", gloss=.8) for k in (1, 2, 3)]; frame(s, 134, 22, 196, 54, BRASS, 4)
    # portrait: the tree when it was small
    s.box(352, 22, 52, 48, (52, 66, 70), z=1.4, t=.4, tex="cloth"); s.box(352, 58, 52, 12, (80, 64, 40), z=1.8, t=.3, tex="cloth"); s.tube([(378, 60), (377, 46)], 2.4, (110, 76, 46), z=2.4); [s.disc(378 + a, 40 + b, c, LEAF[i % 3], z=2.4, t=1.4, prof="round", tex="cloth") for i, (a, b, c) in enumerate(((0, 0, 8), (-7, 3, 6), (7, 2, 6), (2, -6, 6)))]; frame(s, 352, 22, 52, 48, BRASS, 5); s.lamp(378, 16, 16, (255, 220, 160), 1.3, 56)
    # sideboard, silver, wine
    s.box(346, 116, 80, 5, OAK, z=12, t=7, bev=2, tex="wood", gloss=.8); s.box(348, 121, 76, F - 121, WOOD, z=10, t=7, tex="wood", gloss=.6); [(s.box(351 + k * 24.5, 125, 22, F - 131, (138, 90, 56), z=17, t=1.6, tex="wood"), s.disc(371 + k * 24.5, 142, 1.1, BRASS, z=19, t=1, prof="round")) for k in range(3)]
    s.box(354, 106, 22, 10, (206, 212, 218), r=5, z=16, t=6, prof="round", tex="metal", gloss=1); s.disc(365, 104.6, 1.8, (206, 212, 218), z=18, t=2, prof="round", tex="metal", gloss=1); [s.box(384 + k * 8, 103 - k % 2 * 2, 4.6, 13 + k % 2 * 2, c, r=1, z=16, t=3, prof="round", gloss=1) for k, c in enumerate(((60, 90, 54), (110, 40, 40), (60, 90, 54), (150, 110, 50)))]
    # the table, laid for seven
    x, L, y = 120, 200, 130
    s.poly([(x - 2, y), (x + L + 2, y), (x + L + 4, y + 22), (x + L - 14, y + 17), (x + L * .5, y + 21), (x + 18, y + 17), (x - 4, y + 22)], (222, 216, 202), z=20, t=4, bev=3, tex="cloth", gloss=.06); [s.groove((x + 8 + k * 17, y + 4), (x + 6 + k * 17, y + 17), .5, 1, .8) for k in range(12)]; s.box(x - 2, y - 3, L + 4, 4.4, (236, 230, 216), r=1, z=22, t=5, tex="cloth", gloss=.08)
    for q in (x + 34, x + L - 42): s.box(q, y + 14, 8, F - y - 14, WOOD, r=1, z=16, t=6, prof="round", tex="wood"); s.box(q - 10, F - 4, 28, 5, WOOD, r=1, z=16, t=5, tex="wood")
    for k in range(7): q = x + 13 + k * 29; plate(s, q, y - 3, 28); glass(s, q + 10, y - 3, 28); k != 3 and s.disc(q, y - 5.4, 2.4, [(120, 78, 46), (96, 104, 52), (90, 50, 40)][k % 3], z=30, t=1.4, prof="round", tex="cloth")
    for q in (x + 58, x + 142): s.tube([(q, y - 3), (q, y - 15)], 1.4, BRASS, z=26); s.tube([(q - 6, y - 11), (q, y - 9), (q + 6, y - 11)], 1, BRASS, z=26); [s.box(q + d - .8, y - 18 - (d == 0) * 3, 1.6, 6, (236, 226, 200), z=26, t=1.6, prof="round") for d in (-6, 0, 6)]
    for q, f in ((108, 1), (164, 1), (216, 1), (268, -1)): chair(s, q, F, f, z=12 if 110 < q < 320 else 24)
    s.box(322, F - 7, 30, 3.4, WOOD, z=24, t=3.4, prof="round", tex="wood"); s.box(318, F - 20, 3.6, 16, (140, 52, 48), r=1, z=25, t=4, tex="cloth"); [s.box(308 + k * 4, F - 18 + k * 9, 12, 2, WOOD, z=23, t=2.4, prof="round", tex="wood") for k in (0, 1)]                      # the seventh chair, on its back
    # chandelier, hanging by one chain
    s.tube([(228, 9), (226, 30)], .8, BRASS, z=22); s.cable(240, 9, 236, 34, 3, .6, z=22)
    s.tube([(204, 34), (226, 32), (250, 42)], 2.4, BRASS, z=22); [(s.box(a - 1.6, b - 8, 3.2, 7, (244, 232, 200), z=23, t=2, prof="round"), s.disc(a, b - 9.6, 1.7, (255, 214, 130), z=25, t=1, prof="round", emit=3.8 if on else 0)) for a, b, on in ((205, 34, 1), (216, 33, 0), (227, 32, 1), (239, 37, 1), (249, 42, 0))]; s.lamp(222, 38, 40, (255, 206, 130), 3.6, 200); s.cone(224, 36, 22, .8, 100, (255, 206, 130), .05)
    s.box(24, 108, 62, 3.4, WOOD, z=6, t=7, tex="wood"); [s.disc(32 + k * 11.6, 100, 5.4, (40, 30, 30), z=6, t=3) or s.disc(32 + k * 11.6, 100, 2.2, [(60, 90, 54), (110, 40, 40)][k % 2], z=9, t=2, prof="round", gloss=1) for k in range(5)]; s.box(24, 92, 62, 2.4, WOOD, z=6, t=7, tex="wood")
    s.box(96, F, 236, 3, (60, 50, 84), r=1, z=13, t=.6, tex="cloth"); strip(s, 56, 30, power=1.8); strip(s, 384, 30, power=1.7); s.stain(0, 170, 60, 50, amt=.5); s.stain(440, 0, 70, 40, amt=.5); s.stain(318, 12, 26, 60, (.1, .06, .03), .4)
    return out(s, (.08, .08, .10))

# ---------------------------------------------------------------------------- 012
W, H, F = 288, 176, 168       # one floor; the lift takes the middle, x 116 to 172
def bench(s, x, w, y=126, c=(196, 204, 208)): s.box(x, y, w, 5, c, z=14, t=7, bev=1.6, gloss=.8); s.box(x + 3, y + 5, w - 6, F - y - 5, (120, 132, 144), z=11, t=6, tex="metal", gloss=.5); n = max(1, int(w // 26)); [(s.box(x + 5 + k * (w - 10) / n, y + 9, (w - 10) / n - 2, F - y - 16, (146, 158, 168), z=17, t=1.6, bev=1), s.box(x + 9 + k * (w - 10) / n, y + 12, 8, 1.6, DK, z=19, t=.8)) for k in range(n)]
def flask(s, x, y, k, c, z=20, on=.5): s.poly([(x - 5 * k, y), (x + 5 * k, y), (x + 1.4 * k, y - 8 * k), (x + 1.4 * k, y - 13 * k), (x - 1.4 * k, y - 13 * k), (x - 1.4 * k, y - 8 * k)], (190, 212, 220), z=z, t=2.4, bev=1.6, gloss=1); s.poly([(x - 4.2 * k, y - .8), (x + 4.2 * k, y - .8), (x + 2.4 * k, y - 5 * k), (x - 2.4 * k, y - 5 * k)], c, z=z + 2, t=.6, emit=on, gloss=1)
def lab(S, k, wall, floor, kind, fin, spin=None): return start(W, H, S, 120 + k, wall, floor, kind, fin, 120 + k, 0, (8, 18, 98, 66) if k in (0, 4) else (0, 0, 1, 1), spin, .8)
def f_scope(S):
    s = lab(S, 0, (58, 74, 106), (56, 64, 82), "grid", "tech"); label(s, "012", 14, 52, (228, 224, 210), (70, 110, 255))
    s.poly([(196, 12), (268, 12), (260, 74), (204, 74)], (6, 9, 22), z=-3, t=.2, gloss=.9); stars(s, 206, 14, 258, 70, 90, -2.6); [s.tube(p, 3, ST, z=3) for p in ([(196, 12), (204, 74), (260, 74), (268, 12)],)]
    s.tube([(214, 132), (250, 40)], 19, (206, 210, 208), z=14, t=12, tex="paint", gloss=.7); s.tube([(246, 50), (252, 34)], 23, (70, 78, 92), z=16, t=13); s.tube([(214, 132), (209, 145)], 12, (70, 78, 92), z=16, t=9); s.tube([(209, 145), (200, 150)], 5, DK, z=18); s.tube([(224, 106), (229, 93)], 22, BRASS, z=20, t=9, gloss=.9)
    s.box(222, 118, 18, F - 118, (84, 92, 106), z=12, t=8, tex="metal", gloss=.6); s.disc(231, 118, 13, (110, 118, 132), z=22, t=5, tex="metal", gloss=.7); s.disc(231, 118, 5, BRASS, z=27, t=2, tex="metal"); s.box(208, F - 6, 46, 7, (70, 78, 92), r=1, z=14, t=7, tex="metal"); s.bolts([(231 + 10 * math.cos(a), 118 + 10 * math.sin(a)) for a in np.linspace(0, 6.28, 9)[:-1]], 1)
    screen(s, 24, 74, 38, 26, (110, 170, 255), "text"); screen(s, 66, 78, 26, 20, (110, 170, 255)); bench(s, 20, 78, 116, (76, 88, 108)); s.lamp(44, 88, 24, (110, 170, 255), 1.2, 80); s.disc(82, 108, 7.4, (60, 90, 150), z=22, t=6, prof="round", tex="cloth", emit=.5); s.ring(82, 108, 9.6, .9, BRASS, 60, 300, z=24, t=1); s.poly([(28, 114), (56, 113), (58, 116), (30, 117)], (226, 216, 188), z=22, t=.5, bev=.3)
    strip(s, 58, 34, col=(150, 180, 255), power=2.0); s.lamp(232, 40, 40, (150, 180, 250), 1.6, 130); s.lamp(196, 150, 26, (255, 120, 60), .9, 60); return s
def f_plants(S):
    s = lab(S, 1, (86, 116, 92), (96, 82, 62), "slat", "garden"); r = s.r
    for y in (34, 74): 
        s.box(18, y + 30, 92, 4, ST, z=6, t=9, tex="metal", gloss=.6); s.box(20, y - 4, 88, 3, (250, 120, 230), z=10, t=2, emit=1.1); s.lamp(64, y + 2, 22, (250, 110, 230), 1.9, 80)
        for k in range(6): x = 26 + k * 15; s.box(x - 5, y + 22, 10, 8, [(168, 90, 56), (196, 200, 204)][k % 2], r=1, z=10, t=5, prof="round"); [s.tube([(x, y + 23), (x + r.uniform(-6, 6), y + 23 - r.uniform(7, 19))], .8, LEAF[int(r.integers(3))], z=12) for _ in range(5)]; [s.disc(x + r.uniform(-6, 6), y + 23 - r.uniform(5, 19), r.uniform(1.2, 2.6), LEAF[int(r.integers(3))], z=13, t=1.6, prof="round", tex="cloth") for _ in range(6)]
    bench(s, 18, 92, 126); s.box(30, 112, 26, 14, (90, 66, 44), z=18, t=5, tex="wood"); s.box(66, 116, 34, 10, (70, 110, 160), r=1, z=18, t=5)
    bench(s, 178, 92, 122)                                                                                       # a cutting from the tree under glass, and a microscope
    s.box(184, 116, 34, 6, WOOD, r=1, z=18, t=6, tex="wood"); s.tube([(201, 116), (200, 104), (204, 92)], 2, (120, 84, 50), z=20); [s.disc(202 + r.uniform(-9, 9), 90 + r.uniform(-9, 11), r.uniform(2, 4), LEAF[i % 3], z=21, t=2, prof="round", tex="cloth", emit=.12) for i in range(16)]; s.ring(201, 92, 15, 1.1, (206, 226, 232), 180, 360, ry=22, z=26, t=.8, emit=.3); [s.tube([(x, 92), (x, 116)], 1.1, (206, 226, 232), z=26, t=.8, emit=.3) for x in (186, 216)]; sheen(s, [(190, 82), (194, 78), (193, 114), (189, 114)], .3); s.lamp(201, 92, 26, (200, 255, 170), 1.4, 60)
    s.box(236, 118, 20, 4, DK, r=1, z=18, t=5); s.tube([(253, 118), (254, 104), (247, 98)], 4, (196, 200, 204), z=19); s.tube([(240, 92), (247, 110)], 5, (56, 62, 72), z=22); s.box(238, 112, 15, 2.4, DK, z=20, t=3)
    s.box(186, 26, 78, 42, (226, 220, 200), z=2, t=.6, tex="cloth"); frame(s, 186, 26, 78, 42, WOOD, 3); s.tube([(225, 66), (225, 44)], 2.4, (110, 76, 46), z=3); [s.tube([(225, 52 - k * 3), (225 + d, 36 - k * 2)], 1.1, (110, 76, 46), z=3) for k, d in enumerate((-15, 15, -9, 9))]; [s.disc(225 + a, b, 3.6, (90, 130, 70), z=3.4, t=.4) for a, b in ((-15, 35), (15, 33), (-8, 30), (9, 29), (0, 34))]; [s.box(q, y, 13, .7, (90, 80, 70), z=2.8, t=.1) for q, y in ((190, 40), (190, 44), (246, 50), (246, 54))]
    strip(s, 226, 30, col=(225, 255, 190), power=2.4); s.stain(110, 170, 40, 20, (.05, .08, .04), .5); return s
def f_chem(S):
    s = lab(S, 2, (150, 168, 172), (104, 116, 120), "tile", "med"); r = s.r; cols = [(60, 200, 220), (240, 160, 50), (120, 220, 90), (210, 70, 160), (90, 120, 240)]
    for y in (46, 72):                                                                                          # reagent shelves
        s.box(16, y, 92, 3, ST, z=6, t=7, tex="metal", gloss=.7); x = 19
        while x < 102: a, b = r.uniform(4, 7), r.uniform(9, 17); r.random() < .8 and (s.box(x, y - b, a, b, cols[int(r.integers(5))] if r.random() < .5 else (206, 214, 216), r=1, z=9, t=3, prof="round", gloss=1), s.box(x + a * .25, y - b - 2, a * .5, 2.4, DK, z=9, t=2)); x += a + r.uniform(1, 3)
    bench(s, 16, 94, 122); [flask(s, x, 122, k, c) for x, k, c in ((28, 1.1, cols[0]), (44, .8, cols[1]), (94, 1.2, cols[2]))]
    s.tube([(60, 122), (60, 92)], 1.2, ST, z=18); s.disc(68, 100, 6, (190, 212, 220), z=20, t=4, prof="round", gloss=1); s.disc(68, 102, 4, cols[3], z=23, t=.6, emit=.8); s.tube([(68, 95), (72, 86), (84, 92), (84, 110), (90, 112)], 1.1, (206, 226, 232), z=22, t=1, emit=.2); s.box(64, 116, 8, 6, DK, z=18, t=4); s.disc(68, 113, 1.6, (90, 160, 255), z=22, t=1, prof="round", emit=3); s.lamp(68, 108, 24, (170, 140, 255), .8, 50)
    s.box(180, 34, 88, 92, (196, 204, 206), r=2, z=4, t=9, bev=2.6); s.box(187, 46, 74, 60, (30, 40, 44), z=13, t=-9, bev=1); s.box(187, 46, 74, 24, (120, 150, 156), z=12, t=1, bev=.6, gloss=1); sheen(s, [(200, 46), (212, 46), (204, 70), (192, 70)], .2); s.box(214, 10, 22, 26, ST, z=6, t=7, prof="round", tex="metal"); s.box(190, 48, 68, 1.6, (255, 240, 200), z=9, t=.6, emit=2)
    [flask(s, x, 105, k, c, 8, .35) for x, k, c in ((200, 1.1, cols[2]), (220, 1.5, cols[1]), (244, 1, cols[4]))]; s.lamp(222, 92, 18, (220, 255, 160), 1.8, 60); [s.disc(192 + k * 9, 114, 2, c, z=13, t=1.6, prof="round") for k, c in enumerate(((190, 50, 40), (60, 130, 180), (206, 164, 44)))]; bench(s, 178, 92, 126)
    s.box(74, 14, 34, 14, (206, 164, 44), z=2, t=.6, wear=1); s.stain(222, 40, 40, 30, (.1, .12, .02), .5); strip(s, 60, 40, col=(225, 242, 255), power=2.6); s.lamp(226, 20, 40, (225, 242, 255), 1.4, 120); rubble(s, 16, 180, 270, [(200, 216, 220), (170, 190, 196)]); return s
def f_rocks(S):
    s = lab(S, 3, (112, 110, 90), (92, 88, 76), "ribs", "cargo"); r = s.r; earth = [(130, 96, 70), (96, 92, 96), (150, 130, 104), (84, 70, 66), (110, 118, 124), (156, 92, 62)]
    def stone(x, y, a, c, z, e=0): t = np.sort(r.uniform(0, 6.28, 9)); s.poly([(x + a * r.uniform(.78, 1.1) * math.cos(q), y + a * .8 * r.uniform(.78, 1.1) * math.sin(q)) for q in t], c, z=z, t=a * .6, bev=a * .55, tex="rust", gloss=.25, emit=e)
    s.box(16, 24, 94, F - 24, (70, 66, 58), z=2, t=6, tex="metal"); [s.box(20 + i * 22, 28 + j * 26, 20, 23, (30, 30, 32), z=8, t=-5, bev=1) for i in range(4) for j in range(5)]
    for i in range(4):
        for j in range(5):
            if r.random() < .85: stone(30 + i * 22, 43 + j * 26, r.uniform(5, 8), earth[int(r.integers(6))], 5)
            s.box(25 + i * 22, 51.6 + j * 26, 10, 2.4, (226, 220, 196), z=8.4, t=.3)
    s.disc(52, 69, 3, (90, 230, 210), z=9, t=3, prof="round", emit=1.8); s.lamp(52, 69, 14, (90, 230, 210), 1.2, 44)
    s.box(184, 140, 84, 7, ST, z=12, t=8, tex="metal", gloss=.6); [s.box(x, 147, 8, F - 147, (84, 90, 100), z=11, t=6, tex="metal") for x in (192, 252)]
    m = np.sort(r.uniform(0, 6.28, 17)); s.poly([(226 + 37 * r.uniform(.86, 1.06) * math.cos(q), 108 + 33 * r.uniform(.86, 1.02) * math.sin(q)) for q in m], (98, 84, 78), z=14, t=20, bev=22, tex="rust", gloss=.4)                       # the big one, sawn open
    s.poly([(212, 84), (236, 80), (250, 104), (240, 128), (216, 130), (206, 106)], (52, 44, 48), z=30, t=1, bev=2, gloss=.7); [s.poly([(228 + a * math.cos(q), 106 + b * math.sin(q)), (228 + a * 1.5 * math.cos(q + .1), 106 + b * 1.5 * math.sin(q + .1)), (228 + a * math.cos(q + .24), 106 + b * math.sin(q + .24))], (90, 220, 206), z=31, t=2, bev=1, gloss=1, emit=.3) for q in np.linspace(0, 6.28, 15)[:-1] for a, b in ((10, 11),)]; s.disc(228, 106, 8, (20, 40, 44), z=31, t=.5); s.lamp(228, 106, 46, (90, 230, 210), 1.8, 90)
    s.box(180, 24, 88, 6, ST, z=10, t=7, tex="metal"); s.box(196, 30, 14, 24, (206, 164, 44), z=12, t=7, tex="paint", wear=1.2); s.tube([(203, 54), (204, 76)], 3, (190, 196, 204), z=16); [s.box(236 + k * 10, 34, 7, 30, earth[k], r=2, z=8, t=5, prof="round", tex="rust") for k in range(3)]
    strip(s, 62, 34, col=(255, 232, 190), power=2.3); s.lamp(232, 22, 50, (255, 232, 190), 2.2, 150); rubble(s, 40, 186, 272, earth); return s
def f_tank(S):
    n = scenes.SPIN.get(12); s = lab(S, 4, (58, 74, 106), (56, 64, 82), "grid", "tech", n and dict(n, y=n["y"] - 704)); label(s, "012", 14, 52, (228, 224, 210), (70, 110, 255)); r = s.r
    s.box(186, F - 22, 76, 23, (70, 78, 92), r=2, z=8, t=12, tex="metal", gloss=.6); s.box(186, 14, 76, 18, (70, 78, 92), r=2, z=8, t=12, tex="metal", gloss=.6); s.bolts([(192 + k * 10.6, y) for k in range(7) for y in (F - 17, 27)], 1.3)
    s.box(192, 32, 64, F - 54, (20, 74, 88), z=2, t=6, prof="round", gloss=1, tex="cloth", emit=.2)
    for k in range(9):                                                                                          # whatever it is, it is asleep too
        a = 1.57 + (k - 4) * .2; q = [(224 + 3 * (k - 4), 88)]
        for i in range(9): a += r.uniform(-.3, .3); q.append((min(250, max(198, q[-1][0] + 5 * math.cos(a))), min(142, q[-1][1] + 5.4 * math.sin(a))))
        s.tube(q, 2.6 - abs(k - 4) * .25, (80, 200, 196), z=9, t=1.4, emit=.16, tex="cloth")
    s.poly([(224 + 21 * math.cos(t), 86 + 27 * math.sin(t)) for t in np.linspace(math.pi, 2 * math.pi, 26)] + [(238, 91), (231, 87), (224, 92), (217, 87), (210, 91)], (90, 206, 200), z=9, t=6, bev=9, tex="cloth", gloss=.7, emit=.16); [s.groove((224 + k * 2, 62), (224 + k * 6.4, 87), .6, 1.4, .7) for k in (-2, -1, 1, 2)]
    s.disc(224, 74, 6, (255, 170, 90), z=15, t=2, prof="round", emit=1.6); s.lamp(224, 74, 26, (255, 170, 90), 1.2, 60); s.lamp(224, 90, 40, (90, 240, 230), .9, 150); s.lamp(180, 100, 30, (90, 240, 230), 1.3, 110)
    for _ in range(34): s.disc(r.uniform(196, 252), r.uniform(36, 142), r.uniform(.4, 1.3), (190, 255, 250), z=14, t=.6, prof="round", emit=.9)
    for x in (192, 255): s.box(x - 1.5, 32, 3, F - 54, ST, z=14, t=3, tex="metal", gloss=.8)
    sheen(s, [(200, 32), (207, 32), (207, 145), (200, 145)], .2); s.box(208, F - 15, 32, 10, (206, 200, 180), z=20, t=.6, wear=1); [s.box(211, F - 12.6 + j * 3, 22 - j * 9, 1.2, (40, 40, 46), z=21, t=.1) for j in range(2)]
    [s.cable(262, 40 + k * 7, 284, 60 + k * 26, 8, 1.6, z=12) for k in range(4)]; strip(s, 56, 30, col=(150, 180, 255), power=1.9); return s
def r012(S):
    if scenes.DRY[0]: return f_tank(S)
    return np.vstack([f(S).render(t) for f, t in ((f_scope, (.07, .08, .115)), (f_plants, (.075, .085, .10)), (f_chem, (.10, .13, .16)), (f_rocks, (.085, .085, .09)), (f_tank, (.06, .08, .115)))])
