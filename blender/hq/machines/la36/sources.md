# DEC LA36 DECwriter II: where the measures come from

Model: LA36-CE (120 V, 60 Hz) with numeric pad, paper-out detector, the later panel of eight control keys and the print window
of the LAXX-LN kit, as the machine in `c5.jpg`. Reference files are private and lie in `pc/tyo/la36/web/` (addresses, authors and
licences in its `LAHTEET.md`). Page numbers are pages of the PDF file.

- **MEASURED**: a figure printed by DEC. **SCALED**: read from a photo or drawing. **ESTIMATE**: ours.
- **SOLVE** means one least-squares solution of four photographs together (`gunkies-decwriter2.jpg`, `c0.jpg`, `c5.jpg`, `va3.jpg`):
  camera, focal length and about 40 points, held to DEC's width, depth and height and to the 19.05 mm key pitch. Most points fall
  within 4 px of all photos. The worst: the inner edge of the left column's top (28 px in `c0.jpg`), the slope break (10 px in gunkies,
  17 px in `va3.jpg`), the cowl's right foot (17 px in `va3.jpg`) and the bay's rear left corner (15 px in `c0.jpg`).
  It carries roughly 5 mm of doubt in height below the housing.

| Item | Modelled | Source | |
|---|---|---|---|
| Height to the top of the cowl | 851 mm (33.5 in) | um.pdf p13; mm1.pdf p18 Fig. 1-1 (drawing prints 852) | MEASURED |
| Width, depth of the housing | 698.5 x 610 mm (27.5 x 24.0 in) | um.pdf p13; mm1.pdf p18 | MEASURED |
| Width over the columns | 635 mm (25.0 in) | mm1.pdf p18 | MEASURED |
| Levelling feet, not casters | four, 36 mm across | mm1.pdf p18 and p322; wheels are only an accessory kit there | shape SCALED |
| Housing: lower edge 687, lip 726, deck 780.5 with 8.5 mm of crown | mm above the floor | SOLVE. Fig. 1-1 draws the housing about 30 mm higher and the cowl lower; the photos agree with each other, so they were followed | SCALED |
| Break of the slope, 170-220 mm behind the front | | SOLVE | SCALED |
| Keyboard bay: floor rises 0.2329, walls lean out, 15 mm deep at the rear, nothing at the front | | SOLVE; va3.jpg | SCALED |
| Cover 619 x 274 mm, corner radius 11, ending at the cowl between the hinges | | va3.jpg | SCALED |
| Cowl: end blocks 42 mm wide, beam 847, left step 834 | | va3.jpg, gunkies, c5.jpg | SCALED |
| Underside of the cover, wall thickness, slot for the knob's shaft | 2.5-3.5 mm | mm75.pdf p40 shows it open, without measures | ESTIMATE |
| Print window: bent sheet, three ribs, cheeks, clips | | va3.jpg, c5.jpg, um.pdf p62 | SCALED; thickness ESTIMATE; its cut edges and the bend show as bright lines in va3.jpg |
| Column scale on its foot, 132 columns | 2.54 mm a column | um.pdf p62 shows place and use | lettering ESTIMATE |
| Pan under the housing | 668-687 mm, 20 mm in from the front | SOLVE; mm1.pdf p18, p322 | SCALED |
| Columns: 25.4 mm thick, y 240-586; square leg tubes 25.4 mm | | SOLVE; mm1.pdf p18, p322 | SCALED |
| Vents: two blocks of 14 slots, high at the rear, both sides | 96 x 44 mm | left: c0.jpg; that the right side has them too: chm-uk-104998.jpg | SCALED, right side copied |
| Modesty panel, lower edge 311 mm | | c5.jpg and c0.jpg agree within 3 mm | SCALED |
| Fuse holders F1, F2 and their words | | gunkies, c0.jpg; um.pdf p131. The photos disagree by some 15 mm; the mean is used | SCALED |
| Rear door: hinged at the foot, channel edges, latches | | mm1.pdf p322; mm75.pdf p33; va1.jpg (open) | layout SCALED, sizes ESTIMATE |
| Rating plate on the rear door | model and mains only, "SERIAL NO." left blank | that there is a plate: va2.jpg | place and layout ESTIMATE; the hanging paper covers it |
| Cords leave through a plate in the cabinet's floor, left | | mm1.pdf p322; c5.jpg | place SCALED, run and grey connector ESTIMATE |
| Key panel 503 x 112 mm | | SOLVE | SCALED |
| Key pitch | 19.05 mm | the usual pitch, assumed; it fits DEC's width | ESTIMATE |
| Key rows, stagger, wide keys | | va3.jpg | SCALED |
| Key tops level with the room, front edge 5.8 mm over the floor of the bay | | gunkies: seven keys give 5.7-6.7; c5.jpg: four of the pad 4.5-5.1, the 0 key 2.6 | SCALED |
| Legends, main keys | REPEAT right of SHIFT (va3.jpg has LINE FEED there) | um.pdf p14; va3.jpg | SCALED |
| Numeric pad | 7 8 9 - / 4 5 6 , / 1 2 3 / 0 . ENTER | mm1.pdf p358; chm-uk-74725.jpg; place c5.jpg | SCALED |
| Control panel: POWER, MODE, BAUD RATE, eight keys, five lamps | | va3.jpg; um.pdf p14-16 | SCALED |
| Badge 112.7 x 13.1 mm | seven blocks from `vt100_art.digital`, "decwriter" drawn as double lines, "II" | va3.jpg, gunkies | place, size and black outline SCALED (EF1J IMG_3018: the word fills 0.45 to 0.86 of the plate), letters of "decwriter" ESTIMATE |
| Feed shaft and guide shaft | y 343, z 820 and 783 | va3.jpg with gunkies | SCALED |
| Tractors: left pins 54 mm from the side plate | | 2 1/8 in: mm1.pdf p225 | MEASURED |
| Tractor covers: square top with a notched outer shoulder, inner edge folded back, one screw, hammered yellow-chromated sheet; the slot shows the paper with dark holes | 38 x 69 mm and the fold | gunkies (both covers) | SCALED from the 12.7 mm pitch of the holes; exact hue ESTIMATE (warm lamp light and flash together) |
| Knob, 51 mm across, ribbed | | c0.jpg, gunkies | SCALED |
| Mechanism in plan: side plates, reels, print bar, carriage, belt, motors | 0.534 mm a pixel | mm75.pdf p45 Fig. 3-6 | SCALED |
| Mechanism in height, below the shafts | | no side view found | ESTIMATE |
| Paper 14 7/8 in wide, holes at half-inch pitch | 377.8 mm | fits the tractors as set in c0.jpg and c5.jpg | SCALED |
| Faint rules on the paper | every half inch | c0.jpg | SCALED |
| Stack on the floor, the end hanging behind | | no photo of a fed machine from behind | ESTIMATE |
| Dialogue on the paper | a short TOPS-20 start, written by us | none | OURS |
| Colours | cream white, black, dark grey-brown | c5.jpg, gunkies; va3.jpg has yellowed | ESTIMATE by eye |

