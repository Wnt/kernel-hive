# IBM PC/XT 5160 with the 5153 display: what each detail is modelled from

Code: `model.py`, `unit.py`, `rear.py`, `monitor.py`, `kbd.py`, `art.py`, `live.py`;
inside `open.py`, `boards.py`, `drives.py`, `layout.py`, `open_art.py`.
Seller photos (`ebay-2026-12-22/ibm-5160/...`) are private references for comparison only: neither in this repo nor on any page.
Short names: C = `ibm-5160/366854999560`, B = `.../298732068005`, A = `.../267827719259`, D = `.../840095212277` (5153, watermarked),
K = `.../800927492036` (keyboard). TR = IBM PC XT Technical Reference 1502237 (archive.org `IBMPCXTTechnicalReference1502237`), specifications appendix.
OA = IBM Options and Adapters, "Color Display (5153)" and "Color/Graphics Monitor Adapter", minuszerodegrees.net.
MONS = Commons "IBM 5151, 5153, 5154 monitors.jpg" (CC0). G05 = Commons "IBM Personal Computer XT with 5153 Color Monitor (53998049768).jpg" (Ethan Long, CC BY-SA 2.0).
N = `muut-lahteet-2026-12-22/ibm5160/...` (classified-ad and museum photos), V = `video-frames/ibm5160/...`: both private references for comparison only, like the seller photos.
MEASURED = printed in a document or a connector standard; SCALED = measured in a photo rectified to a known size; ESTIMATE = no source shows it well enough.

