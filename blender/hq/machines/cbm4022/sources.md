# Commodore CBM 4022 Tractor Printer: sources

Version: the 240 V printer of 1980 in the light case, beside a CBM 8032.

**U** = 4022 Printer User's Manual, Commodore, 1980 (archive.org), with a cover photograph and line drawings. **A** = Commodore's leaflet of the
4022 (archive.org), photograph and data. **Z** = three pictures of a 4022 and a 4023 (zimmers.net). **D** = circuit drawings 4022022 and 4022032
(funet.fi). **E** = Epson MX-80 technical manual (bitsavers.org), used for the inside: the 4022's case and mechanism look much like Epson's. That
kinship is inferred from pictures.
SCALED = measured in a picture with the case width of 380 mm as the scale. ESTIMATE = not found in any source.
Frame: x right, y back, z up, in millimetres, the middle of the footprint on the desk is 0. See `layout.py`.

## Outside

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Case | 380 x 320 x 100 mm | A | stated |
| Seam, slanted lower case, deck, front | | A, U, Z | SCALED |
| Case colour | that of the CBM 8032 model | pictures are printed or have few colours | hue ESTIMATE |
| Cover with a dark window | 319 mm wide, hinged at the front | U Fig. 1, A | SCALED; edges of the window and how dark it is follow the photograph on the cover of U |
| Angle of the open cover | 118 degrees | U Fig. 1 shows it open | ESTIMATE |
| Strip "commodore Tractor Printer 4022" | 306 x 12.8 mm, black | A, Z, U cover | SCALED, drawn |
| Paper feed button with a red lamp | right, on a black panel | U, A | place SCALED, travel ESTIMATE |
| Knob | 52 x 17.5 mm, on the shaft of the pin wheels | U Fig. 1 | SCALED; its middle is at 75 mm, pictures suggest about 84 mm |
| Wire paper rest | stands in two holes of the rear | U text and drawings | form SCALED, wire thickness ESTIMATE |
| Rear: mains socket right, round part beside it, 24-pin IEEE-488 socket left, all in the lower case | sides as seen from the front | U Fig. 3 | order from the drawing, places and heights ESTIMATE |
| Round part of the rear | fuse holder | D shows a 1 A fuse | reading of the drawing, ESTIMATE |
| Power switch | rocker with a white dot, at the rear | U text | stated, place ESTIMATE |
| Vents at the rear corners | | A, Z | SCALED, count ESTIMATE |
| Underside | feet, screws, grilles | | ESTIMATE |
| Name plate | no serial number | | left out on purpose |

## Paper

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Print | 80 characters to the line, 10 to the inch, so 8 inches; 8 needles | U, A | stated |
| Paper | fan-fold, 241.3 mm wide, form of 279.4 mm | U: 8.5 inches and two strips of 0.5 inch | stated, height is that of common 11 inch paper |
| Holes | half an inch apart | U | stated; the model's paper is blank and has no holes |
| Path | in at the rear, under the platen, up over the pin wheels in front, out over the blank paper | U Fig. 5 | order stated, curves ESTIMATE |
| Holders and their levers | locked with the levers to the rear | U | stated, forms SCALED, angle of 75 degrees ESTIMATE |

## Inside

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Ribbon cartridge | part 905242-01 | U | number stated, form SCALED from E and U Fig. 1 |
| Print head, guide bars, belt, motors, frame | | E | ESTIMATE for this printer |
| Circuit board, its parts | 6504, two 6532, 6522, 2364 ROM, 74-series, 555, 4 MHz crystal, drivers, 7805, large capacitors, fuse, sockets P1 to P4 | D | parts stated, places on the board from the drawing where it shows them, else ESTIMATE, tracks invented |
| Transformer, mains filter, places of the boards | | E | ESTIMATE |

## Motions

- Order of opening: U for the cover, the paper, the rest and the cartridge. E for the rest of the machine.
- The printout and the blank paper come out as two pieces.
- The lamp lights when the printer waits for more from the computer, and also tells of errors (U).
