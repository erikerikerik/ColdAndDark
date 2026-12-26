class_name ReactorHall
extends Node2D
## Room 414's show: plasma column, three tanks, coolant loop, pump, steam and sparks.
## Sits behind the walkways and the wall number. Coordinates are from the room's top-left.

const CORE := Rect2(145, 34, 120, 474)
const LOOP := Vector2(320, 340)
const FLOW := [Vector2(291, 6), Vector2(291, 40), Vector2(22, 40), Vector2(22, 137), Vector2(92, 137), Vector2(92, 156)]
const PUMP := Vector2(95, 160)
const TANKS := [536.0, 574.0, 611.0]
const STEEL := [Color("14181f"), Color("262c36"), Color("39414e"), Color("5d6877"), Color("8a97a8")]
var reactor: Reactor
var t := 0.0
var spin := 0.0
var loop_art: Texture2D = load("res://art/coolant_loop.png")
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
	steam = _puff(Vector2(205, 26), 70, Color(.85, .88, .92, .55), Vector2(1, .25), 90.0, -40.0)
	frost = _puff(Vector2(611, 318), 10, Color(.75, .9, 1, .5), Vector2(.6, 1), 14.0, 26.0)
	sparks = _puff(Vector2(318, 176), 14, Color("ffd76a"), Vector2(1, -.4), 110.0, 420.0)
	sparks.scale_amount_min = 2
	sparks.scale_amount_max = 2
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
	p.scale_amount_min = 3
	p.scale_amount_max = 7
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
	_vessel()
	_tanks()
	_hot_pipe()
	_loop()
	_cable()

func _box(x: float, y: float, w: float, h: float, tone := 2) -> void:
	draw_rect(Rect2(x, y, w, h), STEEL[0])
	draw_rect(Rect2(x + 2, y + 2, w - 4, h - 4), STEEL[tone])
	draw_rect(Rect2(x + 2, y + 2, w - 4, 2), STEEL[tone + 1])
	draw_rect(Rect2(x + 2, y + h - 6, w - 4, 4), STEEL[tone - 1])

func _vessel() -> void:
	var c := CORE.get_center().x
	for side in [-1, 1]:                                   # cage rails either side of the glass
		var x: float = c + side * 68 - 8
		_box(x, 20, 16, size.y - 40, 2)
		for y in range(40, int(size.y) - 40, 24): draw_rect(Rect2(x + 6, y, 4, 4), STEEL[4])
	_box(c - 92, 10, 184, 30, 2)                           # cap
	_box(c - 64, 38, 128, 16, 1)
	_box(c - 98, size.y - 46, 196, 38, 2)                  # base
	_box(c - 70, size.y - 62, 140, 18, 1)
	for i in 5: _box(c - 80 + i * 34, 0, 14, 12, 1)
	for i in 3:                                            # collars, with chase lights
		var y: float = [112.0, 246.0, 392.0][i]
		_box(c - 86, y, 172, 26, 2)
		for k in 9:
			var on := reactor.power > .1 and (k + int(t * 8.0) + i * 3) % 3 == 0
			draw_rect(Rect2(c - 74 + k * 17, y + 10, 8, 5), (Color("ff3b1f") if reactor.heat > .6 else Color("ffe600")) if on else STEEL[0])
	for i in 6:                                            # hazard teeth on the base
		draw_colored_polygon(PackedVector2Array([Vector2(c - 90 + i * 30, size.y - 16), Vector2(c - 78 + i * 30, size.y - 16), Vector2(c - 84 + i * 30, size.y - 10), Vector2(c - 96 + i * 30, size.y - 10)]), Color("9a7d22"))
	# glass scratches and a long crack: this ship has been through it
	draw_polyline(PackedVector2Array([Vector2(c + 34, 62), Vector2(c + 28, 78), Vector2(c + 38, 90), Vector2(c + 30, 110)]), Color(.8, .88, .95, .5), 2)
	for y in [150.0, 290.0, 430.0]: draw_rect(Rect2(c - 46, y, 3, 40), Color(1, 1, 1, .16))

