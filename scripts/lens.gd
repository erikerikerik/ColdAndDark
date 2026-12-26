class_name Lens
extends ColorRect
## Puts shaders/lens.gdshader over the world and picks the block size from the camera zoom.

const FULL := 6.0      # zoom at which every hi-res pixel shows
var cam: Camera2D

## log2 of the block size in game units. 4 = whole ship, 1 = close to classic pixel art, -2 = full detail.
static func level_for(zoom: float) -> float:
	return clampf(2.0 - 4.0 * log(zoom / 0.95) / log(FULL / 0.95), -2.0, 4.0)

func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	material = ShaderMaterial.new()
	material.shader = preload("res://shaders/lens.gdshader")

func _process(_d: float) -> void:
	material.set_shader_parameter("view", get_viewport_rect().size)
	material.set_shader_parameter("cam", cam.get_screen_center_position())
	material.set_shader_parameter("zoom", cam.zoom.x)
	material.set_shader_parameter("level", level_for(cam.zoom.x))
