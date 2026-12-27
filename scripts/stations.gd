class_name Stations
extends Node2D
## The consoles she can use. Lit when they have done their job.

const DESK := preload("res://art/hi/console.png")
var reactor: Reactor
var ship: Ship

func _process(_d: float) -> void: queue_redraw()

func _draw() -> void:
	for s in ship.stations:
		var on: bool = {"thaw": reactor.thawed, "pump": reactor.pumping, "bypass": reactor.bypass, "start": reactor.running, "generator": ship.sleepers.generator, "cryo": ship.sleepers.tap}[s.act]
		var tint: Color = Ship.SYSTEMS["power" if s.act in ["start", "generator"] else "engines" if s.act == "bypass" else "cryo"]
		var at := Vector2(s.x, s.y)
		var live: bool = ship.powered(s.room) or s.act in Ship.BY_HAND
		draw_texture_rect(DESK, Rect2(at + Vector2(-17, -40), Vector2(34, 40)), false, Color(.42, .45, .55).lerp(Color.WHITE, ship.level(s.room)))
		if not live: continue
		draw_colored_polygon(PackedVector2Array([at + Vector2(-11.5, -32.5), at + Vector2(11.5, -32.5), at + Vector2(10.2, -23.5), at + Vector2(-10.2, -23.5)]), Color(tint, .75) if on else Color(.05, .08, .1, .9))
		for k in 3: draw_rect(Rect2(at + Vector2(-9, -31 + k * 2.4), Vector2([14, 8, 11][k], 1)), tint.lightened(.6) if on else Color("5b6773"))
		if not on and fmod(Time.get_ticks_msec() / 1000.0, 1.2) < .6: draw_rect(Rect2(at + Vector2(7, -31), Vector2(2.5, 2.5)), Color("ff9d4d"))
