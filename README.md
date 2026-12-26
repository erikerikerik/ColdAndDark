# Cold and Dark

Deep Space Repair Vessel Asclepius.47. One survivor wakes up in cryo, in a wheelchair, on a wrecked ship. Get it to jump.

**Open it:** install [Godot 4.5 or newer](https://godotengine.org/download) (free), choose Import, pick `project.godot`, press Play.

| Key | Does |
|---|---|
| A / D | Roll |
| W / S | Ride a lift (stand on the shaft) |
| E | Use a console (try 414) |
| Shift | Go faster |
| Scroll, drag | Zoom, look around |
| M | Whole ship |
| G | Go to a room number |
| Space | Back to her |

## Room numbers

`308` = deck 3, 8th frame back from the bow. Decks run 1 (top) to 9 (bottom); 0 is the tower. A number never changes when other rooms are renamed.

## Files

- `art/4k_ship.jpg`: the master drawing. The hull and all 96 rooms are traced from it.
- `data/ship.json`: the traced shape. Made by `tools/trace_ship.py`; don't edit by hand.
- `data/rooms.json`: names, crew, purpose. **Edit this one.** `"source": "proposed"` means nobody has decided it yet.
- `art/rooms/`: one picture per room. Paint over any of them in Photoshop.
- `docs/DESIGN.md`: what the 2016 files say, and the draft repair steps.
- `docs/ship_map.png`: the whole ship at game size.

Check the ship after a change: `godot --headless --script tests/test_ship.gd`
