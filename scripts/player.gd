class_name Player
extends Node2D
## Her. In the chair she is fast, can carry three batteries and use the rollers in 102.
## Out of it she crawls: slow and one battery at most, but she fits through the Jefferies tubes and needs no power.

signal said(text: String)

const SPEED := 190.0
const CRAWL := 62.0
const CLIMB := 70.0
const BODY := preload("res://art/hi/hero_body.png")
const WHEEL := preload("res://art/hi/hero_wheel.png")
const CHAIR := preload("res://art/hi/hero_chair.png")
const PULL := [preload("res://art/hi/hero_crawl_0.png"), preload("res://art/hi/hero_crawl_1.png"), preload("res://art/hi/hero_crawl_2.png"), preload("res://art/hi/hero_crawl_1.png")]
var ship: Ship
var room := 102               # the room she is in, or last left if she is in a tube
var tube := ""                # "" or the tube she is in
var level := 0.0
var riding := false
var facing := 1
var in_chair := true
var chair_room := 102
var chair_at := Vector2.ZERO
var chair_load := 0           # batteries left on the seat
var wheel_turn := 0.0
var crawled := 0.0
var climbing := false

func _ready() -> void:
	z_index = 5

func place(id: int, x := -1.0, y := -1.0) -> void:
	room = id
	tube = ""
	var lv: Array = ship.rooms[id].levels
	level = lv[-1]
	if y >= 0.0:
		for v in lv:
			if absf(v - y) < absf(level - y): level = v
	var q := Ship.rect_of(ship.rooms[id])
	position = Vector2(x if x >= 0.0 else q.get_center().x, level)

func limits() -> Vector2:
	if tube != "": return Vector2(ship.tubes[tube].x0 + 26, ship.tubes[tube].x1 - 26)
	if ship.rooms[room].shape == "pod":
		var q := Ship.rect_of(ship.rooms[room])
		return Vector2(q.position.x + 12, q.position.x + 215)
	var s := Ship.span_at(ship.rooms[room], level - 4)
	return Vector2(s.x + 14, s.y - 14)

func roll(dx: float) -> void:
	if riding or dx == 0.0: return
	facing = 1 if dx > 0 else -1
	var s := limits()
	var was := position.x
	var x := position.x + dx
	if tube == "" and (x < s.x or x > s.y):
		var next := through(facing)
		if next != -1:
			var y := level
			room = next
			level = ship.rooms[next].levels[0]
			for v in ship.rooms[next].levels:
				if absf(v - y) < absf(level - y): level = v
			s = limits()
			x = s.x if facing > 0 else s.y
			was = x
	position = Vector2(clampf(x, s.x, s.y), level)
	wheel_turn += (position.x - was) / 9.8
	crawled += absf(position.x - was)
	queue_redraw()

## Room on the other side of a door or passage at this level, or -1.
func through(dir: int) -> int:
	for l in ship.links:
		if l.kind in ["lift", "inner", "tower"]: continue
		var a := int(l.a)
		var b := int(l.b)
		if a != room and b != room: continue
		var other := b if a == room else a
		var right := Ship.rect_of(ship.rooms[other]).position.x > Ship.rect_of(ship.rooms[room]).position.x
		if right == (dir > 0) and absf(l.y - level) <= 48.0:
			return other
	return -1

## Where a lift would take her from here: [room, level, shaft x], or [].
func lift(dir: int) -> Array:
	if tube != "": return []
	for l in ship.links:
		if l.kind == "inner" and int(l.a) == room and absf(l.x - position.x) < 28:
			if dir > 0 and l.y0 == level: return [room, l.y1, l.x]
			if dir < 0 and l.y1 == level: return [room, l.y0, l.x]
		elif l.kind == "lift" and absf(l.x - position.x) < 28:
			if dir > 0 and int(l.a) == room and level == ship.rooms[room].levels[-1]: return [int(l.b), ship.rooms[int(l.b)].levels[0], l.x]
			if dir < 0 and int(l.b) == room and level == ship.rooms[room].levels[0]: return [int(l.a), ship.rooms[int(l.a)].levels[-1], l.x]
		elif l.kind == "tower":
			if dir < 0 and int(l.b) == room and absf(l.x - position.x) < 28: return [int(l.a), l.y, l.x]
			if dir > 0 and int(l.a) == room and position.x < limits().x + 40: return [int(l.b), ship.rooms[int(l.b)].levels[-1], l.x]
	return []

## The hatch she could go through in this direction, or {}.
func hatch(dir: int) -> Dictionary:
	for h in ship.hatches:
		if absf(h.x - position.x) > 22.0: continue
		if tube == "":
			if h.room == room and level == h.floor and h.up == (dir > 0): return h
		elif h.tube == tube and h.up == (dir < 0): return h
	return {}

