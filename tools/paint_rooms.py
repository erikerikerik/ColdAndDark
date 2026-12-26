#!/usr/bin/env python3
"""Paints one picture per room into art/rooms/NNN.png.

A room looks the way it does for two reasons only:
  1. what it is for   -> its wall finish and its furniture (LOOKS below)
  2. what happened    -> burn, roots, water or frost, worked out from how close it is to the cause

Repaint any PNG by hand and it is safe: this script skips files that already exist.
    python3 tools/paint_rooms.py            # only missing rooms
    python3 tools/paint_rooms.py 104 312    # repaint these
    python3 tools/paint_rooms.py --all      # repaint everything (overwrites hand work)
"""
import json, math, pathlib, random, sys
from PIL import Image, ImageDraw
ROOT = pathlib.Path(__file__).resolve().parent.parent
K, STEEL, LITE, WARN, WHITE = (10, 12, 16), (72, 82, 96), (138, 151, 168), (201, 162, 39), (222, 230, 238)
CY, RED, GRN, BLU, AMB, MAG = (0, 200, 224), (214, 52, 34), (54, 176, 72), (84, 98, 226), (240, 170, 50), (196, 70, 200)
# finish: wall, shade, trim, skirting, floor
FIN = dict(
    hall=((42, 47, 56), (30, 34, 41), (84, 93, 106), (58, 65, 76), (42, 47, 56)),
    med=((112, 128, 138), (90, 106, 117), (170, 190, 200), (78, 92, 104), (98, 112, 122)),
    home=((84, 68, 58), (68, 54, 47), (128, 100, 78), (60, 46, 42), (92, 52, 46)),
    garden=((56, 74, 62), (43, 58, 50), (104, 128, 98), (58, 54, 44), (72, 62, 48)),
    tech=((30, 38, 54), (22, 28, 41), (66, 88, 122), (36, 46, 64), (30, 36, 48)),
    plant=((58, 52, 48), (43, 39, 37), (104, 90, 76), (50, 46, 44), (54, 50, 47)),
    cargo=((66, 66, 56), (52, 52, 45), (108, 106, 88), (54, 52, 44), (60, 58, 50)))

LOOKS = {}
for row in '''101|tech|lens|A lens the size of a truck. Nothing else fits
102|med|empty|Wake-up room. Kept clear for the pods and the med bed
103|med|pods 5 11101|Five pods for five passengers. One lamp is out
104|med|surgery|White tile, one operating bed, the med robot's dock
105|med|pods 6 010010|Crew pods. Most hang open
106|garden|overlook|Bench facing the tree
110|garden|overlook2|Hammock facing the tree
111|hall|lift bearing|Lift lobby under the ring bearings
113|tech|radio|Radio wall and one worn chair
202|med|chillers|Coolant bottles for the cryo bays
203|plant|breakers 3|Breakers for the cryo bays only
204|med|shelves|Floor to ceiling drug shelves
205|med|ward|Three beds with curtains
206|garden|planters|Planter boxes along the balcony door
210|garden|planters2|Climbing frames along the balcony door
211|hall|lift drum|Cable drum for the tower lift
212|hall|lift arrows|The way up to the command pod
213|tech|charts|Paper charts on every wall
216|tech|antenna|Foot of the big antenna
302|home|captain|One bed, one desk, a locked safe
303|home|bunks 2 blue|Two officers, tidy
304|home|bunks 3 toys|Passengers. One of them brought toys
305|home|bunks 2 cases|Passengers who never unpacked
306|garden|potting|Potting bench and grow lights
308|garden|grove|x
310|home|mess|Long tables for seventeen
311|home|galley|Stoves, hood, hanging pans
312|home|bunks 2 posters|Flight crew. Posters and a guitar
313|home|bunks 3 tools|Mechanics. Tools live in the beds
316|tech|desk window|Control desk with a window into 414
317|plant|breakers 5|The main switchboard
318|plant|cells ok|Battery racks, working
319|plant|cells burnt|Battery racks, cooked
320|plant|fans|Air scrubber fans
321|plant|valves 5|Coolant splits here, so it is all valves
322|tech|monitors|One screen for every engine part
323|plant|injectors|Fuel injectors in a row
325|tech|racks 4|Thrust computer
326|plant|struts|Crawl space. Ribs of the hull showing
328|plant|housing|Drive casing fills the room
403|tech|gauges|Air and heat gauges for the bow
404|plant|filters|Water filter columns
405|home|washers|Washers and a line of clothes
406|plant|boiler|One fat boiler
407|garden|soil|Soil beds under the tree
408|garden|basin|The tree drinks here
409|garden|feed|Nutrient tanks for the roots
410|cargo|bench|Workbenches, vices, a half-fixed drone
411|hall|lift signs|Main junction. Signs to everywhere
412|cargo|fabricator|The printer that can make space legs
413|cargo|toolwall|Tool outlines painted on the wall
416|hall|cart|A rail cart, because the walk aft is a quarter of a kilometre
417|plant|coils|Three transformer coils
418|cargo|racks|Small parts in labelled bins
419|cargo|habitat|Curved panels for the broken habitat
420|plant|pumps 2|Second coolant pump
421|hall|lift trolley|Tool rail and trolley. Mechanics wait here
423|plant|shaft|The drive shaft runs the full length
425|plant|bulkhead r|Pressure door, stern side
426|plant|bulkhead l|Pressure door, bow side
427|plant|levers|Four hand levers and a seat
428|plant|nozzle|Looking up the main drive
504|cargo|dropbay|Shuttle on a crane
506|tech|desk crane|Crane controls
507|cargo|crates 1|Food crates
508|cargo|crates 2|Drums and barrels
509|cargo|crates 3|Netted freight
510|cargo|suits|Six suit lockers, two empty
511|hall|lift notice|Notice board and a freight trolley, for the cargo crews
512|cargo|robots|Drone cradles
513|cargo|scrap|Scrap heaps and a shredder
514|plant|sump|Bottom of the coolant loop. Always wet
515|plant|tanks 3 blue|Spare coolant
516|plant|pumps 3|Fuel pumps
517|plant|bigtank ok|Fuel tank
518|plant|bigtank burst|The tank that blew. Everything started here
519|plant|bigtank dent|Fuel tank, caved in on one side
520|plant|valves 4|Fuel valves
521|hall|lift pipes|Fuel and coolant lines cross behind the lift
522|plant|struts|Ribs and a hatch to the nacelle
526|plant|ducts|Warm-air ducts for the drive, no longer warm
610|plant|generator|A loud old generator
611|hall|lift locker|Fire and first-aid lockers, because the generator is next door
612|plant|cells fuel|Fuel cell stacks
613|cargo|plates|Hull plates and sealant
623|plant|thruster 1|Steering thruster, hot end
710|tech|gyro|Three rings that hold the ship's heading
711|tech|core|The nav computer
712|tech|racks 5|Locked data racks
723|plant|thruster 2|Steering thruster nozzle
811|hall|hatchway|Narrow neck down to the docks
910|cargo|dockring|Docking ring, nobody on the other side
911|cargo|airlock|Outer door
912|cargo|escape|Six escape pod hatches. Four are gone'''.split("\n"):
    i, fin, kit, why = row.split("|"); LOOKS[int(i)] = (fin, kit, why)

