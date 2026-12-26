class_name Wheels
extends Node2D
## Draws every hand wheel, its charge gauge, and the batteries.

const STAND := preload("res://art/hi/spinner_stand.png")
const WHEEL := preload("res://art/hi/spinner_wheel.png")
const BATTERY := preload("res://art/hi/battery.png")
var ship: Ship

func _process(_d: float) -> void: queue_redraw()

func _draw() -> void:
	var b := ship.backup
	for id in b.wheels:
		var at: Vector2 = b.wheels[id]
		var seen := Color(.42, .45, .55).lerp(Color.WHITE, clampf(ship.level(id) * 1.3, 0.0, 1.0))
		draw_texture_rect(STAND, Rect2(at + Vector2(-17, -56), Vector2(34, 56)), false, seen)
		for k in b.plugged[id]: draw_texture_rect(BATTERY, Rect2(at + Vector2(-12.5 + k * 13, -17), Vector2(12, 14)), false, seen)
		draw_set_transform(at + Vector2(0, -34), b.angle[id], Vector2(.25, .25))
		draw_texture(WHEEL, Vector2(-60, -60), seen)
		draw_set_transform(Vector2.ZERO)
		var c: float = b.charge[id]
		for k in Backup.BLOCKS:                # one block per minute, same as the bar on screen
			var slot := Rect2(at + Vector2(-11.6 + k * 4.8, -53.2), Vector2(4, 2.6))
			draw_rect(slot, Color("1a1e25"))
			draw_rect(Rect2(slot.position, Vector2(4 * clampf(c * Backup.BLOCKS - k, 0.0, 1.0), 2.6)), b.tint(id) if b.blink(id) > .9 else Color("5a1c14"))
		if c <= 0.0 and ship.level(id) < 1.0 and fmod(Time.get_ticks_msec() / 1000.0 + id * .37, 2.4) < .25:
			draw_rect(Rect2(at + Vector2(-1.2, -53.2), Vector2(2.4, 2.6)), Color("ff4a30"))   # so it can be found in the dark
	for l in b.loose:
		draw_texture_rect(BATTERY, Rect2(l.at + Vector2(-6, -14), Vector2(12, 14)), false, Color(.6, .62, .7).lerp(Color.WHITE, ship.level(l.room)))
		if fmod(Time.get_ticks_msec() / 1000.0, 1.6) < .8: draw_rect(Rect2(l.at + Vector2(-1, -17.5), Vector2(2, 2)), Color("6cf08a"))
