# High-detail machine models

How to remodel one museum machine so that it holds up next to a photo, and how to
tell whether it does. The reference result is the SPARCstation 5 in `blender/hq/`.
These models are **not wired into the hall**: they are judged in a separate viewer first.

## Method

1. **Research.** Dimensions from the maker's service manual and data sheet, then photos of
   the exact model from several directions. Write every number in the module's
   docstring as MEASURED (document), SCALED (off a photo) or ESTIMATED.
   Record each photo's author and licence. Museum originals never enter the repo.
2. **Model** in millimetres with `geo.py`, front toward −Y. Every part of the desk set is
   its own: system unit, monitor, keyboard, mouse, cables. No sharing of generic cases.
3. **Artwork** (logos, badges, key legends) is drawn by `art.py`, in the system Python.
4. **Build**: `blender -b -t 6 --python blender/hq/build.py -- <machine> <outdir>`.
   `--quick` skips the bakes; `HQ_DRAFT=2` halves them. `--quick` writes to the same
   file names, so give it another outdir than the finished bake.
   **Bake on the operator's M5 Mac, not on the lab box**: the box also runs the public
   stations, and even a capped bake (`nice -n 19 taskset -c 0-5`) loads it for 5-15 minutes.
5. **Look, list the faults, fix, look again**, at least twice. Render in three.js, not
   only Blender: front, photo angle, keyboard close-up, side, rear, and the far version.
   Judge beside the photo and the old model from the same camera.

## Adding a machine

- One module a maker (`sun.py`, `hp.py`) with `materials(a)` and a function a part, each
  returning a list of objects built round its own origin; printed matter in `<maker>_art.py`
  when the module nears 600 lines. Shared small parts are in `parts.py`.
- Every machine has a folder, `machines/<id>/`. `model.py` is the machine: `art(a)` returns the artwork rects and `build(a, arts)` the
  groups, glass, far silhouette and bake sizes, with every part placed on the desk. Beside it
  `spec.json` holds the name, the screen picture and the camera views; further modules (`art.py`, `case.py`, `open.py`)
  and the machine's own pictures stand there too. Displays, mice and drives that several machines have are in
  `machines/shared/`. A module is imported under its long name: `from machines.a1000 import case as a1000_case`. There is **no list to edit**: many machines
  are made at once, so a machine touches only its own files. Changes to `geo.py`, `pipeline.py`
  and the other shared files go through whoever runs the batch.
- The kit's `panels` and `bays` (see `panels.py`) say what comes off and where the case is hollow.
  `build.py -- <id> <dir> --case` writes a model whose panels can be opened, and prints whether
  the bay is empty. A machine that comes apart fully adds `open_art` and `open_kit`.
- `machines/<id>/sources.md` is the source table: every port, plug, logo, vent and main size, and
  the photo or document it follows. What no photo shows is asked for, then marked ESTIMATE.
- Order that works: outer shells and front, `--quick` render, compare with the photo, then
  controls, legends, rear, cables. About 28 materials in five groups fits the 30 draws.

## Machines that open

`build.py --open <machine>` writes `<machine>.open.glb`: the whole unit that opens, with walls
and insides, as separate named parts. `view/exploder.js` plays it. The closed near and far files
stay as they are. First example: `c64/inside.py`, 26 parts; a disk drive as a unit of its own: `c1541/inside.py`.

Model the closed machine so that this can be added later:

- Every real moulding or sheet is an object of its own. Keep what comes off (lid, bezel, side
  covers) in separate lists; do not fuse it with the chassis by a boolean. In near they may
  share a group, because each group costs draws.
- Build a shell with a function that takes an inset, so the hollow is the same shape again:
  2.5 mm for plastic, 1.0 mm for sheet metal (`c64.shell(wall=...)`). Cut the hollow before
  ribs, posts and other small features; then the openings go through the wall by themselves.
- A connector panel is sheet metal with real holes: thin sheet, a dark `fill_` plate 4 mm behind it,
  and pictures of the mating faces (`sgi_art.faces`) in drawn shells.
