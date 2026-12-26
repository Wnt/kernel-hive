# IBM PC 300PL type 6862 with the G42 display: what each detail is modelled from

Code: `pc300pl.py`, `pc300pl_live.py`, `pc300pl_case.py`, `pc300pl_rear.py`, `pc300pl_monitor.py`, `pc300pl_input.py`, `pc300pl_legends.py`, `pc300pl_art.py`.
Seller photos are private references for comparison only: neither in this repo nor on any page.
Short names: A = `ebay-2026-12-22/ibm-pc300pl/158112613172` (all sides, inside; plastic badly yellowed), B = `.../267801798973` (straight front and rear, true colour),
M = `.../287687017715` (G42 display), K = `.../407355730372` (KB-7953). UM = IBM's user guide for types 6862/6892 (rear ports p. 14, size p. 18, ScrollPoint p. 37-38). AD = IBM's announcement sheet for the 6862.
V = `video-frames/pc300pl`: V/6862 a second 6862 (its rear agrees with A and B part for part), V/6562 the earlier Pentium MMX type. The 6562 has the same case, lock, strips and connector kinds, but two audio jacks instead of three,
no riser window, a second D-sub knock-out and audio sockets in the blue bar; nothing was taken from it where the two differ.
Type: the listings say 6562, but both rating labels (A/11, B/04) print MACHINE TYPE 6862, so the 6862 is modelled.
MEASURED = printed in a document or a connector standard; SCALED = measured in a photo through a fitted camera; ESTIMATE = no source shows it well enough.

