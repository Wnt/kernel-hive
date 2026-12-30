# The 3D museum (`/`)

One building, **the arc**: a white shell of an entrance hall with a red carpet
that splits into eight tunnels, and behind each a rounded room for one era. Key
machines stand on pedestals in the hall, everything else in its era's room.

`concepts/kaari.py` draws it. All light is computed once by Cycles and stored: in
a lightmap for large surfaces, in the vertices for furniture. The page multiplies
colour by light, so it runs on weak graphics hardware too. `spa/src/museum/` is
the page: `hall/` draws and walks, the rest is React around it.

## Machines

- **Exact models** come from their own project as a folder with `manifest.json`.
  It says which stations each model stands for (`stations`) and what else belongs
  to the machine (`with`: another model, its place, and whether the station's
  picture runs on *its* screen). The page lights them with a picture of the baked
  hall taken from where they stand. The station's picture goes on the model's own
  `screen` surface, which is as curved as the glass was.
  In a `with`, `extra` leaves a model out of the entrance hall and `alone` keeps it for there only.
- **In the entrance hall** every machine stands on the same white table. A tower as high as that stands on the
  carpet beside it (`BY_TABLE` in `concepts/kaari.py`), and `cut_leads.py`, run on the folder of the models, makes
  the ones on the table over so that their leads go into its top and the tower's into the floor.
- **Old exhibits**, for stations without an exact model yet, are packed in three
  files: `exhibits.bin`, `exhibits-index.json`, `atlas.png`. Nothing makes them
  any more; they are in the media archive under `hall/exhibits/`.

A station gets its place at the next bake. Until then the museum lists it under
"Elsewhere in the gallery", and one hidden or removed since the bake is not shown.

## Making a release

```sh
# in out/: the three files of the old exhibits. For each part, aula and room0 to room7:
blender -b --python blender/halls/cook.py -- kaari aula out --size 4096 --samples 96 \
    --gpu METAL --hq models/
python3 blender/halls/assemble.py out site --hq models/
scripts/dev/publish-hall.py pack site     # build/hall/<version>/ and release.json
cd spa && npm run dev                     # / serves it from build/hall/
scripts/dev/hall-preview.sh trial         # the museum alone, to open anywhere or send
scripts/dev/publish-hall.py push          # to the server and the media archive
```

Commit `release.json` and `floor.json` with the change, and push the release before the SPA is
deployed: the deploy refuses a bundle whose release is not on the server. A new
or better exact model needs no bake, only `assemble.py` and the steps after it;
the shadow under it waits for the next one. Without a release, or without its
files, the page sends the visitor to `/grid`.

Between bakes one command does all of this for the models:

```sh
scripts/dev/hall-models.py models/             # what is new, what waits, what is broken
scripts/dev/hall-models.py models/ --publish   # release, main, deploy; keeps the last hall
```

`cook.py` needs a Blender with OpenImageDenoise: the blender.org build has it, the
Ubuntu package does not. `sketch.py` draws quick stills of a part instead of
baking it.

## Changing the building

`concepts/kaari.py` has `aula(kit, helper)` and `room(kit, helper, era)`. Frame:
metres, y up, the visitor walks towards -z. `kit.py` has the pieces, `helper`
stands the machines (`helper.keys(era)`, `helper.machine(...)`). Each returns its
signs, sky, sun and exposure, and how to move in it:

