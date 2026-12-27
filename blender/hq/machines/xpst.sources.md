# Dell Dimension XPS T500 desk set: what each detail is modelled from

Code: `xpst.py`, `xpst_case.py`, `xpst_base.py`, `xpst_rear.py`, `xpst_labels.py`, `xpst_monitor.py`, `xpst_keys.py`, `xpst_mouse.py`, `xpst_art.py`, `xpst_input_art.py`, `xpst_live.py` (lamps and parts that open).
The photos are private references for comparison only: neither in this repo nor on any page, and never a texture.
Short names, by the video still's id: U1 = `jmEHfbY7rZA` (a T500 with this monitor, keyboard and mouse; the machine modelled), U2 = `q26EMlCQs1U` (another T500),
U3 = `d3ZWu4Y02LY` (same case, model not shown), U4 = `-E7q5U7LlPY` (a T700r, same case family), U5 = `L4TzXbuPpxM` (another T500). KQ = photos of a US QuietKey RT7D5JTW, PS/2, not the keyboard modelled. `k7DFOExcAQs` shows another monitor and keyboard and was not used.
SR = Dell Dimension XPS T Systems reference / owner's manual (dl.dell.com). CRT = crtdatabase.com, Dell M770. IM = Microsoft IntelliMouse data sheet (manualmachine.com).
MEASURED = printed in a document or a connector standard; SCALED = solved from photos against a known size; ESTIMATE = no source shows it well enough; PENDING = unknown, needs a photo.

How the scaling was done: the front (six photos of U1), the rear (seven) and the monitor front (four) were each solved as one set of camera and
point positions. Mean error 4, 5 and 5 pixels in pictures 2000 pixels wide. The upper row of the rear panel is only good to 3 or 4 mm.

