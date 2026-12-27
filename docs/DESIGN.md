# Design notes

## What the 2016 files say

- **Dates.** Mood boards June 2015. Main push May to July 2016. Last work 17 October 2016: `test_hallway.png`, then `4k_ship.jpg`, then `Application 3.mfa`, a Clickteam Fusion file with the ship drawing loaded at half size.
- **Size.** Standing figures in the drawing are about 27 px tall. At 1.75 m each, a normal room is about 14 m wide and 7.5 m high, and the ship is about 415 m long. In the game she is about 40 px tall seated, a room is 320x176, and the ship is 9,632 px long.
- **102, bow top.** Cryo pods, a person on a red med bed, a figure in a wheelchair: the opening scene.
- **009, tower.** A holo-planet on a pedestal, wall screens, and a pilot seat out in a honeycomb glass nose: navigation and command.
- **308, dome.** The tree has two gallery levels, a ladder, a curved ramp, a pump box on the left, and roots that drop through the floor into a water basin. The room right under the trunk is the basin. It was 408, and is now behind the glass in the mess hall, 407.
- **engine.psd.** Three tanks feed a coolant line, frozen or clogged at the third, down to a pump. A second (red) pipe run and a mezzanine. It lives in 414, the reactor hall.
- **Colour.** The six palette colours fade to grey as they leave the centre. Read here as six systems, with colour meaning "powered": power yellow, engines red, nav blue, life green, cryo cyan, crew magenta.
- **Ring.** An early hidden ship sketch shows the tower as one arm of a cross with a pod at each end, so the tower and bottom spike look like a spinning ring seen edge-on.
- **Body parts layer.** Head, torso, arms and legs drawn separately: she was going to be animated as a jointed puppet.

## Rooms changed since the drawing (decided)

98 rooms now. The outline of the ship is still exactly the drawing's.

- **205 and 318 swapped.** Battery bank A is now in the bow at 205, one deck below the sleepers. The infirmary ward is aft at 318.
- **407, mess hall.** 407 and 408 joined, and a little taller. The back wall is glass in a picture frame, with the tree's roots and water basin behind it. The crew strung lights through them and made them decor. Since then the roots have broken one pane and taken a table. The number 408 is retired.
- **012, science deck.** Five floors that fill the whole neck of the tower, with the lift up the middle. It is the only way to the command pod.
- **011, captain's quarters**, right behind the command pod. **013, captain's mess**, aft of the neck.

Filled in around that (proposed):

- The five floors, top to bottom: telescope, botany, chemistry, rocks, and a tank with something asleep in it that nobody labelled.
- The captain's mess is still laid for seven, with one chair on its back.
- 310, the old mess hall, is a pantry for the galley. 302, the old captain's cabin, is the lieutenant's, with a copy of the captain's codes: a second way into the safe in 011.

## First playable version (goal decided, steps proposed)

She wakes up and gets lasting power to the pods before their two hours run out. `scripts/job.gd` holds all of it.

| What she needs | One way | Another way |
|---|---|---|
| A source | Generator 610, with a can of fuel from 504 or 516 | Reactor 414, started there or from 316 |
| Coolant for the reactor | Thaw tank 3 and pump: full power, reaches the pods by itself | Bypass in 420: half power, still needs a line |
| Heat to thaw tank 3 | Torch from 410 | Hot line in 406 |
| A line to the pods | Breaker 203, with a fuse from 413 or 418 | Switchboard 317 |

- 13 combinations, all tested. She learns the steps by trying things: each dead console adds a clue at the top left.
- It ends when everyone still alive is on lasting power, or when no one is left.
- The clock stops when the game is paused or closed. One save, written every 5 seconds.
- **Open question:** someone who knows the way needs only 1 to 2 minutes. How long a first-time player needs is not known until someone plays it. If two hours turns out far too generous, either shorten the clock or make the steps longer.

Parked for later: sound, waking someone, moving sleepers to 318, saving the tree, space legs, the jump.

## Sleepers (decided)

The pods run on a battery that lasts two hours from the moment she wakes. She has that long to work out how to keep them powered.

- Three bays, each with its own clock: 102 (one person), 103 (five passengers), 105 (two crew). The clock is on the wall and at the top right of the screen.

How it works around that (proposed):

- Any power in a bay holds its clock. Hand power only buys time.
- Lasting power charges the battery back up. See "First playable version".
- If a clock reaches zero, that bay is lost. If all three are lost, the game is over.

## Jefferies tubes (decided)

Every other floor has a crawlway under it: decks 2, 4, 6 and 8. Eight tubes, J1 to J8. J5 runs almost the whole length of the ship.

- The gaps are 40 units taller than in the drawing. Rooms, numbers and outline are the same.
- No tube needs power, so a tube is always the second way past a dead lift.

How she uses them (proposed):

- The chair does not fit. She leaves it at the hatch and crawls, about a third of her rolling speed, and has to come back for it.
- Out of the chair she can drag one battery (the rest stay on the seat) and spins hand wheels at half speed.

## Walls (decided)

