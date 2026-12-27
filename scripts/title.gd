extends Control
## The first screen. Run main.tscn on its own to skip it and just look around the ship.

func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var back := TextureRect.new()
	back.texture = load("res://art/title.webp")
	back.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	back.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	back.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(back)
	var saved := Save.exists()
	var buttons: Array = [["Look around the ship", func(): _go("look"), "No clock and nothing to lose. G jumps to a room number."]]
	if not OS.has_feature("web"): buttons.append(["Quit", func(): get_tree().quit(), ""])
	buttons.push_front(["New game", func(): _go("new"), "This replaces your saved game." if saved else ""])
	if saved: buttons.push_front(["Continue", func(): _go("continue"), ""])
	add_child(Menu.make("Cold and Dark", "Deep Space Repair Vessel Asclepius.47", buttons, false))

func _go(how: String) -> void:
	if how == "new": Save.wipe()
	Game.start = how
	get_tree().change_scene_to_file("res://main.tscn")
