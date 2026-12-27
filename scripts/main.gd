class_name Game
extends Node2D
## Camera, room panel, what the player has found out, pause, saving and the endings.

static var start := "look"    # "new", "continue", or "look": no clock, free travel. The title screen sets it
const SAVE_EVERY := 5.0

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
var bar: ChargeBar
var asleep: Label
var said_for := 0.0
var over_ui: CanvasLayer      # pause and endings
var menu: Control
var told: RichTextLabel       # what she has found out
var next_save := SAVE_EVERY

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
	asleep = _line(ui, box, 66)
	asleep.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	asleep.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	asleep.offset_right = -16
	asleep.offset_left = -16
	bar = ChargeBar.new()
	bar.ship = ship
	bar.player = player
	bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bar.set_anchors_preset(Control.PRESET_CENTER_TOP)
	ui.add_child(bar)
	for who in [ship.reactor, ship.backup, ship.sleepers, ship.job, player]:
		who.said.connect(func(text: String):
			prompt.text = text
			said_for = 3.0)
	var help := Label.new()
	help.text = "A/D move   W/S lift, hatch   E use, hold to spin   F battery   Scroll zoom   Drag look   Space back   M ship" + ("   G room   P pixels" if start == "look" else "   Esc pause")
	help.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	help.add_theme_stylebox_override("normal", box)
	help.offset_left = 16
	help.offset_top = -60
	ui.add_child(help)
	told = RichTextLabel.new()
	told.bbcode_enabled = true
	told.fit_content = true
	told.position = Vector2(16, 104)
	told.custom_minimum_size = Vector2(330, 0)
	told.mouse_filter = Control.MOUSE_FILTER_IGNORE
	told.add_theme_stylebox_override("normal", box)
	told.add_theme_font_size_override("normal_font_size", 14)
	ui.add_child(told)
	over_ui = CanvasLayer.new()
	over_ui.layer = 3
	add_child(over_ui)
	if start == "look":
		told.hide()
		ship.sleepers.set_process(false)
		ship.job.set_process(false)
		return
	jump.hide()
	asleep.offset_top = 16
	asleep.offset_bottom = 60
	panel.custom_minimum_size = Vector2(330, 0)
	ship.job.won.connect(_won)
	ship.job.over.connect(_lost)
	if start == "continue":
		var d := Save.load_file()
		if d: Save.unpack(d, ship, player)
		cam.position = player.position + Vector2(0, -70)
	else:
		prompt.text = "Two hours of battery left in the pods. Roll to the red rollers and hold E to make some light."
		said_for = 9.0

func _notification(what: int) -> void:
	if start == "look" or ship == null or ship.job == null: return
	if what == NOTIFICATION_WM_CLOSE_REQUEST: _save()
	elif what == NOTIFICATION_APPLICATION_FOCUS_OUT and menu == null and ship.job.ended == "": _pause()

func _save() -> void:
	if start != "look" and ship.job.ended != "lost": Save.write(ship, player)

func _open(title: String, text: String, buttons: Array) -> void:
	if menu: menu.queue_free()
	menu = Menu.make(title, text, buttons)
	over_ui.add_child(menu)
	get_tree().paused = true

func _close() -> void:
	if menu: menu.queue_free()
	menu = null
	get_tree().paused = false

func _pause() -> void:
	_save()
	_open("Paused", "The clock is stopped and your game is saved.", [["Keep playing", _close, ""], ["Save and leave", _leave, ""]])
	var esc := Shortcut.new()                    # Esc again goes straight back
	var key := InputEventKey.new()
	key.keycode = KEY_ESCAPE
	esc.events = [key]
	menu.find_children("*", "Button", true, false)[0].shortcut = esc

func _leave() -> void:
	_save()
	get_tree().paused = false
	get_tree().change_scene_to_file("res://title.tscn")

func _again() -> void:
	Save.wipe()
	start = "new"
	get_tree().paused = false
	get_tree().reload_current_scene()

func _won() -> void:
	_save()
	var s := ship.sleepers
	var n := s.people()
	var by := "The generator" if s.generator else "The reactor"
	_open("They will live", "%s is feeding the pods. %s\n\nIt took you %s, with %s left on the shortest battery." % [by, "All eight are still asleep." if n == 8 else "%d of 8 are still asleep. The others went cold." % n, Sleepers.clock(ship.job.played), Sleepers.clock(s.soonest())],
		[["Keep exploring", _close, ""], ["Start again", _again, ""], ["Leave", _leave, ""]])

func _lost() -> void:
	Save.wipe()
	_open("Cold and dark", "The last battery ran out. No one is left asleep.", [["Start again", _again, ""], ["Leave", _leave, ""]])

func at_wheel() -> bool:
	return not player.riding and player.tube == "" and (player.in_chair or player.room != 102) and ship.backup.at_wheel(player.room, player.position)

func _use() -> void:
	if player.tube != "": return
	var b := ship.backup.battery_near(player.room, player.position)
	var t := ship.job.near(player.room, player.position)
	var s := ship.station_near(player.room, player.position)
	if player.chair_near(): player.take_chair()
	elif b: ship.backup.take(b)
	elif t: ship.job.take(t)
	elif s: ship.use_station(s)

