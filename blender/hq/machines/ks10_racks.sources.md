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
A site preparation guide could not be had: bitsavers.org refused the request (HTTP 403) and no mirror was used.

| Item | Modelled | Source | Status |
|---|---|---|---|
| Cabinet size | 711 W x 762 D x 1524 H (28 x 30 x 60 in) | C1 0.72 mm/px, C2 rack-hole pitch, camera fitted to C3. M1 fig. 4-2 gives 33 x 61 in for the CRATED cabinet: it fits, but does not prove the size | SCALED |
| End panels | 25.5 thick, corners r 35, soft edges, open pan inside | C1, C3, C4 | SCALED; inside ESTIMATE |
| Orange cap | front edge 54 high, r 14; rear edge 22; ends rounded 8 on top and upright edges; dark behind its rear edge | C1, C4, C5 | SCALED, end radius +/- 2; its middle, seen from above, ESTIMATE. PENDING: request 176 |
| Header | shallow pan: flange 5 wide at the left end, bend back 21, S-bend forward to the control part; 1.4 gap to the end panels | C1, C4 | SCALED; the flange's depth +/- 8 |
| "digital", "DECSYSTEM 2020" | 125 x 37.8 with square dots; 389 wide, caps 37.7 high; both traced as outlines | C1 | SCALED |
| Lamps, switches, key lock, legends | 4 lamps, BOOT LOCK RESET POWER, three-position lock without its key | C1, C3, C4 | SCALED; how far rockers and lock stand out ESTIMATE |
| Front door | 653 x 1242, 2 x 47 slots 7.5 x 55, latch at the right | C1, C2 | SCALED |
| Inside of the front door | two stiffeners, black baffle with foam frame, sprung pins | C2 | SCALED; depths ESTIMATE |
| Rear door | 654 x 1419, 16 rows of 46 slots, latch, two slim two-part hinge knuckles in the door's grey | C5, C6 | SCALED; slot ends in three flats (C5: round) to save triangles |
| User information card | 75 x 130 in a clear sleeve 83 x 134, "Important" 94 % of the card's width | C5 | SCALED; words under the glare are filled in: ESTIMATE |
| Rating label | printed captions only | C5 | stamped values unreadable: left blank; serial left out |
| Rack frame | yellow zinc-dichromate posts, round holes 5/8-5/8-1/2 in, printed | C2, C6 | positions SCALED, depths ESTIMATE |
| Feet | two black stabilisers, four levelling feet with the thread through the plate and a nut under it, four casters, black base rails, two round plugs | C1, C5 | SCALED; casters' swivel angles free |
| Transition plate | black, 483 x 70; KLINIK, CTY 25-way; LP TAPE DISK Massbus, labels 6 under the connectors; arm with sloping gusset back to the rear post | K6, C6, M1 fig. 4-4 | SCALED; left arm K6, right arm mirrored: ESTIMATE; depth in the cabinet ESTIMATE |
| 861C power control | 483 x 133, 12 outlets, switch, breaker with OFF, two lamps, three remote sockets; box stands forward of its ears | C6, M1 fig. 5-3 | SCALED; the 30 step and the box depth ESTIMATE |
| Console cable | grey, grey hood, from CTY over the arm, down the cable space, out under the foot rail, up over the table's rear edge | K5, K6 | plug at CTY SCALED; route ESTIMATE; its terminal end is a stand-in |
| Colours | door cooler grey than the end panels, orange, charcoal rear | C1, C5 | judged by eye |
| Table | 900 x 710 x 730, laminate top, square legs | none | OURS, not DEC's: a neutral place for the terminal |
| Floor pan | dark sheet | none | ESTIMATE: hides the empty cabinet's floor behind the lower slots |

Left out: frog and collection stickers, embossed asset tapes, seller labels, ground wires, mains lead, card cage, power supply,
ribbon cables (insides come later).

| View | Photo path |
|---|---|
| ref_edesta | `ref/muut-lahteet-2026-12-22/ks10/kotelo-edesta-1.jpg` (left cabinet) |
| ref_vasen | `ref/muut-lahteet-2026-12-22/ks10/kotelo-sivu-vasen-viisto-3.jpg` (fitted camera; the photo is shifted, compare its left part) |
| ref_oikea | `ref/muut-lahteet-2026-12-22/ks10/kotelo-sivu-oikea-viisto-4.jpg` (camera by eye) |
| ref_takaa | `ref/muut-lahteet-2026-12-22/ks10/ritila-kotelo-takaa-5.jpg` (right cabinet) |
| ref_otsikko | `ref/muut-lahteet-2026-12-22/ks10/kotelo-edesta-1.jpg` (header) |
| ref_liittimet | `ref/muut-lahteet-2026-12-22/ks10/liittimet-kaapelipaneeli-corestore-6.jpg` (doors open: `auki`) |
| ref_virta | `ref/muut-lahteet-2026-12-22/ks10/sisus-takaa-ovet-auki-6.jpg` (doors open: `auki`) |
