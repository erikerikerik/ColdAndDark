class_name Backup
extends Node
## The emergency-emergency backup: a hand wheel in every room.
## A short spin buys under a minute; keep spinning and it fills up to five. The rooms touching it get part of the power.
## It drains on its own. The light steps down as it runs low, then blinks for the last 20 seconds.
## Batteries plugged into a wheel make the charge drain slower. They don't add charge.

signal said(text: String)

const LASTS := 300.0         # seconds from full to empty with no battery: the five-minute maximum
const BLOCKS := 5            # blocks on the bar, one per minute
const PER_BATTERY := 1.0     # each battery adds this many times LASTS
const WARN := 20.0           # seconds left when the lights start to blink
const STEPS := [[120.0, 1.0], [60.0, .8], [WARN, .55], [0.0, .32]]   # more than this many seconds left -> this much power
const SLOTS := 2             # batteries per wheel
const CARRY := 3             # batteries she can hold
const SHARE := 0.45          # how much of a room's charge its neighbours get
const ENOUGH := 0.10         # what a lift or a console needs
const FILL := 0.09           # charge per second at full speed: about 12 seconds to fill

var charge := {}             # room number -> 0..1
var plugged := {}            # room number -> batteries in the wheel
var speed := {}              # room number -> how fast the wheel turns, 0..1
var angle := {}
var next_to := {}            # room number -> rooms that touch it
var wheels := {}             # room number -> where she stops to use it
var hung := {}               # room number -> where it hangs on the wall, and which way round
var carry_max := CARRY       # one while she is out of the chair
var loose: Array[Dictionary] = []   # batteries still lying around
var carried := 0

func setup(ship: Ship) -> void:
	for id in ship.rooms:
		charge[id] = 0.0
		plugged[id] = 0
		speed[id] = 0.0
		angle[id] = 0.0
		next_to[id] = []
		var r: Dictionary = ship.rooms[id]
		var spot: Dictionary = ship.layout["%03d" % id].get("spin", {"x": 176, "y": 154, "style": "rollers"})
		wheels[id] = Vector2(r.rect[0] + spot.x, r.levels[-1])
		hung[id] = {"at": Vector2(r.rect[0] + spot.x, r.rect[1] + spot.y), "style": spot.style}
	for a in ship.rooms:                       # touching = sharing a wall, a floor or a ceiling
		for b in ship.rooms:
			if a == b: continue
			var o := Ship.rect_of(ship.rooms[a]).grow(30).intersection(Ship.rect_of(ship.rooms[b]).grow(30))
			if maxf(o.size.x, o.size.y) > 122.0: next_to[a].append(b)
	for l in ship.links:
		if l.kind != "inner":
			for p in [[int(l.a), int(l.b)], [int(l.b), int(l.a)]]:
				if not next_to[p[0]].has(p[1]): next_to[p[0]].append(p[1])
	# batteries are where someone would have kept one
	for b in [[303, 214], [313, 84], [510, 126], [510, 296], [205, 34], [205, 64], [512, 214], [419, 96 - 40]]:
		loose.append({"room": b[0], "at": Vector2(ship.rooms[b[0]].rect[0] + b[1], ship.rooms[b[0]].levels[-1])})
	charge[102] = 40.0 / LASTS                 # the last of whatever woke her

## Power in a room from hand wheels alone.
func level(id: int) -> float: return _best(id)[0]

## The same, with the warning blink in it. For what you see, not for what works.
func light(id: int) -> float:
	var b := _best(id)
	return b[0] * blink(b[1])

## [power, the room it comes from]
func _best(id: int) -> Array:
	var best := own(id)
	var from := id
	for n in next_to[id]:
		if own(n) * SHARE > best:
			best = own(n) * SHARE
			from = n
	return [best, from]

## What this room's own wheel gives: steps down as the time runs out.
func own(id: int) -> float:
	if charge[id] <= 0.0: return 0.0
	for s in STEPS:
		if time_left(id) > s[0]: return s[1]
	return 0.0

func time_left(id: int) -> float: return charge[id] * lasts(id)

## 1 normally. In the last 20 seconds the lights dip twice every two seconds, in the last 8 twice every second.
## Never faster than that: quick flashing can hurt people with photosensitive epilepsy.
func blink(id: int) -> float:
	var left := time_left(id)
	if left <= 0.0 or left > WARN: return 1.0
	var beat := fmod(left, 2.0 if left > 8.0 else 1.0)
	var long := 1.0 if left > 8.0 else .7
	return .25 if beat < .18 * long or (beat > .42 * long and beat < .60 * long) else 1.0

func tint(id: int) -> Color:
	var left := time_left(id)
	return Color("ff4a30") if left <= WARN else (Color("ffb43c") if left <= 60.0 else Color("6cf08a"))

func lasts(id: int) -> float: return LASTS * (1.0 + PER_BATTERY * plugged[id])
func at_wheel(id: int, p: Vector2) -> bool: return absf(p.x - wheels[id].x) < 30.0 and absf(p.y - wheels[id].y) < 4.0

func battery_near(id: int, p: Vector2) -> Dictionary:
	for b in loose:
		if b.room == id and absf(b.at.x - p.x) < 24.0 and absf(b.at.y - p.y) < 4.0: return b
	return {}

## most = 1 from the chair, .5 from the floor. The rollers in 102 use her own wheels and fill twice as fast.
func spin(id: int, delta: float, most := 1.0) -> void: speed[id] = move_toward(speed[id], most, delta * 1.6)

func take(b: Dictionary) -> void:
	if carried >= carry_max:
		said.emit("Her lap is full. Three batteries is the limit." if carry_max == CARRY else "She can only drag one battery without the chair.")
		return
	loose.erase(b)
	carried += 1
	said.emit("Got a battery. Plug it into any wheel.")

## Plug one in, or take them back out if there is nothing to add.
func swap(id: int) -> void:
	if carried > 0 and plugged[id] < SLOTS:
		carried -= 1
		plugged[id] += 1
		said.emit("Plugged in. A full charge now lasts %s." % clock(lasts(id)))
	elif plugged[id] > 0 and carried < carry_max:
		plugged[id] -= 1
		carried += 1
		said.emit("Took a battery back.")
	else:
		said.emit("No battery to plug in." if carried == 0 else "No room for another battery.")

static func clock(s: float) -> String: return "%d:%02d" % [int(s) / 60, int(s) % 60]

func step(delta: float) -> void:
	for id in charge:
		if speed[id] > 0.0:                    # the wheel keeps turning a moment after she lets go
			charge[id] = minf(charge[id] + speed[id] * FILL * (2.0 if id == 102 else 1.0) * delta, 1.0)
			angle[id] += speed[id] * delta * 11.0
			speed[id] = maxf(speed[id] - delta * .8, 0.0)
		elif charge[id] > 0.0:
			charge[id] = maxf(charge[id] - delta / lasts(id), 0.0)

func _process(delta: float) -> void: step(delta)