| Item | Modelled | Source | Status |
|---|---|---|---|
| System unit, outside | 500 x 410 x 142 mm | TR | MEASURED |
| Front moulding | 38 mm deep at the bottom, face leans 21 mm over its height, corner radius 10 | C/07, B/01 | SCALED |
| Sheet cover | 372 mm long, 496 wide, corner radius 10, folds in 22 mm underneath, 1 mm sheet | C/07, C/04, C/09; sheet thickness ESTIMATE | SCALED |
| Front vents | 17 slots, pitch 7.6, 3.0 x 37.5 mm, round ends | B/01; width N/logo-etu-01, N/ritila-etu-01 | SCALED |
| Front badge | 26 x 27 mm, eight-bar IBM, "Personal / Computer / XT", bars 0.58 of their pitch, dark joint round the plate | A/03, B/01; layout and bars N/logo-etu-01 | SCALED, letters traced, small text in a stand-in serif |
| Drive opening | 320 x 103.5 mm, funnel to 311 x 88 mm, 31 mm deep | B/01, C/02 | SCALED |
| Diskette drive front | 149 x 85.5 mm: raised band, slot, lever, finger well, red lamp, moulded IBM | C/02 | SCALED; relief depths ESTIMATE |
| Fixed-disk front | 149 x 85.5 mm: vent row of three slits with ribs, red lamp 6.6 x 3.4, moulded IBM | C/02, A/03 | SCALED; relief depths ESTIMATE |
| Rear panel | black sheet, 4 mm inside the cover rim, lip to 3 mm above the desk | C/04 | SCALED |
| Cover screws | 5 slotted hex screws at the corners and top middle; 4 smaller supply screws | C/04 | SCALED |
| Fan opening | round, 77 mm, nine louvre slits at 8.2 mm pitch in a bare metal sheet; black behind | C/04; N/kotelo-takaa-02 | SCALED |
| Mains inlet | IEC C14: shroud, three blades, black flange, two rivets; left empty, no cord | C/04; blade sizes IEC 60320 | SCALED + MEASURED |
| Display outlet | IEC C13 face: three slots, black flange, two rivets | C/04; IEC 60320 | SCALED + MEASURED |
| Power switch | red paddle in a black well on the right side, On / Off marks | C/07 | SCALED |
| Type label | 64 x 64 mm, full wording | C/04 | SCALED, stand-in Helvetica |
| Rear number plate | 25 x 26 mm "5160" | C/04 | SCALED |
| Barcode strip | 19 x 84 mm, bars invented, number left out on purpose | C/04 | SCALED |
| Stamps | "OK 27" capsule, "HI POT" circle | C/04 | SCALED |
| Cassette cover plate | 27 x 72 mm with one screw and a slot | C/04 | SCALED |
| Keyboard socket | 5-pin DIN 41524 in a 20 mm hole | C/04; DIN 41524 | SCALED + MEASURED |
| Expansion slots | 8 at 20.32 mm, in a stamped recess 166 x 93 mm | C/04; TR pitch | SCALED; recess depth 8 mm ESTIMATE |
| Slot 8, serial | DB-25 male, 25 pins, jackscrews 47.0 mm apart | C/04 | SCALED + connector standard |
| Slot 6, diskette adapter | DC-37 female, 37 holes, jackscrews 63.5 mm | C/04 | SCALED + connector standard |
| Slot 2, Color/Graphics Adapter | DE-9 female (five-hole row to the left) 40.5 mm below an RCA jack | IBM's own bracket: `ebay-2026-12-22/ibm5160-osat/117424157443/04`; card photo minuszerodegrees.net/5150_5160/cards/ibm_cga.jpg; OA adapter p. 2-3; slot D/08 | SCALED (request 29 answered in part: the card only loose, also N/sisus-cga-kortti-01); set among the cards of C/04 |
| Fixed-disk adapter | a blank bracket (the XT card has no rear connector) | C/04 | SCALED |
| Perforated strip underneath | 3 staggered rows on the left cover flange, printed, not cut | C/09 | SCALED, printed |
| Slot brackets, socket plate, louvres | bare grey metal; C/04 shows them tarnished yellow | N/liittimet-korttipaikat-01, -02, N/logo-takaa-01, N/kotelo-takaa-02 | colour by eye |
| Feet | four cork pads, 42 mm, not quite in a rectangle | N/kotelo-pohja-01 | SCALED, height ESTIMATE |
| Underside openings | round hole with a grommet (40 mm outside), two slots 34 x 17 mm with a metal tab in each | N/kotelo-pohja-01 (bare chassis) | SCALED; flat, depth not modelled |
| 5153, outside | 392 x 297 x 407 mm | OA display p. 1 | MEASURED |
| 5153 front | opening 341 x 225 mm, control panel 43 wide; it runs into the walls of the opening at the top, right and bottom, with a step only on its left | MONS, G05, D/11, V/monitor/5153-nupit-WChfETV2MXc-03m31s | SCALED |
| 5153 recess round the tube | flat strip 4 mm behind the control panel | step against the knob length in D/01, D/11 | SCALED; depth of the panel itself (6.9 mm) ESTIMATE |
| 5153 visible glass | 268 x 185 mm between the corners, sides bowed 2.5, bottom 4.5, top 3.5 mm | D/01, D/03, D/11 fitted together; N/naytto-5153-etu-01 | SCALED |
| 5153 curve of the glass | radius 650 mm, middle 11 mm behind the front | camera fit to text and glass edge: D/01 + D/11 give 643 mm (standard error 36), with D/03 added about 740 to 800; 570 to 880 fits nearly as well | SCALED, weak: 570 to 880 possible |
| 5153 picture | 248 x 176 mm on the glass | width D/01, D/03, D/11 (245 to 256 mm). Height differs between units (V.SIZE): 139 to 146 mm in D, close to the top edge in V/monitor/5153-kilpi-nupit-WChfETV2MXc-15m45s | width SCALED, height ESTIMATE |
| 5153 badge | 20.5 x 27 mm with red, green and blue squares | MONS, G05, D/01, V/monitor/5153-kilpi-nupit-WChfETV2MXc-15m45s | SCALED |
| 5153 lamp and knobs | green 5 mm lamp; power, contrast, brightness: 16 mm black ribbed knobs with white signs | MONS, G05, D/11, V/monitor/5153-kilpi-nupit-WChfETV2MXc-15m45s | SCALED |
| 5153 top grille | 57 grooves at 5.4 mm crossed by 15 bars, ribbed strip and two corner pads in front | MONS, D/01; groove section A/05 (same grille on a 5151) | SCALED |
| 5153 seam and rear shape | seam 78 mm behind the front, a thin dark line; rear corners radius 22 | G05, D/09, V/case/5153-kulma-sauma-WChfETV2MXc-02m45s | SCALED |
| 5153 rear hump | face 146 x 112 mm, 45 mm deep | D/09, D/06; shape and vents agree with N/naytto-5153-takaa-01 (cracked unit) | SCALED; depth ESTIMATE. PENDING: request 26 (straight from behind, sides) |
| 5153 rear vents | 3 x 5 slots on the top slope, 2 x 5 on each side | D/09 | SCALED |
| 5153 rear labels | "5153" plate 28 x 28; type label 74 x 48.5, number left out | D/09, D/06 | SCALED |
| 5153 mains inlet | IEC C14 in the lower strip; left empty | D/09 (photo shows it plugged) | place SCALED, blades MEASURED (IEC 60320) |
| 5153 video cable exit, V.SIZE, V.HOLD, blank label field | framed exit; two slotted shafts with moulded names; empty field | D/09; OA display p. 2 | SCALED |
| 5153 video cable | 1.5 m, moulded hood, DE-9 male | OA display p. 1; plug drawing minuszerodegrees.net | hood shape after the MDA hood in B/05, ESTIMATE. PENDING: request 28 (the DE-9 plug) |
| Keyboard, outside | 500 x 200 x 57 mm with knobs and feet | TR | MEASURED |
| Keyboard case | 462 wide, flat bottom, 17 mm nose, 40 mm round rear, ridge bar behind the keys | K/01, K/03, C/07, C/08 | SCALED |
| Keys | 83 keys at 19.05 mm, stepped wide keys, two greys. Legends: letters and keypad figures 4.1 mm high, figures and signs of the top row 3.15, words 2.3 to 2.55; base lines, broken bar and arrows as in the photos | K/01, K/03, A/01; legends K/02, K/03, K/04 | SCALED, stand-in Helvetica |
| Keyboard badge | 26 x 26 mm, "Personal / Computer" in a bold italic serif, dark joint round the plate | K/02 | SCALED, stand-in Times |
| Tilt knobs and feet | disc 36 mm with an upright lever, blade foot 17 mm out (TR height 57 mm), both ends | C/07, C/08, G01 | SCALED |
| Keyboard cord | black coil 18 mm across with straight ends, rear boot, 5-pin DIN plug with a knurled grip at the cord end | K/01, K/03, K/05, K/06, D/01 | SCALED |
| Mouse | PC Mouse of Mouse Systems on its metal pad, see "Mouse" | V, LGR | see there |
| Mains cords | left out, both inlets stand empty | - | choice, as on the other machines |

