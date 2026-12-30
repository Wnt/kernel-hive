# Apple IIGS: what every detail follows

Photo folders: `E/` = `ebay-2026-12-22/apple-iigs/`, `O/` = `open-sources-2026-12-22/iigs/`. They are for local comparison only.
`V/` = `video-frames/iigs/`: frames of two teardown videos (R6l1fqIZBoY, 9byysOFoFFo), compared only on this computer.
"Fit" = camera poses solved from several photos with the published size of the computer as the ruler (width 284, depth 348, height 117 mm);
standard connector pitches were then used as a check (DE-9 jackscrews came out at 25.0 mm, DA-15 at 33.3 mm).
x is given as seen from the front (+ = right), z above the desk, y from the nose backwards.

## Computer A2S6000

| Item | Modelled | Source | Grade |
|---|---|---|---|
| Overall size | 284 W x 348 D x 117 H mm | `O/mitat-esite-1.jpg` (Apple data sheet, 1989, page 4) | MEASURED |
| Lid | front face 40.3 mm behind the nose, z 36 to 117, lower side edge climbs from z 35 to z 66 | E/237244553776 photos 02-05, 306926826329, fit | SCALED |
| Top grooves | 27, pitch 10.0, 2.3 wide, y 70 to 337; the middle 3 are blind, the 24 others are cut through y 96 to 310 | E/237244553776 photos 02, 03, 05 | SCALED |
| Side grooves | 4 a side, pitch 10.4, highest at z 105.5, y 69 to 338 | E/237244553776 photo 03, 306926826329 | SCALED |
| Lid latches | 2 levers at the rear corners, 26 high, with a square window beside each in the lid | E/237244553776 photo 05 | SCALED |
| Nose, side ridge, side grooves | nose edge z 28, parting groove z 20.6 to 23.7, ridge along each side | E/237244553776 photos 02-05 | SCALED |
| Badge on the lid | rainbow apple 13.8 wide and "Apple IIGS", capitals 8.0 high, baseline z 51.7, word from x -100.4 to -66 | E/237244553776 photos 02 and 03 rectified to the plane of the lid; outline drawn by hand over them | SCALED |
| Power lamp | dark upright bar 2.3 x 13 on the nose, right. Dark when off; `lamp_power` below | E/237244553776 photos 02, 03; 306926826329 photo 01 | SCALED |
| Slot covers | 7 plastic covers: 2 of 50 mm, 4 of 58 mm, 1 short and wide (17 x 35); 21.0 pitch; 3 proud | E/237244553776 photo 05 | SCALED, thickness ESTIMATE |
| Knock-out hole | 6 mm, x 4.7, z 91 | E/237244553776 photo 05 | SCALED |
| Slits under the hood | six, 15.5 wide, above the tall covers | E/237244553776 photo 05 | SCALED |
| Ribs and lips of the rear | hood, floor lip with a gap at the lock, 3 ribs at x 80, -7.6, -90 | E/237244553776 photo 05 | SCALED |
| Headphone jack | 3.5 mm, x 124, z 23 | E/237244553776 photo 05 | SCALED |
| Modem and printer ports | mini-DIN-8 female at x 108.5 and 91.4 | E/237244553776 photo 05 | SCALED, pins from the photo |
| Joystick port | DE-9 female, x 61.3 | same | SCALED |
| Disk drive port | DB-19 female, 10 over 9, x 18.5, jackscrews 38.9 apart | same | SCALED |
| RGB port | DA-15 female, x -31 | same | SCALED |
| Composite video | phono socket, x -59.8: thin steel ring, cream insulator, dark hole | same, `V/ports/takapaneeli-vasen-puoli` | SCALED |
| Apple Desktop Bus port | mini-DIN-4 female, x -74.6 | same | SCALED |
| Mains inlet | IEC C14, x -67, z 61.7, opening 25 x 17.7, three thin upright blades, earth on top | same, `V/ports/takapaneeli-vasen-puoli`, `V/internals/virtalahde-paaty` | SCALED |
| Mains switch | black rocker 13.4 x 19, x -101.8, white I and O; moulded I above, O below | same | SCALED |
| Rainbow apples | six deep colours in a sunk outline, dark above and light below | E/237244553776 photos 02, 03 (photo 11 is overexposed) | from photo |
| D-sub sockets | grey insulator, each contact a dark hole in a paler ring | E/237244553776 photos 05, 16 | from photo |
| Moulded pictograms | headphones, telephone, printer, joystick, disk, colour monitor, monitor, bus, chain of three links, mains wave | same, `V/ports/takapaneeli-vasen-puoli`, drawn by hand | SCALED |
| Lock opening | 21 x 5 mm at the floor below the chain | same | SCALED |
| Underside | 4 rubber feet, 115 round-ended vents 5.2 x 13 on an 8 mm grid, 11 small rectangular holes and one round one, label 128.5 x 67, two screws, three clips | E/237244553776 photo 06, `V/case/pohja-suoraan-kilpi` | SCALED |
| Label underneath | text as photographed, no serial number and no barcode data | E/237244553776 photo 06 | SCALED |
| Inside of the lid | 2.5 mm wall with a sheet-metal shield against its top, front part plain, rear part with rows of round-ended slots, clips along both sides. The cover comes off first, tabs pressed at both rear corners | `V/internals/kansi-irti-ylhaalta` (both videos), `V/pcb/emolevy-pohjassa`; `O/piirros-huolto-ylakansi.jpg` (service manual) | shield and slots from frames; number and size of slots and clips ESTIMATE |

