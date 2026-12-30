# Xerox Star 8010: what each detail is modelled from

Code: `model.py`, `unit.py` (processor), `crt.py` (display), `keys.py` (keyboard, mouse, plugs), `art.py`, `font.py`; the version that opens: `inside.py` (parts and steps), `layout.py` (places), `drives.py`, `cards.py`, `places.py` (chips), `inside_art.py`.
Millimetres; each unit has its own frame, given at the head of its file. The photos and manual pages are for comparison only; all artwork is drawn.

Short names: **O** = `open-sources-2026-12-22/star8010/`;
**B** = `O/naytto-edesta-1-nappaimisto-hiiri.jpg` (brochure: 8010 display, keyboard, two-button mouse);
**F41** = `O/kotelo-sivu-1-rajaytyskuva-s4-3.jpg` (600P84227 figure 4-1); **F45** = `O/kotelo-edesta-1-rakenne-huoltopaneeli-s4-5.jpg`;
**S21** = `O/kotelo-edesta-2-viiva-jarjestelma-s2-1.jpg` (610E12460 page 2-1);
**D43** = `O/naytto-rajaytys-1-600p84229-s4-3.jpg`; **K47** = `O/nappaimisto-hiiri-rajaytys-1-600p84229-s4-7.jpg`;
**J** = `O/nappaimisto-ylhaalta-1-fuji-xerox.jpg` (Fuji Xerox keyboard, sister model);
**G1**, **G2**, **G3** = `posters/star/gallery/01`, `02`, `03`; **KP** = `O/nappaimisto-avattu-1-nappaintekstit.jpg` (American key set of the 8010 and 1108 family, cover off); **HR** = 610E12460 Hardware Reference (`O/_hwref.pdf`);
**SM** = text of 600P84227 and 600P84229 (archive.org); **CHM** = Computer History Museum catalogue X1552.98A and .98B.

MEASURED = published figure. SCALED = read from a photo through a fitted camera or homography, or from a drawing. ESTIMATE = judged by eye.

## Which machine is in which photo

| Photo | What it shows | Used for |
|---|---|---|
| B | 8010 display (strip at the top left, fixed base), American keyboard, two-button mouse | main reference for display, keyboard, mouse |
| F41, F45, S21, D43, K47 | drawings of the 8010's own parts | covers, base, rear |
| G1, G3 | a unit badged 1108, sister model in the same cabinet and with the same keyboard; its display differs (strip on the right, swivel base) and its mouse has three buttons | cabinet front, key legends; NOT display or mouse. The "1108" on the badge is left out |
| G2 | placarded 8010, display with the strip on the right | comparison only |
| KP | the American key set without its cover, some caps relabelled by an owner (not followed) | shape of LOCK, SHIFT and the return key |
| J | Fuji Xerox keyboard, narrower case and other colours | layout check only; legends follow B and G3 |

