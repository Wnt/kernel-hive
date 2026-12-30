# Ampex Dialogue 80, as sold with the Cray X-MP: sources

Photos are in `ref-cray-op/`, for comparison only. **P** = `paate.png` (figure of the terminal in a Cray manual),
**S** = `sn100-paatteet.jpg` (terminals of Cray-1 SN100), **N** = `esite-nainen.jpg` and **E** = `esite-pari.jpg` (Ampex
advertisements), **D** = `datapro.jpg` (Datapro report), **B** = `d80/PCB_T.jpg`, `PCB_1.jpg`, `PCB_2_MK3880.jpg`,
`PCB_3.jpg` (logic board), **K** = `d80/Keyboard.jpg` and the `nappis-*.jpg` photos of a Cray-labelled keyboard, outside and open.

Method: the camera of each photo was solved with one set of case corners, scaled by the 19.05 mm key pitch. The logic board
is scaled by the 47.04 mm between the jack posts of its DB-25 sockets. x right, z up from the desk, millimetres.
No photo shows the rear, the underside of the display or its inside.

## Outside

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Front bezel | 390 x 257, corner radius 21, leaning back 15.7 degrees | P N D E S. The five photos give widths of 395, 388, 395, 374 and 340 (S is far away); 390 also holds the 385 mm logic board | SCALED |
| Finish of the bezel | near black, fine grain | P N D E S | SEEN, shade by eye |
| Light rim round the bezel | 10.8 | P N D | SCALED |
| Housing | 411.6 wide, 410 deep, tilted 6.2 degrees; top of the display 351 above the desk | same poses | SCALED |
| Seam round the housing | fine dark line 122 up the housing | S N E | SCALED |
| Joint behind the rim | 36 behind the front | S E | SCALED |
| Slots in the top | two rows of 22 slits, 4.6 x 2.2, at x +-118 | E; the number of slits is not countable | SCALED, count ESTIMATE |
| Slots over the rear edge | comb of 36 | E shows the comb; count and how far it runs down the rear | ESTIMATE |
| Recess of the screen | 275 x 219, left of the middle, walls sloping to a 250 x 193 opening | P N E | SCALED |
| Tube | 12 in, spherical glass of radius 500, raster 206 x 135 | text field from N E; the radius is the usual one of the size | SCALED, radius ESTIMATE |
| Mark on the bezel | CRAY over RESEARCH, INC., 58 x 11.8, dim mid grey on black | P only: a two-row mark about 61 x 16 with a brighter bar, too coarse to read; it prints mostly black where the keyboard label prints white, so it was dim. Ampex's own advertisements print a 50 mm "dialogue 80" there. Letterforms from the keyboard label in K | PROBABLE |
| Brightness knob | ribbed, under the right front corner, x 154 | S; the wording of the Ampex 230 manual | place SCALED, size ESTIMATE |
| Foot | 292 x 251, light, on a black ribbed skirt | S P N | SCALED, ribs and depth ESTIMATE |
| Rear of the foot | slot with the lower tab of the logic board in it: two 10-way switches, two DB-25 sockets, mains inlet | sockets and switches from B; that they open here follows from the shape of the tab | ESTIMATE |
| Mains inlet | IEC C14 in the 37 x 22 notch of the tab | the notch is in B, the inlet in no photo | ESTIMATE |
| Mains switch | none modelled | no photo shows one | not known |
| Underside of the display | plain, four pads | none | ESTIMATE |
| Keyboard case | about 481 x 193, light, sloping 10.5 degrees | K, P; Datapro states 11 degrees | SCALED |
| Black top plate | 467 x 179, corner radius 27 | K | SCALED |
| Keys | 98, pitch 19.05, grey-brown and blue-black through to their sides, white legends; sizes of the plain signs, the broken bar and the wide-set ENTER as in the photo | K (`nappis-top.jpg`, `nappis-keyboard-mechanism-top.jpg`) | places MEASURED, pitch is the standard |
| Keyboard label | CRAY over RESEARCH, INC., black on silver, in a sunk corner field; strokes a quarter of the letter height | K (`nappis-top.jpg`, `nappis-top-layer-removed.jpg`) | SCALED, traced |
| Underside of the keyboard | four pads, three screws, hole for the lead at x -66, MADE IN TAIWAN | K; other labels are left out | SCALED |
| Keyboard lead | round, dark, into the front of the foot | P shows it going there; exact place | ESTIMATE |
| Mains cord and RS-232 lead | C13 plug, DB-25 hood; both dive 36 mm below the desk top, through the desk's cable hole | no photo | ESTIMATE |
| Colour of the picture | white | Datapro report: white P4 phosphor standard, green or amber an option; E shows blue-white | read; Cray's choice is not proved |
| Picture on the screen | the X-MP's I/O Subsystem console, white on black | `spa/public/posters/crayconsole/desktop.webp`, from the museum's own emulator | the tube's P4 phosphor is white |