- `place`: where the room stands in the building, and its turn;
- `walk.outline`, `walk.obstacles` (circles that include the visitor's own width)
  and `walk.door`: where one may go;
- `walk.stops`: for each machine, where one stands and what one looks at.

The circles are only for the kit. Where a visitor really walks comes from the
shapes themselves: `floor.mjs` draws every model and wall of a release on the
floor and writes `spa/src/museum/hall/floor.json`, how far each spot is from the
nearest thing. `pack` runs it. It lists the ways between machines and those too
narrow for a person, and `MAP=<folder>` draws them. `floor.test.ts` walks
through every one.

`check.mjs` takes the whole tour in a browser, times it and photographs every stop,
on `/` of the dev server or on the page `hall-preview.sh` makes.

## What the page adds

The cards beside the machines and the boards at the rooms' entrances are printed in
the browser from the registry's texts (`spa/src/museum/hall/paper.ts`), so a new text
needs no bake. A baked card's last two triangles are its printed face. The boards
stand beside each tunnel's mouth (`hall/board.ts`), reckoned from the room's `door`.
One always walks, as in a first-person game; `input.ts` has the keys. Nothing is
explained over the picture: a line round a thing says that a click or a tap opens it,
and the floor plan shows only while one moves.

## Smaller files for phones

`assemble.py` also writes `phone/`: the baked light, and the near and open models whose pictures are larger
than a phone keeps (`phone_model.py`; `tour.json` lists them under `phone`). Safari opens a picture whole
before it makes it smaller, and one of 4096 x 4096 takes 64 MB of the graphics memory an iPhone has little of.

## Machines that come apart

`assemble.py` copies `<unit>.open.glb` for every machine whose `blender/hq/machines/<id>/spec.json`
has `open` (docs/lab/HQ-MODELS.md, "The shared form") and lists its units in `tour.json`, those of the
terminals and printers that stand with a machine too.
Only the cards of those machines get "Take it apart" buttons, one for each unit; the file is
fetched when one is pressed.
`hall/kit.ts` plays the steps, `hall/bench.ts` circles the camera round the table and makes
room for the parts, `TakeApart.tsx` names the part one taps, with a line to it. The machine
comes apart in one go, and the hall fits the picture to the parts itself.

The office printer (`hpm477`) is used on the model itself. `hall/printerParts.ts`
names the nodes of `m477.open.glb` that move and the places one takes hold of,
`hall/printer.ts` moves them as the printer's own state says, and what a place does
comes from the station page's drawing (`ui/device/hpm477/m477.json`), so both pages
offer the same. A print from any other machine one sits at brings a second printer
beside it (`usePrinters.ts`, `hall/printers.ts`) with the visitor's own sheets
and the copies made at it since; it shows the one printer there is, and goes when one
walks away or presses its sign.

Other papers use the same two classes. A group scaled to 0.001 at the place and turn where a
pile lies gets a `LooseSheets` with one pile, `lay({ pile: leaves })` puts it there, and
nothing is worked out until it moves. To read: `bundle.show(leaves, loose.places())`
and `loose.hide(keys)`; to put down: `loose.comeBack(bundle.places())`, then `bundle.show([])`.
Each picture needs `bundle.update(dt)`, `loose.update(dt)` and `bundle.hold(camera)`.
`printerInput.ts` shows the pointer's part: `grab`, `drag` and `letGo` with `hall.rayAt(point)`.

Paper guides lie beside the machines that greet one with only a prompt, or with a desktop
unlike today's, and beside no others. The words are in `spa/src/museum/manuals/<station>.json`;
[`PAPER-GUIDES.md`](../../docs/lab/PAPER-GUIDES.md) says how to write, try and review them.
`hall/manualPage.ts` draws a page with letters as large as it has room for, and
`hall/manuals.ts` lays the sheets on the desk and hands them to the visitor. Try a
guide again when the station's golden changes.
`node blender/halls/manual-spots.mjs <site>` finds each guide a flat place clear of the machine,
its card and its leads, and writes `spa/src/museum/manualSpots.json`: run it after adding
a guide, or when a model or a table changes shape (`check` after the site tells whether that is due). A guide on the hall's own table is as bright as the baked
light there (`hall/tableLight.ts`); one on a machine's own desk has the machine's light.
`manual-check.mjs` photographs them in a browser and reads one.

`node --experimental-transform-types blender/halls/tubes.mjs <site>` measures how much of each picture
tube's glass one sees in its bezel, and writes `spa/src/museum/tubes.json`: the page draws a tube's glass as
one curved surface with the picture that large on it (`hall/tube.ts`). Run it again when a model with a
tube is new or changes shape; `check` says whether the file is up to date.

Its paper bends and falls: `hall/cloth.ts` is one sheet as a grid of points,
`hall/sheet.ts` draws it, `hall/loose.ts` has piles that lie somewhere and are drawn from,
`hall/bundle.ts` the papers one holds and leafs through. A drag takes a sheet out of the
bin and drops it on the table; a tap takes the whole pile in hand. Dropped over the glass
or the feeder it goes to the scanner. Two pens lie beside the pile (`hall/pens.ts`), and over the paper a red point of
a few pixels shows where the one in hand will touch it: one writes with
them on the sheet in hand, and what is written stays on it as strokes (`hall/ink.ts`), which the
printer draws on its own picture of the page ([hpm477.md](../../docs/guests/hpm477.md)).
A printout can be taken along through the museum, the machines' own as well as the office printer's: `pocket.ts`
holds what the visitor carries, `Carried.tsx` shows it at the edge of the picture, and drawn from there onto the
office printer it goes to the scanner. It stays the visitor's until they choose "Leave it behind", which can be
undone: neither a scan nor another room takes it, and `keptPocket.ts` keeps the paper and the writing in the
browser (IndexedDB, 30 days), also what is written on sheets on the table, for when the page is loaded anew.
`printer-check.mjs` tries all of it in a browser against a made-up printer.