| Item | Modelled | Source | Status |
|---|---|---|---|
| Computer, outside | 450 x 450 x 128 mm | AD; UM p. 18 gives 440 mm deep | MEASURED |
| Ribbed front | 75 vertical ribs, pitch 6.0 mm, 3 wide, 3 deep; plain lip at the foot; split at x = -107 | B/01, A/04 | SCALED; rib depth ESTIMATE |
| Left module | 96 mm wide, 8 mm lower than the lid; its 16 ribs turn over the top edge and run back | B/01, B/05, A/03 | SCALED |
| Left side | 19 horizontal ribs, three groups of 4 x 14 vent dashes (two near the rear, one near the front) | A/05 | SCALED |
| Front vents | 21 slots at the foot of the grooves, x -204..-85 | A/03, A/04, B/01 | SCALED |
| Lid | front edge follows the bow of the bezels, 22.5 mm behind them; two rear tabs, moulded 30 mm square | B/05, A/06, A/09 | SCALED |
| Right side | plain wall down to 28 mm, then a band with 5 ribs set in 4 mm | A/09 | SCALED |
| Bezel bow | y = -(16.5 - 0.000335 (x - 33)^2) mm | B/01, B/05 | SCALED |
| Diskette bezel | 180 x 59 mm; recess with one long curve at the lower left, slot 93.5 x 9 mm, raised block with the button | B/02, V/6862 | SCALED; recess depth ESTIMATE |
| Eject button | blue, 9 mm, in a round dimple | B/02 | SCALED |
| Diskette lamp | hole with a metal rim, 4 mm | B/02 | SCALED |
| CD-ROM bezel | 175 x 59 mm, funnel to a 148 x 42 mm drive front | B/01, A/04 | SCALED; recess depth ESTIMATE |
| CD-ROM drive front | tray door, "32X MAX", headphone jack and sign, volume wheel and wedge, Compact Disc mark, grey-violet lamp, pinhole, two buttons with their signs | B/01, B/03 (the drive in B); signs also V/6862 | SCALED |
| Blank bezel and wing | 175 x 40.5 mm; sloping facet down to the ribs | B/01, B/02, A/04 | SCALED |
| Blue bar | 146 x 18 mm, faint fold 7.5 mm (two fifths) above the lower edge, left corner rounded, right end square, "Personal Computer 300PL" across the fold | B/02, A/03, A/04, V/6862 | SCALED, fold +-1 mm; Bodoni as stand-in for IBM's Bodoni |
| Badge | IBM eight bars, raised, blue-violet, 28 x 11.7 mm | B/02 | SCALED, traced bars |
| Power button | white, 14 mm, in a 20 mm conical ring | B/01 | SCALED |
| Lamps and signs | raised power sign (closed ring with a stroke through its top), disk sign (cylinder) and network sign, a 2 mm hole beside each | A/03, B/01 | SCALED |
| Intel Inside sticker | 19 x 24 mm, silver, violet corner, hand-lettered "intel inside" in its swirl, "pentium", red-pink "II" | B/01, A/04; lettering V/6562 | SCALED, drawn as strokes |
| Windows sticker | 17 x 20 mm at the front left of the lid | B/05 | SCALED, drawn, simplified |
| Rear sheet | 436 mm wide, 2 mm under the lid, steps down 10 mm at the left module; painted-looking zinc grey | B/06, A/06 | SCALED, height +-1 mm |
| Fan grille | stamped, twelve-sided opening of 99 mm with narrow even outer gaps, hub plate, two inner rings, 8 spokes | B/06, A/06 | SCALED |
| Supply plate | one raised outline with the ring round the grille; red voltage slide switch, two small screws and a third half under the sheet, 4 black hex screws with a slot | B/06, A/06, A/07 | SCALED; height of the relief ESTIMATE |
| Mains inlet | IEC C14, black flange 32 x 25 mm, cut corners at the top, middle blade highest; left empty | B/06, A/06; blade sizes IEC 60320 | SCALED + MEASURED |
| Expansion slots | four horizontal places at 20.3 mm in a recess, all with blank covers, a rail with finger holes over the lower three; in A a modem sits in the uppermost, left out here | B/06, A/06, A/07, V/6862 | SCALED; recess depth ESTIMATE |
| Bright plated parts | port plate, slot covers and riser covers brighter and glossier than the zinc sheet | A/08 (plate about 227, sheet about 120-136), B/06, V/6862 | tone by eye |
| Knock-outs | two round, one D-sub with two screw holes, one square hole row | A/08 | SCALED |
| Cover lock | 14 mm cylinder in a 24 mm bell collar, vertical keyway, stamped open and closed padlocks | A/08 | SCALED |
| Riser window | 43 x 45 mm with two upright blank covers | A/08 | SCALED; depth ESTIMATE |
| Microphone, line in, line out | three 3.5 mm jacks, black collars 8.4 mm | the 6862 itself: A/07, B/06 and V/6862 show three (the 6562 has two); order UM p. 14 | SCALED |
| Ethernet | RJ-45, 8 contacts, latch at the top edge side as in the photo, yellow lamp left, green right | A/07; UM p. 14 | SCALED + standard |
| Parallel | DB-25 female, 25 holes, jack posts 47.0 mm apart | A/07 | SCALED + standard |
| USB 1, USB 2 | stacked pair of type A sockets | A/07, A/08 | SCALED + standard |
| Serial 1, serial 2 | two DE-9 male, 9 pins, jack posts 25.0 mm apart | A/08 | SCALED + standard |
| Mouse, keyboard | two 6-pin mini-DIN sockets, mouse above | A/08 | SCALED + standard |
| Monitor port | HD-15 female, blue, 15 holes in three rows | A/08 | SCALED + standard |
| Port strips | beige label strips with IBM's port signs; mouse on green, keyboard on grey | A/07, A/08 | SCALED, signs drawn |
| Rating label | 94 x 38.5 mm underneath, main lines only; serial number and dates left out | B/04, A/10 | SCALED |
| Drives in the open case | plain bodies: CD-ROM 146 x 194 x 41 mm, diskette 101.6 x 146 x 25.4 mm, no labels | places A/12, B/03; widths by drive standard | depth ESTIMATE |
| Front wall of the chassis | plain sheet; the vent field and the frames round the drives seen on V/6562 are not modelled | V/6562 | simplified |
| How it opens | cover up 320 mm and forward 52 on one slanted line, checked in the build against every chassis part; the display stands on it and rides along with its cords | latches at the rear edge B/03; no photo of the cover in motion | ESTIMATE |
| Feet | four 26 mm rubber feet in dimples, x -142 and 153, 77 and 385 mm from the front | A/10 | SCALED |
| Underside | 24 half-round tabs, 38 small holes (dark patches, not cut), two long embosses | A/10 | SCALED; depth of the embosses ESTIMATE |
| G42, outside | 359 x 367 x 395 mm with the stand | sister types G40/G41 (6542), IBM data, infania.net/misc/pcpartnerinfo/ctstips/5536.html | MEASURED on the sister, taken over for the G42 |
| G42 head | 359 x 325 mm, bezel bowed forward 16 mm | M/02 | SCALED |
| G42 glass, visible outline | 288 x 211 mm, corner radius 6 mm | M/02; the camera fit gave about 282 x 208, set by eye beside the photo | SCALED, +-3 % |
| G42 glass, curvature | sphere, radius 580 mm (the same sideways and up-down) | camera fitted to the oblique M/02: the bend of the picture's edges fits any radius from 480 to 700 mm equally well (6.7 px); 580, the usual one of a 14 in tube, lies in the middle | SCALED, +-20 % |
| G42 lit picture | 274 x 203 mm, black border 7 mm at the sides, 4 mm above and below | M/02 (lit); the camera fit gave 270-273 x 200-203 | SCALED, +-2 % |
| G42 bezel recess | 314 x 209 mm rim, side walls slope 22 mm in | M/02 | SCALED |
| G42 badge | IBM eight bars, 29 mm wide, dark blue | M/02 | SCALED, traced bars |
| G42 controls | 8 lamps with signs (trapezoid, pincushion, height, up-down, sideways, width, brightness, contrast), minus, plus and blue enter in dished hollows, arrows facing each other, 17 mm power button, power lamp | M/01, M/02 | SCALED |
| G42 side | bezel 45 mm, bellied shell, two ribbed boxes that come straight out of the shell with no gap under it, two latch notches | M/03 only, oblique | ESTIMATE of depths. PENDING: request 87 |
| G42 rear | vertical ribs with square vents, label recess, cord recess that ends under the rule before the label's right column, with two dark openings side by side and the collars of the cords, plain foot plate | M/04 (part of the rear) | details SCALED, whole width and height ESTIMATE. PENDING: request 87 |
| G42 top and stand | plain top; low pedestal on an oblong foot | the display in the AD picture (small), which is a sister model, not a G42 | ESTIMATE. PENDING: request 87 |
| G42 rating label | 6540-02N, main lines; serial number and date of manufacture left blank (the photographed ones: 14 October 1997 in M/04, 12 November 1997 in `muut-lahteet-2026-12-22/pc300pl/naytto-g42-subito-3.jpg`) | M/04; the IBM panel at the left end, cut off in M/04, from the same subito photo | SCALED |
| G42 cords | fixed grey mains cord with ribbed relief and Schuko plug; video cord with ferrite and HD-15 plug | M/04, M/05 | SCALED; lengths ESTIMATE |
| KB-7953, outside | 452 x 163 mm | K/01 through the 19.05 mm key pitch | SCALED |
| KB-7953 case | raised main plate over a wider rear plate, stepped at the left rear and at the number pad; level grooves along the rear edge | K/01, K/03; V/keyboard (rear edge, three quarter view) | SCALED; heights ESTIMATE, the side profile frame is blurred and gives no height. PENDING: request 89 |
| Keys | 104 keys, stepped Caps Lock, one-row Enter, US legends with Windows keys, sizes against the key pitch, the same on V/keyboard; bars on F, J and 5 printed, not raised | K/01 | SCALED +-5 %, stand-in Helvetica |
| Keyboard badge and lamps | blue IBM 24.5 mm; three lamps with names | K/01 | SCALED |
| Keyboard cord and plug | grey cord from the right rear, lilac-grey 6-pin mini-DIN plug | K/01, K/02 | SCALED |
| Mouse, outline | IBM ScrollPoint 12J3618 (M-SAM-IBM5), ivory, blue stick: the mouse AD names for the 6862. Width 0.54 of the length, front 0.9 of the full width and bowed 6 mm, nearly half-round tail, buttons to 0.3 and badge at 0.435 of the length, stick 8.8 mm | V/mouse from straight above and with the base up; AD; UM p. 37-38; oldcomputer.info/pc/apmice | SCALED to an assumed length |
| Mouse, size and height | 118 x 64 x 38 mm | nothing in the pictures gives a scale | ESTIMATE. PENDING: request 88 |
| Mains cord of the computer | left out, inlet stands empty | - | choice |
| Far version | rear drawn as one flat plane 10 mm inside the lid's edge, slots, ports and fan as a picture on it | - | simplified |

