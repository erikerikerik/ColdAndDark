extends SceneTree
## godot --script tools/capture_map.gd   -> docs/ship_map.webp (whole ship, one pixel per game unit, no lens)

func _initialize() -> void:
	var ship := Ship.new()
	var vp := SubViewport.new()
	vp.size = Vector2i(2048, 2048)
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(vp)
	vp.add_child(ship)
	await process_frame
	for act in ["thaw", "pump", "start"]: ship.reactor.use(act)   # show it running
	for i in 80: ship.reactor.step(.1)
	for i in 60: await process_frame
	var b: Array = ship.data.hull_box
	var out := Image.create(int(b[2]) + 64, int(b[3]) + 64, false, Image.FORMAT_RGBA8)
	for y in range(0, out.get_height(), 2048):
		for x in range(0, out.get_width(), 2048):
			vp.canvas_transform = Transform2D(0, Vector2(32 - b[0] - x, 32 - b[1] - y))
			await process_frame
			await RenderingServer.frame_post_draw
			var i := vp.get_texture().get_image()
			i.convert(Image.FORMAT_RGBA8)
			out.blit_rect(i, Rect2i(0, 0, 2048, 2048), Vector2i(x, y))
	out.save_png("res://docs/ship_map.png")
	out.save_webp("res://docs/ship_map.webp", true, .9)
	print("saved ", out.get_size())
	quit()
