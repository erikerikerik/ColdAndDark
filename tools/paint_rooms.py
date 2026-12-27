#!/usr/bin/env python3
"""Paints every room in hi-res: art/rooms_hi/NNN.png (4 pixels per game unit) and art/rooms/NNN.png (1 per unit).

Paint over any hi-res PNG by hand and it is safe: existing files are skipped, only the small copy is refreshed.
    pip install pillow numpy opencv-python
    python3 tools/paint_rooms.py            # only missing rooms
    python3 tools/paint_rooms.py 104 312    # repaint these
    python3 tools/paint_rooms.py --all      # repaint everything (overwrites hand work)
"""
import json, math, sys
from multiprocessing import Pool
import cv2, numpy as np
from PIL import Image
import scenes, big_rooms
from light import Scene
from layouts import *
from dress import dress

S = 4
WALLS = dict(hall=((84, 92, 106), (76, 82, 92), "hall"), med=((150, 168, 172), (104, 116, 120), "tile"), home=((150, 112, 88), (118, 62, 52), "wood"), garden=((86, 116, 92), (96, 82, 62), "slat"),
             tech=((58, 74, 106), (56, 64, 82), "grid"), plant=((92, 82, 74), (84, 76, 70), "panel"), cargo=((112, 110, 90), (92, 88, 76), "ribs"))
LAMPS = dict(hall=((225, 235, 255), 2.4, 2), med=((225, 242, 255), 2.8, 2), home=((255, 200, 130), 2.7, 2), garden=((225, 255, 190), 2.7, 2), tech=((130, 170, 255), 2.0, 2), plant=((255, 190, 120), 2.8, 2), cargo=((255, 232, 190), 2.8, 2))
SYS = dict(power=(255, 220, 0), engines=(230, 40, 20), nav=(70, 110, 255), life=(40, 210, 70), cryo=(0, 210, 230), crew=(220, 50, 230))

FLIP = {105, 110, 113, 203, 205, 211, 213, 302, 306, 311, 313, 318, 321, 323, 404, 406, 409, 412, 417, 419, 421, 427, 507, 509, 512, 515, 517, 520, 526, 611, 613, 710, 712, 811, 911}   # furniture on the left, so a deck is not the same picture over and over
KEEP = {308: (30, 60, 170, 145), 414: (300, 36, 440, 108), 504: (230, 40, 380, 125), 101: (0, 0, 0, 0), 428: (0, 0, 0, 0), 102: (180, 18, 280, 66)}

BY_HAND = {104: scenes.r104, 304: scenes.r304, 518: scenes.r518, 11: big_rooms.r011, 12: big_rooms.r012, 13: big_rooms.r013, 407: big_rooms.r407}
KEEP.update({12: (8, 18, 98, 66), 407: (548, 18, 640, 66)})

