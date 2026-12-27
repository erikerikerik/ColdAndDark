class_name RoomTags
extends Control
## Room numbers that stay readable when the painted ones have turned into blocks.

var ship: Ship
var cam: Camera2D

func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE

func _process(_d: float) -> void: queue_redraw()

func _draw() -> void:
	var z := cam.zoom.x
	var show := clampf((1.75 - z) / .35, 0.0, 1.0)
	if show <= 0.0: return
	var view := get_viewport_rect()
	var font := ThemeDB.fallback_font
	var size := int(clampf(z * 34.0, 11.0, 30.0))
	for id in ship.tubes:
		var t: Dictionary = ship.tubes[id]
		for x in range(int(t.x0) + 40, int(t.x1), 1100):
			var p := (Vector2(x, t.y - 34) - cam.get_screen_center_position()) * z + view.size / 2.0
			if z > .5 and view.has_point(p): draw_string(font, p + Vector2(0, size * .8), id, HORIZONTAL_ALIGNMENT_LEFT, -1, int(size * .8), Color(1, .78, .4, show))
	for id in ship.rooms:
		var q := Ship.rect_of(ship.rooms[id])
		var at := (q.position - cam.get_screen_center_position()) * z + view.size / 2.0
		if not view.intersects(Rect2(at, q.size * z)): continue
		if ship.rooms[id].shape == "dome": at.y += 130.0 * z   # on the wall, not in the sky above the glass
		var text := "%03d" % id
		var box := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, size)
		var plate := Rect2(at + Vector2(2, 2), box + Vector2(4, 0))
		draw_rect(plate, Color(.02, .03, .05, .78 * show))
		draw_rect(Rect2(plate.position.x, plate.end.y, plate.size.x, maxf(1.0, size / 9.0)), Color(Color("3a4049").lerp(ship.nodes[id].system_color, clampf(ship.level(id) * 1.6, 0.0, 1.0)), show))
		draw_string(font, plate.position + Vector2(2, font.get_ascent(size) - 1), text, HORIZONTAL_ALIGNMENT_LEFT, -1, size, Color(.62, .66, .74, show).lerp(Color(1, 1, 1, show), clampf(ship.level(id) * 1.6, 0.0, 1.0)))
