# Xerox 6085 / 1186: what each detail is modelled from

Code: `model.py`, `unit.py`, `rear.py`, `monitor.py`, `kbd.py`, `art.py`.
The photos in `open-sources-2026-12-22/xdr6085/` are private references for comparison only: neither in this repo nor on any page. Short names:
G1 = `spa/public/posters/daybreak/gallery/01-xeroxworkstation.webp` (William Ward, CC BY 2.0): the main reference, one whole set.
G3 = `.../03-tsd-xerox-8010-kol.webp` (Dresden; same processor, but a later display and mouse that are NOT used).
R = `kotelo-takaa-1.jpg` (rear of a 6085), P = `muu-takapaneeli-kilpi.jpg` (type label and power supply), J = `naytto-edesta-2-kehys-jalka.jpg` (DigiBarn 1186 display and pedestal),
K = `nappaimisto-ylhaalta-1.jpg` (1186 keyboard from above), KB = `nappaimisto-alta-1.jpg`, B = `naytto-edesta-1-esite-nappaimisto-hiiri.jpg` (1985 brochure; shows the 15-inch display of the same family).
SM = Xerox 700P05710, "6085 PCS Service Manual", October 1988 (bitsavers.org, pdf/xerox/6085/service).
MEASURED = printed in a document or a connector standard; SCALED = measured in a photo; ESTIMATE = no source shows it well enough; PENDING n = photo request n.

Which display? SM lists a 15-inch one (381 mm wide, 356 high, picture 11 x 8.7 in) and a 19-inch one (482 x 471 x 408 mm, 15.2 x 11.6 in). The camera of G1 was solved from
twelve points of the keyboard (483 mm wide); in that frame the bezel is 480-492 mm wide, its top is 471-484 mm above the table and the glass is 384-389 x 294 mm. It is the 19-inch display.