| Item | Modelled | Source | Status |
|---|---|---|---|
| Tower, outside | 436.9 high, 203.2 wide with foot, 444.5 mm deep | SR | MEASURED |
| Body and bezel | bezel 162 x 409 mm; right side stands 9 mm proud, its top 13 mm lower | U1, U2 | SCALED |
| Front plan curve | radius 469 mm (7 mm over the width) | U1 | SCALED |
| Bezel depth | 30 mm at the middle, 23 at the sides | U1 from above | ESTIMATE |
| Sunken L right of and below the badge panel | outline measured; 16 mm deep, sloping out to the edges | U1, U2 | outline SCALED, depth ESTIMATE |
| Air slots in its wall | seven, slanted ends, z 240 to 352 mm below the top | U2, U3, U4 | SCALED; size within a slot ESTIMATE |
| Bays and blanks | 148.8 x 85.6 and 102.8 x 53.7 mm openings; joints at the 42.5 mm bay pitch | U1 | SCALED, checks against the drive standard |
| DVD-ROM drive | tray, jack, volume wheel, lamp, eject, pinhole, moulded marks | U2 | SCALED |
| U1's own optical drive | not modelled: a Lite-On DVD/CD-RW of 2002 or later is a replacement | U1 | decision |
| U2's Zip drive | not modelled, an option; U1 has blanks there | U1, U2 | decision |
| Floppy slot | 95.5 mm mouth, finger scallops, pale flap with dark corners, lamp hole, oval button | U1 | SCALED; depths ESTIMATE |
| Power, disk lamp, reset | 15.5 and 9 mm buttons in cones of 23.6 and 15.6 mm, bar lamp in the power button, moulded symbols | U1 | SCALED |
| Dell badge | 32 mm wide raised letters, deep blue with a bright sloping edge 0.4 mm wide | U1 (`logos/etulevy-alaosa-lahi`) | SCALED, letters traced; height ESTIMATE |
| "Dimension XPS T500" plate | 32.4 x 11.2 mm; stems of "Dimension" 1.0 mm, 3 % of the width; in a seat with a thin dark joint | U1 (`logos/dell-kilpi-tarrat`, `-alaosa-lahi`) | SCALED, stand-in Helvetica, squeezed and thickened |
| Stickers | Intel Pentium III, "Made in Europe", "Designed for Windows NT / 98" | U1; the same three on U3 | places SCALED; 19 x 25.4 mm and 25 mm sizes ESTIMATE |
| Marks of wear on U1 | left out | U1 | decision |
| Ring mark on both sides | 30 mm, in the middle of the panel | U4 and U5 against the length of the side cover | SCALED; groove depth ESTIMATE |
| Top seams and rear lump | seams at -64.7 and +63.5 mm; lump to the full 436.9 mm | U1, U3 | SCALED; lump's outline ESTIMATE |
| Removable cover | left side, strip of the top and rear lip in one; slides back 25 mm, then off sideways; the foot stays on | SR p. 14, U1, U3 | MEASURED order, SCALED outline |
| Cover release latches | at both rear corners of the cover: corner piece 11 x 17 and 11 x 15 mm behind a seam, finger scoop, 27 mm slot along the edge | U5 square-on, U4; SR p. 14 item 3 | SCALED, depth ESTIMATE |
| Right front edge | pale strip flush behind the bezel, step, lip of the proud side | U2, U5 | SCALED by eye; width of the step ESTIMATE |
| Rear lips | 14.5 mm proud of the sheet; round cut-outs at both fans | U1 | outline SCALED, depth ESTIMATE |
| Thumbscrew, finger slot, case screw | knurled 13.6 mm knob with hexagon socket; 6.4 x 20 slot; black cross-head screw in its notch | U1 | SCALED |
| Wires behind both fan guards | red and blue leads; black in the far version, where they baked to loose red ticks | U1 | SCALED by eye |
| Case-fan guard | 86 x 84 mm, seven by seven at 12.55 mm, solid middle with four cut corners | U1 | SCALED |
| Supply-fan guard | three slotted rings, four arms, outer 45 mm radius | U1 | SCALED |
| Mains inlet | IEC C14, left empty | U1; pins IEC 60320 | SCALED + MEASURED |
| Voltage slide | red, 18 x 8 mm, "230" | U1 | SCALED |
| Port label | 38 x 115 mm, purple and green fields, symbols, lamps A to D | U1 | SCALED, stand-in Helvetica |
| PS/2, USB, serial, parallel, game port | places from photos, PS/2 key and gap to the right, USB ports 1.3 port widths apart, faces to the connector standards | U1, U2 | SCALED + MEASURED |
| Audio | green, blue, red bands with three 3.5 mm jacks | U1 | SCALED |
| Slots | seven at 20.32 mm, beaded covers, raised bridges; graphics card in the second, modem in the sixth | U1 | SCALED; pitch MEASURED |
| Tag label | bars drawn at random, tag and number left out on purpose | U1 | SCALED |
| Foot, outline | 203 mm at the middle, barrel-shaped; from 20 mm behind the bezel to 34 mm before the rear edge | U4 and U5 against the length of the side cover; clean front ends U1 | SCALED |
| Hook slots under the foot | four at even distances along the cover side, y 397, 281, 169 and 60 mm; the same four mirrored on the other side | U4 | cover side SCALED; other side ESTIMATE, outside the picture |
| Foot, underneath | thin shell with ribs and slanted braces; two walled windows, both with a notch in the cover's side, the rear one with a tab, the front one with a slanted step | U4, checked against U2 | SCALED; heights and the half that U4 cuts off ESTIMATE |
| Round pads under the foot | two: on the rear tab, and before the front window. SR p. 14 draws four, one at each corner, but U4 and U2 show only ribs and slots at the corners in view | U4 (`case/pohja-ja-kylki-kyljellaan`), U2 (`case/pohja-jalusta`, `case/pohja-kehys`) | SCALED; which pads a given T500 has ESTIMATE |
| Air grille and bezel intakes underneath | 17 slanted slots across the case floor; five openings in the bezel's lower edge | U4; five also in SR p. 14 | SCALED; the count of slots beyond the picture's edge ESTIMATE |
| Steel floor | bare steel with two pressed beads | U2, U4 | places of the beads ESTIMATE |
| Label under the tower | 74 x 70 mm, white, upright with the cover's side up; wording as far as it can be read; no serial number, date or tag | U2, U4 | size SCALED; layout partly ESTIMATE |
| Inside | bare steel box; walls only. The closed model is solid behind its skin, `--case` and `--open` build it hollow | U1, U3 | ESTIMATE, to be replaced by the interior |
| Monitor, identity | Dell M770, chassis CM2317, June 1999 | rating plate, U1 | read off the plate |
| Monitor front | 410 x 329 mm, opening 327 x 242, top 400 mm above the desk | U1 | SCALED |
| Picture tube | 325 x 244 mm visible (CRT); radius 930 mm, a third of that curve top to bottom | U1: the tube's lower edge sags 6.6 px and its right edge 2.5 to 3 px in the oblique photo; 900 mm would give 6.8, 1000 mm 6.1 | SCALED |
| Picture on it | 316 x 237 mm | U1 | SCALED |
| Controls | five 8 mm buttons, lamp, 18.6 mm power button, on a set-back strip | U1 | SCALED; symbols partly read, ESTIMATE |
| Monitor depth | 420 mm | none | ESTIMATE |
| Step, plateau, crease, top and rear grille | 31 columns at 7.8 mm, five rows at the rear, blind columns by the middle | U1 | SCALED; how many are blind ESTIMATE |
| Side slits | five low slits | U1, one corner in view | ESTIMATE |
| Rating plate | 140 x 73 mm, full wording and marks, round corners, in a shallow square-cornered recess of the case; the serial label left out | U1 | text read, size and depth ESTIMATE |
| Monitor's mains inlet, cord exit, lower rear | an inlet and a relief low on the back | none | PENDING, stand-ins |
| Swivel base | 228 mm across | U1 | SCALED; underside PENDING |
| Keyboard, identity | Dell QuietKey, UK layout with the euro sign on 4 | U1 | seen |
| Keyboard plan | 462 x 167 mm, keys at 19.05 mm | U1 | SCALED |
| Keyboard heights, slope | 15 mm front, 5.2 degrees, 10 mm caps that start 3.2 mm below the case's face; walls of the wells in the case's colour | U1 (`keyboard/quietkey-vasen`), U2 at an angle | ESTIMATE |
| Rear sheet | galvanised, pale grey with soft clouds: a tile made by the code | U1, and U3's empty case for the tone | tone by eye; the clouds invented |
| Modem's line socket | contacts below, latch notch above | U1 (`ports/taka-kortit`) | SEEN |
| Keyboard underside | beige lower shell inset below a seam, raised rear section, folded feet, two 11.6 mm and two 60 x 13 mm rubber pads, cord channel, four screws, 70 x 55 mm label without numbers | KQ. It is a US board; the underside of the UK board modelled was not seen | plan SCALED from KQ, heights ESTIMATE; for the UK board PENDING |
| Mouse, identity | print reads only "Microsoft"; the body with a grey wheel is the one sold as IntelliMouse. The label underneath was not seen, so no version is claimed | U1 | ESTIMATE |
| Undersides of mouse and monitor | plain, in the colour of the case | none | PENDING |
| Mouse wheel | crowned, in a rounded opening 7 to 20 mm behind the nose, in a shallow oval dish | U1 (`keyboard/quietkey-ja-hiiri`), by the strips of shell before and behind it | SCALED; depth of the dish ESTIMATE |
| Mouse joints | seam behind the buttons, down both flanks to the joint of upper and lower shell; split between the buttons before and behind the wheel | U1 (`logos/dell-kilpi-tarrat` shows the right flank) | SCALED; height of the joint and the left flank ESTIMATE |
| "Microsoft" on the mouse | the wordmark of 1987 to 2012, 20.5 mm wide | outline traced from Wikimedia Commons, `Microsoft logo (1987).svg`; place and width U1 | traced, SCALED |
| Mouse size | 115 x 66 x 40 mm | IM | MEASURED for the IntelliMouse; outline SCALED, side profile ESTIMATE |
| Keyboard and mouse plugs | purple stepped, green smooth, both PS/2 | U1 | SCALED |
| Video plug and ferrite | blue HD-15 with thumbscrews, white bead | U1 | shape SCALED; bead's distance from the plug ESTIMATE |
| Places on the desk | tower on the left, so that the side that opens is free; U1 has it on the right | layout | decision |
| Loudspeakers, mains cords, CD writer of the photos | left out | | decision |
| Colours | warm light grey, white and grey keys | U1 in daylight | SCALED by eye |