## Inside

The parts that come apart are the computer's only. Board: ROM 01, 607-0173-A (1986). E/237244553776 photo 08 shows that number on the board,
the ROM 342-0077-B, and the memory expansion slot at the right front; it is the machine the closed model follows, so ROM 3 was not used.
Two photos were joined: the bare board of `V/pcb/emolevy-irti` gives the places, photos 07 and 08 of E/237244553776 give the markings and
what only this revision has. Nine numbers were fitted to 98 readings of parts of known size (rms 0.3 mm). The headphone jack was left out of the fit
and landed 0.1 mm from its opening. Order of the steps: service manual, "Take-Apart"; the slot clips and covers come off before the board
only because the board can then be lifted without touching them. `O/muu-sisalta-3` and `O/muu-sisalta-korttipaikat-1` show a ROM 3 computer: only its
case, shield and supply were used (supply 699-0126).

| Item | Modelled | Source | Grade |
|---|---|---|---|
| Main board | outline, holes, chips with their markings, seven slots, headers, silkscreen | `V/pcb/emolevy-irti`, E/237244553776 photos 07, 08 | SCALED |
| Tracks | direction and density of the bundles; each single track is invented | same | ESTIMATE |
| Solder side | pads stand under the real pins; tracks are invented | no photo found | ESTIMATE |
| Memory expansion slot | middle at x 120.9: the feet of its two long sides were read, at 125 in photo 07 and 116.4 on the bare board; its top leans 3 mm outwards in both | E/237244553776 photo 07, `V/pcb/emolevy-irti` | SCALED, 0.7 mm |
| Names on the board | places read from the squared photo on a millimetre grid; stamps S8644 and 8648 | same | SCALED |
| Heights of parts, bodies of the rear connectors inside the case | usual sizes of the packages; one capacitor under a catch of the nose is 9 mm instead of 11 so that the board can tilt out | - | ESTIMATE |
| Steel strip over the rear connectors | bent sheet from the keyboard port to the headphone jack, round cut at the fan header, slot, raised letters | `V/pcb/emolevy-irti`, E/237244553776 photo 07 | SCALED; height and bends ESTIMATE |
| Clock battery | Tadiran cell in a black holder | `V/pcb/emolevy-irti` | SCALED |
| Memory expansion card | 670-0025-A, 32 chips of 256 kilobits, sloping corner, contacts | E/237244553776 photo 09 | SCALED; solder side ESTIMATE |
| Power supply box | holes, round grille, bushing, tabs, caution label; notch at the front with the tab of the nose in it | E/237244553776 photos 07, 08; `V/internals/virtalahde-*`; `O/muu-sisalta-3`; service manual, figure 2 | SCALED |
| Front of the supply | black apple and maker's name on the metal, white label MODEL NO.699-0126 | `O/muu-sisalta-3`, `O/muu-sisalta-korttipaikat-1` | SCALED; typeface is a stand-in, the bars are invented, the serial number is left out |
| Rating label of the supply | place and size; the small print could not be read and is drawn as grey lines; no photo of the underside was found | `V/internals/virtalahde-*` | ESTIMATE |
| Split of the supply into tray and cover | cover is the perforated top | `V/internals/virtalahde-*` | ESTIMATE |
| Power supply board | Astec board, parts and print | `V/internals/virtalahde-piirilevy` | SCALED; heights ESTIMATE. The red capacitor at the rear stands 4.5 mm further forward than in the photo, to clear the mains inlet |
| Power lead | seven loose wires in their colours, rising in an arc | E/237244553776 photo 08, `O/muu-sisalta-3` | colours SCALED, route ESTIMATE |
| Speaker | 57 mm, magnet upwards, front left; stands 1 mm further left than in the photo, its basket is a little flatter, to clear the edge of the board | `V/internals/tyhja-pohja-ylhaalta` | SCALED |
| Inner shield | floor, left wall with 14 springs on broad feet, right wall, rear wall with its openings, rimmed slits and round hole | `V/internals/tyhja-pohja-ylhaalta`, `sisasivu-ja-salvat`, E/237244553776 photos 07, 08; `O/muu-sisalta-3` | SCALED; thickness and height of the walls, height of the port openings ESTIMATE |
| Slot cover clips | bent spring clip over the middle of each cover, on a round pressing; the short cover has its clip lower | `O/muu-sisalta-3`, E/237244553776 photo 07 | SCALED; depth ESTIMATE |
| Posts and hooks of the base | two tall split posts under the supply, hooks through the board | `V/internals/tyhja-pohja-ylhaalta`, E/237244553776 photo 07 | number and height ESTIMATE |
| Hollow of the nose | the open file cuts it out of the solid nose of the closed model, 2.7 mm wall | catches and gap in `O/muu-sisalta-3` | wall ESTIMATE |

