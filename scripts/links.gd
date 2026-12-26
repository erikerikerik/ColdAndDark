class_name ShipLinks
extends Node2D
## One door, lift, or passage through solid hull. Each is its own node so it can go dark with its rooms.

const SHAFT := preload("res://art/hi/shaft.png")
var ship: Ship
var link: Dictionary

func _ready() -> void:
	texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED

func _draw() -> void:
	for l in [link]:
		match l.kind:
			"door":
				var a := Ship.rect_of(ship.rooms[int(l.a)])
				var b := Ship.rect_of(ship.rooms[int(l.b)])
				_doorway(a.end.x - 6, l.y - 72, b.position.x - a.end.x + 12)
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

func _doorway(x: float, y: float, w: float) -> void:
	draw_rect(Rect2(x - 2, y - 4, w + 4, 76), Color("2b313b"))
	draw_rect(Rect2(x - 2, y - 4, w + 4, 1), Color("9aa7b8"))
	for side in [x - 2, x + w - 1]:
		draw_rect(Rect2(side, y - 4, 3, 76), Color("596473"))
		draw_rect(Rect2(side, y - 4, .75, 76), Color("a4b1c1"))
	draw_rect(Rect2(x + 1, y + 1, w - 2, 69), Color("0a0c11"))
	for k in 8: draw_rect(Rect2(x + 1, y + 1 + k * 2, w - 2, 2), Color(.35, .42, .52, .30 - k * .036))
	draw_rect(Rect2(x + 1, y + 70, w - 2, 2), Color("8a7424"))
	draw_rect(Rect2(x + w / 2 - 2.5, y - 2.5, 5, 2), Color("58e07a"))

func _bore(q: Rect2) -> void:
	draw_rect(q, Color("5d6877"))
	draw_rect(q.grow(-3), Color("1b1f27"))
	for x in range(int(q.position.x) + 24, int(q.end.x), 48):
		draw_rect(Rect2(x, q.position.y + 3, 4, q.size.y - 6), Color("2c323d"))
	draw_rect(Rect2(q.position.x, q.end.y - 8, q.size.x, 3), Color("66717f"))

func _shaft(x: float, top: float, bottom: float) -> void:
	draw_set_transform(Vector2(x - 24, top), 0, Vector2(.25, .25))
	draw_texture_rect(SHAFT, Rect2(0, 0, 192, (bottom - top) * 4), true)
	draw_set_transform(Vector2.ZERO)
	draw_rect(Rect2(x - 20, bottom - 6, 40, 6), Color("2a2f38"))
	draw_rect(Rect2(x - 20, bottom - 6, 40, 1.5), Color("e0b93a"))
	for k in 5: draw_rect(Rect2(x - 18 + k * 8, bottom - 4, 4, 3), Color("c9a227"))