No plain walls. `tools/dress.py` adds ribs with gussets, ceiling pipes, drops with valves, wires, ducts, vents, panels, patches and labels.

- Pipes are ship systems: same height and colour along a deck, so you can follow them from room to room.
- Spacing is uneven on purpose, and about a third of the rooms are mirrored.

## Hand wheels: the emergency-emergency backup (decided)

The reactor starts offline and the ship is dark. Every room has a hand wheel on its back wall, in a different place each time, where the furniture leaves a gap. Her own room, 102, has rollers in the floor instead: she backs the chair on and spins her own wheels, which fills it twice as fast.

- Hold E to spin it. A second and a half buys about 40 seconds; about 12 seconds fills it to the five-minute maximum.
- A bar shows the charge: five blocks, one per minute, on screen and on the wheel itself.
- Rooms that touch it get part of the power (45%). It does not pass on any further.
- The light steps down as time runs out: full above 2 minutes, then 80%, 55% under 1 minute, 32% under 20 seconds.
- In the last 20 seconds the lights blink, and faster in the last 8. Never more than about two flashes a second, for people with photosensitive epilepsy.
- Lifts and consoles keep working on every step, right to the end.
- Each battery in a wheel slows the drain: a full bar lasts 10 minutes with one, 15 with two. Batteries do not fill it.
- She can carry three batteries and take them back out of a wheel.

Added to make power matter (proposed):

- Lifts between rooms and most consoles need at least 10% power, so light from next door is enough.
- She has a headlamp, so a dark room is hard to see but never impossible.
- The bypass valve in 420 turns by hand, with no power needed.
- The wheel is always on the same floor as the lift, so she can never be stranded. The test checks this.
- If the power in 414 dies before the reactor is up, the coolant pump stops.
- Eight batteries, where someone would have kept one: 303, 313, 419, 512, and two each in 205 and 510.

To tune it: the constants at the top of `scripts/backup.gd`.

## The scaling pixel (decided)

Zoomed out, the set and the hero are very pixelated. Zooming in splits the blocks and gains finer detail.

- One lens covers the whole world, so she and the rooms always share the same grid.
- Block size runs from 16 game units (whole ship) to a quarter of a unit (full hi-res art).
- Blocks stay fixed to the ship, so nothing crawls as the camera moves. New detail arrives from the middle of the view outwards.
- Bigger blocks also use fewer, stronger colours.
- Room numbers get a readable tag once the painted ones turn into blocks.
- Hi-res pictures load only for rooms you are close to.

To tune it: `FULL` and `level_for` in `scripts/lens.gd`.

## Room 414, the reactor hall (decided)

The ship's showpiece: a place for the best art, effects and interactions.

- Coolant: thaw tank 3 (top deck) and run the pump (bottom deck), or open the bypass in 420 for half strength.
- Start it from the console in 414 or from reactor control, 316.
- Start it with no coolant and it overheats, vents and shuts itself down.
- Full power lights the whole ship, spreading out from 414. Half power only reaches the middle.

## Why every room looks different

No two rooms share a picture, and nothing is random decoration. Each room is painted from:

1. **What it is for.** Seven wall finishes (medical, home, garden, tech, plant, cargo, hallway) and its own furniture.
2. **What happened to it.** Four causes, stronger the closer a room is:
   - Fuel tank 518 blew: soot and debris, heaviest on the side facing it.
   - The tree's roots only grow down (decided): 406, 407, 409 and 410, on the deck below it. Never beside or above it.
   - The basin in 407 leaks: water in 506 to 510 below.
   - Heat was lost or a room is open to space: ice at the bow lens, the far stern and the escape pods.

The causes are proposed. `python3 tools/paint_rooms.py` paints them. You can paint over any file in `art/rooms_hi/`; the script won't overwrite it unless told to.

## Draft steps (proposed)

A loose order. Each step has at least two ways through.

| Step | One way | Another way | It costs you |
|---|---|---|---|
| 1. Get power | Spin hand wheels room by room, then add batteries, and start the backup generator, 610 | Wire battery bank 205 into 317 | Generator eats air; batteries also feed the chair |
| 2. Keep the sleepers alive | Restore cryo coolant, 202 | Move them to the infirmary, 318, or wake one | Coolant is shared with the engines; 318 is a long haul aft; a waker breathes |
| 3. Get air and water | Save the tree: 308, its basin in 407, 404 | Run the scrubbers, 320 | Tree is slow; scrubbers burn power |
| 4. Know where you are | Clear the bow sensor, 101 | Paper charts, 213, plus the data vault, 712 | Outside trip, or a less exact jump |
| 5. Fix the drive | Clear the coolant line and pump in 414 | Bypass through 420 and 515 | Three decks of travel in 414; bypass halves the power |
| 6. Aim the ship | Nav core, 711 | Gyros by hand, 710 | Power, or precision |
| 7. Jump | From the command pod, 009 | Manual thrust station, 427 | 427 is at the far end of the ship |

**Space legs:** built in 412. They open ladders, gaps and high mezzanines that the chair can't use. They drain cells from 205 or the suit batteries in 510. The chair never needs power, so it stays useful.
