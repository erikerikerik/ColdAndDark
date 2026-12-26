class_name ShipRoom
extends Node2D
## One room: back wall, its number, and any of the 2016 art that belongs there.

const DIGITS := ["01110100011001110101110011000101110", "00100011000010000100001000010001110", "01110100010000100010001000100011111",
	"11111000100010000010000011000101110", "00010001100101010010111110001000010", "11111100001111000001000011000101110",
	"00110010001000011110100011000101110", "11111000010001000100010000100001000", "01110100011000101110100011000101110", "01110100011000101111000010001001100"]
const ART := {  # number: [texture, x, y from the room's bottom-left]
	102: ["cryo_pods", 28, -14], 308: ["tree", 330, 0],
}
var r: Dictionary
var system_color: Color
var lit := false: set = _set_lit   # does this room have power?
var art: Texture2D  # kept here: a texture loaded inside _draw is freed before it reaches the screen

const UNLIT := Color(.7, .74, .84)

func _set_lit(on: bool) -> void:
	if on == lit: return
	lit = on
	queue_redraw()
	if is_inside_tree(): create_tween().tween_property(self, "modulate", Color.WHITE if on else UNLIT, .35)

func setup(room: Dictionary, about: Dictionary) -> void:
	r = room
	system_color = Ship.SYSTEMS[about.system]
	if ART.has(r.id): art = load("res://art/%s.png" % ART[r.id][0])

func _ready() -> void:
	modulate = Color.WHITE if lit else UNLIT
	var q := Ship.rect_of(r)
	if r.shape == "pod":
		var s := Sprite2D.new()
		s.texture = load("res://art/pod.png")
		s.centered = false
		s.position = q.position
		s.show_behind_parent = true
		add_child(s)
		return
	var wall := Polygon2D.new()
	wall.polygon = Ship.outline(r)
	var painted := "res://art/rooms/%03d.png" % r.id   # tools/paint_rooms.py, or painted over by hand
	wall.texture = load(painted) if ResourceLoader.exists(painted) else load("res://art/wall_0.png")
	wall.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	var uv := PackedVector2Array()
	for p in wall.polygon:  # anchored bottom-left so the floor lands on the floor
		uv.append(p - Vector2(q.position.x, q.end.y))
	wall.uv = uv
	wall.show_behind_parent = true
	add_child(wall)

func _draw() -> void:
	var q := Ship.rect_of(r)
	var line := Color("0a0c10")
	if r.shape != "pod":
		for y in r.levels:
			if y < q.end.y - 8: _walkway(y)
	if r.shape == "dome": _glass(q)
	if art:
		var a: Array = ART[r.id]
		draw_texture(art, Vector2(q.position.x + a[1], q.end.y + a[2] - art.get_height()))
	var o := Ship.outline(r)
	o.append(o[0])
	if r.shape != "pod": draw_polyline(o, line, 4.0)
	_number(q)

func _walkway(y: float) -> void:
	var s := Ship.span_at(r, y)
	draw_rect(Rect2(s.x, y, s.y - s.x, 8), Color("0a0c10"))
	draw_rect(Rect2(s.x, y, s.y - s.x, 2), Color("66717f"))
	for x in range(int(s.x) + 4, int(s.y) - 6, 8):
		draw_rect(Rect2(x, y + 3, 5, 3), Color("2a2f38"))
	for x in range(int(s.x) + 16, int(s.y), 48):
		draw_rect(Rect2(x, y - 22, 2, 22), Color("3a414d"))
	draw_rect(Rect2(s.x, y - 22, s.y - s.x, 2), Color("4c5563"))

func _glass(q: Rect2) -> void:
	# Everything above the top gallery is glazing, ribbed the way the tree-room sketch has it.
	var top := PackedVector2Array()
	var cut: float = r.levels[0] - 130.0
	for p in Geometry2D.intersect_polygons(Ship.outline(r), PackedVector2Array([Vector2(q.position.x - 9, q.position.y - 9), Vector2(q.end.x + 9, q.position.y - 9), Vector2(q.end.x + 9, cut), Vector2(q.position.x - 9, cut)]))[0]:
		top.append(p)
	draw_colored_polygon(top, Color("0d1a2b"))
	var hub := Vector2(q.get_center().x, q.position.y + 4)
	for i in 9:
		draw_line(hub, Vector2(q.position.x + q.size.x * i / 8.0, cut), Color("51637a"), 3.0) if i > 0 and i < 8 else null
	draw_line(Vector2(q.position.x, cut), Vector2(q.end.x, cut), Color("7f93ab"), 4.0)

func _number(q: Rect2) -> void:
	var px := 6.0
	var at := q.position + Vector2(20, 38)
	match r.shape:
		"dome": at = Vector2(q.position.x + 40, r.levels[0] - 100); px = 10.0
		"wedge": at = q.position + Vector2(240, 48); px = 12.0
		"round": at = q.position + Vector2(q.size.x / 2 - 51, 48)
		"pod": at = q.position + Vector2(304, 16)
	if r.id == 102: at.x = q.position.x + 196
	if r.id == 414: at = q.position + Vector2(312, 34); px = 10.0
	draw_rect(Rect2(at - Vector2(px, px) * 1.5, Vector2(20, 12.5) * px), Color(.04, .05, .07, .72))
	var s := "%03d" % r.id
	for i in 3:
		var bits: String = DIGITS[int(s[i])]
		for b in 35:
			if bits[b] == "1":
				var c := at + Vector2(i * 6 + b % 5, b / 5) * px
				draw_rect(Rect2(c + Vector2(px, px) / 3, Vector2(px, px)), Color(0, 0, 0, .55))
	for i in 3:
		var bits: String = DIGITS[int(s[i])]
		for b in 35:
			if bits[b] == "1":
				draw_rect(Rect2(at + Vector2(i * 6 + b % 5, b / 5) * px, Vector2(px, px)), Color("dfe4ea"))
	draw_rect(Rect2(at + Vector2(0, 8.5 * px), Vector2(17 * px, px)), system_color.lerp(Color("30353d"), .1 if lit else .5))
