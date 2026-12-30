# Compaq Deskpro 2000 (desktop case) with the 151FS display: what each detail is modelled from

Code: `model.py`, `unit.py`, `rear.py`, `monitor.py`, `kbd.py`, `mouse.py`, `art.py`, `marks.py`.
Model: the DESKTOP case only; the minitower of the same name is another case and none of it is used.
Seller photos are private references for local comparison only: neither in this repo nor on any page.
Short names: A = `ebay-2026-12-22/deskpro-2000/128259215432` (5200MMX, main reference), B = `.../137985780342`, C = `.../116995610183`,
D = `.../147729507392`, E = `ebay-2026-12-22/compaq-deskpro-386/318888760325` (Compaq 151FS).
MSG = Compaq Deskpro 2000 Maintenance & Service Guide, Table 8-1, manualsdir.com/manuals/63210/compaq-deskpro-2000.html?page=203.
CHM = computerhistory.org/collections/catalog/102703764 (Compaq RT7A56TW). DT = Deskthority photo of the Compaq RT101.
CW = Commons "Compaq keyboard and mouse.jpg" (Leonid Mamchenkov, CC BY 2.0; a later version). MO = oldcomputer.info/pc/apmice (Compaq M-S34, local copies `tyo/dp2000/ref/logi3.jpg`, `logi4.jpg`).
HT, HP, HC = `muut-lahteet-2026-12-22/dp2000/hiiri-ms34-ylhaalta.webp` (top), `hiiri-ms34-pohja.webp` (underside), `hiiri-ms34-pistoke.webp` (plug): another M-S34, private references.
KB = `muut-lahteet-2026-12-22/dp2000/nappaimisto-compaq-beige-ylhaalta.webp`, a beige PS/2 keyboard with German legends: case shape only.
VF = `video-frames/dp2000/` (private reference): `ports/sisar-desktop-takaa` shows the rear of a like desktop unit and agrees with A in the flange's corner joints, screws, fan guard and ports; no size is taken from it.
The keyboard in VF is a later case with round corners and no padlocks (as in CW): used only to check the weight and place of the legends.
MEASURED = printed in a document or a connector standard; SCALED = measured in a photo rectified to a known size; ESTIMATE = no source shows it well enough.