Not modelled: the serial number. What lies inside is in the open unit only; see "Inside".

## Lamps and parts that open

Code: `la36_keys.controls`. All five are red lamps in a row under the eight control keys; the words are UG's (um.pdf p15-16).

| Name | What it is | Source | Kind |
|---|---|---|---|
| `lamp_std` | STD. CHARACTER SET; with no second character set fitted it is lit whenever the power is on, so it is this terminal's power lamp | um.pdf p16 | place SCALED (va3.jpg) |
| `lamp_alt` | ALT. CHARACTER SET, only with that option | um.pdf p16 | place SCALED |
| `lamp_paper` | PAPER OUT; printing stops while it is lit | um.pdf p16 | place SCALED |
| `lamp_select` | DEVICE SELECT, only with selective addressing | um.pdf p16 | place SCALED |
| `lamp_avail` | SELECT AVAIL.: the line is free, only with selective addressing | um.pdf p16; lit red in gunkies | place and colour SCALED; the same red for the other four ESTIMATE |

Nothing opens in the hall: the paper runs through the cover, between the window and the cowl, so the cover lifts only after the paper is torn off
(`panel_sheet`, then `panel_cover`, as in the open version). There is no other lid at the front.

## Inside

The openable unit `la36` (`la36_open*.py`, `boards.py`, `layout.py`, `inart.py`). Two sources carry it:

- **MM1**: LA36/LA35 DECwriter II Maintenance Manual Volume I, EK-1LA36-MM-001, June 1977 (archive.decromancer.ca, bitsavers mirror).
  Chapter 7 gives the order of removal, Appendix A the component layouts, Appendix B exploded views with part numbers. Pages are PDF pages.
- **EF1J**: photographs by Eric Furst of his LA36-DE, 90-132 V 60 Hz, assembled September 1977, <https://ef1j.org/wiki/index.php?n=Main.DecwriterII>.

Where the parts lie once they are out is free and follows no source: it keeps them clear of the table, the VT52 and the walls round the machine at ITS.
For the same reason the whole printer comes forward before its shafts are drawn out to the left, and then goes back.

The photographs were compared by eye only; every picture in the model is drawn. The option boards of EF1J's machine are left out.

