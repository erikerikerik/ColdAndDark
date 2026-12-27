"""Everything that makes a wall look built and lived with: ribs, pipes, wires, ducts, hatches and greeblies.

Pipes are ship systems, so they keep their height and colour from room to room along a deck.
Everything else is thrown down by eye-ish rules: uneven spacing, clusters, repairs, things that stop halfway."""
import math, numpy as np
STEEL, DARKER, PALE = (112, 122, 136), (66, 72, 84), (168, 178, 190)
WATER, HOT, AIR, FUEL, POWER, COOL = (74, 104, 168), (150, 62, 44), (126, 130, 132), (150, 108, 52), (60, 62, 70), (92, 150, 176)
WIRES = [(176, 52, 38), (44, 46, 54), (206, 164, 44), (52, 96, 160), (60, 130, 76), (190, 190, 186)]
RUNS = {0: (WATER, POWER, AIR), 1: (WATER, COOL, AIR), 2: (COOL, WATER, POWER), 3: (WATER, HOT, AIR), 4: (HOT, WATER, FUEL), 5: (FUEL, COOL, AIR), 6: (FUEL, POWER, HOT), 7: (COOL, POWER, AIR), 8: (AIR, WATER, POWER), 9: (AIR, POWER, WATER)}
STYLE = dict(med=((196, 206, 210), .75), home=((132, 104, 82), .62), garden=((96, 116, 92), .8), tech=((84, 98, 126), 1.0), plant=((104, 94, 86), 1.35), cargo=((118, 114, 96), 1.1), hall=((104, 112, 126), 1.2))