| Item | Modelled | Source | Status |
|---|---|---|---|
| System unit, outside | 449.8 W x 127 H x 424.7 D mm | MSG | MEASURED |
| Front moulding, side profile | 31 mm deep; face bulges 5 mm; skirt set back 6 mm under a lip, runs forward to the nose | B/08, B/10 | SCALED |
| Wave line of the lip | 60 mm up at the left end, 18.7 at 340 mm, 30 at the right end | B/01, A/01, A/03 | SCALED |
| Name badge | pill 76.5 x 19.5 mm in a soft brown-grey groove (it was drawn nearly black); COMPAQ in red foil, DESKPRO in grey italics | A/02, C/07, B/01 | SCALED; COMPAQ letters traced from A/23, DESKPRO in a stand-in italic |
| Intel sticker | 18.5 x 23.5 mm, MMX corner, swirl, "pentium PROCESSOR" | C/07, A/01 | SCALED, letters stand-in |
| Diskette slot | 93.5 x 5.7 mm in a lens recess with round ends, a lip all round and a 7 mm finger dip; light door whose middle hangs into the dip, a hair of dark under it | A/24, C/06, B/01 | SCALED; depths ESTIMATE |
| Eject button | 15.3 x 5 mm in a black slot; finger scoop shaped as a shield, 11.6 mm below the slot's middle | C/06 | SCALED; depth ESTIMATE |
| Lamps | diskette, power (dark green lens), disk; 5 mm, with raised lamp and disk marks | C/06, A/24 | SCALED |
| Drive opening | 150 x 82.5 mm, two blank bezels (this unit has no CD drive) | A/01, A/03 | SCALED; the handwritten seller label is left out |
| Power button | oval 15 x 19 mm, warm mid grey, about 0.42 of the plastic beside it as it reads in the photo (the first model was much darker), raised mark | A/03, B/01 | SCALED |
| Sheet cover | grey-beige sheet, 1 mm; flange turned in 11 mm at the rear, open 45 degree joints in its corners, raised tab with sloping sides | A/05-07, A/08, B/08 | SCALED; sheet thickness ESTIMATE |
| Side strip label | 65 x 7 mm on the right side, model line only | A/09 | SCALED; second line is a serial number and is left out |
| Thumbscrews | two with a fine straight knurl, 13 mm | A/05, A/06, A/08 | SCALED; 38 teeth ESTIMATE |
| Way the cover comes off | screws out, cover off; the travel in the model goes up and back, clear of the plugged cords | two rear screws and the rear flange in A/05, A/13 | ESTIMATE |
| Fan opening and guard | 91 x 90.5 mm octagon; five wire rings and four spokes | A/06 | SCALED |
| Mains inlet | IEC C14, black, upright frame 31 x 24 | A/06; IEC 60320 | SCALED + MEASURED |
| Voltage selector | red slide in a 19 x 8.5 mm slot, 115 / 230 embossed | A/06 | SCALED |
| Power label | 43 x 25.5 mm, five languages | A/06 | SCALED |
| Supply barcode label | 55 x 7 mm, bars invented, number left out | A/06 | SCALED |
| Slots | 2 at the left in a deeper pan, 3 at the right, all with blanks | A/07, D/05 | SCALED; the network card of A and the sound card of D are options, left out |
| Rear recess | 238 x 104 mm, 13 mm deep | A/05-07, D/05 (DB-25 screw spacing) | SCALED |
| Port label strip | serial, printer, keyboard (orange), mouse (green), two USB, monitor | A/07, D/05 | SCALED |
| Serial port | DE-9 male | A/07; DIN 41652 | SCALED + MEASURED |
| Printer port | DB-25 female | A/07; DIN 41652 | SCALED + MEASURED |
| Keyboard, mouse ports | two 6-pin mini-DIN, black face 9.5 mm in a bright ring 11.2 mm, a dark mark at the left of each | A/07, D/05 (scale: DB-25 screws 47.04 mm) | SCALED; pin places drawn from the standard pattern |
| USB | two type A, one over the other | A/07, D/05 | SCALED |
| Video port | HD-15 female, blue | A/07, D/05 | SCALED + MEASURED |
| Underside | galvanised pan, four 22 mm rubber feet, regulatory label, part label without its number bars' tracking number | A/10-12 | SCALED |
| 151FS, outside | front 358 x 288 mm, depth 377 mm without the bow of the front | E/03, E/04, E/06, E/07 | SCALED from the 279 mm glass; no document with sizes found; depth is the weakest figure |
| 151FS glass, outline | 279 x 211 mm visible, corners 3 mm | E/01, E/02, E/03 (aspect 1.32 in all three); 15 in class tube, 13.7 in visible | SCALED |
| 151FS glass, curvature | sphere, radius 820 mm both ways; its middle stands 3 mm ahead of the front's upper edge | E/04 from above: the glass shows past the front as an arc, fitted radius 816-886 mm for 3.74-3.4 px/mm (rms 0.1 mm); bow of the edges in E/01 agrees (790 sideways, 970 up-down, +-25 %) | radius SCALED; how far it stands out ESTIMATE, +-3 mm |
| 151FS lit picture | 272 x 204 mm, border about 3.5 mm | E/01 (lit) | SCALED |
| 151FS name plates | white pill 54 x 15.5 with red COMPAQ; "151 FS" in grey italics | E/02, E/03 | SCALED |
| 151FS controls | bar 235 x 16 mm: raised contrast and brightness marks, flap over ten domed pale grey buttons and their marks, lamp, power button | E/02, E/03 | SCALED; the flap stands shut and opens, see "Lamps and parts that open". No photo shows it shut (PENDING: request 99) |
| 151FS housing | ribbed box, smooth lower body; the crease between funnel and lower body runs from the ribs' lower front corner down and forward to the front housing | E/06, E/07 | SCALED |
| Jackscrews of the ports | six-sided posts with a round threaded end | A/07, D/05 | SCALED |
| 151FS vents | 28 ribs; 7 groups of 6 openings in every groove on top, 3 at the foot of each groove at the sides | E/04, E/06, E/07 | SCALED, count from photos |
| 151FS rear | flat back, label 110 x 62 mm, step line, two sunk sockets | E/05 | SCALED; place across the back ESTIMATE (PENDING: request 99) |
| 151FS rear label | wording as on the label, without serial number | E/05 | SCALED |
| 151FS stand | flat-topped plate 214 x 240 mm with a 20 mm edge; swivel ring 140 mm lying close on it, seat plate under the housing | E/02, E/03, E/06, E/07; cameras fitted to the housing | width, ring and edge SCALED; depth of the plate +-15 mm and height of the neck ESTIMATE; in the photos the display is tilted back 12-16 degrees, in the model it stands level |
| Video plug | moulded HD-15 plug with thumbscrews | none | ESTIMATE (PENDING: request 99) |
| Keyboard, outside | 492.1 x 196.8 x 44.4 mm | CHM | MEASURED (RT7A56TW, same series) |
| Keyboard label plate | 74 x 21 mm, red COMPAQ, three lamps with 1 / A / arrow, each with a padlock | DT, CW (CW is a later version without padlocks) | SCALED |
| Key legends | sizes from "Lock" 8.0 mm and "Home" 9.8 mm wide; line between Pause and Break; flat top about 0.75 of the pitch | DT, CW | SCALED; in Helvetica Neue, a stand-in |
| Keyboard layout | 101 keys ANSI, all light | DT, CW show the right end; the rest is the ANSI standard | PENDING: request 98 |
| Mouse, outline | Compaq M-S34, 114 x 61.2 mm; widest just behind the button joint, front edge bowed 2.9 mm with small corners, palm end narrower and round | HP (ball ring as the circle that squares the photo), HT and logi3 with cameras fitted to the outline; scale from the 9.5 mm plug shell in logi3, checked by the cord, 4.2-4.5 mm in HC | SCALED, +-4 %: HP alone gives a length of 1.95 widths, HT and logi3 about 1.82; the model has 1.86 |
| Mouse, height | 34.5 mm; lower shell to 15.9 mm, dark slit, top mouldings with round flanks | fitted to the silhouettes in logi3 and HT; no photo straight from the side | ESTIMATE |
| Mouse buttons | two, no wheel; straight joint 32.6 mm behind the front edge, split 1 mm left of the middle, long shallow hollow in the left button | HT, logi3 | place SCALED (both photos agree within 1 mm); depth of the hollow ESTIMATE |
| Mouse, COMPAQ | red, 18.8 mm wide, just behind the joint at the right | HT, logi3 | SCALED |
| Mouse, surface | smooth, slightly glossy | HT, logi3 (flash reflection) | judged by eye |
| Mouse, cord exit | straight out of the front wall through a small block between two seams, no boot | HC, HT | SCALED |
| Mouse, underside | stepped edge; straight front pad 34.6 x 5 mm, U-shaped rear pad, two Phillips screws 25.4 mm apart, ball ring 37 mm with two arrows, dark ball in a 14.2 mm opening | HP | SCALED; depths ESTIMATE |
| Mouse label | grey, 42.4 x 27.4 mm, cut out round the ball ring; texts and marks laid out as in HP, CT number left out | HP | SCALED; letters stand-in |
| Mouse plug | green, three steps: collar 12 mm, body 14.8 mm, relief 10.7 mm, 42 mm long in all | MO logi3 (scale: shell 9.5 mm); this computer's port strip marks the mouse port green and the keyboard port orange (A/07, D/05) | SCALED; the body's section ESTIMATE. HC shows another plug, beige with an arrow mark, on the mouse whose label (HP) is modelled. No photo shows a mouse plugged into this computer; green is chosen because it follows the port strip. The label is therefore from the beige-plug version: the green-plug one in logi4 has the same moulding but another label layout and a pale ball |
| Cords | video, keyboard and mouse, plugged in | routes free; mains cords left out | ESTIMATE |