## Processor

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Outer size | 304.8 x 635 x 647.7 (12 x 25 x 25.5 in) | CHM | MEASURED |
| Top cover, front legs to z 556, skirt to z 590 | seams | G1, F41 | SCALED |
| Upper rear wall at y 598, side covers to y 587, step at z 414, foot of the deep part at z 105 | were 575, 541.5, 395 and 40; corrected when I1 (see "Inside") was found | I1 through its fitted camera; F41 shows the same order | SCALED; lower rear cover to y 648 MEASURED as the overall depth |
| Lid depth, check | a camera fitted to G1 sees only about 470 mm of lid because a laptop stands across its far end; I1 shows the lid running to the rear wall | G1, I1 | SCALED |
| Window | 231 x 196, sill z 409; it looks taller in G1 because the open flap covers the front below the sill | model laid over G1 | SCALED |
| 8 in drive, a Shugart SA850 behind a face of Xerox's own (F45 page 4-11, item 7): slot, latch, push bar | slot z 519 to 549, latch 50 wide at z 527, push bar 50 x 12.4 round z 504 in an opening with round corners. Read as a half-height drive before December 2026 | G1; heights agree within 5 mm with the same drive in the PERQ | SCALED; depths from the PERQ's drive |
| Maintenance panel | 9 behind the face, foot at z 410, forward of the drive (20) | model laid over G1: digits, label strip and open flap within about 4 mm | SCALED |
| Digit display | four red seven-segment digits, window 61 x 21.5; the segments are solid and dark | G1, F45 | SCALED; strokes of the segments ESTIMATE |
| Label strip | B RESET, ALT B, 0, 1 | G1 | SCALED |
| Two buttons and power rocker over the strip | sizes | F45, HR page 2-1 | position SCALED, shape ESTIMATE, request 110 |
| Flap of the maintenance panel | shut in front of digits, buttons and switch; see "Lamps and parts that open" | G1, F45 | SCALED |
| XEROX strip | 101 x 13.6 under the window, left; the word 27 % of its length | G1; letters traced from the logo in HR | SCALED; colour ESTIMATE, request 111 |
| Quarter-turn studs, front tab | two on a tab 17 behind the front face, where G1 does not show it | F41 (9 to 13) | depth ESTIMATE |
| Slots in the side skirt | 25 of 5.5 x 36, pitch 14 | F41 | shape from drawing, count ESTIMATE |
| Vents in the rear cover | two rows of 16, 6.5 x 62, pitch 17 | F41 draws only three at one end of each row | count ESTIMATE, request 107 |
| Opening in the floor of the rear cover | full width less 38 each side | F41 | SCALED |
| Castors | four twin-wheel, 50 across | F41 (5, 6, 8) | ESTIMATE |
| Connector plate | left half at y 548, a side turned to the rear, back sheet at y 583, four empty D sockets, COMM plate | outline 600P84227 figures 4-8 and 4-9 | shape from drawing; sizes and places ESTIMATE, request 108 |
| Display plug | D-type, hood drawn in toward the cable, two jackscrews; 25-way size | D43 item 8; place by figure 4-9, by eye | shape from drawing, size ESTIMATE, request 108 |
| Keyboard plug | D-type, square hood, two screws; 15-way size | K47 items 10 to 15, J | shape from drawing, size ESTIMATE, request 108 |
| Mains cord | goes into the plate through a plain bush | SM says AC cord and line filter; no picture | ESTIMATE, request 108 |
| Printer, RS-232-C, RS-366, LSEP connectors | empty D sockets without names | named in SM; no picture tells which is which | ESTIMATE, request 108 |
| Inner frame | plain posts, pan, deck, front sheet | F41 | ESTIMATE |

## Lamps and parts that open

SAS = Shugart SA850/851 service manual 39018-0, SAO = its OEM manual 39017-0 (both bitsavers). SM = 600P84227.

| Item | What it is | Source | Status |
|---|---|---|---|
| `lamp_mp_0` to `lamp_mp_27` | the segments of the four digits of the maintenance panel, seven for each digit from the left, in the order a (top), b, c (right), d (foot), e, f (left), g (middle). They show the MP code: 8888 as a test within 3 seconds of a start, then the codes of the diagnostics; 8000 on a running machine | SM pages 6-9, 6-16 and 3-2; G1 shows 8000 lit | places SCALED, meaning from document |
| 8000 in lamps | 0 to 6; 7 to 12; 14 to 19; 21 to 26 | G1 | SEEN |
| Colour lit | #ff1c18 | G1: overexposed red | hue SEEN, shade ESTIMATE |
| Colour dark | #3a0c0d on a window #220506 | no photo of it dark | ESTIMATE |
| `flap_panel`, open | falls forward to lie 4 degrees below level, its edge some 24 mm in front of the face | G1, F45 page 4-5, item 23 "Cover, Maintenance Panel" | SCALED, 4 mm |
| `flap_panel`, shut | upright in front of the panel, 33 mm high, opaque and dark | no photo; the height follows from its reach when open; F45 draws it as long as the opening is high | ESTIMATE |
| `door_fd0`, open | handle lifted, slot, edges of the cartridge guide and latch in sight | G1: the door stands open there | SCALED |
| `door_fd0`, shut | handle 29 mm lower, over the slot; two notches show above it | the same type of drive in the PERQ, photos named in perq/sources.md | taken over from that machine; that Xerox's face shows the notches too is ESTIMATE |
| Way of the door | 6.65 degrees about an axle 250 mm behind the face | SAS 2.4.3 and figure 48; see perq/sources.md | arm and time ESTIMATE |
| `button_fd0` | push bar that opens the door: "press the floppy disk drive latch" | HR, cleaning procedure; SAS 2.4.3 | from document |
| In Use lamp of the drive | none modelled. SAO puts one in the push bar, but G1 shows a plain bar; HR speaks of "indicator lights" on the front without a picture | G1, SAO 7.6, HR page 2-1 | open question |
| Slot behind the door | 43 mm deep, dark | - | depth ESTIMATE |
| Display, keyboard, mouse | no lamps | B, G1, G3, KP | SEEN |

