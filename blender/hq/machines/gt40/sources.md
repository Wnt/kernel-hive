# DEC GT40: what each detail is modelled from

Code: `model.py`, `display.py`, `cpu.py`, `desk.py`, `art.py`; the version that opens: `open.py`, `layout.py`, `gt40_inside*.py`, `gt40_keyboard*.py`. Desk frame in millimetres: x to the
viewer's right, y from the lower front edge of the display cover (0) to the rear, z up from the desk.
Photos and manual pictures are for comparison only: named here, neither in this repo nor on any page. All artwork is drawn.

Short names. **P** = `ref/open-sources-2026-12-22/gt40/`. **F** = P `kotelo-edesta-1.jpg`, **O** = P `kotelo-sivu-kulma-1.jpg`, **R** = P `kotelo-takaa-1.jpg`,
**K** = P `nappaimisto-sisalta-takaa-1.jpg`. **UG** = GT40/GT42 User's Guide EK-GT40-OP-002. **ED** = `GT40_Graphic_Terminal_Engineering_Drawings_Feb73.pdf`
(page numbers of the file). **11/05** = colour photo of a plain PDP-11/05 console, pdp-11.nl (sister machine, same KY11-J board). Manuals from bitsavers.org.

**Colour photos** (video frames, 2026), all in `ref/video-frames/gt40/`: **V1** = `case/gt40-edesta-kynapidike` (front, close), **V2** = `case/gt40-ja-vector-general` (running, oblique),
**V3** = `monitor/valokyna-ja-nupit`, **V4** = `monitor/vr14-kuva-ja-nupit` (control strip), **V5** = `monitor/vr14-kehys-dia` (the mask alone), **V6** = `monitor/gt40-edesta-dia` and
`case/gt40-viistosti-dia` (DEC's own colour slide, with a green cast). V1 to V5 show one privately owned machine without its side panels. Colours: read as a ratio to the white case in the same photo.

SCALED (F) = a camera was fitted to F from the measured outer sizes; it leaves up to about 3 mm. Overlaid on F, outline, glass, console and keyboard of the model fall within about 5 mm.

## Which model

| Question | Verdict | Proof |
|---|---|---|
| Display | VR14-LC, 12-inch tube, not VR17 | ED p33 "VR14-LC / -LD modified for GT40", ED p37-40 parts lists (tube 12M63); UG: GT40 picture 6.75 x 9 in, GT42 (VR17) 8.5 x 11 in; the Computing History museum lists VR14-LC. Against: the Rhode Island Computer Museum page names a VR17 assembly, but its caption says VR14L |
| Keyboard | LK40 | ED p9, 10, 15; F, O, K |
| Light pen | type 375 | museum list; F; P `muu-valokyna-375.jpg` |
| Console | KY11-JC, "gt40" | ED p190-191; F |
| `sisar-gt41`, `-gt42`, `-gt44` photos | sister models | used only where a row says so |

## Display

| Item | Modelled | Source | Status |
|---|---|---|---|
| Outer size with plinth | 501.65 W x 317.5 H x 565.2 D | UG p8 | MEASURED |
| Floor of the dish under the glass | 5.5 below the opening | F shows crease and glass edge nearly in one line; the crease of the model lies about 5 lower | ESTIMATE |
| Taper, 12.5 degree lean, corner radii 27 / 25 | as listed | F, O | SCALED (F) |
| Glass outline the mask leaves visible | 241 x 205, corner radius 40, sides bulging 3 and 10 | F | SCALED (F); radius and bulge by eye |
| Curve of the tube | spherical, radius 500 both ways | usual value for a 12-inch tube | ESTIMATE; V1 and V5 show a strong curve but give no edge to measure |
| Unlit glass | dark greyish olive | V1, V2 | by eye; kept darker than in V1, where the lamp of the camera lights the phosphor |
| Lines of the lit picture | `screen.webp`: the station's own picture, its one-pixel lines 7 pixels wide, letters 3, with a halo, mouse pointer left out; written by `gt40_art.lit_picture` | V2 | by eye after V2, where the lines are wider still |
| Depth of the glass behind the mask | about 5 at the edge | F | ESTIMATE |
| Lit picture | 171.5 high (UG 6.75 in) x 214.4; the real one is 228.6 (9 in) wide. Narrower here to keep the 5:4 of the station's picture | UG p8 | height MEASURED, width deliberate |
| Black border | about 13 at the sides, 17 above and below | follows from the rows above | ESTIMATE |
| Dished mask, flat floor, grained | floor 72 behind the lower edge; wide bend at the top and sides, tight only along the lower crease | F; two diagonal creases from the lower corners, step round the opening 9 wide at the sides and 4 at the bottom: V1, V5 | SCALED (F), step by eye from V1, depth ESTIMATE |
| Colour of the mask | near-black with a slight blue tone, satin, fine grain | V1, V2 | SHOWN |
| Control panel outline | 62 x 186, x 102.5-164.5, top z 398.5 | F | SCALED (F) |
| BRIGHTNESS knob with arrow, POWER OFF, lamp, pen jack | places and words | F; colours and shapes V1, V3, V4: gold line and words, leaning capitals, long fluted knob with a light index on a metal nut, long red lens in a dark ring, hexagonal metal nut of the jack | places SCALED (F), shapes and colours SHOWN |
| Pen, clip | barrel 134 x 7.8, two-jawed clip | F; P `muu-valokyna-375.jpg` | SCALED (F); shape behind the two light jaws ESTIMATE. The two pale plates of V1 to V5 are not modelled: F does not have them. V6 seems to show two light holders at nearly the same places, so they need not be later additions |
| Which way the pen stands | tip down, cord from the top | V1, V3, V5. In F and V6 the cord leaves at the bottom: the pen can be put in either way | SHOWN |
| Seam between the cover mouldings | z 191 | O; GT41 (sister) | SCALED |
| Slot in the cover floor for the cords | x -80..86, near the rear edge | R | SCALED, depth ESTIMATE |
| Rear plates | two plates, right one open at the upper right corner | R; ED p33, 34, 36 | SCALED (0.219 mm per pixel of the sheet) |
| Screws of the left plate, strip above the control box, place of the outlets and fuses | upper pair 93 above, lower pair 8 above, strip screws 6 below the middle of the upper outlet; outlets 36 from the middle seam | R, 0.168 mm per pixel from the pitch of the outlets; sheet 34 differs from the real machine here | SCALED (R) |
| Four flat marks on the right plate | flush rivets without slots | R | place SCALED, kind ESTIMATE |
| Inside of the cover | dark, floor and rear edge light | R: black beside and above the chassis, paint or shadow cannot be told | ESTIMATE |
| Rails in the cover | square one at the seam; slotted channel at 45 degrees in each lower corner; flat strip on the floor | R | SCALED by eye |
| Card opening | label, card edges and one connector as plain blocks | R, contents not identified | place SCALED, parts are stand-ins |
| KEYBOARD, INPUT | 14- and 24-way ribbon sockets with wire bails | R; ED p34 | SCALED + connector standard |
| X INPUT, Y INPUT, Z INPUT, Z SELECT | 7 BNC sockets | R; ED p34 | SCALED + BNC standard |
| Outlets (2), 115 VAC | round, 36 across, on ears | R; ED p34 | SCALED; pin pattern ESTIMATE |
| Fuses (3) with their words | LINE, POS, NEG | R; ED p34 | SCALED, PENDING: request 161 |
| Fan cap | 123 x 128, cap with a foot of radius 42 sloping to 31 | R; ED p34 | SCALED, height 18 ESTIMATE |
| Power control box | 116 x 93 x 46 | R | SCALED, depth ESTIMATE, PENDING: request 161 |
| Type plate | words and place; serial number left blank | R | SCALED, words partly ESTIMATE |

## Processor

| Item | Modelled | Source | Status |
|---|---|---|---|
| Outer size | 501.65 W x 133.4 H x 590.6 D | UG p8 | MEASURED |
| Console section and front | 482.6 wide, 86.9 high | ED p190, 191 | SCALED (0.1944 and 0.0925 mm per pixel); the ledge is drawn 4 deeper than the section, after F |
| Switches | 16 ADDRESS/DATA, 5 + 1 functions | ED p190; F | counted, SCALED |
| Function names LOAD ADRS, EXAM, CONT, ENABLE/HALT, START, DEP | as listed | 11/05; UG names ENABLE/HALT and START | sister machine, agrees with F |
| Cell numbers 15-0, dark and light groups of three | as listed | F | SCALED (F) |
| RUN, "gt40", lock (PANEL LOCK, POWER, OFF), key | as listed | F, O | SCALED (F); lock of bare metal V1, V2 |
| Tag of the spare key | dark oval 16 x 29 with a hole, short end below | F | SCALED (F); stamped marks cannot be read and are left out |
| Masthead | cream label 229.5 x 14.5 with a thin rounded frame; "dec" and "11" olive-gold, "graphic" pale grey, "digital equipment corporation . maynard massachusetts" in round small letters | V1, scaled from the width of the console; V2 | SCALED (V1), height ESTIMATE; letters drawn |
| Colours of the console | near-black panel; olive-gold tiles and cells 14-12, 8-6, 2-0; gold lines, pale words, yellow "gt40"; dark red windows | V1, V2, V6 | SHOWN |
| Lamps | parts of their own since December 2026, dark in the model; before, the 16 windows had their glow painted and RUN was a red bead | see "Lamps" | SHOWN |
| ENABLE/HALT tile | brighter than its neighbours | V1; not to be seen in V2 or V6 | SHOWN in one photo |
| Switches | paddles narrower at the lower end, with a dark wedge between two | V1; the sister's in `case/pdp1105-kytkimet` | by eye |
| Colour of the covers | cream white | V1, V2, V6 | SHOWN |
| Kick panel | mustard brown, not black | V1, V2, V6 (F is black and white) | SHOWN; that the skirts at the sides have the same colour is an ESTIMATE |
| Light strip | sheet that slopes down to the front | V1 | by eye |
| Black band under the switches | plain, no slots | F, V1, V6. The slotted panel in `vents/` and `case/pdp1105-*` is the sister's | SHOWN |
| Side panels, slanted skirt, light strip, kick panel | kick panel 30 high, lower ends rounded 22, 4 off the desk | F, O, R; that the sides come off: GT41 card cage photo (sister) | SCALED (F), heights within 2 |
| Rear: louvres, fan guard, breaker, cord grip, cable entry | light behind the holes of the guard, dark ring of the fan, drawn as a print | R; ED p79, 80 | SCALED (0.48 mm per pixel); tone of the holes ESTIMATE |
| Cable entry of the card cage | opening 84 x 29, the lip along its lower edge 59 above the floor of the chassis, cables over the lip, name plate below | R; ED p80 (items 21 to 25). Counted from the screws, which stand alike in both; the lip used to be 25 too high | SCALED |
| "power control" print | first line as words; two smaller lines cannot be read and are strokes | R | SCALED |

## Keyboard and cables

| Item | Modelled | Source | Status |
|---|---|---|---|
| Outer size | 422.3 W x 76.2 H x 168.3 D | UG p8 | MEASURED |
| Section, keys, cursor pad | 19.05 key pitch | ED p9, 10, 15; F | SCALED |
| Key legends | in key pitches: H 0.285, 2 0.16, SHIFT 0.49, HOME 0.45, CTRL 0.41, TAB 0.33, + and * 0.23, ^ 0.35, ~ and < 0.25 | `sisar-gt41-edesta-1.jpg`, `sisar-gt41-nappaimisto-1.jpg` (same LK40); words also K | these widths SCALED; other words stretched by the same mean; shapes a widened Helvetica, + * ^ ~ < > drawn as strokes |
| Lid | charcoal on top and in front, keys dark grey, cheeks and lower edge cream | V2, V6; in F the front only looks darker because the light comes from above | SHOWN; rear face taken as the same |
| Feet | 6 high | F | ESTIMATE |
| ON/OFF switch at the rear | black rocker with ON, 12 x 19 | K (lid off) | place SCALED, size and opening in the lid ESTIMATE |
| Cord exit at the rear | grip at the end by the cursor pad | K, O | SCALED, grip ESTIMATE |
| Place on the desk | turned 38 degrees, beside the processor | F | SCALED (F) |
| Pen cord | black, coiled, 11.6 across, 61 turns, pitch about 5 (4.4 in V1, 5.4 in V5); one loop on the lower wall of the mask, straight ends, plug with a smooth collar and a ribbed sleeve | V1, V3, V5; P `muu-valokyna-375.jpg` | SCALED by eye |
| Scope cable, keyboard coil, branch lead, grey processor cord in four loops | course and order; widths and lowest points of the loops from R, their tops are hidden there | R | SCALED by eye, tops ESTIMATE |
| Cords inside the display cover | black: one round the box in a wide bend, one from the plug under it, along the floor to the slot | R, P `kotelo-takaa-2-selitteet.jpg` | course by eye; where the grey cord joins the black one is not visible, ESTIMATE |
| Mains cord beyond the cover, its plug, BC05-C-25 connector | plug types | R names the cable; ends are not in any photo | ESTIMATE |

## Lamps

**CM** = PDP-11/05 computer manual DEC-11-H05AA-A-D, part 1, 4.5 and table 4-1. **GM** = GT40 manual volume 1, table 4-11.

| Item | What it is | Source | Status |
|---|---|---|---|
| `lamp_run` | RUN: lit while the processor runs. Behind the black front: nothing to see in V1, a red spot under the word in V6 | CM; V1, V6 | place SCALED, meaning from the manual |
| `lamp_data_0` to `_15` | ADDRESS/DATA by bit, 0 at the right: an address or the contents of one. "17 indicators" with RUN | CM; V2, V6 | place SHOWN, meaning from the manual |
| What the 16 show | only defined while RUN is dark: after a halt the address of the next instruction, after LOAD ADRS the switches, after EXAM the word. While a program runs the manual calls them undefined; in V2 and V6 all 16 glow | CM table 4-1; V2, V6 | from the manual |
| `lamp_monitor` | "red front panel light" of the display: lit when it is switched on and has mains | GM; V2, V3, V6 lit, V1, V5 off | SHOWN |
| Size of the spots | 4.6 mm, round; oval in V2, which is taken obliquely; the bloom of the photos is left out | V2, V6 | ESTIMATE |
| Colours | lit #ff1414; dark windows as in V1, dark lens wine red as in V1 and V5 | V1, V2, V5, V6 | by eye |
| Keyboard | no lamps on its boards or keys | K; ED p9, 10, 15 | SEEN |
| Parts that open by hand | none | F, O, R | SEEN |

## Inside

The terminal opens as two units: `gt40` (display and processor) and `gt40_keyboard`. No colour photo of an open GT40 processor was found: its places come from two black-and-white
figures and from the assembly drawings, its colours mostly do not.

Short names. **T** = GT40 manual, volume 1 (DEC-11-HGTVA-B-D), figure 4-28: the open processor from above, `ref/uudet/gt40/muu-sisalta-ylhaalta-nappaimisto-takaa.jpg`; **L** = same manual, figure 4-27: its
card cage from the left with every module named. **G41** = `sisar-gt41-muu-korttikehikko-sivulta.jpg` (sister model). **ED** = GT40 engineering drawings, Feb 73. **PD** = PDP-11/05 engineering drawings, revision AH,
Jul 76, and **PM** = PDP-11/05 manual DEC-11-H05AA (same processor and box). **VM** = VR14 user's manual DEC-12-HVCRT, figures 2-2, 2-3 and chapter 5; **VD** = VR14 engineering drawings, Jan 73. **VC** = video frames of
an open VR14 in colour, `massa/ref/video-frames/gt40/internals/`. The papers were read at bitsavers.trailing-edge.com, a mirror of bitsavers.org. Numbers in brackets: pages of the file.

| Item | What is modelled | Photo or document | Status |
|---|---|---|---|
| Order of the steps | cables off, display lifted off and set beside the processor, six screws of its cover; left side panel (4 screws), top cover (4 quarter-turn fasteners); display: cards, deflection sink, regulator, mask, tube | manual volume 1, 2.3.1 and 4.2.1; VM chapter 5 | documented; the right side panel, the console and the supply come out as an extra. Ways and distances are ours |
| Cords while the display comes off | plug of the keyboard cord, then the scope cable; the display rises 300 straight up off the keyboard and mains cords, which then fold back | the slot in the floor of its cover is closed at the rear (R) | way ESTIMATE: real cords bend, these are stiff |
| Modules, top to bottom | A320, M7013, M7014 (display processor); M7800 (serial line) beside the memory shield; H213 core stack beside the M930 terminator; G231, G110 (core memory); M7261, M7260 (KD11-B) | L; PM figure 1-2 agrees | MEASURED (read), slots half an inch apart |
| Size of the modules | six rows 398.5 x 214, four rows 265 x 214, thickness 1.6 | drawings of the modules | MEASURED |
| Chips, transistors, transformers and connectors on A320, M7013, M7014, M7800, H213, G231, G110, M7261, M7260 | 633 chips with 8 to 40 pins, each where the component drawing has it; big transistors, trimmers, switches, delay lines too | ED 202, 207, 212, 226, 259, 287, 365; PD 62, 84 | SCALED, about 1.5 mm |
| Resistors and small capacitors | number about right in A320 and in the discrete corners, places drawn at random | same drawings | ESTIMATE |
| Tracks on all boards, print on the chips | drawn; the print is grey dashes | none can be read | ESTIMATE |
| "dec dac" converters | two blocks 64 x 94 with a white label and the two words on black; tables as grey dashes | T | places SCALED, height 10 ESTIMATE |
| M930 terminator | plain board with two rows of resistors, two grey handles | L shows little of it | ESTIMATE |
| Handles | rail, four clips and a lever at each end on the six-row modules; four plastic handles on M7800 and H213 | L; drawing of handle 12-10711 | SCALED by eye; colours magenta for M and green for H after DEC's usual code: ESTIMATE |
| Colour of the boards | grey-green | VC, G41 | by eye |
| Frame of the box | black, opening, four bright fastener receptacles | T, L | SCALED. T gives a box about 48 deeper than the closed model has: everything along the depth is drawn into the model's 433 |
| Backplane | bright rail with a paper label (table left empty), six blocks of nine slots, wire-wrap posts, three straps, push-on tabs in three groups | T | SCALED; posts by slot number, colours ESTIMATE |
| Card guides | white, at both ends | L, PM | place SCALED, shape ESTIMATE |
| H740 supply | 132 wide, fan in front, regulator board with finned black sink, five TO-3 cases and a bridge, four box capacitors, transformer with paper-wrapped winding | T; PM figures of the H740 (280, 282); ED 82, 219; colour of the board and its capacitors VC | SCALED; length 380 instead of 416 (see the frame); small parts, chokes and the four blue cans under the board ESTIMATE |
| Fan of the supply | black frame 119, five blades | T shows the frame, ED 82 its size | blades ESTIMATE |
| Leads: red harness with white ties on the right wall, supply leads | places | T | course by eye, colours ESTIMATE |
| Console cable | flat cable from the header of M7260 | L (cable, module, place) | the way under the module and through a slot in the front plate is an ESTIMATE |
| Board behind the console | plain board with one connector | not seen | ESTIMATE |
| Display cable plug P3 | 40-way housing on the edge of A320 | T; manual 2.3.1.3 | SCALED |
| VR14 chassis | two sheet-metal boxes: left 8.81 x 15.25 x 9.94 in with a top plate and its opening, right open at the top with two rails; seam and wall between them | VM 2-3; VD; VC | SCALED (0.449 mm per pixel of VM 2-3); cut-out of the left side SCALED by eye, front frame ESTIMATE |
| Colour of the chassis | chromated, pale yellow-grey, a little metallic | VC, read against the grey of the same photo | SHOWN |
| Deflection amplifiers | two aluminium extrusions 130 x 102 x 70 together, four TO-3 cases, black ends | VD 45; VM chapter 5 | MEASURED size, fins counted by eye |
| Four cards | two A225, W684, G840 from the left, position and gain trimmers | VM 2-3; ED 33 (VR14-LC) | places SCALED; what stands on the cards and their lower edge ESTIMATE |
| Two large cans | blue sleeves | VM 2-3, VC | SCALED |
| Regulator 7007165 with board G836 | strip with four white connectors of 6, 9, 12 and 15 ways, six cans, board 133 wide | VM 2-3, chapter 5 | SCALED; parts on the board ESTIMATE |
| Regulator heat sink, transformer, capacitors, terminal strips, two hexagonal rectifiers, floor grille | as listed | VM 2-3 and chapter 5; VC (cloth on the winding) | places SCALED, heights ESTIMATE |
| High-voltage supply | bright bracket, plain black box | VM 2-3 shows it from above only | outline SCALED, height and lid ESTIMATE |
| Tube | glass behind the known face, metal band, dark cone, neck, yoke, neck magnet, neck socket | type 12M63: ED 37 to 40; shield and yoke VM chapter 5 | length 286, cone and yoke ESTIMATE |
| Magnetic shield | black, open at the rear, hole for the high-voltage lead | VM chapter 5, VC | shape ESTIMATE |
| Leads in the display | bundles in five to seven colours | VC | course and colours ESTIMATE |
| Six cover screws | three on each side at the lower edge of the upper cover | manual volume 1, 2.3.1.2: number and sides | places ESTIMATE; the closed model does not show them |
| Cords while the display is lifted | they fold back, two pass through the narrow lip behind the slot in the cover's floor | manual: the display is tilted to reach the plug | simplified. The black cord to the control box stays with the display and parts where the grey one meets it: ESTIMATE |
| Keyboard: large key board | 311 x 148, key frame 15 high, underside 38 below the key tops | ED 15, 16 | MEASURED |
| Its parts | five chips, white 40-pin memory, connector, slide switch, transistors, coupling strips | ED 16; K | SCALED; resistors by eye |
| Cursor key board | same frame, eight stems, own bracket | K; ED 10 | SCALED, lower part ESTIMATE |
| Inner end of the keyboard cord | three black leads from the clamp to the board | K | SHOWN; number and thickness by eye |
| Transmitter board M7011 | 126 x 64 on posts, 40-way header, white plug | ED 9, 10; K shows its edge | place SCALED, parts on it ESTIMATE |
| Loudspeaker | 64 across on a square frame, cone up | ED 10; K | SCALED, frame a little smaller than drawn |
| Brackets, switch holder, cord clamp | dark boxes under the boards, bright holder | K; ED 10 | SCALED, thickness ESTIMATE |
| Lid screws and tabs | four flat heads from below | ED 9 | number read, places ESTIMATE |
| Rear wall of the lid | cut out from below round the switch and the cord | follows from K: both stay on the base when the lid is off. Also in the closed model | ESTIMATE |
| Colours of the key boards and leads | green, grey ribbon; green, yellow, red, grey, blue and black wires | wire list of the drawing; boards by eye | ESTIMATE |

## Views that match a photo

| View | Photo |
|---|---|
| `ref_edesta` | P `kotelo-edesta-1.jpg` (the photo is rolled 2.4 degrees) |
| `ref_takaa` | P `kotelo-takaa-1.jpg` |
| `ref_vg` | V2, camera set by eye; there the keyboard stands in front |
