# DEC PDP-11/70 (two racks) with VT100: what each detail is modelled from

Code: `model.py`, `pdp1170_racks/model.py` (the same without the VT100), `front.py` (units in the racks), `rack.py` (racks, table), `art.py` (prints), `pdp1170_racks/live.py` (lamps, the drives that slide out, the cover that opens).
Millimetres; floor z 0, middle of the pair x 0, front -y. The VT100 is the finished machine `vt100`, imported; its own table is `vt100/sources.md`.

**Configuration copied**: the 11/70 at the Living Computer Museum, Seattle, unit for unit, as photographed in **L** and **G3**
(same machine, same day). The owner's exhibit label and the tag on a string are left out. The disk packs lying on the roof are a model of their own, `rl02k_packs`.
Its open bay in the right rack is kept, because the photo shows it: no blank panel was invented.

Short names: **L** = `open-sources-2026-12-22/pdp1170/kotelo-edesta-lcm-1.jpg` (Joe Mabel, CC BY-SA 3.0; also `posters/pdp11/gallery/01`),
**G3** = `posters/pdp11/gallery/03-...`, **C** = `.../kotelo-edesta-cma-1.jpg` (Bubba73, CC BY-SA 3.0; gallery 02: another 11/70),
**P1** = `.../muu-paneeli-edesta-1.jpg` (bitsavers), **P2** = `.../muu-paneeli-edesta-2.jpg` (Florian Schaeffer, CC BY-SA 4.0), **PB** = `.../muu-paneeli-takaa-1.jpg`,
**M** = `.../muu-kilpi-masthead.jpg` (Bubba73, CC BY-SA 3.0), **T** = `posters/pdp11/gallery/04-dectape-unit...` (TU56 of another PDP-11),
**R** = `.../muu-rl02-levyasema-kansi.jpg` and `muu-rl02-piirros.jpg` (EK-RL012-UG-004), **S** = EK-11070-MM-002 (`mitat-huoltokirja.jpg`, `muu-kaapit-rajaytyskuva.jpg` fig. 1-1, `kotelo-takaa-1.jpg` fig. 3-3, `kotelo-edesta-ovi-auki-muistikaappi.jpg` fig. 3-2),
**H** = PDP-11/70 Processor Handbook 1977-78 (`mitat-kasikirja*.jpg`).

`ebay-2026-12-22/pdp-11-70/198390831670` is the Datasystem 570 serial console panel, a different front: not used.

## Racks

| Item | Modelled | Source | Status |
|---|---|---|---|
| Pair of racks | 1080 W x 762 D x 1813 H (raised roof covers 14 more; console nose 21 further forward) | S p. 2-2; H p. 2-2 gives 72 x 42 x 30 in | MEASURED (manual) |
| Rack pitch 521, end panels 19 thick | as listed; gap between unit columns 38 against 40 scaled | G3 | SCALED |
| Unit heights | left 10.5 in x 6; right 21 in covers, 10.5 console, 5.25 blank, 10.5 RL02, 15.75 open | G3 counted against 19 in width: 212 px = 10.5 in, 107 px = 5.25, 429 px = 21.2, 320 px = 15.8 | SCALED to the rack standard |
| Base and feet | black foot rail with 2 x 2 bolts, four stepped levellers a rack | L, C | SCALED |
| Cable loops under the right rack | one black, one grey, front | L | SCALED; where they lead is not seen |
| Black covers under the console | two, frameless, 497 wide, 46 proud, thin seam between them | L, G3, C; S fig. 1-1 | width SCALED, depth ESTIMATE |
| Blank panels | near-black, fine-grained dull sheet in a pale 5 mm frame, corner radius 9 | L, C, `kotelo-edesta-vari-kasikirja-1.jpg` | SCALED; the frame's yellowing in L not followed |
| Rack rail holes, open bay | 27 a side, 5/8-5/8-1/2 in rhythm | L (groups of three visible) | SCALED + rack standard |
| Dark strip in the slit between the racks | up to 1717, open above | L: slit dark but for a light spot at the top | depth and shape ESTIMATE, PENDING: request 120 |
| Fan in the roof | two shallow guards 250 across of dull wire that is seen dark but for glints, dark hub; no blades, none can be seen | L from below; S fig. 1-1 | size SCALED; wire count and hub ESTIMATE |
| Roof | opening, two rails, raised cover | S fig. 1-1 | SCALED off the drawing |
| End panels | pale, fold 26 deep at the front edge, no screws (the ones near the right edge in L belong to the exhibit stand) | L, T | SCALED; closed top edge and rear edge ESTIMATE, PENDING: request 122 |
| Rear doors | full height, black, stiffener with two seams, grilles 142 x 135 of 42 slots in 4 rows | L through the open bay; S fig. 3-2, 3-3 | grilles SCALED; height of the lower pair, latch and hinges ESTIMATE, PENDING: request 120 |