Views that repeat a photo:

| View | Photo |
|---|---|
| ref_front | `ebay-2026-12-22/deskpro-2000/137985780342/01.webp` |
| ref_main | `ebay-2026-12-22/deskpro-2000/128259215432/01.webp` |
| ref_right | `ebay-2026-12-22/deskpro-2000/128259215432/03.webp` |
| ref_side | `ebay-2026-12-22/deskpro-2000/137985780342/09.webp` |
| ref_floppy | `ebay-2026-12-22/deskpro-2000/116995610183/06.webp` |
| ref_badge | `ebay-2026-12-22/deskpro-2000/116995610183/07.webp` |
| ref_rear | `ebay-2026-12-22/deskpro-2000/128259215432/05.webp` |
| ref_ports | `ebay-2026-12-22/deskpro-2000/147729507392/05.webp` |
| ref_bottom | `ebay-2026-12-22/deskpro-2000/128259215432/10.webp` |
| ref_mon_front | `ebay-2026-12-22/compaq-deskpro-386/318888760325/01.webp` |
| ref_mon_low | `ebay-2026-12-22/compaq-deskpro-386/318888760325/02.webp` |
| ref_mon_top | `ebay-2026-12-22/compaq-deskpro-386/318888760325/04.webp` |
| ref_mon_side | `ebay-2026-12-22/compaq-deskpro-386/318888760325/07.webp` |
| ref_mon_rear | `ebay-2026-12-22/compaq-deskpro-386/318888760325/05.webp` |
| ref_kbd | `tyo/dp2000/ref/commons-kbd-mouse.jpg` (Commons, right end only) |
| ref_mouse | oldcomputer.info M-S34 photo (local copy `tyo/dp2000/ref/logi3.jpg`) |
| ref_mouse_top | `muut-lahteet-2026-12-22/dp2000/hiiri-ms34-ylhaalta.webp` |
| ref_mouse_under | `muut-lahteet-2026-12-22/dp2000/hiiri-ms34-pohja.webp` |