## Lamps and parts that open

Names as in `xpst_live.py` and `live_parts.json`. "Lit" is the colour given to the hall; all lamps are drawn unlit.
SR p. 7 (page of the PDF) draws and names the lamps of the front and the rear, without colours; p. 2 explains the diagnostic lamps.
U1 was filmed both off and running, so its lamps are seen in both states. SU = another T500, `muut-lahteet-2026-12-22/xpst/kotelo-edesta-logo-01.jpg`.

| Lamp | Place | Meaning | Lit colour |
|---|---|---|---|
| `lamp_power` | the bar in the power button. Unlit it is dark grey: U1 (`case/etu-alaosa`), U2, U5, SU | computer on: SR p. 7 | yellow-green, SEEN lit in U1 (`case/virtakytkin-ja-levykeasema`); tone taken from there |
| `lamp_hd` | hole between power and reset, beside the disk sign: U1, U2, U5; unlit nearly black | hard-disk access: SR p. 7 | not seen lit; the power lamp's yellow-green is an ESTIMATE |
| `lamp_fd0` | hole under the diskette slot, on the left: U1, U2, U5; unlit nearly black | diskette access: SR p. 7 | not seen lit; yellow-green ESTIMATE |
| `lamp_cd` | grey window between volume wheel and eject button: U2 | drive busy: ESTIMATE, no source for this drive | not seen lit; green ESTIMATE |
| `lamp_diag_0` to `_3` | four round lamps A, B, C, D at the **rear**, above the audio sockets, from the left: U1 (`ports/taka-liittimet-yla`, `-lahi`), SR p. 7; unlit dark grey | flash during the self-test, all green once the system has started, a code of green, yellow and off after a fault: SR p. 2 | green, `amber` = yellow: SR p. 2; tones and depth of the holes ESTIMATE |
| `lamp_monitor` | left of the display's power button: U1; dark when off (`case/etu-ja-kylki`) | display on | yellow-green, SEEN lit in U1 (`monitor/naytto-etu`). A second colour for power saving was found in no source and is not claimed |
| `lamp_num`, `lamp_caps`, `lamp_scroll` | bars above the printed names: U1; grey when off | the printed names | Num Lock SEEN lit, yellow-green, in U1 (`keyboard/quietkey-oikea-ja-hiiri`); the other two alike, ESTIMATE |

