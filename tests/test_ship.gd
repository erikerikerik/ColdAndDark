extends SceneTree
## godot --headless --script tests/test_ship.gd
## Rolls her through the real doors and lifts and checks every room can be reached.

func _initialize() -> void:
	var main: Node = load("res://main.tscn").instantiate()
	root.add_child(main)
	await process_frame
	var ship: Ship = main.get_node("Ship")
	var p: Player = main.get_node("Player")
	var bad := 0
	if ship.rooms.size() != 96: bad += 1; printerr("expected 96 rooms, got ", ship.rooms.size())
	for id in ship.rooms:
		if not ship.info.has("%03d" % id): bad += 1; printerr("no notes for ", id)
	var seen := {}
	var todo := [[102, ship.rooms[102].levels[-1]]]
	while todo:
		var at: Array = todo.pop_back()
		if seen.has(at): continue
		seen[at] = true
		for dir in [-1, 1]:
			p.place(at[0], -1.0, at[1])
			for i in 200:
				p.roll(dir * 40.0)
				if p.room != at[0]: break
			if p.room != at[0]: todo.append([p.room, p.level])
		for l in ship.links:
			for dir in [-1, 1]:
				p.place(at[0], l.x, at[1])
				if l.kind == "tower" and at[0] == int(l.a): p.position.x = p.limits().x
				var s := p.limits()
				if p.position.x < s.x or p.position.x > s.y: continue
				var to := p.lift(dir)
				if to: todo.append([to[0], to[1]])
	var got := {}
	for k in seen: got[k[0]] = true
	for id in ship.rooms:
		if not got.has(id): bad += 1; printerr("cannot reach ", id)
		for v in ship.rooms[id].levels:
			if not seen.has([id, v]): bad += 1; printerr("cannot reach level ", v, " in ", id)
	print("rooms %d, reached %d, problems %d" % [ship.rooms.size(), got.size(), bad])
	quit(1 if bad else 0)