| Item | Modelled | Source | |
|---|---|---|---|
| Order of the steps | paper, cover, housing, head, belt and motor, shafts and tractors, ribbon, deck and frame, keyboard, boards, supply | MM1 ch. 7, Fig. 7-1. The keyboard and the rear door can come off at any time after the housing | |
| Tilting the housing | 20 degrees, right side up | needed to pass the paper knob, which stays in MM1's photos | ESTIMATE |
| Mechanism in plan: side plates, belt line, ribbon drive at x -282, motor at x 299, stepper, speaker, openings of the pan | 0.717 mm a pixel | MM1 p227 Fig. 7-30 | SCALED |
| Bumper springs on screws between the two carriage shafts | washers 42 mm from the plates | MM1 p266 Fig. 8-18: 42.42 mm printed | MEASURED, height ESTIMATE |
| Shape of the side plates: flat top, large round corners, round stiffener outside | front edge leans 8 mm so that it clears our cover | MM1 p206, p217, p233 | SCALED, thickness ESTIMATE |
| Idler and drive gears, knob | white idler gear with 48 teeth; it leaves with the shafts, before the paper motor (p233) | MM1 p217-236 | SCALED, thickness ESTIMATE |
| Heights of belt, pulleys, motors, carriage shafts | belt round z 722, shafts at 742 | only oblique photos | ESTIMATE |
| Carriage motor 60 mm across, a square flange at each end, encoder box behind | | MM1 Fig. 7-18, 7-19, 7-30 | length SCALED, height ESTIMATE; its labels cannot be read and are blank |
| Print head (the closed model has the same): cast wedge with four screws, seven solenoids, four above three, a hole in each white end, light leads in one row along the front edge of the board | board 120 x 46 mm; the drawing gives about 125 x 58, the space before our key panel is smaller | MM1 p200 Fig. 7-4, p202 Fig. 7-6, p266 | layout by eye, colour of the board ESTIMATE |
| Ribbon chassis (the closed model has the same): one galvanised sheet, middle plate with front flange and two ears, folded channel along the rear, screwed to the rear edges of the side plates | channel 38 mm high, 12 mm deep | MM1 p221 Fig. 7-23, p226 Fig. 7-29, p332 Fig. 4 item 1 | outline SCALED, heights by eye |
| Carriage: black moulding (the closed model has the same), two bare shafts; bumpers, stiffeners and front rollers stay on the plates | | MM1 p206 Fig. 7-9, 7-10, p223 Fig. 7-26 | underside ESTIMATE |
| Flat cable of the print head: from under the board to a clamp on the pan, to the right, folded, under the motor, down the rear opening | 25 mm wide | MM1 p202, p217 Fig. 7-18, p227, p266 | route SCALED, width ESTIMATE |
| Upright paper guide before the slot in the pan | 45 mm high | MM1 p223 "bent-up flange", p318, p322 | height ESTIMATE |
| Mains cord, fixed to the machine, and data cable: they stay with the stand | | MM1 p322 | |
| Slot in the rim of the printer cover under the paper shaft | 16 mm, open unit only | our cover could not swing up past the shaft without it | ESTIMATE |
| Logic board M7728, 398 x 257 mm: chips, discs, electrolytics, connectors, crystal | every numbered chip in place; three empty positions left empty | MM1 p286 (layout), p287 (parts list); EF1J IMG_3975 | SCALED within about 1 mm |
| Its small resistors | rows read by pitch, some may be one place off | MM1 p286 | SCALED; colour bands ESTIMATE |
| Prints on chips | type numbers of the parts list; ROM and UART marks as read | MM1 p287; EF1J IMG_3975, 3977, 3978 | makers' names and date codes left out |
| Tracks on both boards | direction and density as in the photos, single tracks not followed | EF1J | ESTIMATE |
| Power board 54-10805 with heat sink: 12 TO-3 cans, bridge, 10 flat transistors, four 10 W resistors, fuses, connectors | follows drawing 5410805 revision H; the photographed board is a later layout (more fuses, a yellow capacitor), so those differences are meant | MM1 p293 (layout), p294 (parts list); EF1J | SCALED; flange depth 30 mm ESTIMATE |
| HAZARD label | words as read | EF1J | |
| Place in the cabinet: power board on the front wall, capacitors left from behind, transformer and fan right | | MM1 p322; EF1J | SCALED, a few cm of doubt in depth |
| Capacitors | four under a bent cover; 33 000, 37 000 and two of 14 000 microfarads; the cover leaves room behind it for the flat cable | MM1 App. B; EF1J | number and values MEASURED, diameters and exact place ESTIMATE |
| Transformer 16-12522 with oval capacitor, mains filter box | print as read | EF1J; MM1 App. B | SCALED |
| Fan on the side wall behind the vents, 114 mm | five metal blades | EF1J | SCALED, number of blades ESTIMATE |
| Key panel's underside: contacts and board; control panel board | | MM1 p338-346 name the parts | ESTIMATE |
| Rear door as a tray, board on 9 mm posts | | EF1J IMG_3975 | depth ESTIMATE |
| Loose leads | colours of the main ones | EF1J | runs ESTIMATE, small harnesses left out |
| Colours: yellow-chromated heat sink, blue flat-cable connectors, natural nylon plugs | | EF1J | by eye |

Not true to life: the ribbon comes out in step 7, after the tractor shafts, though anyone changes it first. It is soft cloth that a hand slips off
its rollers from under the shafts; moved as one stiff part it can only leave when the shafts are gone.
The manual opens the rear door before the print head comes off, to unplug its cable at J6 (p200). Here the head is set aside on its cable, as in
paragraph 7.12.1 (p221).

## Reference views

| View | Photo |
|---|---|
| ref_gunkies | pc/tyo/la36/web/gunkies-decwriter2.jpg (wide-angle: the photo is barrel-shaped, the view is not) |
| ref_natick | pc/tyo/la36/web/c5.jpg |
| ref_nara | pc/tyo/la36/web/c0.jpg (earlier control panel, no window) |
| ref_vcm | pc/tyo/la36/web/va3.jpg |
