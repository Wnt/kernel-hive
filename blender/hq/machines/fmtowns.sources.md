# Fujitsu FM TOWNS desk set: what each detail is modelled from

Code: `fmtowns.py`, `fmtowns_tower.py`, `fmtowns_rear.py`, `fmtowns_monitor.py`, `fmtowns_input.py`, `fmtowns_cables.py`, `fmtowns_art.py`.
Seller photos (`photos/...`) are private references for comparison only: neither in this repo nor on any page.
Short names: A = `photos/336840707868` (the followed tower, every side), K = `photos/188936548570` (keyboard), M = `photos/147560267987` (mouse),
F2 = `photos/900083449690` (the same model as A: underside and open case), F20 = `photos/285714860948`, `more/` (a 20F, shared parts only), N = private stills
of the same model, its open case and four desk sets, DESK = `open-sources/naytto-nappaimisto-hiiri-1` and
CCH = `open-sources/kotelo-takaa-1` (a 20F), both Centre for Computing History. MAN = Fujitsu manual HW81-0310-1, "FM TOWNS Colour CRT Display-14"
(archive.org item `fm-towns-crt-14-hw-81-0310-1`, text only). JW = ja.wikipedia.org/wiki/FM_TOWNS.
MEASURED = printed in a document or a connector standard; SCALED = solved from photos (camera positions and lens of six photos of A solved together; scale from the
D-sub jackscrews, 33.32 and 47.04 mm); ESTIMATE = no source shows it well enough.

The machine is the Model 2F (label of A: "FM TOWNS モデル2F / FMTOWNS-2F"), announced on 7 November 1989. The first FM TOWNS, Models 1 and 2, came on
28 February 1989, the 20F in October 1990 (JW). A part sticker under F2 is dated 1990, so no build year is claimed for the followed unit.
No published size of the tower was found. Check of the scale: the 3.5 inch drive fronts come out 101.7 mm wide (standard 101.6).

