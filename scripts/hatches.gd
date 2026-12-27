class_name Hatches
extends Node2D
## Hatches and ladders between rooms and Jefferies tubes, plus the clocks on the cryo bays.

const LADDER := preload("res://art/hi/ladder.png")
const HATCH := preload("res://art/hi/hatch.png")
var ship: Ship

func _ready() -> void: texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
func _process(_d: float) -> void: queue_redraw()

func _draw() -> void:
	for h in ship.hatches:
		var seen := Color(.34, .37, .47).lerp(Color.WHITE, ship.level(h.room))
		var top := minf(h.y, h.floor)
		draw_set_transform(Vector2(h.x - 10, top), 0, Vector2(.25, .25))
		draw_texture_rect(LADDER, Rect2(0, 0, 80, absf(h.y - h.floor) * 4), true, seen)
		draw_set_transform(Vector2.ZERO)
		var lid: float = h.floor - 1 if h.up else Ship.rect_of(ship.rooms[h.room]).position.y - 5
		draw_texture_rect(HATCH, Rect2(h.x - 18, lid, 36, 10), false, seen)
	var font := ThemeDB.fallback_font
	for id in ship.sleepers.bays:
		var q := Ship.rect_of(ship.rooms[id])
		var at := q.position + Vector2({102: 186.0, 103: 16.0, 105: 234.0}[id], 70)
		var s := ship.sleepers
		var c := Color("5a1c14") if s.lost.has(id) else (Color("ff4a30") if s.left[id] < 600 else (Color("ffb43c") if s.left[id] < 3600 else Color("6fe6f2")))
		draw_rect(Rect2(at, Vector2(70, 17)), Color("2b313b"))
		draw_rect(Rect2(at + Vector2(1.5, 1.5), Vector2(67, 14)), Color("06090d"))
		draw_set_transform(at + Vector2(6, 13), 0, Vector2(.25, .25))
		draw_string(font, Vector2.ZERO, "0:00:00" if s.lost.has(id) else Sleepers.clock(s.left[id]), HORIZONTAL_ALIGNMENT_LEFT, -1, 52, c)
		draw_set_transform(Vector2.ZERO)
		for k in s.bays[id]: draw_rect(Rect2(at + Vector2(52 + k % 3 * 5, 3.6 + k / 3 * 5.4), Vector2(3, 3.6)), c)
