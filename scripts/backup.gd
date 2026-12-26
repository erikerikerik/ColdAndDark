class_name Backup
extends Node
## The emergency-emergency backup: a hand wheel in every room.
## Spin it and the room gets power, and the rooms touching it get part of that. It drains on its own.
## Batteries plugged into a wheel make the charge last longer. They don't add charge.

signal said(text: String)

const LASTS := 45.0          # seconds from full to empty with no battery
const PER_BATTERY := 2.0     # each battery adds this many times LASTS
const SLOTS := 2             # batteries per wheel
const CARRY := 3             # batteries she can hold
const SHARE := 0.45          # how much of a room's charge its neighbours get
const ENOUGH := 0.10         # what a lift or a console needs
const FILL := 0.42           # charge per second at full speed

var charge := {}             # room number -> 0..1
var plugged := {}            # room number -> batteries in the wheel
var speed := {}              # room number -> how fast the wheel turns, 0..1
var angle := {}
var next_to := {}            # room number -> rooms that touch it
var wheels := {}             # room number -> where the wheel stands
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
		var x: float = r.rect[0] + {308: 275.0, 414: 566.0, 504: 520.0, 9: 110.0, 101: 108.0, 428: 108.0}.get(id, 108.0)
		wheels[id] = Vector2(x, r.levels[-1])
	for a in ship.rooms:                       # touching = sharing a wall, a floor or a ceiling
		for b in ship.rooms:
			if a == b: continue
			var o := Ship.rect_of(ship.rooms[a]).grow(24).intersection(Ship.rect_of(ship.rooms[b]).grow(24))
			if maxf(o.size.x, o.size.y) > 110.0: next_to[a].append(b)
	for l in ship.links:
		if l.kind != "inner":
			for p in [[int(l.a), int(l.b)], [int(l.b), int(l.a)]]:
				if not next_to[p[0]].has(p[1]): next_to[p[0]].append(p[1])
	# batteries are where someone would have kept one
	for b in [[303, 178], [313, 84], [510, 126], [510, 296], [318, 34], [318, 64], [512, 214], [419, 96 - 40]]:
		loose.append({"room": b[0], "at": Vector2(ship.rooms[b[0]].rect[0] + b[1], ship.rooms[b[0]].levels[-1])})
	charge[102] = 0.35                         # the last of whatever woke her

## Power in a room from hand wheels alone.
func level(id: int) -> float:
	var best: float = charge[id]
	for n in next_to[id]: best = maxf(best, charge[n] * SHARE)
	return best

func lasts(id: int) -> float: return LASTS * (1.0 + PER_BATTERY * plugged[id])
func at_wheel(id: int, p: Vector2) -> bool: return absf(p.x - wheels[id].x) < 30.0 and absf(p.y - wheels[id].y) < 4.0

func battery_near(id: int, p: Vector2) -> Dictionary:
	for b in loose:
		if b.room == id and absf(b.at.x - p.x) < 24.0 and absf(b.at.y - p.y) < 4.0: return b
	return {}

func spin(id: int, delta: float) -> void: speed[id] = move_toward(speed[id], 1.0, delta * 1.6)

func take(b: Dictionary) -> void:
	if carried >= CARRY:
		said.emit("Her lap is full. Three batteries is the limit.")
		return
	loose.erase(b)
	carried += 1
	said.emit("Got a battery. Plug it into any wheel.")

## Plug one in, or take them back out if there is nothing to add.
func swap(id: int) -> void:
	if carried > 0 and plugged[id] < SLOTS:
		carried -= 1
		plugged[id] += 1
		said.emit("Plugged in. A full spin now lasts %s." % clock(lasts(id)))
	elif plugged[id] > 0 and carried < CARRY:
		plugged[id] -= 1
		carried += 1
		said.emit("Took a battery back.")
	else:
		said.emit("No battery to plug in." if carried == 0 else "No room for another battery.")

static func clock(s: float) -> String: return "%d:%02d" % [int(s) / 60, int(s) % 60]

func step(delta: float) -> void:
	for id in charge:
		if speed[id] > 0.0:                    # the wheel keeps turning a moment after she lets go
			charge[id] = minf(charge[id] + speed[id] * FILL * delta, 1.0)
			angle[id] += speed[id] * delta * 11.0
			speed[id] = maxf(speed[id] - delta * .8, 0.0)
		elif charge[id] > 0.0:
			charge[id] = maxf(charge[id] - delta / lasts(id), 0.0)

func _process(delta: float) -> void: step(delta)