## Lamps

| Item | Modelled | Source | Kind |
|---|---|---|---|
| `lamp_caps` | the red window of the CAPS LOCK key, 4.9 x 2.5 | K (`d80/Keyboard.jpg`, 34.6 px/mm; `nappis-key-caps-face-up.jpg`) | SCALED |
| That a lamp is behind it | this key alone has no cross stem but a round opening up to its window | K (`nappis-key-caps-face-down.jpg`) | read from the photo; the lamp itself is in no photo |
| Lit when | the lock is on | the word on the key | PROBABLE; no manual of the Dialogue 80 was found, and the later Ampex 230 shows CAPS on its status line |
| Colour lit | #ff1414 | the red window; no photo shows it lit | ESTIMATE |
| Display | no lamp on the bezel | P N D E S | SEEN |
| Parts that open by hand | none | all photos | SEEN |

## Inside

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Logic board | 385 x 302 with cut corners and a tab; chips, switches, capacitors, sockets in their photographed places | B | SCALED |
| Chip markings | only what B shows; the rest are blank. U118 is read as DM74LS241N, its last digits are blurred | B | read from the photo |
| Printed numbers | U, RP, J, C and R numbers that can be read; the hidden or blurred ones are left out | B | read from the photo |
| Switch settings | OFF: SW1 6 7 9, SW2 5, SW3 3 4 8, SW4 1 4 5 7 8, SW5 4 to 10 | B | read from the photo |
| J6 | outline with two pads joined by a wire link, no plug fitted | B | read from the photo |
| Tantalum capacitor by U82 | blue and orange, lying on its side | B | SCALED |
| Processor | Z80 | file name of `PCB_2_MK3880.jpg` and the chip in it | read from the photo |
| Traces of the logic board | general pattern with upright bundles between the columns, not the true routing | B | ESTIMATE |
| Frames printed round the capacitors and the empty places | white outlines, notch marks | B | places SCALED |
| Two blue repair wires | thin, laid over the board | B | routes SCALED; the photo shows one board, others may differ |
| Rear side of the logic board | solder rows under the chips | none | ESTIMATE |
| Place of the logic board | upright at the rear, its tab in the foot | its size fits the housing, the tab fits the foot | ESTIMATE |
| Tube, coil, neck socket, anode cup | usual parts of a 12 in monitor | none | ESTIMATE |
| Monitor board | 150 x 170 with flyback transformer | none | ESTIMATE, plain |
| Power supply | transformer, capacitors, regulators on a bracket | none | ESTIMATE, plain |
| Guides, pillars, brackets | few and plain | none | ESTIMATE |
| Keyboard circuit board | green, copper pads for a capacitive keyboard | K | SCALED, traces ESTIMATE |
| Key mechanism | black plate; under each of 98 keys a black socket, a violet spring, a black square slider and a cross-shaped stem | K (`nappis-keyswitch-profile.jpg`, `nappis-no-key-switch-view-of-board.jpg`) | SCALED, two turns of the spring drawn |
| Top plate tabs, shell screws, lead plug | six tabs, four brass and two cross-head screws, six wires | K | places SCALED |
| Order of opening | housing first, then bezel and tube | follows from seam and joint; no service manual found | ESTIMATE |

## Views that repeat a photo

| view | photo path |
|---|---|
| ref_paate | ref-cray-op/paate.png |
| ref_sn100 | ref-cray-op/sn100-paatteet.jpg |
| ref_nainen | ref-cray-op/esite-nainen.jpg |
| ref_datapro | ref-cray-op/datapro.jpg |
| ref_pari | ref-cray-op/esite-pari.jpg |
