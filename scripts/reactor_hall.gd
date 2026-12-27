class_name ReactorHall
extends Node2D
## Room 414's show: plasma column, three tanks, coolant loop, pump, steam and sparks.
## Sits behind the walkways and the wall number. Coordinates are from the room's top-left.

const CORE := Rect2(145, 34, 120, 514)
const LOOP := Vector2(320, 380)
const FLOW := [Vector2(291, 6), Vector2(291, 40), Vector2(22, 40), Vector2(22, 137), Vector2(92, 137), Vector2(92, 156)]
const PUMP := Vector2(95, 160)
const TANKS := [536.0, 574.0, 611.0]
const MACHINE := preload("res://art/hi/reactor_machine.png")
const LOOP_ART := preload("res://art/hi/coolant_loop.png")
const PUMP_CASE := preload("res://art/hi/pump_case.png")
const PUMP_BLADES := preload("res://art/hi/pump_blades.png")
var reactor: Reactor
var t := 0.0
var spin := 0.0
var plasma: ShaderMaterial
var glow: ShaderMaterial
var steam: CPUParticles2D
var frost: CPUParticles2D
var sparks: CPUParticles2D
var size: Vector2
var decks: Array[float] = []

func setup(r: Dictionary, with: Reactor) -> void:
	reactor = with
	position = Vector2(r.rect[0], r.rect[1])
	size = Vector2(r.rect[2], r.rect[3])
	for y in r.levels: decks.append(y - position.y)

func _ready() -> void:
	glow = _panel(Rect2(Vector2.ZERO, size), "room_glow", true)
	glow.set_shader_parameter("size", size)
	plasma = _panel(CORE, "plasma", true)
	plasma.set_shader_parameter("size", CORE.size)
	steam = _puff(Vector2(205, 26), 160, Color(.85, .88, .92, .55), Vector2(1, .25), 90.0, -40.0)
	frost = _puff(Vector2(611, 358), 26, Color(.75, .9, 1, .5), Vector2(.6, 1), 14.0, 26.0)
	sparks = _puff(Vector2(318, 176), 34, Color("ffd76a"), Vector2(1, -.4), 110.0, 420.0)
	sparks.scale_amount_min = .8
	sparks.scale_amount_max = 1.6
	sparks.one_shot = true
	sparks.explosiveness = .9
	sparks.lifetime = .7
	sparks.emitting = false

func _panel(q: Rect2, shader: String, behind: bool) -> ShaderMaterial:
	var c := ColorRect.new()
	c.position = q.position
	c.size = q.size
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.show_behind_parent = behind
	c.material = ShaderMaterial.new()
	c.material.shader = load("res://shaders/%s.gdshader" % shader)
	add_child(c)
	return c.material

func _puff(at: Vector2, count: int, tint: Color, dir: Vector2, speed: float, pull: float) -> CPUParticles2D:
	var p := CPUParticles2D.new()
	p.position = at
	p.amount = count
	p.lifetime = 1.8
	p.direction = dir
	p.spread = 50
	p.initial_velocity_min = speed * .4
	p.initial_velocity_max = speed
	p.gravity = Vector2(0, pull)
	p.scale_amount_min = 1.5
	p.scale_amount_max = 6
	var fade := Gradient.new()
	fade.set_color(0, tint)
	fade.set_color(1, Color(tint, 0))
	p.color_ramp = fade
	add_child(p)
	return p

func _process(delta: float) -> void:
	t += delta
	if reactor.pumping: spin += delta * 9.0
	for m in [plasma, glow]:
		m.set_shader_parameter("power", reactor.power)
		m.set_shader_parameter("heat", minf(reactor.heat, 1.0))
	steam.emitting = reactor.venting > 0.0 or reactor.heat > .7
	frost.emitting = not reactor.thawed
	if not sparks.emitting and fmod(t, 5.0) < .05: sparks.emitting = true
	queue_redraw()

