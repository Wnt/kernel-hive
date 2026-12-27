# CONTROL DATA 501 Line Printer, printer of the CDC 6600: sources

Pictures are for comparison only and are not part of the repo. **F10** = figure 10 of Control Data's "1700 Standard Peripheral Equipment" manual 60182700, black
and white. **F3**, **F4**, **F6** = figures 3 (buttons), 4 (mechanism behind the doors) and 6 (format tape reader) of the "Peripheral Equipment Reference Manual"
60156100, which treats the 501 and the 505 together. **L** = two photos of a 501 in the Living Computers museum, Seattle, whose header is dark. **V** = a photo of a
501 from the rear, VicTAB. **C** = a photo in the Computer History Museum, object 102627359, seen from the rear and above. **M** = text of the manuals.

MEASURED: from a photo with a solved camera or from a published figure. SCALED: from a photo without a certain scale. ESTIMATE: our own.

One camera solution for F10 and both L photos together, with the published 42.5 x 26.5 x 51.1 in held fixed, fits most points within 5 pixels of 4288.

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Cabinet | 1080 x 673 x 1298 mm | published size, confirmed by F10 and L | MEASURED |
| Side panels, header, sill | 25.5 mm front edges, joint 86 mm behind the front, header 86 mm high with joints at 307 and 771 mm | F10, L | MEASURED |
| Doors | two, 14 panes each, pitch 76.8 mm, dark glass set back 35 mm | F10, L | MEASURED, depth of the glass SCALED |
| Hinge sides of the doors | outer edges, since the leaves meet at the rail in the middle | no picture of an open door | ESTIMATE |
| Name plate | 235 x 29 mm, CONTROL DATA, PRINTER, 501 | F10, letters traced from it | MEASURED |
| Buttons | 2 rows of 4, caps 35.4 x 20.4 mm, words as in F3, about 4.7 mm letters; caps white | F10, L, F3 | MEASURED; white by eye from L |
| Window in the top | about 420 x 562 mm | V and C; F10 is too flat to show it | SCALED |
| Rear sheet, paper slot, four small buttons | places from the photos | V, C | SCALED, PROBABLE |
| Stacker | 648 mm wide, 683 mm high, stands out 332 mm behind the cabinet | V, C, which agree within 15 to 30 mm | SCALED, PROBABLE |
| Paper | 377.8 mm wide, folds 11 in apart | a common size of the time; V shows a form of about 420 to 430 mm | ESTIMATE |
| Print side up, read from the front | the form climbs at the front with its print towards the drum, then bends to the rear | M: the form lies between the lower side of the drum and the hammer bank | derived |
| Light paint | #d8d3c5 | L, less yellow, near the museum's CDC 6600 | ESTIMATE |
| Dark paint | #2c2d30 | L | ESTIMATE |
| Casters | four, set back | one is seen in L | form ESTIMATE |

No serial number is shown. The plate of the museum machine has one beside it; it is left out.

## Lamps

| Lamp | Button | Lights when (M) | Colour |
|---|---|---|---|
| `lamp_power` | POWER ON | power is on | white, ESTIMATE |
| `lamp_ready` | START | the printer is ready | white, ESTIMATE |
| `lamp_stop` | STOP | the printer is not ready, printing is held | white, ESTIMATE |
| `lamp_paper_out` | PAPER OUT | the supply has run out or the paper is at fault | white, ESTIMATE |
| `lamp_parity_override` | PARITY ERR. OVERRIDE | printing goes on in spite of parity errors | white, ESTIMATE |

POWER OFF, SINGLE SPACE and PAGE EJECT do not light.

## Inside

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Blocks beside the drum, knobs, words, penetration scale, crank | in front view | F4 | SCALED |
| Drum | 64 rows, 136 columns, bright housing with a slot | F4, M; diameter not given | SCALED, diameter ESTIMATE |
| Tractors, four, on long shafts | two below and two above the drum | F4, M | SCALED, the upper pair ESTIMATE |
| Ribbon | as wide as the form, outer roll at the front, inner roll behind the drum | M | rolls' places ESTIMATE |
| Hammer bank | 136 hammers, drawn back by the crank | M | form ESTIMATE |
| Format tape reader | lamp, lens, photocells, sprocket, loop of eight levels and 66 frames | F6, M; place F4 | form SCALED, size ESTIMATE |
| Guide with rods | in front of the supply | F4 | SCALED |
| Paper supply, motors, belt, power supply, card chassis, frame | | no picture | ESTIMATE |
| Order of the first steps | doors, crank, tractors, ribbon rolls | M: loading of paper, change of ribbon | from the text |
| Rest of the order, all paths | | | ESTIMATE |

## Views beside photos

| View | Photo |
|---|---|
| `ref_fig10` | F10. Its optical centre lies near the upper edge, so the view is higher than the photo: the photo is the lower half of it |
| `ref_lcm1`, `ref_lcm2` | L |
