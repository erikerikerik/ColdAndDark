class_name Ship
extends Node2D
## Builds the whole ship from data/ship.json (shape) and data/rooms.json (names, notes).

const SYSTEMS := {  # the six colours from "look and feel svg.svg"
	"power": Color("ffe600"), "engines": Color("ff1700"), "nav": Color("2b5cff"),
	"life": Color("00ff1a"), "cryo": Color("00e5ff"), "crew": Color("ef00ff"),
}
var data: Dictionary
var info: Dictionary
var rooms := {}   # number -> dictionary from ship.json
var links: Array = []
var reactor: Reactor
var backup: Backup
var sleepers: Sleepers
var job: Job
var stations: Array[Dictionary] = []
var tubes := {}        # "J1" -> dictionary from ship.json
var tube_nodes := {}
var hatches: Array[Dictionary] = []   # {tube, room, x, y: tube floor, floor: room floor, up: the room is above the tube}
var layout: Dictionary   # where things hang on each wall, from tools/paint_rooms.py
var link_nodes: Array[ShipLinks] = []
var nodes := {}   # number -> ShipRoom

func _ready() -> void:
	data = JSON.parse_string(FileAccess.get_file_as_string("res://data/ship.json"))
	info = JSON.parse_string(FileAccess.get_file_as_string("res://data/rooms.json"))
	links = data.links
	layout = JSON.parse_string(FileAccess.get_file_as_string("res://data/layout.json"))
	_build_hull()
	for t in data.tubes:
		var pipe := Tube.new()
		pipe.name = "Tube" + t.id
		pipe.t = t
		tubes[t.id] = t
		tube_nodes[t.id] = pipe
		add_child(pipe)
	for r in data.rooms:
		r.id = int(r.id)
		rooms[r.id] = r
		var node := ShipRoom.new()
		node.name = "Room%03d" % r.id
		node.setup(r, info["%03d" % r.id])
		add_child(node)
		nodes[r.id] = node
	reactor = Reactor.new()
	reactor.name = "Reactor"
	reactor.setup(self)
	add_child(reactor)
	var hall := ReactorHall.new()
	hall.name = "ReactorHall"
	hall.setup(rooms[414], reactor)
	hall.show_behind_parent = true
	hall.position -= nodes[414].position
	nodes[414].add_child(hall)
	_cut_hatches()
	sleepers = Sleepers.new()
	sleepers.name = "Sleepers"
	sleepers.setup(self)
	add_child(sleepers)
	stations = reactor.stations.duplicate()
	job = Job.new()
	job.name = "Job"
	job.setup(self)
	add_child(job)
	for s in Job.CONSOLES:
		var at := job.spot(s[1], s[2])
		stations.append({"act": s[0], "room": s[1], "x": at.x, "y": at.y})
	backup = Backup.new()
	backup.name = "Backup"
	backup.setup(self)
	add_child(backup)
	for l in links:
		var n := ShipLinks.new()
		n.ship = self
		n.link = l
		link_nodes.append(n)
		add_child(n)
	var ways := Hatches.new()
	ways.name = "Hatches"
	ways.ship = self
	add_child(ways)
	var hand := Wheels.new()
	hand.name = "Wheels"
	hand.ship = self
	add_child(hand)
	var desks := Stations.new()
	desks.name = "Stations"
	desks.reactor = reactor
	desks.ship = self
	add_child(desks)

## Power in a room, 0 to 1. The reactor beats everything; without it there are only the hand wheels.
func level(id: int) -> float:
	return maxf(sleepers.steady(id), backup.level(id))

func by_reactor(id: int) -> bool:
	return reactor.reach > 0.0 and rect_of(rooms[id]).get_center().distance_to(rect_of(rooms[414]).get_center()) <= reactor.reach

func powered(id: int) -> bool: return level(id) >= Backup.ENOUGH

func _process(_d: float) -> void:
	for id in nodes: nodes[id].show_power(maxf(sleepers.steady(id), backup.light(id)), by_reactor(id))
	for n in link_nodes:
		var best: float = maxf(nodes[int(n.link.a)].level, nodes[int(n.link.b)].level)
		n.modulate = Color(.2, .23, .32).lerp(Color.WHITE, clampf(best, 0.0, 1.0))
	if reactor.pumping and not powered(414):
		reactor.pumping = false
		reactor.said.emit("The pump died with the power.")

## Use a console. Valves turn by hand; everything else needs power in the room.
func use_station(s: Dictionary) -> void:
	if not s.act in BY_HAND and not powered(s.room):
		reactor.said.emit("The console is dead. Spin the backup in this room.")
		return
	var why := job.stops(s.act)
	if why != "": job.said.emit(why)
	elif s.act == "hotline": job.use(s.act)
	elif s.act in FEED: sleepers.use(s.act)
	else: reactor.use(s.act)

