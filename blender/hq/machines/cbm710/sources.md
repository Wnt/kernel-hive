# Commodore CBM 720 (high-profile CBM-II) with a CBM 8050: sources

Photos are named by their file in the local reference folder `cbm710/`; they were only looked at, nothing is copied from them. Prefixes: `com` Wikimedia Commons, `hcm` Home Computer Museum,
`sjg` cbmsteve.ca, `zim` zimmers.net, `vcn` vintagecomputer.net, `ocp` oldcrap.org, `ocr` oldcomputr.com, `val` valoroso.it, `vit` forum pictures of a 710D and a P500.
"8296" marks pictures of the CBM 8296 and 8296-D, which use the same case, display and keyboard; they give the shape and the inside of the display, never a print of this machine.

## Which machine

The largest member of the family that was really sold: MODEL 720, 256 KB, W.-Germany, 220V-/240V- 50 Hz 130 W (type label `sjg-pic-serial720`; whole machines `sjg-pic-cbm720`, `zim-b720`).
Its North American twin is the CBM 256-80 (117 V). Not taken: the 720-D and BX256-80 with drives in the case ("No production machines actually shipped with internal drives", cbmsteve.ca), and the CBM 730
or the 8088 board (about forty test boards that a user group got, never sold by Commodore: vintagecomputer.net). The high-profile machine has no power lamp (cbmsteve.ca, and no photo shows one).

**How the sizes were found.** No maker's size was found. Seven photographs (`hcm-710`, `com-Cbm710_ta`, `sjg-pic-cbm720`, side and rear pictures of the 8296) were solved together for cameras and points of the case.
Scale: 19.05 mm key pitch and 40 mm between the screws of the mains inlet; the two agree. Width and height are firm to about 5 mm; the depth is loose in the solution (590 to 605 mm) and was set to the 595 mm
that one collector gives (460 x 595 x 460 mm). SCALED = read from that solution or from a photo squared up with it. The absolute scale is therefore an ESTIMATE.

## Computer

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Whole machine | 465 W x 595 D x 443 H mm, keyboard docked, display upright | the solution above | ESTIMATE (absolute), SCALED (shape) |
| Base | flanks bow, widest at the joint; dark band 112 to 121 mm up, hood on top to 141.5 | `com-Cbm710_ta`, 8296 side and rear pictures | SCALED |
| Band | plain in front, upright fins round sides and rear | `ocp-sisar-8296-33` to `-38`, `zim-720back` | SCALED; fin depth ESTIMATE |
| Slots in the hood | field that gives way to the round dish of the foot | 8296 rear pictures | SCALED, count +-1 |
| Badge | sheet with dark edges, silver field; C= mark and "commodore" left, "720" in thin square figures right | `zim-720logo`, `sjg-pic-cbm720`, straight-on `hcm-710` for the word | SCALED; letters drawn. No blue foil mark on this machine |
| Keyboard | docked unit of its own, deck 14.3 degrees, 94 keys in the layout, shapes and prints of the CBM 610 | `zim-720keyboard`, `com-Cbm710_ta`; key prints as in cbm610/sources.md | SCALED |
| Underside | flat floor in two units, feet, 2 x 25 slots | 8296 inside pictures (slots seen from above); feet from the 610 | SCALED slots, ESTIMATE feet |
| Connector panel | black-brown sheet; from the left, seen from behind: RESET, CARTRIDGE, AUDIO, CASSETTE, GND, IEEE - 488, RS 232 C, with mains inlet and POWER rocker on a plate of their own | `zim-720back`, `zim-256-80back`, `vcn-cbm_BX256-80_rear`, `-rear-2`, `val-connettori` | SCALED |
| Not modelled | two DIN sockets in `zim-720back` | an owner's addition: no other rear picture has them | |
| Type label | silver, MODEL 720, 220V-/240V- 50Hz 130 W, SER. NO. WG, MADE IN W.- GERMANY; the number is left out on purpose | `sjg-pic-serial720` | SCALED |

