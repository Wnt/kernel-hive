# Xerox Dover laser printer

One unit on the floor: the Xerox 7000 Reduction Duplicator that Xerox PARC turned into a laser printer in 1976. Millimetres, origin on the
floor under the middle of the footprint, front -Y. Outer box with everything shut: 1651 wide, 820 deep, 1137 high. The machine modelled is the
one of the Computer History Museum, because its photos show the new top covers and what is under them.

Pictures are for comparison only and are not in the repository.

- **F** Computer History Museum, photo from the front with both top covers raised; **A** the same machine from above
- **C** the museum's catalogue: 1976, 41 1/2 x 68 x 31 7/8 in
- **M** the Dover maintenance binder, 466 pages (page numbers of the PDF): Dover drawings of 1976-78 with the Xerox 7000 parts list and service manual
- **O** *A Programmer's Guide to Orbit, the ROS Adapter, and the Dover Printer*

## Size

C gives 68 in, M (page 249) 65 x 32 in for the Xerox 7000. The camera of F was solved with depth and height left free. With 65 in over both end
boxes the top of the body comes at 1044 (41.1 in; C has 41 1/2) and the raised covers get a length of 820, right for a body 32 in deep. With 68 in
the body would be 1091 high and the covers longer than the machine is deep. So the model follows 65 in. F then fits within about 1.5 pixels of
655, about 5 mm. Where the 68 in were measured is not known.

| Item | Modelled | Source | Basis |
|---|---|---|---|
| Width over tray and feeder | 1651 | M 249 | MEASURED |
| Body | 1275 wide, 392 to 1044 high | F | SCALED |
| Depth of the body | 785, covers 820 | M 249, C, F | SCALED from the raised covers |
| Top covers | 88 high, joint at x 80, hinge line 1049 high at the rear edge, open 65 degrees | F | SCALED; shut place derived from the hinges |
| Crossed bars, latch bar, foam strip under the covers | | F | SCALED |
| Front picture frame, two blue doors, bright rails | joint of the doors at x -24 | F | SCALED |
| Dark plinth, casters | 125 to 390, wheels 76 | F | SCALED; the rear pair ESTIMATE |
| Receiving tray: two padded side panels | 158 x 348, 28 thick | F, M 243 | front panel SCALED, rear one the same |
| Slope of the tray's floor | 35.5 degrees | M 347 | from the drawing |
| Paper feeder with its chute | 205 wide, 233 to 645 high | F, M 190-199, 391 | SCALED; the open side with the stack from M |
| Uni-lever on the feeder | | F, M 190 | SCALED; depth ESTIMATE |
| Side covers, lock | | M 236-243 | form ESTIMATE |
| Rear: two doors, vents, plate on the plinth | | M 236-243 | that they exist from M, places and sizes ESTIMATE |
| Mains cord | leaves under the base casting, ends short on the floor | M 257: through a strain relief to TB1 | place ESTIMATE |
| Cable to the Alto | same | M 6: nine wire cable and video cable | place and form ESTIMATE |
| Colours | grey-white, grey-green covers, blue, navy | F | matched by eye, ESTIMATE |

The stuck-on carton pieces with parts of the word XEROX, and all words that cannot be read, are left out. The machine carries no name of its own in F.

## Paper

The paper goes in at the right end and comes out at the left (M 387), long edge first. The leading edge is the LEFT edge of the page (O, 3.1).
Spruce lists for the Dover "First page at top of stack: No" (M 36), so the page comes out face up. Its top therefore points to the rear, and who
stands in front of the machine has it upright; it is not `turned`. The node `paper` is one US Letter sheet, 215.9 x 279.4, u = 0 at the page's left
(outer, lower) edge, glTF v = 0 at its top (rear). `paper_out` is the upper right edge, the one that left the machine last. Five blank sheets under it
belong to the tray. The thickness of that pile is an ESTIMATE.

The front panel of the tray hides most of the sheet from straight in front. It is seen from the left and from the left front.

## Lamps and parts that open

All lamps and keys are on the console under the right top cover or in the shelf under the left one, so the covers have to be raised to see them.

| Name | What | Source | Basis |
|---|---|---|---|
| `lamp_ready` | READY, green | M 136, 183 | place and colour from M |
| `lamp_notready`, `lamp_check`, `lamp_papertray`, `lamp_paperpath` | legends, red | M 136, 183 | same |
| `lamp_laser_power`, `lamp_laser_other` | the two amber LASER ON lamps | M 135, 183 | wired back to back, so one of them is lit |
| `lamp_local`, `lamp_remote_normal` | red LEDs beside the switch | M 135, 183 | which one is lit follows the switch |
| `button_power`, `button_start`, `button_stop`, `button_local` | keys and toggle of the console | M 136, F, A | SCALED |
| `button_logic`, `button_laser` | toggle of the logic supply, key switch of the laser | A, M 2-5 | place SCALED |
| `lid_left`, `lid_right` | 65 degrees | F | SCALED |
| `door_left`, `door_right` | hinges at the outer edges, 110 degrees | M 387 | angle ESTIMATE |

The exact lit colours are an ESTIMATE. The gas springs that hold the covers up (M 182, F) are only in the open version: they would need joints of their own.

## Inside

Under the covers: places from A with some 2 mm to a picture point, heights and depths ESTIMATE. Logic power supply by LH Research; card cage with
Engine Control, Motor Driver, Video Adapter and Command Adapter; the slanted Relay Module; the scanner's base plate, 10 degrees out of level (M 145), with
laser tube, detectors, spinning mirror with 32 facets (O), long mirror; the shelf with its two switches; covers of the drum and the toner. Which board
stands in which slot, and what is on the boards, is an ESTIMATE.

Behind the front doors, from M 387-400, 427, 437, 442, 461-465: drum (three images fit round it, M 437; diameter 240 ESTIMATE from that), corotrons,
developer, brush, fuser, register stop drawer, A and C transport, small supplies. Forms from the drawings, sizes ESTIMATE. The lower bay behind the
plinth (compressor, transformer, vacuum) and the blowers behind the rear doors are not modelled.

The foot of the gas springs lies straight below their upper end when the covers are open, as F shows. Order and paths of the open version are an ESTIMATE.

## Views

| View | Picture |
|---|---|
| `chm` | F, from its solved camera |