| View | Photo |
|---|---|
| ref_edesta | B/01 |
| auki_yleis, auki_edesta | A/12, B/03 (inside) |
| logo, levy | B/02 |
| ref_ylhaalta | B/05 |
| ref_takaa | B/06 |
| ref_viisto | A/01 |
| ref_vasen | A/05 |
| ref_oikea | A/09 |
| ref_portit_vasen | A/07 |
| ref_portit_oikea | A/08 |
| ref_naytto | M/02 |
| ref_naytto_kylki | M/03 (turned upright) |
| ref_naytto_kilpi | M/04 |
| ref_nappaimisto | K/01 |
| ref_hiiri | oldcomputer.info ibm41.jpg |
| hiiri_ylhaalta | V/mouse 12j3618-ylhaalta |
| nappaimisto_takaa | V/keyboard takareuna |

## Inside

Set-up: machine B (eBay 267801798973), whose rear and CD-ROM drive are those of the closed model: LG CRD-8322B, Sony MPF920, IBM DPTA-373420, Delta supply, 350 MHz Pentium II with a black heat sink, three memory modules, no cards. Machine A (158112613172) is a second 6862 with the same system board; its Creative modem is left out. V: `video-frames/pc300pl/`, files `sisar6862-*`, a third 6862 with an Astec supply. S: `logos/sisar300pl-kuoren-sisatarra`, the label inside the cover of a 300PL of another type: used only for the outline of the riser card, because its drawing of the system board agrees with the photographed 6862 board.

