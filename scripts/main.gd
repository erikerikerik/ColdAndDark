extends Node2D
## Camera, room panel and the "go to room" box.

@onready var ship: Ship = $Ship
@onready var player: Player = $Player
@onready var cam: Camera2D = $Camera
var follow := true
var shown := -1
var panel: RichTextLabel
var jump: LineEdit
var lens: Lens
var status: Label
var prompt: Label
var said_for := 0.0

func _ready() -> void:
	player.ship = ship
	player.place(102)
	cam.zoom = Vector2(2, 2)
	cam.position = player.position + Vector2(0, -70)
	var over := CanvasLayer.new()   # the scaling pixel sits over the world, under the text
	add_child(over)
	lens = Lens.new()
	lens.cam = cam
	over.add_child(lens)
	var ui := CanvasLayer.new()
	ui.layer = 2
	add_child(ui)
	var tags := RoomTags.new()
	tags.ship = ship
	tags.cam = cam
	ui.add_child(tags)
	panel = RichTextLabel.new()
	panel.bbcode_enabled = true
	panel.fit_content = true
	panel.position = Vector2(16, 16)
	panel.custom_minimum_size = Vector2(380, 0)
	panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var box := StyleBoxFlat.new()
	box.bg_color = Color(.03, .04, .06, .88)
	box.set_content_margin_all(12)
	panel.add_theme_stylebox_override("normal", box)
	ui.add_child(panel)
	jump = LineEdit.new()
	jump.placeholder_text = "Go to room number"
	jump.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	jump.offset_left = -216
	jump.offset_right = -16
	jump.offset_top = 16
	jump.text_submitted.connect(_go)
	ui.add_child(jump)
	status = _line(ui, box, 16)
	prompt = _line(ui, box, -116)
	ship.reactor.said.connect(func(text: String):
		prompt.text = text
		said_for = 3.0)
	var help := Label.new()
	help.text = "A/D roll   W/S lift   E use   Shift fast   Scroll zoom   Drag look around   Space back to her   P pixels on/off   M whole ship   G go to room"
	help.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	help.add_theme_stylebox_override("normal", box)
	help.offset_left = 16
	help.offset_top = -60
	ui.add_child(help)

func _line(ui: CanvasLayer, box: StyleBox, top: float) -> Label:
	var l := Label.new()
	l.add_theme_stylebox_override("normal", box)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.set_anchors_preset(Control.PRESET_CENTER_BOTTOM if top < 0 else Control.PRESET_CENTER_TOP)
	l.grow_horizontal = Control.GROW_DIRECTION_BOTH
	l.offset_top = top
	l.offset_bottom = top + 44
	ui.add_child(l)
	return l

func _go(text: String) -> void:
	var id := text.to_int()
	jump.clear()
	jump.release_focus()
	if text.is_valid_int() and ship.rooms.has(id):
		player.place(id)
		follow = true
		cam.zoom = Vector2(2, 2)
	else:
		jump.placeholder_text = "No room %s" % text

func _process(d: float) -> void:
	ship.look_from(cam.get_screen_center_position(), get_viewport_rect().size / cam.zoom.x, cam.zoom.x)
	status.text = ship.reactor.status()
	status.visible = player.room in [414, 316, 420] or ship.reactor.running or ship.reactor.venting > 0.0
	said_for -= d
	var here := {} if player.riding else ship.reactor.near(player.room, player.position)
	if said_for <= 0.0 and here: prompt.text = "E   " + ship.reactor.label(here.act)
	prompt.visible = said_for > 0.0 or not here.is_empty()
	if follow: cam.position = cam.position.lerp(player.position + Vector2(0, -140.0 / cam.zoom.x), .2)
	var id := player.room if follow else ship.room_at(get_global_mouse_position())
	if id != -1 and id != shown: _show(id)

func _show(id: int) -> void:
	shown = id
	var i: Dictionary = ship.info["%03d" % id]
	var r: Dictionary = ship.rooms[id]
	panel.text = "[b]%03d  %s[/b]\nWho: %s\nWhat: %s system\nWhere: deck %d, frame %d from the bow\nWhy: %s\nWhen: stage %d\nLook: %s\n[color=#8a94a3]%s[/color]" % [
		id, i.name, i.who, i.system, r.deck, r.frame, i.why, i.stage, i.look, {"drawn": "From your drawings", "decided": "Decided"}.get(i.source, "Suggested, not decided")]

func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed and e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
		_zoom(1.15 if e.button_index == MOUSE_BUTTON_WHEEL_UP else 1 / 1.15)
	elif e is InputEventMagnifyGesture: _zoom(e.factor)
	elif e is InputEventPanGesture:
		follow = false
		cam.position += e.delta * 12.0 / cam.zoom.x
	elif e is InputEventMouseMotion and e.button_mask & MOUSE_BUTTON_MASK_LEFT:
		follow = false
		cam.position -= e.relative / cam.zoom.x
	elif e is InputEventKey and e.pressed and not e.echo:
		match e.keycode:
			KEY_E:
				var s := {} if player.riding else ship.reactor.near(player.room, player.position)
				if s: ship.reactor.use(s.act)
			KEY_SPACE:
				follow = true
				cam.zoom = Vector2(2, 2)
			KEY_M:
				follow = false
				var h: Array = ship.data.hull_box
				cam.position = Vector2(h[0] + h[2] / 2.0, h[1] + h[3] / 2.0)
				var v := get_viewport_rect().size
				cam.zoom = Vector2.ONE * minf(v.x / h[2], v.y / h[3]) * .95
			KEY_P: lens.visible = not lens.visible
			KEY_G:
				jump.grab_focus()
				get_viewport().set_input_as_handled()

func _zoom(f: float) -> void:
	cam.zoom = (cam.zoom * f).clamp(Vector2(.12, .12), Vector2(8, 8))