| Part | How it opens | Source | Status |
|---|---|---|---|
| Front door | **there is none**; the bezel comes off only when the case is opened | U1, U2, U5, SU; SR p. 7 | SEEN |
| `tray_cd` | front and tray come 122 mm straight out in 1.6 s; dark tray with hollows for discs of 120 and 80 mm | front SEEN shut in U2; no photo of an open one | travel, time, tray, its colour and the inside ESTIMATE |
| Gap round the tray's front | dark, as the opening now goes right through; before, the drive's face showed in it | U2 (`drives/etu-asemat-b`) | SEEN |
| `button_cd` | goes in 1.2 mm, works the tray | place U2 | travel ESTIMATE |
| `flap_fd0` | pale flap with two cut corners, turns inwards and up about its upper edge, 84 degrees in 0.25 s; behind it a dark slot 60 mm deep with two rails | flap SEEN shut in U1, U2, U5, SU | hinge, angle, thickness of 1.2 mm and the inside ESTIMATE |
| `button_fd0` | goes in 2 mm; it belongs to the diskette and works no part | place U1 | travel ESTIMATE |

## Inside

Code: `xpst_open.py` (parts, steps), `xpst_metal.py` (case, supply, cooling, drives), `xpst_plastic.py` (card guide, beam, cables), `xpst_boards.py`, `xpst_layout.py` (places), `xpst_inart.py` (print).
Short names as above, and R4 = `CX70MWpo7jw` (an XPS R400 with nearly the same system board), K7 = `k7DFOExcAQs` (fan and heat sink), MAN = the drawings of Dell's owner's manual.
The set-up is U1's. Where U1 does not show a part, U5 or U2 is used; the T700r (U4) only for the case and the label of the supply. The maker of the graphics chip is not proven, so no name stands on it.
The board looks like an Intel SE440BX board made for Dell. No frame shows its name, so the model does not carry one.