Until December 2026 the model stood with the flap and the door open and 8000 lit; the far version was made anew.

## Display

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Outer size | 406 x 457 x 356 (16 x 18 x 14 in); front moulding 403 x 356 | CHM; B | MEASURED; SCALED |
| Front moulding's bulge | sphere, radius 750 | B: the last fit gave 724 +/- 52 | SCALED |
| Visible glass | 327 x 254, corner radius 23; the well round it 360 x 283, corner 11 | B | SCALED |
| Glass curvature | sphere, radius 690 | fitted to the oblique G1 (sister display): 620 +/- 120; B gave 378 to 719 | ESTIMATE within the fit, request 109 |
| Lit picture | fills the glass, no black border; drawn 332 x 259 so that it runs under the lip | B; HR page 2-2 gives a usable 12.8 x 10 in (325 x 254), the same as the opening | SCALED, agrees with the published size |
| XEROX strip | 101 x 13.6, top left, follows the moulding | B, D43 | SCALED; colour ESTIMATE, request 111 |
| Rear cover, sunk top field, 11 slots 7 x 62 | shape | D43 | SCALED from drawing |
| Small vents under the rear cover | 8 | D43 | count ESTIMATE |
| Acorn nut | one, low in the middle of the rear | D43, SM | position SCALED |
| Tray under the display | 354 x 160, straight sides, z 62 to 101 | width B; wider and shallower than the foot in D43 | width SCALED, rest ESTIMATE, request 109 |
| Foot | 310 x 250, z 0 to 62, sides drawn in upward | proportion to the tray from D43 | ESTIMATE, request 109 |
| Base colour | cream. B shows it black, but it shows the lower half of the keyboard just as black, and G1 and G3 show that part cream; black remains possible | B | ESTIMATE, request 109 |
| Brightness lever | under the left end of the front moulding | HR page 3-2, SM | shape ESTIMATE |
| Display cable | black, from the rear of the base | D43 | outlet ESTIMATE, request 109 |

