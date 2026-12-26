# cm5: Thinking Machines CM-5, sources and measures

Pictures are private references for comparison; none is in the repository, everything printed is drawn. Folder: `muut/kuvat/cm5/` (its
list in `pc/ref-cm5/LAHTEET.md` gives page, author and licence of each file; below only the file names).

**What it is.** Three cabinets in the stepped row: device cabinet, network cabinet, device cabinet, as the CM-5 of NASA Ames stood in 1993 and
as FROSTBURG began with 256 nodes. The row steps toward the viewer on the right. The Sun workstations used as consoles are left out: they
stood elsewhere on the network, and no picture shows which model stood with this configuration.

**Manuals.** SPG = CM-5 Site Preparation Guide (1992). FSG = CM-5 Field Service Guide; figures 11, 33, 34 and 35 give the plans of the cabinet.
Photos: NAS = the straight view of the row at NASA Ames, back = `commons-back`, agr = `commons-agr`, cards = `commons-cardcage`,
`commons-ncm-tall`, `commons-ncm-DSC07915`, ncar = `ncar-board`.

**Scale check.** Cameras were solved with the outer size of the SPG fixed. Errors: NAS 1 to 6 px of 768 (one 11, joint over the cover), back 0.2 to
6 px of 2353 (one 13), agr 4 to 38 px of 2212 (telephone lens; the weakest). Louvre pitch read by frequency on the back photo: 15.7 to 16.3.

| Item | Modelled, mm | Source | Kind |
|---|---|---|---|
| Cabinet | 1753 x 813 x 2184 | SPG: 69 x 32 x 86 in | MEASURED (manual) |
| Three cabinets | step 1664 along, 533 forward: 5080 x 1880 | SPG: 16 ft 8 in x 6 ft 2 in | MEASURED (manual) |
| Front cover | 396 to 1990 high | Computer History Museum lists a cover of 1588; joints from NAS | MEASURED, joints SCALED |
| Skirt, cap, narrow left panel, corner return | z 62 to 390, 1996 to 2184; split at x 546; return 256 | NAS, agr | SCALED |
| Lamp window | y 256 to 516, z 423 to 1978 | NAS, agr | SCALED |
| End plate | y 526 to 813, on the last cabinet only | agr, back | SCALED |
| Louvres | pitch 16, two panels and a top strip | back | SCALED |
| Louvred door | 530 wide, 298 round the corner, z 62 to 2022, 30 proud | back; FSG fig. 11 | SCALED |
| Roof, rims seen from above | flat, sunk by 62 | none | ESTIMATE |
| Colour | dark grey, satin | NAS, back, agr differ | SEEN; exact shade ESTIMATE |

| View | Photo |
|---|---|
| ref_nas | NAS |
| ref_back | back |
| ref_end | agr |

## Lamps

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Lamps on each cabinet | 4 boards with 32 rows of 16, 2048 in all | FSG; counted on the photos of lit panels | COUNTED |
| Pitch | 9.3 across, 9.95 up, a gap of 4.2 in the middle of a board | board height 322 from the photos | SCALED |
| Meaning | patterns for display, or the state of the nodes; a switch behind the edge of the louvred door chooses | FSG table 1: freeze, two copy modes, random, interleaved random, all on, all off, blink, test, display | READ |
| Nodes `lamp_led_0..15` | each lights one lamp in every row of all twelve boards; bands of four rows count left and right in turn | the interleaved modes | order and phase of the rows ESTIMATE |

## Moving parts

| Part | Movement | Source |
|---|---|---|
| `door_power_0..2` | louvred door over the power supplies, 90 degrees about its edge on the end wall | FSG: magnetic latch, press to release; back shows it shut. Angle ESTIMATE |

## Inside (openable version, right device cabinet)

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Places | front left: DR9, CN10, DR8; rear: BP0 to BP3, BP4 to BP7, power supplies in the remaining third at the rear; two blowers below | FSG fig. 11, 33 | READ, heights SCALED from the figure |
| Router cage | DR0 to DR7, BUF, DR8 to DR15 | FSG fig. 35, cards | COUNTED |
| Control network cage | six boards together, one alone, open slots | cards | SEEN; slot of the lone board ESTIMATE |
| Node cage | eight modules of two boards, clock and network boards between | FSG fig. 34 | COUNTED |
| Boards of the front cages | dark, tan edge, black levers, brown connectors | cards | SEEN; parts drawn as a likeness, unmarked; the face of the router board ESTIMATE |
| Processing node board | two nodes, rows of upright memory modules | ncar for the memory, block diagram in the Technical Summary | ESTIMATE |
| Power supplies, breakers | eight pairs, column of breakers | FSG fig. 11 and list of breakers | places READ, looks ESTIMATE |
| Blowers, front of the node backplanes, depths, posts at the rear | | none | ESTIMATE |
| Clear covers | three, in front of the front cages | cards | SEEN; size SCALED, brackets left out |
| Cables between the cabinets | left out | seen only in part | |

Order: door, front cover (slides to the right), narrow panel, clear covers, boards, louvred panels (slide sideways) and skirt, modules, blower and supply, end
plate. FSG describes how the door, the front cover and the louvred panels move; the rest and all distances are ESTIMATES. The lamp boards
stay in place, because the hall puts copies of the lamps there.