## Mastheads

| Item | Modelled | Source | Status |
|---|---|---|---|
| Frame | 502 x 98, pale, window 491 x 90 | L, G3, T | SCALED |
| Right: plum field, red line inside the edge, red bar 375 x 37 | as listed | L, M, C | SCALED |
| "digital" | seven white blocks 79 x 24, letters open so the red shows | L for place; letters traced from M (function `vt100_art.digital`) | SCALED |
| "pdp11/70" | outlined pdp and 70, solid 11, 68.6 wide | L for place; shapes traced from P2 | SCALED |
| Left: plum over red, white line between, no lettering | as listed | L | SCALED |

## Operator's console

| Item | Modelled | Source | Status |
|---|---|---|---|
| Moulding | 482.6 x 265.5; window 469 x 170 | P1, P2, L; 19 in rack width | SCALED |
| Side profile | foot 15 deep, step 18 at z 22, nose 61 at z 47, top 39 at z 257, lean 5.7 deg | `video-frames/pdp1170/logos/konsolin-sivuprofiili-suoraan-sivusta-...15m55s.jpg` (same moulding, blue 11/70), scale from its 265.5 height | SCALED (answers request 121) |
| Embossed strip "digital / digital equipment corporation . maynard, massachusetts" | 299 x 20, printed relief | P2, L (P1 and C carry the short version) | SCALED; type is a near match (Futura), not traced |
| Acrylic panel | 455 x 156, all fields, bars, wells and legends | P2 squared up, checked with P1 | SCALED |
| Lamps | 12 status, 22 address, 2 parity, 16 data, 8 + 4 selector | P1, P2, counted | SCALED |
| Lamps | all dark in the model; see "Lamps and parts that open" | L shows some lit | - |
| Key switch | 19.6 across, tubular lock, POWER / LOCK / OFF | P1, P2 | SCALED |
| Two selector knobs | 21 across, 15 high, waisted grip, white line | P1, P2; pointer angles L | SCALED |
| Switches | 22 + white filler + 7, pitch 14.07, waisted, bright ridge and a shorter lower face; red and purple in threes | P1, P2; `video-frames/pdp1170/logos/linkenbone-violetti-paneeli-...`, `kytkimet-lahelta-...` | SCALED |
| Cheeks beside the switches | one slope from the sunken panel to the front edge | P1, P2; `video-frames/pdp1170/logos/avainkytkin-ja-kytkimet-...` | SCALED |
| Switches set the other way | 19, 16, 13, 12, 10, 9, 4 | L | from the photo |

## Drives

| Item | Modelled | Source | Status |
|---|---|---|---|
| RL02 x 3 | front 482.6 x 265.5; pull 434 x 41 with slots above; key recess 91 x 45 | L squared up; R; height 26.5 cm in EK-RL012-UG table 1-2 | SCALED |
| RL02 front depth 40, body behind it | body with well, spindle and cover, as in the opened drive | R | ESTIMATE |
| LOAD, unit READY, FAULT, WRITE PROT | yellow, white, red, yellow, 17 square; units 1, 2 and 0 | L, R | SCALED; words from the RL02 guide |
| "digital" relief and "RL02" | on units 1 and 0, absent on unit 2 | L | SCALED |
| TU56 dual DECtape | frame, two control fields, six rockers, two unit wheels, heads, guides, hubs | places from L, shapes from T | SCALED |
| Plate behind the heads | 162 x 62; centred on the left drive, 7 mm left of centre on the right one | T | SCALED |
| Reels | two, 104 across, on the right-hand hubs; DIGITAL, EQUIPMENT, CORPORATION clockwise in relief | L, T | SCALED; both modelled unyellowed |
| Tags 5 and 6 | black, 22 square | L | SCALED |
| Unit wheels show 0 | digits not readable in L | T for the shape | ESTIMATE |

## Lamps and parts that open

