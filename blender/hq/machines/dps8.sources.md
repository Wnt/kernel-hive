# Honeywell VIP7201 (Multics station, id `dps8`): what each detail is modelled from

Code: `dps8.py`, `dps8_case.py`, `dps8_rear.py`, `dps8_keys.py`, `dps8_art.py`. Machine frame in millimetres: x to the
viewer's right, y from the front lip (0) to the rear, z up from the lower edge of the cabinet (feet 9 mm below it).
Photos are private references: named here by path, neither in this repo nor on any page.

Only the terminal is modelled here; the DPS-8/M cabinets are a separate machine, `dps8_racks`.

Short names: **B**, **D**, **P** = `open-sources-2026-12-22/dps8/nayttopaate-vip7201-01.jpg` (front), `-05.jpg` (rear), `-04.jpg` (rating plate);
**A**, **C**, **E** = terminals-wiki.org, Honeywell VIP 7201, photos 1 (front, oblique), 2 (rear, from above), 3 (sockets, close);
**M** = VIP7201 Reference Manual CP92-01A (1983), figure 1-1; **M2** = figure 2-5, **M3** = figure 3-1 (keyboard); **SG** = VIP7201 Setup Guide CP91-00A (1982).
Both manuals: archive.org, bitsavers collection.

SCALED = one set of points and six cameras (A, B, C, D, E, M) solved together; scale from the 47.04 mm between the jackscrews of a 25-way
socket and the 19.05 mm key pitch. The model's edges drawn back through the cameras lie within about 3 mm of the photos; scale is good to 2-3 %.

## Which terminal is in which photo

| Photo | Evidence | Verdict |
|---|---|---|
| A, B, C, D, E, P | rating plate INDEX NO. VIP 7201 on P and E; same moulding and badge on the others | the model for the display unit |
| `nayttopaate-vip7201-02.jpg`, `-03.jpg` | white keyboard with a flat ribbon cable | NOT this terminal's: its KB socket is a small modular jack, and both manuals show a low black keyboard with a pad and a coiled cord. The keyboard is not used; the mains plug at the picture's edge is |
| M, M2, M3 | Honeywell's own manual for this model | the model for the keyboard |
| `nayttopaate-vip7200-*`, `sisar-vip7300-*`, `ebay-2026-12-22/dps8/189011384394/` (VIP 7814) | other models | not used |

## Does it suit a Multics site?

Yes. **F** = `muut-lahteet-2026-12-22/dps8/naytto-konsolipaate-ford-03.gif` on multicians.org/site-ford.html (alternative text "Multics system console at Ford shutdown"; the caption under it says "main console"),
shows this display unit (same fascia, badge, dots, switch, sun mark and knob) with the same black keyboard, as the main console of an 8/70M site, shut down
on 25 April 1997. No type plate is legible in it: the match is by shape. The bibliography of multicians.org also lists the VIP7201 Reference Manual (CP92, July 1983).
Asynchronous, EIA RS-232-C or RS-422-A, 300 to 19 200 baud, 24 lines of 80 (M).

Other Multics rooms show what looks like the older one-piece VIP 7200 family (indicator column, divider, badge at the lower right; no type plate legible):
`pilvi-refs/dps8/peripheral-01-dpu-mainz1196.jpg` (on the DPU, Mainz), `front-06-row-colour-systemx.jpg` (System X, with a "Multics" strip over the keys) and
probably `front-04-row-and-end-overview-mainz1202.jpg`. It is not modelled: only its front is known. PENDING: request 217.

The phosphor is green (P31, M; F); the station's picture is amber, and is shown as it is.

## Display unit