## AppleColor RGB monitor A2M6014

| Item | Modelled | Source | Grade |
|---|---|---|---|
| Size | 310 W x 257 H x 373 D mm | Fit of E/860216359416 and E/840236708853, scaled so that the DA-15 jackscrews are 33.3 apart; agrees with `O/muu-kokoonpano-edesta-2.jpg`, where the monitor stands on the 284 mm wide computer | SCALED, within 2 % |
| (rejected) | 13.5 x 11 x 16 in, given in monitor databases for this model | those are the sizes of the 13-inch AppleColor High-Resolution RGB monitor; both photo sets contradict them | - |
| Front frame | bezel opening 249 x 188 sloping to a 227 x 166 tube window | E/840236708853 photos 01, 03; 860216359416 photo 01 | SCALED |
| Picture tube | spherical glass, radius 500 mm (12-inch tube), curved sideways and top to bottom; the mask follows it; lit raster 220 x 157 (840236708853 photo 01) | 860216359416 photos 01, 06: the lower edge and the reflections bend | radius ESTIMATE |
| Picture | 218 x 155 mm: fills all but a narrow dark border | 840236708853 photo 01 (lit) | SCALED |
| Badge | rainbow apple 10 mm at the lower left | same | SCALED |
| Lamp | slanted vivid green bar 2.2 x 11.5 in a hairline gap, lower right | 860216359416 photo 02 |
| Vent row below the bulge | 18 slim slots on the sloping underside; their number is counted from two part views | 840236708853 photo 07, 860216359416 photo 10 | SCALED |
| Feet | tall front foot, two low rear feet: the monitor leans back 1.1 degrees | 860216359416 photo 10 | angle ESTIMATE | SCALED |
| Top grooves | 27, pitch 10.0; the middle 23 are cut through | 860216359416 photos 06, 08, 09 | SCALED |
| Side grooves | 20 a side, pitch 10 | 840236708853 photos 04, 09 | SCALED |
| Power button, brightness and contrast wheels | right side, second, fifth and seventh land, each with its pictogram; the land slopes inwards as a shallow dish at both ends of each | 840236708853 photo 04, 860216359416 photo 05 | SCALED |
| Rear | DA-15 female, 3 knobs in a recess, fixed mains lead in a rounded plate, lock slot, vent row, label | 840236708853 photos 05-07, 860216359416 photo 10 | SCALED |
| Label | text as photographed, no serial number, no date; lies in a recess with a visible edge, clear of the vent arc | 860216359416 photo 11, 840236708853 photo 06 | SCALED |
| Video lead | mid grey, darker than the cases, DA-15 male at both ends, long thumbscrews, 4 ribs over a framed apple | 840236708853 photos 05, 08 | SCALED |
| Mains lead | fixed, grey, moulded plug with two blades and an earth pin | 840236708853 photo 04 | SCALED |

## Apple Keyboard A9M0330 and mouse A9M0331