func _tanks() -> void:
	for i in 3:
		var x: float = TANKS[i]
		var cold := i == 2 and not reactor.thawed
		draw_rect(Rect2(x - 7, 300, 14, LOOP.y - 290), Color("2b3f9c") if not cold else Color("9fc4dd"))
		_box(x - 17, 36, 34, 274, 2)
		_box(x - 13, 26, 26, 14, 1)
		_box(x - 11, 306, 22, 14, 1)
		draw_rect(Rect2(x - 4, 70, 8, 210), STEEL[0])
		var full: float = [150.0, 96.0, 182.0][i] + (sin(t * 1.4 + i) * 3.0 if reactor.coolant() == 1.0 else 0.0)
		draw_rect(Rect2(x - 3, 279 - full, 6, full), Color("bfe6ff") if cold else Color("5a63ff"))
		draw_rect(Rect2(x - 3, 279 - full, 6, 2), Color("dff3ff"))
		for y in range(84, 280, 28): draw_rect(Rect2(x + 6, y, 5, 2), STEEL[4])
		if cold:
			for k in 26:                                   # frost creeping up from the bottom
				var h := fposmod(sin(k * 91.7) * 43758.5, 1.0)
				draw_rect(Rect2(x - 17 + floorf(fposmod(k * 7.3, 32.0) / 2) * 2, 316 - floorf(h * h * 60) * 2, 4, 4), Color(.86, .95, 1, .85))

func _hot_pipe() -> void:                                  # red return line, core back to the tanks
	var hot := Color("5b1c18").lerp(Color("ff1700"), reactor.power)
	draw_rect(Rect2(265, 190, 256, 16), STEEL[0])
	draw_rect(Rect2(265, 192, 256, 12), hot.darkened(.25))
	draw_rect(Rect2(265, 193, 256, 4), hot.lightened(.15))
	for x in [292, 372, 452, 508]: _box(x, 186, 12, 24, 2)

func _loop() -> void:
	draw_rect(Rect2(292, LOOP.y + PUMP.y - 11, LOOP.x + PUMP.x - 300, 22), Color("1d2a70"))   # pump to core
	draw_rect(Rect2(292, LOOP.y + PUMP.y - 8, LOOP.x + PUMP.x - 300, 14), Color("5a63e0"))
	draw_texture(loop_art, LOOP)
	var c := reactor.coolant()
	if reactor.thawed and reactor.pumping: _flow(FLOW, Color("e6f6ff"))
	if c > 0.0:
		for i in 6:
			var x := 392.0 - fposmod(t * 70.0 * c + i * 17.0, 98.0)
			draw_rect(Rect2(floorf(x / 2) * 2, LOOP.y + PUMP.y - 2, 8, 3), Color("e6f6ff"))
	var hub := LOOP + PUMP + Vector2(0, 0)
	draw_circle(hub, 17, STEEL[0])
	draw_circle(hub, 14, STEEL[2])
	for k in 4:
		var a := spin + k * PI / 2
		draw_line(hub, hub + Vector2(cos(a), sin(a)) * 12, STEEL[4], 4)
	draw_circle(hub, 4, Color("ffe600") if reactor.pumping else STEEL[3])

func _flow(path: Array, tint: Color) -> void:
	var total := 0.0
	for i in path.size() - 1: total += path[i].distance_to(path[i + 1])
	for k in int(total / 26):
		var d := fposmod(t * 90.0 + k * 26.0, total)
		for i in path.size() - 1:
			var leg: float = path[i].distance_to(path[i + 1])
			if d <= leg:
				var p: Vector2 = (LOOP + path[i].lerp(path[i + 1], d / leg)).snapped(Vector2(2, 2))
				var flat: bool = absf(path[i].y - path[i + 1].y) < 1.0
				draw_rect(Rect2(p, Vector2(10, 3) if flat else Vector2(3, 10)), tint)
				break
			d -= leg

func _cable() -> void:                                     # torn cable that spits the sparks
	draw_polyline(PackedVector2Array([Vector2(352, 12), Vector2(346, 24), Vector2(332, 132), Vector2(326, 160), Vector2(318, 174)]), Color("0a0c10"), 4)
	draw_rect(Rect2(316, 173, 4, 4), Color("ffd76a") if sparks.emitting else Color("9a5a2a"))
