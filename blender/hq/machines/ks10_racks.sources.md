# DEC DECSYSTEM-2020 (KS10) cabinet, `ks10_racks`: what each detail is modelled from

**The terminal is a stand-in.** The hall sets the finished VT100 on the table (`with` in the .json). No source found shows a VT100 (or a VT52) as the console of a 2020. DEC's own
installation manual documents the LA36 printing terminal (M1 4.12.5 "LA36 CTY Cables", 6.4.1). The console line
is an ordinary serial line of 110 to 9600 baud (M2 p. 3), so a VT100 can be connected to it.
PENDING: request 175 (photos of a VT52), request 177 (a 2020 in use, showing its console terminal).

Photos are in `ref/muut-lahteet-2026-12-22/ks10/`, private comparison material; all artwork is drawn.
**C1** `kotelo-edesta-1`, **C2** `sisus-edesta-ovet-auki-2`, **C3** `kotelo-sivu-vasen-viisto-3`, **C4** `kotelo-sivu-oikea-viisto-4`,
**C5** `ritila-kotelo-takaa-5`, **C6** `sisus-takaa-ovet-auki-6` (Christie's lot 137, "DECSYSTEM-2020, 1979"; the KS10 is one of
several cabinets, the others are not modelled). **K2** to **K6** `...corestore-2` to `-6` (Corestore's 2020).
**M1** Installation Manual EK-0KS10-IN-001, first edition September 1979. **M2** Maintenance Guide Vol. I EK-0KS10-MG-001.
**T1** KS10-Based DECSYSTEM-2020 Technical Manual EK-OKS10-TM-002, September 1979, `ref/open-sources-2026-12-22/ks10/` (`mitat-ks10-kstm-p034`, `kotelo-edesta-...-p015`, `-p016`,
`kotelo-takaa-...-p020`, `muu-ks10-kytkinpaneeli-kstm-p043`): line drawings; where they differ from the colour photos the photos win.
A site preparation guide could not be had: bitsavers.org refused the request (HTTP 403) and no mirror was used.

| Item | Modelled | Source | Status |
|---|---|---|---|
| Cabinet height, depth | 1524 H, 762 D (60 and 30 in) | T1, table on p. 2-10, "KS10-AA/AB Processor", cabinet H9502H-7 | MEASURED (whole inches) |
| Cabinet width | 700 | C1, C2, C5, C6: see "Width" below. T1 says 27 in (69 cm, 686 mm): not followed | SCALED, +/- 6 |
| End panels | 20 thick, corners r 35, soft edges r 7, open pan inside | C1 (27.5 px), C5 (26.5 px) | SCALED; inside ESTIMATE |
| Orange cap | front edge 54 high, r 14; rear edge 22; ends rounded 8 on top and upright edges; dark behind its rear edge | C1, C4, C5 | SCALED, end radius +/- 2; its middle, seen from above, ESTIMATE. PENDING: request 176 |
| Header | shallow pan: flange 5 wide at the left end, bend back 21, S-bend forward to the control part; 1.4 gap to the end panels | C1, C4 | SCALED; the flange's depth +/- 8 |
| "digital", "DECSYSTEM 2020" | 125 x 37.8 with square dots; 389 wide, caps 37.7 high; both traced as outlines | C1 | SCALED |
| Lamps, switches, key lock, legends | 4 lamps, BOOT LOCK RESET POWER, three-position lock without its key | C1, C3, C4; T1 fig. 4-1 has the same names, order and lock positions (its slot is drawn at PROTECT, C1 shows it upright) | SCALED; how far rockers and lock stand out ESTIMATE |
| Front door | 647 x 1242, 2 x 47 slots 7.5 x 55, 12.7 apart, latch at the right | C1, C2; T1 fig. 1-3 agrees (2 rows, latch) | SCALED |
| Inside of the front door | two stiffeners, black baffle with foam frame, sprung pins | C2 | SCALED; depths ESTIMATE |
| Rear door | 640 x 1419, 16 rows of 46 slots 12.7 apart, latch, two slim two-part hinge knuckles in the door's grey | C5, C6 | SCALED; slot ends in three flats (C5: round) to save triangles |
| User information card | 75 x 130 in a clear sleeve 83 x 134, "Important" 94 % of the card's width | C5 | SCALED; words under the glare are filled in: ESTIMATE |
| Rating labels | the same label on the rear door and on the rack's rear top rail: 120 VOLT, 60 HZ, 1 PH, 2 WIRE +GRD, 10 AMP, MODEL KS10-AA | captions C5; values C6 (rail), the door's are too faint to read. T1 p. 2-10 gives 120 V, 60 Hz, 1 phase too | SCALED; serial left out |
| Rack frame | yellow zinc-dichromate posts, round holes 5/8-5/8-1/2 in, printed; the front dividing post stands on the middle rail, the rear one goes to the floor | C2, C6, T1 figs 1-4 and 1-7 | positions SCALED, depths ESTIMATE |
| Feet | two black stabilisers, four levelling feet with the thread through the plate and a nut under it, four casters, black base rails, two round plugs | C1, C5 | SCALED; casters' swivel angles free |
| Transition plate | black, 483 x 70; KLINIK, CTY 25-way; LP TAPE DISK Massbus, labels 6 under the connectors; arm with sloping gusset back to the rear post | K6, C6, M1 fig. 4-4 | SCALED; left arm K6, right arm mirrored: ESTIMATE; depth in the cabinet ESTIMATE |
| 861C power control | 483 x 133, 12 outlets, switch, breaker with OFF, two lamps, three remote sockets; box stands forward of its ears | C6, M1 fig. 5-3 | SCALED; the 30 step and the box depth ESTIMATE |
| Console cable | grey, grey hood, from CTY over the arm, down the cable space, out under the foot rail, up over the table's rear edge | K5, K6 | plug at CTY SCALED; route ESTIMATE; its terminal end is a stand-in |
| Colours | door cooler grey than the end panels, orange, charcoal rear | C1, C5 | judged by eye |
| Table | 900 x 760 x 730, laminate top, square legs | none | OURS, not DEC's: a neutral place for the terminal |
| Floor pan | dark sheet | none | ESTIMATE: hides the empty cabinet's floor behind the lower slots |

## Width

DEC's table is in whole inches and says 27 (686 mm). Four photos say 700:

- C2: rack holes (44.45 mm a unit) give 1.357 px/mm at the front posts, 19 in rack holes (465.1) 1.354. The cabinet is 970 px wide. Its front edges stand nearer by the depth of the posts,
  1.3 to 2.3 % at a camera distance of 3.05 m: 698 to 707 mm.
- C6: 1.329 to 1.333 px/mm at the rear posts; the front posts, seen in the same photo, give the camera distance (3.1 m). The cabinet is 950 px wide: 695 to 706 mm.
- C1 and C5: the slots of both doors come out 12.7 mm (1/2 in) apart if the cabinet is 700 and 697 wide. That pitch is an assumption; the result agrees with the rack holes.
- 686 would need the posts 120 to 130 mm behind the panels' edges. In C6 the right end panel would then stand inside the rack post. The frame alone measures 646 to 652, two end panels 40.

Height by the same scale: 1511 in C2, against DEC's 1524; the feet can be screwed up and down.

Left out: frog and collection stickers, embossed asset tapes, seller labels, ground wires, mains lead, card cage, power supply,
ribbon cables, H317-E terminal panels, cable clamps, UL sticker (insides come later).

| View | Photo path |
|---|---|
| sisus_edesta, sisus_takaa (`auki`) | `ref/open-sources-2026-12-22/ks10/kotelo-edesta-ks10-avattu-kstm-p016.jpg`, `kotelo-takaa-ks10-avattu-kstm-p020.jpg` |
| ref_edesta | `ref/muut-lahteet-2026-12-22/ks10/kotelo-edesta-1.jpg` (left cabinet) |
| ref_vasen | `ref/muut-lahteet-2026-12-22/ks10/kotelo-sivu-vasen-viisto-3.jpg` (fitted camera; the photo is shifted, compare its left part) |
| ref_oikea | `ref/muut-lahteet-2026-12-22/ks10/kotelo-sivu-oikea-viisto-4.jpg` (camera by eye) |
| ref_takaa | `ref/muut-lahteet-2026-12-22/ks10/ritila-kotelo-takaa-5.jpg` (right cabinet) |
| ref_otsikko | `ref/muut-lahteet-2026-12-22/ks10/kotelo-edesta-1.jpg` (header) |
| ref_liittimet | `ref/muut-lahteet-2026-12-22/ks10/liittimet-kaapelipaneeli-corestore-6.jpg` (doors open: `auki`) |
| ref_virta | `ref/muut-lahteet-2026-12-22/ks10/sisus-takaa-ovet-auki-6.jpg` (doors open: `auki`) |
