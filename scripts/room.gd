class_name ShipRoom
extends Node2D
## One room: its painted wall, walkways, and any of the 2016 art that belongs there.
## Keeps a small picture loaded always and swaps in the hi-res one only when you zoom in on it.

const DARK := Color(.11, .135, .21)         # no power at all
const EMERGENCY := Color(1.0, .82, .60)     # hand wheel: warm and a bit weak
var r: Dictionary
var system_color: Color
var level := -1.0                           # power, 0 to 1
var wall: Polygon2D
var path := ""
var close := false

## Show the room at this much power. full = reactor power, which is whiter than the hand wheels.
func show_power(to: float, full: bool) -> void:
	if to > 0.0 and to < .14 and not full: to *= .55 + .45 * float(fmod(Time.get_ticks_msec() / 90.0, 7.0) > 2.0)   # guttering out
	if absf(to - level) < .002: return
	level = to if level < 0.0 else lerpf(level, to, .22)
	var c := DARK.lerp(Color.WHITE if full else EMERGENCY, pow(clampf(level, 0.0, 1.0), .8))
	self_modulate = c
	for k in get_children():
		if k != wall: k.modulate = c
	if wall: wall.material.set_shader_parameter("tint", Vector3(c.r, c.g, c.b))

func show_lamp(on: bool, at := Vector2.ZERO, facing := 1) -> void:
	if wall == null: return
	wall.material.set_shader_parameter("lamp", (1.0 - clampf(level, 0.0, 1.0) * .8) if on else 0.0)
	if on:
		wall.material.set_shader_parameter("her", at)
		wall.material.set_shader_parameter("facing", float(facing))

func setup(room: Dictionary, about: Dictionary) -> void:
	r = room
	system_color = Ship.SYSTEMS[about.system]
	path = "res://art/rooms_hi/%03d.png" % r.id

func _ready() -> void:
	var q := Ship.rect_of(r)
	if r.shape == "pod":
		_picture("pod", q.position, 1.0 / 3.0)
		return
	wall = Polygon2D.new()
	wall.polygon = Ship.outline(r)
	wall.show_behind_parent = true
	wall.material = ShaderMaterial.new()
	wall.material.shader = preload("res://shaders/room_light.gdshader")
	_wear(load("res://art/rooms/%03d.png" % r.id), 1.0)
	add_child(wall)
	if r.id == 308: _picture("tree", Vector2(q.position.x + 330, q.end.y - 408), 1.0 / 3.0)

func _wear(t: Texture2D, density: float) -> void:
	wall.texture = t
	var uv := PackedVector2Array()
	for p in wall.polygon: uv.append((p - Vector2(r.rect[0], r.rect[1])) * density)
	wall.uv = uv

func _picture(file: String, at: Vector2, size: float) -> void:
	var s := Sprite2D.new()
	s.texture = load("res://art/hi/%s.png" % file)
	s.centered = false
	s.position = at
	s.scale = Vector2(size, size)
	add_child(s)

func set_close(on: bool) -> void:
	if on == close or wall == null: return
	close = on
	if on: ResourceLoader.load_threaded_request(path)
	else: _wear(load("res://art/rooms/%03d.png" % r.id), 1.0)

func _process(_d: float) -> void:
	if close and wall.texture.get_width() == int(r.rect[2]) and ResourceLoader.load_threaded_get_status(path) == ResourceLoader.THREAD_LOAD_LOADED:
		_wear(ResourceLoader.load_threaded_get(path), 4.0)

func _draw() -> void:
	var q := Ship.rect_of(r)
	if r.shape == "dome": _glass(q)
	if r.shape != "pod":
		for y in r.levels:
			if y < q.end.y - 8: _walkway(y)
		var o := Ship.outline(r)
		o.append(o[0])
		draw_polyline(o, Color("0a0c10"), 3.0)

func _walkway(y: float) -> void:
	var s := Ship.span_at(r, y)
	var w := s.y - s.x
	for x in range(int(s.x) + 16, int(s.y), 48):
		draw_rect(Rect2(x, y - 22, 2.5, 22), Color("2c323c"))
		draw_rect(Rect2(x, y - 22, .75, 22), Color("76828f"))
	draw_rect(Rect2(s.x, y - 23, w, 2.5), Color("39414d"))
	draw_rect(Rect2(s.x, y - 23, w, .75), Color("93a0b0"))
	draw_rect(Rect2(s.x, y - 12, w, 1), Color("39414d"))
	draw_rect(Rect2(s.x, y, w, 8), Color("0c0e13"))
	draw_rect(Rect2(s.x, y, w, 2), Color("5d6877"))
	draw_rect(Rect2(s.x, y, w, .5), Color("a8b4c4"))
	for x in range(int(s.x) + 4, int(s.y) - 6, 8):
		draw_rect(Rect2(x, y + 3, 5.5, 3.5), Color("272c35"))
		draw_rect(Rect2(x, y + 6, 5.5, .5), Color("4c5563"))

func _glass(q: Rect2) -> void:
	# Everything above the top gallery is glazing, ribbed the way the tree-room sketch has it.
	var cut: float = r.levels[0] - 130.0
	var top: PackedVector2Array = Geometry2D.intersect_polygons(Ship.outline(r), PackedVector2Array([Vector2(q.position.x - 9, q.position.y - 9), Vector2(q.end.x + 9, q.position.y - 9), Vector2(q.end.x + 9, cut), Vector2(q.position.x - 9, cut)]))[0]
	draw_colored_polygon(top, Color("0a1424"))
	var rng := RandomNumberGenerator.new()
	rng.seed = 47
	for i in 240:
		var p := Vector2(rng.randf_range(q.position.x, q.end.x), rng.randf_range(q.position.y, cut))
		if Geometry2D.is_point_in_polygon(p, top): draw_rect(Rect2(p, Vector2.ONE * rng.randf_range(.4, 1.4)), Color(.8, .88, 1, rng.randf_range(.25, 1)))
	var hub := Vector2(q.get_center().x, q.position.y + 4)
	for i in range(1, 8):
		var foot := Vector2(q.position.x + q.size.x * i / 8.0, cut)
		draw_line(hub, foot, Color("2a3444"), 5.0)
		draw_line(hub + Vector2(-1, 0), foot + Vector2(-1.5, 0), Color("8296ad"), 1.0)
	draw_rect(Rect2(q.position.x, cut - 3, q.size.x, 7), Color("39465a"))
	draw_rect(Rect2(q.position.x, cut - 3, q.size.x, 1.2), Color("a2b4ca"))
