# IBM 3036 Console: sources

Pictures are for comparison only and are not part of the repo. **P1** = photo of a console in use, National Archives (NARA 17496531 and two sisters), Wikimedia Commons.
**P2** = IBM's press picture with the chair, Norsk Teknisk Museum, Wikimedia Commons. **P3** = two colour photos of a control panel, shut and open, Kent State.
**PP** = IBM GC22-7004-14, physical planning, PDF pages 33 to 42. **IN** = 3033 installation instructions 8271600, PDF pages 20 to 23, 112, 113, 119, 120.
**GD** = IBM GC20-1859-4, a guide to the 3033, PDF pages 57 to 76. **SD** = parts catalogue S126-0005-4 of the IBM 3277, a SISTER display.
**SF** = parts catalogue S131-0632-3 of the System/34, with the diskette drives 33FD and 53FD, SISTERS.

The model stands turned by 45 degrees, so that a visitor stands behind the operator's chair, in the open corner of the L.

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Plan | 1975 x 2286 mm, frames 10, 11 and 12 in an L; seen by the operator, frame 11 is the right arm and frame 12 the left one | PP, IN; the way the L lies agrees in P1 and P2 | MEASURED |
| Height | desk top 747 mm, displays 1243 to 1245 mm | PP; cameras of P1 and P2 solved together, corners fit within 1 to 6 px | MEASURED, SCALED |
| Displays | 402 mm wide, visor 477 mm from the rear, vent on the slope, knob, eight indicators, lock on the right side | P1, P2 | SCALED |
| Words beside the eight indicators | strokes only | no photo found shows them sharp enough | NOT KNOWN; the red of the indicators is ESTIMATE |
| Keyboards | 67 places for keys in three fields | counted in P1; names of function keys from GD | SCALED; a few legends that P1 does not show sharply follow the 3277 and are ESTIMATE |
| Control panel | 640 x 262 mm, bar 369 x 50 mm; all labels | GD figure 20.10.1, P3 | SCALED; depth of its housing, 152 mm, is ESTIMATE |
| Colours | blue doors and kneehole panels, charcoal ends, white tops, black panel | brightness in P1, the room's colours; P3 for the panel | ESTIMATE: P1 and P2 have no colour, and in P2 the panels look nearly black |
| Chair | round white seat, oval back, four legs with casters | P2 | SCALED; maker not found, width of the back is ESTIMATE |
| Front panel of frame 11, stiffeners inside the doors | | | ESTIMATE |
| Screens | operator frame and system activity frame, 80 columns | GD figures 20.25.1 and 20.25.5 | layout MEASURED; which display shows which frame and the shape of the letters are ESTIMATE |

In P1 frame 12 stands 6 to 18 mm lower than the rest. The model is level.

## Lamps

| Lamp | Lights when |
|---|---|
| `lamp_power` | Power On key: red during the power-on sequence, white when all supplies are up and there is no check (GD) |
| `lamp_microcode_power` | Microcode Power Control: the console has control of the power; lit from power-on to power-off with Power Select at System (GD) |
| `lamp_impl_pending` | the microcode of both console processors is being loaded (GD) |
| `lamp_off_pending` | Power Off has been pressed (GD) |
| `lamp_tp_active` | yellow while the link for remote service is active (GD) |
| `lamp_check_a_0` to `_7`, `lamp_check_b_0` to `_7` | the indicators beside each screen: a console or processor error condition (GD); dark in normal running |

The error lamps behind the small door of the panel are plain parts and stay dark.

## Inside

| Part | Modelled | Source | Kind |
|---|---|---|---|
| Control panel, inside | switches, looms, plate on posts, meters, cells, boxes of the indicators for consoles A and B | P3 | SCALED; the cord that holds the open front is left out |
| Frames, gates A, B and C, gate T with its connectors, places of the two diskette drives | | IN, PP | SCALED |
| Boards, cards, wiring | as in the IBM 3350, a machine of the same years | | ESTIMATE |
| Diskette drives | 8 inch, after the 33FD and 53FD | SF | ESTIMATE: model, size and the way they face |
| Supply under drive B | transformer, capacitors, breakers | no drawing found | place and contents ESTIMATE |
| Inside of the display | tube, yoke, high voltage supply, analog card with shield, two card gates | SD | SISTER; how it fits into the narrower case is ESTIMATE |

The display opens in the order of IN page 120: keyboard, front cover, side covers, top cover. Where the parts are set down is ours, and so is the way gates A and C are
lifted right out, while in the real machine they swing on hinges.