class Pen:
    """Stands in for ImageDraw: the room layouts draw flat shapes, this turns each into a lit solid."""
    def __init__(p, s): p.s = s
    def look(p, c, m):
        s, (r, g, b) = p.s, c[:3]; mean = (r + g + b) / 3
        if max(c) - min(c) < 34 and 40 < mean < 175: return dict(tex="metal", gloss=.55)
        if r > g > b and 24 < r - b < 110 and r < 190: return dict(tex="wood" if s.fin in ("home", "garden", "cargo") else "rust", gloss=.3)
        return dict(tex="paint", gloss=.45 if mean > 150 else .25, wear=.6)
    def solid(p, m, c, size, **k):
        if c is None or not m.any(): return
        dark = max(c) < 24; o = p.look(c, m); t = min(9, max(.5, size * .3))
        if dark: o = dict(tex="paint", wear=.1, gloss=.4); t = min(t, 1.2)
        p.s.put(m, (20, 21, 25) if dark else c, **{**dict(z="on", t=t, bev=min(2.6, max(.4, size * .14))), **o, **k})
    def pts(p, xy): return list(xy) if isinstance(xy[0], (tuple, list)) else list(zip(xy[::2], xy[1::2]))
    def rectangle(p, xy, fill=None, outline=None, width=1):
        (a, b), (c, d) = p.pts(xy); a, c, b, d = min(a, c), max(a, c), min(b, d), max(b, d); m = p.s.M(); cv2.rectangle(m, (int(a * S), int(b * S)), (int((c + 1) * S) - 1, int((d + 1) * S) - 1), 1, -1); p.solid(m, fill, min(c - a + 1, d - b + 1))
    def rounded_rectangle(p, xy, r, fill=None, outline=None, width=1):
        (a, b), (c, d) = p.pts(xy); m = p.s.M(); r = min(r, (c - a) / 2, (d - b) / 2); q = lambda v: int(round(v * S))
        cv2.rectangle(m, (q(a + r), q(b)), (q(c - r), q(d)), 1, -1); cv2.rectangle(m, (q(a), q(b + r)), (q(c), q(d - r)), 1, -1); [cv2.circle(m, (q(x), q(y)), q(r), 1, -1) for x in (a + r, c - r) for y in (b + r, d - r)]
        big = min(c - a, d - b); p.solid(m, fill, big, **(dict(prof="round", t=big * .3, tex="rust", gloss=.5) if big > 30 and max(fill) > 40 else {}))
    def line(p, xy, fill=None, width=1):
        m = p.s.M(); w = max(width, .9); cv2.polylines(m, [p.s.P(*p.pts(xy))], False, 1, int(max(1, w * S * .92)))
        if width >= 3: p.solid(m, fill, width, prof="round", t=width * .5, **({"tex": "metal", "gloss": .6} if max(fill) > 24 else {}))
        else: p.solid(m, fill, 1, t=.4)
    def polygon(p, xy, fill=None, outline=None, width=1):
        q = p.pts(xy); m = p.s.M()
        if fill is None: return p.line(q + q[:1], outline, 1)
        cv2.fillPoly(m, [p.s.P(*q)], 1); xs, ys = zip(*q); p.solid(m, fill, min(max(xs) - min(xs), max(ys) - min(ys)) * .6)
    def _ell(p, xy, a0, a1, fill, thick, **k):
        (a, b), (c, d) = p.pts(xy); m = p.s.M(); cv2.ellipse(m, (int((a + c) / 2 * S), int((b + d) / 2 * S)), (max(1, int(abs(c - a) / 2 * S)), max(1, int(abs(d - b) / 2 * S))), 0, a0, a1, 1, thick); p.solid(m, fill, k.pop("size", min(abs(c - a), abs(d - b)) * .5), **k)
    def ellipse(p, xy, fill=None, outline=None, width=1):
        if fill is not None: p._ell(xy, 0, 360, fill, -1)
        elif outline is not None: p._ell(xy, 0, 360, outline, max(1, int(width * S)), size=width, **(dict(prof="round", t=width * .6) if width > 2 else {}))
    def arc(p, xy, a0, a1, fill=None, width=1): p._ell(xy, a0, a1 if a1 > a0 else a1 + 360, fill, max(1, int(width * S)), size=width, **(dict(prof="round", t=width * .6) if width > 2 else {}))
    def pieslice(p, xy, a0, a1, fill=None): p._ell(xy, a0, a1, fill, -1)
    def point(p, xy, fill=None):
        for x, y in p.pts(xy): m = p.s.M(); cv2.circle(m, (int((x + .5) * S), int((y + .5) * S)), int(.45 * S), 1, -1); p.s.put(m, fill, z="on", t=.2, emit=1.6 if min(fill) > 180 else 0)

