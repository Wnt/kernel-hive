# DEC VAX-11/780: sources

Model: `vax780_racks`, two cabinets and an empty table; parts in `vax780_case.py`, `vax780_rear.py`, `vax780_art.py`. Composition: the
two cabinets of the Computer History Museum's picture, 102696007. The terminal is the separate model `vt100` (`vt100.sources.md`), set on the table by "with".

Documents (bitsavers): **HB86** VAX Hardware Handbook vol. 1, 1986; **UG** VAX-11/780 Hardware User's Guide EK-11780-UG-001;
**IN** VAX-11/780 Installation Manual EK-SI780-IN-002; **MP** print set MP00539, Unit Assy 11780-0-0.
Photos (local comparison only, never in the repo; folder `pc/ref/muut-lahteet-2026-12-22/vax780/`): **chm-01** front, **chm-02**
doors open, **kilpi-1** name plate, **gunkies-2** oblique, **kotelo-etu-1/-2/-4**, **kotelo-sivu-1** bare frame.
Second set, `pc/pilvi-refs/vax780/`: **ci** expansion-02 (CI cabinet, front and right end), **f02** front-02 (doors off), **austin** (stripped machine), dwg-07,
-08, -14, -16. Third, `pc/ref/video-frames/vax780/`: **vcf** (rear, VCF Midwest), **msp** (open rear door with its slots, cooling test). No colour was taken from the badge video.
"SCALED" from chm-01 = 3.717 mm per pixel, checked against the slot pitch, which comes out at half an inch.

| Item | Modelled | Source | Kind |
|---|---|---|---|
| CPU cabinet | 1181 W x 762 D x 1530 H | HB86 p. 5-5 (46.5 x 30 x 60.25 in; its "181.1 cm" is a misprint) and A-14 | MEASURED |
| Expansion cabinet | 692 W x 762 D x 1530 H | HB86 p. 5-7, figs 5-3, 5-4 | MEASURED |
| Gap between cabinets | 29 | chm-01 | SCALED |
| End panels | 20 thick, z 100-1530, all four corners round (28-30), flat face, hung on key buttons; the expansion cabinet has only the left one | chm-01, ci, dwg-07 | SCALED; corner radii from ci |
| Header | blue cover edge z 1479-1521, smoked strip 45 high, blue ledge 7 | chm-01, kilpi-1 | SCALED |
| Black slits beside the cover | 7 at both ends of the CPU cabinet, 12 at the expansion cabinet's left; the strip stops 6 and 8 short; the ledge runs through | chm-01 | SCALED, +-3 |
| Dark line between doors and end panels | 6, unbroken | chm-01 | SCALED; the same width at the rear is an ESTIMATE |
| Open right side of the expansion cabinet | near black, an olive edge at the front post | chm-01, the gap | by picker; what fills it is not seen |
| Top of the cover | plain, front edge radius 9 | IN fig 1-4, gunkies-2; from below dwg-07 | ESTIMATE, PENDING: request 196 |
| Front doors | 563, 563 and 656 wide, z 109-1423 | chm-01 | SCALED |
| Door slots | 38, 38 and 40 columns, 4 rows of 51.5 x 7.1, pitch 12.7, half-round ends | counted and scaled, chm-01 (dark share of the pitch 0.55, in front-01 0.57, in ci 0.58); round ends ci and vents/oven-ritila | SCALED, width +-0.3 |
| Flush latches, locks | 33 x 76 and 22 dia, on the two left-hinged doors | chm-01 | SCALED; relief ESTIMATE |
| "digital", "VAX 11/780" | 132 wide; 148 wide; letters traced | kilpi-1, places from chm-01 | SCALED |
| Control panel: controls, wording, colours | 2 rockers, 4 lamps, 5-position lock | UG fig 2-1, table 2-1; dwg-14 | READ off the drawing |
| Control panel: places | x 815 ... 1037 from the left edge | chm-01, f02; shapes dwg-14 | SCALED; text size and relief ESTIMATE, PENDING: request 195 |
| Dark square at the strip's right end | 21 x 19, 14 from the strip's end | chm-01, logos/vax-kilpi-kaapin-ylareuna (video, for size only) | SCALED; its nature unknown |
| Lamps RUN and POWER lit | green | UG table 2-1 (running machine) | our choice |
| Door insides | cream tray, stiffeners, black frames round the slot fields | chm-02 | SCALED, relief ESTIMATE; no mesh modelled, whether a fine screen belongs there is open |
| Frame | yellow-zinc posts, drilled rails, head and foot rails | chm-02, kotelo-etu-2/-4, kotelo-sivu-1, IN fig 1-12 | ESTIMATE sizes |
| Base, channels, feet, casters | base z 59-108, pads 50 dia, casters 72 dia | chm-01, IN fig 1-6 | SCALED; casters ESTIMATE |
| Rear doors, CPU | two, z 607-1500, hinges outside, one lock | MP p. 13, IN fig 4-1 | SCALED off the drawings |
| Colour of the rear | charcoal doors and plenum | vcf, msp, austin rear-01; dark through the open front in chm-02 | by eye; exact shade ESTIMATE, PENDING: request 194 |
| Slots in the CPU rear doors | 4 rows, round ends | msp shows 4 rows; mesh behind: austin rear-01, MP p. 13 | SCALED; 38 columns and the slot width ESTIMATE |
| Exhaust plenum, CPU | 1135 x 368, 4 rows of 80 slots, hook at the middle of its top | MP p. 13, IN fig 4-1, dwg-08, vcf | SCALED; columns counted from the pitch |
| Rear door, expansion cabinet | one full-length door, hinged on the front's left; a 2-row and a 4-row slot field over mesh | dwg-16; the two dark mesh fields seen through the cabinet in chm-02 | door from the drawing; field heights and 25 columns SCALED through the cabinet, about 40 mm uncertain, PENDING: request 194 |
| 869D power controller | 482.6 x 133, all legends drawn | IN fig 9-31 | SCALED; colours ESTIMATE |
| Terminal cover box, black cord, twist-lock plug | box 124 x 121; L21-30P type | MP p. 13, IN fig 1-14 | SCALED; plug relief ESTIMATE |
| I/O connector panel, CPU | 10 openings, the seventh filled | MP p. 13 | SCALED |
| Power controller, expansion cabinet | zinc plate with a recess, conduit box, breakers, low behind the front door | chm-02 | SCALED, relief ESTIMATE |
| Grey cord of the expansion cabinet | 15 dia, drops 310 from the left edge | chm-01 | SCALED; its rear end and plug ESTIMATE |
| Blue of the cover and ledge | #346196, a mid blue, hue 212 degrees | that it is blue: **front-03** against badge-01 (below); the shade: chm-01 (hue 218) and ci (204-212, beside a neutral white panel) | by picker |
| Other colours | cream, charcoal strip, zinc | chm-01, ci, front-02, kotelo-etu-1 | by eye beside the photos |
| Table | 1100 wide x 800 deep x 720 high, dark top, black frame | HB86-era brochure cover shows a dark-brown top | ESTIMATE |

