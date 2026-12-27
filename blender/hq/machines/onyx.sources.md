# Silicon Graphics Onyx, rack: sources

Photos are `muut/onyx/...` in the shared reference folder unless another folder is given; `tyo/onyx/ref/...` lists its addresses in ADDRESSES.txt.
Guide = Silicon Graphics, "POWER Onyx and Onyx Rack Owner's Guide" (POnyx_Rack_OG), read on tech-pubs.net.
MEASURED = a figure given by the maker or a standard. SCALED = read from a photo or drawing whose scale was solved. ESTIMATE = neither.

## The machine shown

- The original Onyx (1993) in the rack, not the Onyx2. The rack photos all show one real rack, labelled ONYX 10000.
- **The model is that one rack**: an Onyx 10000 with R10000 processors and InfiniteReality graphics. Its page (`tyo/onyx/ref/page-gisparks.html`) calls it so, and `rack-rcc2io2.jpg` shows the InfiniteReality panel.
- Years: Onyx introduced 1993 (`tyo/onyx/ref/wiki-onyx.html`). This version: "Onyx InfiniteReality", also with R10000 processors, priced and "shipping this quarter" in a news article of 4 February 1996
  (nextgov.com/digital-government/1996/02/sgi-revs-processors-system-software/238771), so 1996.
- Configuration, as photographed: card cage 1 behind its closed cover; card cage 2 with the I/O panel of the photographed rack (Sirius Video, three more serial boards, SCSI, one extra I/O board on EBus 09);
  card cage 3 empty behind a blank cover; two SCSI boxes; power box with two offline switchers; single-phase 208-230 V inlet. Cages, boxes and supply are empty shells.
- Sold with it (guide, ch. 1 and 3): a 21 inch 1600 x 1200 colour monitor (488 x 474 x 534 mm, 33 kg) on a 13W3 cable, a 101-key keyboard and a mouse. They are units of their own, placed by `with` in onyx.json: `mon_sgi21` (Hitachi CM2198MSG),
  `set_onyx` (granite Onyx keyboard and mouse, all signal leads) and `table_onyx`, a plain table of our own. No document or photo shows them on or against the rack, so they stand beside it, to its right. The monitor's screen is dark: this machine has no station,
  so there is no `screen`. The video lead goes to the 13W3 socket Chan 0, the keyboard lead to the keyboard socket of the main I/O panel; both run along the floor and in under the rear door, inside the rack's own depth. Views named `sarja...` and `plugi_...` show them.

## Sources by item

