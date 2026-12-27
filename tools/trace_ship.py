#!/usr/bin/env python3
"""Traces art/4k_ship.jpg (the master drawing) into data/ship.json.

Every white cell in the drawing becomes one room and the black silhouette becomes the hull.
The only rooms laid out by hand are the ones Erik added later: see "rooms added since the drawing". Redraw the JPG, run this again, and the
ship follows. data/rooms.json (names and notes) is never touched by this script.

    pip install numpy opencv-python
    python3 tools/trace_ship.py
"""
import json, pathlib, sys
import cv2, numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
S = 1.5          # game px per drawing px. A 27px figure in the drawing = a 40px character.
G = 8            # everything snaps to an 8px grid
FRAME = 222.5    # drawing px from one room to the next, bow to stern
DECK0, DECK = 1324, 122.0   # centre of deck 1, and deck pitch, in drawing px
POD = (4703, 761, 286, 215) # the painted command pod (not white, so not auto-detected)

TUBE = 40        # extra height between every other deck, for the Jefferies tubes
TUBE_AT = [1503, 1747, 1991, 2245]   # where those gaps are in the drawing: under decks 2, 4, 6 and 8
tubes_above = lambda deck: max(0, (deck - 1) // 2)
warp = lambda y: y * S + TUBE * sum(y > t for t in TUBE_AT)   # drawing y -> game y

snap = lambda v: int(round(v * S / G)) * G
img = cv2.imread(str(ROOT / "art/4k_ship.jpg"), 0)
H, W = img.shape

# ---- rooms -------------------------------------------------------------------
white = (img > 243).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(white, connectivity=4)
found = []
for i in range(1, n):
    x, y, w, h, a = (int(v) for v in st[i])
    if a < 10000 or a > 1_000_000:          # specks / the page background
        continue
    found.append((x, y, w, h, i))
found.append((*POD, 0))
bow = max(x + w for x, y, w, h, _ in found)

rooms = []
for x, y, w, h, i in found:
    std = abs(w - 217) < 8 and abs(h - 116) < 8
    big = h > 300
    # deck you stand on: big rooms count from their main floor, except the wedge (hangs down)
    shape = "rect"
    if i == 0:                shape = "pod"
    elif w == h or abs(w/h - 1.12) < .02 and w < 200: shape = "round"
    elif w == 650:            shape = "dome"
    elif w == 664:            shape = "wedge"
    cy = {"dome": 1563, "wedge": 1808}.get(shape, y + h - 58 if big else y + h / 2)
    deck = 0 if shape == "pod" else int(round((cy - DECK0) / DECK)) + 1
    frame = int((bow - (x + w / 2)) // FRAME) + 1
    r = dict(id=deck * 100 + frame, deck=deck, frame=frame, shape=shape, src=[x, y, w, h])
    up = tubes_above(deck) * TUBE
    X, Y = snap(x), snap(y) + up
    r["rect"] = [X, Y, 320, 176] if std else [X, Y, snap(x + w) - X, snap(y + h) + up - Y]
    if big and shape != "wedge": r["rect"][1] = snap(y); r["rect"][3] = snap(y + h) + TUBE - snap(y)   # these two span a tube gap, so they grow
    if shape in ("dome", "wedge"):
        cs, _ = cv2.findContours((lab == i).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        p = cv2.approxPolyDP(max(cs, key=len), 2.0, True)[:, 0]
        r["poly"] = [[int(round(a * S)), int(round(warp(b) if shape == "dome" else b * S + up))] for a, b in p]
    elif shape == "round":
        cx, cyy = (x + w / 2) * S, (y + h / 2) * S + up
        r["poly"] = [[round(cx + w * S / 2 * np.cos(t)), round(cyy + h * S / 2 * np.sin(t))]
                     for t in np.linspace(0, 2 * np.pi, 48, endpoint=False)]
    rooms.append(r)

ids = [r["id"] for r in rooms]
dup = sorted({i for i in ids if ids.count(i) > 1})
if dup: sys.exit(f"two rooms share a number: {dup}")
rooms.sort(key=lambda r: r["id"])

# rooms must keep at least one grid step of wall between them after snapping
for _ in range(20):
    moved = False
    for a in rooms:
        for b in rooms:
            if a is b or "poly" in a or "poly" in b: continue
            ax, ay, aw, ah = a["rect"]; bx, by, bw, bh = b["rect"]
            ox = min(ax + aw, bx + bw) - max(ax, bx); oy = min(ay + ah, by + bh) - max(ay, by)
            if ox > -G and oy > 0 and ax < bx:  b["rect"][0] += G; moved = True
            elif oy > -G and ox > 0 and ay < by: b["rect"][1] += G; moved = True
    if not moved: break
else: sys.exit("rooms still touch after nudging")

# ---- rooms added since the drawing, all inside its outline ---------------------
def added(id, shape, x, y, w, h, levels):
    rooms.append(dict(id=id, deck=id // 100, frame=id % 100, shape=shape, src=[round(x / S), round(y / S), round(w / S), round(h / S)], rect=[x, y, w, h], floors=levels))
a, b = (next(r for r in rooms if r["id"] == i) for i in (407, 408))       # 407 + 408 = one mess hall, taller than its neighbours
x, floor_y = b["rect"][0], a["rect"][1] + a["rect"][3]; rooms.remove(a); rooms.remove(b)
added(407, "rect", x, floor_y - 216, a["rect"][0] + a["rect"][2] - x, 216, [floor_y])
CMD = snap(890)                                                             # the floor of the command pod; the tower rooms line up with it
added(11, "rect", 6656, CMD - 176, 384, 176, [CMD])                         # captain's quarters, between the pod and the neck
added(12, "stack", 6344, CMD - 176, 288, 176 * 5, [CMD + 176 * k for k in range(5)])   # science deck: five floors, the whole neck
added(13, "rect", 5888, CMD - 176, 440, 176, [CMD])                         # captain's mess, aft of the neck
rooms.sort(key=lambda r: r["id"])
R = {r["id"]: r for r in rooms}

# ---- hull --------------------------------------------------------------------
# solid black = hull; the soft grey glow behind it is shading, not structure
gw, gh = int(np.ceil(W * S / G)), int(np.ceil((H * S + TUBE * len(TUBE_AT)) / G))
hull = (img < 60).astype(np.uint8)
for x, y, w, h, i in found: hull[y - 6:y + h + 6, x - 6:x + w + 6] |= (
    np.ones((h + 12, w + 12), np.uint8) if R and i == 0 or (w, h) not in ((650, 438), (664, 485)) and abs(w-h) > 20
    else cv2.dilate((lab == i).astype(np.uint8), np.ones((13, 13)))[y - 6:y + h + 6, x - 6:x + w + 6])
hull = cv2.morphologyEx(hull, cv2.MORPH_CLOSE, np.ones((9, 9)))
rows = np.interp(np.arange(int(H * S + TUBE * len(TUBE_AT))), [warp(y) for y in range(H)], np.arange(H)).astype(int)
hull = cv2.resize(hull[rows].astype(np.float32), (gw, gh), interpolation=cv2.INTER_AREA)
hull = cv2.medianBlur((hull > .5).astype(np.uint8), 5)   # irons out brush scallops
n2, l2, s2, _ = cv2.connectedComponentsWithStats(hull, connectivity=4)
main = 1 + int(np.argmax(s2[1:, 4])); hull = (l2 == main).astype(np.uint8)
for r in rooms:                              # never let snapping poke a room through the skin
    if "poly" in r: continue
    x, y, w, h = (v // G for v in r["rect"]); hull[y - 1:y + h + 1, x - 1:x + w + 1] = 1
runs = []
for y in range(gh):
    row = np.flatnonzero(np.diff(np.r_[0, hull[y], 0]))
    runs += [[y, int(a), int(b)] for a, b in zip(row[::2], row[1::2])]
xs = np.flatnonzero(hull.any(0)); ys = np.flatnonzero(hull.any(1))

# ---- where you can stand, and how you get between rooms ------------------------
floor = lambda r: r["rect"][1] + r["rect"][3]
for r in rooms: r["levels"] = r.pop("floors", None) or ([floor(r)] if r["shape"] == "rect" else [])
dome = next(r for r in rooms if r["shape"] == "dome"); wedge = next(r for r in rooms if r["shape"] == "wedge")
pod = next(r for r in rooms if r["shape"] == "pod"); hall = next(r for r in rooms if r["shape"] == "rect" and r["rect"][3] > 400)
pod["levels"] = [snap(890)]; dome["levels"] = [floor(dome)]; hall["levels"] = [floor(hall)]
links = []
def door(a, b, x, y): links.append(dict(kind="door", a=a["id"], b=b["id"], x=x, y=y))
for a in rooms:
    for b in rooms:
        ax, ay, aw, ah = a["rect"]; bx, by, bw, bh = b["rect"]
        gap = bx - (ax + aw)
        if a is b or not 0 <= gap <= 48: continue
        special = [r for r in (a, b) if r["shape"] != "rect" or r is hall]
        if special:
            s = special[0]; o = b if s is a else a; fy = floor(o)
            top, bot = s["rect"][1], floor(s)
            if len(special) == 1 and top + 100 < fy <= bot + G:
                fy = floor(o)
                if bot - fy < 2 * G and s["shape"] != "round": fy = floor(s)
                if all(abs(fy - v) > 40 for v in s["levels"]): s["levels"].append(fy)
                door(a, b, ax + aw, floor(o))
        elif abs(floor(a) - floor(b)) <= 2 * G:
            door(a, b, ax + aw, floor(a))

cand = []
for a in rooms:
    for b in rooms:
        ax, ay, aw, ah = a["rect"]; bx, by, bw, bh = b["rect"]
        gap = by - (ay + ah); ov = min(ax + aw, bx + bw) - max(ax, bx)
        if a is not b and 0 <= gap <= 88 and ov >= 64 and a["shape"] != "pod":
            cand.append((a["id"], b["id"], max(ax, bx) + ov // 2))
par = {r["id"]: r["id"] for r in rooms}
def root(i):
    while par[i] != i: i = par[i]
    return i
for l in links: par[root(l["a"])] = root(l["b"])
# main lift shafts: one through the bow block, one down the middle, one aft
SPINE = [snap(6217 + 108), snap(4436 + 108), snap(2131 + 108)]
def lift(a, b, x): links.append(dict(kind="lift", a=a, b=b, x=x)); par[root(a)] = root(b)
rest = []
for a, b, x in cand: (lift(a, b, x) if any(abs(x - s) < 24 for s in SPINE) else rest.append((a, b, x)))
for a, b, x in rest:
    if root(a) != root(b): lift(a, b, x)
# passages that run through solid hull in the drawing
def near(x, y): return next(r["id"] for r in rooms if r["src"][0] <= x < r["src"][0]+r["src"][2] and r["src"][1] <= y < r["src"][1]+r["src"][3])
neck = (near(1300, 1700), near(1700, 1700))
links.append(dict(kind="tunnel", a=neck[0], b=neck[1], x=R[neck[0]]["rect"][0] + 320, y=floor(R[neck[0]]))); par[root(neck[0])] = root(neck[1])
for r in rooms:                              # tall rooms get a ramp/lift between their own levels
    r["levels"] = sorted(set(r["levels"]))
    x0, _, w0, _ = r["rect"]
    x = x0 + w0 - 96 if r is dome else x0 + w0 // 2 if r["shape"] == "stack" else x0 + 72
    for t, b in zip(r["levels"], r["levels"][1:]): links.append(dict(kind="inner", a=r["id"], b=r["id"], x=x, y0=t, y1=b))
groups = {root(i) for i in par}

# ---- Jefferies tubes: crawlways in the tall gaps, with hatches up and down ------------
tubes = []
std = [r for r in rooms if r["shape"] in ("rect", "round", "wedge") and r is not hall]
for g, below in enumerate((3, 5, 7, 9)):
    over = sorted((r for r in std if r["deck"] == below - 1), key=lambda r: r["rect"][0])
    under = sorted((r for r in std if r["deck"] == below), key=lambda r: r["rect"][0])
    if not over or not under: continue
    top = max(floor(r) for r in over if r["shape"] == "rect"); y = top + 8 + 32         # crawl floor
    y = min(y, min(r["rect"][1] for r in under) - 8)
    # a run is hull with nothing big in the way; the tree room and the reactor hall cut the upper one
    row = hull[(y - 16) // G].copy()
    for b in [r for r in rooms if r["shape"] in ("dome", "round") or r is hall]:
        x, t, w, h = b["rect"]
        if t < y < t + h: row[x // G - 1:(x + w) // G + 1] = 0
    e = np.flatnonzero(np.diff(np.r_[0, row, 0]))
    for a, b in zip(e[::2], e[1::2]):
        a, b = int(a) * G + 24, int(b) * G - 24
        touch = [r for r in over + under if r["rect"][0] < b - 60 and r["rect"][0] + r["rect"][2] > a + 60]
        if len(touch) < 2: continue
        a = max(a, min(r["rect"][0] for r in touch) + 16); b = min(b, max(r["rect"][0] + r["rect"][2] for r in touch) - 16)
        mid = sorted(floor(r) for r in touch if r in over)                                              # stop short of an end room that hangs too low to crawl under
        while mid and touch and (e0 := min(touch, key=lambda r: r["rect"][0])) in over and floor(e0) > mid[len(mid) // 2] + 12: touch.remove(e0); a = e0["rect"][0] + e0["rect"][2] + 16
        o, u = [r for r in touch if r in over and r["shape"] == "rect"], [r for r in touch if r in under]      # snug in the real gap between these rooms
        ty = min((max(floor(r) for r in o) + 34) if o else 10**6, (min(r["rect"][1] for r in u) - 6) if u else 10**6)
        tubes.append(dict(id=f"J{len(tubes) + 1}", deck=below - 1, x0=a, x1=b, y=ty, top=ty - 32, over=[r["id"] for r in touch if r in over], under=[r["id"] for r in touch if r in under]))
out = dict(scale=S, grid=G, size=[gw * G, gh * G], hull_box=[int(xs[0]) * G, int(ys[0]) * G, int(xs[-1] - xs[0] + 1) * G, int(ys[-1] - ys[0] + 1) * G],
           rooms=rooms, links=links, tubes=tubes, hull_runs=runs)
(ROOT / "data/ship.json").write_text(json.dumps(out, separators=(",", ":")).replace('{"id"', '\n{"id"').replace('{"kind"', '\n{"kind"').replace('{"id": "J', '\n{"id": "J').replace('{"id":"J', '\n{"id":"J'))
k = lambda t: sum(l["kind"] == t for l in links)
print(f"{len(rooms)} rooms, {k('door')} doors, {k('lift')} lifts, hull {out['hull_box'][2]}x{out['hull_box'][3]}px, reachable groups: {len(groups)}")
if len(groups) > 1: 
    for g in groups: print([i for i in par if root(i) == g][:12])
