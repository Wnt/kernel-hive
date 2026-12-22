# DEC VAX-11/780: sources

Model: `vax780_racks`, two cabinets and an empty table; parts in `vax780_case.py`, `vax780_rear.py`, `vax780_art.py`. Composition: the
two cabinets of the Computer History Museum's picture, 102696007. The terminal is the separate model `vt100` (`vt100.sources.md`), set on the table by "with".

Documents (bitsavers): **HB86** VAX Hardware Handbook vol. 1, 1986; **UG** VAX-11/780 Hardware User's Guide EK-11780-UG-001;
**IN** VAX-11/780 Installation Manual EK-SI780-IN-002; **MP** print set MP00539, Unit Assy 11780-0-0.
Photos (local comparison only, never in the repo; folder `pc/ref/muut-lahteet-2026-12-22/vax780/`): **chm-01** front, **chm-02**
doors open, **kilpi-1** name plate, **gunkies-2** oblique, **kotelo-etu-1/-2/-4**, **kotelo-sivu-1** bare frame.
Second set, `pc/pilvi-refs/vax780/`: **ci** expansion-02 (CI cabinet, front and right end), **f02** front-02 (doors off), **austin** (stripped machine), dwg-07,
-08, -14, -16. Third, `pc/ref/video-frames/vax780/`: **vcf** (rear, VCF Midwest), **msp** (open rear door with its slots, cooling test). No colour was taken from the badge video.
Fourth, `pc/ref/open-sources-2026-12-22/vax780/` (its LAHTEET.md lists all; Commons photos in `_commons/`): **dsc593**, dsc567, dsc589 (control panel, header),
**tsd1**, tsd5 (oblique fronts), **intero** (whole front), **lcm** (Living Computers), brochure page 3, and the handbook's rear drawings.
All of these are plain VAX 11/780s by their badges except lcm, a VAX 11/780-5: its strip is black, its word marks smaller and its legends in small letters, so it was not used for them.
"SCALED" from chm-01 = 3.717 mm per pixel, checked against the slot pitch, which comes out at half an inch.

