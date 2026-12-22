# Hall concepts

Four clearly different looks for the same museum: a grand aula with highlights of
the key machines, and one room per era. Each file here draws one of them as a
sketch, good enough to judge the idea. Only the chosen one gets its light baked
and becomes walkable, so a concept must survive that: plain colour x light,
no refraction, no moving light. A mirror-like *flat floor* and plain
see-through glass are fine.

The owner's words: the aula should be grandiose, like the BMW Museum or another
huge institution; take examples from several impressive museums and make our own
visual expression. **Never copy one museum's style.** Each concept lists what it
borrows and what is ours.

## Rules for all four

- The machines are the point. Every aula stages six highlights (`alto`, `c64`,
  `macsys1`, `sunos414`, `indyr4400`, `win95`) so that at least two are clearly
  recognisable from the first view, each with its own pool of light.
- Eight eras lead off the aula, and all eight are visible or clearly announced
  from the first view: 1960s-70s, 1980-1983, 1984-1989, 1990-1994, 1995-1999,
  2000s, 2010s, 2020s. A visitor must see where to go next.
- Human scale next to grandeur: rails, steps, benches or doorways of real size
  tell how big the void is. The aula is at least 14 m high.
- Real depth: thickness on every edge, shadow gaps, skirtings, joints, reveals.
  No bare box, no surface that simply stops, nothing floating without a support.
- One dominant colour, one support, one accent. The rooms take one colour each.
- The era room shows **1984-1989** (21 machines, `helper.keys(2)`), all of them,
  each reachable on foot. It must feel like the same building as the aula, but
  lower, calmer and closer. About 90 to 160 square metres.
- Labels are era years and "Kernel Hive", nothing invented.

## The four

**`kenno` (the cell).** A hexagonal aula, about 24 m across and 20 m high. The
ceiling is a deep honeycomb of concrete cells that filters daylight into slanted
shafts. Two rings of tall hexagonal portals in the six walls lead to the eras,
the upper ring from a gallery with a slender rail. In the middle hangs a giant
ferrite core memory: a tilted lattice of copper wires with a dark ring on each
crossing, some rings lit amber so that they spell a bit pattern. The highlights
stand on a hexagonal stepped plinth below it. Warm pale concrete, copper, one
honey yellow. Room: the cell scaled down, a flat honeycomb ceiling with lamps in
some cells, hexagonal islands of desks, one honey-coloured wall.
Borrows: one void you see everywhere from (Guggenheim, Mercedes-Benz Museum), a
suspended signature piece (BMW). Ours: the hive and the core memory.

**`aukio` (the square).** An inner city at night: a hall 40 x 22 m and 15 m high,
near-black polished floor, dark ceiling with a sparse grid of tiny lights. Eight
houses of different width and height stand around the square, each a glowing
volume in its era's colour. Their fronts are coarse pixel displays (cells of
25 to 40 cm, some off) showing period bitmaps drawn by us: a glider, a cursor
arrow, a floppy, a smiling cube, a wait hourglass, a window frame. A white bridge
and ramp cross the square above head height. Highlights on low lit discs. Room:
inside a house, a luminous ceiling, walls of soft light in one colour, machines on
long white floating tables, a dark floor.
Borrows: glowing houses along a street with bridges (BMW). Ours: façades as
low-resolution screens.

**`terminaali` (the terminal).** A railway hall 60 m long, 24 m wide, 18 m high:
slender green-black steel arches, a glazed barrel vault, low sun drawing the ribs
on a pale stone floor. Across the middle hangs a giant split-flap board listing
the eight eras as departures with platform numbers. The eras are platforms:
eight brick and glass pavilions, four on each side, under a walkable terrace. The
highlights stand along the centre line like locomotives on short stretches of
inlaid rail with buffer stops. Room: a waiting room with panelling, long benches
turned into desks, globe lamps, an arched window to the hall.
Borrows: the vaulted nave and terraces (Musee d'Orsay). Ours: the pun on the
terminal, time as departures.

**`kaari` (the arc).** One white flowing shell with no straight wall, 36 m across
and 16 m high, open to the sky through long lens-shaped slots. A red carpet runs
like a river from the entrance, splits into eight rounded tunnels, one per era,
and sinks in the middle into a round conversation pit with red seats. The floor
is small round mosaic tile that climbs up into the walls and desks. Highlights sit
on mushroom pedestals that grow from the floor. Room: a rounded capsule, walls
curving into the ceiling, niches with machines, one saturated colour below waist
height and white above.
Borrows: thin concrete shells and red carpet (TWA Flight Center). Ours: the paths
drawn like traces on a circuit board, ending in round pads at each machine.

## Writing one

```python
def aula(kit, helper):            # room(kit, helper) is alike
    kit.material("stone", "#cfc6b8", "room/plaster-albedo.jpg", 2.0)
    kit.material("floor", "#15171b", gloss=0.25)
    kit.floor("stone", -12, 12, 10, -10)
    helper.machine(kit, "c64", 0, 0.9, -3)       # key, x, top of the plinth, z, turn
    return {
        "views": {"entrance": ((0, 1.6, 9), (0, 5, -4), 62)},   # eye, looking at, vertical fov
        "signs": [{"text": "1984-1989", "pos": (0, 4, -9.9), "rotY": 0, "height": 0.6,
                   "color": "#f2b233", "emit": 0}],
        "sky": (0.6, 0.75, 1.0),                 # background radiance
        "sun": ((-0.4, -1, -0.3), 4.0, (1, 0.93, 0.82)),   # optional
        "exposure": 0.0, "screens": 1.2,
    }
```

Frame: metres, y up, the visitor walks towards -z. `kit.py` has the pieces:
`quad`, `strip` (curved bands; use it for vaults and shells), `wall`, `floor`,
`ceiling`, `box`, `mesh`, `slab`, `tube`, `ball`, `at` (local frame), `area` and
`point` lights, `chair`, `desk`, `plant`. The first view is the entrance and is
also where the panorama is taken, at eye height 1.6. Give the aula three views
(entrance, a grand diagonal, close to a highlight) and the room two.

```sh
blender -b --python blender/halls/sketch.py -- kenno out --part aula --width 640 --samples 16
blender -b --python blender/halls/sketch.py -- kenno out --part aula --pano --width 6144 --samples 128
```

Machines come modelled on a 0.72 m desk. 51 of them (`helper.towers`, among them
`alto` and `win95`) also have a cabinet standing on the floor beside the desk, so
give those a top exactly 0.72 m above its own platform, with the right end open.

Draw small and often, look at every picture, and compare it with the paragraph
above. Finished means: stills at 1920 px and a panorama for both parts, with no
black patches, light leaks, flat facets on curves or blown-out whites.

`viewer.html` shows the panoramas to look around in: save it as `index.html`
beside `<concept>-<part>-pano.jpg` files.