## Display

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Cabinet | 372 mm wide at the foot, about 330 at the shoulders; two halves with a parting line, hump at the rear for the neck, slots over it, warning label | `com-Cbm710_ta`, `hcm-710`; widths laid over `ocp-sisar-8296-38`; 8296 rear and side pictures | SCALED |
| Mask | deep dark funnel, wider at its foot | `com-Cbm710_ta`, `ocr-sisar-8296d-front` | SCALED |
| Foot | 174 mm ball foot in a dish, turns and tilts | the same | SCALED; hidden part ESTIMATE |
| Tube | 12 inch, M31-336 (print on the tube of an 8296-D), about 246 x 186 mm of glass seen, 500 mm radius | `ocr-sisar-8296d-crt` | SCALED; radius usual for the size, ESTIMATE |
| Picture | lies on the curved glass; 232 x 174 mm, 4:3 as the station's 1024 x 768 | station picture | the text field of a lit 710 measures about 214 x 150 mm (`com-Cbm710_ta`), here 211 x 132 mm |

The museum's emulator runs a low-profile model 610 with 128 KB ("commodore basic 128"); a real 720 says 256 and draws taller letters (8 x 14 dots in place of 8 x 8). Nothing on the model claims otherwise.

## Drive and leads

| Item | Modelled | Source | Kind |
|---|---|---|---|
| CBM 8050 | shared/cbm8050.py, unchanged but for open vents over a dark sheet | cbm8032/sources.md | as there |
| Drive with this computer | a collector's 710 stands beside an 8250 LP; the 8050 is the older dual drive for the same IEEE-488 bus | `val-Commodore-PET-floppy-Commodore` | the pairing with an 8050 ESTIMATE |
| IEEE-488 lead | from the card edge to the 24-way plug of the drive | as with the CBM 8032 | run ESTIMATE |
| Mains leads | C13 to CEE 7/7 | inlet and label | ESTIMATE (plug) |

## Inside

| Part | What | Source | Basis |
|---|---|---|---|
| Main board | assembly 8256068, marked EEC-2V; outline, card edges, holes, places of all parts, white print | `sjg-pic-8256068` squared up; `zim-256-80-motherboard`, `vcn-cbm_BX256-80_mboard_right` | SCALED; pins on the 0.1 inch grid; tracks simplified |
| Solder side | pads of the upper side with some tracks | none | ESTIMATE |
| Chips | 6509, 6545A-1, 6581, two 6525, 6526, 6551, three ROMs 901241, 901240 and 901244, character ROM 901232-01, 32 RAMs of 64 kilobits | the board pictures; parts list of cbmsteve.ca | read; makers of small chips vary from board to board |
| Memory | all four rows fitted for 256 KB | `sjg-pic-8256068` | SCALED |
| Upper case | swings up on a brass hinge at the front, with the display's lead through the foot; a brass rod at the left holds it | `zim-720inside`, `vit-CBM-710D-auction-1-annotated`, 8296-D open; hinge on `vcn-cbm_BX256-80_mboard_right` | seen; 50 degrees ESTIMATE |
| Power supply | perforated grey box under the hood, orange six-way plug | `zim-720inside`, 8296 inside pictures | place seen; size, hole pattern and studs ESTIMATE; it stays closed |
| Display chassis | zinc-plated frame with the board flat in its foot, tube held at four ears | `ocr-sisar-8296d-exploded_view`, `-crt`, `-crt_analog_board` | SCALED by eye; places of the smaller parts ESTIMATE |
| Tube | black coating, copper band, white yoke, label | `ocr-sisar-8296d-crt`, `-crt-detail` | seen; neck length ESTIMATE |
| Keyboard | brown board on a black plate, 25-way plug at a short lead | plug and socket `ocr-sisar-8296d-keyboard_connector`, `vit-CBM-710D-auction-1-annotated`; the board as in the CBM 610 | plug seen; board ESTIMATE |
| Paint inside | light grey conductive paint | seen in the CBM 610 | ESTIMATE for this machine |
| Order of steps | keyboard, display, upper case, power supply, main board | follows from the shapes; no service guide of this model was found | ESTIMATE |