| Item | Modelled | Source | Grade |
|---|---|---|---|
| Key pitch | 19.05 mm | standard pitch, the ruler for the rest | MEASURED |
| Key layout | 80 keys and 5 blank plates, US | E/237244553776 photo 11 | from photo |
| Key caps | flat skirt 18.1 mm, raised block 14.4 to 12.4 mm, tops 3.4 mm above the rim | photo 11; heights from the fit below | SCALED |
| Case | 380 W x 124 D mm | same | SCALED |
| Side profile | front 23, rear 33 mm; bowed, 2 mm hollow half way; seam 7 mm below the rim | camera fitted to 28 points of `V/keyboard/a9m0330-takaa-paadysta-poydalla` with the key pitch as ruler, about 1 mm uncertain; `a9m0330-paaty-ja-adb-3` | SCALED |
| Ledge behind the keys | one body with the raised sole, 22 mm high at its ends, its top 10 mm below the rim and level with the desk; power key stands 5 mm proud | same fit | SCALED |
| Rainbow apple, power key with a triangle | on the rear ledge | photo 11 | SCALED |
| Bus sockets | mini-DIN-4 at both ends of the ledge, in a flat-topped recess across the joint of the shells; dark collar, light grey insulator | photos 01, 11, 12; `V/keyboard/a9m0330-paaty-ja-adb-1`, `-3` | SCALED |
| Underside | raised block running out to nothing at the front, 4 pill-shaped pads, 3 screws, label | photo 12 | SCALED |
| Lead | coiled in 36 turns that run straight into the lead at both ends, mini-DIN-4 plugs with ribs and the bus pictogram | photos 11, 12 | SCALED |
| Mouse | 60 W x 98 D x 28 H mm, one button 37 x 28, sunk apple | E/237244553776 photos 01, 13; 900172817902 (ruler in the picture) | SCALED; height and side profile ESTIMATE, PENDING: request 95 (the frames in `V/mouse/` show the later G5431 or a mouse of unknown type, no sizes taken) |
| Mouse underside | fluted ball ring, two worn pads, 4 screws, label 36.6 x 14.2 | 237244553776 photo 14, 900172817902 photo 06 | SCALED |

## Apple 3.5 Drive A9M0106

| Item | Modelled | Source | Grade |
|---|---|---|---|
| Size | 120.7 W x 209.6 D x 54 H mm | Computer History Museum, catalogue entry X2415.2002F (2 1/8 x 4 3/4 x 8 1/4 in) | MEASURED |
| Top grooves | 10, pitch 9.6 | E/237244553776 photos 01, 15 | SCALED |
| Front | disk slot, tab with a 1 at the left, eject key with its hole at the right, rainbow apple | same | SCALED |
| Rear | from the desk upwards: DB-19 female for a second drive in a recess, framed disk pictogram, seam between the shells; beside them lock loop with chain, cable outlet | 237244553776 photo 16 | SCALED |
| Underside | 10 grooves stopping at feet, screws and label, 4 feet, 4 screws, label strip 108 x 15 along the front edge | 237244553776 photo 16 | SCALED |
| Plug | DB-19 male, long thumbscrews, 4 ribs over a framed disk | 237244553776 photo 16 | SCALED |

## Leads on the desk

| Item | Modelled | Source | Grade |
|---|---|---|---|
| Which lead goes where | video DA-15 to RGB port; keyboard to the bus port; mouse to the right end of the keyboard; drive to the disk port | connectors above; `O/muu-kokoonpano-edesta-2.jpg` | from photo |
| Paths on the desk | free | - | ESTIMATE |
| Computer mains lead | black, IEC C13 plug and moulded US plug | no photo with the lead in place | ESTIMATE, PENDING: request 97 |

## Photo for the page

`spec.json` names no `photo`: the gallery `spa/public/posters/apple2gs/` holds only the desktop picture, none of the machine.
An openly licensed one exists: https://computers.popcorn.cx/apple/apple-ii/iigs/ , computer with this monitor, photo by popcorn.cx,
CC BY-SA 2.5 AU (local copy `O/muu-kokoonpano-edesta-2.jpg`). It can be named here once it has been added to the gallery with that credit.

## Lamps and parts that open

Names and movements follow docs/lab/HQ-LIVE-PARTS.md; `controls` is in `model.py`.

| Item | Modelled | Source | Grade |
|---|---|---|---|
| `lamp_power` | the dark bar on the nose lights green while the computer has power | place: Power lamp row above; a green lamp behind a clear window of the front panel: Apple IIGS text on manualsonline.com (iigs, page 58) | place SCALED, colour from text, shade ESTIMATE |
| `lamp_monitor` | the slanted bar at the lower right; dark olive when off, bright green when on. Until 26 December 2026 it was drawn lit | lit E/840236708853 photo 02, dark E/860216359416 photos 02, 03 | seen |
| 3.5 Drive | no lamp and no flap: the slot is simply open, the metalwork of the drive shows in it. Now a dark well 34 mm deep | `O/muu-kokoonpano-edesta-2.jpg`, E/237244553776 photos 01, 15 | seen; depth ESTIMATE |
| `button_eject` | the key at the right of the slot, with its paper-clip hole, goes in 1.4 mm; it moves no part, the machine puts the diskette out | same photos | key seen, travel ESTIMATE |

The keyboard has no lamps: caps lock locks down (E/237244553776 photo 11).
