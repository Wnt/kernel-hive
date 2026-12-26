# Sun Ultra 45: what each detail is modelled from

Code: `ultra45.py`, `ultra45_case.py`, `ultra45_rear.py`, `ultra45_art.py`, `ultra45_live.py`; monitor, keyboard and mouse are imported unchanged from `ultra.py` (their rows are in `ultra20.sources.md`).
"Handbook" is the Sun System Handbook's page of the machine: front zoom at 2.30 pixels a mm and rear zoom at 2.31, both straight on. "Service manual" is Sun 819-1892-12,
"Installation Guide" 819-1891-11, "Just the Facts" Sun's sales document of 10 December 2007. "Unit photos" are OSnews' pictures of a used machine; the stickers on it are left out.
The photos were looked at and measured; nothing of them is in this repo. MEASURED: a figure printed by Sun. SCALED: read off a photo or a drawing.

| Item | What is modelled | Source | Status |
|---|---|---|---|
| Case size | 445 high, 205 wide, 569.15 deep | Service manual, table B-1, figure B-1 | MEASURED |
| Size with the stabilizer out | 462.10 high, 274.78 wide; the lean of the case (1.74 degrees) follows from the height | Service manual, table B-1, figure B-2 | MEASURED, lean calculated |
| Front bezel, media panel, mesh opening | positions and radii | Handbook, front zoom | SCALED |
| Bezel depth | 20.2 mm | unit photo 4 (19.4) and service manual drawing (20.7 to 21) | SCALED, within 4 % |
| Front mesh | flat-topped hexagons, columns 4.35 apart, pitch 5.02, 4.1 across flats, about 2,800 holes | Handbook, front zoom | SCALED |
| Depth of the mesh behind the bezel | about 10 mm | unit photo 4, camera fitted to the case's corners | SCALED |
| Disc slot, eject and power buttons, two lights, their symbols | places, sizes; lights drawn unlit | Handbook, front zoom; unit photo 4 | SCALED |
| Front USB (2), microphone, headphones | places, order, colours | Handbook, front zoom; Installation Guide | SCALED |
| Badge and "Ultra 45" plate | places, sizes, colours | Handbook, front zoom; unit photo 4 | SCALED, thickness ESTIMATE |
| Sun mark (badge, side cover, rear label) | shared outline used on the Ultra 20 | see `ultra20.sources.md` | drawing |
| Mark on the side cover | 238 mm wide, 257 mm from the rear edge | unit photos 1 and 4, rectified by the case's corners | SCALED |
| Side cover, handles | 79 x 63 mm, 48 mm from the cover's ends; pale frame, latch, rib, hollow | unit photos 1 and 4 | SCALED, depth ESTIMATE |
| Stabilizer | loops, bar and disc, blue-grey plastic | Service manual, figure B-2; unit photo 4 | SCALED; disc and underside ESTIMATE |
| Right-hand side | plain folded sheet with the same Sun mark, 238 mm wide, 286 mm from the front | film of a real unit, turntable, side straight on: https://www.youtube.com/watch?v=GV8pDA9Lsuo at 0:12, measured against the case's corners | SCALED |
| Underside, pads | four round pads | none found | PENDING, photo requested |
| Rear panel, folded rim, 40 rivets, lock slot, padlock staple | places and sizes | Handbook, rear zoom | SCALED, staple's reach ESTIMATE |
| Rear hole fields | 45 rows of 14 with the two steps, 40 rows of 2 beside the ports, 11 rows in the supply; pitches 5.70 x 4.82, 5.62 x 4.78, 5.70 x 4.86 | Handbook, rear zoom, rows and columns counted | SCALED |
| Port recess | outline SCALED, 24 mm deep | Handbook, rear zoom | depth ESTIMATE |
| Audio out and in, TTY B and A, four USB, two Ethernet | places, order, colours, symbols | Handbook, rear zoom and rear callout | SCALED; pin pitch from the connector standards |
| Five blank slot covers, round bars, slot label | PCI-E 2, 1, 0 and PCI-X 1, 0 with their small print | Handbook, rear zoom; slot types in the service manual | SCALED |
| Graphics card | Sun XVR-100 in PCI-X 0: HD-15 and DVI-I on a black bracket | Handbook, rear zoom and option list | SCALED; the two names pressed into the bracket are left out |
| Regulatory label | wording and marks as far as they can be read; model number left empty, approval numbers drawn as strokes | Handbook, rear zoom | SCALED |
| C14 inlet, earth pin up, volts label | place, size, wording | Handbook, rear zoom; inlet from IEC 60320 | SCALED |
| Parts seen through the holes | colour and place only | Handbook, both zooms | depth ESTIMATE |
| Clear access panel with its three slides | outline and slides | Handbook, left side open; service manual | SCALED, thickness ESTIMATE |
| Service label inside the cover | layout, headings, simplified drawings | unit photo of the inside of the cover | SCALED |
| How the panels come off | cover tilts out at the bottom, then the access panel; media module and supply slide | Service manual, chapters on replacement | document; length of the slides chosen for the display |
| Keyboard and mouse | Type 7 and three-button mouse, the Ultra 20's | "Just the Facts": kit X3738A (320-1367, 371-0788); it says the Type 6 kits do not work | document |
| Monitor | 24.1-inch LCD X7197A (365-1423), the Ultra 20's | service manual, table 1-4, lists a 24-inch 1920 x 1200 LCD; X7197A was on sale until 9 June 2006 and the Ultra 45 from March 2006. From August 2006 the successor X7203A (365-1427) took its place | document, choice of the earlier one |
| Monitor on the HD-15 port | the XVR-100's DVI port cannot drive 1920 x 1200 | Sun's data of the card | document |
| Keyboard on a rear USB port, mouse on the keyboard | which of the rear ports is free to choose | Installation Guide, step 2 | document |
| Tower on the left of the monitor | | Installation Guide, figure 1-7 | document |
| HD-15 plug, its thumbscrews, cable routes | | none found | ESTIMATE |

