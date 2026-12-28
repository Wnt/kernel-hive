# IBM 729 II tape units of the IBM 7094: sources

Pictures are for comparison only and are not part of the repo. **T1** = photo of a 729 in a private collection (piercefuller.com). **T2** = photo of four 729 II units in the
Computer History Museum, Wikimedia Commons. **T3** = close photos of a 729 there, Wikimedia Commons. **M5** = IBM 223-6988, 729 II, IV, V and VI customer engineering
reference manual. **V1** = short film of the four 729 units of the Computer History Museum at work, ibm-1401.info. **M1** = IBM GC22-6706-2, Physical Planning, page 48.

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Unit | 737 x 864 x 1753 mm | M1, 29 x 34 x 69 in | MEASURED |
| Front: header, window, cross bar, white sides, clear middle | heights and widths | T1, with the front face held to the published size | MEASURED |
| Operator's panel | address wheel, seven lights, five keys, their words and colours | T1, T2, M5 figure 4 | MEASURED |
| Type plate | IBM 729 II, MAGNETIC TAPE UNIT | T2 | SCALED |
| Reels | 267 mm; clear file reel, white machine reel with three windows | T1, T2, M5 figure 35 | MEASURED |
| Label on the file reel, sticker and raised lines on the machine reel | so that one sees the reels turn | T2 and other photos of 729 reels | seen, places ESTIMATE |
| `reel_file_n`, `reel_machine_n` | each reel with its hub is a node of its own that turns on its shaft | | for the hall |
| Rollers, head covers, columns | flanged rollers, prolay idlers, drive capstans | T1, T3, M5 figure 35 | SCALED |
| Holes of the column switches | at a third and two thirds of each column | M5 page 47 | MEASURED, their size ESTIMATE |
| Tape path | from the inner side of each reel round a roller, down and up the column, over the prolay idler, under the split guide, across the head | M5 figure 35 | SCALED |
| Front edge of the tape | 2.4 mm, so that one sees it from the front; a real one is as thin as a hair | | our choice |
| `tape_n` | a node of its own; the hall moves its loops about the holes of the switches | M5 pages 47 and 63, V1 | for the hall |
| Front door | hinged at the right | M5 figure 17, M1 | seen |
| Sliding window | goes down into the door, 424 mm | M5 figures 60 and 61 | seen, travel SCALED |
| Panels and switches beside the columns | service panel left, clutch panel right, column switches | M5 figure 17 | SCALED, words not readable, left out |
| Rear covers | plain, with a grille | M1 gives only the swing of a rear door | ESTIMATE |
| Address figures 1, 2 and 3 | | | our choice |
| Year on the page | late 1950s | not in the manuals or photos used here | ESTIMATE |

## Lamps

| Lamp | Lights when (M5) |
|---|---|
| `drive_n_address_power` | the illuminated figure of the address wheel, with the power |
| `drive_n_selected` | SELECT, the unit is selected by the computer |
| `drive_n_ready` | READY, the tape is loaded and the unit is under computer control |
| `drive_n_density_low`, `drive_n_density_high` | the density in use; one of the two |
| `drive_n_file_protect` | FILE PROTECT, no write ring in the file reel, no reel, or during load and rewind |
| `drive_n_tape_indicate` | TAPE INDICATE, the end of the reel was met while writing |
| `drive_n_fuse` | FUSE, a circuit protector has tripped |

Lit colours are ESTIMATE.

## Inside

M5 pages are named by their figures. **T4** = colour photos of 729 units with covers off, Wikimedia Commons: clutch from the rear, detail of the deck, left side, signal
cable and its shoe. **G1** = photos of an SMS card gate and its wire side in an IBM 1401, ibm-1401.info: a sister machine with the same cards and the same wire wrap.

| Part | Modelled | Source | Kind |
|---|---|---|---|
| Reel clutches | three on each shaft, three-groove pulleys, slip-ring brushes, eddy current disc on the right one | T4, M5 figures 18, 19, 52 | SCALED |
| Drive motors and belts | one forward, one backward, 1/4 HP; two belts to each clutch, crossed | M5 figures 18, 19 and text | SCALED |
| Capstan motors, take-up motor, worm shaft, rewind motor | | M5 figures 18, 19 | SCALED |
| Fan with wire guard, pressurizing blower | under the top cover | M5 figures 18, 19, 54 | SCALED |
| Logic gate | hinged at the right post, ten rows of 26, which places hold cards | M5 figures 7, 7A, 20 and text | SCALED |
| Colours of the cards and the wires | brown cards, yellow wire | G1 | sister machine |
| Parts on one card, path of one wire | | | drawn by a rule, no real circuit |
| Rear CE panel | switches and their words | M5 figures 7 and 20 | seen |
| Two gate blowers, DC circuit protectors | | M5 figure 20 and text | SCALED |
| Motor control box | cover hinged at its foot, relays, terminal blocks, resistors, circuit protectors; its small label is blank | M5 figure 32 | SCALED |
| AC raceway | plugs for the motors; two readable names | M5 figure 20 | SCALED |
| Power supplies | three shelves, terminal blocks, regulator cards, ferro-resonant transformer | M5 figure 18, colours T4 | SCALED |
| Vacuum pumps and hoses | one on the other, at the right | M5 figure 19 | SCALED, path of the lower hose ESTIMATE |
| Connectors | two signal receptacles, two power connectors, sign, outlets, lights | M5 figure 20 | SCALED |
| Signal cable | grey, with shoe and bail | T4 | SCALED |
| Glass doors of the columns | | M5 figures 48 to 50 | SCALED, hinge side ESTIMATE |
| Read amplifiers | seven cards behind the blue cover | M5 figure 17 and text | place seen, their look ESTIMATE |
| Side covers, order of the steps and how far parts travel | | | ESTIMATE |

No serial number is shown.
