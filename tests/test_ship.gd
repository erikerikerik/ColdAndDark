extends SceneTree
const Routes := preload("res://tests/routes.gd")
## godot --headless --script tests/test_ship.gd
## Rolls her through the real doors and lifts and checks every room can be reached.

func _initialize() -> void:
	var main: Node = load("res://main.tscn").instantiate()
	root.add_child(main)
	await process_frame
	var ship: Ship = main.get_node("Ship")
	var p: Player = main.get_node("Player")
	var bad := 0
	if ship.rooms.size() != 98: bad += 1; printerr("expected 98 rooms, got ", ship.rooms.size())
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
	bad += _tubes(ship, p)
	bad += _sleepers(ship)
	bad += _job(ship, p)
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
		if not b.hung[id].style == "rollers" and (w.y - b.hung[id].at.y < 24.0 or w.y - b.hung[id].at.y > 80.0): bad += 1; printerr("she cannot reach the wheel in ", id)
		if p.level != w.y or w.x < s.x - 1 or w.x > s.y + 1: bad += 1; printerr("wheel out of reach in ", id)
		if b.next_to[id].is_empty(): bad += 1; printerr("nothing touches ", id)
	for l in ship.links:                       # a dead lift must have its wheel on the same floor
		if l.kind == "lift":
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
	var same := {}                             # not in the same spot in every room
	for id in b.hung: if ship.rooms[id].rect[2] == 320: same[int((b.hung[id].at.x - ship.rooms[id].rect[0]) / 10)] = true
	if same.size() < 12: bad += 1; printerr("the wheels hang in the same few places: ", same.size())
	for id in b.hung: if (b.hung[id].style == "rollers") != (id == 102): bad += 1; printerr("rollers belong in 102 only")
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

## Tubes run between every other deck, connect rooms, and need no power. The chair stays where she left it.
func _tubes(ship: Ship, p: Player) -> int:
	var bad := 0
	for id in ship.tubes:
		var t: Dictionary = ship.tubes[id]
		var n := 0
		for h in ship.hatches: if h.tube == id: n += 1
		if n < 2: bad += 1; printerr("tube ", id, " has only ", n, " hatches")
		for r in ship.rooms.values():          # a tube must not run through a room, and she needs 17 to crawl
			var q := Ship.rect_of(r)
			if r.shape != "pod" and q.end.x > t.x0 + 4 and q.position.x < t.x1 - 4 and q.end.y > t.y - 17 and q.position.y < t.y - 2: bad += 1; printerr("tube ", id, " cuts through ", r.id)
	for h in ship.hatches:                     # out of the chair, through, along, back out, for every hatch
		p.in_chair = true
		p.place(h.room, h.x, h.floor)
		var got := p.hatch(1 if h.up else -1)
		if got.is_empty(): bad += 1; printerr("hatch out of reach: ", h); continue
		ship.backup.carried = 3
		p.leave_chair()
		p.arrive(got)
		if p.tube != h.tube or ship.backup.carried != 1 or p.chair_load != 2: bad += 1; printerr("getting into the tube went wrong: ", h)
		p.position = Vector2(h.x, h.y)
		for i in 5: p.roll(6.0)
		p.position.x = h.x
		var back := p.hatch(-1 if h.up else 1)
		if back.is_empty(): bad += 1; printerr("no way back out: ", h); continue
		p.arrive(back)
		p.position = Vector2(h.x, h.floor)
		if p.tube != "" or p.room != h.room or not p.chair_near(): bad += 1; printerr("chair is not where she left it: ", h)
		p.take_chair()
		if ship.backup.carried != 3: bad += 1; printerr("lost batteries in the chair")
	ship.backup.carried = 0
	print("tubes %d, hatches %d" % [ship.tubes.size(), ship.hatches.size()])
	return bad

## Two hours from waking. Power in the room holds the clock; two different steady sources can save them.
func _sleepers(ship: Ship) -> int:
	var bad := 0
	var s := ship.sleepers
	for id in ship.backup.charge: ship.backup.charge[id] = 0.0
	for id in s.bays: s.left[id] = 7200.0
	for i in 100: s.step(1.0)
	if s.left[102] != 7100.0 or s.left[103] != 7100.0: bad += 1; printerr("the clock should have lost 100 seconds")
	ship.backup.charge[103] = 1.0
	for i in 100: s.step(1.0)
	if s.left[103] != 7100.0: bad += 1; printerr("hand power should hold the clock")
	ship.backup.charge[103] = 0.0
	s.use("generator")
	if s.steady(103) > 0.0: bad += 1; printerr("the generator should do nothing for cryo until the breaker in 203 is closed")
	s.use("cryo")
	for i in 100: s.step(1.0)
	for id in s.bays: if s.left[id] != 7200.0: bad += 1; printerr("steady power should charge ", id)
	s.generator = false
	s.tap = false
	ship.reactor.reach = 5400.0                # the other way
	for id in s.bays: if s.steady(id) != 1.0: bad += 1; printerr("a full reactor should reach ", id)
	ship.reactor.reach = 2700.0
	if s.steady(103) > 0.0: bad += 1; printerr("half power should not reach the bow")
	ship.reactor.reach = 0.0
	for i in 7201: s.step(1.0)
	if s.people() != 0: bad += 1; printerr("after two hours without power nobody should be left")
	s.lost.clear()
	for id in s.bays: s.left[id] = 7200.0
	return bad

