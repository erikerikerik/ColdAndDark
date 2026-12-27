class_name Stations
extends Node2D
## The consoles she can use. Lit when they have done their job.

const DESK := preload("res://art/hi/console.png")
const THING := {"fuel": preload("res://art/hi/fuel.png"), "fuse": preload("res://art/hi/fuse.png"), "torch": preload("res://art/hi/torch.png")}
var reactor: Reactor
var ship: Ship

func _process(_d: float) -> void: queue_redraw()

func _draw() -> void:
	for t in ship.job.lying:                   # things to pick up, with a glint so they can be found in the dark
		var pic: Texture2D = THING[t.what]
		var size := pic.get_size() / 4.0
		draw_texture_rect(pic, Rect2(t.at - Vector2(size.x / 2.0, size.y), size), false, Color(.6, .62, .7).lerp(Color.WHITE, ship.level(t.room)))
		var k := fmod(Time.get_ticks_msec() / 1000.0 + t.at.x, 2.4)
		if k < .5: draw_circle(t.at + Vector2(size.x * .2, -size.y * .8), 1.6 * sin(k / .5 * PI), Color("fff3c8"))
	for s in ship.stations:
		var on: bool = {"thaw": reactor.thawed, "pump": reactor.pumping, "bypass": reactor.bypass, "start": reactor.running, "generator": ship.sleepers.generator, "cryo": ship.sleepers.tap, "bow": ship.sleepers.bow, "hotline": ship.job.hotline}[s.act]
		var tint: Color = Ship.SYSTEMS["power" if s.act in ["start", "generator", "bow"] else "engines" if s.act in ["bypass", "hotline"] else "cryo"]
		var at := Vector2(s.x, s.y)
		var live: bool = ship.powered(s.room) or s.act in Ship.BY_HAND
		draw_texture_rect(DESK, Rect2(at + Vector2(-17, -40), Vector2(34, 40)), false, Color(.42, .45, .55).lerp(Color.WHITE, ship.level(s.room)))
		if not live: continue
		draw_colored_polygon(PackedVector2Array([at + Vector2(-11.5, -32.5), at + Vector2(11.5, -32.5), at + Vector2(10.2, -23.5), at + Vector2(-10.2, -23.5)]), Color(tint, .75) if on else Color(.05, .08, .1, .9))
		for k in 3: draw_rect(Rect2(at + Vector2(-9, -31 + k * 2.4), Vector2([14, 8, 11][k], 1)), tint.lightened(.6) if on else Color("5b6773"))
		if not on and fmod(Time.get_ticks_msec() / 1000.0, 1.2) < .6: draw_rect(Rect2(at + Vector2(7, -31), Vector2(2.5, 2.5)), Color("ff9d4d"))
