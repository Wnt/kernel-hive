# Fujitsu FM TOWNS desk set: what each detail is modelled from

Code: `fmtowns.py`, `fmtowns_live.py`, `fmtowns_tower.py`, `fmtowns_rear.py`, `fmtowns_monitor.py`, `fmtowns_input.py`, `fmtowns_cables.py`, `fmtowns_art.py`.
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
| 3.5 inch drives | 101.6 x 25.4 mm: slit under a sprung flap, finger hollow, lamp, eject button | A/03 | SCALED; relief depths ESTIMATE |
| OPEN button | 12.4 mm in a 14.4 mm well | A/04 | SCALED |
| CD door | 128 x 121 mm with an arch, smoked ring 105 mm, hub 51 mm, mark 41 mm | A/04 | SCALED |
| Ring lettering | "FUJITSU PERSONAL COMPUTER" on the arc | A/04, F20/02 | SCALED, stand-in Nimbus Sans |
| Compact Disc mark | 21.6 mm | A/04, F20 | SCALED, redrawn |
| Behind the CD door | black well, round spindle, sled | F2/09, N | well and spindle confirmed, sizes ESTIMATE |
| Level display and labels | field 129 x 34 mm; MIN, MAX, VOLUME, POWER; CD window | A/04 | SCALED |
| Volume and power buttons | split oval 34 x 8.4, oval 29 x 8.4 mm | A/04 | SCALED |
| Front sockets | keyboard mini-DIN, MIC and PHONES 3.5 mm, two PAD & MOUSE openings (left flap shut, right one pushed in for the mouse plug) | A/04, more/ | SCALED; pin layout of the round socket stand-in |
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

## Lamps and parts that open

Code: `fmtowns_live.py`. LIT = two photos of a running 20F of the same case (`muut-lahteet-2026-12-22/fmtowns/pistoke-etu-liittimet-1.jpg` and `-2.jpg`: a disc being read,
sound playing). DOOR2 = F2/09, the CD door of the followed model standing open. DOOR20 = `video-frames/fmtowns/drives/cd-luukku-auki-tQIolLW6oaw-05m10s.jpg` (20F, a disc in the door);
ZYg 04m10 = the same door of a 2F from the front. The keyboard FMT-KB105 has **no lamps** (K/04, K/05, video pFvnROFlgCc 08m05).

| Item | Modelled | Source | Status |
|---|---|---|---|
| `lamp_power` | round lens left of the word POWER, yellow-green when lit, dark green when off | A/04 (off), LIT | colour from LIT |
| `lamp_cd` | the word CD in a closed frame in the label sheet; faint lines when off, green while a disc is read | A/04 (off), LIT 1 | colour from LIT; size SCALED |
| `lamp_level_0..9` | ten bars from MIN to MAX, seven green, three red: the sound level | LIT 2 (green bars), front board of a 20F (`sisus-etupaneeli-2.jpg`: 7 green, 3 red) | count from the 20F; the red when lit ESTIMATE |
| `lamp_fd0`, `lamp_fd1` | window 5.4 x 2.7 mm in the front of each drive | A/03, 04: a dark reddish window when off | place SCALED; red when lit ESTIMATE, no photo of a lit one |
| `lamp_monitor` | round lens over the display's button, green | LIT 1 and 2, `video-frames/fmtowns/monitor` | from the photos |
| `door_cd` | the whole door tips forwards on its lower edge, 62 degrees, when OPEN is pressed; spring and toothed arm of a brake at the hinge | DOOR2, ZYg 04m10, DOOR20 | hinge and direction from the photos; angle SCALED, 8 degrees either way; 0.9 s ESTIMATE |
| Inner side of the door | smoked moulding with a rim, disc clamp, four ledges for the disc | DOOR2 | shape from the photo; rim 10 mm deep and sizes ESTIMATE |
| Behind the CD door | black well 25 mm deep, spindle, sled with its lens | DOOR2, ZYg 04m10 | depth ESTIMATE |
| `flap_fd0`, `flap_fd1` | sprung dust flap 91 x 6 mm in the slot, swings inwards on its upper edge; rails, top plate and head behind it | A/03, 04 (flap shut); mechanism from no photo | mechanism ESTIMATE |
| `flap_pad` | flap of the left PAD & MOUSE opening, swings inwards on its upper edge; nine-way connector with pins behind it | A/04 (shut), LIT (plugs in both) | hinge and depth ESTIMATE; the right flap stays pushed in, the mouse plug is there |
| `lid_card` | lid of the memory card slot in the top cover; it tips up on its front edge | lid A/05; opening without its lid: ZYg 06m20, `kotelo-kylki-kahva-1.jpg`; slot `liittimet-kortti-1.jpg` (20F) | slot SCALED; hinge ESTIMATE (finger notch at the rear edge) |
| `button_cd`, `button_power`, `button_fd0`, `button_fd1` | OPEN, POWER and the two eject buttons go in 0.8 to 2 mm | A/03, 04 | travel ESTIMATE |