Left out: serial and asset labels, the stickers of the used machine, approval numbers that cannot be read, the names pressed into the card's bracket, the power cords.

Second look, 26 December 2026, each against the Handbook's front zoom: behind the front mesh all is dark now, with five faint lines
where the drive carriers and the bay's floor end (four grey blocks before); the eject bar and the power button lie close in the panel,
without a black ring; the unlit lamps and the "Ultra 45" plate are darker, the letters of the badge less white.
The far version has a sheet of 2048 px and a front mesh as dark as the near one looks from the same place.

## Lamps and parts that open

Code: `ultra45_live.py`. SM = service manual 819-1892-12.

| Lamp or part | Place and unlit look | Meaning and lit colour | Status |
|---|---|---|---|
| `lamp_power` | the lamp under the sign "OK", dark green when unlit: Handbook, front zoom | SM tables 1-2 and 8-1: green, on when the workstation is on, blinks in low-power mode | place, look, colour, meaning: photo + document; shade ESTIMATE |
| The lamp under the triangle | dark amber lens: Handbook, front zoom | SM tables 1-2 and 8-1: fault LED, not functional. It never lights, so it is a plain lens and no `lamp_` | photo + document |
| No disk lamp, no DVD lamp | SM table 1-2 lists every part of the front | the list had `hd`: taken out | document |
| `lamp_link`, `lamp_net` | in the upper network socket (port 0): green below, amber above, beside the opening: Handbook, rear zoom | SM table 8-2: green link, amber activity | place and colours: photo + document; shades when lit ESTIMATE |
| `lamp_link_1`, `lamp_net_1` | the same in the lower socket (port 1) | the second port, which nothing uses | as above |
| `lamp_monitor`, `lamp_source_0`, `lamp_source_1`, `lamp_num`, `lamp_caps`, `lamp_scroll`, `lamp_compose`, `lamp_mouse` | the Ultra 20's display, Type 7 keyboard and mouse | see `ultra20.sources.md` | see there |
| No tray | SM, specifications and table 1-2: "DVD-dual drive, slot loading"; the slot is seen in Handbook, front zoom, and unit photo 4 | the drive takes the disc through its slot | photo + document |
| No door or flap | the front is one bezel with a fixed panel and a mesh: the same photos; the panel comes out only with the module (SM 4.3) | | photo + document |
| `button_cd` | bar under the slot; SM table 1-2 calls it the eject button | ejects the disc; nothing of the drive moves | photo + document; travel 0.8 mm ESTIMATE |
| `button_power` | round button left of the lamps | SM table 1-2 | photo + document; travel 0.8 mm ESTIMATE |