HB = PDP-11/70 Processor Handbook 1977-78, chapter 11, p. 11-1 to 11-8 (deramp.com copy). UG3 = EK-RL012-UG-005, figure 3-3 (`muu-rl02-kansi-auki-lataus-...p079.jpg`).
TM = TU56 maintenance manual DEC-00-HRTC-D, July 1972, table 1-3 and figure 1-1. K = `video-frames/pdp1170/drives/rl02-painikkeet-...01m45s.jpg`, K2 = `.../rl02-pari-lahelta-...01m45s.jpg`.
Everything is dark and shut in the model. Lamps of the console: red, `#ff3516`, from the running machine in L; dark ones brown-red as in P2.

| Lamp | Where | Lights when | Source |
|---|---|---|---|
| `lamp_par_err`, `lamp_adrs_err` | status row, 1 and 2 | parity error in a reference to memory; address that does not exist, access violation or unassigned page | HB 11-7 |
| `lamp_run` | 3 | the CPU executes instructions, WAIT included | HB 11-8 |
| `lamp_pause` | 4 | the CPU waits for data or for the UNIBUS | HB 11-8 |
| `lamp_master` | 5 | the CPU is in control of the UNIBUS | HB 11-8 |
| `lamp_user`, `_super`, `_kernel` | 6 to 8 | processor mode | HB 11-8 |
| `lamp_data` | 9 | the last reference was to D space, dark for I space | HB 11-8 |
| `lamp_addressing_16`, `_18`, `_22` | 10 to 12 | width of the mapping in use | HB 11-8 |
| `lamp_address_0..21` | ADDRESS row, bit 0 at the right | bits of the address; 16 to 21 stay dark with a virtual address | HB 11-7; numbers under the row in P2 |
| `lamp_data_0..15` | DATA row, bit 0 at the right | bits of the data word | HB 11-7; P2 |
| `lamp_parity_high`, `_low` | left of DATA | parity bit of each byte when reading | HB 11-7 |
| `lamp_user_d`, `_user_i`, `_super_d`, `_super_i`, `_kernel_d`, `_kernel_i`, `_cons_phy`, `_prog_phy` | upper field at the right | one of eight: where the address select switch stands | HB 11-1, 11-7 |
| `lamp_data_paths`, `_bus_reg`, `_micro_adrs`, `_display_register` | lower field | one of four: where the data select switch stands | HB 11-7 |
| `lamp_load_0..2` | RL02, first key; the number is the drive's | a cartridge may be loaded, the spindle stands still | UG3; yellow, lit in K2 |
| `lamp_ready_0..2` | second key, with the drive's number | ready to read, write or take commands | UG3; white, lit in K and K2 |
| `lamp_fault_0..2` | third key | error in the drive | UG3; red, lit in K2 |
| `lamp_write_prot_0..2` | fourth key | the cartridge is write protected | UG3; yellow, lit in K and L |
| `lamp_write_left`, `_right` | TU56, window left of the first switch, 13.6 x 38.5 | the switch stands at WRITE ENABLE | TM; T, lit amber on the right-hand drive |
| `lamp_remote_select_left`, `_right` | window right of the last switch | the drive is in REMOTE and selected by the controller | TM; place T; colour and wording from photos in the TU56 panel simulation by R. Richarz |

Unit 0 is in the right rack, unit 1 in the left one under the DECtape, unit 2 below it.

| Part | How it opens | Source | Status |
|---|---|---|---|
| `tray_rl0`, RL02 unit 0 | the whole drive slides forward on its two rails, 440, with front, keys, lamps and cover | RL02 on slides: R (figure 1-2, the rail on its side), RLT p. 2-11 "slide the drive back into the cabinet" | motion from the manual; length ESTIMATE: until the cover is clear of the rack, as in the opened racks; 1.5 s ESTIMATE |
| `tray_rl1`, unit 1 | the same, 255 | same | shorter than the real travel: the VT100 on the table is 6 mm in its way |
| `tray_rl2`, unit 2 | the same, 165 | same | shorter: the cord of the VT100 hangs over the rear edge of the table |
| `lid_rl0`, cartridge cover of unit 0, rides on the drive | hinge 383 behind its front edge, the front edge rises; free height of the open bay above it 400, so it opens with the drive in or out | UG3 "raise cartridge access door"; RLT 2-6; bay in L | hinge SCALED; 60 degrees and 0.9 s ESTIMATE |
| Under it, in all three | well, spindle, opening for the heads, as in the opened drive | RLT 2-10; UG3 | SCALED, colours ESTIMATE |
| Covers of units 1 and 2 | do not open: at the travel the terminal leaves them they are still under the unit above | L | - |
| Behind the drives of the left rack | dark empty bay with the fixed length of the slides | - | ESTIMATE |
| Rear doors | shut in the hall, they are at the back; they open in the opened racks | S | - |

