# IBM 716 printer: sources

Pictures are for comparison only and are not part of the repo. **P** = IBM GC22-6706-2, IBM 7094 Physical Planning, page 46: plan and photo. **C** = IBM 223-6841, 716 Printer
customer engineering manual of reference: front and rear without covers (figures 3.1-1, 3.1-2), left end (3.1-3), 55 volt supply (3.1-4), shafts (3.2-1), control panel
(4.4-1), text. **A** = colour photo of a 7094 with its 716 in a private collection (piercefuller.com). **B** = photo of a 7094 at Columbia University with a 716 in use.

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Size | 1489 x 752 x 1194 mm | P, 58 5/8 x 29 5/8 x 47 in | MEASURED |
| Casters | 3 in, 52 x 23 3/4 in apart, 3 15/16 in from the right | P | MEASURED |
| Heights of the top, the bands and the seams | | P photo, C 3.1-1 | SCALED |
| Hood and carriage | | P plan and photo, C 3.1-1, A | SCALED; the plan and the photo differ by up to 170 mm on the hood's right end, the photo was followed |
| Ribbed bands | four and five ribs | P photo, A | SCALED |
| Keys | START, PRINT, STOP | C 4.3.00, P photo | names seen, order ESTIMATE |
| Lamps | SELECT, READY, FUSE, FORM STOP, POWER ON | C 4.3.00 | names seen; order ESTIMATE; colours as on the 711 ESTIMATE |
| Carriage buttons and knob | RESTORE, STOP, SPACE | P photo for the places, words as on IBM's tape-controlled carriages | SCALED, words ESTIMATE |
| Door of the control panel | 12 1/2 in wide, tips 12 1/2 in out | P plan; height from the photo | MEASURED, height SCALED |
| Latch of the left cover | | A | SCALED |
| Type plate | IBM 716, PRINTER | P photo, A | SCALED |
| Lid over the switches | outline only | P photo, C 3.1-1 | ESTIMATE |
| Paint | dark grey, a little brown | A and the 711 at Livermore | ESTIMATE, the photos differ |
| Paper | 377.8 mm wide, stands free above the hood | B | width is a standard form, ESTIMATE for this machine |
| Paper feed | comes up at the rear, round under the platen | the usual way of such a carriage | ESTIMATE |
| Rear covers | two, with louvres | no photo from the rear with the covers on | ESTIMATE |
| Cables | four, 14 in wide, 13 in from the right edge | P | MEASURED place, thickness ESTIMATE |

## Live parts

| Node | Moves or lights when | Source |
|---|---|---|
| `lamp_ready` | START has given the printer over to the computer | C 4.3.00 |
| `lamp_selected` | the printer has been selected, until the print cycle begins | C 4.3.00 |
| `lamp_form_stop` | the paper has come to its end | C 4.3.00 |
| `lamp_fuse` | a signal fuse has blown | C 4.3.00 |
| `lamp_power` | the 40 and 55 volt buses are on | C 4.3.00 |
| `door_panel` | by hand | P |
| `roller_platen` | a line has been printed, 150 a minute; six lines to an inch | C 1.0.00; line spacing is the usual one |
| `paper` | the web above the platen, 330 mm long | |

## Inside

The figures were scaled by the 52 inches between the casters. Widths and heights are SCALED. The figures give no depths: every depth is ESTIMATE.

| Part | Modelled | Source | Kind |
|---|---|---|---|
| Frame | base, four posts, beam over the gate | C 3.1-1, 3.1-2 | SCALED |
| Relay gate | swings on a hinge 12 1/2 in from the right end, 40 in long | P plan | MEASURED |
| Relays on it | nine rows in two bays | C 3.1-1 | mostly counted, numbers made up |
| Type wheels | 120 in the text, 60 drawn, with 47 characters | C 1.0.00 | simplified, order of the characters ESTIMATE |
| Print arms, shafts, gears of the print unit | | C 3.2-1 for the shafts | ESTIMATE |
| Analyzer unit | wires, two rows of contacts, dark roller cover below | C 3.1-1 | SCALED |
| Master circuit breakers, oil pump, capacitor, magnetic clutch | | C 3.1-1 | SCALED |
| Circuit breakers at the rear | two bays, three shafts, rows of terminals | C 3.1-2 | SCALED, the number of cams ESTIMATE |
| Dynamic timer, motor, generator, pulleys and belts | | C 3.1-2 | SCALED |
| Shoe connectors | four | C 3.1-2 | SCALED |
| Fuse panel | fuses, terminals, resistor, timer electronics, cartridge fuses | C 3.1-3 | SCALED |
| 55 volt supply | twelve capacitors, bus bars, resistor, fuses, transformer | C 3.1-4 | SCALED; where it stands is ESTIMATE |
| Colours of the inside | | black and white photos only | ESTIMATE |
| How each part comes out | | | ESTIMATE |