## Inside

Code: `fmtowns_open.py`, `fmtowns_open_boards.py`, `fmtowns_open_units.py`, `fmtowns_open_frame.py`, `fmtowns_layout.py` (places), `fmtowns_inart.py`, `fmtowns_inparts.py` (print).
Short names: F2/08 = the seller's photo of the open 2F; ZYg = frames of a video in which a 2F is taken apart (`ref/fmtowns/video`, ZYgLnHVe7c4);
F20s = small, coarse frames of one more video of that machine (_Ohg48WdvIg, 640 x 360), good for shape and layout only;
G20 = three pages of a hobbyist maintenance guide (V2.1, pages 2, 15, 16; `ref/uudet2/fmtowns`): a 20F being taken apart, and a table that puts the 2F and
the 20F in the same upright frame; F20 = photos and videos of an open 20F (`lisakuvat/sisus-*`, videos gNfiJ109aGo, tQIolLW6oaw, cipnQOhY7fE).
F2 and ZYg show the same main board, with date codes of 1989: they are the model of the closed tower. **The 20F has a different main board, front board and
midplane**; it was used for the frame and the order of the steps, which the two
share (G20), and for the shape of parts that no photo of a 2F shows; never for the main board. What comes from a board of a 20F is marked ESTIMATE (20F).
F2/08 was squared up with a solved camera (residuals up to 6 px in 1600); the two 40-pin ROM chips and the 40-pin controller give the scale.

