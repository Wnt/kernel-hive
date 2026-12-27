# IBM 3803 Model 2 tape control and three IBM 3420 tape units: sources

Pictures are for comparison only and are not part of the repo. **N** = photos of a 3420 and a 3803 in the virtual museum of Newcastle University (moca.ncl.ac.uk/3420): the tape
unit is a MODEL 5, a sister of the Model 6 modelled here. **C** = photo of a row of 3420 with their 3803, 1982, Columbia University computing history. **A** = three photos of a
3420 row in the US National Archives, monochrome. **P** = photo of the 3803's CE panel, Wikimedia Commons. **M1** to **M4** = IBM 3803-2/3420 Maintenance Library, volumes 1 to 4.
**S** = GA32-0021-1, subsystem description. **R** = S229-5910, reference guide. **K** = parts catalogue of the 3803. **G** = GC22-7064-10, physical planning. Pages are PDF pages.

The unit is a Model 6, because the only colour photos show its slower sister and the manuals draw 4, 6 and 8 together. The archive row is IBM's: address disc, six lamps over
six keys and the meter are those of S and N.

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Tape unit | 762 x 749 x 1702 mm, panel box included | G pages 76, 144 | MEASURED |
| Tape control | 762 x 711 x 1524 mm | G pages 76, 144 | MEASURED |
| Order in the row | tape control at the left | G page 144, free space at its left end | seen |
| Front, reels, bar, columns, head | places and sizes | N front photo, held to the height of 1702 mm | SCALED |
| Reel | 267 mm | S, 10 1/2 in | MEASURED |
| Operator's panel | address disc, six lamps, four keys and two blank ones, meter | N, S page 32 | SCALED |
| Addresses 480 to 482 | | | ESTIMATE |
| Figures of the meters | | | ESTIMATE, arbitrary |
| Blue of the bar and of the 3803's front door | the blue of the 3350 disk units of this room | the bar in N is ochre, A and C show a middle tone | ESTIMATE |
| Power window | goes 320 mm down into the door, moved by a motor | M1 page 149 and one photo of A, the travel | ESTIMATE |
| Front door | hinged at the right, rear door at the machine's left | G page 144 | seen |
| Column door | glass, hinged at the right | N columns photo, M2 | SCALED |
| Label "9 DD" | on the box over the head | N, so from a Model 5 | sister machine |
| Tape path | reel, right column, head, capstan, left column, reel | M1 pages 123, 125, S | SCALED |
| Lowest points of the tape loops | six different heights | | ESTIMATE |
| Side covers | only at the two ends of the row | | ESTIMATE |
| Panel of the 3803 | meter, power switches, blank places | N, S figure 10 | SCALED |

## Lamps and doors

| Name (n = 0 to 2) | Lights when (S page 32) |
|---|---|
| `lamp_select_n` | Select: the tape control has selected this unit |
| `lamp_ready_n` | Ready: tape loaded in the columns, door and window shut, START pressed |
| `lamp_file_protect_n` | File Protect: the tape cannot be written; no ring in the reel, or rewinding or unloaded |
| `lamp_tape_indicate_n` | Tape Indicate: the marker at the end of the tape was sensed, or the tape broke |
| `lamp_power_check_n` | Power Check: open fuse, loss of air, or a voltage fault |
| `lamp_load_check_n` | Load Check: the tape did not thread |
| `lamp_control_power` | POWER ON of the 3803 (S figure 10, page 34) |

`door_front_n`, `door_window_n` (rides on the front door), `door_rear_n`, `door_control_front`, `door_control_rear`. The lit colours are ESTIMATE. The lamps of the CE panel do not
light. Reels, capstan and tape loops are separate objects in the code, but they are joined with the deck in the export: nothing in the hall turns them yet.

## Inside

| Part | Modelled | Source | Kind |
|---|---|---|---|
| Works behind the deck: motors, transfer valve, hoses, light source, cartridge motor | places and colours | N rear photos, M2 pages 58 to 83 | SCALED, depths ESTIMATE |
| Reel motor of the file reel with its air housing, machine reel motor with a bare end | | N, M2 pages 62, 63 | SCALED |
| Shafts at the front of the motors | | M2 | ESTIMATE |
| Capstan motor and capstan | | N, M2 pages 66, 69 | SCALED; its black cord goes to the side board in N, here to a plug on its arm |
| Logic gate of a tape unit | black box, wired side to the rear, air from below | N rear photo with the gate half out | SCALED |
| Cooling blower box, resistors | | N, M2 | SCALED |
| Pneumatic supply | motor, vacuum pump, pressure pump, two belts | M2 pages 90 to 96, M4 pages 120 to 136 | SCALED from drawings |
| Power supply and AC box | faces, fuses, circuit protectors, warning label | N, R page 138 | SCALED, their insides ESTIMATE |
| 3803 rear | CE panel, five boards, chart cards, mains cord, AC box | N rear photo, P | SCALED |
| CE panel | words, switches, lamps | P, N | SCALED; the lower two rows of the register block at 14 points are simplified |
| 3803 front | card covers in yellow chromate, DC supply, cables | N, blurred; K pages 6 to 28 | SCALED |
| Capacitors and regulator boards behind the cover of the DC supply | six and four | no source: K lists the DC supply only as one assembly, N shows it shut | ESTIMATE as a whole |
| Cards of the 3803 | MST cards in five boards | K, the look of an MST card | places which hold cards ESTIMATE |
| Paths of cables, single wires, words on the chart cards | | | drawn by a rule; the cards carry lines instead of words |
| Options of the 3803 | auxiliary gate and communicator are left out | K shows them, N does not | choice |
| Front rail of the frame comes off with the top cover; order of some steps; how far parts travel | | the steps up to the deck follow M2 | ESTIMATE |

No serial number is shown.

| View | Photo |
|---|---|
| `ref_front` | muut/kuvat/ibm3033cpx/tape_ibm3420/moca-3420-front.jpg |
| `ref_row` | muut/kuvat/ibm3033cpx/nara-1.jpg |
| `kansi` | muut/kuvat/ibm3033cpx/tape_ibm3420/moca-3420-capstan.jpg |
| `ohjain` | muut/kuvat/ibm3033cpx/tape_ibm3420/moca-3420-panel.jpg |
| `takaa` with the doors open | muut/kuvat/ibm3033cpx/tape_ibm3420/moca-3420-rear-gate.jpg, moca-3803-rear.jpg |
| CE panel | muut/kuvat/ibm3033cpx/commons-3803.jpg |
