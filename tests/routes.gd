extends RefCounted
## Shortest trip between two spots, in seconds, for someone who knows the way: rolling, lifts, and a quick spin at each dead lift.

const SPIN := 5.0

static func trip(ship: Ship, from: Array, to: Array) -> float:   # [room, level, x]
	var best := {from: 0.0}
	var open := [from]
	var end := INF
	while open:
		var at: Array = open[0]
		for o in open: if best[o] < best[at]: at = o
		open.erase(at)
		if best[at] >= end: break
		if at[0] == to[0] and at[1] == to[1]: end = minf(end, best[at] + absf(at[2] - to[2]) / Player.SPEED)
		for l in ship.links:
			var a := int(l.a)
			var b := int(l.b)
			if at[0] != a and at[0] != b: continue
			var go: float = best[at] + absf(at[2] - l.x) / Player.SPEED
			var next := []
			if l.kind == "inner":
				if at[1] == l.y0: next = [a, l.y1, l.x]
				elif at[1] == l.y1: next = [a, l.y0, l.x]
				else: continue
				go += absf(l.y1 - l.y0) / 260.0
			elif l.kind == "lift":
				var here: float = ship.rooms[a].levels[-1] if at[0] == a else ship.rooms[b].levels[0]
				if at[1] != here: continue
				next = [b, ship.rooms[b].levels[0], l.x] if at[0] == a else [a, ship.rooms[a].levels[-1], l.x]
				go += absf(next[1] - at[1]) / 260.0 + SPIN
			else:
				if absf(l.y - at[1]) > 48.0: continue
				var other := b if at[0] == a else a
				var lv: float = ship.rooms[other].levels[0]
				for v in ship.rooms[other].levels: if absf(v - at[1]) < absf(lv - at[1]): lv = v
				next = [other, lv, l.x]
			if go < best.get(next, INF):
				if not best.has(next) or not open.has(next): open.append(next)
				best[next] = go
	return end