## Terminal and table

| Item | Modelled | Source | Status |
|---|---|---|---|
| VT100 | unchanged geometry; four near-black or near-cream materials merged to save draws | `vt100/sources.md` | see there |
| Curve of the glass and picture area | inherited from `vt100/case.py` (`RASTER`, `tube`) | `vt100/sources.md` | see there |
| Terminal's place | on a table in front of the left rack; in L a VT100-family terminal stands beside the racks | L | arrangement ours |
| Table | black glass on a black tube frame, waisted legs, 1000 x 660 x 745; the museum's table, not DEC's | L (right end only) | ESTIMATE |
| Data and mains cords of the VT100 | not modelled: no photo shows where they lead | - | left out |

## Views that match photos

| View | Photo |
|---|---|
| `ref_lcm` | L, G3 |
| `ref_left`, `ref_right` | L, upper halves |
| `ref_console` | L (lower right), P2 |
| `ref_cma` | C, console only |
| `ref_tu56` | T, L |
| `ref_rl02` | L |
| `ref_mast` | M, L |
| `nupit`, `nuppi`, `logo` | P1, P2 close up |

## Inside (the opened racks, `pdp1170_racks.open.glb`)

Files: `pdp1170_racks/layout.py` (places), `_inside_art.py` and `_power_art.py` (drawn faces), `_boards.py`, `_kb11.py` (the two processor modules), `_power.py`, `_inside.py` (parts and steps).
Photos and documents, for comparison only; nothing is cut from them:
S = a running 11/70 in a museum, its drawer seen square from the side, video frame `internals/korttikehikko-sivulta-...`; T1, T2 = the same drawer from above,
`internals/laatikko-ylhaalta-...`; K = `pcb/korttien-kahvat-...`, handles close up; B = `sisus-takalevy-1.jpg`, wire side; E = `sisus-korttikehikko-1.jpg`, empty cage;
H = `sisus-virtalahteet-1.jpg`, supplies; D = `kotelo-kulma-1.jpg`, drawer half out with one board pulled; R11 = M7762 board, both faces, square;
MM = EK-11070-MM-002 (maintenance and installation manual, May 1979), by figure; RLT = EK-RL122-TM-001 (RL02 technical manual), by figure.
PS = MP0KB11-C0, print set of the KB11-C (November 1975): module list and assembly drawings; UG = EK-RL012-UG-005 (RL01/RL02 user guide), by figure.
None of these is the Living Computer Museum's own machine from inside: the shell is that machine, the insides are the same model elsewhere.