class Room:
    def __init__(s, n, w, h, fin, lift):
        s.n, s.w, s.h, s.lift = n, w, h, lift
        s.c = FIN[fin]; s.fin = fin; s.r = random.Random(n)
        s.im = Image.new("RGB", (w, h), s.c[0]); s.d = ImageDraw.Draw(s.im); s.F = h - 12
        s.finish()
    # ---- small tools
    def box(s, x, y, w, h, c, edge=True):
        s.d.rectangle((x, y, x + w - 1, y + h - 1), fill=K if edge and min(w, h) > 4 else c)
        if edge and min(w, h) > 4:
            s.d.rectangle((x + 2, y + 2, x + w - 3, y + h - 3), fill=c)
            s.d.line((x + 2, y + 2, x + w - 3, y + 2), fill=tuple(min(255, v + 34) for v in c))
            s.d.line((x + 2, y + h - 3, x + w - 3, y + h - 3), fill=tuple(int(v * .7) for v in c))
    def disc(s, x, y, r, c, ring=None): s.d.ellipse((x - r, y - r, x + r, y + r), fill=c, outline=ring or K, width=2)
    def screen(s, x, y, w, h, c=CY, on=True):
        s.box(x, y, w, h, (16, 26, 36))
        for k in range(y + 6, y + h - 4, 5): s.d.line((x + 5, k, x + 5 + s.r.randrange(4, max(5, w - 10)), k), fill=c if on else (44, 54, 64))
    def lamp(s, x, y, c): s.d.rectangle((x, y, x + 3, y + 3), fill=c)
    def pipe(s, y, c, t=8, x0=0, x1=None):
        x1 = s.w if x1 is None else x1
        s.d.rectangle((x0, y, x1, y + t), fill=K); s.d.rectangle((x0, y + 1, x1, y + t - 1), fill=c); s.d.line((x0, y + 2, x1, y + 2), fill=tuple(min(255, v + 40) for v in c))
        for x in range(x0 + 20, x1, 70): s.box(x, y - 2, 8, t + 5, STEEL)
    def tank(s, x, y, w, c):
        s.d.rounded_rectangle((x, y, x + w, s.F), 8, fill=K); s.d.rounded_rectangle((x + 2, y + 2, x + w - 2, s.F - 2), 7, fill=c)
        s.d.rectangle((x + 5, y + 10, x + 7, s.F - 12), fill=tuple(min(255, v + 46) for v in c))
        for k in range(y + 22, s.F - 8, 26): s.d.line((x + 2, k, x + w - 2, k), fill=tuple(int(v * .6) for v in c))
    def spots(s, n, x0=128, x1=308, wide=0):
        """n even places for furniture, clear of the number and the lift shaft."""
        ok = [(x0, 134), (186, x1)] if s.lift else [(x0, x1)]
        a, b = ok[-1]; return [int(a + (b - a) * (k + .5) / n) for k in range(n)]
    # ---- reason 1a: wall finish
    def finish(s):
        a, b, trim, skirt, floor = s.c; d, w, h = s.d, s.w, s.h
        for y in range(0, h, 2):
            for x in range((y // 2) % 2 * 2, w, 4):
                if s.r.random() < y / h * .7: d.point((x, y), fill=b)
        if s.fin == "hall":
            for x in range(10, w - 60, 104):
                o = [(x+14,26),(x+78,26),(x+92,40),(x+92,90),(x+78,104),(x+14,104),(x,90),(x,40)]; d.polygon(o, fill=b, outline=trim)
        if s.fin == "med":
            for x in range(0, w, 20): d.line((x, 12, x, h - 46), fill=b)
            for y in range(12, h - 46, 20): d.line((0, y, w, y), fill=b)
            d.rectangle((0, h - 64, w, h - 60), fill=(70, 150, 160))
        if s.fin == "home":
            for x in range(0, w, 16): d.line((x, h - 86, x, h - 34), fill=b)
            d.rectangle((0, h - 90, w, h - 86), fill=trim)
        if s.fin == "garden":
            for x in range(0, w, 32): d.rectangle((x, 12, x + 3, h - 34), fill=b)
            d.rectangle((0, 12, w, 18), fill=(196, 214, 150))
        if s.fin == "tech":
            for x in range(0, w, 40): d.rectangle((x, 12, x + 1, h - 34), fill=b); d.point((x + 6, 18), fill=trim)
            d.rectangle((0, h - 40, w, h - 38), fill=(50, 90, 170))
        if s.fin == "plant":
            for x in range(0, w, 54): d.rectangle((x, 0, x + 9, h), fill=b); d.line((x, 0, x, h), fill=trim)
            s.pipe(14, (92, 78, 64), 7); s.pipe(25, (70, 74, 84), 5)
        if s.fin == "cargo":
            for x in range(0, w, 10): d.line((x, 12, x, h - 34), fill=b, width=3)
            for x in range(-10, w, 20): d.polygon([(x, h - 40), (x + 10, h - 40), (x + 4, h - 34), (x - 6, h - 34)], fill=WARN)
        d.rectangle((0, 0, w, 9), fill=K); d.rectangle((0, 10, w, 11), fill=trim)
        d.rectangle((0, h - 34, w, h - 19), fill=skirt); d.rectangle((0, h - 19, w, h), fill=floor); d.line((0, h - 19, w, h - 19), fill=trim)
        d.line((0, h - 12, w, h - 12), fill=b); d.line((0, h - 6, w, h - 6), fill=b)
    # ---- reason 1b: furniture
    def kit(s, spec):
        name, *a = spec.split()
        if name == "lift": name, a = (a or ["empty"])[0], []
        getattr(s, "k_" + name)(*a)
    def k_empty(s): 
        x = 214; s.box(x, 112, 78, 8, WHITE); s.box(x, 104, 16, 8, WHITE); s.box(x + 10, 120, 6, s.F - 120, STEEL); s.box(x + 60, 120, 6, s.F - 120, STEEL); s.box(x + 2, 120, 74, 5, RED, False)
        s.d.line((x + 40, 12, x + 40, 28), fill=K, width=3); s.d.pieslice((x + 18, 20, x + 62, 44), 180, 360, fill=LITE)
    def k_pods(s, n, on):
        art = Image.open(ROOT / "art/cryo_pods.png"); one, full = art.crop((0, 0, 52, 117)), art.crop((56, 0, 114, 117))
        for x, lit in zip(s.spots(int(n), 122, 318), on):
            p = (full if lit == "1" else one).resize((29, 62), Image.NEAREST); s.im.paste(p, (x - 14, s.F - 66), p)
            s.lamp(x - 2, s.F - 76, GRN if lit == "1" else RED); s.d.line((x, 12, x, s.F - 78), fill=K, width=3)
    def k_surgery(s):
        s.box(150, 118, 84, 10, WHITE); s.box(184, 128, 14, s.F - 128, LITE); s.d.arc((146, 60, 240, 160), 180, 360, fill=WHITE, width=7); s.lamp(190, 62, CY)
        s.box(258, 84, 44, s.F - 84, STEEL); s.d.ellipse((268, 92, 292, 116), fill=WHITE, outline=K); s.lamp(278, 102, CY); s.box(272, 118, 16, 26, WHITE); s.screen(20, 112, 44, 26)
    def k_ward(s):
        for x in (134, 200, 262): s.box(x, 126, 46, 8, WHITE); s.box(x, 118, 12, 8, WHITE); s.box(x + 4, 134, 4, s.F - 134, STEEL); s.box(x + 38, 134, 4, s.F - 134, STEEL); s.d.line((x - 6, 40, x + 50, 40), fill=LITE, width=2); s.box(x - 8, 40, 14, 96, (88, 158, 164))
    def k_shelves(s):
        for y in range(34, 140, 22):
            s.box(136, y + 16, 168, 5, LITE)
            for x in range(140, 298, 9):
                if s.r.random() < .72: h = s.r.randrange(7, 15); s.d.rectangle((x, y + 16 - h, x + 5, y + 15), fill=s.r.choice([WHITE, CY, AMB, RED, GRN]))
        s.box(130, 28, 6, s.F - 28, LITE); s.box(302, 28, 6, s.F - 28, LITE)
    def k_chillers(s):
        for x in s.spots(4): s.tank(x - 15, 66, 30, (110, 170, 200)); s.d.rectangle((x - 13, 66, x + 13, 74), fill=WHITE); s.d.line((x, 34, x, 66), fill=(110, 170, 200), width=5)
        s.pipe(32, (110, 170, 200), 7, 120)
    def k_overlook(s): s._win(); s.box(170, 138, 74, 7, (128, 92, 56)); s.box(176, 145, 5, s.F - 145, K); s.box(232, 145, 5, s.F - 145, K)
    def k_overlook2(s): s._win(); s.d.arc((150, 74, 290, 142), 20, 160, fill=(196, 120, 70), width=8)
    def _win(s):
        s.box(136, 30, 168, 84, (26, 52, 40))
        for _ in range(60): x, y = s.r.randrange(142, 296), s.r.randrange(36, 106); s.d.rectangle((x, y, x + 5, y + 4), fill=s.r.choice([(36, 92, 44), (52, 128, 50), (28, 70, 40), (130, 80, 40)]))
        for x in (190, 246): s.box(x, 30, 6, 84, s.c[2])
    def _plant(s, x, y, h, c=(52, 140, 56)):
        s.d.line((x, y, x, y - h), fill=(70, 96, 46), width=2)
        for k in range(4, h, 5): s.d.rectangle((x - 5 + k % 3, y - k, x - 1, y - k + 2), fill=c); s.d.rectangle((x + 1, y - k - 2, x + 5 - k % 2, y - k), fill=c)
    def k_planters(s):
        for x in (134, 194, 254): s.box(x, 132, 50, s.F - 132, (108, 72, 48)); [s._plant(x + 8 + k * 9, 132, s.r.randrange(12, 48)) for k in range(5)]
    def k_planters2(s):
        for x in range(140, 306, 26): s.d.line((x, 30, x, s.F), fill=(128, 98, 62), width=3)
        for y in range(44, 150, 22): s.d.line((134, y, 304, y), fill=(128, 98, 62), width=2)
        for _ in range(34): s._plant(s.r.randrange(138, 302), s.r.randrange(60, s.F), 14)
    def k_potting(s): s.k_bench(); [s._plant(140 + k * 18, 118, s.r.randrange(8, 24)) for k in range(9)]; s.box(140, 36, 150, 8, (214, 120, 224)); s.d.polygon([(142, 44), (288, 44), (300, 92), (130, 92)], outline=(120, 74, 130))
    def k_soil(s):
        s.box(14, 134, w := 290, s.F - 134, (74, 50, 34))
        for _ in range(90): x, y = s.r.randrange(18, 300), s.r.randrange(138, s.F - 3); s.d.point((x, y), fill=(130, 96, 60))
        for x in (150, 206, 262): s.d.line((x, 40, x, 134), fill=(120, 84, 50), width=4)
    def k_basin(s):
        s.box(20, 126, 282, s.F - 126, STEEL); s.d.rectangle((26, 132, 295, s.F - 5), fill=(52, 84, 170)); s.d.line((26, 132, 295, 132), fill=(150, 190, 240), width=2)
        for k in range(12): x = 126 + k * 14; s.d.line((x, 10, x + s.r.randrange(-9, 9), 60, x + s.r.randrange(-14, 14), 132 + s.r.randrange(0, 18)), fill=(122, 78, 44), width=s.r.randrange(2, 6))
    def k_feed(s): [s.tank(x - 17, 74, 34, c) for x, c in zip(s.spots(4), [(96, 130, 60), (150, 120, 50), (120, 70, 60), (70, 120, 110)])]; s.pipe(56, (96, 130, 60), 6, 124)
    def k_bearing(s):
        for x in (214, 280): s.disc(x, 66, 28, STEEL); s.disc(x, 66, 18, s.c[1]); s.disc(x, 66, 8, WARN)
    def k_arrows(s): [s.d.polygon([(x, 90), (x + 18, 66), (x + 36, 90), (x + 24, 90), (x + 24, 112), (x + 12, 112), (x + 12, 90)], fill=WARN) for x in (204, 256)]
    def k_signs(s):
        for y, c, right in ((40, GRN, 1), (62, RED, 0), (84, CY, 1)): s.box(196, y, 104, 17, c); x = 286 if right else 204; s.d.polygon([(x, y + 4), (x + (8 if right else -5), y + 8), (x, y + 12)], fill=K); s.d.line((216, y + 8, 270, y + 8), fill=K, width=3)
    def k_pipes(s):
        for y, c in ((20, RED), (32, BLU), (44, WARN)): s.pipe(y, tuple(int(v * .7) for v in c), 8, 126)
        s.box(250, 124, 40, s.F - 124, STEEL); s.lamp(266, 132, AMB)
    def k_hatchway(s): s.disc(250, 96, 52, STEEL); s.disc(250, 96, 40, s.c[1]); s.disc(250, 96, 10, WARN); [s.d.line((250, 96, 250 + 38 * math.cos(a), 96 + 38 * math.sin(a)), fill=LITE, width=4) for a in (0.5, 2.6, 4.7)]
    def _chair(s, x, c=(140, 74, 50)): s.box(x, 116, 8, 30, c); s.box(x, 142, 26, 8, c); s.box(x + 10, 150, 6, s.F - 150, STEEL)
    def _desk(s, x=138, w=160): s.box(x, 128, w, 9, STEEL); s.box(x + 4, 137, 12, s.F - 137, s.c[3]); s.box(x + w - 16, 137, 12, s.F - 137, s.c[3])
    def k_radio(s):
        s._desk(150, 150)
        for k in range(4): s.box(150 + k * 38, 40, 34, 84, STEEL); s.disc(167 + k * 38, 58, 9, s.c[1], LITE); s.disc(159 + k * 38, 84, 4, AMB); s.disc(174 + k * 38, 84, 4, WHITE); s.d.line((156 + k * 38, 104, 178 + k * 38, 104), fill=GRN if k == 1 else (60, 60, 60), width=3)
        s._chair(124)
    def k_charts(s):
        for k in range(7): x, y = 130 + (k % 4) * 43, 26 + (k // 4) * 50 + s.r.randrange(6); s.box(x, y, 38, 42, (206, 194, 160)); s.d.arc((x + 6, y + 8, x + 32, y + 34), s.r.randrange(180), 330, fill=BLU, width=2); [s.d.point((x + s.r.randrange(5, 33), y + s.r.randrange(5, 37)), fill=RED) for _ in range(5)]
        s._desk(); s.box(160, 122, 90, 6, (206, 194, 160))
    def k_antenna(s):
        s.d.polygon([(210, 10), (226, 10), (262, s.F), (174, s.F)], fill=STEEL, outline=K)
        for y in range(24, s.F, 22): q = 8 + (y - 10) * .24; s.d.line((218 - q, y, 218 + q, y + 14), fill=K, width=2); s.d.line((218 + q, y, 218 - q, y + 14), fill=K, width=2)
        s.screen(270, 100, 36, 30); s.d.line((262, 20, 306, 60), fill=LITE, width=2)
    def k_desk(s, kind):
        s.box(136, 28, 168, 66, (60, 34, 16) if kind == "window" else (18, 24, 30))
        if kind == "window": s.box(196, 30, 34, 62, AMB, False); s.d.rectangle((206, 30, 218, 91), fill=(255, 240, 180))
        else: s.d.line((140, 40, 300, 40), fill=WARN, width=4); s.d.line((220, 40, 220, 70), fill=LITE, width=2); s.box(208, 70, 26, 14, WARN)
        s._desk(); [s.screen(144 + k * 38, 100, 34, 26, AMB if kind == "window" else GRN) for k in range(4)]; s._chair(106)
    def k_monitors(s):
        for k in range(12): s.screen(132 + k % 4 * 43, 26 + k // 4 * 34, 40, 30, [GRN, RED, AMB][s.r.randrange(3)], s.r.random() < .7)
        s._desk(150, 130)
    def k_gauges(s):
        for k in range(8): x, y = 146 + k % 4 * 42, 48 + k // 4 * 44; s.disc(x, y, 17, WHITE); a = s.r.uniform(2.6, 6.2); s.d.line((x, y, x + 13 * math.cos(a), y + 13 * math.sin(a)), fill=RED, width=2)
        s._desk()
    def k_racks(s, n="4"):
        if s.fin == "cargo":
            for y in range(36, 150, 24): 
                s.box(134, y + 18, 172, 5, STEEL); [s.box(138 + k * 21, y + 2, 18, 16, s.r.choice([RED, BLU, WARN, GRN, STEEL])) for k in range(8)]
            return
        for x in s.spots(int(n)):
            s.box(x - 15, 26, 30, s.F - 26, (26, 32, 44)); 
            for y in range(34, s.F - 8, 9): s.d.line((x - 10, y, x + 4, y), fill=STEEL); s.lamp(x + 7, y - 1, s.r.choice([GRN, GRN, CY, AMB, (40, 40, 50)]))
    def k_lens(s):
        x, y, r = s.w // 2, s.h // 2 - 14, 74
        for q, c in ((r, STEEL), (r - 10, K), (r - 14, (24, 50, 92)), (r - 34, (40, 88, 150)), (r - 54, (12, 20, 40))): s.disc(x, y, q, c)
        s.disc(x - 24, y - 26, 8, (190, 220, 250), (190, 220, 250)); s.d.line((x + 6, y - 60, x + 20, y - 20, x + 8, y + 10, x + 34, y + 52), fill=WHITE, width=2)
    def k_core(s):
        for x in (204, 288): s.box(x - 13, 22, 26, s.F - 22, (26, 32, 44)); [s.lamp(x - 6 + k % 2 * 8, 30 + k * 7, s.r.choice([CY, BLU, WHITE])) for k in range(17)]
        s.disc(246, 82, 25, (30, 60, 140), CY); s.disc(246, 82, 14, CY); s.disc(246, 82, 6, WHITE); s.box(238, 107, 16, s.F - 107, STEEL)
    def k_gyro(s):
        for q, c in ((66, LITE), (52, WARN), (38, CY)): s.d.ellipse((216 - q, 84 - q * (.95 if c != WARN else .4), 216 + q, 84 + q * (.95 if c != WARN else .4)), outline=K, width=9); s.d.ellipse((217 - q, 85 - q * (.95 if c != WARN else .4), 215 + q, 83 + q * (.95 if c != WARN else .4)), outline=c, width=5)
        s.disc(216, 84, 14, STEEL); s.box(206, 148, 20, s.F - 148, STEEL)
    def _bed(s, x, y, c, w=58): s.box(x, y, w, 10, c); s.box(x, y - 5, 13, 6, WHITE); s.box(x, y + 10, w, 4, (60, 44, 36))
    def k_captain(s):
        s._bed(240, 134, (60, 74, 128), 62); s.box(136, 126, 70, 8, (128, 84, 50)); s.box(140, 134, 8, s.F - 134, (96, 60, 38)); s.box(194, 134, 8, s.F - 134, (96, 60, 38)); s.d.line((156, 126, 156, 112, 168, 106), fill=WARN, width=3); s.d.polygon([(164, 104), (176, 104), (180, 114), (160, 114)], fill=(240, 214, 130))
        s.box(140, 30, 60, 46, (128, 84, 50)); [s.d.rectangle((145 + k * 6, 38 + k % 3 * 2, 149 + k * 6, 56), fill=s.r.choice([RED, BLU, GRN, WARN, WHITE])) for k in range(8)]; s.box(252, 48, 40, 40, STEEL); s.disc(272, 68, 9, LITE)
    def k_bunks(s, n, what):
        n = int(n); q = {"blue": (60, 74, 128), "toys": (196, 120, 70), "cases": (110, 110, 96), "posters": (120, 60, 120), "tools": (92, 96, 70)}[what]
        for k in range(n):
            x = 128 + k * (178 // n); [s._bed(x, y, q, 48) for y in (92, 138)]; s.box(x - 2, 80, 4, s.F - 80, STEEL); s.box(x + 46, 80, 4, s.F - 80, STEEL)
            if what == "posters": s.box(x + 4, 30, 32, 42, s.r.choice([MAG, CY, AMB])); s.d.polygon([(x + 10, 62), (x + 20, 38), (x + 30, 62)], fill=K)
            if what == "blue": s.box(x + 8, 34, 30, 34, (52, 60, 84)); s.lamp(x + 30, 50, WARN)
            if what == "cases": s.box(x + 8, 152, 26, 14, (120, 74, 44)); s.box(x + 14, 124, 24, 14, (74, 92, 110))
            if what == "tools": s.d.line((x + 10, 40, x + 34, 62), fill=LITE, width=4); s.disc(x + 11, 41, 5, LITE); s.box(x + 16, 126, 22, 10, RED)
            if what == "toys": s.d.line((x + 6, 34 + k * 4, x + 40, 34 + k * 2), fill=WHITE); [s.d.polygon([(x + 8 + j * 9, 36), (x + 15 + j * 9, 36), (x + 11 + j * 9, 46)], fill=[RED, WARN, CY, GRN][j]) for j in range(4)]
        if what == "toys": s.disc(296, 158, 7, RED); s.box(24, 146, 12, 12, WARN); s.box(38, 150, 10, 10, CY); s.box(30, 136, 10, 10, RED)
        if what == "posters": s.d.ellipse((30, 128, 50, 150), fill=(170, 96, 44), outline=K); s.d.line((40, 132, 54, 104), fill=(110, 66, 36), width=3)
    def k_mess(s):
        for x in (20, 132, 224): s.box(x, 132, 82, 7, (150, 104, 66)); s.box(x + 36, 139, 8, s.F - 139, STEEL); [s.box(x + 6 + k * 24, 126, 8, 6, WHITE) for k in range(3)]; s.box(x + 4, 150, 74, 5, (96, 62, 44))
        for x in (170, 262): s.d.line((x, 12, x, 50), fill=K, width=2); s.d.polygon([(x - 14, 62), (x + 14, 62), (x + 6, 48), (x - 6, 48)], fill=WARN)
        s.box(142, 76, 40, 30, (30, 30, 34)); s.d.line((148, 84, 172, 84), fill=WHITE); s.d.line((148, 92, 166, 92), fill=WHITE)
    def k_galley(s):
        s.box(188, 118, 116, s.F - 118, LITE); [s.box(194 + k * 37, 128, 32, 26, (40, 40, 46)) for k in range(3)]; [s.d.rectangle((200 + k * 37, 114, 218 + k * 37, 117), fill=RED if k == 1 else K) for k in range(3)]
        s.d.polygon([(204, 70), (290, 70), (276, 40), (218, 40)], fill=STEEL, outline=K); s.box(236, 10, 22, 32, STEEL)
        for k in range(4): x = 196 + k * 28; s.d.line((x, 72, x, 80), fill=K); s.disc(x, 87, 7, (74, 52, 44))
        s.box(20, 116, 80, s.F - 116, STEEL); s.box(34, 104, 24, 12, WHITE)
    def k_washers(s):
        for x in s.spots(4): s.box(x - 19, 122, 38, s.F - 122, WHITE); s.disc(x, 146, 11, (40, 60, 84), LITE)
        s.d.line((126, 40, 306, 50), fill=K, width=2); [s.d.polygon([(x, 44), (x + 18, 46), (x + 16, 78), (x + 2, 78)], fill=c) for x, c in zip(range(134, 300, 28), (RED, WHITE, BLU, AMB, MAG, WHITE))]
    def k_breakers(s, n):
        for x in s.spots(int(n)): s.box(x - 15, 40, 30, 96, STEEL); [s.d.rectangle((x - 9 + k % 2 * 11, 52 + k // 2 * 14, x - 3 + k % 2 * 11, 60 + k // 2 * 14), fill=s.r.choice([WARN, K, K, RED])) for k in range(12)]; s.d.line((x, 12, x, 40), fill=K, width=5)
        s.d.polygon([(30, 138), (44, 112), (58, 138)], fill=WARN, outline=K); s.d.line((44, 121, 44, 130), fill=K, width=2)
    def k_cells(s, kind):
        c = {"ok": WARN, "burnt": (54, 46, 42), "fuel": GRN}[kind]
        for x in s.spots(6 if kind != "fuel" else 3):
            w = 11 if kind != "fuel" else 24
            for y in range(36, 150, 38): s.box(x - w, y, w * 2, 34, c); s.box(x - 4, y - 4, 8, 5, LITE); s.lamp(x - 2, y + 24, GRN if kind == "ok" else CY if kind == "fuel" else RED)
        if kind == "burnt": [s.smoke(s.r.randrange(140, 300), s.r.randrange(50, 150), 20) for _ in range(5)]
    def k_coils(s):
        for x in s.spots(3): s.box(x - 9, 34, 18, s.F - 34, K); [s.d.rounded_rectangle((x - 24, y, x + 24, y + 7), 3, fill=(178, 98, 48), outline=K) for y in range(48, 144, 9)]; s.disc(x, 32, 9, LITE)
    def k_generator(s): s.box(138, 92, 150, s.F - 92, (150, 88, 36)); [s.box(148 + k * 18, 102, 12, 40, K) for k in range(4)]; s.disc(250, 122, 20, STEEL); s.disc(250, 122, 8, K); s.box(160, 24, 14, 70, STEEL); s.box(156, 18, 22, 10, K); s.lamp(278, 98, RED); s.box(20, 134, 34, s.F - 134, RED)
    def k_fans(s):
        for x in s.spots(3): s.box(x - 28, 52, 56, 74, STEEL); s.disc(x, 88, 25, K); [s.d.pieslice((x - 22, 66, x + 22, 110), a, a + 38, fill=LITE) for a in range(0, 360, 72)]; s.disc(x, 88, 6, GRN)
    def k_filters(s): [s.tank(x - 15, 50, 30, c) for x, c in zip(s.spots(5), [(90, 84, 60), (96, 110, 90), (80, 130, 130), (70, 130, 170), (70, 150, 210)])]; s.pipe(44, BLU, 7, 124)
    def k_boiler(s): s.d.rounded_rectangle((140, 54, 290, 156), 40, fill=(132, 62, 42), outline=K, width=3); [s.d.line((x, 56, x, 154), fill=K, width=2) for x in (180, 250)]; s.disc(216, 118, 16, K); s.disc(216, 118, 11, AMB); s.disc(216, 78, 9, WHITE); s.box(200, 10, 22, 46, STEEL); s.box(156, 154, 12, 12, K); s.box(262, 154, 12, 12, K)
    def k_valves(s, n):
        for x, c in zip(s.spots(int(n)), (BLU, BLU, RED, BLU, RED)): s.d.rectangle((x - 7, 12, x + 7, s.F), fill=K); s.d.rectangle((x - 5, 12, x + 5, s.F), fill=tuple(int(v * .7) for v in c)); y = 74 + s.r.randrange(4) * 12; s.disc(x, y, 15, WARN); s.disc(x, y, 9, s.c[1]); s.d.line((x - 11, y, x + 11, y), fill=WARN, width=3); s.d.line((x, y - 11, x, y + 11), fill=WARN, width=3)
    def k_injectors(s):
        for x in s.spots(6): s.d.polygon([(x - 11, 34), (x + 11, 34), (x + 11, 92), (x + 3, 122), (x - 3, 122), (x - 11, 92)], fill=STEEL, outline=K); s.d.rectangle((x - 11, 58, x + 10, 66), fill=RED)
        s.box(124, 122, 184, 16, (96, 60, 46))
    def k_struts(s):
        for x in range(120, s.w, 62): s.d.line((x, 10, x + 62, s.F), fill=K, width=13); s.d.line((x, 10, x + 62, s.F), fill=STEEL, width=8); s.d.line((x + 62, 10, x, s.F), fill=K, width=13); s.d.line((x + 62, 10, x, s.F), fill=s.c[2], width=8)
        if s.n == 522: s.disc(270, 146, 22, WARN); s.disc(270, 146, 15, K)
    def k_housing(s):
        for x in range(150, s.w - 90, 112): s.d.rounded_rectangle((x, 36, x + 100, 152), 16, fill=STEEL, outline=K, width=3); s.d.rectangle((x + 40, 36, x + 60, 152), fill=(116, 46, 34)); [s.disc(x + a, b, 4, LITE) for a in (14, 86) for b in (50, 138)]
    def k_pumps(s, n):
        for x in s.spots(int(n)): r = 26 if n == "3" else 32; s.box(x - 9, 10, 18, 70, BLU if n == "2" else (120, 70, 40)); s.disc(x, 118, r, STEEL); s.disc(x, 118, r - 9, K); [s.d.line((x, 118, x + (r - 11) * math.cos(a), 118 + (r - 11) * math.sin(a)), fill=LITE, width=4) for a in (.3, 1.9, 3.4, 5)]; s.disc(x, 118, 5, WARN)
    def k_shaft(s):
        s.d.rectangle((120, 70, s.w, 112), fill=K); s.d.rectangle((120, 73, s.w, 109), fill=(120, 128, 140)); s.d.rectangle((120, 78, s.w, 82), fill=WHITE)
        for x in range(170, s.w, 110): s.box(x, 58, 26, 66, (116, 46, 34)); s.box(x + 5, 124, 16, s.F - 124, STEEL)
    def k_bulkhead(s, side):
        x = 218; s.box(x - 62, 14, 124, s.F - 14, STEEL); s.d.rounded_rectangle((x - 40, 34, x + 40, s.F), 24, fill=K); s.d.rounded_rectangle((x - 36, 38, x + 36, s.F), 21, fill=(136, 70, 40) if side == "r" else (70, 84, 104)); s.disc(x, 98, 17, LITE); s.disc(x, 98, 10, K)
        for y in range(24, 150, 18): s.lamp(x - 54, y, WARN); s.lamp(x + 50, y, WARN)
    def k_levers(s): s.box(190, 118, 114, s.F - 118, STEEL); [(s.d.line((x, 120, x + k, 84), fill=LITE, width=5), s.disc(x + k, 82, 6, RED)) for x, k in ((206, -8), (232, 8), (258, -8), (284, 8))]; s.box(188, 28, 116, 40, (30, 20, 18)); s.disc(246, 48, 12, AMB); s._chair(110)
    def k_nozzle(s):
        x, y = s.w // 2, s.h // 2 + 10
        for r, c in ((128, STEEL), (112, (70, 40, 34)), (92, (110, 50, 34)), (68, (60, 30, 30)), (42, (170, 70, 30)), (18, AMB)): s.disc(x, y, r, c)
        for a in range(0, 360, 30): s.d.line((x + 46 * math.cos(math.radians(a)), y + 46 * math.sin(math.radians(a)), x + 122 * math.cos(math.radians(a)), y + 122 * math.sin(math.radians(a))), fill=K, width=4)
    def k_sump(s): s.box(118, 116, 190, s.F - 116, STEEL); s.d.rectangle((124, 128, 301, s.F - 5), fill=BLU); s.d.line((124, 128, 301, 128), fill=WHITE); s.box(200, 10, 26, 108, tuple(int(v * .7) for v in BLU)); s.box(194, 100, 38, 12, STEEL)
    def k_tanks(s, n, c): [s.tank(x - 25, 42, 50, tuple(int(v * .75) for v in BLU)) for x in s.spots(int(n))]
    def k_bigtank(s, kind):
        s.d.rounded_rectangle((124, 24, 306, 158), 44, fill=(142, 92, 44), outline=K, width=3); s.d.arc((130, 30, 220, 110), 180, 270, fill=(214, 160, 90), width=4); [s.d.line((x, 26, x, 156), fill=K, width=2) for x in (170, 260)]
        s.d.polygon([(215, 60), (237, 98), (193, 98)], fill=WARN, outline=K); s.disc(215, 84, 5, RED)
        if kind == "dent": s.d.polygon([(124, 60), (166, 78), (158, 104), (124, 120)], fill=(70, 46, 30), outline=K)
        if kind == "burst":
            s.d.polygon([(166, 40), (196, 58), (222, 30), (236, 66), (284, 58), (256, 92), (296, 118), (246, 118), (232, 152), (206, 122), (164, 138), (182, 98), (150, 74)], fill=K)
            for _ in range(60): x, y = int(s.r.gauss(222, 24)), int(s.r.gauss(92, 18)); s.d.rectangle((x, y, x + 3, y + 2), fill=s.r.choice([(120, 44, 24), (60, 30, 24), AMB]))
    def k_thruster(s, n):
        if n == "1": s.box(130, 40, 120, 96, STEEL); s.d.rectangle((150, 42, 166, 133), fill=RED); s.d.rectangle((210, 42, 226, 133), fill=RED); s.pipe(80, (150, 70, 40), 14, 10, 132)
        else: s.d.polygon([(190, 20), (250, 20), (300, s.F), (140, s.F)], fill=(110, 60, 44), outline=K); [s.d.line((190 - k * 12, 20 + k * 34, 250 + k * 12, 20 + k * 34), fill=K, width=3) for k in range(5)]
    def k_bench(s): s.box(132, 118, 172, 9, (138, 98, 58)); s.box(140, 127, 10, s.F - 127, STEEL); s.box(286, 127, 10, s.F - 127, STEEL); s.box(156, 108, 18, 10, RED); s.n == 410 and (s.disc(240, 104, 12, LITE), s.d.line((228, 100, 212, 92), fill=K, width=3), s.box(196, 36, 60, 40, STEEL), [s.d.line((204 + k * 10, 44, 204 + k * 10, 66), fill=LITE, width=3) for k in range(5)])
    def k_toolwall(s):
        s.box(132, 28, 172, 88, (120, 104, 72))
        for k in range(12): x, y = 146 + k % 6 * 27, 42 + k // 6 * 40; c = K if s.r.random() < .4 else LITE; s.d.line((x, y, x + 6, y + 24), fill=c, width=4); s.disc(x, y, 5, c)
        s.k_bench()
    def k_fabricator(s):
        s.box(136, 34, 166, s.F - 34, (44, 50, 60)); s.box(144, 44, 150, 92, (18, 26, 34)); s.d.line((146, 56, 292, 56), fill=WARN, width=4); s.box(196, 52, 22, 16, STEEL); s.d.line((207, 68, 207, 78), fill=CY, width=3)
        for x in (190, 226): s.d.line((x, 84, x - 6, 106, x + 2, 126), fill=LITE, width=6); s.d.line((x, 128, x + 12, 128), fill=WARN, width=5); s.disc(x - 5, 106, 4, CY)
        s.screen(256, 140, 36, 18)
    def k_habitat(s):
        for k in range(5): s.d.arc((134 + k * 26, 34, 254 + k * 26, 260), 180, 250, fill=K, width=13); s.d.arc((136 + k * 26, 36, 252 + k * 26, 258), 180, 250, fill=WHITE if k % 2 else (200, 130, 70), width=8)
        s.box(20, 124, 70, s.F - 124, (200, 130, 70)); s.box(30, 136, 50, 12, WHITE)
    def k_crates(s, v):
        c = {"1": (152, 108, 62), "2": (70, 104, 130), "3": (104, 116, 70)}[v]
        for k in range(9):
            x, y = 130 + k % 5 * 35, s.F - 34 - (k // 5) * 35
            if v == "2": s.box(x, y, 28, 34, s.r.choice([c, RED, WARN])); s.d.line((x + 2, y + 11, x + 25, y + 11), fill=K); s.d.line((x + 2, y + 22, x + 25, y + 22), fill=K)
            else: s.box(x, y, 33, 34, c); v == "1" and (s.d.line((x + 3, y + 3, x + 29, y + 30), fill=K, width=2), s.d.line((x + 29, y + 3, x + 3, y + 30), fill=K, width=2))
        if v == "3": [s.d.line((x, 88, x + 50, s.F), fill=(200, 190, 150)) for x in range(110, 300, 14)]; [s.d.line((x + 50, 88, x, s.F), fill=(200, 190, 150)) for x in range(110, 300, 14)]
    def k_suits(s):
        for k, x in enumerate(s.spots(6)):
            s.box(x - 14, 36, 28, s.F - 36, (32, 36, 42))
            if k not in (1, 4): s.d.ellipse((x - 9, 46, x + 9, 64), fill=WHITE, outline=K); s.d.rectangle((x - 5, 51, x + 5, 58), fill=AMB); s.box(x - 10, 65, 20, 42, WHITE); s.box(x - 10, 106, 8, 44, WHITE); s.box(x + 2, 106, 8, 44, WHITE); s.lamp(x - 2, 76, RED)
    def k_robots(s):
        for k, x in enumerate(s.spots(3)):
            s.box(x - 26, 40, 52, s.F - 40, STEEL)
            if k != 1: s.disc(x, 84, 17, WARN); s.disc(x + 5, 82, 5, CY); [s.d.line((x + a, 98, x + a * 1.6, 128), fill=K, width=4) for a in (-10, 0, 10)]
            else: s.lamp(x, 60, RED); s.d.line((x, 42, x + 6, 74), fill=K, width=3)
    def k_scrap(s):
        for _ in range(130):
            x = int(s.r.triangular(120, 310, 210)); top = 74 + abs(x - 210) * .7; y = s.r.uniform(top, s.F - 6); a = s.r.randrange(4, 18); s.d.polygon([(x, y), (x + a, y + s.r.randrange(-6, 6)), (x + a - 3, y + 8), (x - 2, y + 7)], fill=s.r.choice([STEEL, LITE, (120, 70, 44), WARN, (60, 60, 60)]), outline=K)
        s.box(20, 118, 66, s.F - 118, WARN); s.box(28, 126, 50, 12, K)
    def k_plates(s): [s.d.polygon([(140 + k * 22, 44), (176 + k * 22, 36), (168 + k * 22, s.F), (126 + k * 22, s.F)], fill=STEEL if k % 2 else LITE, outline=K) for k in range(6)]; [s.box(20 + k * 24, 138, 20, s.F - 138, RED) for k in range(3)]
    def k_dockring(s): s.disc(222, 88, 72, STEEL); s.disc(222, 88, 58, WARN); s.disc(222, 88, 50, K); [s.disc(222 + 64 * math.cos(a / 4 * math.pi), 88 + 64 * math.sin(a / 4 * math.pi), 4, WHITE) for a in range(8)]; [s.d.point((s.r.randrange(186, 260), s.r.randrange(52, 124)), fill=WHITE) for _ in range(30)]
    def k_airlock(s): s.box(196, 22, 108, s.F - 22, WARN); s.box(206, 32, 88, s.F - 32, STEEL); s.d.line((250, 34, 250, s.F), fill=K, width=4); s.box(218, 54, 20, 28, (10, 14, 30)); s.box(262, 54, 20, 28, (10, 14, 30)); s.lamp(224, 62, WHITE); s.lamp(270, 72, WHITE); s.box(186, 100, 9, 20, RED)
    def k_escape(s):
        for k in range(6): x, y = 152 + k % 3 * 58, 54 + k // 3 * 66; gone = k not in (2, 3); s.disc(x, y, 26, WARN); s.disc(x, y, 20, K if gone else LITE); [s.d.point((x + s.r.randrange(-13, 13), y + s.r.randrange(-13, 13)), fill=WHITE) for _ in range(6 if gone else 0)]; gone or s.disc(x, y, 6, GRN); s.lamp(x - 2, y - 25, RED if gone else GRN)
    def k_dropbay(s):
        s.d.rectangle((0, 30, s.w, 40), fill=K); s.d.rectangle((0, 32, s.w, 38), fill=WARN); s.box(560, 26, 70, 26, STEEL); s.d.line((595, 52, 595, 250), fill=LITE, width=4)
        s.d.polygon([(330, 330), (420, 262), (700, 256), (800, 300), (806, 362), (720, 396), (390, 396), (330, 366)], fill=(150, 160, 172), outline=K, width=4); s.d.polygon([(346, 328), (424, 274), (470, 272), (456, 326)], fill=(30, 60, 100), outline=K); s.d.rectangle((520, 300, 690, 312), fill=RED); s.box(570, 320, 60, 74, STEEL)
        s.d.polygon([(760, 256), (840, 206), (846, 260), (800, 300)], fill=(120, 130, 144), outline=K); s.box(796, 316, 44, 40, (60, 40, 36)); s.disc(840, 336, 16, AMB)
        s.d.line((500, 396, 480, 430), fill=K, width=8); s.d.line((680, 396, 700, 430), fill=K, width=8); s.box(200, 430, 560, 12, STEEL)
        for y in range(184, s.h, 180): s.d.line((0, y, s.w, y), fill=K, width=4)
    def k_drum(s): s.disc(236, 92, 50, STEEL); s.disc(236, 92, 38, (150, 98, 54)); [s.d.ellipse((236 - q, 92 - q, 236 + q, 92 + q), outline=K) for q in range(12, 38, 5)]; s.disc(236, 92, 10, WARN); s.d.line((274, 92, 300, 12), fill=(150, 98, 54), width=5); s.box(204, 138, 64, s.F - 138, STEEL)
    def k_notice(s):
        s.box(194, 30, 108, 72, (132, 96, 60)); [s.box(200 + k % 4 * 25, 36 + k // 4 * 32, 20, 26, s.r.choice([WHITE, (230, 214, 150), CY, (240, 160, 150)])) for k in range(8)]
        s.box(204, 142, 84, 8, STEEL); s.disc(216, 156, 6, K); s.disc(278, 156, 6, K); s.d.line((288, 142, 298, 110), fill=LITE, width=4); s.box(212, 118, 34, 24, (152, 108, 62)); s.box(250, 126, 26, 16, RED)
    def k_locker(s): s.box(198, 34, 48, s.F - 34, RED); s.box(254, 34, 48, s.F - 34, RED); s.box(207, 48, 30, 40, (20, 26, 30)); s.d.line((214, 82, 230, 54), fill=LITE, width=4); s.box(262, 48, 32, 14, WHITE); s.d.rectangle((272, 50, 283, 59), fill=GRN); s.box(236, 104, 5, 16, K); s.box(258, 104, 5, 16, K); s.disc(100, 150, 9, WARN)
    def k_trolley(s): s.box(196, 60, 104, 7, STEEL); [s.d.line((204 + k * 16, 67, 204 + k * 16, 67 + h), fill=c, width=5) for k, h, c in ((0, 26, LITE), (1, 34, WARN), (2, 20, LITE), (3, 38, RED), (4, 24, LITE), (5, 30, CY))]; s.box(210, 128, 72, 30, RED); s.d.line((210, 142, 280, 142), fill=K, width=2); s.disc(222, 161, 5, K); s.disc(270, 161, 5, K)
    def k_ducts(s):
        for y, q in ((36, 34), (80, 26), (114, 40)): s.box(110, y, s.w - 110, q, STEEL); [s.d.line((x, y + 2, x, y + q - 3), fill=K, width=2) for x in range(130, s.w, 34)]
        s.box(196, 44, 40, 18, K); [s.d.line((200 + k * 7, 46, 200 + k * 7, 59), fill=LITE) for k in range(5)]
    def k_cart(s):
        s.box(0, s.h - 24, s.w, 5, LITE); s.box(0, s.h - 9, s.w, 5, LITE); s.box(176, 108, 104, 34, WARN); s.box(186, 84, 8, 26, STEEL); s.box(262, 84, 8, 26, STEEL); s.box(198, 98, 26, 10, (140, 74, 50)); s.box(232, 98, 26, 10, (140, 74, 50)); s.disc(196, 148, 9, K, LITE); s.disc(260, 148, 9, K, LITE)
        s.box(150, 34, 130, 26, (24, 60, 34)); s.d.polygon([(158, 47), (172, 39), (172, 55)], fill=WHITE); [s.d.rectangle((182 + k * 14, 42, 190 + k * 14, 52), fill=WHITE) for k in range(6)]
    def k_grove(s):
        w, h = s.w, s.h
        for x in range(0, w, 122): s.d.rectangle((x, 130, x + 10, h - 34), fill=s.c[1]); s.d.line((x, 130, x, h - 34), fill=s.c[2])
        for y in (190, 380): s.d.rectangle((0, y, w, y + 16), fill=s.c[3])
        s.box(60, 560, 76, s.F - 560, STEEL); s.box(70, 574, 24, 18, WARN); s.box(102, 574, 24, 18, WARN); s.box(76, 330, 16, 232, STEEL); s.box(104, 372, 14, 190, STEEL); s.box(0, 330, 90, 16, STEEL); s.box(0, 372, 116, 14, STEEL)   # pump box and pipes from the 2016 sketch
        for x in (190, 700, 770): s.box(x, 610, 58, s.F - 610, (108, 72, 48)); [s._plant(x + 8 + k * 10, 610, s.r.randrange(20, 80)) for k in range(5)]
        for x in range(0, w, 6): s.d.line((x, s.F, x + s.r.randrange(-3, 4), s.F - s.r.randrange(4, 16)), fill=s.r.choice([(52, 128, 50), (74, 156, 64), (40, 96, 44)]), width=2)
        s.roots(1, -1, True); s.roots(1, 1, True); s.roots(1, 0, True)
    # ---- reason 2: what happened here
    def smoke(s, x, y, r, k=1.0):
        for _ in range(int(r * r * 2 * k)):
            a, b = int(s.r.gauss(x, r / 2)), int(s.r.gauss(y, r / 2))
            if 0 <= a < s.w and 0 <= b < s.h: s.im.putpixel((a, b), (14, 12, 12))
    def burn(s, lv, side):
        for y in range(s.h):                                   # soot, heaviest on the side facing the blast
            for x in range(s.w):
                k = (1 - x / s.w) if side < 0 else x / s.w if side > 0 else .8
                if s.r.random() < lv * .62 * (.25 + k * .75): p = s.im.getpixel((x, y)); s.im.putpixel((x, y), (p[0] // 4 + 6, p[1] // 4 + 3, p[2] // 4 + 2))
        for _ in range(int(lv * 9)):
            x = s.r.randrange(8, s.w - 30); s.d.line((x, 10, x + s.r.randrange(-8, 9), s.r.randrange(24, 40), x + s.r.randrange(-12, 13), s.r.randrange(44, 92)), fill=K, width=2)
        for _ in range(int(lv * 26)):
            x, a = s.r.randrange(s.w), s.r.randrange(4, 16); s.d.polygon([(x, s.h - 3), (x + a, s.h - 5), (x + a // 2, s.h - 5 - s.r.randrange(3, 14))], fill=s.r.choice([STEEL, (60, 52, 48), (40, 40, 44)]), outline=K)
    def roots(s, lv, side, up):
        for _ in range(int(3 + lv * 11)):
            x = 0 if side < 0 else s.w - 1 if side > 0 else s.r.randrange(120, s.w); y = 10 if up or not side else s.r.randrange(20, s.h - 20); w = s.r.randrange(2, 5)
            a = (0 if side < 0 else math.pi) if side and not up else math.pi / 2
            for _ in range(int(10 + lv * 26)):
                a += s.r.uniform(-.55, .55); q = (x + 7 * math.cos(a), y + 7 * math.sin(a)); s.d.line((x, y, *q), fill=(104, 70, 42), width=w); x, y = q
                if s.r.random() < .32: s.d.rectangle((x, y, x + 4, y + 3), fill=s.r.choice([(46, 128, 50), (74, 176, 64), (36, 96, 44)]))
    def flood(s, lv):
        top = s.h - 8 - int(lv * 26)
        for y in range(top, s.h):
            for x in range(s.w): p = s.im.getpixel((x, y)); s.im.putpixel((x, y), ((p[0] + 40) // 3, (p[1] + 110) // 3, (p[2] + 230) // 3))
        s.d.line((0, top, s.w, top), fill=(150, 196, 230)); 
        for _ in range(int(lv * 12)): x = s.r.randrange(s.w); s.d.line((x, 12, x, s.r.randrange(40, top)), fill=(62, 88, 100))
    def frost(s, lv):
        g = [[s.r.random() for _ in range(s.w // 14 + 3)] for _ in range(s.h // 14 + 3)]
        for y in range(0, s.h, 2):                             # patches creeping in from the edges
            for x in range(0, s.w, 2):
                a, b, u, v = x // 14, y // 14, x % 14 / 14, y % 14 / 14
                n = (g[b][a] * (1 - u) + g[b][a + 1] * u) * (1 - v) + (g[b + 1][a] * (1 - u) + g[b + 1][a + 1] * u) * v
                k = lv * 1.25 - min(x, s.w - x, y, s.h - y) / 70 + (n - .5) * .9
                if k > .16: s.d.rectangle((x, y, x + 1, y + 1), fill=(224, 240, 248) if k > .75 else (176, 208, 226) if k > .42 else (116, 148, 172))
        for _ in range(int(lv * s.w / 9)):
            x, q = s.r.randrange(4, s.w - 8), s.r.randrange(8, int(20 + lv * 40)); s.d.polygon([(x, 10), (x + 6, 10), (x + 3, 10 + q)], fill=(198, 226, 240))

def history(ship):
    """number -> [(what, how much, which side it came from, why)]"""
    at = {r["id"]: (r["rect"][0] + r["rect"][2] / 2, r["rect"][1] + r["rect"][3] / 2) for r in ship["rooms"]}
    out = {i: [] for i in at}
    for i, (x, y) in at.items():
        bx, by = at[518]; far = math.hypot(x - bx, (y - by) * 1.4); lv = 1 - far / 1250
        if lv > .08: out[i].append(("burn", lv, (bx > x) - (bx < x) if i != 518 else 0, "Burnt when 518 blew" if i != 518 else "Blown out from inside"))
        tx, ty = at[308]; dx = max(0, abs(x - tx) - 488 - 160)
        if i != 308 and dx < 120 and abs(y - ty) < 560 and i not in (506, 507, 508, 509, 510):
            up = i in (407, 408, 409); out[i].append(("roots", .9 if up else .75 - abs(y - ty) / 900, 0 if up else (tx > x) - (tx < x), "The tree is growing in"))
    for i, lv in ((508, .9), (507, .6), (509, .6), (506, .3), (510, .3), (408, .35), (514, .5), (610, .25)): out[i].append(("flood", lv, 0, "Wet: 514 is leaking" if i == 514 else "Wet: water is coming down from 408" if i != 408 else "The basin overflows"))
    for i, lv, why in ((202, .42, "Frosted: a coolant line is weeping"), (912, .5, "Iced over: open to space where the pods left"), (911, .3, "Iced over from 912"), (101, .45, "Iced over: the lens is cracked"), (328, .35, "Iced over: no heat this far aft"), (326, .3, "Iced over: no heat this far aft"), (526, .4, "Iced over: no heat this far aft")): out[i].append(("frost", lv, 0, why))
    return out

if __name__ == "__main__":
    ship = json.load(open(ROOT / "data/ship.json")); notes = json.load(open(ROOT / "data/rooms.json")); hist = history(ship)
    lifts = {n for l in ship["links"] if l["kind"] in ("lift", "tower") for n in (l["a"], l["b"])}
    out = ROOT / "art/rooms"; out.mkdir(exist_ok=True); ask = sys.argv[1:]; done = 0
    for r in ship["rooms"]:
        i = r["id"]
        if i not in LOOKS: continue
        fin, kit, why = LOOKS[i]; happened = hist[i]
        notes[f"{i:03d}"]["look"] = why + "." + "".join(f" {h[3]}." for h in happened)
        f = out / f"{i:03d}.png"
        if f.exists() and "--all" not in ask and str(i) not in ask: continue
        room = Room(i, r["rect"][2], r["rect"][3], fin, i in lifts); room.kit(kit)
        for what, lv, side, _ in happened:
            if what == "burn": room.burn(lv, side)
            if what == "roots": room.roots(lv, side, side == 0)
            if what == "flood": room.flood(lv)
            if what == "frost": room.frost(lv)
        room.im.save(f); done += 1
    notes["308"]["look"] = "The only room with daylight. The tree outgrew its box years ago."; notes["414"]["look"] = "Three decks of machinery around one column of fire."; notes["009"]["look"] = "Glass nose, holo-planet, one pilot seat."
    (ROOT / "data/rooms.json").write_text("{\n" + ",\n".join(f"{json.dumps(k)}: {json.dumps(v)}" for k, v in notes.items()) + "\n}\n")
    print(done, "rooms painted")