| Part | Value | Source | Certainty |
|---|---|---|---|
| System board, size | 345.4 x 228.6 mm, NLX | A/13 squared up on the bodies of seven chips (28, 27, 27, 35, 20 x 14 mm and so on); the outline then came out as NLX within 1 mm; B/03 squared up in the same way agrees within 1 mm, 2 mm at the worst | SCALED |
| System board, parts | 7 quad packages, 3 ball grid arrays, 18 small-outline packages, 46 electrolytic capacitors, sockets, coil, regulator, switch block, jumper J9: places in `pc300pl_layout.py` | A/13, B/03 | SCALED, +-1 mm; small resistors and capacitors are fields of the right place and direction, not one by one |
| Chip names | intel 82558B, S3 Trio3D On Board 86C366, CRYSTAL CS4235-KQ, smsc FDC37C673 A7459-AIC, Pulse PE-68515, intel (bridge chip, its lower lines are scratched over), "-10" and JAPAN on the graphics memory, IBM on the BIOS label | A/13, crops at 6 to 10 times | READ. Left blank: date and lot codes, the part number of the memory chips, the rest of the bridge chip and of the BIOS label |
| Chip set | Intel 440BX under its own heat sink | the start-up screen B/07 and the package; the chip itself is covered | INFERENCE |
| Revision of the board | print "BUS FREQUENCY MULTIPLIER", DIMM0-2, J1-J5, J9, U8-U41 as in the photos; no revision letter could be read; the settings in the multiplier table are drawn as dashes | A/13 | READ in part |
| Board under the diskette drive | coil, two power transistors at the front edge, battery | A/13 (first two); battery: S, position ESTIMATE +-10 mm | mixed |
| Tracks | bundles where A/13 shows bundles, the rest filler | A/13 | simplified |
| Solder sides of both boards | plain mask, solder points of the sockets | - | ESTIMATE. PENDING: request 329 |
| Riser card | 254 x 118.5 mm, 3 PCI, 2 ISA, NLX connector in two parts, headers for diskette and IDE 2 at the front end | S scaled by the connectors; V/nousukortti, B/03 for colours and capacitors | SCALED +-4 mm |
| Riser card, back | 20-pin supply connector, IDE 1 | S (drawing), V/virtalahde (the plug) | place SCALED, details ESTIMATE |
| Processor | SECC cartridge, print "80523PY350512PE SL2U3", "COSTA RICA", "FRU - 02K2778", "intel" (the first two digits, 80, are nearly covered by the label), black sink with upright ribs and two clips | B/03, B/07 (348 MHz measured) | SCALED; number of ribs +-2 |
| Memory | three 168-pin modules, 8 chips a side, chips unmarked | B/03 | chip marking left out: not readable |
| Drive cage | folded sheet, turns up about two hex-head bolts at its rear, keyhole hangers for the disk | A/12, A/14, V/levykehikko; heading "Rotating the drive cage" in IBM's "Installing Options in Your Personal Computer" for 6275 and 6862 | SCALED +-5 mm |
| CD-ROM drive, diskette drive | bodies of the closed model; labels set anew without serial numbers and dates | B/03 | SCALED |
| Hard disk | IBM DPTA-373420, 34.2 GB: named by B/07; body of the 3.5 in form | B/07; place under the CD-ROM drive V/runko-edesta | label (its layout, speed and voltages too), board and underside ESTIMATE. PENDING: request 329 |
| Power supply | 147 x 134 x 100 mm, Delta Electronics DPS-145PB; label lines as far as readable: model number and currents are blurred, so uncertain | B/03; vents of the front V/virtalahde (an Astec, so ESTIMATE) | SCALED +-5 mm |
| Front fan | 92 mm Nidec BETA V in a cream holder with a tray for wires | B/03, V/tuuletin | fan SCALED, holder simplified |
| Zinc of the chassis | two tones: #909397 on everything that is hidden while the cover is on, #b0b2b2 on the rear and the underside, in the closed model too (was #a0a3a7, which came out blue-grey and too dark beside B/06 and A/08) | B/03: front rim and centre wall read 0.90 of the CD-ROM drive's top, the shaded left rim 0.74, the lit rear rim 1.1; the model gives 0.87 to 0.95 all round, in even light; A/06, A/08, B/06 for the rear | by eye against the drives |
| Closed rear | sheet darkened from #bcbeba to #a0a3a7 | A/06, A/08, B/06 show a mid-grey sheet, clearly darker than the port plate | by eye beside B/06 |
| Folded rims | rear 14.5 mm with two 26 mm latch cut-outs and bent tongues, a half-round bite and one screw behind the ribbed module; front 14.5 to 17.5 mm; left 10.3 mm, broken over 28 mm; right 5.8 mm inward and 3.6 mm outward, with gaps at the bolt and beside the supply | B/03 (scale 2.9 px/mm, from the 395 mm depth), A/12 | SCALED +-2 mm; left is about 1 mm and right 2 to 3 mm narrower than in the photo, so that board, cage and supply can pass |
| Top of the centre wall | 8.5 mm wide in front, 4 mm beside the riser card, with a lug screwed over the rear rim | B/03 | SCALED +-1 mm |
| Vents of the left side | flat slots 5.6 x 3 mm, 8.45 x 7.1 mm apart, 14 rows, from 13 to 120 mm from the rear, stepped round a pressed-in ramp under the gap of the rim | A/12 from outside, B/03 from inside | SCALED +-5 mm; the slots in the ramp itself are left out, its depth is an ESTIMATE |
| Ledge of the left wall | raised step 14.5 to 17 mm wide along the board, in three lengths, three bent-up tabs, cream corner block | B/03, A/13 | places SCALED +-5 mm, height ESTIMATE |
| Flanges of the drive cage | 9 mm, 13 mm at four ears with dark notches | B/03 | SCALED +-2 mm |
| Front wall | three fields of vents, openings for the drives | V/runko-edesta, V/runko-ritila-edesta | counts READ, sizes ESTIMATE |
| Cables | diskette (blue plug at the riser card), IDE to disk and CD-ROM drive, CD sound, supply leads | B/03, A/12 | ways of the IDE cable and sound lead in the drive bay ESTIMATE |
| Room for the parts to come out | right wall rim flush beside the cage, narrower inward rim beside the supply, support block 7 mm nearer the wall, slots under the screw heads of the disk hangers | none; needed so that cover, cage, disk and board can leave the chassis | ESTIMATE |
| Inside of the cover | steel plate with white rivets, copper spring fingers, label | V/sisus-ja-kansi, S | plate and fingers simplified; switch table of the label not readable, drawn as dashes |
| Order of the steps | cover, cage up, disk out, cage back: headings of IBM's booklet; the rest from what holds what | manualslib.com/manual/439735 (headings only) | cage lifted off its bolts and board pulled sideways: INFERENCE |

