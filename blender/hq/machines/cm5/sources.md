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

Pictures and pages: `cards` the two photos of FROSTBURG's card cages at the National Cryptologic Museum, `ncar` the photo of a circuit board of
the CM-5 at NCAR, FSG the Field Service Guide, TS the Technical Summary (block diagram of a node, memory, network interface).

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Places | front left: DR9, CN10, DR8; rear: BP0 to BP3, BP4 to BP7, power supplies in the remaining third at the rear; two blowers below | FSG fig. 11, 33 | READ, heights SCALED from the figure and cards |
| Front cages | boards 160 x 400 mm every 20.32 mm, cages 433 mm apart, two brown connectors a slot, steel bar, tan strips, guides, foam, black levers | cards | SCALED on parts of known size |
| Router cage | DR0 to DR7, BUF, DR8 to DR15, strip with these names | FSG fig. 35, cards | COUNTED |
| Control network cage | CN0 to CN5, clock buffer in slot 6, green clock and diagnostic network board in slot 11, open slots | FSG fig. 36, cards | SEEN |
| Clock buffer board | every socket, chip, capacitor, lamp, switch and crystal in its place | cards, squared up | SEEN; small resistors in rows, plain marks for print that cannot be read |
| Clock and diagnostic network board | the same way | cards, squared up | SEEN |
| Data router board | two chips with gold lids on blue sockets, white blocks, lamp, capacitors | cards | SEEN; chips behind the levers and near the connector ESTIMATE |
| Control network board | strip along the front edge | cards | SEEN; the rest ESTIMATE |
| Processing node module | two boards with common levers, eight modules a backplane; one node on a board, because 128 nodes share the 64 modules of a cabinet | FSG fig. 34 | COUNTED; the board as one node INFERRED |
| Memory of a node | eight upright modules in four rows, nine chips on each, five and four on its sides; boot PROM, buffers and capacitors beside them | ncar | SEEN; it adds up to 32 MB with check bits as in TS |
| Other chips of a node | SPARC set, two chips with two vector units each, network interface, router chip, control network chip | TS, list of chip tests in FSG; two units a chip after the CDPEAC Quick Reference | which chips READ; packages and places ESTIMATE |
| Size of the node board, parts by its connectors | 280 x 392 mm | FSG fig. 34 for the height | depth ESTIMATE |
| Half-height control network module, blank plate above it | in the middle of each node backplane | FSG fig. 34 | place SEEN, face ESTIMATE |
| Power supplies | eight pairs, +5 V with a round fan guard, +2 V narrow | FSG fig. 11 | places and faces READ; make-up, back with bars and terminals ESTIMATE |
| Circuit breakers | ten pairs in a column, main breaker at the foot | FSG fig. 11 and list of breakers | places READ, looks ESTIMATE |
| Blowers | one under each column of nodes | FSG fig. 11 | place READ; two wheels with a motor ESTIMATE |
| Front of the node backplanes, bars, heavy cables, leads of the power bay | | none | ESTIMATE |
| Bundle in white spiral wrap beside the front cages | | cards | SEEN; its ends and the flat cables ESTIMATE |
| Clear covers | three, in front of the front cages | cards | SEEN; size SCALED, brackets left out |
| Cables between the cabinets | left out | seen only in part | |

Looked for and not found: a photo of a whole processing node board, of the power bay, of a blower, of the front side of the node backplanes. Searched
in English and German on the web, at the museums that have a CM-5 and on pages of people who worked on it.

Order: door, front cover (slides to the right), narrow panel and clear covers, boards of the networks, end plate and window, louvred panels (slide
sideways) and skirt, node module, its memory and chips, blower, supply and breakers. FSG describes how the door, the front cover and the louvred
panels move; the rest and all distances are ESTIMATES. The lamp boards stay in place, because the hall puts copies of the lamps there.