class Hi(Room, Scene):
    """Same layouts as before, now with materials, depth and light."""
    def __init__(s, n, w, h, fin, lift, hurt, stripe):
        Scene.__init__(s, w, h, S, n); s.n, s.lift, s.fin, s.F, s.c = n, lift, fin, h - 8, FIN[fin]; s.r = random.Random(n); s.d = Pen(s); s.hurt = hurt
        wall, floor, kind = WALLS[fin]; s.r, keep = s.np, s.r; scenes.shell(s, wall, floor, kind); s.r = keep; s.stripe = stripe; s.fixtures(); dress(s, fin, n, n // 100, scenes.SPIN.get(n) and dict(scenes.SPIN[n], x=w - scenes.SPIN[n]['x'], lead=-scenes.SPIN[n]['lead']) if n in FLIP else scenes.SPIN.get(n), KEEP.get(n, (8, 18, 98, 66))); s.a[:] = False
    def number(s, stripe):
        x, y, z = {308: (40, 122, 52), 414: (312, 88, 46), 504: (240, 104, 56), 101: (17, 54, 30), 428: (62, 50, 30), 102: (190, 52, 30)}.get(s.n, (s.w - 88, 52, 30) if s.n in FLIP else (14, 52, 30))
        ink = {"med": (36, 78, 88), "home": (56, 34, 26), "cargo": (44, 40, 30)}.get(s.fin) or (228, 224, 210); s.text(f"{s.n:03d}", x, y, z, ink, .8); Scene.box(s, x, y + z * .2, z * 2.4, z * .09, stripe, z="on", t=.5, emit=.22)
    def finish_up(s):
        """Mirror the room if it is one of the flipped ones, then paint the number on."""
        if s.n in FLIP:
            for k in ("alb", "z", "g", "e", "a"): setattr(s, k, getattr(s, k)[:, ::-1].copy())
            s.lights = [(s.w - l[0], *l[1:]) for l in s.lights]; s.cones = [(s.w - c[0], *c[1:]) for c in s.cones]
        s.number(s.stripe)
    def fixtures(s):
        col, power, _ = LAMPS[s.fin]; burn = max([l for k, l, *_ in s.hurt if k == "burn"] or [0]); ice = max([l for k, l, *_ in s.hurt if k == "frost"] or [0])
        xs = [s.r.uniform(44, 118), s.r.uniform(206, 288)] if s.w < 400 else list(np.arange(80, s.w, 190) + np.array([s.r.uniform(-34, 34) for _ in np.arange(80, s.w, 190)])); s.tint = (.075, .085, .115)
        for i, x in enumerate(xs):
            dead = s.r.random() < .2 + burn * .75 + ice * .5 and not (i == len(xs) - 1 and burn < .4)
            if s.w < 400 and s.lift and .4 < x / s.w < .6: continue
            wide = 15 if s.fin in ("home", "garden") else 21
            Scene.box(s, x - wide - 2, 10, wide * 2 + 4, 4, (150, 154, 158), r=1, z=8, t=5, tex="metal", gloss=.6); Scene.box(s, x - wide, 13, wide * 2, 1.8, col if not dead else (70, 74, 78), z=11, t=1, emit=0 if dead else 3.6)
            if not dead: s.lights.append((x, 17, 40, np.array(col, np.float32) / 255 * power, 230 if s.h < 200 else 420)); s.cone(x, 14, wide, .55, min(s.h - 24, 220), col, .05)
        s.lights.append((s.w * .1, s.h * .5, 70, np.array((.36, .44, .62), np.float32) * (1.2 if burn > .3 or ice > .3 else .7), s.w * .9))
        if burn > .3: s.lights.append((s.w * .7, s.h - 30, 34, np.array((1, .42, .14), np.float32) * 2.2 * burn, 190))
        if ice > .25: s.lights.append((s.w * .6, 30, 60, np.array((.55, .8, 1), np.float32) * 1.7, 260))
    # ---- the small tools the layouts use, redone in relief
    def box(s, x, y, w, h, c, edge=True, **k):
        if k: return Scene.box(s, x, y, w, h, c, **k)
        s.d.rectangle((x, y, x + w - 1, y + h - 1), fill=c); q = min(w, h)
        if q > 22 and max(c) > 24:
            s.bolts([(x + a, y + b) for a in (3, w - 3) for b in (3, h - 3)], .9)
            if s.r.random() < .6: Scene.box(s, x + 5, y + h - 8, min(14, w * .35), 3.4, (214, 206, 180), z="on", t=.2, wear=1); s.groove((x + 6, y + h - 6.4), (x + 5 + min(12, w * .3), y + h - 6.4), .3, .1, .4)
            if h > 60: s.groove((x + 2, y + h * .62), (x + w - 2, y + h * .62), .4, .7)
    def disc(s, x, y, r, c, ring=None, **k):
        if k: return Scene.disc(s, x, y, r, c, **k)
        o = s.d.look(c, None); glow = {CY: 1.3, AMB: 1.5 if r > 7 else .9}.get(tuple(c), 0)
        if ring and tuple(ring) != K: Scene.disc(s, x, y, r + 1.4, ring, z="on", t=2, bev=1.2, tex="metal", gloss=.7)
        Scene.disc(s, x, y, r, (20, 21, 25) if max(c) < 24 else c, z="on", t=.6 if max(c) < 24 else min(7, r * .4), bev=max(.5, r * .22), emit=glow, **o)
        if r > 20 and not glow and max(c) > 24: s.bolts([(x + (r - 3) * math.cos(a), y + (r - 3) * math.sin(a)) for a in np.linspace(0, 6.283, 13)[:-1]], 1)
        if glow and r > 7: s.lights.append((x, y, 34, np.array(c, np.float32) / 255 * 1.1, r * 5))
    def screen(s, x, y, w, h, c=CY, on=True):
        r, s.r = s.r, s.np; scenes.screen(s, x, y, w, h, c if on else (50, 60, 70), "ecg" if on and r.random() < .5 else "text"); s.r = r
        if on: s.lights.append((x + w / 2, y + h / 2, 26, np.array(c, np.float32) / 255 * .32, 46))
    def lamp(s, x, y, *a):
        if len(a) == 1: c = a[0]; Scene.disc(s, x + 1.5, y + 1.5, 1.7, c, z="on", t=1, prof="round", emit=2.2 if max(c) > 90 else 0)
        else: Scene.lamp(s, x, y, *a)
    def pipe(s, y, c, t=8, x0=0, x1=None):
        x1 = s.w if x1 is None else x1; s.tube([(x0, y + t / 2), (x1, y + t / 2)], t, c, z="on", tex="rust" if c[0] > c[2] else "metal")
        for x in range(x0 + 20, x1, 70): Scene.box(s, x, y - 1.4, 7, t + 2.8, STEEL, z=6, t=t * .7, prof="round", tex="metal", gloss=.7)
    def tank(s, x, y, w, c):
        Scene.box(s, x, y, w, s.F - y, c, r=min(8, w / 3), z=4, t=w * .42, prof="round", gloss=.8, wear=.7)
        for k in (y + 12, (y + s.F) // 2, s.F - 12): Scene.box(s, x - .6, k, w + 1.2, 3.4, STEEL, z="on", t=1.4, bev=1, tex="metal", gloss=.7)
        Scene.box(s, x + w * .3, y - 5, w * .4, 6, STEEL, z=8, t=5, prof="round", tex="metal"); Scene.disc(s, x + w / 2, y + 26, min(4.6, w * .17), (226, 226, 214), z="on", t=1.2, bev=.6); s.tube([(x + w / 2, y + 26), (x + w / 2 + 2, y + 23.6)], .6, (190, 40, 30), z="on")
        Scene.box(s, x + w * .22, y + 38, w * .56, 9, (226, 222, 200), z="on", t=.2, wear=1.2); [s.groove((x + w * .27, y + 40.5 + j * 2.2), (x + w * (.5 + .06 * j), y + 40.5 + j * 2.2), .4, .1, .3) for j in range(3)]
    def pod(s, x, base, full, lit, k=1.0):
        P = lambda a, b: (x + a * k, base - b * k); g = (212, 168, 84)
        s.tube([(x, 10), P(0, 96)], 3 * k, (40, 42, 48), z=6); Scene.box(s, x - 7 * k, base - 98 * k, 14 * k, 14 * k, (196, 200, 204), r=2 * k, z=8, t=6, prof="round", gloss=.6)
        s.poly([P(-20, 0), P(-24, 8), P(-20, 30), P(-22, 62), P(-13, 86), P(13, 86), P(22, 62), P(20, 30), P(24, 8), P(20, 0)], (214, 218, 220), z=7, t=9 * k, bev=8 * k, gloss=.6)
        s.poly([P(-14, 14), P(-16, 58), P(-9, 76), P(9, 76), P(16, 58), P(14, 14)], g, z="on", t=2, bev=1, tex="metal", gloss=.9); s.poly([P(-11, 17), P(-13, 57), P(-7.5, 72), P(7.5, 72), P(13, 57), P(11, 17)], (150, 206, 226) if full else (74, 96, 110), z="on", t=-2.4, bev=1, gloss=1, emit=.3 if lit else 0)
        if full: Scene.disc(s, *P(0, 61), 4.4 * k, (30, 32, 38), z="on", t=2, prof="round", gloss=.1); s.poly([P(-7, 53), P(7, 53), P(8, 34), P(4, 32), P(4, 17), P(-4, 17), P(-4, 32), P(-8, 34)], (30, 32, 38), z="on", t=2.4, bev=2, tex="cloth", gloss=.05)
        s.poly([P(-10, 48), P(-9, 66), P(-6, 70), P(-7, 48)], (232, 246, 250), z="on", t=.05, gloss=1); [Scene.box(s, x - 23 * k, base - y * k, 46 * k, 2.4 * k, STEEL, z="on", t=1.4, tex="metal", gloss=.7) for y in (12, 84)]
        c = GRN if lit else RED; Scene.disc(s, *P(0, 5.5), 2.2 * k, c, z="on", t=1, prof="round", emit=2.6); s.lights.append((*P(0, 40 if full and lit else 5), 30, np.array((120, 210, 240) if full and lit else c, np.float32) / 255 * .7, 46 * k))
    def k_pods(s, n, on):
        for x, lit in zip(s.spots(int(n), 122, 318), on): s.pod(x, s.F, lit == "1" or s.n == 103, lit == "1", .66 if int(n) == 5 else .56)
    def k_empty(s):
        for x, y, w, h in ((232, 116, 74, 8),): Scene.box(s, x, y, w, h, (206, 210, 208), r=3, z=8, t=6, bev=3, tex="cloth", gloss=.1); Scene.box(s, x, y - 6, 17, 8, (228, 230, 224), r=3, z=11, t=5, bev=3, tex="cloth", gloss=.05); Scene.box(s, x - 2, y + 8, w + 4, 5, RED, z=8, t=5); [Scene.box(s, q, y + 13, 5, s.F - y - 13, STEEL, z=7, t=4, prof="round", tex="metal") for q in (x + 6, x + w - 12)]
        s.poly([(250, 124), (292, 122), (300, 146), (262, 140)], (120, 146, 160), z=15, t=2, bev=2, tex="cloth", gloss=.05); s.stain(268, 152, 24, 12, (.05, .05, .06), .5)
        s.pod(52, s.F, False, False, 1.18); s.pod(114, s.F, True, True, 1.18)
    def k_bunks(s, n, what):
        q = {"blue": ((52, 70, 122), (62, 84, 138)), "cases": ((120, 116, 100), (98, 96, 88)), "posters": ((128, 62, 124), (54, 104, 128)), "tools": ((104, 104, 72), (150, 84, 44))}[what]; r = s.r
        for k, x in enumerate((124, 187, 250) if n == "3" else (126, 238)):
            scenes.bunk(s, x, q[0], q[1], what in ("posters", "tools") and k == 0)
            if what == "blue": Scene.box(s, x + 14, 28, 34, 34, (58, 66, 90), r=1, z=2, t=6, bev=2); s.groove((x + 31, 30), (x + 31, 60), .5); s.disc(x + 28, 46, 1.3, WARN); s.disc(x + 34, 46, 1.3, WARN)
            if what == "cases": Scene.box(s, x + 12, 152, 34, 15, (124, 76, 44), r=2, z=17, t=5, bev=2, tex="wood", gloss=.5); s.tube([(x + 25, 152), (x + 26, 149), (x + 32, 149), (x + 33, 152)], 1.2, STEEL, z=20); Scene.box(s, x + 26, 80, 24, 14, (78, 96, 116), r=2, z=17, t=5, bev=2)
            if what == "posters":
                c = (190, 70, 150) if k else (30, 130, 150); Scene.box(s, x + 14, 22, 32, 42, c, z=1.4, t=.4, tex="cloth", wear=1); s.poly([(x + 18, 56), (x + 30, 32), (x + 42, 56)], (24, 20, 30), z="on", t=.1); Scene.disc(s, x + 30, 32, 5, (240, 196, 80), z="on", t=.1)
            if what == "tools": s.tube([(x + 16, 34), (x + 38, 56)], 3.4, LITE, z=4); Scene.disc(s, x + 16, 34, 4.4, LITE, z=4, t=2.4, tex="metal", gloss=.8); Scene.box(s, x + 24, 128, 22, 9, (190, 50, 36), r=1, z=18, t=4)
        if what == "posters": Scene.disc(s, 100, 154, 10, (176, 104, 50), z=18, t=5, prof="round", tex="wood", gloss=.8); Scene.disc(s, 102, 141, 7, (176, 104, 50), z=18, t=4, prof="round", tex="wood", gloss=.8); Scene.disc(s, 101, 148, 3, (24, 18, 14), z="on", t=.2); s.tube([(102, 138), (108, 108)], 2.2, (90, 56, 34), z=22, tex="wood")
    # ---- what happened here
    def smoke(s, x, y, r, k=1.0): s.stain(x, y, r * 1.3, r, amt=.9)
    def debris(s, n, cols, x0=6, x1=None): r, s.r = s.r, s.np; scenes.rubble(s, n, x0, x1 or s.w - 6, cols); s.r = r
    def burn(s, lv, side):
        for _ in range(int(3 + lv * 7)): f = s.r.random(); x = f * s.w * .75 if side < 0 else s.w - f * s.w * .75 if side > 0 else f * s.w; s.stain(x, s.r.uniform(0, s.h), s.r.uniform(30, 80), s.r.uniform(24, 60), amt=.35 + lv * .5)
        for _ in range(int(lv * 7)): x = s.r.uniform(20, s.w - 30); s.cable(x, 8, x + s.r.uniform(-16, 26), s.r.uniform(30, 84), s.r.uniform(2, 16), 1.3, z=20)
        s.debris(int(lv * 60), [(110, 74, 50), (70, 60, 54), (120, 124, 130), (40, 34, 32)])
    def roots(s, lv, side, up):
        for _ in range(int(3 + lv * 9)):
            x = 0 if side < 0 else s.w - 1 if side > 0 else s.r.uniform(120, s.w); y = 10 if up or not side else s.r.uniform(16, s.h - 30); w = s.r.uniform(2.2, 5); a = (0 if side < 0 else math.pi) if side and not up else math.pi / 2; q = [(x, y)]; leaf = []
            for _ in range(int(16 + lv * 34)):
                a = min(max(a + s.r.uniform(-.42, .42), .12), math.pi - .12); x += 5 * math.cos(a); y = min(y + 5 * math.sin(a), s.h - 5); q.append((x, y))
                if s.r.random() < .5: leaf.append((x, y, s.r.uniform(0, 6.28)))
            for i, f in ((0, 1), (len(q) // 3, .72), (len(q) * 2 // 3, .45)): s.tube(q[i:i + len(q) // 3 + 2], w * f, (112, 78, 48), z=11 + s.r.random() * 5, tex="wood", gloss=.15)
            for x, y, t in leaf: r = s.r.uniform(2, 4.4); s.poly([(x, y), (x + r * math.cos(t - .5), y + r * math.sin(t - .5)), (x + r * 1.9 * math.cos(t), y + r * 1.9 * math.sin(t)), (x + r * math.cos(t + .5), y + r * math.sin(t + .5))], s.r.choice([(58, 140, 58), (88, 170, 70), (44, 104, 48)]), z=17, t=1.4, bev=.9, tex="cloth", gloss=.3)
    def flood(s, lv):
        top = int((s.h - 6 - lv * 28) * S); n = s.H - top; Y = np.arange(n)[:, None]; X = np.arange(s.W)[None]
        wob = (np.sin(Y / 5. + s.n2[top:] * 7) * (1 + Y / 16)).astype(np.int32); src = np.clip(top - 1 - Y * 2 // 1 + 0 * X, 0, s.H - 1); mirror = s.alb[src, np.clip(X + wob, 0, s.W - 1)]
        s.alb[top:] = s.alb[top:] * .22 + mirror * .3 + np.array((.05, .13, .22), np.float32); s.z[top:] = 24 + s.n2[top:] * 1.1; s.g[top:] = 1; s.e[top:] *= .3
        s.alb[top:top + S // 2] = (.5, .72, .85)
        for _ in range(int(lv * 9)): x = s.r.uniform(0, s.w); s.stain(x, top / S / 2, 3, top / S * .6, (.05, .08, .1), .7)
    def frost(s, lv):
        X, Y = np.meshgrid(np.arange(s.W) / S, np.arange(s.H) / S); e = np.minimum(np.minimum(X, s.w - X), np.minimum(Y, s.h - Y)); f = lv * 1.35 - e / 62 + (s.n3 - .5) * 1.5 + (s.n2 - .5) * .7 + (s.n1 - .5) * .16; k = f > .12
        s.alb[k] = np.array((.74, .87, .95), np.float32) * (.8 + .25 * s.n1[k])[:, None]; s.z[k] += np.clip(f[k] * 9, 0, 6) + s.n1[k] * .5; s.g[k] = .9; rim = (f > .02) & ~k; s.alb[rim] = s.alb[rim] * .6 + .3
        for _ in range(int(lv * s.w / 7)): x, q = s.r.uniform(3, s.w - 6), s.r.uniform(6, 16 + lv * 40); w = s.r.uniform(1.6, 4); s.poly([(x, 9), (x + w, 9), (x + w * .5, 9 + q)], (190, 224, 242), z=16, t=3, prof="round", gloss=1)

def plan(job):
    """Ask a quick low-res copy of the room what is on its wall, then hang the wheel and the ladder in real gaps."""
    global S
    i, w, h, lift, hurt, stripe, _, ladder, foot = job; cv2.setNumThreads(1); keep, S = S, 1; scenes.DRY[0] = True
    try:
        up = 0
        if i == 12: up = h - 176; h = foot = 176      # the wheel hangs on the bottom floor, by the lift
        if i in BY_HAND: s = BY_HAND[i](1); num = KEEP.get(i, (8, 18, 98, 66))
        else: fin, kit, _ = LOOKS[i]; s = Hi(i, w, h, fin, lift, [], stripe); s.kit(kit); s.finish_up(); num = KEEP.get(i) or ((w - 98, 18, w - 8, 66) if i in FLIP else (8, 18, 98, 66))
        full = s.a.astype(np.float32); full[:, :14] = full[:, w - 14:] = 1; full[num[1]:num[3], num[0]:num[2]] += .8
        if lift: full[:, w // 2 - 28:w // 2 + 28] = 3
        if i in (316, 420): full[h - 50:, 190:230] = 3
    finally: S = keep; scenes.DRY[0] = False
    r = random.Random(i * 31); got = {}
    def best(bw, bh, ys, tries=400, shy=True):
        top = None
        for _ in range(tries):
            x, y = r.uniform(16 + bw / 2, w - 16 - bw / 2), r.uniform(*ys); raw = float(full[int(y - bh / 2):int(y + bh / 2), int(x - bw / 2):int(x + bw / 2)].mean()); cost = raw + r.uniform(0, .3) + (.4 if shy and num[0] - 14 < x < num[2] + 14 else 0)
            if top is None or cost < top[0]: top = (cost, x, y, raw)
        return top
    if i != 102:
        style = r.choice(["under", "left", "right"]); bw, bh = (32, 58) if style == "under" else (52, 40)
        if i in (101, 428): got["spin"] = dict(x=round(w * .5), y=foot - 50, style="under", lead=0)
        else:
            _, x, y, _ = best(bw + 4, bh, (foot - 66, foot - 44)); got["spin"] = dict(x=round(x), y=round(y + up), style=style, lead=r.choice([-7, 0, 7])); full[int(y - 34):, int(x - 28):int(x + 28)] = 3
    if ladder:
        _, x, _, raw = best(18, h - 40, (h / 2, h / 2 + 1), 900)
        if raw < .34: got["ladder"] = round(x)      # no real gap in the furniture, no hatch
    return i, got

def paint(job):
    i, w, h, lift, hurt, stripe, by_hand, *_ = job; cv2.setNumThreads(1); out = ROOT / f"art/rooms_hi/{i:03d}.png"
    if not by_hand:
        if i in BY_HAND: im = BY_HAND[i](S)
        else:
            fin, kit, _ = LOOKS[i]; s = Hi(i, w, h, fin, lift, hurt, stripe); s.kit(kit); s.finish_up()
            for what, lv, side, _ in hurt:
                if what == "burn": s.burn(lv, side)
                if what == "roots": s.roots(lv, side, side == 0)
                if what == "flood": s.flood(lv)
                if what == "frost": s.frost(lv)
            im = s.render(s.tint)
        Image.fromarray(im).quantize(256 if i in (11, 12, 13, 407) else 96, dither=0).save(out)
    im = Image.open(out).convert("RGB"); im.resize((w, h), Image.BOX).save(ROOT / f"art/rooms/{i:03d}.png"); return i

if __name__ == "__main__":
    ship = json.load(open(ROOT / "data/ship.json")); notes = json.load(open(ROOT / "data/rooms.json")); hist = history(ship); ask = sys.argv[1:]
    lifts = {n for l in ship["links"] if l["kind"] == "lift" for n in (l["a"], l["b"])}; (ROOT / "art/rooms_hi").mkdir(exist_ok=True); jobs = []
    for r in ship["rooms"]:
        i = r["id"]
        if i not in LOOKS: continue
        if i != 308: notes[f"{i:03d}"]["look"] = LOOKS[i][2] + "." + "".join(f" {h[3]}." for h in hist[i])
        have = (ROOT / f"art/rooms_hi/{i:03d}.png").exists(); jobs.append((i, *r["rect"][2:], i in lifts, hist[i], SYS[notes[f"{i:03d}"]["system"]], have and "--all" not in ask and str(i) not in ask, i in {n for t in ship["tubes"] for n in t["under"] + t["over"]}, r["levels"][-1] - r["rect"][1]))
    with Pool() as p: layout = dict(p.map(plan, jobs))
    layout[9] = dict(spin=dict(x=112, y=136, style="under", lead=0)); layout[414] = dict(spin=dict(x=580, y=524, style="under", lead=0))
    (ROOT / "data/layout.json").write_text("{\n" + ",\n".join(f'"{k:03d}": {json.dumps(v)}' for k, v in sorted(layout.items())) + "\n}\n")
    for k, v in layout.items(): scenes.SPIN[k] = v.get("spin")
    with Pool() as p: done = [i for i in p.imap_unordered(paint, sorted(jobs, key=lambda j: -j[1] * j[2]))]
    (ROOT / "data/rooms.json").write_text("{\n" + ",\n".join(f"{json.dumps(k)}: {json.dumps(v)}" for k, v in notes.items()) + "\n}\n"); print(len(done), "rooms ready")