| Item | What is modelled | Source | Grade |
|---|---|---|---|
| Width, height, depth | 690 x 1580 x 1220 mm | Guide (69 x 158 x 122 cm); a rack in the Science Museum Group is given as 699 x 1575 x 1270 mm | MEASURED |
| Weight (page text) | 254 to 363 kg | Guide | MEASURED |
| Upper front door | z 945-1575, 140 deep, corner radius 24 | `rack-ronyx.jpg`, camera solved on SGI's size, residuals up to 5.5 px | SCALED |
| Lower front door | z 25-797 | same | SCALED |
| Louvres | 3 + 6 openings above, 15 below, pitch 33.5, opening 16-16.5 mm, round both corners | `rack-ronyx.jpg`, counted; `rack-rols.jpg` for the inside | SCALED |
| Slats behind the bars | climb 16.5 mm over 33 mm inwards | width of the light strips in `rack-ronyx.jpg`, same camera | SCALED, about 3 mm either way; depth ESTIMATE |
| Dark sheet behind the 3 top openings and the first of the lower group | plain black sheet inside the upper door | those four openings are wholly dark in `rack-ronyx.jpg` although bright sheet lies in line; no photo shows what covers them | ESTIMATE |
| Windows behind the louvres | three in front, one in each side | `rack-ronyx.jpg` | SCALED |
| Door handles | pockets in the right side, z 1206-1351 and 595-739 | `rack-ronyx.jpg`, guide fig. 2-1 (`piirros-rack-2-1.gif`); depth of 22 mm | SCALED, depth ESTIMATE |
| Purple band | 684 x 132 mm, z 798-930, 33 mm behind the doors | `rack-ronyx.jpg` | SCALED |
| Band artwork | drawn by hand over the rectified photo: network, dome, clefts, beams, stone; the grain of the rock is random | `rack-ronyx.jpg` | SCALED |
| ONYX lettering | traced outlines, placed as on the rack | `tyo/onyx/ref/techpubs-Onyx_CB_HK.jpg` (deskside, the same lettering) and `rack-ronyx.jpg` | SCALED |
| 10000 | figures drawn, places and size from the photo | `rack-ronyx.jpg` | SCALED, letter shape ESTIMATE |
| Display window | 151 x 97 mm, frame sloping 10 mm in at the left, dark unlit display | `rack-ronyx.jpg`; 128 characters: guide | SCALED, depth ESTIMATE |
| System controller | box 598 x 121 mm behind the band, chromated back, black front; it swings with the door or on its own | back: `rack-rols.jpg`, where it hangs in the open door; front: guide fig. 2-3 and 2-14 (`piirros-rack-2-3.gif`, `piirros-rack-2-14.gif`), where it stands in the rack on hinges of its own. Its grey cable is left out | back SCALED, front see below |
| Cube logo | 49 mm high, x -272, z 1338 | shape: `tyo/onyx/ref/techpubs-Onyx_CB_HK.jpg`; place: `rack-ronyx.jpg` | SCALED |
| SiliconGraphics, Computer Systems | traced outlines, 128 and 80 mm wide | same two photos | SCALED |
| Badge | purple, 70.5 x 15.5 mm, cube and "InfiniteReality" | place, size, colours `rack-ronyx.jpg`. The word is only 35 x 8 px there: read from its length, the descender at its right end and the source page. No clear photo of such a badge was found | place SCALED, wording inferred, letter shapes ESTIMATE |
| Door plastic, frame paint | near black, fine leather-like grain; small glints | `rack-ronyx.jpg`, `rack-rols.jpg`, `rack-rtwist.jpg` | colour from photos, grain size ESTIMATE |
| Frame at the front | two-part posts, seam at x 286, foot and head | `rack-rols.jpg` | SCALED, depth ESTIMATE |
| Side covers | four a side, seams at z 395, 804, 1203 | `rack-ronyx.jpg` | SCALED; how they fasten ESTIMATE |
| Top | frame round a dark screen | `piirros-rack-2-1.gif`; exhaust through the top: guide | drawing only, mesh and sizes ESTIMATE |
| Feet | four levelling feet | front `rack-rols.jpg`; no photo or text found shows casters, so none are made | front SCALED, rear ESTIMATE |
| Rear door, outside | plain, z 205-1572, base open under it | `piirros-rack-2-1.gif`, `piirros-rack-2-4.gif` | drawing only, ESTIMATE |
| Rear door, inside | foam strips, two cast hinges at the viewer's left, z 560 and 1290 | `rack-rcc2io.jpg`, `rack-rcc3.jpg` | ESTIMATE of size and height |
| Hinges | ribbed aluminium castings, each a door half with two sunk holes and a frame half with three ribs, two bolts and an arm; front doors at z 120, 765, 1010 and 1520 | `rack-rols.jpg`, `rack-rcc1.jpg`, `rack-rcc3.jpg` | looks and z 120, 765, 1010 SCALED, z 1520 ESTIMATE |
| Turning lines | front x -342, 144.5 mm behind the door's face; rear x 343, depth 1182 | placed so that the doors clear posts and side covers at every 5 degrees from 0 to 110 | ESTIMATE |
| Bright sheet metal | plain zinc with upright brushing, faint stains and scratches, hardly any spangle; drawn at random. Cover of card cage 1 yellow-chromated like the upper sheet at the rear | `rack-rols.jpg`, `rack-rcc2io.jpg`, `rack-rcc2io2.jpg`, `rack-rcc3.jpg`; the rear sheet is given a lighter colour because it stands in the shade of its door | look from photos, pattern ESTIMATE |
| Blower door, front | embossed, 351 x 214 mm | `rack-rcc1.jpg`, `piirros-rack-2-2.gif` | SCALED, upper edge ESTIMATE |
| Slot strip, front | 10 08 06 04 02; four entries on the left cannot be read and are left out | `rack-rcc1.jpg` | SCALED |
| Card cage 1 cover | 439 x 405 mm, pierced strip 281 x 26 mm | `rack-rols.jpg` | SCALED, hole pitch 5 mm ESTIMATE |
| SCSI boxes | ears 483 x 180 mm, lid with the broken line of its fold down both edges, captive screws at the right corners (lower box also top left), slots at the lower edge, label | `rack-rols.jpg`; the label's two lines cannot be read and are drawn as grey marks, not letters | SCALED, depth ESTIMATE |
| Power box | 510 x 245 mm, two switchers with 100 x 176 mm grilles, 22 captive screws with washers and 15 plain ones each at its place, pull rings, lamp holes, rocker switch with a white mark | `rack-rols.jpg`, squared up on the box's corners; `piirros-rack-2-3.gif` | SCALED; shape of the white mark, depth and hole pitch ESTIMATE |
| Cage 2 I/O panel | 457 x 406 mm, 20 inserts and the audio box, 4 long strips, each in its cut-out with a bright upper edge and rows of copper contact fingers on the sides where the photo shows them, screws | `rack-rcc2io2.jpg`, 1.73 px a millimetre, checked on four connectors of standard size | SCALED, finger pitch 2.5 mm |
| Sirius Video sockets | ANALOG 1, 2: seven coaxial contacts; DIGITAL 1, 2, 3 | same | SCALED, the digital sockets' pin count ESTIMATE |
| Serial sockets | 6 + 3 nine-way D | same; of the labels beside the six only tty_77 can be read | SCALED |
| SCSI sockets | nine 68-way high-density; labels DF SCSI 3-7, 91, SE SCSI 90 | same, 68-way: guide | SCALED |
| Extra I/O board strip | 25, 15 and three 9-way D; plp9, EBus 09, tty_47, tty_46, tty_45 | same; plp9 and the numbers read at the limit of the picture; the label at the 15-way socket is left out | SCALED |
| Audio box | five phono sockets | same; the signs beside them cannot be read and are left out | SCALED, 34 mm proud ESTIMATE |
| Slot strip, rear | 01-21, MC only, 1st IO, VCAM; the smallest print is left out | same | SCALED |
| Caution labels | "Operation without this cover will cause system overheating and shutdown." | same | SCALED |
| Graphics I/O panel | InfiniteReality: Swap Ready, S-Video, Genlock In, Chan 0, H/C Sync 0, V Sync 0; Stereo, Cmpst B (red phono), Cmpst A, Genlock Out, Chan 1, H/C Sync 1, V Sync 1 | places, kinds and rivets `rack-rcc2io2.jpg`; wording `piirros-rack-2-5.gif`, which the blurred words in the photo agree with | SCALED |
| Main I/O panel | parallel 25-way, 6 interrupt jacks, network 15-way, RS-422, 3 RS-232, 2 peripheral power, keyboard | `rack-rcc2io2.jpg`; functions: guide ch. 2 | SCALED; tty_3 and tty_4 from `piirros-desk-2-3.gif` |
| Remote control plate | one 9-way D, captive screw in a dished washer, four flat studs, four bare half-round bites, two tabs below | `rack-rcc2io2.jpg`, `rack-rcc3.jpg` (SGI's drawing shows two sockets) | SCALED |
| Cage 3 cover | blank, hinged at the bottom | `rack-rcc2io2.jpg`, `rack-rcc3.jpg` | top SCALED, lower part ESTIMATE |
| Mains inlet | 30 A twist-lock, three brass blades, 79 mm flange, "AC 208-230V 24A 50/60 Hz" | `rack-rtwist.jpg`; place: `piirros-rack-2-4.gif` | shape SCALED on the flange, place ESTIMATE |
| Inside of the frame | rails, cage sides, middle sheet | plain stand-ins | ESTIMATE |

## Views that repeat a photo

| view | photo |
|---|---|
| ref_ronyx | `muut/onyx/rack-ronyx.jpg` |
| ref_band | the band in `muut/onyx/rack-ronyx.jpg` |
| ref_logo | the logo in `muut/onyx/rack-ronyx.jpg`, `tyo/onyx/ref/techpubs-Onyx_CB_HK.jpg` |
| ref_rols | `muut/onyx/rack-rols.jpg` (doors hidden) |
| ref_power | the power box in `muut/onyx/rack-rols.jpg` |
| ref_cc1 | `muut/onyx/rack-rcc1.jpg` (there with the cover open) |
| ref_rear | `muut/onyx/rack-rcc2io2.jpg` |
| ref_cc2 | the same, card cage 2 |
| ref_main | the same, main I/O panel |
| ref_ir | the same, graphics panel; `muut/onyx/piirros-rack-2-5.gif` |
| ref_remote | the same, remote control plate |
| ref_scsi | the SCSI boxes in `muut/onyx/rack-rols.jpg` |
| ref_twist | `muut/onyx/rack-rtwist.jpg` |

## Lamps and parts that open

Code: `onyx_live.py`. Everything stands shut and dark. Guide = the owner's guide for the rack, chapters 1-3.

| part | what it does | source | how sure |
|---|---|---|---|
| `door_upper`, `door_lower` | 110 degrees about the turning line of the cast hinges at the viewer's left, each alone | guide fig. 2-2, 2-3, 2-14; `rack-rols.jpg`, `rack-rcc1.jpg` | side and hinges from photos, angle SCALED from the drawings, turning line ESTIMATE |
| `door_rear` | 110 degrees, hinges at the viewer's left seen from behind | guide fig. 2-4; `rack-rcc2io.jpg`, `rack-rcc3.jpg` | same |
| `door_controller` (behind `door_lower`) | swings 110 degrees on the line of the door hinges | guide fig. 2-3 and 2-14 draw it standing in the rack, hinged at the left and with a screw at the right; `rack-rols.jpg` shows it swung out into the open door, chromated back to the viewer. Both states can be had | that it swings from the two sources together; line, angle and straps ESTIMATE |
| controller's front: display, four keys, key switch, signs | does not work, drawn only | fig. 2-3 and 2-14 for places and signs, `desk-sysctrl.jpg` (the deskside machine) for the black front, grey keys, steel lock and white signs. The display keeps the place and colour it has in the door's window | places SCALED from the drawings on the window's place, sizes ESTIMATE; the sign for the manager position is a wrench only, the hand is left out |

| lamp | place | meaning, colour | how sure |
|---|---|---|---|
| `lamp_power` (rides the controller) | right one of two over the keys, under the sun sign | green: the supply voltage has reached the system midplane (guide ch. 2 and 3) | place SCALED from fig. 2-3, shade of green ESTIMATE |
| `lamp_fault` (rides the controller) | left one, under the flag sign | amber: lit while the controller tests itself after power comes on, then out (guide ch. 2 and 3); dark while the machine runs | same |
| `lamp_ac_1_normal`, `lamp_ac_2_normal` | lower right corner of each supply, behind the mesh, left lamp | amber: mains level normal (guide ch. 2). Amber is right here, it is no warning | places from `rack-rols.jpg`; which of the pair is which ESTIMATE |
| `lamp_dc_1_normal`, `lamp_dc_2_normal` | same, right lamp | green: output voltages normal (guide ch. 2) | same |

The display is not lit: no picture of a lit one on a rack was found, and the guide names no backlight.
With all doors shut no lamp can be seen, as on the real rack.

## Parts that come off

`panel_door_upper`, `panel_door_lower` (with band and system controller), `panel_rear_door`, `panel_side_left_1`..`_4` and `panel_side_right_1`..`_4` (bottom to top), `panel_top`,
`panel_cage1_cover`, `panel_cage2_io`, `panel_cage3_cover`, `panel_graphics_io`, `panel_main_io`, `panel_remote_control`, `panel_scsi_1` (upper), `panel_scsi_2`, `panel_power`.
Bays: `cage1`, `cage2`, `cage3`. Stand-ins that drop out: `fill_core`, `fill_side`.

## Inside

Short names: RCC1, RCC2, RCC3, RSCSI, RMC3, RIP25 = `muut/onyx/rack-rcc1.jpg`, `-rcc2`, `-rcc3`, `-rscsib`, `-rmc3`, `-rip25`, photos of this very rack. DESK = `muut/onyx/desk-*.jpg`, the deskside machine.
PAGE = the slot list and notes of `tyo/onyx/ref/page-gisparks.html`. GIS = `tyo/onyx/ref/gis-*.jpg`, pictures from the same collector's site. Guide as above.
`onyx_layout.py` keeps the places of the board parts in the pixels of the photo they were read from.

| Item | Modelled | Source | Status |
|---|---|---|---|
| Set-up, cage 1 | baffles in slots 2, 4, 6, 8, slot 10 empty; system controller, 512T, 303 and 303 power boards | RCC1; PAGE lists a baffle in slot 10 too, the photo shows a gap there and is followed | SCALED |
| Set-up, cage 2 | memory 1, baffles 3, 7 and 19, processors 5, I/O 9 and 11, video 13, GE12 16, RM6 17, DG4 21 | PAGE, RCC2. The baffle at 19 is in the photo, not in the list; its slot is read from the pitch of the levers | SCALED |
| Slot pitch, board size | 20.32 mm; boards 367 x 400 mm (9U) | VME standard; depth of the boards from their proportions in GIS | pitch MEASURED, place of the boards in the cage ESTIMATE |
| MC3 memory board | black heat sink, 32 module sockets all filled, five LSI packages with copper-coloured lids, flat steel stay across the modules, steel stay along the ejector edge, green field with white grid and stamps, red, white and violet parts | RMC3 for the revision, colours and small parts; `gis-newmc3.jpg` for places; RCC2 slot 1 for the edge stay | SCALED; chips of the modules, height of the stays and small parts ESTIMATE |
| IP25 processor board | R10000 x 4 under four bright heat sinks, three black heat sinks, four lidded chips, five LSI packages, bars, red and white parts between the black sinks | RIP25, `gis-ip25.jpg` | SCALED, oblique photo, about 4 mm; "one processor under each bright sink" is inferred from the count |
| IO4 I/O board | one SCSI mezzanine and the VCAM; green and dark red boards with sockets at the ejector edge; oval regulator between two black combs; one grey lever | `gis-newio4.jpg`, another IO4 of the same collector. PAGE says that slot 11 of this rack holds a VCAM and TWO "MEZZ SCSI" boards: the model follows the photo and has one | SCALED; one mezzanine instead of two ESTIMATE |
| GE12-4, RM6-64, DG4-2 | steel frames, pin-fin heat sinks; RM6 and DG4 with two metal-framed pin connectors end to end in the upper half | `gis-ge12-4.jpg`, `gis-rm6-64.jpg`, `gis-dg4-2.jpg`, edges RCC2; no front plane over their edges, as PAGE says and RCC2 shows | SCALED; number of pins ESTIMATE |
| Tracks, holes and the smallest parts of all boards | drawn at random | none | ESTIMATE |
| Solder sides | rows and fields of solder points under the real places of the parts of each board | no photo of these backs; character of `desk-backbackplanere2.jpg` | ESTIMATE |
| Lettering on boards | SiliconGraphics, Computer Systems, MEZ SCIP, COPYRIGHT SILICON GRAPHICS INC, LSI; labels that cannot be read are grey lines; part numbers left out | GIS | type face ESTIMATE |
| I/O board in slot 9, video board in slot 13 | edges and connectors; slot 13 with a metal-framed connector high up, where the ribbons start | RCC2 shows only the edges | connector SCALED by eye, rest ESTIMATE |
| Air baffles | black boxes, ivory levers, two labels read from top to bottom; "CAUTION / This assembly is part of the cooling system. / Remove only when replacing with a PCB assembly." | RCC1; wording from `desk-io4closeup.jpg`, the same label | front SCALED, depth ESTIMATE |
| Power boards, system controller | black carriers with grey, glittering foam | RCC1; PAGE. What is inside them shows in no photo of the rack | front SCALED, rest ESTIMATE, plain |
| Place of the boards of cage 1 | their levers stand at the lower rail; carriers and baffles are 440 mm deep so that they reach the midplane | levers and rail in RCC1 | front SCALED by eye, depth ESTIMATE |
| Midplane | connectors on both sides, three to a slot; ordered rows of pads, pairs of capacitors | drawing `tyo/onyx/ref/guide-1-3.onyx.system.chassis.gif`; guide: boards of cages 1 and 2 plug into the same plane; look of `desk-frontbackplanere2.jpg` | DRAWING; size, colour, pads and capacitors ESTIMATE |
| Card guides, rails, cords, contact strips | black guides, zinc rails | RCC1, RCC2, RCC3 | SCALED by eye |
| Card cage 3 | empty; bright rear wall, green board in a thin steel frame with one long black socket and two groups of round pads, two pairs of comb rails set apart, brown-black mesh floor | RCC3; depth of the rails from their width in the photo | SCALED by eye |
| Inside of the I/O panel | chromated steel plates with a screw at each end and copper fingers in the joints; two brass channels at the free edge behind ANALOG 1 and 2, green boards nearer the hinge behind the 9-way sockets, pierced box, long upright board; grey dashes for the stamped part numbers | RCC2, places from the sockets of RCC2IO2 on the outside | places SCALED, heights by eye |
| Wrapped cables | five black vinyl sleeves with white stitches, each from a plug on a board (slots 9, 11, 11, 13, 21) to a socket of the panel, folded in a heap; white tags, plaited and braided leads | RCC2 shows at least four, their colours and the heap | kinds as seen; number, width 72 mm, routes, folds and which plug each belongs to ESTIMATE |
| Ribbons | three grey ribbons with a red edge from the connector high in slot 13 to the three sockets at the free edge, one in a wide bend | RCC2 | routes and width of about 45 mm ESTIMATE |
| SCSI boxes | eight bays, shiny dividers cut at a slant in front, backplane in one piece of board for each bay between steel strips, eight sockets, pierced wall, brown mesh floor; five sleds: upper box bay 1, lower box bays 1, 2, 7, 8 | RSCSI; `gis-scsibackplane.jpg` | SCALED, depth ESTIMATE |
| Disk sled | front with four fields of small open cells, tray, half-height disk, adapter board | front RSCSI. The disks that stay in the boxes carry the yellow label of RSCSI. The loose one shows the disk of the deskside machine with its copper strip, `desk-sled*.jpg`: no photo shows a disk of this rack from the side | SCALED on 5.25 inch; size and shape of the cells ESTIMATE |
| Blowers | two, one above each cage; black inlet ring on a wide flange with six round bolts, seven curved blades, brass-coloured hub, motor bars on brackets at both sides | `desk-bigblower*.jpg`: PAGE says these came "from the top of a terminator chassis", its name for the rack. Guide: two 11-inch vaned rotors in the top | rotor MEASURED, housing SCALED, its place in depth and the brackets ESTIMATE; the label is grey lines |
| Offline switchers | the photographed fronts on plain zinc boxes | front `rack-rols.jpg`; guide: they make 48 V DC from the mains | body ESTIMATE |
| Bays behind the switchers | two plain zinc bays with floor rails, a wall between them and one socket each | no photo; guide: "mounted in a special power supply enclosure", drawing `piirros-rack-2-16.gif` | ESTIMATE |
| Order of taking apart | front first, then rear | guide for doors, covers and which cage opens where; no service manual was read | ways and order ours |

At the end, seen from the front, what stays in card cage 2, the connector panel, the cover of cage 3 and the rear door are hidden behind the rack: turn the view.

Not taken apart: side covers, top, power box, graphics and main I/O panels stay on the rack.
Not read: SGI's rackmount installation instructions 108-7042-020 on techpubs.jurassic.nl, whose robots file shuts out this kind of reader.
