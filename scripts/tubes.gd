class_name Tube
extends Node2D
## One Jefferies tube: a crawlway between two decks. Dark apart from a few old lamps and her headlamp.

const ART := [preload("res://art/hi/tube_0.png"), preload("res://art/hi/tube_1.png"), preload("res://art/hi/tube_2.png"), preload("res://art/hi/tube_3.png")]
var t: Dictionary

func _ready() -> void:
	material = ShaderMaterial.new()
	material.shader = preload("res://shaders/room_light.gdshader")
	material.set_shader_parameter("tint", Vector3(.40, .40, .46))

func show_lamp(on: bool, at := Vector2.ZERO, facing := 1) -> void:
	material.set_shader_parameter("lamp", 1.0 if on else 0.0)
	material.set_shader_parameter("her", at)
	material.set_shader_parameter("facing", float(facing))

func _draw() -> void:
	var x: float = t.x0
	var k := int(t.x0) / 8
	while x < t.x1:
		var w := minf(160.0, t.x1 - x)
		k = (k * 5 + 3) % 97                       # uneven order, so the pattern never repeats in step
		draw_texture_rect_region(ART[k % 4], Rect2(x, t.y - 35, w, 40), Rect2(0, 0, w * 4, 160))
		x += w
		if x < t.x1:                               # a rib where two sections meet
			draw_rect(Rect2(x - 4, t.y - 35, 8, 36), Color(.30, .32, .36))
			draw_rect(Rect2(x - 4, t.y - 35, 1.5, 36), Color(.55, .58, .64))
	for end in [t.x0, t.x1 - 4]: draw_rect(Rect2(end, t.y - 35, 4, 40), Color("454b56"))