| View | Photo |
|---|---|
| b3 | B/03 |
| a13 | A/13 |

## Lamps and parts that open

LGS = LG's service manual for the CRD-8320B and CRD-8322B, LGO = its owner's manual, both on bitsavers (`pdf/lg/cdrom/CRD-8322B_32X_ATA`). UM p. 30 = the page "controls and status indicators" of IBM's user guide.

| Item | Modelled | Source | Status |
|---|---|---|---|
| `lamp_power` | upper of the three holes under the power button; dark hole when off, yellow-green #a3ee1e when lit | meaning UM p. 30; a running 6562 shows a yellow-green lamp there, V/case 6562-edesta-luukku-auki | READ; hue off that small frame, tone taken from the G42 |
| `lamp_hd` | middle hole: the disk's heads move, or it reads or writes | UM p. 30; sign B/01 | READ; colour ESTIMATE |
| `lamp_net` | lower hole: network activity, on models with Ethernet on the board | UM p. 30; sign B/01 | READ; colour ESTIMATE |
| `lamp_fd0` | the hole inside the metal rim under the diskette slot | UM p. 30; B/02 | READ; colour ESTIMATE |
| `lamp_cd` | grey-violet window 5 x 1.9 mm: lights while the drive starts a disc and while it reads | LGS p. 2, LGO; unlit lens B/01 | READ; colour ESTIMATE (green), neither manual names it |
| `lamp_socket`, `lamp_link` | the two lamps of the network socket at the rear, yellow left and green right | UM p. 14 "Yellow LED", "Green LED"; A/07 | colours READ; which one is the link and which the traffic ESTIMATE |
| `lamp_monitor` | dark dot when off, yellow-green when lit | M/02, M/01 (lit; brightest pixel 163, 240, 23); unlit on `muut-lahteet-2026-12-22/pc300pl/naytto-g42-subito-1.jpg` | READ. It was drawn lit before |
| `lamp_adjust_0` to `_7` | the eight dots over the signs of the picture settings, from the left; one lights while its setting is chosen | dark on a running display M/01, M/02 | meaning by the signs under them; colour ESTIMATE |
| `lamp_num`, `lamp_caps`, `lamp_scroll` | three greenish lenses over their names | K/01 | place and lens READ; lit green ESTIMATE |
| `tray_cd` | the tray door with "32X MAX" and the tray behind it: hollow for 120 mm, step for 80 mm, wide opening from the middle to the rear, two holes, raised channel behind; comes out 122 mm in 1.6 s | exploded view LGS p. 16 (parts 002, 003, 007), Fig. 1-2 | shape by the drawing; sizes from the disc; travel, time and colour of the tray ESTIMATE |
| `button_cd` | right-hand button, "open/close/stop" | LGS p. 2, item 7 | READ |
| `flap_fd0` | black shutter 92 x 6 mm behind the slot of the bezel, turns in and up about its upper edge; the real slot of the drive behind it | B/02 and V/logos sisar6862-ibm-ja-nimikaistale, brightened: a plate fills the slot and leaves only the lower corners free; V/case 6562-etu-vasen-virtanappi with a diskette in its place | plate READ; its hinge, angle and speed ESTIMATE |
| `button_fd0` | blue button, "Diskette Eject Button" | UM p. 30 | READ; travel 2 mm ESTIMATE |