## Inside

Short names: HB = Sun System Handbook, `Ultra45_leftopen_zoom.jpg` (square-on, two processors, eight memory slots); OS = OSnews, `ultra45_7.jpg`, `_8` and `_9` (a pre-production unit);
SP = photos of loose spare parts in `muut/kuvat/ultra45-osat/`; SM = service manual 819-1892-12, text and drawings; BD = the Handbook's board drawing (`emolevy-kasikirja-1.gif`).
`ultra45_layout.py` keeps the places on the board in HB's own pixels. The board sits about 10 mm further forward and 1.6 mm lower than HB alone gives, because the depth of the closed model's port recess is itself an estimate.

| Item | Modelled | Source | Status |
|---|---|---|---|
| Chassis | shelf over the supply, partition with slots, bay plate, release button, lower rail with its label | HB, OS | SCALED; pressings of the far wall after SM's drawing, partition's slots and all mounts ESTIMATE |
| Fan tray | face with its label, handle hollow and four disk numbers, two hoods, three ring guards, honeycomb sheet, plug, rubber pegs | HB; SP `tuuletinkasetti` 1 to 3 | face SCALED; depth, number and pitch of holes ESTIMATE; emblem on the fans simplified |
| System board | connectors, slots, sockets, chips, coils, capacitors | HB; names checked against BD | places SCALED, heights ESTIMATE; the revision cannot be read on any photo and is left out |
| Smallest parts, tracks, solder side | drawn by lot | none legible | ESTIMATE |
| Board tray | sheet, green-rimmed slot, latch, two upright handles with two slots each, warning print | HB, SP `emolevy` 1 to 4 | outline SCALED; handles by eye |
| Turn of the board latch | 90 degrees counterclockwise to free the board | SM, chapter 3, motherboard removal, step 7 | document; the handle's lower side is raised 1.6 mm over the tray's folded edge, ESTIMATE |
| Processor sockets | contact field with a bare middle, pale strips, bushes | SP `emolevy-ft-1` | by eye, number of contacts ESTIMATE |
| UltraSPARC IIIi modules | bare gold-coloured lid | SP `emolevy-ft-2` | by eye; pads under it ESTIMATE |
| Processor coolers | dark fins, cover with pressed oval, 70 mm fan with ring guard, foot plate with four screws | HB, SP `emolevy` | outline SCALED, height ESTIMATE |
| Memory | eight DDR modules | HB, SM | chips and label ESTIMATE, no maker's name |
| Graphics card | Sun XVR-100, as on the closed model's rear | bracket from the closed model | layout of the card ESTIMATE |
| Hard disks | four on sleds | HB (faces); SM | faces SCALED; disk's label and underside ESTIMATE, no maker's name |
| Disk backplane | four disk sockets, foam strip, plugs on the tongue | SP `taustalevy` 1 and 2 | layout by eye, size ESTIMATE; outline simplified |
| Fan backplane | small board with a black socket | SP `tuuletinlevy` | shape by eye, place ESTIMATE |
| DVD and audio module | steel tray, circuit board, speaker, slim drive | SM's drawing, SP `etuliitinlevy-ft-1` | circuit board and labels ESTIMATE |
| Power supply | flat box, two fans with ring guards, labels, contact springs, green sleeve | SP `virtalahde` 1 to 3 | labels' wording from the photo, serial numbers and dates left out; sizes ESTIMATE |
| Power leads P1, P2 and to the disks | plugs and colours | HB, OS; pin counts SP | hidden ends ESTIMATE |
| Signal cables | disks, DVD with green pull tab, sound, USB, fans | HB, OS, BD | far ends ESTIMATE |
| Order of taking apart | ten steps | SM, chapters 3 to 7 | document; length of the moves chosen for the display |

## Views that match a photo

| View | Photo it is set beside |
|---|---|
| `ref_edesta` | Handbook, Ultra45_front_zoom.jpg |
| `ref_takaa` | Handbook, Ultra45_rear_zoom.jpg |
| `ref_kylki` | OSnews, ultra45_4.jpg (camera fitted to 16 points, rms 5.5 pixels of 2,220) |