func _hint() -> String:
	if player.riding: return ""
	var up := player.hatch(-1)
	var down := player.hatch(1)
	if player.tube != "":
		var way := ""
		if up: way = "W   Climb out into %03d" % up.room
		if down: way += ("        " if way else "") + "S   Climb down into %03d" % down.room
		return way
	if player.chair_near(): return "E   Get back in the chair"
	if ship.backup.battery_near(player.room, player.position): return "E   Take the battery"
	var t := ship.job.near(player.room, player.position)
	if t: return "E   Take " + Job.THINGS[t.what]
	var s := ship.station_near(player.room, player.position)
	if s: return "E   " + ship.station_label(s)
	if (up or down) and not at_wheel():
		return "%s   Crawl into tube %s%s" % ["W" if up else "S", (up if up else down).tube, ", and leave the chair" if player.in_chair else ""]
	if not at_wheel(): return ""
	var f := ""
	if ship.backup.carried > 0 and ship.backup.plugged[player.room] < Backup.SLOTS: f = "        F   Plug in a battery"
	elif ship.backup.plugged[player.room] > 0: f = "        F   Take a battery back"
	return ("Hold E   Spin your wheels on the rollers" if player.room == 102 else "Hold E   Spin the backup") + f

func _power_line() -> String:
	if player.tube != "": return "Jefferies tube %s" % player.tube
	var id := player.room
	var b := ship.backup
	var text := "Room %03d: " % id
	if ship.by_reactor(id): text += "reactor power"
	elif ship.sleepers.steady(id) > b.level(id): text += "lasting power"
	elif b.charge[id] > 0.0: text += "%s of power left" % Backup.clock(ceilf(b.time_left(id)))
	elif b.level(id) > 0.0: text += "weak power from next door"
	else: text += "no power"
	if b.carried > 0: text += "    Batteries: %d" % b.carried
	for t in ship.job.bag: text += "    " + Job.THINGS[t].trim_prefix("a ").capitalize()
	if id in [414, 316, 420] or ship.reactor.running or ship.reactor.venting > 0.0: text += "\n" + ship.reactor.status()
	return text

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

## What she knows so far. Struck through once it is dealt with.
func _tell() -> void:
	var out := "[b]Get lasting power to the cryo bays[/b]"
	for id in ship.job.leads:
		var fixed: bool = ship.job.done(id)
		out += "\n[color=#%s]%s%s[/color]" % ["7f8a99" if fixed else "dfe6ee", "Done: " if fixed else "", Job.LEADS[id]]
	if told.text != out: told.text = out
	told.position.y = panel.position.y + panel.size.y + 8

func _process(d: float) -> void:
	if start != "look":
		_tell()
		next_save -= d
		if next_save <= 0.0:
			next_save = SAVE_EVERY
			_save()
	ship.look_from(cam.get_screen_center_position(), get_viewport_rect().size / cam.zoom.x, cam.zoom.x)
	status.text = _power_line()
	asleep.text = ship.sleepers.line()
	asleep.modulate = Color("ff6a50") if ship.sleepers.soonest() < 600 else (Color("ffc766") if ship.sleepers.soonest() < 3600 else Color("9feef6"))
	bar.position.y = status.position.y + status.size.y + 14
	said_for -= d
	if at_wheel() and Input.is_key_pressed(KEY_E) and not jump.has_focus():
		ship.backup.spin(player.room, d, 1.0 if player.in_chair else .5)
		if player.room == 102: player.position.x = move_toward(player.position.x, ship.backup.wheels[102].x - 2.0, 40.0 * d)   # settle onto the rollers
		said_for = 0.0
	var hint := _hint()
	if said_for <= 0.0: prompt.text = hint
	prompt.visible = said_for > 0.0 or hint != ""
	if follow: cam.position = cam.position.lerp(player.position + Vector2(0, -140.0 / cam.zoom.x), .2)
	if follow and player.tube != "":
		if shown != -2: _show_tube(player.tube)
		return
	var id := player.room if follow else ship.room_at(get_global_mouse_position())
	if id != -1 and id != shown: _show(id)

func _show_tube(id: String) -> void:
	shown = -2
	var ways: Array[String] = []
	for h in ship.hatches: if h.tube == id: ways.append("%03d" % h.room)
	panel.text = "[b]%s  Jefferies tube[/b]\nCrawlway under deck %d. Too low for the chair.\nHatches to: %s" % [id, ship.tubes[id].deck, ", ".join(ways)]

func _show(id: int) -> void:
	shown = id
	var i: Dictionary = ship.info["%03d" % id]
	var r: Dictionary = ship.rooms[id]
	if start != "look":                          # playing: only what she could see for herself
		panel.text = "[b]%03d  %s[/b]\n%s" % [id, i.name, i.look]
		return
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
				if not player.riding: _use()
			KEY_F:
				if at_wheel(): ship.backup.swap(player.room)
			KEY_SPACE:
				follow = true
				cam.zoom = Vector2(2, 2)
			KEY_M:
				follow = false
				var h: Array = ship.data.hull_box
				cam.position = Vector2(h[0] + h[2] / 2.0, h[1] + h[3] / 2.0)
				var v := get_viewport_rect().size
				cam.zoom = Vector2.ONE * minf(v.x / h[2], v.y / h[3]) * .95
			KEY_ESCAPE:
				if start != "look": _pause()
				else: _leave()
			KEY_P when start == "look": lens.visible = not lens.visible
			KEY_G when start == "look":
				jump.grab_focus()
				get_viewport().set_input_as_handled()

func _zoom(f: float) -> void:
	cam.zoom = (cam.zoom * f).clamp(Vector2(.12, .12), Vector2(8, 8))
