class_name ShipLinks
extends Node2D
## Doors, lifts and the passages that run through solid hull. Placeholder art.

var ship: Ship

func _draw() -> void:
	var dark := Color("07090c")
	var steel := Color("5d6877")
	for l in ship.links:
		match l.kind:
			"door":
				var a := Ship.rect_of(ship.rooms[int(l.a)])
				var b := Ship.rect_of(ship.rooms[int(l.b)])
				draw_rect(Rect2(a.end.x - 6, l.y - 72, b.position.x - a.end.x + 12, 72), steel)
				draw_rect(Rect2(a.end.x - 6, l.y - 68, b.position.x - a.end.x + 12, 66), dark)
			"lift":
				var a := Ship.rect_of(ship.rooms[int(l.a)])
				_shaft(l.x, a.end.y - 100, ship.rooms[int(l.b)].levels[0])
			"inner": _shaft(l.x, l.y0 - 60, l.y1)
			"tunnel":
				var b := Ship.rect_of(ship.rooms[int(l.b)])
				_bore(Rect2(minf(l.x, b.end.x) - 4, l.y - 76, absf(b.position.x - l.x) + 8, 76))
			"tower":
				var top: float = l.y
				var roof: float = Ship.rect_of(ship.rooms[int(l.b)]).position.y
				var pod := Ship.rect_of(ship.rooms[int(l.a)])
				_bore(Rect2(l.x - 28, top - 76, pod.position.x - l.x + 34, 76))
				_shaft(l.x, top - 70, roof + 176)

func _bore(q: Rect2) -> void:
	draw_rect(q, Color("5d6877"))
	draw_rect(q.grow(-3), Color("1b1f27"))
	for x in range(int(q.position.x) + 24, int(q.end.x), 48):
		draw_rect(Rect2(x, q.position.y + 3, 4, q.size.y - 6), Color("2c323d"))
	draw_rect(Rect2(q.position.x, q.end.y - 8, q.size.x, 3), Color("66717f"))

func _shaft(x: float, top: float, bottom: float) -> void:
	draw_rect(Rect2(x - 24, top, 48, bottom - top), Color(.03, .035, .05, .6))
	draw_rect(Rect2(x - 24, top, 3, bottom - top), Color("5d6877"))
	draw_rect(Rect2(x + 21, top, 3, bottom - top), Color("5d6877"))
	for y in range(int(top) + 8, int(bottom) - 4, 16):
		draw_rect(Rect2(x - 1, y, 2, 8), Color("39414d"))
	draw_rect(Rect2(x - 21, bottom - 5, 42, 5), Color("c9a227"))
