class_name Reactor
extends Node
## What the reactor is doing, and the places you can work on it from.
## Coolant: thaw tank 3 and run the pump in 414, OR open the bypass in 420 (half strength).
## Starting: the console in 414, OR reactor control in 316.

signal said(text: String)

const TOO_HOT := 1.0
var thawed := false
var pumping := false
var bypass := false
var running := false
var power := 0.0
var heat := 0.0
var venting := 0.0
var reach := 0.0       # how far from 414 the power has spread, in px
var stations: Array[Dictionary] = []

func setup(ship: Ship) -> void:
	var hall: Dictionary = ship.rooms[414]
	var x: float = hall.rect[0]
	_add("thaw", 414, x + 500, hall.levels[0])
	_add("start", 414, x + 420, hall.levels[1])
	_add("pump", 414, x + 470, hall.levels[2])
	for far in [["bypass", 420], ["start", 316]]:
		var r: Dictionary = ship.rooms[far[1]]
		_add(far[0], far[1], r.rect[0] + 210.0, r.levels[-1])

func _add(act: String, room: int, x: float, y: float) -> void:
	stations.append({"act": act, "room": room, "x": x, "y": y})

func coolant() -> float:
	if thawed and pumping: return 1.0
	return 0.5 if bypass else 0.0

## The station within arm's reach, or {}.
func near(room: int, at: Vector2) -> Dictionary:
	for s in stations:
		if s.room == room and absf(s.x - at.x) < 34.0 and absf(s.y - at.y) < 4.0: return s
	return {}

func label(act: String) -> String:
	match act:
		"thaw": return "Tank 3 is flowing" if thawed else "Thaw tank 3"
		"pump": return "Stop the pump" if pumping else "Run the pump"
		"bypass": return "Close the bypass" if bypass else "Open the bypass"
	return "Shut down the reactor" if running else "Start the reactor"

func use(act: String) -> void:
	match act:
		"thaw":
			if thawed: return
			thawed = true
			said.emit("The ice lets go. Tank 3 is flowing." if pumping else "The ice lets go. Now it needs the pump.")
		"pump":
			pumping = not pumping
			if pumping: said.emit("Coolant is moving." if thawed else "The pump spins dry. Tank 3 is frozen, two decks up.")
			else: said.emit("Pump stopped.")
		"bypass":
			bypass = not bypass
			said.emit("Bypass open. Half the coolant gets through." if bypass else "Bypass closed.")
		"start":
			if venting > 0.0:
				said.emit("Still venting. Give it a moment.")
				return
			running = not running
			if not running: said.emit("Reactor going down.")
			elif coolant() == 0.0: said.emit("It lit, but there is no coolant.")
			else: said.emit("Reactor is up." if coolant() == 1.0 else "Reactor is up, at half power.")

func _process(delta: float) -> void: step(delta)

func step(delta: float) -> void:
	var c := coolant()
	var want := 0.0
	if running: want = 1.0 if c == 0.0 else c
	power = move_toward(power, want, delta * (0.45 if running else 0.6))
	var hot := 0.0
	if running: hot = 1.3 if c == 0.0 else (0.45 if c < 1.0 else 0.15)
	heat = move_toward(heat, hot, delta * (0.2 if hot > heat else 0.25))
	venting = maxf(venting - delta, 0.0)
	if running and heat >= TOO_HOT:
		running = false
		venting = 4.0
		said.emit("Too hot. It shut itself down. Find coolant first.")
	reach = move_toward(reach, power * 5400.0 if power > 0.3 and c > 0.0 else 0.0, delta * 2600.0)

func status() -> String:
	var state := "Venting" if venting > 0.0 else ("Running" if running else "Off")
	return "Reactor: %s    Power %d%%    Heat %d%%    Coolant %s" % [state, roundi(power * 100), roundi(minf(heat, 1.0) * 100), ["none", "half", "full"][int(coolant() * 2)]]