## Mouse

The stations vision and msdoswin1 are driven with a mouse. Visi On's own was a Mouse Systems M-1 with two buttons; only retouched pictures of it were found (N/sisar-visicorp-*).
Modelled instead is the maker's own PC Mouse, model M3, with the same case and the same serial protocol. LGR = stills in V from the video cBhA25qjL8Q, a set of 1986.

| Item | Modelled | Source | Status |
|---|---|---|---|
| Case | 67 x 95 mm, 31 high at the palm and 21.5 at the buttons, joint 8 above the desk | LGR 01m55s, 02m50s, 03m10s | proportions SCALED, size ESTIMATE |
| Buttons | three, 12.2 x 34 mm | LGR 01m55s | SCALED on the case |
| Plate "PC MOUSE" | 23 x 12 mm | LGR 01m55s | SCALED on the case, stand-in Helvetica |
| Pad | 235 x 197 mm, aluminium with a printed grid | LGR 05m10s | proportions SCALED, size and pitch of the grid ESTIMATE |
| Box in the cord | 25-pin socket, cord at one end, round hole for the mains adapter | LGR 03m35s, 04m05s | width SCALED on the connector, length ESTIMATE |
| Mains adapter of the mouse | left out, like the mains cords | - | choice |

## Lamps and parts that open

GTO = IBM 5160 Guide to Operations 6322511, April 1984 (lo-tech.co.uk). TMU = Tandon TM100-1/-2 Product Specification and User's Manual, 1984 (retrocmp.de).
UL = minuszerodegrees.net `tandon_tm100-2_under_front_latch.jpg`, the raised lever of an IBM drive from below. KP = the same Tandon front in a Kaypro II, `ebay-2026-12-22/kaypro-ii/257618007105/04` and `/11`, one lever down and one up.
All photos are private references for comparison only.

