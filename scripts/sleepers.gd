class_name Sleepers
extends Node
## The people still in cryo. Each bay runs on its own two-hour battery, counting from the moment she wakes.
## Any power in the room holds the clock. Steady power (the reactor, or the generator through 203) charges it back up.

signal said(text: String)

const HOURS := 2.0
const RECHARGE := 12.0        # seconds of battery won back per second of steady power
var bays := {102: 1, 103: 5, 105: 2}      # room -> people in it
var left := {}                # room -> seconds of battery
var lost := {}                # room -> true when it ran out
var generator := false        # 610
var tap := false              # breaker in 203 that sends the generator to the cryo bays
var ship: Ship
var warned := {}

func setup(s: Ship) -> void:
	ship = s
	for id in bays: left[id] = HOURS * 3600.0

## Power that does not run down: room -> 0..1
func steady(id: int) -> float:
	if ship.by_reactor(id): return 1.0
	if generator and id == 610: return .8
	if generator and tap and (bays.has(id) or id == 203): return .55
	return 0.0

func people() -> int:
	var n := 0
	for id in bays: if not lost.has(id): n += bays[id]
	return n

func soonest() -> float:
	var t := INF
	for id in bays: if not lost.has(id): t = minf(t, left[id])
	return t

func step(delta: float) -> void:
	for id in bays:
		if lost.has(id): continue
		if steady(id) >= Backup.ENOUGH: left[id] = minf(left[id] + delta * RECHARGE, HOURS * 3600.0)
		elif not ship.powered(id): left[id] = maxf(left[id] - delta, 0.0)
		for mark in [3600, 1800, 600, 120]:
			if left[id] <= mark and not warned.has([id, mark]):
				warned[[id, mark]] = true
				said.emit("Cryo bay %03d: %s of battery left." % [id, "%d minutes" % (mark / 60) if mark < 3600 else "one hour"])
		if left[id] <= 0.0:
			lost[id] = true
			said.emit("Cryo bay %03d has gone cold." % id)

func _process(delta: float) -> void: step(delta)

static func clock(s: float) -> String:
	var t := ceili(s)
	return "%d:%02d:%02d" % [t / 3600, t / 60 % 60, t % 60]

func line() -> String:
	if people() == 0: return "No one is left asleep"
	var safe := true
	var held := true
	for id in bays:
		if lost.has(id): continue
		if steady(id) < Backup.ENOUGH: safe = false
		if not ship.powered(id): held = false
	return "%d asleep   %s%s" % [people(), clock(soonest()), "   safe" if safe else ("   holding" if held else "")]

func label(act: String) -> String:
	if act == "generator": return "Stop the generator" if generator else "Start the generator"
	return "Cut the cryo feed" if tap else "Send generator power to the cryo bays"

func use(act: String) -> void:
	if act == "generator":
		generator = not generator
		said.emit("The generator coughs and catches." + ("" if tap else " Nothing is connected to it yet.") if generator else "The generator winds down.")
	else:
		tap = not tap
		said.emit(("The cryo bays are on the generator." if generator else "Breaker closed. Now something has to feed it.") if tap else "Breaker open.")