- What only hides the emptiness (black back plates, cores) goes into a list of its own, named
  `fill_<what>`, and is left out of the open version.
- Drives, cards and connector panels get functions of their own around their own origin.

### The shared form (what the hall reads)

A **unit** is one thing that opens: the computer, or a disk drive beside it. Everything about a unit is in two places.

1. `<unit>.open.glb`, metres, +y up, already standing where the unit stands in `<machine>.near.glb`. The node `machine` has an
   `hq` extra (a JSON string) with `steps`, `replaces`, `cables`, `motions`; every other named node is a part, with an `hq` extra
   holding `name`, `note` and `motions`. `view/exploder.js` reads all of it: `new Exploder(gltf.scene)`, then `set(t)` with t from
   0 (closed) to `steps.length`; `steps`, `parts` and `find(id)` are there for buttons, labels and picking.
2. `machines/<id>/spec.json`, key `open`, a list with the main unit first:

       "open": [
        {"unit": "c64", "name": "Computer", "views": {"0": [[camera], [target]], "2": [...], "8": [...]}},
        {"unit": "c1541", "name": "Disk drive", "views": {...}}
       ]

   `unit` gives the file name and, when it is not the machine itself, its own `machines/<unit>/model.py` (or, for a unit called `<id>_<name>`, `machines/<id>/<name>.py`) with `open_art` and
   `open_kit`. `name` is the button. `views` are metres in the machine's own frame, from the step named by the key until the next
   key. Three are required: 0, the **open step** and the last step. The open step is the smallest key above 0: the step after which
   one sees inside, like the C64's 2. The hall's opening stops there first.

Rules for whoever shows it:

- A machine opens only if its JSON has `open`. Load the file on the first opening, not with the hall.
- While a unit is open, hide the whole near model and the other units' files, and show only the open one: the parts need the
  room where the monitor and the leads stand. At t = 0 swap back; the open unit at rest fills the same box as the near groups in `replaces`.
- One step takes about a second. Closing is the same timeline backwards.
- `name` is the label at a part, `note` a short sentence for it: what it is or does. Every part has both, because
  the hall shows them when a visitor clicks the part; `check_open.py` names the parts that lack one. Step names tell what is done, in the imperative: "Lift the lid off".

`replaces` lists exactly the near groups the unit stands in for, no others. `python3 blender/hq/check_open.py <dir>/<unit>.open.glb`
checks the file against all of this; with `<machine>.near.glb` in the same folder it also compares the boxes. It must say `ok` before
a unit goes to main. With `--motion` it also runs the steps in Blender and names the parts that pass through each other, with the
step, the time and the place (glTF axes, mm). Parts that sit in one another may touch where they touch at rest while they part,
and what 1 mm of play would clear is let through; anything else is named. Short contacts of less than 3 mm, or right where the parts let go of each other, are listed as grazes and are no fault. The player's loose cables are not tested.
The places where parts lie after each step count as well: they may not lie in one another, nor below the floor in the last view.
A part that is meant to stand in another, such as a rod in its hole, names it in `Part.rests`.
With `--table` it names the parts that end beyond the front edge of a table in the museum halls, or go into the walls of its niche.
Use it for machines that stand on such a table. When a part does not fit, lay the parts closer or move the whole machine back a little.

### Building one

`openable.closed(build(a, arts), "system", ...)` hands over the closed machine's own objects, sorted by near group and by panel and without
the `fill_` stand-ins, so that both files are the same machine. The picture of a built-in tube is a part of its own with the id `screen`: a live picture goes on it.

The open version is a dict from `open_kit(a, arts)` in `machines/<id>/model.py`; `open_art(a)` there
draws its artwork:

| key | contents |
|---|---|
| `parts` | list of `openable.Part`: id, name, objects, motions, parent, AO size, note |
| `steps` | name of each step |
| `replaces` | the near groups this unit stands in for |
| `at` | mm, where the unit stands on the desk |
| `cables` | optional loose wires between two parts, drawn by the player (`openable.end`): `wires` (colours), `r`, `a`, `b`; `flat: True` makes a ribbon, `r` then being half its thickness; `reach: [mm, mm]` sets how far each end runs straight on, for a higher or lower arch |
| `motions` | optional motions of the whole unit |

