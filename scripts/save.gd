class_name Save
extends RefCounted
## One saved game, written every few seconds and when you leave. The two-hour clock only runs while the game does.

const PATH := "user://save.json"
const VERSION := 1
const PLAYER := ["room", "tube", "level", "facing", "in_chair", "chair_room", "chair_load"]
const JOB := ["bag", "leads", "fused", "fuelled", "hotline", "ended", "played"]
const REACTOR := ["thawed", "pumping", "bypass", "running", "power", "heat", "reach"]

static func exists() -> bool: return not load_file().is_empty()
static func wipe() -> void: if FileAccess.file_exists(PATH): DirAccess.remove_absolute(PATH)

static func load_file() -> Dictionary:
	if not FileAccess.file_exists(PATH): return {}
	var d: Variant = str_to_var(FileAccess.get_file_as_string(PATH))
	return d if d is Dictionary and d.get("version") == VERSION else {}

static func pack(ship: Ship, p: Player) -> Dictionary:
	var d := {"version": VERSION, "at": p.position, "chair_at": p.chair_at, "charge": ship.backup.charge, "plugged": ship.backup.plugged, "batteries": ship.backup.loose, "carried": ship.backup.carried,
		"left": ship.sleepers.left, "lost": ship.sleepers.lost, "warned": ship.sleepers.warned, "generator": ship.sleepers.generator, "tap": ship.sleepers.tap, "bow": ship.sleepers.bow, "lying": ship.job.lying}
	for k in PLAYER: d["p_" + k] = p.get(k)
	for k in JOB: d["j_" + k] = ship.job.get(k)
	for k in REACTOR: d["r_" + k] = ship.reactor.get(k)
	return d.duplicate(true)

static func write(ship: Ship, p: Player) -> void:
	if p.riding: return                        # never save halfway up a lift or a ladder
	var f := FileAccess.open(PATH + ".new", FileAccess.WRITE)
	if f == null: return
	f.store_string(var_to_str(pack(ship, p)))
	f.close()
	DirAccess.rename_absolute(PATH + ".new", PATH)

static func unpack(d: Dictionary, ship: Ship, p: Player) -> void:
	d = d.duplicate(true)
	for k in PLAYER: p.set(k, d["p_" + k])
	for k in JOB: if k not in ["bag", "leads"]: ship.job.set(k, d["j_" + k])
	ship.job.bag.assign(d.j_bag)
	ship.job.leads.assign(d.j_leads)
	ship.job.lying.assign(d.lying)
	for k in REACTOR: ship.reactor.set(k, d["r_" + k])
	p.position = d.at
	p.chair_at = d.chair_at
	ship.backup.charge = d.charge
	ship.backup.plugged = d.plugged
	ship.backup.loose.assign(d.batteries)
	ship.backup.carried = d.carried
	ship.backup.carry_max = Backup.CARRY if p.in_chair else 1
	for k in ["left", "lost", "warned", "generator", "tap", "bow"]: ship.sleepers.set(k, d[k])
	p.queue_redraw()