## Keyboard and mouse

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Key pitch | 19.05 | standard pitch, assumed; all other sizes follow from it | ESTIMATE |
| Case | 488 x 208 along the slope | G1, B | SCALED |
| Slope 9 degrees, front height 31 | | G1, G3 | ESTIMATE |
| Raised field and its step | 13 inside the edge, fading to the rear | B, G3 | SCALED; height ESTIMATE |
| Key openings | main block, top row, two side blocks, space bar | B, G1, J | SCALED |
| Legends | American set | B, G3 | read from photos; lettering drawn |
| L-shaped return key; LOCK and SHIFT each one moulding with a raised pad | shoulder height about 4 below the pad | KP, G3, J | SCALED, height ESTIMATE |
| XEROX strip | 66 x 10 | B, G3 without its "1108" | SCALED; colour see "Colours, second look" |
| Slot for the cables in the rear | 290 x 11 | K47 | SCALED from drawing |
| Cable ends at the keyboard | run into the slot, plugs unseen | K47 | ESTIMATE |
| Mouse | 57 x 84 x 36, narrower and plainer than first drawn; two dark buttons 12.4 mm wide near the cable, corners rounded, black foot | `hiiri-ylaviistosta-1-curbow.jpg` and `nappaimisto-hiiri-2-ylhaalta-curbow.jpg`, laid on the plane of the keyboard, whose size is known; B | width and buttons SCALED, about 4 mm; height ESTIMATE, request 112 |
| Colours, second look | keycaps a little greyer, legends bolder, XEROX strip silver grey instead of brown, mouse buttons mid grey, keyboard cable black and thicker (8.4 mm) | `nappaimisto-vasen-ryhma-curbow.jpg`, `nappaimisto-oikea-ryhma-curbow.jpg`, `muu-xerox-laatta-nappaimisto-curbow.jpg` | SCALED by eye |
| Mains plug | American three-pin | SM says AC cord; shape is the common type | ESTIMATE |

## Inside

The processor cabinet comes apart; the display and the keyboard stay closed. More short names:
**I1** = `ref/uudet/star8010/_commons/Xerox_Star_Innards__2102303387_.jpg` (an open 8010 from its right side; a camera was fitted to it, residuals within 2 mm);
**P** = 600P84227 with its figure number; **SA** = Shugart SA850/851 Service Manual 39018-0 (bitsavers), `ref/uudet/star8010-sisus/sisus-levykeasema-SA850-*`: photos 5-2 to 5-5 and the exploded views, Shugart's own drive and not one out of a Xerox;
**SC** = flat scans of the IOP, OPT, CP and HSIO boards (bitsavers).
Left out of I1: serial numbers, dates, the owner's sticker and the marks written on the matrix label.