## Plays the first goal through every combination of ways, with the real consoles, and times someone who knows the way.
func _job(ship: Ship, p: Player) -> int:
	var bad := 0
	for s in ship.stations:                    # nothing on top of anything else
		for w in ship.job.lying: if w.room == s.room and absf(w.at.x - s.x) < 50.0: bad += 1; printerr(w.what, " is on top of a console in ", s.room)
	for w in ship.job.lying:
		if absf(ship.backup.wheels[w.room].x - w.at.x) < 50.0: bad += 1; printerr(w.what, " is on top of the wheel in ", w.room)
		p.place(w.room, w.at.x)
		if absf(p.position.x - w.at.x) > 1.0 or ship.job.near(w.room, p.position).is_empty(): bad += 1; printerr("cannot reach ", w.what, " in ", w.room)
	for t in Job.LEADS.values():               # every room a clue names must be real
		for n in RegEx.create_from_string("\\b\\d{3}\\b").search_all(t): if not ship.rooms.has(n.get_string().to_int()): bad += 1; printerr("a clue names room ", n.get_string())
	var clean := Save.pack(ship, p)
	clean.p_room = 102
	clean.p_level = ship.rooms[102].levels[-1]
	clean.at = Vector2(ship.rooms[102].rect[0] + 160, clean.p_level)
	clean.p_in_chair = true
	clean.p_tube = ""
	var lines := [[["fuse", 413], ["cryo", 203]], [["fuse", 418], ["cryo", 203]], [["bow", 317]]]
	var ways := []
	for l in lines:
		for f in [504, 516]: ways.append([["fuel", f], ["generator", 610]] + l)
		ways.append([["bypass", 420], ["start", 316]] + l)
	for heat in [["torch", 410], ["hotline", 406]]:
		for start in [414, 316]: ways.append([heat, ["thaw", 414], ["pump", 414], ["start", start]])
	var times: Array[int] = []
	for way in ways:
		Save.unpack(clean, ship, p)
		var here := [102, clean.p_level, clean.at.x]
		var t := 0.0
		for k in way.size():
			if ship.job.ended != "": bad += 1; printerr("finished too early: ", way)
			var at := {}
			for w in ship.job.lying: if w.what == way[k][0] and w.room == way[k][1]: at = {"room": w.room, "x": w.at.x, "y": w.at.y, "thing": w}
			for s in ship.stations: if s.act == way[k][0] and s.room == way[k][1]: at = s
			var there := [int(at.room), float(at.y), float(at.x)]
			t += Routes.trip(ship, here, there) + 5.0
			here = there
			for i in ship.backup.charge: ship.backup.charge[i] = 0.0
			ship.backup.charge[at.room] = 1.0
			if at.has("thing"): ship.job.take(at.thing)
			else: ship.use_station(at)
			for i in 80: ship.reactor.step(.1); ship.job.step(.1)
		for i in ship.backup.charge: ship.backup.charge[i] = 0.0     # hand power must not be what saves them
		for i in 60: ship.job.step(.1)
		if ship.job.ended != "won" or not is_finite(t): bad += 1; printerr("this way should work: ", way, " ", ship.job.leads)
		times.append(roundi(t))
	times.sort()
	Save.unpack(clean, ship, p)                # shortcuts that must fail
	for i in ship.backup.charge: ship.backup.charge[i] = 1.0
	for act in [["generator", 610], ["cryo", 203], ["thaw", 414]]:
		for s in ship.stations: if s.act == act[0] and s.room == act[1]: ship.use_station(s)
	if ship.sleepers.generator or ship.sleepers.tap or ship.reactor.thawed: bad += 1; printerr("something worked without its part")
	if ship.job.leads.size() < 5: bad += 1; printerr("a dead console should say what it needs: ", ship.job.leads)
	for i in 100: ship.job.step(.1)
	if ship.job.ended != "": bad += 1; printerr("ended with nothing fixed")
	ship.job.bag.append("fuse")                # save and load give back the same game
	ship.backup.charge[405] = .37
	var before := Save.pack(ship, p)
	var after: Dictionary = str_to_var(var_to_str(before))
	Save.unpack(clean, ship, p)
	Save.unpack(after, ship, p)
	if var_to_str(Save.pack(ship, p)) != var_to_str(before): bad += 1; printerr("a loaded game differs from the saved one")
	Save.unpack(clean, ship, p)
	for i in ship.backup.charge: ship.backup.charge[i] = 0.0
	for i in 7201: ship.sleepers.step(1.0); ship.job.step(1.0)
	if ship.job.ended != "lost": bad += 1; printerr("losing everyone should end the game")
	Save.unpack(clean, ship, p)
	print("ways to save them: %d, all work. Knowing the way: %s to %s" % [ways.size(), Backup.clock(times[0]), Backup.clock(times[-1])])
	return bad
