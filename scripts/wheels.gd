class_name Wheels
extends Node2D
## Draws the hand wheels on the back walls, the rollers in 102, their gauges, and the batteries.

const MOUNT := preload("res://art/hi/spinner_mount.png")
const BOX := preload("res://art/hi/spinner_box.png")
const WHEEL := preload("res://art/hi/spinner_wheel.png")
const ROLLERS := preload("res://art/hi/rollers.png")
const BATTERY := preload("res://art/hi/battery.png")
const BOX_AT := {"under": Vector2(-15, 21), "left": Vector2(-46, -8), "right": Vector2(17, -8), "rollers": Vector2(32, -46)}
var ship: Ship

func _process(_d: float) -> void: queue_redraw()

func _draw() -> void:
	var b := ship.backup
	for id in b.wheels:
		var at: Vector2 = b.hung[id].at
		var style: String = b.hung[id].style
		var seen := Color(.42, .45, .55).lerp(Color.WHITE, clampf(ship.level(id) * 1.3, 0.0, 1.0))
		var gauge := at + Vector2(-12, -21.4)
		var box: Vector2 = at + BOX_AT[style]
		if style == "rollers":
			var ground: Vector2 = b.wheels[id]
			draw_texture_rect(ROLLERS, Rect2(ground + Vector2(-32, -23), Vector2(64, 24)), false, seen)
			for x in [-11.0, 9.0]:                  # a mark on each roller, so you can see them turn
				var r: float = b.angle[id] * 1.6
				draw_line(ground + Vector2(x, -4.4), ground + Vector2(x, -4.4) + Vector2(cos(r), sin(r)) * 4.4, Color("2a2f38"), 1.2)
			box = ground + Vector2(29, -55)
			gauge = box + Vector2(3, -8)
			draw_rect(Rect2(gauge - Vector2(2, 2), Vector2(28, 6.6)), Color("8a3224"))
			draw_line(box + Vector2(12, 20), ground + Vector2(23, -14), Color("22252c"), 2.0)
			draw_texture_rect(BOX, Rect2(box, Vector2(30, 20)), false, seen)
		else:
			draw_texture_rect(BOX, Rect2(box, Vector2(30, 20)), false, seen)
			draw_texture_rect(MOUNT, Rect2(at + Vector2(-18, -25), Vector2(36, 44)), false, seen)
			draw_set_transform(at, b.angle[id], Vector2(.25, .25))
			draw_texture(WHEEL, Vector2(-60, -60), seen)
			draw_set_transform(Vector2.ZERO)
		for k in b.plugged[id]: draw_texture_rect(BATTERY, Rect2(box + Vector2(3.2 + k * 12, 3), Vector2(12, 14)), false, seen)
		var c: float = b.charge[id]
		for k in Backup.BLOCKS:                # one block per minute, same as the bar on screen
			var slot := Rect2(gauge + Vector2(k * 4.9, 0), Vector2(4.1, 2.8))
			draw_rect(slot, Color("1a1e25"))
			draw_rect(Rect2(slot.position, Vector2(4.1 * clampf(c * Backup.BLOCKS - k, 0.0, 1.0), 2.8)), b.tint(id) if b.blink(id) > .9 else Color("5a1c14"))
		if c <= 0.0 and ship.level(id) < 1.0 and fmod(Time.get_ticks_msec() / 1000.0 + id * .37, 2.4) < .25:
			draw_rect(Rect2(gauge + Vector2(10.6, 0), Vector2(2.8, 2.8)), Color("ff4a30"))   # so it can be found in the dark
	for l in b.loose:
		draw_texture_rect(BATTERY, Rect2(l.at + Vector2(-6, -14), Vector2(12, 14)), false, Color(.6, .62, .7).lerp(Color.WHITE, ship.level(l.room)))
		if fmod(Time.get_ticks_msec() / 1000.0, 1.6) < .8: draw_rect(Rect2(l.at + Vector2(-1, -17.5), Vector2(2, 2)), Color("6cf08a"))
