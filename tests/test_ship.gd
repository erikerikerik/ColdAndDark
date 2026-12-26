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
	var pictures := {}
	for id in ship.rooms:                       # no two rooms may share a picture
		if id == 9: continue                    # the painted command pod
		var h := FileAccess.get_md5("res://art/rooms/%03d.png" % id)
		if h == "" or pictures.has(h): bad += 1; printerr("missing or repeated picture: ", id)
		pictures[h] = id
		if not ResourceLoader.exists("res://art/rooms_hi/%03d.png" % id): bad += 1; printerr("no hi-res picture: ", id)
	await process_frame
	if main.lens.size.x < 100.0: bad += 1; printerr("the lens does not cover the screen")
	var last := 9.0
	for z in [.12, .3, .6, 1.0, 2.0, 4.0, 6.0, 8.0]:   # zooming in must only ever add detail
		var lv := Lens.level_for(z)
		if lv > last: bad += 1; printerr("lens gets coarser at zoom ", z)
		last = lv
	if Lens.level_for(.12) != 4.0 or Lens.level_for(6.0) != -2.0: bad += 1; printerr("lens range is wrong")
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
	bad += _reactor(ship)
	bad += _backup(ship, p)
	print("rooms %d, reached %d, problems %d" % [ship.rooms.size(), got.size(), bad])
	quit(1 if bad else 0)

## Every way to run the reactor, and the way that must fail.
func _reactor(ship: Ship) -> int:
	var bad := 0
	for s in ship.reactor.stations:   # each console is somewhere she can actually stop
		var span := Ship.span_at(ship.rooms[s.room], s.y - 4)
		if not ship.rooms[s.room].levels.has(s.y) or s.x < span.x + 14 or s.x > span.y - 14: bad += 1; printerr("console out of reach: ", s)
	for run in [[["thaw", "pump", "start"], 1.0], [["bypass", "start"], .5], [["start"], 0.0], [["pump", "start"], 0.0]]:
		var r := Reactor.new()
		for act in run[0]: r.use(act)
		for i in 200: r.step(.1)
		if not is_equal_approx(r.power, run[1]) or r.running != (run[1] > 0.0): bad += 1; printerr("reactor ", run, " gave ", r.status())
		r.free()
	return bad

## Hand wheels: one in every room, neighbours get a share, batteries stretch it, and she can never be stranded.
func _backup(ship: Ship, p: Player) -> int:
	var bad := 0
	var b := ship.backup
	if ship.reactor.running or ship.reactor.reach > 0.0: bad += 1; printerr("the reactor must start offline")
	for id in ship.rooms:
		var w: Vector2 = b.wheels[id]
		p.place(id, w.x, w.y)
		var s := p.limits()
		if p.level != w.y or w.x < s.x - 1 or w.x > s.y + 1: bad += 1; printerr("wheel out of reach in ", id)
		if b.next_to[id].is_empty(): bad += 1; printerr("nothing touches ", id)
	for l in ship.links:                       # a dead lift must have its wheel on the same floor
		if l.kind == "lift" or l.kind == "tower":
			for id in [int(l.a), int(l.b)]:
				var landing: float = ship.rooms[id].levels[-1] if id == int(l.a) else ship.rooms[id].levels[0]
				if b.wheels[id].y != landing: bad += 1; printerr("she could get stuck at the lift in ", id)
	for id in b.charge: b.charge[id] = 0.0
	for i in 15: b.spin(405, .1); b.step(.1)
	while b.speed[405] > 0.0: b.step(.1)
	var quick := b.time_left(405)
	if quick < 25.0 or quick > 60.0: bad += 1; printerr("a quick spin should buy about half a minute, got ", quick)
	for i in 130: b.spin(405, .1); b.step(.1)
	if b.charge[405] < 1.0 or ship.level(405) < 1.0: bad += 1; printerr("thirteen seconds of spinning should fill 405")
	if b.time_left(405) > 300.5: bad += 1; printerr("a wheel alone must stop at five minutes")
	if not is_equal_approx(ship.level(404), Backup.SHARE) or not is_equal_approx(ship.level(305), Backup.SHARE): bad += 1; printerr("neighbours should get a share")
	if ship.level(110) != 0.0: bad += 1; printerr("power leaked too far")
	var times: Array[float] = []
	for n in [0, 1, 2]:
		b.charge[405] = 1.0
		b.speed[405] = 0.0
		b.plugged[405] = n
		var t := 0.0
		while b.charge[405] > 0.0: b.step(.5); t += .5
		times.append(t)
	if not (absf(times[0] - 300) < 2 and absf(times[1] - 600) < 2 and absf(times[2] - 900) < 2): bad += 1; printerr("discharge times ", times)
	b.plugged[405] = 0
	var was := 9.0
	for left in [300, 119, 59, 19, 1]:         # light only ever steps down, and even the last step runs a lift next door
		b.charge[405] = left / 300.0
		if b.own(405) >= was and left != 1: bad += 1; printerr("no step down at ", left)
		was = b.own(405)
		if not ship.powered(405) or not ship.powered(404): bad += 1; printerr("power too weak at ", left)
	var dips := 0
	var low := false
	for i in range(3000, 0, -1):               # blinks only in the last 20 seconds
		b.charge[405] = i / 10.0 / 300.0
		var dim := b.blink(405) < .9
		if dim and i > 200: bad += 1; printerr("blinking too early"); break
		if dim and not low: dips += 1
		low = dim
	if dips < 15: bad += 1; printerr("not enough warning blinks: ", dips)
	print("hand wheels checked: %d, lasts %s seconds" % [b.wheels.size(), times.map(func(t): return roundi(t))])
	ship.use_station({"act": "start", "room": 414})
	if ship.reactor.running: bad += 1; printerr("the console worked without power")
	return bad
