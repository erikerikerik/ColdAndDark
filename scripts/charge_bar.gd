class_name ChargeBar
extends Control
## The hand-wheel charge of the room she is in: five blocks, one per minute.

const CELL := Vector2(52, 14)
const GAP := 4.0
var ship: Ship
var player: Player

func _process(_d: float) -> void: queue_redraw()

func _draw() -> void:
	var b := ship.backup
	var id := player.room
	var left: float = b.time_left(id)
	if player.tube != "" or ship.by_reactor(id) or (left <= 0.0 and not b.at_wheel(id, player.position)): return
	var wide := Backup.BLOCKS * (CELL.x + GAP) - GAP
	draw_rect(Rect2(-wide / 2 - 8, -6, wide + 16, CELL.y + 12), Color(.03, .04, .06, .88))
	for k in Backup.BLOCKS:
		var cell := Rect2(Vector2(-wide / 2 + k * (CELL.x + GAP), 0), CELL)
		draw_rect(cell, Color("20262f"))
		var full: float = clampf(b.charge[id] * Backup.BLOCKS - k, 0.0, 1.0)
		if full > 0.0: draw_rect(Rect2(cell.position, Vector2(CELL.x * full, CELL.y)), Color(b.tint(id), 1.0 if b.blink(id) > .9 else .45))