| Item | Modelled | Source | Status |
|---|---|---|---|
| `lamp_fd0`, In-Use light | round red lens 4.8 mm at the lower left of the diskette drive; on while the system uses the drive | place C/02; meaning GTO p. 3-16, drawing p. 1-21; unlit lens KP | SCALED |
| `lamp_hd`, fixed disk | red window 6.6 x 3.4 mm with a pale rim, in the second vent opening; reads and writes of the disk | place C/02, V/drives/kiintolevyn-etulevy-lahelta; the unlit red darkened after the same frame | SCALED; meaning ESTIMATE, not stated in GTO |
| `lamp_monitor`, Power-On indicator | green lens 5 mm above the three knobs of the 5153; lit when display power is on | GTO p. 3-19; unlit V/monitor/5153-edesta-sammutettuna and 5153-nupit | SCALED |
| Lit colours | green #86ee05; red #ff2a18 | green measured in V/monitor/5153-kilpi-nupit-WChfETV2MXc-15m45s. Red: hue after the lit lamp of another, half-height drive in V/monitor/5153-etuviisto-WChfETV2MXc-12m16s | green MEASURED; red ESTIMATE for both drives |
| No other lamps | none on the 83-key keyboard, no power lamp on the system unit | K/01, K/03, C/02, B/01; GTO chapter 3 names none | seen |
| `lever_fd0`, load lever | the door in the middle of the slot; its lip swings out and up, and it ends up lying in the top of the opening | "Lift the load lever", GTO p. 1-21 with drawing, p. 3-16; KP, UL | seen |
| Turn of the lever | 85 degrees about a rod 18 mm above the foot, 6 mm behind the front; the rod goes 4 mm up and 2 mm back with the clamp arm | end positions fitted to KP and UL: the lip stands about 11 mm proud at the top of the opening | ESTIMATE, about 5 degrees and 3 mm; 0.3 s ESTIMATE |
| Back of the lever | hollow, with cheeks, two lugs on a brass rod, label "48 TPI DSR" | UL | SCALED by eye, stand-in Helvetica |
| Behind the lever | hollow 52 mm deep behind the front; end of the clamp arm with two screws, two feet, ledges for the diskette | UL; depth, feet and ledges ESTIMATE; date stamp of the arm left out | partly ESTIMATE |
| Red power switch | does not move | C/07 | choice |

## Inside

Short names: C/11 = C's photo of the open machine; W = `ibm5160-osat/336395021340/13` (same set-up from above); S = `ibm5160-osat/366802935534` (C's machine again).
MZ = minuszerodegrees.net photo of the Xebec adapter; ST = Seagate ST406/412/419 Service Manual, October 1983 (exploded view p. 60).
Board photos were squared up with four known points; `layout.py` keeps the places in the photos' own pixels.

| Item | Modelled | Source | Status |
|---|---|---|---|
| Which parts | TM100-2, ST-412, Astec 130 W supply, four adapters in slots 2, 5, 6, 8 | C/11, S; rear of C/04 | SCALED |
| System board | 305 x 216 mm, eight slots, 97 chips and sockets with their marking, tantalum capacitors, switch block, supply and keyboard connectors | `ibm5160-osat/960201190773/01` | SCALED; heights of parts ESTIMATE; tracks invented |
| Color/Graphics, diskette and asynchronous adapters | outline, chips, markings, contacts | board photos of the same part numbers in `ibm5160-osat`; colour of the graphics board C/11 | SCALED; some small parts left out; solder side ESTIMATE |
| Fixed disk adapter (Xebec, 1501492) | 67 chips, three trimmers, cable headers at the front end | MZ; C/11 | SCALED; marking of the small logic chips partly filler |
| Slot order of the cards | graphics 2, fixed disk 5, diskette 6, serial 8 | C/04, C/11 | SCALED |
| Diskette drive, top | circuit board 143 x 131 mm with its parts, red plugs 8 to 13, blue edge connector, clamp arm | C/11 | SCALED; marking of the chips partly read |
| Diskette drive, below the board | spindle, motor, belt, stepper | general build of the drive | ESTIMATE |
| Fixed disk lid | outline, ten screws, three slits, FRAGILE and WARNING labels (Japanese line left out) | C/11, W | SCALED |
| Fixed disk, open | two discs, hub, head carriage | ST | drawing; sizes ESTIMATE except the 130 mm discs |
| Fixed disk circuit board | plain board | none found | ESTIMATE |
| Power supply | box, fan slots (eight columns of three, two of two), both yellow labels; serial number and date left out | C/11 | SCALED |
| Leads of the supply | P8 and P9 in their colours, one plug a drive | V/internals frames; TR | colours SCALED, route ESTIMATE: round the corner of the supply, the drives' leads in front of the board's |
| Ribbon cables | blue-striped, 34 wires, 34 and 20 wires | C/11 | route simplified, ESTIMATE |
| Chassis | front sheet with two openings, perforated speaker field, drive shelf, plates, card guides with a groove (its depth ESTIMATE), bare floor and two hooks under the supply | N/sisus-runko-01, V/internals frames | SCALED by eye, about 5 mm |
| Loudspeaker | 57 mm, behind the front at the left, its magnet clear of the long card in slot 2 | B/08, V/internals frames | SCALED; sideways place ESTIMATE |
| Order of taking apart | cover screws, cover, cables, adapters, drives, supply, system board | V/case, V/internals frames | follows the videos |