| Item | Modelled | Source | Status |
|---|---|---|---|
| Processor, outside | body 241 mm wide, base 297 mm, 533 mm high, 317 mm deep | SM 6-2 (533, 297, 317); body 9.5 in brochure p. 2; base/body ratio checked in G1 and G3 | MEASURED |
| Front cover | z 33 to 474 mm, 7 bands with 6 grooves at 34.4 mm | G3, G1 | SCALED; groove depth ESTIMATE |
| Top cover | 59 mm high, 6 grooves front to back, front chamfer, sloped shoulder down to the side covers, recessed ledge with two slits above the front cover | G3, G1; outline SM PL 5.1 | SCALED |
| Side covers | plain, 3 mm, top edge at 472 mm, sloping skirt to the base; the top cover's own sides are smooth in G1 and G3 | G3, G1; SM PL 5.1 | SCALED; the ribs of the skirt are only in the drawing: PENDING 126 |
| Base rail | five front segments, middle one set back, front face 9.6 mm high, a shelf sloping up behind it | G1 (about 10 mm at the scale of the 297 mm base), G3 | SCALED, dark in G1: plus or minus 2 mm |
| Switch module | second band: 34 x 57 mm, logo 23.5 mm wide, rocker 25 x 19 mm with I and O, "B Reset", red button 10 x 6 mm | G3 | SCALED; logo traced from B and K |
| Power light | 7 x 1.6 mm lens in the upper of two grooves, under the right end of the rocker; see "Lamps" | G1 (lit); G3 and `kotelo-edesta-TSD-6085-I-commons.jpg` are switched off and show only the grooves | SCALED |
| Rear card plates | five at 25.4 mm (one inch), 23.5 mm wide, outlined C1 to C5, round thumbscrews with a bright knurled edge and a black slotted top, copper finger stock between | R, V, W: against the standard connectors the pitch measures 26.6 mm in V and 24.4 to 25.8 mm in W | SCALED; earlier 30 mm from SM fig. 18 was wrong |
| C1 (DCM) "Display" | DA-15 male, posts 33.3 mm apart | R; connector standard | SCALED + MEASURED |
| C2 (MEB), C5 (PCE) | blank plates | R | SCALED |
| C3 (MPB) "Bus Extender" | DB-25 size shell with two gilt contact rows | R (blurred: the contacts cannot be counted) | SCALED, contact count ESTIMATE |
| C4 (IOP) "Enet" | DA-15 female with slide latch | R | SCALED + MEASURED |
| C4 "Floppy" | DC-37 female, posts 63.5 mm | R | SCALED + MEASURED |
| C4 "Key'bd" | DE-9 female, posts 25 mm | R, P | SCALED + MEASURED |
| C4 "Comm DTE", "Printer DCE" | DB-25 female, posts 47 mm, 66.5 mm apart | R, W | SCALED + MEASURED |
| Card labels | 21 x 29 mm: letter grid, card name, "P/N", figure grid | R | SCALED; the part numbers are not drawn |
| Vent above the cards | 17 open, leaning dark fins over a bright edge | V | SCALED |
| Rear cover | colour about 0.65 of the brightness of the card plates; two tabs with arrows; closed block of six raised ribs; under it a moulded pocket with back wall, slanted right wall, sloping floor and an opening at the left; four open louvres with a cross bar set back; two raised, bevelled panels 5 mm apart; cord notch | R; arrows, notch and heights SM fig. 25-29 | SCALED (ribs, louvres, pocket, panels), depth of the pocket ESTIMATE; tabs and notch ESTIMATE, PENDING 124 |
| Colours, second look | dark panels #645a5f and light plastic #cbc4ae, dark keys #82807f, legends blue (38, 38, 82) instead of near black, card labels greyer | `nappaimisto-ylhaalta-1.jpg`, `nappaimisto-vasen-ryhma-lahikuva-bitsavers.jpg`, `kotelo-takaa-1.jpg`, `sisus-korttikehikko-takaa-liittimet-bitsavers-2.jpg` | ratios SCALED by eye; the light of the photos is unknown |
| Rear cover, corrected after V | ribs of the closed block and louvres at one spacing of 8.6 mm, open at the top edge; the two tabs, 16.6 x 11 mm, stand above the cover in front of a bright flange; the whole cover 95 mm wide | V | SCALED |
| Cable clamp, intake retainer | bar with one thumbscrew; finned strip with two screws | SM fig. 29-31, PL 5.1 | ESTIMATE, PENDING 124 |
| Type label | 30 x 118 mm strip beside C5, wording as printed; no serial number | P | SCALED, stand-in Helvetica; lower FCC lines not legible, left out |
| Power supply face | 4-pin and 6-pin sockets, white fuse cap, 7 x 14 holes, display outlet, voltage switch "115V", mains inlet, fuse warning, C6, thumbscrew; below it the disk's plate with its thumbscrew | P; places SM 7-3 | ESTIMATE from the drawing, PENDING 125 |
| Display, outside | 482 x 471 x 408 mm; leaning back 8 degrees, turned 4.5 degrees to the keyboard, its pedestal 7.3 | SM 6-2; lean and turn fitted to eight corners in G1 with two solutions of the camera (lean 6 to 8.5, turn 3.3 to 5); front corners of the pedestal in G1 (7.8 to 8.4): the head is swivelled on its foot | MEASURED; pose SCALED |
| Display front | cream edge 13.5 mm, flat mauve ring 12.5 mm, sharp inner edge, funnel to the glass | G1, J | SCALED |
| Glass, visible outline | 386 x 294 mm, corner radius 5 | G1 (upper corners nearly square, lower right about 5 to 6 mm); picture 15.2 x 11.6 in = 386 x 295 in SM | SCALED |
| Glass, curvature | one sphere, radius 1050 mm (range 900 to 1200): sag of the straight menu bar and of the lower glass edge in G1, camera solved from the keyboard | G1 | SCALED |
| Lit picture | 383 x 286 mm, corners 5 mm, drawn on the curved glass itself; the height follows the 1152 x 861 square dots, so 4 mm of dark glass is left above and below | G1, J; daybreak emulator | SCALED |
| Screen picture | `screen.webp`, written by the art step: the whole of `spa/public/posters/daybreak/desktop.webp`, which no longer has the emulator's tool bar and status line; not scaled, not stretched | the museum's own still | 1152 x 861 |
| Display rear | joint behind the bezel, row of vent slots, funnel, rear box with ribbed top and slanted grille, brightness knob low on the right | SM fig. 34 and 20 (drawn for the 15-inch one), B for the joint and the step | ESTIMATE, PENDING 123 |
| Pedestal | 312 mm wide, 40 mm high, two layers with a joint, ribbed round feet, swivel | G1, J (front), B (depth, feet) | SCALED; depth ESTIMATE |
| Keyboard socket and plug | 5-pin DIN at the right side of the pedestal | SM fig. 17, G1 | drawing: PENDING 127 |
| Keyboard | 483 x 190 x 32 mm, 11 degrees with the feet out | SM 6-2; G1 fits 11 degrees best | MEASURED |
| Keys, legends, function strip | 84 keys at 19.05 mm, ten ribbed dark brown function keys, legends solid dark navy with heavier colon, semicolon, comma and full stop, paper strip F1 CENTER to F10 LOOKS, grey XEROX | K (the 1186's own keyboard), layout checked in G1 | SCALED; the F9 cap missing in K is restored |
| Mouse | 57 x 95 x 31.8 mm: thin base strip, sides and palm end sloping from 7 mm up to a level top, palm end 13 mm deep, two dark buttons, cord from the front | size SM 6-2; shape B, G1 | MEASURED; slopes SCALED |
| Mouse pad | letter-size sheet 216 x 279 mm, white margin, fine dots | G1 | SCALED, matches US Letter; dot pitch ESTIMATE |
| Coiled cord | grey hood with a ribbed latch at each side, 139 mm left of the middle of the keyboard's rear; short lead; close-wound coil 17 mm thick of 5.2 mm cord, lying free between keyboard and display to the pedestal's right front corner; lead up to the socket | hood, thickness, winding K and `nappaimisto-avattu-1.jpg`; route G1 through the solved camera | SCALED |
| Rear cables | display cable to C1, keyboard cable to C4, display and mains cords through the notch, under the clamp | SM fig. 25-31 | routes from the drawings; plugs ESTIMATE, also the three-pin 115 V wall plug at the end of the mains cord |

Left out: the modem and stickers in G1 (not part of the machine), and the disk drive units that stand on top of the processor in G3: an option, absent in G1.

## Lamps

SM as above; the pages are 1-4 (first actions), 2-2 and 2-5 (RAP 1 and 3) and 7-2 (theory).

| Item | What it is | Source | Status |
|---|---|---|---|
| `lamp_power` | green "Power Normal Indicator LED on the front of the processor": lit while all voltages of the supply are within range | SM page 1-4 and section 7; place G1 | place SCALED, meaning from document |
| Colour lit | #c6f23c | G1: yellow-green | SEEN, a small and overexposed spot |
| Colour dark | #1c1a14, as dark as the groove | the photos of the machine switched off show no window | SCALED |
| Height of the lens | 1.6 mm, the whole groove; before December 2026 it was a lit window 3.8 mm high, which was the glow in G1 | grooves in the TSD photo, 13 px/mm | ESTIMATE |
| Three red pre-boot lamps | cycle for up to 10 seconds after a start or B Reset and are then off | SM RAP 3 | NOT modelled: they sit on the same small board under the switch, but no photo shows them lit and SM does not say where |
| Display | no lamp in G1 and J | G1, J | SEEN; the later display in G3 is another one |
| Keyboard | no lamps; none on its circuit board either | K, KO | SEEN |
| Parts that open by hand | none: covers need a screwdriver, the diskette unit is a box of its own and not part of this set | SM REP 4.1 to 4.6 | SEEN |

## Views that match a photo

| View | Photo |
|---|---|
| ref_koko | G1, whole |
| ref_naytto | G1, display |
| ref_edusta | G3, processor front with the switch |
| ref_jalusta | G3, foot of the processor |
| ref_takaa | `open-sources-2026-12-22/xdr6085/kotelo-takaa-1.jpg` |
| ref_nappaimisto | `open-sources-2026-12-22/xdr6085/nappaimisto-ylhaalta-1.jpg` |
| ref_jalka | `open-sources-2026-12-22/xdr6085/naytto-edesta-2-kehys-jalka.jpg` |
| ref_kilpi | `open-sources-2026-12-22/xdr6085/muu-takapaneeli-kilpi.jpg` (rear cover opened: `auki`) |

## Inside

**V**, **W** = `cards_1` and `cards2`, two straight photos of a 6085-2's rear (upper and lower half), **A** = scan of the disk interface board 140E01890, all from the Xerox 6085 folder of
bitsavers.org, looked at only. **SM** = service manual 700P05710 (Oct 88), **PS** = Product Support Manual supplement (Oct 85), **TR** = Daybreak Technical Reference Manual (Dec 86), same folder.
No photo of the inside of a 6085 processor was found: requests 301 and 302 PENDING. Board layouts come from the manuals' line drawings; parts of boards that no drawing shows are filled with plain chips.
Cards are described from their component side, which faces the power supply: the drawings show the rear plate at the left and the top edge up.

| Item | What is modelled | Source | Class |
|---|---|---|---|
| Order of the steps | rear cover, clamp, fan tray, supply, disk, cards, front, sides, top, shield, backplane; then the chips that are moved to a new card C4 | SM REP 4.1 to 4.16 | the manual's order; the side covers' tilt and all distances ESTIMATE |
| Card size | 276.9 x 406.4 mm (10.9 x 16 in); fits between the plates and the backplane to 1 mm | TR 1-3 | MEASURED |
| Colour of the boards | green, grey-white print | A (the only board seen in colour) | ESTIMATE for all others |
| Card C4, I/O processor (B2) | about 90 chips, oscillators, resistors, chip carrier and connectors in the drawings: top and middle of the rear half, lower front corner | PS fig. 4-9A, 4-10A, 4-11 at 4.55 and 5.5 px/mm; the drawings' connectors fall on the rear plate's own within 2 mm | SCALED; types of the chips ESTIMATE (80186 and 2 PROM sets named in TR, PS); upper front half and lower rear corner ESTIMATE |
| Card C2, memory | five rows of 18 socketed 16-pin chips MB81256, small capacitors, resistor rows, seven drivers | PS fig. 4-12, U numbers as printed; type of chip from TR app. B | SCALED; the rest of the board ESTIMATE |
| Card C3, Mesa processor | rows 14.7 mm apart, 34 mm along; two rows of six socketed store chips MMB8168-55; about 160 chips | PS fig. 4-13, TR app. B, "about 160 chips" SM | first six rows SCALED, going on alike below: ESTIMATE; places of four 2901C and two gate arrays ESTIMATE |
| Card C1, display and memory | 54 chips MB81256, display controller, two gate arrays, drivers | numbers from TR app. B | all places ESTIMATE |
| C5 | bare stiffener with guide strip and bracket, no option board | SM fig. 26 | SCALED by the drawing's proportions |
| Shields on the solder side | plain folded sheet | SM fig. of finger stock | ESTIMATE |
| Card connectors | 165 contacts at the upper front edge, 96 at the lower one, three rows | TR fig. 1.2 to 1.4 | MEASURED by the pitch 2.54 mm; housings ESTIMATE |
| Backplane | cut corner for the switch module, eleven rows of pins, two fan sockets, stiffening bar, eight screws and the ninth that stays | SM fig. 6, PS fig. 4-6, names J1 to J12 from TR fig. 1.2 | SCALED in height, across set to the slots; tracks between the rows ESTIMATE |
| Backplane shield | sheet with the cut corner and seven holes | SM PL 5.3 item 19 | SCALED; "if there is one" |
| Power supply | closed case; plug straight into the backplane; lip | SM 7-3, REP 4.8 (cover must stay on) | face see above; depth, side holes, plug ESTIMATE |
| Rigid disk | half-height 5 1/4-inch drive, 41.4 x 146 x 203 mm, in a sheet carrier | SM REP 4.10, 10 to 80 MB | size by the standard; look of the drive and carrier ESTIMATE, label is plain wording |
| Disk interface board | 155 x 26.5 mm, two flat cables with a blue edge and black edge plugs, brown 96-way connector, orange, violet, yellow, black and green leads | A at 6.2 px/mm | SCALED; folded shorter than on the scan |
| Fan tray | sheet tray, three 92 mm fans with 7 blades, stepped rear lip, plug and short wires | PS fig. 7-8, SM fig. 4 | SCALED by the drawing's proportions; heights ESTIMATE |
| Cage | walls, dividers, floor, slotted deck, hood, guides | SM PL 5.3 (outline only) | ESTIMATE |

Closed model changed at the same time, because of V and W: pitch and width of the cards, width and ribs of the rear cover, tabs and flange, vent fins, thumbscrews, "DCE", fuse cap.

## Inside the keyboard

Code: `keyboard.py`, `keyboard_inside.py`, `keyboard_art.py`. **KO** = `nappaimisto-avattu-1.jpg`, the opened keyboard straight from above, 7.85 px/mm by the case's 483 mm and by the
pin rows of the 40-pin chip; KB = its underside; K = from above, closed. No service text on opening the keyboard was found.

| Item | What is modelled | Source | Class |
|---|---|---|---|
| Order of the steps | cord, top cover, key plate with board, keycaps, function keys, wheels | KO, KB: slots with catches along the edge, no screws to be seen | ESTIMATE, likewise all distances |
| Shells | lower one with a ledge all round, four slots in front, troughs along the rear, wall open at the cord, ledge open at the mouse socket | KO | places SCALED; height of the joint, wall thickness, flat floor, posts ESTIMATE |
| Slots seen from below | not on the outside: the closed model's flat underside is kept | KB shows them | left out |
| Key plate | black sheet with cut rear corners, two openings with light catches, one round hole, six rivets | KO | SCALED; thickness and height ESTIMATE |
| Circuit board | amber, 368 mm wide; the strip behind the plate with every part in its place | KO | strip SCALED; its extent under the plate and the solder side ESTIMATE |
| Chips | AM26LS31PC, SN74154N, SN74LS03N, 7801 64H101, D8048HC 291 | KO, as printed; no date codes | SCALED |
| Resistors, capacitors, links | 18 resistors, 2 electrolytic, 11 ceramic, 2 blue capacitors, blue slab, black strip, 19 wire links | KO | places SCALED; colour bands read as well as the photo allows |
| Cord socket | tin-plated shell 17.4 x 26 mm with spring and two windows | KO | SCALED; its height and the notch in the board ESTIMATE |
| Mouse socket | black modular socket, 20 x 18 mm, two rows of four contacts | KO | SCALED; height ESTIMATE; the mouse's cord is not part of this unit |
| Switches | black housings, green stems | KO: one function key has lost its cap and shows a green stem | that one SCALED, all others by analogy ESTIMATE |
| Thumb wheels | clear plastic, 39 mm, four clips over the rim, made opaque here | KO, KB | SCALED; heights ESTIMATE |
| Feet | under the wheels, at 208 and 211 mm from the middle, 156 mm from the front | KO, KB | SCALED; the closed model still has them at 205 and 168 mm, hidden under the case |

The closed model's group `desk` was split for this: the keyboard is now the group `keyboard`, mouse and pad stay in `desk`. No shape was changed.