| Item | What is modelled | Photo or document | Kind |
|---|---|---|---|
| Frame | matt black posts, rails, deck, pan, shelf over the disk (z 374), slotted shelf under the floppy drive (z 470), wall between disk and boards | I1; P 4-1, 4-2 | right side SCALED; x depths ESTIMATE |
| Order of the steps | covers, panel, wiring, floppy, mains board, disk, supply, fans and filter, boards | P sections 3 and 4 | document; the wiring is lifted out in one piece, in truth it stays tied to the frame: SIMPLIFIED |
| Mains board | 5 white-grey plugs (6, 2, 15, 12, 3 ways), choke, 5 fuses under a clear shield, 3 hanging screws | I1 | SCALED; copper lines and hidden side ESTIMATE |
| Power supply | box 187 x 154 x 281, open at the top, its fan lying at the foot over an opening; gold chromate plate 159 x 287 with notch, red 11-way block, two 5 V bolts, two white plugs J2 and J3, plate text | I1; P 4-4 | plate SCALED; open top and place of the fan from drawing; box depth, fan size and the boards ESTIMATE; places of the plate's colour patches free |
| Wiring harness | white, blue, black, brown, violet and orange looms, ring lugs, ties | I1 | routes on the right side SCALED; wire counts behind it ESTIMATE |
| Rigid disk cover | zinc-plated, 320 x 200, window, round hole 71, four slots, two gold brackets, yellow label | I1 | SCALED |
| Rigid disk | 8 in drive: pale casting, spindle motor with 60 HZ pulley and belt, its capacitor upright under it, board | I1 through the holes; P 4-6, 3-9 | what the holes show SCALED; capacitor's place from drawing; the rest ESTIMATE |
| Side plate of the floppy drive | black, matrix label of 225 numbers, blank type plate, two tie anchors | I1 | right one SCALED; left one mirrored ESTIMATE |
| Floppy drive, which one | Shugart SA850 series behind the closed model's own bezel | the jumper figures of P name the series; P 4-5 agrees with SA in what stands where | type from document; that a given 8010 held exactly this version is ESTIMATE |
| Floppy drive, disk side | casting with bulged sides, cartridge guide with open cells, hub clamp plate, head load solenoid, head carriage, eject slide, index lamp, stepper on its plate, oval motor capacitor in a clamp, white plug, motor with slotted end bell | SA 5-3, 5-4 | places SCALED on the published 217 mm width; heights and colours ESTIMATE (black and white photos) |
| Floppy drive, board side | board 192 x 192 with its notch, chips, resistors, capacitors, 3 plugs and edge connector at their places; spindle pulley, belt, motor pulley, door switch, lock solenoid, four posts | SA 5-2, 5-5 | places SCALED; copper lines free, part values and chip marks left out; heights ESTIMATE |
| Floppy drive, left out | caution text (the strip is plain), type plate's text, approval label, serial numbers, small clips | SA | SIMPLIFIED |
| Line filter and capacitor | bright box 102 x 77, aluminium can 46 across with black boot | I1 | SCALED; depth ESTIMATE |
| Fans | two, 120 class, on one plate over the boards | P 4-2 | place from drawing, size ESTIMATE |
| Transformer | on a shelf behind the backplane, orange winding, 4-wire plug | P 4-4 | place from drawing, size and colours ESTIMATE |
| Card cage | six slots, slot 1 beside the disk: IOP, OPT, CP, HSIO, MCC, MSC; pitch 19.6 | P 3-2, 4-2 | order from drawing, pitch ESTIMATE |
| IOP, OPT, CP, HSIO boards | 381 x 271; chips, resistors, capacitors, headers, stiffeners and ejectors at their places; prints only where legible | SC | SCALED |
| MCC and MSC boards | bare green boards with stiffeners, ejectors and fingers | no picture | STAND-IN, ESTIMATE, no picture found in the second search either |
| Backplane | green board, six pairs of edge connectors, eight ring lugs and the 5 V line on the wiring side | P 3-2 | outline, slot order and heights of the lugs from drawing; rest ESTIMATE |
| Flat cables | two grey ribbons from the front edge of the boards to the disk | I1 (their edge at the left), P 4-8 | presence from photo, widths and route ESTIMATE |
| Twisted pairs | loom from the front to the rear connectors, three plug backs on the plate | I1; P 4-9 | visible run SCALED; behind the mains board ESTIMATE |
| Lower loom | from the front of the boards through the slot in the front sheet, along the pan under the disk to the rear connector plate; a tail leaves with the flat cables | P 4-9 (item 19); I1 shows coloured wires there | route from drawing; the plug at the slot, the board it starts from (slot 2) and wire colours ESTIMATE |

## Desk and arrangement

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Arrangement | processor on the floor at the left end of the desk; display, keyboard and mouse on it | S21 | from drawing |
| Desk | 900 x 745, top at 730, four square legs; group `desk` | ours, not Xerox's | ESTIMATE |
| Processor's lid under the desk top | 635 against 730 | CHM; G1 shows the same order | MEASURED against ESTIMATE |
| Way of the cables | over the rear edge to the floor, up through the open floor of the rear cover | SM gives about 6 ft for the keyboard's cable | ESTIMATE |

The far model has the desk in its one mesh.

## Views whose camera follows a photo

| View | Photo path |
|---|---|
| `ref_cabinet` | `posters/star/gallery/01` (cabinet only; the photo is of a sister unit) |
| `ref_brochure_display` | `open-sources-2026-12-22/star8010/naytto-edesta-1-nappaimisto-hiiri.jpg` (display; camera looks down 8 degrees) |
| `ref_brochure_keys` | same picture (keyboard; no single camera fits both, so it has one of its own) |
| `ref_photo03_keys` | `posters/star/gallery/03` (keyboard; the photo is tilted about 7 degrees) |
| `ref_drawing21` | `open-sources-2026-12-22/star8010/kotelo-edesta-2-viiva-jarjestelma-s2-1.jpg` (by eye) |
| `ref_display_right`, `ref_keyboard_top` | general views, no fitted camera |