| Item | Modelled | Source | Status |
|---|---|---|---|
| Main board | 218 x 272 mm, places of all chips that can be seen, sockets, resistor packs, reference names | F2/08, ZYg 06m00 | SCALED, about 1 mm; heights ESTIMATE; tracks invented; chips that cannot be read are blank |
| Main board, rearmost 40 mm and the outer 5 mm | hidden behind the steel frame; a few chips show through the latch windows | F2/08 | ESTIMATE |
| Main board, revision | no part number can be read on it, so none is printed | - | - |
| Processor | ceramic chip in a black socket at 17J; type and maker's lines | F2/08 | SCALED; print partly read, set after the known type (386DX, 16 MHz) |
| Memory | three empty module sockets, ten upright memory chips | F2/08 | SCALED |
| Solder sides | small bright pins from the places in front, vias, small flat parts, holes of the posts | cipnQOhY7fE 04m30 and 06m30, tQIolLW6oaw 02m00 (20F) | look ESTIMATE (20F); vias and small parts invented; the card slot, second socket and rear sub-board seen there belong to the other main board and are left out |
| Rear connectors | those of the closed model, on the zinc plate that comes out with the boards | ZYg 05m25 | as the closed model |
| Second board | behind the main board, parts to the card slots: large chips, memory, cans, socket for the riser card | ZYg 05m25 (one slanting photo) | order and kind of parts from the photo; places ESTIMATE, 5 mm and more; lower half mostly ESTIMATE; chips blank |
| Riser card | two white 96-way sockets, notch, white catches | ZYg 05m25 | SCALED from the sockets |
| Connecting board (midplane) | upright behind the drives; narrower foot, opening beside the plug of the supply, cream strip along its edge | ZYg 05m25 (foot, opening, plugs), F2/08; G20 | strip SCALED; the upper half lets light through and shows one small white plug (ZYg 08m16), so the crowded front of the 20F board (F20s 06m03) is not copied; outline from the 2F photo, sizes ESTIMATE (20F); right edge of the opening hidden: ESTIMATE; parts and connectors on it ESTIMATE (20F) |
| Steel frame | outline of the openings, latch springs, slits and holes; top over the drives with its bent-up loop, ends in front of the handle | F2/08, ZYg 06m45 and 07m50, G20 | side SCALED, 1-2 mm; top, shelf and folds ESTIMATE |
| Dark plastic cage | right wall with two openings and ribs, below the drives it starts behind the loudspeaker; longer at its top; roof that carries the handle; shelf with three pairs of card guides; loudspeaker ring | ZYg 05m25, 07m50, 07m55, 07m56, 08m00, 08m15, 08m19; G20 | shape from the 2F, simplified; sizes ESTIMATE |
| Strip of the slot card | steel strip with two screws on the outside of the right wall | ZYg 07m55; G20 names its purpose | place and length measured against the loudspeaker, about 5 mm |
| Cream moulding | beside the CD unit, with a raised square and a tab; a second column on the loudspeaker side | F2/08, ZYg 06m55, 07m35 and 07m56 | seen in the photos; depth and lower end ESTIMATE |
| Power supply, box | grey-blue sheet in two halves, slots, white label | ZYg 05m25, F20 | sizes ESTIMATE from the space; label text shortened |
| Power supply, board | TDK board, 176 x 120 mm, parts by place, colour and printed type | ZYg 08m45 (from above) | SCALED within the board; its overall size and position ESTIMATE |
| Fan | 80 mm, seven blades, cream holder | ZYg 05m25 | shape from the photo; blade count ESTIMATE |
| Diskette drives | two 3.5-inch drives; each plugs straight into the connecting board, without a cable | ZYg 05m25; G20 (table) | outside from the photo; undersides, plugs and sockets ESTIMATE |
| CD-ROM drive | black mechanism, amber flat lead, white label; green board with yellow edges over its whole back, notch, three square and three long chips, two sheet clips | F20 (gNf 04m55), F20s 00m22 and 00m24 (probably this drive) | ESTIMATE (20F): chips and clips by place, about 5 mm; which edge is up, size of the board, depth, sockets and small parts ESTIMATE |
| CD cable, interface card | wide beige flat cable standing on edge, in a loop; loom in six colours with a black sleeve; green card with two fields of pins, a rivet and tracks | F2/08, ZYg 06m55, 07m20, 07m29 and 07m49 | card and direction of the cable from the photos, size about 3 mm, course of single tracks invented; far ends, fold and plugs ESTIMATE |
| Front board | amber board, seven green and three red lamps, green light block | F20; the table in G20 gives both models ten steps | ESTIMATE (20F) |
| Loudspeaker | round, dark rim, grey-green cone with a small cap; 8 ohm, orange and white lead | ZYg 07m56 (front); F20 (rear) | diameter from the holes in the cover; 74 mm ESTIMATE |
| Battery | black round pack, red and black lead with a white plug; lies in a ring-shaped cup, its end to the left side | ZYg 05m25 and 07m35 | position from the photo; sizes ESTIMATE. The 20F has two coin cells instead (G20) |
| Order of the steps | side cover, screw, upper front, top cover, drives, front, rear and right cover, strip and fan; then main boards, slot card and supply together to the rear; the frame stays until then | ZYg, G20 | the CD front comes off completely here, G20 only shifts it; taking off the steel frame, and where the parts are laid, ESTIMATE |
