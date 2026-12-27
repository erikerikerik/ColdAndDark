class_name Job
extends Node
## The first goal: get lasting power to the cryo bays before their batteries run out.
## Three things are broken, and each has two ways round it:
##   a source   the generator in 610 (needs fuel: a can from 504 or 516), or the reactor
##   a line     the breaker in 203 (needs a fuse: from 413 or 418), or the switchboard in 317. A full reactor needs no line
##   coolant    thaw tank 3 (torch from 410, or the hot line in 406) and pump, or the bypass in 420, which only gives half
## She finds this out by trying things. What she has learned is kept in `leads`.

signal said(text: String)
signal won
signal over

const THINGS := {"fuel": "a can of fuel", "fuse": "a fuse", "torch": "a cutting torch"}
const CONSOLES := [["generator", 610, 104.0], ["cryo", 203, 40.0], ["bow", 317, 210.0], ["hotline", 406, 270.0]]
const LYING := [["fuel", 504, 420.0], ["fuel", 516, 200.0], ["fuse", 413, 230.0], ["fuse", 418, 230.0], ["torch", 410, 200.0]]
const HOLD := 5.0             # seconds of lasting power before the game believes it
const LEADS := {
	"start": "The pods run on batteries. Their feed comes through 203, one deck down.",
	"line": "203 has a blown fuse. Spares: tool store 413 or spare parts 418. Or send power round it from the switchboard, 317.",
	"source": "Something has to make the power: the generator, 610, or the reactor, 414.",
	"fuel": "The generator is dry. Fuel: the shuttle in 504, or the fuel pumps, 516.",
	"ice": "Coolant tank 3 in 414 is frozen. Cut it loose with the torch from 410, or open the hot line in 406.",
	"half": "Half a reactor does not reach the bow by itself. It needs a line: 203 or 317.",
}
var ship: Ship
var bag: Array[String] = []            # what she has with her
var lying: Array[Dictionary] = []      # things still where someone left them
var leads: Array[String] = ["start"]
var fused := false
var fuelled := false
var hotline := false
var held := 0.0
var ended := ""                        # "", "won" or "lost"
var played := 0.0

func setup(s: Ship) -> void:
	ship = s
	for l in LYING: lying.append({"what": l[0], "room": l[1], "at": spot(l[1], l[2])})

func spot(id: int, dx: float) -> Vector2: return Vector2(ship.rooms[id].rect[0] + dx, ship.rooms[id].levels[-1])

func learn(id: String) -> void: if not leads.has(id): leads.append(id)

func done(id: String) -> bool:
	var line := ship.sleepers.line_up()
	match id:
		"line": return line
		"source": return ship.sleepers.source() > 0.0
		"fuel": return fuelled
		"ice": return ship.reactor.thawed
		"half": return line or ship.reactor.coolant() == 1.0
	return ended == "won"

func near(id: int, p: Vector2) -> Dictionary:
	for t in lying: if t.room == id and absf(t.at.x - p.x) < 26.0 and absf(t.at.y - p.y) < 4.0: return t
	return {}

func take(t: Dictionary) -> void:
	if bag.has(t.what): said.emit("She already has %s." % THINGS[t.what]); return
	lying.erase(t)
	bag.append(t.what)
	said.emit("Took %s." % THINGS[t.what])

## Work a console. Returns "" if it may go ahead, or what is stopping her.
func stops(act: String) -> String:
	match act:
		"generator":
			if not fuelled:
				if not bag.has("fuel"):
					learn("fuel")
					return "Dry tank. It needs a can of fuel."
				bag.erase("fuel")
				fuelled = true
			if not ship.sleepers.line_up(): learn("line")
		"cryo":
			learn("source")
			if not fused:
				if not bag.has("fuse"):
					learn("line")
					return "The fuse is blown. She needs another one."
				bag.erase("fuse")
				fused = true
		"thaw":
			if not ship.reactor.thawed and not hotline and not bag.has("torch"):
				learn("ice")
				return "Frozen solid. It needs heat."
		"bypass", "start":
			if ship.reactor.coolant() < 1.0: learn("ice")
			if ship.reactor.bypass or act == "bypass": learn("half")
	return ""

func use(act: String) -> void:
	if act == "hotline":
		hotline = not hotline
		said.emit("Hot water is on its way to the coolant tanks in 414." if hotline else "Hot line closed.")

func label() -> String: return "Close the hot line" if hotline else "Open the hot line to the coolant tanks"

func step(delta: float) -> void:
	if ended != "": return
	played += delta
	if ship.sleepers.people() == 0:
		ended = "lost"
		over.emit()
		return
	held = held + delta if ship.sleepers.safe() else 0.0
	if held >= HOLD:
		ended = "won"
		won.emit()

func _process(delta: float) -> void: step(delta)