| Item | What is modelled | Photo or document | Status |
|---|---|---|---|
| Drawer: which way it goes | slides to the front with console and black covers on it; modules face the viewer's left, wire side the right | MM 1-1, 4-17, 4-18; S, D | from the photos |
| Drawer size | 533 high, slide on top, cage, fan box below; 44 slots at 12.7 = the scale of S | S squared by its slot pitch | SCALED |
| Travel | 680, so that slot 44 clears the left rack | S shows slot 44 just clear | SCALED |
| Slides | three nested lengths a side, yellow label and screws on the inner one | S, T1 | SCALED; label text is letter shapes only |
| Which module sits where | the KB11-C with the FP11-C: M8126 to M8129 in slots 2-5, M8123 in 9, M8138-YA in 15; the rest by slot and row. Figure 4-20 prints M8133 in slot 9, its note 3 and the module list say M8123 for the KB11-C | MM 4-20 with notes; PS module list; T1 (label of a real machine reads M8126-M8129); handles, colours and empty slots as in S | from the documents |
| Module numbers on handles | M5904, M8151, M8152, M8153, M8139, G7273 | S, K | from the photos |
| Hex boards edge on | 398.5 x 216, metal edge bar, tabs in rows, two bent levers | S, K, R11 | SCALED |
| Slots 42-44 | short boards in magenta and green; numbers not readable, left blank | S | SCALED |
| Slots 2-5 empty, flat cable folded there | no floating point fitted; console cables | S; MM 5.2.2.5 | from the photos |
| M7762 (RL11, controller of the RL02 drives) in slot 41 | every chip, crystal, header, capacitor where the squared photo has it; tracks are drawn freely | R11; slot from S, where a board with a flat cable and the same edge stands | SCALED |
| M8123 (RAC), slot 9, pulled out | 398.5 x 216; 122 chips of 14 and 16 pins in 12 rows, two spare places as bare pads, capacitors, resistors, six tantalum capacitors, two eyelets, four handle tabs, six fingers, all where the drawing has them | PS assembly drawing D-CS-M8123-0-1 | SCALED; tracks are drawn freely; board colour after D, part colours ESTIMATE |
| M8142 (CCB), slot 17, pulled out | the same way: 117 chips, seven spare places, delay line, six transistors, diodes, resistors, capacitors | PS assembly drawing D-CS-M8142-0-1 | SCALED; tracks and colours as above |
| M8153 pulled part way | number and handles as in S; its face is a plain board with two rows of chips | no photo of the board | ESTIMATE |
| Module utilization label | 575 x 106, all printed words; serial number and date boxes empty | MM C-3, 4-20; PS; T1, D | SCALED |
| Fan guard and five upper fans | slotted black hood 110 x 590; five fans under it | T1; MM 4.4 (five upper, four lower) | SCALED |
| Lower fan box | black box with three screws; the four fans inside are not modelled | S | SCALED |
| Wire side | drawn wires, twelve standoffs, harness; ten power plugs, J2-J7 in the upper and J25-J28 in the lower row, at their slots | B, T1; MM 4-20 for the plugs | SCALED; the run of single wires is free, lead colours ESTIMATE |
| Console cables, plug | one flat cable between console and drawer, two more folded in slots 2-5 | MM 5.2.2.5 | ends ESTIMATE |
| Two H7420 | behind one another in height at the right side, regulators face the drawer, transformer end to the front; the fan housing stands out behind the transformer end; three small vent grids, slots over fan 1, mains cord out of the back | MM 4-1, 4-17, 4-24 to 4-27, 4-65; H | SCALED; depth ESTIMATE: 118, housing 30 more, is what the rack leaves beside the drawer; the cord's way to the 861 ESTIMATE |
| Regulators | upper B, C, D; lower H, J, K, L, all H744; slots A and E empty | MM 4-25, 4-21, 4-63; H | from the photos |
| Regulator front | 62 x 150, pin list, VOLTAGE ADJUSTMENT, name | H | SCALED |
| H7420 decals | on the rear plate of the drawer; slot numbers of each regulator agree with 4-20 | MM 4-17, 4-20, 4-63 | SCALED; small print as letter shapes |
| Flat cables and harness behind the drawer | band of flat cables down the rear plate under two clamps, on to the foot of the rack; black harness from the supplies | MM 4-17 | SCALED; number of cables and where they end ESTIMATE |
| Paper labels on the H7420 | plain, their print cannot be read | MM 4-17 | ESTIMATE |
| Elapsed time meter | small square face on a screwed plate at the rear end of the upper H7420; shows zeros | MM 4-17 | SCALED |
| 861-D power control | bare zinc box at the foot, breakers and outlets | MM 4-11, 4-17; H for the metal | SCALED; which panel faces the rear from 4-17 |
| MJ11 memory frame | 434.8 x 635 x 265.1, 26 slots, MJ11-B module list | MM 4-29, 4-53, 5-4, 3-17, table 4-9 | sizes MEASURED (table) |
| MJ11 supply and rear wall | open on top: two fans, transformer, four regulators; six groups of vents, mains box | MM 4-29 | SCALED from a drawing; colours ESTIMATE; its mains cord is left out |
| Its place, behind the lowest blank of the left rack | the manual puts it in the cabinet beside the processor; this machine's own place is not known | MM 3-15, 4-1 | ESTIMATE |
| Colours of the MJ11 modules | as the hex boards of S | MM photos are black and white | ESTIMATE |
| RL02 body, lid, well, spindle | shapes from the line drawings; hub with a stepped cone; rear service cover stays shut | RLT 2-6, 2-7, 2-10; UG 3-3 | SCALED |
| RL02 rear panel | fan guard with cross and four eyes, terminal covers, breaker, two cable sockets, six screws; cords and terminator left out | UG 2-26 | SCALED, drawn flat |
| Colours inside the RL02 | grey casting, dark well, bright spindle | no colour photo | ESTIMATE |
| Not used | frame `drives/levyaseman-sisus-...`: its printing (align track lock, shipping lock) does not fit the RL02 of RLT; probably the RM03 of the same video | - | left out |
| Bodies of the other drives and the TU56 | plain boxes | - | ESTIMATE |
| Middle bay of the left rack | empty | nothing known | ESTIMATE |
| Rack sides | the thin black sheets that close the closed model's sides are left out: H, B look through there | H, B | from the photos |