def dress(s, fin, n, deck, spin=None, number=(8, 18, 98, 66), dense=1.0):
    r = np.random.default_rng(n * 13 + 5); w, B = s.w, s.h - 46; body, busy = STYLE[fin]; busy *= dense; U = lambda a, b: float(r.uniform(a, b)); taken = [number]
    if spin: taken.append((spin["x"] - 26, spin["y"] - 34, spin["x"] + 26, spin["y"] + 32))
    m = dict(tex="metal", gloss=.55)
    clear = lambda a, b, c, d, gap=2.5: all(c + gap < p or a - gap > q2 or d + gap < q or b - gap > t for p, q, q2, t in taken)
    # --- reinforcement: ribs with gussets, never evenly spaced
    xs = []; x = U(4, 60)
    while x < w - 14: xs.append(x); x += U(54, 128)
    for x in xs:
        if number[0] - 12 < x < number[2] + 2 and w < 900: x = number[2] + U(3, 9)
        b = U(5.5, 9); s.box(x, 10, b, B - 8, tuple(int(v * .82) for v in body), z=1, t=3.6, bev=1.2, **m); s.groove((x + b * .32, 14), (x + b * .32, B - 2), .4, .9); s.groove((x + b * .68, 14), (x + b * .68, B - 2), .4, .9)
        for y, d in ((11, 1), (B + 1, -1)): s.poly([(x - 9, y), (x + b + 9, y), (x + b, y + 14 * d), (x, y + 14 * d)], tuple(int(v * .92) for v in body), z=1, t=4.4, bev=1, **m); s.bolts([(x - 4.5, y + 3 * d), (x + b + 4.5, y + 3 * d), (x + b / 2, y + 9 * d)], 1)
        if r.random() < .3 * busy: y = U(50, 90); s.box(x - 3, y, b + 6, U(9, 15), PALE if r.random() < .4 else body, z=1, t=5.2, bev=1, tex="paint", wear=1.3); s.bolts([(x - 1, y + 2.4), (x + b + 1, y + 2.4)], .8)
    if busy > .95 and len(xs) > 1:                                     # one brace between two ribs
        i = int(r.integers(len(xs) - 1)); a, b = xs[i] + 6, xs[i + 1]; up = r.random() < .5
        if b - a > 34 and (a > number[2] or b < number[0]): s.tube([(a, B - 6 if up else 26), (b, 26 if up else B - 6)], 3.4, tuple(int(v * .8) for v in body), z=1.4)
    # --- ship systems along the ceiling: same height and colour the length of the deck
    y = 13.5
    for k, c in enumerate(RUNS[deck]):
        d = (4.6, 3.2, 2.4)[k] * (.8 if fin in ("med", "home") else 1)
        if c == AIR: d *= 1.35
        yy = y + d / 2; y += d + 1.3
        drop = U(number[2] + 6 if w < 900 else 120, w - 12) if r.random() < .62 * busy else None
        s.tube([(0, yy), (w, yy)], d, c, z=2.4, tex="metal" if c in (AIR, POWER) else "paint", gloss=.6, wear=1.1)
        for _ in range(int(w / 95) + 1):
            q = U(4, w - 8); s.box(q, yy - d * .7, 3.2, d * 1.4, STEEL, z=3, t=d * .6, prof="round", **m)
        if drop:                                                       # leaves the run and goes somewhere
            end = U(54, 112) if r.random() < .5 else B + 6; side = drop + U(-40, 40); pts = [(drop, yy), (drop, end)]
            if end < B and 8 < side < w - 8: pts.append((side, end))
            lo, hi = min(p[0] for p in pts) - d, max(p[0] for p in pts) + d
            if clear(lo, 24, hi, end + 4, 0):
                s.tube(pts, d, c, z=2.6, tex="paint", gloss=.6, wear=1.1); s.disc(drop, yy, d * .85, STEEL, z=4, t=2.4, prof="round", **m)
                for q in pts[1:]: s.disc(q[0], q[1], d * .85, STEEL, z=4, t=2.4, prof="round", **m)
                for q in np.arange(34, end - 6, U(22, 34)): s.box(drop - d * .8, q, d * 1.6, 2.6, STEEL, z=3, t=d * .6, prof="round", **m)
                if r.random() < .5 and end > 60: v = U(40, end - 12); s.ring(drop, v, 5, 1.6, (190, 50, 36) if r.random() < .6 else (206, 164, 44), z=6, t=2, prof="round", gloss=.7); s.tube([(drop - 5, v), (drop + 5, v)], 1, STEEL, z=6)
                taken.append((lo, 24, hi, end + 4))
    top = y + 2
    # --- low duct with junction boxes, just above the skirting
    if busy > .7:
        a, b, q = U(-30, w * .3), U(w * .6, w + 40), B - U(7, 12); s.box(a, q, b - a, 5.4, tuple(int(v * .74) for v in body), z=2, t=3, bev=1, **m)
        for _ in range(int(w / 110) + 1): x = U(max(a, 4), min(b, w - 18)); s.box(x, q - 3, U(10, 16), 11, body, r=1, z=3, t=4, bev=1.2, **m); s.disc(x + 3, q, .8, [(90, 220, 110), (240, 170, 50), (200, 50, 36)][int(r.integers(3))], z=7, t=.6, prof="round", emit=1.6)
    # --- greeblies: big ones first, then small ones in what is left
    def spot(a, b, tries=26):
        for _ in range(tries):
            x, y = U(3, w - a - 3), U(top, B - b - 3)
            if clear(x, y, x + a, y + b): taken.append((x, y, x + a, y + b)); return x, y
    P = lambda k=1.0: tuple(int(min(255, v * k)) for v in body)
    kinds = ["vent", "hatch", "jbox", "open", "gauges", "patch", "ribbed", "label", "coil", "slots"]
    for i in range(int((w * s.h / 56320) ** .8 * 15 * busy)):
        k = kinds[int(r.integers(len(kinds)))]; big = i < 6 * (w / 320); a, b = (U(20, 36), U(16, 34)) if big else (U(7, 17), U(6, 15)); p = spot(a, b)
        if not p: continue
        x, y = p; c = P(U(.72, 1.2))
        if k == "vent":
            s.box(x, y, a, b, c, r=1, z=2, t=2.6, bev=.9, **m)
            for q in np.arange(y + 3, y + b - 2.4, 2.8): s.box(x + 2.6, q, a - 5.2, 1.5, (20, 22, 26), rel=True, t=-1.6, bev=.4)
        elif k == "hatch":
            s.box(x, y, a, b, c, r=2, z=2, t=2.2, bev=.9, tex="paint", wear=1.2); s.box(x + 2, y + 2, a - 4, b - 4, P(U(.8, 1.1)), r=1.4, rel=True, t=1, bev=.6, tex="paint", wear=1); s.bolts([(x + u, y + v) for u in (1.6, a - 1.6) for v in (1.6, b - 1.6)], .7)
            if a > 14: s.tube([(x + a * .3, y + b * .6), (x + a * .7, y + b * .6)], 1.4, PALE, z=6)
        elif k == "jbox":
            s.box(x, y, a * .8, b, c, r=1, z=2, t=5, bev=1.4, **m); s.disc(x + 3, y + 3, .8, [(90, 220, 110), (240, 170, 50)][int(r.integers(2))], z=7, t=.5, emit=1.8)
            for _ in range(int(r.integers(1, 4))): u = x + U(3, a * .8 - 2); s.cable(u, y + 1, u + U(-26, 26), top - 6, U(-3, 5), U(.8, 1.4), WIRES[int(r.integers(6))], z=3.4)
        elif k == "open":                                              # panel is off, guts showing
            s.box(x, y, a, b, c, z=2, t=1.6, bev=.6, **m); s.box(x + 1.6, y + 1.6, a - 3.2, b - 3.2, (18, 19, 24), rel=True, t=-3, bev=.8)
            for _ in range(int(a / 3)): u, v = U(x + 2, x + a - 2), U(x + 2, x + a - 2); s.tube([(u, y + 2), (u + U(-2, 2), y + b * .5), (v, y + b - 2)], U(.6, 1.1), WIRES[int(r.integers(6))], z=1)
            if big: s.cable(x + a * .4, y + b - 3, x + a * .4 + U(-12, 14), y + b + U(5, 16), U(2, 6), .9, WIRES[int(r.integers(6))], z=4)
        elif k == "gauges":
            for q in range(max(1, int(a / 9))): u = x + 4 + q * 9; s.disc(u, y + 4.4, 3.8, STEEL, z=2, t=2.6, bev=.8, **m); s.disc(u, y + 4.4, 2.8, (222, 220, 206), z=4.6, t=.3, bev=.3); t = U(2.4, 6.6); s.tube([(u, y + 4.4), (u + 2.2 * math.cos(t), y + 4.4 + 2.2 * math.sin(t))], .45, (190, 40, 30), z=5)
        elif k == "patch": s.poly([(x, y), (x + a * .8, y + 1), (x + a, y + b * .3), (x + a * .96, y + b), (x + 1, y + b * .94)], (118, 112, 106), z=1.4, t=1.6, bev=.5, tex="rust", gloss=.5); s.bolts([(x + u, y + v) for u in (2, a * .5, a - 2.4) for v in (2.4, b - 2.2)], .7)
        elif k == "ribbed": [s.box(x + q, y, 2.2, b, c, z=2, t=2.6, prof="round", **m) for q in np.arange(0, a - 2, 3.4)]
        elif k == "label": s.box(x, y, min(a, 15), min(b, 7), [(214, 206, 176), (206, 164, 44), (190, 60, 44)][int(r.integers(3))], z="on", t=.25, wear=1.5); [s.groove((x + 1.6, y + 1.8 + q * 1.6), (x + U(4, min(a, 15) - 1.4), y + 1.8 + q * 1.6), .35, .1, .35) for q in range(3)]
        elif k == "coil":
            q = min(a, b) / 2; s.ring(x + q, y + q, q - 1, 1.6, WIRES[int(r.integers(6))], z=2.4, t=1.8, prof="round"); s.ring(x + q, y + q, q - 2.7, 1.5, WIRES[int(r.integers(6))], z=2.6, t=1.8, prof="round"); s.box(x + q - 1.2, y - 1, 2.4, 3, STEEL, z=4, t=2, **m)
        else: s.box(x, y, a, b, c, z=2, t=3, bev=.9, **m); [s.box(x + 2 + q * 3.6, y + 2.4, 1.8, b - 4.8, (22, 24, 30), rel=True, t=-1.4, bev=.4) for q in range(max(1, int((a - 3) / 3.6)))]
    # --- wires: clipped in bundles, sagging between clips, each a different length
    for _ in range(max(1, int(2.4 * busy * w / 320))):
        x, y, c = U(-20, w * .7), U(top - 2, B * .62), []
        while x < w + 10 and len(c) < 7: c.append((x, y)); x += U(24, 64); y += U(-9, 11)
        if any(number[0] - 6 < p[0] < number[2] + 6 and p[1] < number[3] + 4 for p in c): continue
        for k in range(int(r.integers(2, 5))):
            col, off = WIRES[int(r.integers(6))], k * 1.25; stop = len(c) - int(r.integers(0, 2))
            for p, q in zip(c[:stop], c[1:stop]): s.cable(p[0], p[1] + off, q[0], q[1] + off, U(2, 6), U(.7, 1.15), col, z=4.4)
        for p in c: s.box(p[0] - 1.1, p[1] - 1.6, 2.2, 7, STEEL, z=5, t=2, bev=.5, **m)
    # --- the hand wheel's own feed: conduit up to the ceiling, a box where it joins
    if spin:
        x, y = spin["x"] + spin["lead"], spin["y"] - 22; up = x; path = [(x, y + 8)]
        if number[0] - 8 < x < number[2] + 8 and y > number[3]:            # step sideways so the feed never crosses the room number
            up = number[2] + 9 if x > (number[0] + number[2]) / 2 or number[0] < 20 else number[0] - 12; bend = min(y, number[3] + U(5, 16)); path += [(x, bend), (up, bend)]
        path.append((up, 17)); s.tube(path, 3, (66, 70, 80), z=4); s.tube([(p + 3.2, q - 3.2 * (0 < i < len(path) - 1)) for i, (p, q) in enumerate(path)], 1.3, (190, 52, 38), z=4.4); s.box(up - 4, 13, 12, 9, (168, 52, 36), r=1, z=5, t=4, bev=1.2, wear=1.2)
        for q in np.arange(30, path[-2][1] - 4, U(15, 21)): s.box(up - 2.6, q, 8.4, 2.6, STEEL, z=6, t=2, bev=.6, **m)
