class_name Stations
extends Node2D
## The consoles she can use. Lit when they have done their job.

var reactor: Reactor

func _process(_d: float) -> void: queue_redraw()

func _draw() -> void:
	for s in reactor.stations:
		var on: bool = {"thaw": reactor.thawed, "pump": reactor.pumping, "bypass": reactor.bypass, "start": reactor.running}[s.act]
		var tint: Color = Ship.SYSTEMS["power" if s.act == "start" else "engines" if s.act == "bypass" else "cryo"]
		var at := Vector2(s.x, s.y)
		draw_rect(Rect2(at + Vector2(-5, -20), Vector2(10, 20)), Color("14181f"))
		draw_rect(Rect2(at + Vector2(-15, -36), Vector2(30, 18)), Color("14181f"))
		draw_rect(Rect2(at + Vector2(-13, -34), Vector2(26, 14)), tint.darkened(.35) if on else Color("2a323e"))
		for k in 3: draw_rect(Rect2(at + Vector2(-10, -31 + k * 4), Vector2([18, 10, 14][k], 2)), tint.lightened(.5) if on else Color("66727f"))
		if not on and fmod(Time.get_ticks_msec() / 1000.0, 1.2) < .6: draw_rect(Rect2(at + Vector2(9, -23), Vector2(3, 3)), Color("ff9d4d"))