| Item | Modelled | Unit it comes from | Status |
|---|---|---|---|
| Order of the steps | cover, beam, bezel, cables, supply, cards, duct, drives, guide, board, processor | MAN; U1 without its bezel | drawn in the manual; sideways paths simplified |
| Fixed side, floor | zinc sheet with beads, square holes, a field of round holes, pale cable clips | U1, U5, empty case of U3 | larger holes SCALED about 4 mm, small ones ESTIMATE |
| Front of the frame behind the bezel | plain sheet with an opening for the button board | none, request sent | ESTIMATE |
| Support beam | row of holes, long dimple, warning pressed upside down | U5 square-on | SCALED 2 mm |
| Drive cage | side with slots, latches, "ALIGN", "HDD", "FDD"; one drive on top, two bays empty | U1, U5 | near side SCALED 2 mm; far side ESTIMATE |
| Power supply | 150 x 139 x 86 mm; twelve slots, checker's stamp without its date | U1 | side SCALED; front end ESTIMATE; label's place and layout after U4 |
| Air duct | black hood with cut corners | U1, U5; loose in U3 | outline SCALED 3 mm; inside ESTIMATE |
| Fan | 92 mm, wire guard, label at the rear | K7, U1, U3 | SCALED; housing towards the rear panel shortened, ESTIMATE |
| Sound lead, last 5 cm at the board | runs up to 6 mm further from the rear lip than first drawn, so that it can be drawn out past the lip | changed for the motion, not after a photo | ESTIMATE |
| System board | 304.8 x 196.9 mm; Slot 1, 3 DIMM, AGP, 5 PCI, 1 ISA, Intel 440BX and PIIX4E, SMSC controller, sound on the board | R4 and U5 square-on, U4 close up; scaled by the seven ATX screw holes | places of large parts SCALED about 1.5 mm; heights and small parts ESTIMATE |
| Slot under the board's last PCI slot | ISA, which the R400 also has | U5 | SEEN |
| Solder side of the board | pins of the parts in place, tracks invented | none, request sent | ESTIMATE |
| Processor | SECC2 cartridge, folded fins in three groups, two black clips | K7, U5; words of the edge label U4 and Intel's form | SCALED 2 mm |
| Processor bracket | two uprights with two brass nuts each | U3, U5, R4 | SCALED 3 mm |
| Memory | two modules in three sockets | U5; U1 shows the sockets only in part | places SCALED, print invented |
| Graphics card | AGP, bare upper side with a sticker | U1; component side after the green card of U3 with its black heat sink | upper side SCALED; component side ESTIMATE |
| Modem card | black line module with its label, bar code sticker without number, green plug | U1 | upper side SCALED 3 mm; other side ESTIMATE, request sent |
| DVD-ROM drive | cream rear plate, plugs in the order sound, ribbon, power | rear U1 (its replacement drive), front the closed model's; labels in own words | rear SCALED by eye; underside ESTIMATE |
| Diskette drive, empty bracket | in place | U1, U5 | near sides SCALED 2 mm; undersides ESTIMATE |
| Hard drive | 3.5-inch drive on edge behind the front, its circuit board to the front | place U1, U5 and MAN; 13.6 GB from U1's screen (13 029 MB) | size by the standard; circuit board and label ESTIMATE |
| Card guide | cream moulding: seat of the diskette drive, pocket of the disk, pointed windows between the slots, button board with its ribbon | U1, U5, U3, MAN | near side SCALED 3 mm; far side and front ESTIMATE |
| Cables | "CD2", "HD1" and diskette ribbons, brown sound lead with black ends, two board plugs | U1 | courses simplified, fewer wires than in the machine |