Turquoise or blue? Blue. badge-01 shows turquoise (hue 174) because its light is warm: the white letters there are beige. front-03 is the same machine
under flash, with grey-white panels, and its cover is blue (hue 204). chm-01, chm-02, front-02, and gunkies-2 are blue
too. front-01 measured 181 only because of the green shipping tape; its cover is blue as well. The badge video has the same cast as badge-01.

Left out on purpose: the paper label on the right front door, asset tags, scratches, the VAX-VMS label.
The first draft gave the expansion cabinet the rear of an MA780 cabinet (IN fig 9-24); chm-02 and dwg-16 show it is a Unibus-type cabinet instead.
The orange-red label on the 869 box in vcf is left out: it cannot be read and may be the owner's.

| View | Photo or drawing |
|---|---|
| ref_chm01, ref_gap, ref_latch, ref_feet, ref_panel | kotelo-etu-chm-01.jpg |
| ref_mast | kilpi-1.jpg |
| ref_gunkies | kotelo-etu-gunkies-2.jpg |
| ref_cover | kotelo-etu-1.jpg |
| ref_sheet4, ref_rear_cpu, ref_io | MP00539 pdf p. 13 |
| ref_rear_exp | dwg-16 (H9602 print set MP00577 pdf p. 129) |
| ref_chm02 (open) | kotelo-etu-chm-02.jpg |
| ref_ci | expansion-02-ci-cabinet-front-side-chm102667923.jpg |
| ref_869 | EK-SI780-IN-002 fig 9-31 |