func ride(dir: int) -> void:
	if riding: return
	var to := lift(dir)
	if to.is_empty():
		var h := hatch(dir)
		if h: climb(h)
		return
	if to[0] != room and not ship.powered(room):        # lifts between rooms need power; the ones inside a hall are hand winches
		said.emit("The lift is dead. Spin the backup in this room.")
		return
	riding = true
	var t := create_tween()
	t.tween_property(self, "position:x", to[2], 1.2 if ship.rooms[room].shape == "pod" else .1)
	t.tween_property(self, "position:y", to[1], absf(to[1] - level) / 260.0)
	room = to[0]
	level = to[1]
	if ship.rooms[room].shape == "pod":
		t.tween_property(self, "position:x", limits().x, 1.2)
	t.tween_callback(func(): riding = false)

func climb(h: Dictionary) -> void:
	if in_chair: leave_chair()
	riding = true
	climbing = true
	var into := tube == ""
	var y: float = h.y if into else h.floor
	var t := create_tween()
	t.tween_property(self, "position:x", h.x, .25)
	t.tween_property(self, "position:y", y, maxf(absf(y - position.y) / CLIMB, .5))
	t.tween_callback(func():
		riding = false
		climbing = false)
	arrive(h)

## Bookkeeping for a trip through a hatch, without the animation.
func arrive(h: Dictionary) -> void:
	if tube == "":
		tube = h.tube
		level = h.y
	else:
		tube = ""
		room = h.room
		level = h.floor
	queue_redraw()

func leave_chair() -> void:
	in_chair = false
	chair_room = room
	chair_at = position
	chair_load = maxi(ship.backup.carried - 1, 0)
	ship.backup.carried -= chair_load
	ship.backup.carry_max = 1
	said.emit("She leaves the chair here.")

func chair_near() -> bool:
	return not in_chair and tube == "" and room == chair_room and absf(position.x - chair_at.x) < 26.0 and absf(level - chair_at.y) < 4.0

func take_chair() -> void:
	in_chair = true
	position.x = chair_at.x
	ship.backup.carry_max = Backup.CARRY
	ship.backup.carried += chair_load
	chair_load = 0
	queue_redraw()

func _process(delta: float) -> void:
	if ship == null: return
	var seen := .35 if tube != "" else clampf(ship.level(room) * 1.4, 0.0, 1.0)
	modulate = Color(.62, .64, .74).lerp(Color.WHITE, seen)
	var eyes := position + (Vector2(facing * 6, -31) if in_chair else Vector2(facing * 18, -13))
	for id in ship.nodes: ship.nodes[id].show_lamp(tube == "" and id == room, eyes, facing)
	for id in ship.tube_nodes: ship.tube_nodes[id].show_lamp(id == tube, eyes, facing)
	if in_chair and room == 102 and ship.backup.speed[102] > 0.0:      # on the rollers: wheels spin, she stays put
		wheel_turn += ship.backup.speed[102] * delta * 16.0 * facing
		queue_redraw()
	if climbing or not in_chair: queue_redraw()
	if get_viewport().gui_get_focus_owner() is LineEdit: return
	var fast := 3.0 if Input.is_key_pressed(KEY_SHIFT) else 1.0
	var dx := int(Input.is_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT)) - int(Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT))
	roll(dx * (SPEED if in_chair else CRAWL) * fast * delta)
	if Input.is_key_pressed(KEY_W) or Input.is_key_pressed(KEY_UP): ride(-1)
	elif Input.is_key_pressed(KEY_S) or Input.is_key_pressed(KEY_DOWN): ride(1)

func _draw() -> void:
	if in_chair:
		_chair(Vector2.ZERO, wheel_turn, BODY)
		return
	if tube == "" and room == chair_room or absf(chair_at.x - position.x) < 1400.0: _chair(chair_at - position, 0.0, CHAIR)
	if climbing: draw_set_transform(Vector2(5, -20), -PI / 2, Vector2(.25, .25))
	else: draw_set_transform(Vector2.ZERO, 0, Vector2(.25 * facing, .25))
	draw_texture(PULL[int((crawled if not climbing else position.y) / 7.0) % 4], Vector2(-136, -96))

func _chair(at: Vector2, turn: float, art: Texture2D) -> void:
	# art has 4 pixels per game unit
	draw_set_transform(at + Vector2(facing, -10), turn, Vector2(.25 * facing, .25))
	draw_texture(WHEEL, Vector2(-84, -120))
	draw_set_transform(at, 0, Vector2(.25 * facing, .25))
	draw_texture(art, Vector2(-80, -160))