## Lamps and parts that open

Names as in `live.py` and `live_parts.json`. "Lit" is the colour given to the hall; every lamp is drawn unlit (until 26 December 2026 the power lamp and the monitor's lamp were drawn lit).
SRG = Deskpro Service Reference Guide (HP document c01150488), diagnostic and problem tables: written for the later Deskpros too.

| Lamp | Place | Meaning | Lit colour |
|---|---|---|---|
| `lamp_power` | left one of the lower pair, beside the raised lamp mark: C/06 (unlit, dark green), A/24 (lit) | SRG: "Green Power LED ON", computer on | green, SEEN lit in A/24 |
| `lamp_hd` | right one of the lower pair, beside the raised disk mark: C/06, A/24 | hard disk, from the mark | green ESTIMATE |
| `lamp_fd0` | under the left end of the diskette slot: C/06, A/24 | SRG: "Diskette drive light stays on" | green ESTIMATE |
| `lamp_monitor` | bar under the 151FS, left of its power button: E/01, E/02 | SRG: "green monitor light" | yellow-green, SEEN lit in E/01, E/02 |
| `lamp_num`, `lamp_caps`, `lamp_scroll` | the three slots of the keyboard's label: DT, CW | the three locks | green ESTIMATE |

| Part | How it opens | Source | Status |
|---|---|---|---|
| `flap_monitor` | hinged at the lower edge of the bar, turns forward and down 146 degrees; ten buttons behind it, a white strip with their signs on its back | E/01, E/02 show it open: ears, strip and lip | open position SCALED; its shut look, a plain face flush with the bar, ESTIMATE. It is 15.3 mm high so that it fits the bar; E/02 suggests a little more, so the strip is 11.4 mm high, not 13.5 |
| `flap_fd0` | the light flap in the slot turns inwards and up; a dark gap stays under it in the finger dip | flap and gap SEEN in A/24, C/06 | way of turning and inside ESTIMATE |
| `button_fd0` | goes in 1.4 mm, works no part | button C/06 | travel ESTIMATE |

No CD drive: both drive places carry blank bezels, as in A.

## Inside

Code: `open.py` (parts, steps), `boards.py`, `inparts.py`, `layout.py` (places on the boards), `inart.py`,
`labels.py`. The set-up is that of one machine, a Deskpro 2000 5200MMX. A = listing 128259215432, C = listing 116995610183 (same board and case; it
shows what a network card hides in A), folder `ebay-2026-12-22/deskpro-2000`; the number is that of the photo. MSG = Compaq, *Maintenance and Service Guide, Deskpro 2000 Series*, September 1997
(archive.org, manualsbase-id-247654). SOLVED = read in millimetres through a camera solved from the board's screws and the case (A 13, C 09; left over
mostly 1 to 8 mm, single points up to 32 mm).

