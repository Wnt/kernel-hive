# IBM 3211 Printer with 3811 Control Unit, printer of the MVS machine: sources

Pictures are for comparison only and are not part of the repo. **F** = figure 1 of IBM's "Component Description", GA24-3543-0, 1970 (screened black and
white print of a 3211 with its 3811). **P** = figure 12 of the same, the operator's panel. **R** = figure 13, the panel at the rear. **G** = its text.
**N** = photo `IBM 3033 (1).jpg`, Norsk Teknisk Museum, Wikimedia Commons, CC BY-SA 3.0 (black and white; a 3211 and 3811 stand small at the back,
seen from the left end). **O** = System/370 Operator's Reference, page 199, on the swing gate.

Method: the camera of F was solved together with the size of the machine from 28 points, most within 5 pixels of a machine 3370 pixels wide.
Scale: the published size 145 x 74 x 136 cm. F alone gives 1.060 for width to height and 0.533 for depth to height, for the printer without the 3811;
the published figures give 1.066 and 0.544. So that size is of the 3211 alone, and the 3811 adds 706. The pitch of the holes in the form and
the distance of its folds agree with the scale. IBM's physical planning manual was not read, so the size of the 3811 is not confirmed.
All pictures named show a 3211. None of them is a 1403 N1 or a 3203. x right from the printer's left side, y back from the front, z up, millimetres.

## Outside

| Item | Modelled | Source | Kind |
|---|---|---|---|
| 3211 | 1450 wide, 740 deep, 1360 high, without the 3811 | published size, F | MEASURED by others, checked in F |
| 3811 | 706 wide, same depth, top at 1186 | F | SCALED |
| Top plate | upper face at 1186, 31 thick | F | SCALED |
| Hood | 27 to 1363, front set back 116 at the foot and 156 at the top | F N | SCALED; the lean is about 37 in F and 58 in N, 40 is modelled |
| Front panels | seams at 231, 480, 1011, 1446 and at 729 above the floor | F | SCALED |
| Frame round the forms window | 480 to 1011, light | F | SCALED |
| Plinth | 92 high, set back 31 at the ends | F | SCALED |
| Window | 481 to 1000 across, continues to 304 from the front over the top | F N | SCALED, no glass modelled |
| Operator's panel | five columns 33.3 apart, four rows 33 apart, keys 24 x 19 | words and order P, places F | SCALED |
| Small black window at the right of the hood | three light marks | F; the figures cannot be read | place SCALED, content left out |
| Names | IBM and 3211, IBM and 3811 | place and size F | outline from IBM's mark of the time, ESTIMATE |
| Paper | 377.8 wide, 11 in folds, right edge at 860 | width stated; its place is chosen for that width, F shows the right edge at about 805 | ESTIMATE in place |
| Pale bars on the supply | half an inch | faint bands in F | SCALED, hue ESTIMATE |
| Roller behind the window | light, 84 across | light band right of the paper in F | ESTIMATE |
| Colours | white hood and sides, near-black front and top plate | tones of F; N shows a dark side | hue ESTIMATE, no colour photo of a 3211 found |
| Rear, louvres, stacker opening | plain | none | ESTIMATE |
| Rear panel | 100 x 150 | R | lettering and form R, size and place ESTIMATE |

## Lights and moving parts

Places are the keys of P, counted from the top row, left to right. Meanings are from G. G does not say which colour a light has. In F, PRINTER READY
is lit and looks white, so it lights white. The other white lights and the red of the four checks are ESTIMATE.

| Name | Place | Lit when | Colour |
|---|---|---|---|
| `lamp_power` | row 1, 1 | power is on | white, ESTIMATE |
| `lamp_vacuum` | row 1, 2 | the bag of the type cleaner needs a change | white, ESTIMATE |
| `lamp_platen` | row 1, 3 | the platen does not work as it should | white, ESTIMATE |
| `lamp_carriage_stop` | row 1, 5 | key pressed: the drive motor of the tractors has no power, for setting up forms | white, ESTIMATE |
| `lamp_end_of_form` | row 2, 1 | 38 or less of the last form is left below the print line | white, ESTIMATE |
| `lamp_print_check` | row 2, 2 | an error in the last line printed | red, ESTIMATE |
| `lamp_carriage_check` | row 2, 3 | the forms did not move as told | red, ESTIMATE |
| `lamp_form_check` | row 3, 1 | forms jammed, torn or run out; PRINTER READY goes out | red, ESTIMATE |
| `lamp_ribbon_check` | row 3, 2 | the ribbon moves wrongly or folds | red, ESTIMATE |
| `lamp_check_reset` | row 3, 4 | with PRINT CHECK: the coils of the hammers are protected | white, ESTIMATE |
| `lamp_carriage_restore` | row 3, 5 | the carriage has found channel 1 and the printer is not ready | white, ESTIMATE |
| `lamp_stacker` | row 4, 1 | the stacker is full | white, ESTIMATE |
| `lamp_printer_ready` | row 4, 4 | the printer is ready | white, as in F |

`lid_cover`: the motorized cover, by the key COVER (`button_cover`); G says that a command of the program (Raise Cover) lifts it too. It turns 50 degrees about its rear upper edge: ESTIMATE.
`door_forms`: the frame round the forms window swings out on its right side: ESTIMATE.

## Inside

No picture of the inside was found, and no field engineering manual. All sizes, places and forms are ESTIMATE.

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Type train cartridge 3216 | oval track, 432 characters | G | number stated, form ESTIMATE |
| Hammers | 132, a tenth of an inch apart, striking type against ribbon, form and platen | G | principle stated |
| Print line | 1106 above the floor | G: 14 lines are printed before the first can be seen | from the window's lower edge |
| Print unit gate with release lever | swings out on the left | G O | hinge side ESTIMATE |
| Ribbon on a separator frame | sheet between two rolls | G names the ribbon, O the frame | form ESTIMATE |
| Tractors above and below the print line, moving platen | two pairs | G O | form ESTIMATE |
| Power stacker with adjusting lever and roll | shelf, four rolls | G O R | form ESTIMATE |
| Vacuum unit with bag | box, motor, bag | G names cleaner and bag | form ESTIMATE |
| Power supply, frame | plain | none | ESTIMATE |
| Logic of the 3811 | six boards of small cards on a gate | none | ESTIMATE |
| Hydraulic unit | left out | G names a drive motor for the carriage, no hydraulics | left out |
| Order of opening | cover, paper, ribbon and type first | G O; the rest none | ESTIMATE |

## Views that repeat a picture

| View | Picture |
|---|---|
| `ref_kuva1` | F. The picture's view camera was shifted, so the lower half of the view compares with it |
| `ref_oslo` | N, the printer at the back |

## Checked again on 26 December 2026

| Detail | Now | Source | Status |
|---|---|---|---|
| Roller behind the window | runs on to the window's right end; its end cannot be seen | F: the light band fades into the dark there | SEEN, length ESTIMATE |
| Unprinted forms | a dark slit between the stack and the lower edge of the window frame | F | SCALED, 8 mm |
| Front, top plate, plinth | darker; the plinth is the darkest | F | tone SCALED, hue ESTIMATE |
| Unlit keys | darker, so that a lit one stands out | F | tone by eye, ESTIMATE |
