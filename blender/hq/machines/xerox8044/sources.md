# Xerox 8044 Print Server, laser printer

One unit on the floor: the printer of the 8044 Print Server (Xerox 8000 Network System, 1981-82), first build (B1) with the output bin inside
the left side. The processor and the terminal of the print server are not modelled. 560 wide, 660 deep, 910 high, millimetres.

Pictures are for comparison only and are not in the repository.

- **P** Xerox's colour photo in the print server brochure of 1982 (page 1); **B** the brochure's table of sizes (page 4)
- **F** service manual 600P88767, *Printers and Fax Reference* (1986), figures 2-3 to 2-18
- **O** *Print Service 10.0*, the operator's book (1986)
- **S** DEC LN01 service manual and photos: a sister printer made by Xerox with the same control panel

The cameras of P and of figure 2-17 were solved with the box of B. P then fits within 2 pixels of 827 (about 3 mm); the drawing misses by up to 30 mm.

| Item | Modelled | Source | Basis |
|---|---|---|---|
| Width, depth, height | 560 x 660 x 910 | B | MEASURED |
| Top cover, slope of the console, dark seam | front edge 894, seam 834 to 842, black along its whole front | P | SCALED |
| Front recess, grille of 25 slots, red panel | 464 x 346, 25 x 82, 400 x 174 | P | SCALED |
| Depth of the recess | 55 | P, F 2-17 | ESTIMATE, the pictures do not fix it well |
| Stepped hole, two cassettes, label fields | fronts 249 x 33 | P | SCALED |
| Fronts of the cassettes | 1.5 proud of the red panel, black all round | P | SEEN; depth ESTIMATE |
| Lever between the cassettes | turned aside, 78 wide | P | SCALED; F shows it upright |
| Name strip | 110 x 15 | P | SCALED |
| XEROX | letters of the museum's Star | P, brochure's masthead | same letter forms |
| Console: window, ten keys, C, lamps, keys | places within 3 mm | P, F 2-17 | SCALED; right half from F |
| Signs on the two keys, On Line, Off Line | as on the LN01 | S | ESTIMATE for this machine |
| Key at the right end | blank | F, O | P shows a light mark on it, too small to read |
| Flip cards | six plain cards | P, F | words cannot be read, left out |
| Toner cover in the top | joint lines | F 2-6, 2-8, 2-17 | SCALED roughly |
| Opening of the output bin | 447 x 200, rounded | P | SCALED. F draws it 375 high |
| Third row of slots under the opening | left out | F only | not in P |
| Outer edge of the output tray, hand notches | 650 above the floor | P, F 2-17 | SCALED, the two agree within 4 mm |
| Slope of the tray (7 degrees), inner wall, exit slot | | | ESTIMATE |
| Louvred ramp under the tray | 33 degrees | P 30, F 45 | SCALED |
| Rear: hand grips, grille, bumpers, fasteners, cable notch | | F 2-6 | SCALED roughly |
| Interface cable and mains cord | leave the notch and end short | | ESTIMATE |
| Casters, locks on the front pair | twin wheels, 56 | F 2-7, 2-17, 2-18 | SCALED roughly; set in, as P shows a dark gap |
| Beige, red, browns | | P, warm light, against the museum's Star | ESTIMATE |

The dispatch label at the rear of the top (F 2-17) is left out, as its print is not known.

## Paper

O, pages 43 and 44: letterhead lies in the cassette face down, head to the rear, holes to the right. The sheet so runs long edge first, turns
over once at the right side and comes out to the left face up: the left edge of the page ahead, its top toward the rear. The node `paper` is
one US Letter sheet, 215.9 x 279.4, u = 0 at the page's left (outer) edge, glTF v = 0 at its top (rear). `paper_out` is the edge at the exit slot.

## Lamps and parts that open

| Name | What | Source | Basis |
|---|---|---|---|
| `lamp_online`, `lamp_offline` | two round lamps left of their keys | P, F, S | place SCALED, red from F's text, the exact red ESTIMATE |
| `lamp_warming` | the code L1 in the window, one lamp for the whole code | O: L1 for about six minutes while the fuser warms up | code from O; form and colour of the digits ESTIMATE |
| `door_front` | hinge at the left, 100 degrees | F 2-16, 2-18 | angle ESTIMATE |
| `tray_paper`, `tray_paper2` | upper cassette 8 1/2 x 11, lower 8 1/2 x 14 | P, O | length and travel ESTIMATE |

The window shows no other codes: the hall's contract has lamps of one colour, not digits. The cassettes pass through a hole in the door, so the door
must not swing while a cassette is out. On the real machine they come out through the shut door; here `behind` has the hall open the door first, which keeps the two clear of each other.

## Inside

From the drawings: main switch, print counter, interlock, plate with its openings, slotted fuser cage, latch, green handles' places and the transport's shaft
(F 2-16); developer module at the right with magnetic roll, gears, latch and hose (F 2-11 to 2-14); drum module (F's text); toner through the top;
long toothed belt with seven pulleys and a big round fan behind the rear cover (F 2-6); power supply at the bottom (F 2-8).
ESTIMATE: all sizes and depths inside, the colours, the laser scanner's form, the paper guide, the power supply's contents, the card cage with
four boards, the paths and most of the order.

## Views

| View | Picture |
|---|---|
| `ref_photo` | P. Shown with a centred camera: P is the part from 0.457 of the height down to the lower edge |
| `ref_fig217` | F figure 2-17, the left 0.478 and the upper 0.885 of the view |