func _draw() -> void:
	var c := CORE.get_center().x
	draw_texture_rect(MACHINE, Rect2(Vector2.ZERO, size), false, Color.WHITE.lerp(Color(1.25, 1.12, .98), reactor.power))
	for y in [150.0, 310.0, 470.0]:                        # light on the glass
		draw_rect(Rect2(c - 50, y, 2.5, 44), Color(1, 1, 1, .20))
		draw_rect(Rect2(c - 45, y + 6, 1, 30), Color(1, 1, 1, .12))
	draw_polyline(PackedVector2Array([Vector2(c + 34, 62), Vector2(c + 28, 78), Vector2(c + 38, 90), Vector2(c + 30, 110)]), Color(.8, .88, .95, .6), .75)
	draw_polyline(PackedVector2Array([Vector2(c + 28, 78), Vector2(c + 18, 86), Vector2(c + 20, 98)]), Color(.8, .88, .95, .4), .5)
	for i in 3:                                            # chase lights in the collars
		for k in 9:
			var on := reactor.power > .1 and (k + int(t * 8.0) + i * 3) % 3 == 0
			var lamp := Color("ff3b1f") if reactor.heat > .6 else Color("ffe14a")
			var at := Vector2(c - 74 + k * 17, [122.0, 276.0, 442.0][i])
			if on: draw_rect(Rect2(at - Vector2(2, 2), Vector2(13, 9)), Color(lamp, .3))
			draw_rect(Rect2(at, Vector2(9, 5)), lamp if on else Color("2a2620"))
	_gauges()
	var hot := reactor.power
	if hot > .02: for k in 3: draw_rect(Rect2(292, 193 + k * 3, 220, [3, 3, 5][k]), Color(1, [.55, .3, .12][k], .08, [.75, .7, .5][k] * hot))
	_loop()
	draw_rect(Rect2(316, 173, 4, 4), Color("ffd76a") if sparks.emitting else Color("9a5a2a"))

func _gauges() -> void:
	for i in 3:
		var x: float = TANKS[i]
		var cold := i == 2 and not reactor.thawed
		var full: float = [184.0, 118.0, 226.0][i] + (sin(t * 1.4 + i) * 3.0 if reactor.coolant() == 1.0 else 0.0)
		draw_rect(Rect2(x - 2.5, 319 - full, 5, full), Color("9fd0ee") if cold else Color("4a55e6"))
		draw_rect(Rect2(x - 2.5, 319 - full, 1.5, full), Color("d8f0ff") if cold else Color("8f98ff"))
		draw_rect(Rect2(x - 2.5, 319 - full, 5, 1.5), Color("eefaff"))
		if cold:                                           # frost creeping up from the bottom
			for k in 260:
				var h := fposmod(sin(k * 91.7) * 43758.5, 1.0)
				var w := fposmod(sin(k * 37.3) * 24634.6, 1.0)
				draw_rect(Rect2(x - 18 + w * 35, 358 - h * h * 140, 1.5 + w * 1.5, 1 + h * 2), Color(.84 + .12 * w, .94, 1, .9 - h * .6))

func _loop() -> void:
	draw_texture_rect(LOOP_ART, Rect2(LOOP, Vector2(303, 188)), false)
	var c := reactor.coolant()
	if reactor.thawed and reactor.pumping: _flow(FLOW, Color("e6f6ff"))
	if c > 0.0:
		for i in 6:
			var x := 392.0 - fposmod(t * 70.0 * c + i * 17.0, 98.0)
			draw_rect(Rect2(x, LOOP.y + PUMP.y - 2, 9, 2), Color(.9, .96, 1, .85))
	var hub := LOOP + PUMP
	draw_texture_rect(PUMP_CASE, Rect2(hub - Vector2(21, 21), Vector2(42, 42)), false)
	draw_set_transform(hub, spin, Vector2(.2625, .2625))
	draw_texture(PUMP_BLADES, Vector2(-80, -80))
	draw_set_transform(Vector2.ZERO)

func _flow(path: Array, tint: Color) -> void:
	var total := 0.0
	for i in path.size() - 1: total += path[i].distance_to(path[i + 1])
	for k in int(total / 26):
		var d := fposmod(t * 90.0 + k * 26.0, total)
		for i in path.size() - 1:
			var leg: float = path[i].distance_to(path[i + 1])
			if d <= leg:
				var p: Vector2 = (LOOP + path[i].lerp(path[i + 1], d / leg))
				var flat: bool = absf(path[i].y - path[i + 1].y) < 1.0
				draw_rect(Rect2(p, Vector2(10, 2) if flat else Vector2(2, 10)), tint)
				break
			d -= leg