const FEED := ["generator", "cryo", "bow"]
const BY_HAND := ["bypass", "cryo", "hotline"]   # valves and breakers: no power needed

func station_label(s: Dictionary) -> String:
	if s.act == "hotline": return job.label()
	return sleepers.label(s.act) if s.act in FEED else reactor.label(s.act)

## The console within arm's reach, or {}.
func station_near(room: int, at: Vector2) -> Dictionary:
	for s in stations:
		if s.room == room and absf(s.x - at.x) < 34.0 and absf(s.y - at.y) < 4.0: return s
	return {}

## Not every room has a hatch, but every tube has several. Ladders hang where paint_rooms.py found a gap in the furniture.
func _cut_hatches() -> void:
	for t in data.tubes:
		var few: bool = t.over.size() + t.under.size() < 6
		for side in [[t.over, true], [t.under, false]]:
			for n in side[0]:
				var id := int(n)
				if not few and (id * 7 + 3) % 5 > 2: continue
				var l: Dictionary = layout.get("%03d" % id, {})
				if not l.has("ladder"): continue
				var x: float = rooms[id].rect[0] + l.ladder
				if x < t.x0 - 60 or x > t.x1 + 60: continue
				x = clampf(x, t.x0 + 30, t.x1 - 30)
				hatches.append({"tube": t.id, "room": id, "x": x, "y": float(t.y), "floor": float(rooms[id].levels[-1]), "up": side[1]})

func _build_hull() -> void:
	var src := TileSetAtlasSource.new()
	src.texture = load("res://art/hi/hull.png")
	src.texture_region_size = Vector2i(32, 32)
	for y in 8:
		for x in 8:
			src.create_tile(Vector2i(x, y))
	for x in 16:
		src.create_tile(Vector2i(x, 8))
	var ts := TileSet.new()
	ts.tile_size = Vector2i(32, 32)
	ts.add_source(src, 0)
	var layer := TileMapLayer.new()
	layer.name = "Hull"
	layer.modulate = Color(.62, .66, .78)
	layer.scale = Vector2(.25, .25)   # hull art has 4 pixels per game unit
	layer.tile_set = ts
	add_child(layer)
	var solid := {}
	for run in data.hull_runs:
		for x in range(int(run[1]), int(run[2])):
			solid[Vector2i(x, int(run[0]))] = true
	for c: Vector2i in solid:
		var edge := 0
		if not solid.has(c + Vector2i.UP): edge |= 1
		if not solid.has(c + Vector2i.RIGHT): edge |= 2
		if not solid.has(c + Vector2i.DOWN): edge |= 4
		if not solid.has(c + Vector2i.LEFT): edge |= 8
		layer.set_cell(c, 0, Vector2i(edge, 8) if edge else Vector2i(posmod(c.x, 8), posmod(c.y, 8)))

## Swap hi-res pictures in for rooms near the camera, and out again.
func look_from(centre: Vector2, seen: Vector2, zoom: float) -> void:
	var area := Rect2(centre - seen / 2.0, seen).grow(120)
	for id in nodes: nodes[id].set_close(zoom > 1.0 and area.intersects(rect_of(rooms[id])))

static func rect_of(r: Dictionary) -> Rect2:
	return Rect2(r.rect[0], r.rect[1], r.rect[2], r.rect[3])

static func outline(r: Dictionary) -> PackedVector2Array:
	var p := PackedVector2Array()
	if r.has("poly"):
		for v in r.poly: p.append(Vector2(v[0], v[1]))
	else:
		var q := rect_of(r)
		p = PackedVector2Array([q.position, Vector2(q.end.x, q.position.y), q.end, Vector2(q.position.x, q.end.y)])
	return p

## Left and right limits of the floor at height y inside a room.
static func span_at(r: Dictionary, y: float) -> Vector2:
	if not r.has("poly"):
		return Vector2(r.rect[0], r.rect[0] + r.rect[2])
	var p := outline(r)
	var hit: Array[float] = []
	for i in p.size():
		var a := p[i]
		var b := p[(i + 1) % p.size()]
		if (a.y <= y) != (b.y <= y):
			hit.append(a.x + (y - a.y) / (b.y - a.y) * (b.x - a.x))
	hit.sort()
	return Vector2(hit[0], hit[-1]) if hit.size() > 1 else Vector2(r.rect[0], r.rect[0] + r.rect[2])

func room_at(p: Vector2) -> int:
	for id in rooms:
		if rect_of(rooms[id]).has_point(p) and Geometry2D.is_point_in_polygon(p, outline(rooms[id])):
			return id
	return -1
