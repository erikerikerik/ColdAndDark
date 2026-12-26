class_name Player
extends Node2D
## Placeholder hero in her chair. She can roll through doors and ride lifts, nothing else yet.

const SPEED := 190.0
const BODY := preload("res://art/hi/hero_body.png")
const WHEEL := preload("res://art/hi/hero_wheel.png")
var ship: Ship
var room := 102
var level := 0.0
var riding := false
var facing := 1
signal said(text: String)

func _ready() -> void:
	z_index = 5

func place(id: int, x := -1.0, y := -1.0) -> void:
	room = id
	var lv: Array = ship.rooms[id].levels
	level = lv[-1]
	if y >= 0.0:
		for v in lv:
			if absf(v - y) < absf(level - y): level = v
	var q := Ship.rect_of(ship.rooms[id])
	position = Vector2(x if x >= 0.0 else q.get_center().x, level)

func limits() -> Vector2:
	if ship.rooms[room].shape == "pod":
		var q := Ship.rect_of(ship.rooms[room])
		return Vector2(q.position.x + 12, q.position.x + 215)
	var s := Ship.span_at(ship.rooms[room], level - 4)
	return Vector2(s.x + 14, s.y - 14)

func roll(dx: float) -> void:
	if riding or dx == 0.0: return
	facing = 1 if dx > 0 else -1
	var s := limits()
	var x := position.x + dx
	if x < s.x or x > s.y:
		var next := through(facing)
		if next != -1:
			var y := level
			room = next
			level = ship.rooms[next].levels[0]
			for v in ship.rooms[next].levels:
				if absf(v - y) < absf(level - y): level = v
			s = limits()
			x = s.x if facing > 0 else s.y
	position = Vector2(clampf(x, s.x, s.y), level)
	queue_redraw()

## Room on the other side of a door or passage at this level, or -1.
func through(dir: int) -> int:
	for l in ship.links:
		if l.kind in ["lift", "inner"]: continue
		var a := int(l.a)
		var b := int(l.b)
		if a != room and b != room: continue
		if l.kind == "tower": continue
		var other := b if a == room else a
		var right := Ship.rect_of(ship.rooms[other]).position.x > Ship.rect_of(ship.rooms[room]).position.x
		if right == (dir > 0) and absf(l.y - level) <= 48.0:
			return other
	return -1

## Where up/down would take her from here: [room, level, shaft x], or [].
func lift(dir: int) -> Array:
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

func ride(dir: int) -> void:
	if riding: return
	var to := lift(dir)
	if to.is_empty(): return
	if to[0] != room and not ship.powered(room):        # lifts between rooms need power; the ones inside a hall are hand winches
		said.emit("The lift is dead. Spin the backup in this room.")
		return
	riding = true
	var from := room
	var t := create_tween()
	if ship.rooms[from].shape == "pod":
		t.tween_property(self, "position:x", to[2], 1.2)
	else:
		t.tween_property(self, "position:x", to[2], 0.1)
	t.tween_property(self, "position:y", to[1], absf(to[1] - level) / 260.0)
	room = to[0]
	level = to[1]
	if ship.rooms[room].shape == "pod":
		t.tween_property(self, "position:x", limits().x, 1.2)
	t.tween_callback(func(): riding = false)

func _process(delta: float) -> void:
	if ship == null: return
	modulate = Color(.62, .64, .74).lerp(Color.WHITE, clampf(ship.level(room) * 1.4, 0.0, 1.0))
	for id in ship.nodes: ship.nodes[id].show_lamp(id == room, position + Vector2(facing * 6, -31), facing)
	if get_viewport().gui_get_focus_owner() is LineEdit: return
	var fast := 3.0 if Input.is_key_pressed(KEY_SHIFT) else 1.0
	var dx := int(Input.is_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT)) - int(Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT))
	roll(dx * SPEED * fast * delta)
	if Input.is_key_pressed(KEY_W) or Input.is_key_pressed(KEY_UP): ride(-1)
	elif Input.is_key_pressed(KEY_S) or Input.is_key_pressed(KEY_DOWN): ride(1)

func _draw() -> void:
	# art has 4 pixels per game unit; her wheel turns with the ground she covers
	draw_set_transform(Vector2(facing, -10), position.x / 9.8, Vector2(.25 * facing, .25))
	draw_texture(WHEEL, Vector2(-84, -120))
	draw_set_transform(Vector2(0, 0), 0, Vector2(.25 * facing, .25))
	draw_texture(BODY, Vector2(-80, -160))