| Item | Modelled | Source | Kind |
|---|---|---|---|
| CPU cabinet | 1181 W x 762 D x 1530 H | HB86 p. 5-5 names this cabinet: "contained in a cabinet 153.0 centimeters (60.25 inches) high" and 46.5 in wide (its "181.1 cm" is a misprint); fig 5-2, p. 5-6, draws it with 153 cm, 118.1 cm, 76.2 cm. The table on p. A-14 gives 60.5 in = 1537 instead. The book contradicts itself; 1530 is kept: text and drawing agree, and the photos show the pair level | MEASURED |
| Expansion cabinet | 692 W x 762 D x 1530 H | HB86 p. 5-7, figs 5-3, 5-4 | MEASURED |
| Order of the cabinets | expansion cabinet left of the CPU | chm-01 and chm-02, the pair modelled. EK-SI780-IN figs 10-2 (front, sheet p125) and 12-2 (rear, sheet p137) put the UNIBUS cabinet on the CPU's right; the photographed order is kept | READ off the photo |
| Gap between cabinets | 29 | chm-01 | SCALED |
| End panels | 20 thick, z 100-1530, all four corners round (28-30), flat face, hung on key buttons; the expansion cabinet has only the left one | chm-01, ci, dwg-07 | SCALED; corner radii from ci |
| Header | blue cover edge z 1482.5-1525.5, its face 17 behind the end panels' front edges; smoked strip z 1433-1478 at 21; blue lip 2.6 high over the strip; ledge 8 high, sloping, 11 in front of the strip | heights chm-01, kilpi-1; depths, lip and the ledge's section dsc593 (camera solved from the word marks, lamps and lock) | SCALED; depths +-3 from dsc593 alone. OPEN: a camera solved from tsd1 puts the strip at 42-44, not 21, and shows its right end further in from the cover's |
| Black slits beside the cover | 7 at both ends of the CPU cabinet, 12 at the expansion cabinet's left; the strip stops 6 and 8 short; the ledge runs through | chm-01 | SCALED, +-3 |
| Dark line between doors and end panels | 6, unbroken | chm-01 | SCALED; the same width at the rear is an ESTIMATE |
| Open right side of the expansion cabinet | near black, an olive edge at the front post | chm-01, the gap | by picker; what fills it is not seen |
| Top of the cover | plain, front edge radius 9 | IN fig 1-4, gunkies-2; from below dwg-07 | ESTIMATE, PENDING: request 196 |
| Front doors | 563, 563 and 656 wide, z 109-1423 | chm-01 | SCALED |
| Door slots | 38, 38 and 40 columns, 4 rows of 51.5 x 7.1, pitch 12.7, half-round ends | counted and scaled, chm-01 (dark share of the pitch 0.55, in front-01 0.57, in ci 0.58); round ends ci and vents/oven-ritila | SCALED, width +-0.3 |
| Flush latches, locks | 33 x 76 and 22 dia, on the two left-hinged doors | chm-01 | SCALED; relief ESTIMATE |
| "digital", "VAX 11/780" | 132 wide; 148 wide; letters traced | kilpi-1, places from chm-01 | SCALED |
| Control panel: controls, wording, colours | 2 ivory rockers, 4 lamps, 5-position lock | dsc593; UG fig 2-1, table 2-1 | READ off the photo |
| Control panel: places, letters, relief | x 815 ... 1037 from the left edge; capitals 3.3 high, lines 1.45; rockers 14.2 x 33 in openings 15.6 x 34.6, AUTO RESTART with its lower end out, BOOT with its upper; lamps 9.4 dia, 4.2 below the word marks' middle; lock collar 20.8 dia | dsc593 (answers request 195) | SCALED; how far rockers, lamps and lock stand out +-1.5 |
| Dark square at the strip's right end | 21 x 19, 14 from the strip's end | chm-01, logos/vax-kilpi-kaapin-ylareuna (video, for size only) | SCALED; its nature unknown. Only the museum's two cabinets have it; dsc593, lcm, intero, tsd1 and the brochure do not |
| Lamps RUN and POWER lit | green | UG table 2-1 (running machine) | our choice |
| Door insides | cream tray, stiffeners, black frames round the slot fields | chm-02 | SCALED, relief ESTIMATE; no mesh modelled, whether a fine screen belongs there is open |
| Frame | yellow-zinc posts, drilled rails, head and foot rails | chm-02, kotelo-etu-2/-4, kotelo-sivu-1, IN fig 1-12 | ESTIMATE sizes |
| Right front rack rail, expansion cabinet | x 520-562, z 318-1454, holes at x 529, 465.1 from the left rail's | chm-02 (measured 518-561, hole distance 462 +-5; 19 in racks have 465.1); HB86 fig 5-3 shows the same wide space beside the rack. The outer post stays, hidden there by a door; the rear rails are not seen and stay at the edges | SCALED, +-5 |
| Lower front crossbar, expansion cabinet | z 108-138; plate above it z 137-300, bar over the plate z 299-317 | chm-02, against the door's lower edge and the base | SCALED, +-5 |
| Base, channels, feet, casters | base z 59-108, pads 50 dia, casters 72 dia | chm-01, IN fig 1-6 | SCALED; casters ESTIMATE |
| Rear doors, CPU | two, z 607-1500, hinges outside, one lock | MP p. 13, IN fig 4-1; the handbook's rear drawings agree | SCALED off the drawings |
| Colour of the rear | charcoal doors and plenum | vcf, msp, austin rear-01; dark through the open front in chm-02 | by eye; exact shade ESTIMATE, PENDING: request 194 |
| Slots in the CPU rear doors | 4 rows, round ends | msp shows 4 rows; mesh behind: austin rear-01, MP p. 13 | SCALED; 38 columns and the slot width ESTIMATE |
| Exhaust plenum, CPU | 1135 x 368, 4 rows of 80 slots, hook at the middle of its top | MP p. 13, IN fig 4-1, dwg-08, vcf | SCALED; columns counted from the pitch |
| Rear door, expansion cabinet | one full-length door, hinged on the front's left; a 2-row and a 4-row slot field over mesh | dwg-16; the two dark mesh fields seen through the cabinet in chm-02 | door from the drawing; field heights and 25 columns SCALED through the cabinet, about 40 mm uncertain, PENDING: request 194 |
| 869D power controller | 482.6 x 133, all legends drawn | IN fig 9-31 | SCALED; colours ESTIMATE |
| Terminal cover box, black cord, twist-lock plug | box 124 x 121; L21-30P type | MP p. 13, IN fig 1-14 | SCALED; plug relief ESTIMATE |
| I/O connector panel, CPU | 10 openings, the seventh filled | MP p. 13 | SCALED |
| Power controller, expansion cabinet | zinc plate with a recess, conduit box, breakers, low behind the front door | chm-02 | SCALED, relief ESTIMATE |
| Grey cord of the expansion cabinet | 15 dia, drops 310 from the left edge | chm-01 | SCALED; its rear end and plug ESTIMATE |
| Blue of the cover and ledge | #3a6fac, a mid blue, hue 212 degrees; strip #4a4a50 | that it is blue: **front-03** against badge-01 (below); the shade: chm-01 (hue 218) and ci (204-212, beside a neutral white panel); checked against the cream doors as neutral in nine photos: hue 204-215, middle 207, luminance .15-.25, middle .17; the render gives 208 and .18 | by picker |
| Other colours | cream, charcoal strip, zinc | chm-01, ci, front-02, kotelo-etu-1 | by eye beside the photos |
| Table | 1100 wide x 800 deep x 720 high, dark top, black frame | HB86-era brochure cover shows a dark-brown top | ESTIMATE |
| LA120 in front of the CPU cabinet | separate model `la120`, clear of the opening doors | DEC's installation manual names the LA120 as the console (`la120.sources.md`); no picture shows where this pair's stood | place is ours, ESTIMATE |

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
| ref_dsc593, paneeli | _commons/DSC09593 (doors open there) |
| ref_tsd1 | _commons/VAX_11-780_TSD (1) |
| kiskot (open) | kotelo-etu-chm-02.jpg, the expansion cabinet |
