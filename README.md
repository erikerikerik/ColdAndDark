# Cold and Dark

Deep Space Repair Vessel Asclepius.47. One survivor wakes up in cryo, in a wheelchair, on a wrecked ship. Get it to jump.

**Open it:** install [Godot 4.5 or newer](https://godotengine.org/download) (free), choose Import, pick `project.godot`, press Play.

**New game** is the first playable goal: keep the sleepers alive. **Look around the ship** has no clock and lets you jump to any room.

| Key | Does |
|---|---|
| A / D | Roll |
| W / S | Ride a lift, or climb through a hatch into a Jefferies tube |
| E | Use a console or take a battery. Hold it at a red wheel to spin up power |
| F | Plug a battery into a wheel, or take it back |
| Esc | Pause and save |
| Shift | Go faster (Look around only) |
| Scroll, drag | Zoom, look around |
| M | Whole ship |
| P | Scaling pixel on / off (Look around only) |
| G | Go to a room number (Look around only) |
| Space | Back to her |

## Room numbers

`308` = deck 3, 8th frame back from the bow. Decks run 1 (top) to 9 (bottom); 0 is the tower. A number never changes when other rooms are renamed.

## Files

- `art/4k_ship.jpg`: the master drawing. The hull and rooms are traced from it. Rooms added later (011, 012, 013, the big 407) are listed near the top of `tools/trace_ship.py`.
- `data/ship.json`: the traced shape. Made by `tools/trace_ship.py`; don't edit by hand.
- `data/rooms.json`: names, crew, purpose. **Edit this one.** `"source": "proposed"` means nobody has decided it yet.
- `art/rooms_hi/`: one hi-res picture per room, 4 pixels per game unit. Paint over any of them in Photoshop, then run `python3 tools/paint_rooms.py` to refresh the small copies in `art/rooms/`.
- `art/hi/`: her, the hull, the reactor machinery, and the 2016 tree, coolant pipe and command pod.
- `shaders/lens.gdshader` and `scripts/lens.gd`: the scaling pixel.
- `tools/dress.py`: pipes, wires, ribs and greeblies on the walls.
- `data/layout.json`: where wheels and ladders hang. Made by `tools/paint_rooms.py`.
- `tools/big_rooms.py`: the hand-set mess hall, captain's rooms and science deck.
- `tools/light.py`: the painter. Shapes have height and material, and get lit for real.
- `scripts/job.gd`: the first goal, its steps and clues.
- `docs/DESIGN.md`: what the 2016 files say, and the draft repair steps.
- `docs/ship_map.webp`: the whole ship at game size.

Browser version: `mkdir -p web && godot --headless --export-release Web web/index.html` (needs the Godot 4.5 export templates).

Check the ship after a change: `godot --headless --script tests/test_ship.gd`