| Item | Modelled | Source | Status |
|---|---|---|---|
| Tower, outside | 144 x 323 x 405 mm, side covers bulge 4.5 mm each | A/01-13 | SCALED, about 2 % |
| Mouldings and joints | front in two parts (joint 227 mm up), top, bottom, rear, two side covers, small hatch; 2.5 mm walls | A, F2, more/ | SCALED; wall ESTIMATE |
| Side covers | 367 x 273 mm, raised field 304 x 195, corner radius 6 | A/01, 09, 13 | SCALED |
| Speaker holes | 11 x 11, pitch 5.2, 2.7 mm holes, cut through | A/01, 13 | SCALED |
| RESET button | 13.8 mm, moulded word above | A/01, 13 | SCALED |
| Cover latches | two sliding ovals 10 x 22 mm with a finger dimple | A/09, 10 | SCALED |
| Side mark | "FM TOWNS" and sub line, 143 mm, green | A/09, 13 | SCALED, outlines redrawn; sub line stand-in Nimbus Sans |
| Side slots | 6 of 2.7 x 14.6 mm on both sides, one 7 mm hole on the right | A/01, 08, 13 | SCALED |
| Fujitsu mark | 17.4 mm, with the loop | A/03 | SCALED, redrawn |
| Drive recess | funnel 128 x 65 to 108 x 58 mm, 11 mm deep, bar between, black strip with 0 and 1 | A/03, 04 | SCALED; depth ESTIMATE |
| 3.5 inch drives | 101.6 x 25.4 mm: slit, shutter field, finger hollow, lamp, eject button | A/03 | SCALED; relief depths ESTIMATE |
| OPEN button | 12.4 mm in a 14.4 mm well | A/04 | SCALED |
| CD door | 128 x 121 mm with an arch, smoked ring 105 mm, hub 51 mm, mark 41 mm | A/04 | SCALED |
| Ring lettering | "FUJITSU PERSONAL COMPUTER" on the arc | A/04, F20/02 | SCALED, stand-in Nimbus Sans |
| Compact Disc mark | 21.6 mm | A/04, F20 | SCALED, redrawn |
| Behind the CD door | black well, round spindle, sled | F2/09, N | well and spindle confirmed, sizes ESTIMATE |
| Level display and labels | field 129 x 34 mm; MIN, MAX, VOLUME, POWER; embossed CD window | A/04 | SCALED |
| Volume and power buttons | split oval 34 x 8.4, oval 29 x 8.4 mm, green lamp | A/04 | SCALED |
| Front sockets | keyboard mini-DIN, MIC and PHONES 3.5 mm, two PAD & MOUSE openings (left flap shut, right one open for the plug) | A/04, more/ | SCALED; pin layout of the round socket stand-in |
| Top | 6 air slots 114 mm, folding handle 29.6 x 187 mm with PUSH, card lid 37 x 106 mm | A/05, 11 | SCALED; well depths ESTIMATE |
| Underside | 20 air holes in two groups, moulded disc 20 mm, 3 slots, round front feet, oval rear feet, two square windows with bare metal | F2/07 | SCALED, about 3 mm; the sticker left out |
| Open case | light grey sheet frame: bulkhead behind the front, drive box, a window frame under each side cover; the bay stays empty | F2/08, N | shape from photos, simplified; sizes ESTIMATE |
| Expansion slots | 3 plates 145 mm high, the middle one raised, cross-head screws, moulded 3 2 1; 13 notches along the outer plate, bright spring tabs between plates 2 and 1 | A/11, N | SCALED; notch and tab count about right |
| ANALOG RGB | DA-15 female, 33.32 mm screws | A/11, CCH | SCALED + connector standard |
| EXT-FDD | flat steel plate, black D insert 36 x 7.5 mm nearly flush in it with the long side to the right (seen from behind), two rows of 25 contacts, a screw above and below, steel latch frame 55 mm with a pair of hooks at each end | A/11, N, CCH | SCALED; contact count read from CCH |
| PRINTER | 24-way ribbon connector, long side to the right seen from behind, two angular wire clips | A/11, CCH | SCALED (black here; blue on the 20F) |
| RS-232C | DB-25 female, row of 13 and long side to the right seen from behind, 47.04 mm screws | A/11 | SCALED + connector standard |
| SCSI | terminator block 19 x 78 mm, D40L-7001-0001 moulded in, wire clip | A/10-12 | SCALED; lettering redrawn |
| AUDIO IN / OUT | 4 RCA jacks, cream and red | A/11, CCH | SCALED |
| Fan louvre | 11 rows of 2 slots at 7.09 mm, pale fan hub behind | A/11, CCH | SCALED; fan ESTIMATE |
| Mains outlet, cord | three-pin outlet, its own fixed cord on a bare steel plate, earth screw on that plate below the cord; earth sign and AC100V 5A moulded in the case | A/11, F20, N | SCALED |
| Type label | 46.4 x 19.6 mm, names and voltage; part number and number left out on purpose | A/11, layout CCH | SCALED |
| Approval label | 31.4 x 19.6 mm, small print as grey lines | A/11 | text ESTIMATE |
| Export label | 53.6 x 13.2 mm, full wording | A/11, CCH | SCALED |
| Display, outside | 363 mm wide, 392 mm deep | MAN | MEASURED |
| Display height | cabinet 317 mm | MAN (366 mm with stand), DESK | SCALED |
| Display front | bowed 14 mm, recess 344 x 228 mm, joint at 41 mm, green lamp and POWER above the button, 41 mm mark | DESK, N | SCALED, about 2 mm |
| Old Fujitsu block | moulded, body-coloured, 19 mm, top left | N | SCALED, redrawn |
| Picture tube | 14 inch Trinitron: curved sideways only, radius 600 mm, picture 258 mm wide | MAN, JW; DESK | type MEASURED; radius and picture ESTIMATE |
| Display signs left of the button | three moulded signs: arrows in a circle, sun, half circle | N; names of the controls in MAN | places SCALED, drawing simplified |
| Display top | two louvres 127 x 148 mm (printed), two joints | DESK | SCALED |
| Display sides | mark 144 mm, centre 218 mm behind the front on the left, 272 mm on the right; soft crease 78 mm behind the front | DESK, N | SCALED; how far the body narrows ESTIMATE |
| Display rear | slots, DA-15 socket, fixed cord, label | none; socket and cord named in MAN | ESTIMATE: no photo of the rear was found |
| Display stand | black, tapering, ribs about 10 mm apart, 305 mm wide at the top, lifts the cabinet 45 mm | DESK, N; MAN (366 - 317 mm) | width and ribs SCALED; lift ESTIMATE, 10 mm either way; depth and underside ESTIMATE |
| Keyboard case | 478 x 187 mm, 27 mm rear, 14 mm front ridge, line round the upper field | K/03-05 | SCALED from 19.05 mm keys |
| Keys | 107 keys in two greys, all legends, kana | K/02-05 | SCALED, stand-in M PLUS Rounded 1c |
| Keyboard marks | old Fujitsu block 19 mm; FM TOWNS 43 mm with KEYBOARD FMT-KB105 | K/04 | SCALED, redrawn |
| Keyboard cord | leaves 77 % from the left; black coil (a ribbed tube, 186 mm), right-angled round plug with a ribbed neck | K/03, 04 | SCALED |
| Keyboard underside | two flip-out feet in square wells at the rear corners, two rubber strips in front, small latch slots | N (sister FMT-KB205 case) | layout from the sister, sizes ESTIMATE; its label left out |
| Mouse | 112 x 66 x 37 mm, two buttons, ribbed left one, side grips, mark | M/01-07 | shape SCALED, overall size ESTIMATE (no scale in the photos) |
| Mouse underside | ball ring with two ribbed fields, grey ball, glides, label without its number | M/08 | SCALED |
| Mouse plug | nine-way steel nose, flat grip with ribs | M/01, 04, 08 | SCALED |
| Picture cable | two DA-15 plugs with thumbscrews | MAN (screws on both sides) | hoods ESTIMATE |
| Display mains cord | goes into the outlet of the tower | MAN | plug shape ESTIMATE |
| Tower mains plug | lies on the desk behind | none | ESTIMATE |
| Desk arrangement | tower on the right of the display, 15 mm apart, keyboard in front, mouse on the right | DESK, N (four sets) | from photos; cord routes free |
