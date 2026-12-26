# BBC Micro Model B and Microvitec Cub 653: sources

Photo folders (all under the reference store): `E1` = `ebay-2026-12-22/bbc-micro/307187487871`, `E2` = `.../257804421244`, `E3` = `.../227527256453` (the monitor).
`N` = `ebay-2026-12-22/bbcmicro-osat/227657823095` (its toggle switch is an owner's addition and is not modelled), `P` = `.../189055889871`, `Q` = `.../920101075122`,
`C` = `.../227569823584` (Cub 1431MS, same metal case), `L` = `.../257513890206` (plastic Cub with its lead). `G1`..`G4` = `spa/public/posters/bbcmicro/gallery/01..04`. Commons (public domain): `WL` = BBC_Micro_left.jpeg, `WR` = BBC_Micro_rear.jpeg,
`WF` = BBC_Micro_Front_Restored.jpg. `CA` = classicacorn.computinghistory.org.uk/8bit_misc_pics/misc_bbc_b/ (bbc-5 top, bbc-6 rear, bbc-7 underside),
`RI` = retroisle.com/others/acornbbc/techdetail.php, underside.png. `SM` = Acorn BBC Microcomputer Service Manual, section 1, Oct 1985
(chrisacorns.computinghistory.org.uk). `X` = `muut-lahteet-2026-12-22/bbc` (Model B, a Cub 1431MS in the same metal case, and a B+ in the same computer case; the B+ is used for the case only, never for texts).
"Fit" = one camera-and-size fit over WF, WL, WR, E2 and E1 with the 19.05 mm key pitch and 410 mm width fixed;
"rectified" = that photo's plane mapped to millimetres. eBay, manual and museum-site pictures were only looked at; nothing is copied from them.

## Computer

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Case, outer | 410 W x 345 D x 66 H mm, 74 with feet | Science Museum Group co8033133 (410 x 345 x 75); moca.ncl.ac.uk/micros/BBC.htm (66 high) | MEASURED |
| Side profile | front 36 high, key panel 8.8 deg to y 168, then nearly level to 66 | SM drawing 9.2 and fit | SCALED, +-1.5 mm |
| Parting line | straight, 5 mm up at the front to 52.5 at the rear | SM drawing 9.2, WL, WR | SCALED |
| Wall thickness, corner radii | 2.5 mm; 4 to 5 mm | E2 photos 05-09, open lid | ESTIMATE |
| Key panel | black, 370 x 123 mm, sunk 0.6 | fit; WF, E2 03 | SCALED |
| Key opening | stepped outline round the key block, own notch for the red row and the space bar | E2 03 rectified | SCALED |
| Keys | 73 caps and bar, 19.05 pitch, layout and legends as on G1 | G1, E2 03, WF | SCALED |
| Key colours | red f0-f9, brown cursor keys and COPY, rest black | G1 | SCALED |
| Key height over panel | 9 mm | G1, fit | ESTIMATE, +-2 mm |
| ROM socket cover | 23.5 x 52.5 mm perforated outline, closed | WF rectified | SCALED |
| Lamps `lamp_tape`, `lamp_caps`, `lamp_shift` | three red domes, 19 mm pitch, two-line names: cassette motor, caps lock, shift lock; dark red while off | WF, E2 03 rectified; caps lock lit red in X kotelo-kokonaan-bbcb-cub1431-01 | SCALED; lit shade by eye |
| Clear strip | 373 x 30 mm, dark backing sheet, clear ends | WF, G1 | SCALED; height 3.5 ESTIMATE |
| Speaker slots | 7, 3.5 x 18 mm, 6.45 pitch, round ends | E2 03, G1 | SCALED |
| Lettering on strip | BRITISH BROADCASTING CORPORATION over MICROCOMPUTER SYSTEM, light slab capitals 2.15 and 2.8 mm high, the lower line a little heavier; widths from WF, heights and weight from a close photograph of a Model B from above (X) | WF rectified, G1 | SCALED |
| Owl | 98 dots on a staggered 16 x 20 half-step grid, 14 x 17.2 mm | E1 02 and E2 03, dot by dot | MEASURED pattern, SCALED size |
| Rear label | black film 291 x 47 mm, notched round two slots; lettering | WR rectified, E1 11 | SCALED |
| Rear slots | 99 and 101 x 6.5 mm, above the label | WR, E1 10-11 | SCALED |
| Label screws | 2 dark cross-head, in the label's upper corners (lid fixing) | WR, P 12, SM 1.4 | SCALED |
| UHF out | phono socket in a 13 mm hole | WR, E1 11 | SCALED |
| Video out | BNC, two bayonet pins, washer | WR, E1 11 | SCALED |
| RGB | 6-pin DIN, sunk in an 18 mm hole | WR, E1 11; pin count SM | SCALED |
| RS423 | 5-pin domino DIN, same hole | E1 11; SM | SCALED |
| Cassette | 7-pin DIN, same hole | E1 11; SM | SCALED |
| Analogue in | 15-way D socket behind a 40 x 12.7 mm window, yellow plated flange with two slotted screws | WR, P 12, Q 12 | SCALED |
| Econet | 5-pin DIN | WR, E1 10 | SCALED |
| PSU plate | 60 x 39.5 mm opening, black plate, rocker 23 x 26, On/Off, 220-240V, cable gland and white cord; BSR (UK) maker line | WR, CA bbc-6, E1 10 | SCALED |
| Underside recess | 401 x 64 mm with a step to y 166 under the PSU; roof parallel to the keys, 17 to 36 mm deep | CA bbc-7 rectified, RI, SM 9.3 | SCALED; depth +-4 mm |
| Bus headers | latched box headers: tube 40, 1MHz 34, user 20, printer 26, disc 34 pins; widths and gaps | P 10-11, N 17-19, CA bbc-7, E2 07; counts SM | SCALED |
| Header shells, latches | blue-grey; whole wall on the floor side, key slot in the far wall, pins in two rows; tapered latch with finger tab and teeth | P 10-11, Q 09-10, N 14, 17-18 | SCALED; shell depth ESTIMATE |
| Left out: Hong Kong version only | shallow rectangular step in the floor beside the headers and a round hole beside the power notch: seen on N 14, 17-18; absent from the UK machines CA bbc-7, P 10, Q 09-10 (RI is also a Hong Kong machine and has no step) | N, CA, P, Q, RI | not modelled |
| Left out: export variant | X rear and bottom-connector photos of a Model B with a reset button and other rear texts; the rear follows WR, P 12, Q 12 | X | not modelled |
| Auxiliary power | 6-way socket, 2 x 3, facing forward through a 31 mm opening in the rear wall of the recess | N 17-18, CA bbc-7; SM fig. 10 | SCALED; socket body ESTIMATE |
| Underside print | arrows, port names, caution, warning, power ratings, designer lines (United Kingdom print, no FIX marks); serial label left blank | P 10-11, Q 09-10, CA bbc-7; X tube text (large ringed R, small low z in MHz) | SCALED |
| Floor grille | 11 slots 68 x 3 mm, 10 mm pitch | CA bbc-7 rectified | SCALED |
| Feet, screws | 4 domes 19.6 mm at x +-180, y 25 and 325; 3 PSU screws, 2 lid screws 9 mm, 2 keyboard screws 6.4 mm, dark | CA bbc-7 rectified, P 10-11 | SCALED |

## Microvitec Cub 653

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Cabinet | 350 W x 285 H x 313 D mm, bezel 36 more | fit over E3 01, 04, 05, 07, 10; scale from the visible glass of a 14 in tube (290 x 225) | SCALED on an ESTIMATE, request 34 found no measured size |
| Seam | cover ends 81 mm above the floor of the box | E3 07, 10 | SCALED |
| Bezel | brown, flange plus 338 x 273 frame, 4 black screws | E3 01, 07, 10 | SCALED |
| Tube glass | sphere of 580 mm radius, its middle 18 mm in front of the bezel | phosphor outline of E3 01 fitted (best 500 to 640 mm, middle 54 to 57 mm in front of the cabinet); X Cub from above and below fits 700 +-100 | SCALED, radius +-100 mm |
| Phosphor, black border | 287 x 217 mm with swollen sides; glass black outside it, black moulding round that | E3 01 fitted; X Cub front | SCALED |
| Picture | 234 x 182 mm, dark border round it as on a lit Cub | E3 03, 10; X lit Cub, share of the phosphor | SCALED, +-8 mm |
| Badge | block 45 x 15 mm running back to the flange, black label 41.5 x 12.3 with round corners, MICROVITEC 653 / cub in red, green, blue | E3 02 traced; loose 653 label and lit Cub in X for proportions and colours; block from X underside and front | SCALED |
| Lamp `lamp_monitor` | red, 8 mm square, in a 12 mm block; dull dark red while off | E3 01 (off), 03 (lit); X Cub front and underside | SCALED |
| Side vents | top 4 x 2 slots; low rear 2 x 4 slots, 8.9 mm pitch | E3 07, 10 rectified; X Cub sides | SCALED |
| Rear vents | 4 x 2 slots at top and at bottom | E3 05 rectified | SCALED |
| Rear screws | 2 top, 2 each side, 1 bottom, 1 black plug | E3 05 rectified | SCALED |
| Control plate | 55 x 142 mm; CONTRAST knob, OFF/ON rocker, 6-pin T.T.L. DIN with diagonal flange, cub mark | E3 05 rectified | SCALED |
| Rating plate | 73 x 57 mm, lettering; model and serial left blank | E3 05 rectified | SCALED |
| Underside | four black rubber feet 36 mm wide, front pair at x +-108, y 17, rear pair at x +-90, y 219; 6 chassis screws, 3 bezel screws, 4 empty holes | X Cub 1431MS underside, camera fitted (same case; the 653 itself is not seen from below) | SCALED; foot height 14 mm ESTIMATE |

## Cables

| Item | Modelled | Source | Kind |
|---|---|---|---|
| RGB lead | 6-pin DIN plug at both ends: metal body, fluted grip, black boot; grey lead | L 09-10 (side view) | SCALED; plug size and pin side ESTIMATE: no photo found, request 35 (hidden when plugged in) |
| Mains cords | white, fixed at both machines, BS 1363 plugs with red fuse label | WR, E1 10; E3 05, 07 | SCALED; plug ESTIMATE |

## Inside

The opened computer (`bbc_open.py`, `bbc_shell.py`, `bbc_board.py`, `bbc_leads.py`, `bbc_psu.py`, `bbc_layout.py`, `bbc_inart.py`, `bbc_psuart.py`). Board revision: Acorn 203,000 issue 7, with the 8271 disc interface and Econet
fitted, because the closed rear has the Econet socket. V1 = video stills `video-frames/bbc/*-xUCS-MFXZZA-*` (element14 teardown, loose issue 7 board), V2 = `*-vYZ1Ici1mmw-*`,
V3 = `*-9d_hj6ZhXok-*`, E1 08-09 = the open issue 7 machine with Econet, X2 = `muut-lahteet-2026-12-22/bbc/sisus-bbcb-02.jpg` (an issue 4 board in the same case with the same supply). Pictures were used for comparison only; every label and both faces of the boards are drawn.

| Part | What was read | Source | Status |
|---|---|---|---|
| Board outline, chips, sockets, connectors, screws | squared-up still, 9.84 pixels to 1 mm, tied to the 0.3 and 0.6 inch hole rows | V1 12:20, checked against E1 08-09 and V2 11:40 | SCALED |
| Chip markings | read where legible, mixed from the issue 7 boards above; no serial numbers | V1, E1 | SCALED |
| Video processor | VTI part marked Acorn Computer, no heat sink; the Ferranti part with a heat sink belongs to earlier boards | V1 | SCALED |
| Resistor bands, small capacitor values | not read one by one | - | ESTIMATE |
| Copper traces, both sides | main bundles, ground areas and pads; not track by track | V1 12:20 and 09:12 | ESTIMATE in detail |
| Heights of parts on the board | oblique photos, usual sizes of the types | E1 08-09 | ESTIMATE |
| Power supply, outside | Astec AA11660: pale yellow passivated sheet, slots with the green solder side behind them, caution label | V1 10:20, E1 09, X2 | SCALED, heights ESTIMATE |
| Power supply, inside | transformer in amber tape, heat sinks, capacitors, chokes, rows of resistors, input leads | V2 12:30, V1 10:20 | SCALED places of the large parts; resistor bands, print and output leads ESTIMATE |
| Mains cord | clamped in the end plate of the supply, runs through the opening at the rear | V2 12:30, V1 10:20 | SCALED |
| Power leads | seven leads twisted loosely over each other, ties, push-on sleeves at four places, the fourth for −5 V | V1 07:20, E1 08-09, X2 | SCALED course |
| Keyboard cable | flat blue-grey seventeen-way cable from the board, white housing on the keyboard's pins | V3 40:35, V2 08:45 | SCALED width; arch ESTIMATE |
| Video socket, inside | nut with solder tag, white insulator, two white wires | V1 09:12 and 12:20, E1 08 | SCALED places, sizes ESTIMATE |
| Keyboard board | component side bare, copper side green, four chips, ribbon header, loudspeaker at the left | V1 02:37 and 06:35, V2 17:42, V3 40:35 and 45:35 | SCALED; height in the case ESTIMATE |
| Lower case | posts and screw tabs, moulding marks, hole in the well over the outlet, wall beside the supply, opening for the bus headers | V2 11:35, V1 07:20, X2 | SCALED; low front end of the wall and the two ridges on the shelf ESTIMATE |
| Lid, inside | two forked lugs at the rear, cross rib, front screw posts | E1 08-09, V2 08:45 | lugs SCALED; rib, posts and places of the round moulding marks ESTIMATE |
| Order of opening | four case screws, lid, keyboard, supply, board | SM 1.4, V1, V2, V3 | - |

Differences from the real machine made for the show: the centre wire of the video socket lets go of it without a soldering iron, and the RAM, sound and teletext chips lift off although they are soldered. The openings of the closed case are backed with black sheets that only show from outside.

Corrected 26 December 2026, small things: Clear strip: ends slightly lighter with a soft streak at the right, light walls in the speaker slots, from nappaimisto-bbcb-ylhaalta-01 to -03.
