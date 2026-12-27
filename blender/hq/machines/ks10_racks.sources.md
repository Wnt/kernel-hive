# DEC DECSYSTEM-2020 (KS10) cabinet, `ks10_racks`: what each detail is modelled from

**The terminals** are models of their own (`la36`, `vt52`), set in place by `with` in the .json.
The LA36 is the console: T1 fig. 2-1 (p. 2-2) draws "LA36 CONSOLE TERMINAL" on the KS10, M1 4.12.5 (p. 4-14) tells how to connect "LA36 CTY Cables" to the transition plate.
The VT52 is a user's terminal. ITS on the KS10 is used with one: the PDP-10/its project lists a VT52 for its `pdp10-ks` and `simh` builds (README, "Terminal Emulators") and
keeps a DZ11 line for it (`build/simh/boot`). That is today's project, not a period record: no photo of a VT52 beside a 2020 has been found, so the pairing and both places are ESTIMATE.
PENDING: request 177 (a 2020 in use, showing its terminals).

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
| Inside of the front door | turns on its pins (x -306, y 14), which clears the end panel at 110 degrees; two stiffeners, black baffle with foam frame, sprung pins | C2 | SCALED; depths ESTIMATE |
| Rear door | 640 x 1419, 16 rows of 46 slots 12.7 apart, latch, two slim two-part hinge knuckles in the door's grey | C5, C6 | SCALED; slot ends in three flats (C5: round) to save triangles |
| User information card | 75 x 130 in a clear sleeve 83 x 134, "Important" 94 % of the card's width | C5 | SCALED; words under the glare are filled in: ESTIMATE |
| Rating labels | the same label on the rear door and on the rack's rear top rail: 120 VOLT, 60 HZ, 1 PH, 2 WIRE +GRD, 10 AMP, MODEL KS10-AA | captions C5; values C6 (rail), the door's are too faint to read. T1 p. 2-10 gives 120 V, 60 Hz, 1 phase too | SCALED; serial left out |
| Rack frame | yellow zinc-dichromate posts and rails with soft pink and green patches (drawn tile, metallic; the patches' places are free), round holes 5/8-5/8-1/2 in, printed; the front dividing post stands on the middle rail, the rear one goes to the floor | C2, C6, T1 figs 1-4 and 1-7 | positions SCALED, depths ESTIMATE |
| Feet | two black stabilisers, four levelling feet with the thread through the plate and a nut under it, four casters, black base rails, two round plugs | C1, C5 | SCALED; casters' swivel angles free |
| Transition plate | black, 483 x 70; KLINIK, CTY 25-way; LP TAPE DISK Massbus, labels 6 under the connectors; arm with sloping gusset back to the rear post | K6, C6, C2, M1 fig. 4-4 | SCALED; height corrected by 50 to z 1228: C2 and C6, each with its camera fitted, agree; left arm K6, right arm mirrored: ESTIMATE; depth in the cabinet ESTIMATE |
| 861C power control | 483 x 133, 12 outlets, switch, breaker with OFF, two lamps, three remote sockets; box stands forward of its ears | C6, M1 fig. 5-3 | SCALED; the 30 step and the box depth ESTIMATE |
| Console cable | grey, grey hood, from CTY over the arm, down the cable space, out under the foot rail, along the floor behind the table to the LA36 | K5, K6 | plug at CTY SCALED; route ESTIMATE |
| Joint with the LA36's cord | in-line plug and socket on the floor behind the LA36, 50 long with its strain relief | T1 fig. 2-1 note 4: "BC03M-25 provided with processor. BC03M-9 provided with terminal", so two cables in series | two cables: document; the connectors' look and place ESTIMATE; the real cables are longer |
| VT52's line | its plug lies unconnected on the table | none | OURS: the wall of H317-E sockets it would go to is inside the cabinet |
| Colours | door cooler grey than the end panels, orange, charcoal rear | C1, C5 | judged by eye |
| Table | 900 x 900 x 730, laminate top, square legs | none | OURS, not DEC's: carries the VT52 and its cords |
| Floor pan | dark sheet | none | ESTIMATE: hides the empty cabinet's floor behind the lower slots |

## Width

DEC's table is in whole inches and says 27 (686 mm). Four photos say 700:

- C2: rack holes (44.45 mm a unit) give 1.357 px/mm at the front posts, 19 in rack holes (465.1) 1.354. The cabinet is 970 px wide. Its front edges stand nearer by the depth of the posts,
  1.3 to 2.3 % at a camera distance of 3.05 m: 698 to 707 mm.
- C6: 1.329 to 1.333 px/mm at the rear posts; the front posts, seen in the same photo, give the camera distance (3.1 m). The cabinet is 950 px wide: 695 to 706 mm.
- C1 and C5: the slots of both doors come out 12.7 mm (1/2 in) apart if the cabinet is 700 and 697 wide. That pitch is an assumption; the result agrees with the rack holes.
- 686 would need the posts 120 to 130 mm behind the panels' edges. In C6 the right end panel would then stand inside the rack post. The frame alone measures 646 to 652, two end panels 40.

Height by the same scale: 1511 in C2, against DEC's 1524; the feet can be screwed up and down.

Left out: the VT52's line to the cabinet, both terminals' mains sockets, frog and collection stickers, embossed asset tapes, seller labels, ground wires, mains lead, card cage, power supply,
ribbon cables, H317-E terminal panels, cable clamps, UL sticker (only the UL sticker is still missing in the version that opens, see "Inside").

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

## Lamps and parts that open

Everything is dark and shut in the model.

| Lamp | Where | Lights when | Source |
|---|---|---|---|
| `lamp_state` | switch panel, 1 | shows the system's run state; driven by the 8080 console program | T1 4.1, fig. 4-1 |
| `lamp_fault` | 2 | the console program has found a fault | T1 4.1, fig. 4-1 |
| `lamp_power` | 3 | the power is on | T1 4.1, fig. 4-1 |
| `lamp_remote` | 4 | the remote diagnosis line is enabled | T1 4.1, fig. 4-1 |

All four have the same dark red lens in C1; no photo shows one lit, so the lit red is by eye. The two lamps of the 861C power control stay dark: they are behind the rear door,
which opens only in the opened model.

| Part | Opens | Room | Source |
|---|---|---|---|
| `door_front` | 110 degrees on its pins at the left | 647 wide, reaches 0.61 m in front of the cabinet and 0.21 m past its left side | C2, M1 4.6 |

Behind the door, from the places of `ks10_racks_layout.py` and C2: the card cage and the option drawer's boards are drawn, frames, blower, the heap of flat cables and
the console lines are plain shapes. The cables in the bay at the right are four plain ones (C2 shows a bundle): ESTIMATE.

## Inside

**MUL** module utilization lists in M2 pp. 3-4.
C2 and C6 were scaled with fitted cameras (`ks10_racks_layout.py`); depths behind the first visible edge are estimates unless noted.

| Item | Modelled | Source | Status |
|---|---|---|---|
| Card cage | 401 wide, z 146 to 757, black; 29 slots 12.7 apart, slot 1 at the right | C2, MUL | SCALED; its depth 335 ESTIMATE |
| Which board is in which slot | 1-7 M8629, 9 M8618, 11 M8623, 12 M8622, 13 M8620, 14 M8621, 16 and 19 M8619, 18 M8616, 21 M9014/M7297/M7296, 22 M7295, 23 M7294, 24-26 M5904, 24-25 M688 (row E), 27-29 G727 (row D), 28-29 M9300 | MUL-K; C2 | document + photo. MUL-K fills 7 and 8 first and reserves 1-6; C2's machine has 1-7 filled and 8 empty, and C2 is followed. M688 and G727 are hidden in C2: their shape ESTIMATE |
| Board size | hex 398.8 high; 312.7 deep with the contacts (slots 1-19), 215.9 (21-29) | DEC's board drawings, scaled by the 398.8; C2 | document; the short boards' depth ESTIMATE |
| Board fronts | metal stiffener, two bent ejectors, number plates at four heights; memory boards: 21 coloured capacitors 14 apart, slot 4's brown | C2, K4; the M8629 drawing has the same plates and the same capacitors | SCALED; the other boards' front rows simplified |
| Faces of M8616, M8620, M8629 | packages, capacitors, resistors, delay lines and connectors in their places, read from the outlines; places marked SPARE are empty | DEC component-side drawings in MP00540 (KS10 Maintenance Schematics, Mar 1981), PDF pages 10 (rev E), 111, 219 | document, +/- 1 mm; a few resistors may be missing. Conductors, marks on the packages, colours and heights ESTIMATE; solder sides plain |
| Faces of the other boards | the M8620's picture behind the front rows, also on the disk controller's and the drawer's boards | none | ESTIMATE |
| M9300 | brown, four small packages, lamp, upright resistors | K4, C2 (oblique) | part places +/- 5; behind the front third ESTIMATE |
| Hooked rods, keepers, blower with its Torin label, lead with red and white connector | as seen | C2, K4 | SCALED; blower's shape behind its front ESTIMATE |
| Power distribution board | three terminal strips, two headers | M1 fig. 5-6 | parts from the figure; size and place ESTIMATE |
| Backplanes | processor 20 slots, RH11 9 slots; wire-wrap, blue wires, green strips, red leads, white bundle | C6 | drawn in kind, not wire by wire; depths ESTIMATE |
| Backplane cover | black, 395 x 410 | K5 | SCALED |
| BA11-K drawer | 432 x 262, chassis 635 deep, flush with the rear rail; supply section 157 deep behind 478 of board space; two frames of 24 guides, magenta in even slots, white in odd; round holes in the sides; lid of the supply with its warning label and two regulators | BA11 (E-UA-BA11-K-0, sheet 1: 25.00 in, 10.44 in, views A-A, top and right side), C2, C6 | document + photo; front frame as in C2 (the drawing's own bezel is 17 mm deeper); holes on the left side and the lid's colours ESTIMATE |
| Drawer boards | DD11-DK, RH11-C, LP20's place empty; M9202 joins slots 9 and 11; G727 in slots 1-7, 9, 17-19 | MUL-B, K6 the handles; which end slot 1 is at follows M1 fig. 5-4 | order from the document; slot 1's side and the G727's height ESTIMATE |
| Drawer from below | three units, four regulators | M1 fig. 5-4 | arrangement from the figure, sizes ESTIMATE |
| H7130 power supply | 129 x 224 x 320, hung upside down on a hinge rod, plastic shield | C6, K5, T1 fig. 1-7 "swing mount" | SCALED; depth ESTIMATE; small print is grey lines |
| H317-E panels | two, 16 plugs each | K3, K5, K6, T1 figs. 1-4, 1-7 | SCALED; depth place ESTIMATE |
| Flat cables | heap of five at the cage's left side in the four broad folds of C2, one more behind it; five over the clamp bar; two down the right-hand bay; a blue one and a rolled grey one on the drawer's rear | C2, C6, K4 | place and look of the folds by eye; which cable goes where cannot be followed: ESTIMATE |
| Thick grey round cables at the rear | one from the lower clip across the front of the 861C to the foot of the right-hand post, 17 thick; two in a loop in the narrow bay, 19 and 15 | C6 | SCALED by the 861C; depths and ends ESTIMATE |
| Rear end of the H7130 | bare aluminium, brighter than its broad side | C6 | by eye |
| Console lines, coiled cord, ground wire | as seen | C2, C6 | routes simplified: ESTIMATE |
| Clamp bar, slides, cable clips, cord guards | as seen | C2, C6 | SCALED; middle slide member ESTIMATE |
| Order of opening | stabilizers before the drawer; drawer out and on end; power supply swings out | M1 ch. 5 | document; angles and travel ESTIMATE |

| Open view | Compare with |
|---|---|
| step 2, front | C2 |
| step 2, rear | C6 |
| step 9, rear | C6 |

MUL-K, MUL-B: Module Utilization charts of the KS10 cage and the BA11-K, KS10 Maintenance Guide Vol. 1 (EK-OKS10-MG-001, Jun 1979), leaves 111 and 112. BA11: MP00311 BA11-K Mounting Box, leaf 6. None of them shows on which side of the drawer slot 1 is.