| Item | Modelled | Source | Status |
|---|---|---|---|
| Outer size | 427 W at the lower edge, 420 above x 311 H (320 with feet) x 374 D | A, B, C, D | SCALED |
| Front lip, undercut foot | lip's lower edge at z 65-66, closed corner behind it at z 64, foot set back to y 30 at the bottom; the flanks run smooth past it | A, B, C, M | SCALED |
| Flanks and top | 427 at the lower edge, 420 at z 110, 374 at z 295, rounded over; top 6 higher in the middle | A, B, D | SCALED |
| Taper to the rear | 374 wide at the bottom rear, 352 at z 175 | C, D | SCALED |
| Square side view | not seen in any photo; follows from C and M | C, M | SCALED, PENDING: request 143 |
| Seam between front frame and hood | parallel to the front, y 54 at z 68 to about 103 at the top | C | SCALED |
| Black fascia, over the top | 344 to 333 wide, lower corners r 20, leaning 11.5 deg, back to y 83 on top | A, B, C, M | SCALED |
| Bevelled border of the fascia | 5 wide, face 2.2 lower | A, B | width SCALED, depth ESTIMATE |
| Mouth of the tube | 260 x 193, corner r 13 | A, B | SCALED |
| Groove right of the tube | x 115, full height | A, B | SCALED, width ESTIMATE |
| Wordmark | redrawn from the SG title page, 9 % taller for its width on the badge, plate and back | A, C, D, P | proportion SCALED, 5 % |
| Badge | wordmark 43.6 wide, plate 46.6 x 13, white on black | A, B; letters redrawn from SG title page | SCALED |
| Power switch | push button 12.4 x 10.8 in a square well, filled and open dot above | A, B; M (power switch) | SCALED |
| Brightness | sun mark, knob 14 dia, 10 long | A, B; M | SCALED, length ESTIMATE |
| Hood recess | 316 wide between rims, 5 deep, walls at 45 deg, lower corners r 7, over the top and down the back to z 93 | C, D, E | SCALED, depth ESTIMATE |
| Slots | 43: 37 full, 3 short at each end, pitch 7.16, 2.5 wide | C, D | counted, SCALED; width ESTIMATE |
| Blank squares by the short slots | 19.6 x 21.5 | C | SCALED |
| Raised name on the back | 171.5 wide, 4 proud, inside one hairline 218 x 46 with round corners | C, D, E | SCALED |
| Port niche | x -9 to -158, wall at y 350, open below | D, E | SCALED |
| MAIN, AUX | two 25-way sockets (female), yellow metal, two hex posts each 47.04 apart, wide row up | E, D; M (EIA ports) | SCALED + connector standard |
| KB | opening 13.4 x 20.6 with a small modular jack inside | E, D | SCALED; jack's inside ESTIMATE (four-wire, latch below) |
| Raised words MAIN, AUX, KB | 4.2 mm capitals | E | SCALED |
| Rating plate | HONEYWELL, INDEX NO. VIP 7201, TI NO. 03850 112 002, WIRES 2 +G, 60 HZ, 1.5 AMPS 115 VOLTS 1 phase, made in Taiwan, CSA and UL marks | P, E | SCALED, text MEASURED |
| Serial sticker | the word "serial" only; the number is left out | E | SCALED |
| Black warning sticker | two bands, round right corners; line ends "...CONNECT SUPPLY", "...UE, DEBRANCHEZ", "...LE COUVERCLE." are legible, the rest of the text is ESTIMATE | E, D | SCALED, text partly ESTIMATE |
| FCC sticker | three lines, wording of the notice in SG; line ends legible | E, SG | SCALED, text partly ESTIMATE |
| Mains cord | fixed, grey, 8 dia, out of an arched notch at x 67 | C, D, E | SCALED |
| Mains plug | grey moulded three-pin plug: flat-sided block 26 x 22 x 45, bevelled edges, short round collar | `nayttopaate-vip7201-02.jpg` (right edge), `-03.jpg` (lower right) | shape from the photos, size ESTIMATE; that the cord there is this terminal's own is very likely, not proven |
| Bottom, rear | steel plate, three screws at the rear edge, two round feet with black pads | E | SCALED |
| Bottom, front | two slim white pegs without pads, x -105 and 105 | E (low angle) | x SCALED, y 120 ESTIMATE (E gives 90-210), PENDING: request 143 |
| Ventilation slots | a denser block in the middle (x -13 to -70), longer bands on both sides | E (low angle) | blocks and column pitch 4.7-5.3 SCALED; slot size, row pitch and the ends of the bands ESTIMATE, PENDING: request 143 |

## Glass

| Item | Value | Source | Status |
|---|---|---|---|
| Tube | 12 in, green P31 | M | MEASURED (manual) |
| Outline seen | 250 x 178, corner r 8, sides bowed 1.8 | A, B | SCALED |
| Radius of the face | 500, sphere | B: sag of the lower edge, 6.8 mm at 19 deg | SCALED, 450-600 |
| Colour | dark, faintly green, about #2e3630 as shown, over the whole glass | not the photos' tone: A and B show an unlit or barely lit tube in room and flash light, mid grey-green, 0.45-0.58 of the case. Here the terminal is on, and on that tone the amber text could not be read from 1.5 m | CHOSEN for legibility. The rim outside the picture has the same tone, so that the picture has no visible edge |
| Middle of the glass behind the panel | 13, so 27 at the left and right edges | A, B | SCALED (edges), middle follows from the radius |
| Lit area | 200 x 150, middle of the glass | A: block cursors in the first column and the last line | SCALED, height set to 4:3 |

## Keyboard

| Item | Modelled | Source | Status |
|---|---|---|---|
| Outline | 407 x 176, corners r 4, front edge rounded over about 13 | M: own camera from 41 key legends, then the case edges | SCALED |
| Height and slope | 27 at the front (before rounding), 47 at the rear, 6.4 deg | the same solution: 24-28 and 44-50, 5-7 deg | ESTIMATE, PENDING: request 142 |
| Keys on the case | middle of the top row 124 behind the front edge | the same solution (122-126) | SCALED |
| Keys | 92, layout and legends | M3 | MEASURED (manual), pitch 19.05 |
| Colours | light grey typing keys, dark grey function keys, black pad, white legends | M (text and figure 1-1), F (small, flash) | shades ESTIMATE, PENDING: request 142 |
| Blank key left of BREAK | dark grey, no legend | M shows a dark cap; M3 draws it light; M's key test calls it blank | tone from M |
| Cap shape | sculpted, 12 high | M (small) | ESTIMATE, PENDING: request 142 |
| Coiled cord | from the left side to KB, black | M | route SCALED, coil ESTIMATE |
| Pad key right of 9 | underscore | M3 (a dash; minus or underscore is not clear) | ESTIMATE |
| Tilt pegs, feet, label underneath | two pegs from the manual's text; no label drawn | M | ESTIMATE, PENDING: request 142 |

## Reference views

| View | Photo |
|---|---|
| `ref_front` | A |
| `ref_front_b` | `open-sources-2026-12-22/dps8/nayttopaate-vip7201-01.jpg` |
| `ref_rear` | C |
| `ref_rear_d` | `open-sources-2026-12-22/dps8/nayttopaate-vip7201-05.jpg` |
| `ref_ports` | E |
| `ref_manual` | M (scan) |
