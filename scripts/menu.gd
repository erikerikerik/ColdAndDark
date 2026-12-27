class_name Menu
extends RefCounted
## One look for the title, the pause screen and the endings.

static func make(title: String, text: String, buttons: Array, dim := true) -> Control:
	var all := Control.new()
	all.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	all.process_mode = Node.PROCESS_MODE_ALWAYS
	if dim:
		var dark := ColorRect.new()
		dark.color = Color(.01, .015, .03, .9)
		dark.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		all.add_child(dark)
	var col := VBoxContainer.new()
	col.set_anchors_and_offsets_preset(Control.PRESET_LEFT_WIDE)
	col.offset_left = 88
	col.offset_right = 620
	col.alignment = BoxContainer.ALIGNMENT_CENTER
	col.add_theme_constant_override("separation", 10)
	all.add_child(col)
	var head := Label.new()
	head.text = title
	head.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	head.add_theme_font_size_override("font_size", 60)
	head.add_theme_color_override("font_color", Color("e8edf4"))
	col.add_child(head)
	var body := Label.new()
	body.text = text + "\n"
	body.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	body.add_theme_font_size_override("font_size", 20)
	body.add_theme_color_override("font_color", Color("b4c0d0"))
	col.add_child(body)
	var first: Button
	for b in buttons:
		var k := Button.new()
		k.text = b[0]
		k.alignment = HORIZONTAL_ALIGNMENT_LEFT
		k.custom_minimum_size = Vector2(320, 48)
		k.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
		k.add_theme_font_size_override("font_size", 22)
		for state in [["normal", Color("141a24")], ["hover", Color("24405a")], ["focus", Color(0, 0, 0, 0)], ["pressed", Color("0b7f91")]]:
			var s := StyleBoxFlat.new()
			s.bg_color = state[1]
			s.set_content_margin_all(12)
			if state[0] == "focus":
				s.set_border_width_all(2)
				s.border_color = Color("00e5ff")
			k.add_theme_stylebox_override(state[0], s)
		k.pressed.connect(b[1])
		col.add_child(k)
		if b[2] != "":
			var note := Label.new()
			note.text = b[2]
			note.add_theme_font_size_override("font_size", 15)
			note.add_theme_color_override("font_color", Color("93a0b2"))
			col.add_child(note)
		if first == null: first = k
	if first: first.ready.connect(first.grab_focus)
	return all