| Item | Modelled | Source | Status |
|---|---|---|---|
| Main board, which one | assembly 006761-101 (278747-001), copyright 1996-1997, AMD-640 and AMD-645, S3 Trio64V2/GX | A 13, 15 to 19; C 09, 10 | SEEN; the minitower's and other sellers' boards are different and were not used |
| Places on the board | 319.5 x 222 mm, every connector and large chip | MSG figure 7-1, scale from the serial and video sockets of the closed model; A 17, 18 and C 09, 10 squared up on it, left over 0.5 to 3 mm | SCALED |
| Small parts, silkscreen | in the areas and rows where they stand; names where readable | the same four photos | places SCALED to about 1 mm; single resistors and some reference names ESTIMATE |
| Tracks | the broad bundles and copper areas follow the photos | A 17, 18; C 10 | single tracks ESTIMATE |
| Chips whose print cannot be read | super I/O chip, video memory, small logic chips, tag memory | A 17; C 09 | size SCALED; print left out, or a common name of the kind: ESTIMATE |
| Solder side of the board | pins of the parts in place, tracks invented | no photo | ESTIMATE |
| Processor | Pentium MMX in Socket 7 with a lever | hidden under the heat sink; MSG figure 5-13; the badge of the closed model | top ESTIMATE |
| Heat sink | black, crossed fins, wire clip, no fan | A 15, 16, 19; C 09 | SOLVED outline; number of fins to within one or two; clip ESTIMATE |
| Memory | one 168-contact module with eight chips a side, in the socket nearest the processor | A 15, 16 | SEEN; print of the chips ESTIMATE |
| Riser board | 007090-001 (278006-001): three ISA, one PCI towards the memory, two PCI on the other side | straight photo of the board, both sides (local copies R01 to R03) | SCALED |
| Riser brace | bar with a kink, one screw at each end | A 13; C 09 | SOLVED; its flange towards the riser board ESTIMATE |
| Power supply | DPS-200PB-55 B, orange-red label, 200 W | A 13, 14, 22 | SOLVED; numbers of the single unit left out; slots of the front wall and the hole for the leads of the mains switch ESTIMATE |
| Large drive bay | fixed, roof cut like a trapeze, two hooks, yellow battery label | A 13; C 09 | SOLVED; the label's small print is drawn, ESTIMATE |
| Drive cage | bent sheet with a flange under the hooks, slots, three screws | A 13, 20; MSG 5.17 | SOLVED; holes on the hidden side ESTIMATE |
| Diskette drive | FD-235 type, brown board, motor with a white cap, bracket over the plug | A 13, 21 | rear SOLVED; front end and underside ESTIMATE |
| Hard disk | Western Digital Caviar 23200 | A 21 (rear, name) | size after the usual 3.5-inch form; label and underside ESTIMATE |
| Card guide, clock battery | beige moulding with a ring grille and teeth; black battery stuck to it, lead to E9 | A 13, 16, 19; C 09; MSG | SOLVED outline; number and shape of teeth simplified |
| Front plate of the frame | slots, openings for the drives and the switch | MSG figure 3-2 | SCALED on the drawing; corner posts and flange widths ESTIMATE |
| Standoffs under the board | six cones and a guide pin | board holes; MSG | shape ESTIMATE |
| Cables | two ribbons, main lead, drive leads, lamp lead, white pair of the switch | A 13, 19, 21, 22; C 09 | kind and colours SEEN; routes, and which wire sits in which contact, ESTIMATE |
| Label inside the cover | 278709-001 with plan and switch table | A 23 | SEEN; its place on the cover ESTIMATE |
| Left out | 3Com network card, stickers, serial numbers, dates, handwriting | A 13 | the closed model has blank slot covers |
| Order of the steps | cover, front, card guide, cables, riser board, brace, drives, cage, supply, board, processor | MSG chapter 5 | SEEN; within step 6 the brace goes first, so that the riser board can rise straight, and the lamp lead last: ESTIMATE |