- Everything a visitor can read is in English: part names, notes, steps, buttons and page text.
- Ids: `panel_<what>` for outer parts that come off; else `mainboard`, `shield`, `psu`, `fan`,
  `keyboard`, `ic_cpu`, `ram_1`, `connector_<x>`, `cable_<x>`, `screws_<x>`. Underscores only.
- Motions: `move(step, (x, y, z))` in mm and `hinge(step, point, axis, degrees)`, in model axes;
  `span=(from, to)` uses a part of the step. The exporter turns them into glTF axes in the
  node's `hq` extra. Motions add up, so a lid that swings open in step 2 can swing back in 3.
- A hinge turns the part about a point of its **rest place** (and of its parent's frame), and all moves are added after the turning,
  whatever step or order they were given in. So give `point` where the hinge is when the machine is closed, not where an earlier
  move has carried it, and give moves in the unturned axes. Hinges with the same point and axis add their degrees. With two
  different hinges on one part each shifts by its own point alone, so the second does not turn about its point. This holds for
  another axis through the same point too. To turn a part about two axes at once use `turn(step, point, (axis, degrees),
  (axis, degrees), span=...)`, which makes one hinge of them, or put the second hinge on a parent. The player stays as it is,
  because finished machines have moves that allow for this.
- A part moves with its `parent`, on top of its own motions: chips and cans hang on the board.
- Order: screws or latches, lid, large units, shields, main board, chips last. Lift the unit
  first if screws leave downwards. Nothing may pass through anything else; reassembly is the
  same timeline backwards.
- AO: give a size only to large parts, and name in `mates` the parts that may shade it. All
  others are hidden in its bake, or their shadows stay behind when they move.
- Small electronics come from `bits.Kit`: chips, sockets, resistors, capacitors, screws and
  leads in one mesh and one material, coloured from an atlas. A board of 150 parts is one draw.
  Name such objects `bits_...`; they skip the bevel shading that would cost triangles.
- The board itself is a picture drawn in the art stage in the pixel frame of a straight photo
  from above, from the same table of places that positions the parts.
- Target: under 120 000 triangles and 80 draws, 4 MB with WebP (6 MB is refused). Pack with `view/pack.mjs`, which leaves
  positions alone: ordinary quantising rescales the nodes and breaks the motions. It also leaves out texture coordinates
  that no material reads; `--trim` does only that to a file that is packed already.
- Mark inner sizes MEASURED, SCALED or ESTIMATED like the outer ones, and say in the docstring
  which photos show the inside. B160L: Commons 19, 21, 85 and 90.

The Ultra 20 (`ultra20/open.py`, `ultra20/units.py`, 24 parts, 10 steps, 84 319 triangles, 75 draws, 3.9 MB)
is the example for a PC tower. Depths inside came from two photos of the open machine: solve each camera
(position, direction, focal length) from points whose place is known, such as board screws and case
corners, then cross the rays of a point seen in both. Rendering the model from the solved cameras shows
errors at once when laid beside the photo: a missing cooler duct and a fan 20 mm off were found this way.
Rounding positions to 1/65536 m and texture places to 1/16384 before meshopt packing saved 4 %.

`ultra.Parts` sorts the objects of the closed machine by real part as they are made,
so both files share one drawing; what only fakes the inside goes to `fake` and is dropped when open.
Sockets and plugs are in `ultra20/ports.py`: a lofted steel shell round a face drawn in the art stage
costs a tenth of modelled pins. A card seen only at an angle was laid out by squaring its photo up
with a homography. `sun_mark.py` has the true outline of the Sun mark.

The IBM 5160 (`ibm5160/open.py`, 19 parts, 8 steps, 103 982 triangles, 58 draws, 4.1 MB) is the example for a desktop PC with
adapter cards. `ibm5160/layout.py` lists every chip in the pixels of one photo a board and turns them into millimetres with
four known points; the art stage draws pads, tracks and print from that table and `ibm5160/boards.py` stands the chips on them.
Four board photos and one of the open machine took three rounds this way.

`b160l` predates this: its cover is joined into `system`, and the body is solid.

## Keys that go down

The keyboard of an ordinary computer needs nothing done to its model. When a visitor with a mouse sits down, `spa/src/museum/hall/caps.ts`
takes the joined mesh of the caps apart into its loose pieces and lays the station's own board (`spa/src/museum/board/`) over them, which gives
each cap its key; `hall/cutKeys.ts` then moves them, and `boardKeys.ts` sends what the same key of the board on the page sends. What it asks of
a model: the caps are loose from the case and from each other, under a node named `keyboard`, `keys` or `deck`, and stand where the board
has them, give or take a row that is a little off. A keyboard without caps, such as the ZX81's, is a film with the board's keys on it (`FILMS`).

A closed model can have its keys as nodes of their own in `near.glb`: `kit["controls"]`, see `loosen` in `blender/hq/panels.py`; the first is
`nokia9300`. They are cut loose after the shade is baked, so the model looks the same with and without them.

- A key is `key_<id>`, with the id of the station's drawing in `spa/src/ui/device/` and `_` for `.`: `key_a`, `key_k1`, `key_shift_l`, `key_cba1`.
  Keys that the drawing does not have take another prefix: `cover_5`, `cover_send`.
- They hang under empty nodes: `keys` (what one sees when sitting down), `command_keys`, `cover_keys`.
- The node's extra `hq` is JSON: `press` `[x, y, z]`, millimetres to add to the node's `position` when the key is down, and for a joystick
  `tilt`, `{up, down, left, right: [x, y, z, degrees]}`, axis and angle to turn the node by. Its origin is the pivot.
- One material and so one draw a key: the dark sides are a patch in the same picture as the legends.

## Close-up checklist: ports, plugs, vents, logos

Jonni's review found these too coarse on the first machines. Model them for each machine from
its own photos; there is no shared parts library. A small helper is fine only for a standard
connector that repeats unchanged. Render each item from 10-20 cm beside a photo before the
final bake.

- **Every choice has a source**: keep a table in the machine's module docstring, one line for
  each connector, plug, cable, vent and logo, naming the photo or manual page it was drawn from.
  No photo: add a line to `~/scene-v2-reference/KUVAPYYNNOT.md` on the lab box (machine, detail,
  camera direction) and go on with something else. If none turns up, mark it ESTIMATED in the
  table and on the viewer page.
- **Every port is the right kind, in the right place and order**: count them against a rear
  photo or the service manual. Real shell size, a recess with depth, the right number of pins
  or holes in the right rows, the key or notch, and jackscrews, latches or clips where the
  real one has them. No plain dark rectangles.
- **Mounting**: the cutout in the panel, the bracket or nut round it, the slot covers with
  their screws, and the printed or stamped icon or label at each port.
- **Every cable ends in a plug seated in its own port**: plug body, thumbscrews or grip, strain
  relief, then a bend the cable could really make. No cable passes through a case, ends in the
  air or enters a blank panel. Check both ends, the monitor's and the keyboard's too.
- **Power**: the inlet has its three blades and shroud; add the cord if the machine is shown
  running, and the switch with its marking.
- **Vents and fan grilles are holes**, in the real pattern and count, with sheet thickness and
  a dark space behind. Where the fan shows, model hub, blades and finger guard.
- **Logos and badges**: trace the real outline and colours, never a similar font. Embossed,
  inset or a separate plate as on the machine, with an edge that catches light. At least
  15 texture pixels per millimetre, so that it stays sharp when it fills the view.
- **Budget**: the near version stays under 50 000 triangles and 30 draws. Save on hidden faces,
  cable segments and small radii first. If the detail still does not fit, report how much is
  missing instead of dropping it silently.

## Test renders

`blender/hq/view/shot.cjs` renders GLBs with the light of the comparison page. In a scratch
directory: `npm i three@0.185.1 esbuild playwright`, copy the files of `view/` there,
`npx esbuild shot.js --bundle --outfile=b.js`, then `node shot.cjs jobs.json`
(`CHROME=<path>` picks a browser). A job, in metres with +y up and +z to the front:

    [{"out": "/abs/a.png", "w": 1500, "h": 1200, "cam": [0.55, 1, 1.35], "at": [0, 0.22, 0],
      "fov": 30, "models": [{"url": "/abs/ss5.near.glb", "screen": "/abs/desktop.png"}]}]

For an open file add `"t": 2` to the model (steps done, fractions allowed) and, to see some parts
only, `"only": ["mainboard", "ic_cpu"]`.

On macOS the script uses `browser.cjs`: one visible Chrome with a profile of its own that starts
behind the other windows, opens its pages without taking the focus and stays running between
renders. Never call `bringToFront`, and close pages, not the browser.

Shrink textures for the browser with
`npx @gltf-transform/cli webp in.glb out.glb --quality 90`.

## Output

| File | Use | SPARCstation 5 | HP Visualize B160L |
|---|---|---|---|
| `<machine>.near.glb` | the machine in focus | 48 700 triangles, 25 draws, 1.8 MB packed with `view/pack.mjs` | 48 846 triangles, 26 draws, 3.2 MB |
| `<machine>.far.glb` | everything further away | 1 262 triangles with the screen, 2 draws | 460 plus 800, 2 draws |

`ss5.open.glb` opens in nine steps: 68 000 triangles, 65 draws, 4.3 MB packed. `machines/ss5/sources.md`
lists the picture behind each part.

The Commodore 64 set (`c64/desk.py`, `commodore.py`, `c64/art.py`: computer, 1702, 1541) comes to
48 000 triangles in 24 draws; `machines/c64/sources.md` lists the picture behind each connector,
plate and grille. Keep such a table for every machine. Two things there are worth copying: `commodore.swatch()` merges all
plain-coloured small parts into one material, and `HQ_PYTHON` names the Python that has Pillow.

### Picture tubes

The picture is drawn ON the curved glass, never on a flat rectangle in front of it or inset in the middle of it.
`geo.crt_face(w, h, radius, apex, cz, raster, screen, tube)` makes the whole face as one curved surface in two meshes:

- `screen` is exactly the picture area with 0..1 UVs in `TEXCOORD_0` and rounded corners, so a live texture goes straight on it.
- `tube_edge` is the unlit phosphor round it. It has the same material and, through `build.py`, common normals at the seam,
  so black in the picture and the border look alike and reflections run across. The far version carries it as a third draw.

A page that lights the picture must keep the material's own colour and roughness and only add the emission:
`{color: old.color, roughness: old.roughness, emissive: '#fff', emissiveMap: picture}`.

Per machine, from its own photos:

- `radius`, the glass's radius in mm. Early tubes: 9 in about 380, 12 in 500, 14 in 580; "flat square" ones 1.5 to 2 times that. A Trinitron is
  curved sideways only (`vert=0`). Check it in an oblique photo: the edge of the glass and the lines of the picture bend. The first models
  were about half as curved as the real tubes, which is what made the picture look like a flat card.
- `apex`, the depth of the middle of the glass. `geo.tube_y` gives the depth elsewhere: run the bezel's inner lip back to it so that no gap opens at the corners.
- `raster`: as large as in photos of the lit machine. Home computers on a television fill the glass and the mask hides the edge; monitors leave a narrow dark border.
- The colour of `tube` is the phosphor's look with the machine on: dark, tinted as in the photos.

Flat panels use `crt_glass(..., bulge=0)`. `crt_glass` with a bulge still works and is the same surface described by its height.

## Quality bar

- Recognisable as this exact model from its silhouette alone, and by name from its badge.
- Outer size within 2 % of a measured figure; estimates are marked as such.
- Every visible edge has a radius; no faceted curves, floating parts or z-fighting.
- Key layout and legends match the real keyboard and read in the close-up.
- Colours compared with a photo, allowing for its light; plastic has grain, not flat gloss.
- The rear is modelled too: connectors, slots, inlet.
- Near version at most 50 000 triangles and 30 draws; far version at most 1 500 and 3.

## Which tool

The same machine was also built in claude.ai's 3D Builds (parametric CAD).

| | Blender kit | 3D Builds |
|---|---|---|
| Shape accuracy | good | good, and quick to change by parameter |
| Surface | grain, contact shading, printed artwork | one flat colour a part |
| Legends | texture | solid letters, most of the triangles |
| Triangles | 48 752 | 144 966 |
| Browser format | glTF directly | STL, then Blender for colour, normals and screen UVs |

Use the Blender kit. 3D Builds is useful for trying a shape, not for the finished model.

## Traps

- Pillow inside Blender crashes on a FreeType clash; hence the separate artwork stage.
- This Blender has no denoiser: with `use_denoising` on, bakes come out black.
- Booleans with touching cutters delete the body; cut one at a time.
- Metal and see-through ink bake to black in the far version; `flat_colour` handles both.
- See-through prints shade the surface under their own ink and blur the text;
  `_hide_prints` takes them out of the AO bake.
- Raised or see-through prints used to leave boxes in the far version: `tint_ground` now looks
  up the paint behind each print, and `fill_misses` spreads neighbouring paint into holes.
  Where the part behind is painted from a sheet or a swatch, the colour is read from that sheet, unless the
  machine sets the material's `flat` itself.
- Speckled plastic carries its speck tile in the material (`speck=`), so the far version keeps
  the mean colour. Give each colour of plastic its own tile.
- The artwork stage runs in `python3`; set `HQ_PYTHON=<venv>/bin/python` when Pillow lives in
  a venv, as on the Mac.
- A thin "seam" sheet between two shells must not cross the tube or a slot: open it there, or
  it shows as grey corners behind the glass.
- Seller photos are taken from 40-60 cm. Something 45 mm further back looks 10 % narrower;
  compare with a second direction before narrowing the part.
- `fc-match` silently picks another font when Lato, Nimbus Sans or P052 is missing; look at
  the artwork PNGs in `<outdir>/<machine>-art/` first on a new computer.
- Clouds on large flat covers, seen from behind at a low angle, came from a too strong roughness
  mottle (`art.grain`) and from AO sampling noise (`even_out`). Check that view on every machine.
- Bakes run on the graphics chip (`HQ_DEVICE` overrides). On the M5: 17 s a machine instead of 35;
  one bake uses less than a core and the graphics chip only in bursts, so eight at once pay as long as
  the processor is not full of other work.
- `smart_project` can place islands outside the texture; pack them afterwards.

- An open sheet (the monitor's grille) baked from its back side comes out black: check that
  its faces look outward.
- A cutter without a material leaves an empty slot that stops the bake; `geo.cut` now fills it.
- The far bake cannot see a black backing 22 mm behind a sheet; 4-5 mm behind it works.
- Leads are left out of the far bake, because they used to leave their shadow on the panels. A machine whose
  far version has leads says `"far_cables": True` in its kit. Other optional keys: `far_size` (2048 when small
  names must read), `under` (mm, 40; how high the underside of a tipped or tall-footed case reaches), and no `glass` at all for a
  server or cabinet without a screen.
- `"far_extra": lambda: [parts]` in the kit gives the far version parts with a material and sheet of their own (UV layer `art`):
  lettering and joints too fine for the baked picture. They are left out of the bake and cost a draw each.
- The far version gets a lighter picture tube by itself (about 180 triangles instead of 900); the machine need not do anything.
- An opening in a far shell in front of a real recess: `geo.cut(ob, cutters, walls=False)`. The sides and floor an ordinary cut
  leaves would stand in front of the recess and be baked in its place.
- `[hq] far: N open skins turned to face outwards` in the log is not a fault: `bake_far` has mended a `geo.loft` without end caps.
  `WARNING: shade map of ... was packed into ...` is mended as well, but look at that group.
- `view/kuvaa.mjs` also draws the models a machine's JSON lists under `with` (metres, turn in radians). It looks in `ulos/`, then in
  the folders named in `HQ_WITH` (separated by colons).
- An L-shaped key is `Key(..., notch=(width, height, corner))`; `caps(plain=True)` saves a third of the triangles.
- A view in the JSON is `[position, target, fov, width, height, hidden groups, roll in degrees]`; all but two are optional.
- A print that overlaps a hole hides the hole in the far version: keep the art's box clear of it.

## Sun Ultra 20 (`ultra20`)

For the Solaris 10 station; `ultra20/desk.py`, `ultra20/art.py`. 49 906 triangles, 30 draws, 1.7 MB;
far version 673 and the 2 of the screen. Sixteen look-and-fix rounds. A full build takes 1-6 min on the M5, by its load.

- The monitor is the 24.1-inch X7197A (part 365-1423), one of the four displays Sun listed for
  the machine. The 19-inch X7198A is 5:4 and would distort the station's 1280 x 800 picture.
- The keyboard is the Type 7 with the UNIX layout (320-1367), the mouse its 371-0788, plugged
  into the keyboard's hub. The Type 6 USB mouse was not supported on this machine.
- Labels carry no serial numbers. Sources and estimates are in the docstring of `ultra20/desk.py`.
- Photos show Sun's logo on the left side panel; one rendering has it on the right too, which
  is not modelled.

## Next machines: sizes found

| Machine | Height x width x depth | Source |
|---|---|---|
| HP Visualize B160L (`hpuxvue`), modelled as `b160l` | 116 x 445 x 452 mm | openpa.net, B132L/B160L/B180L page |
| Macintosh 512K (`macsys1`), the same case as the 128K, modelled as `mac128k` | 345 x 244 x 277 mm | everymac.com, Mac 128K specification |
| Macintosh keyboard M0110 | 57 x 337 x 171 mm with its cord socket | Computer History Museum, 102672987 |
| Macintosh mouse M0100 | 97 x 62 x 37 mm | Museums Victoria, item 1223787 |
| SGI Indy (`irix`, `indyr4400`), modelled as `indy` | 3 x 16 x 14 in | SGI Indy guide 1994, archive.org; whole inches only |
| SGI 20-inch monitor | 18.5 x 18.5 x 19.7 in | same guide |
| SGI 17-inch monitor | 16.1 x 15.7 x 17.7 in | same guide |

B160L photos: Wikimedia Commons has the series `HP-HP9000-B180-Workstation NN.jpg`
(CC BY-SA 3.0): the same case with its HP monitor, keyboard and mouse. Best views: 02, 38
and 44 (desk set), 04 (grille and badge), 75 (case), 74 (rear), 54 and 61 (tower).
Only the badge text differs from a B160L. More in `~/scene-v2-reference/hp-visualize-b160l/`.

Indy photos on Wikimedia Commons: `SGI Indy CRT Keyboard Mouse.jpg` (desk set, CC BY-SA 3.0),
`SGI indy front.jpg`, `SGI indy back.jpg`, `Silicon Graphics Indy.jpg`, `IndyCam (1993).jpg`.
Macintosh photos there: `Apple Museum Prague Macintosh 128K 1984 1.jpg` (desk set, CC0) and
`Macintosh 128K - Badge direct (3655727515).jpg` (rear badge, CC BY 2.0). Commons answers 429
to quick downloads; fetch one file at a time.

## Shadows in a viewer

three.js measures `shadow.bias` as a share of the shadow camera's range. With the default range of 500 m a bias of
-0.0004 is 20 cm, so everything closer than that to its caster is lit: no contact shadows, and light inside closed cases.
Set the light's `shadow.camera.near` and `far` tight around the scene (1 to 7 m in our viewers).
