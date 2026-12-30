# IBM 7094, the 7151 console: sources

Pictures are for comparison only and are not part of the repo. The set follows one real installation, the 7094 of a private collection: the console in front,
the 7606 Multiplexor and the 7110 Instruction Processing Unit side by side behind it. The frames are in cpu_ibm7094/sources.md, the tape units in tape_ibm7094/sources.md.

**P1** = photo of the console from the front with the kick plate off, **P2** = photo of the whole set, both from a private collection (piercefuller.com).
**C3** = close photo of the panel of the console in the Computer History Museum, Wikimedia Commons, CC BY 4.0; two more Commons photos of it (CC BY-SA 3.0) and one of its keys
(CC BY 2.0). **L** = photos of the 7094 at Lawrence Livermore (computer-history.info). **M1** = IBM GC22-6706-2, Physical Planning. **M2** = IBM 223-2723, 7094 II customer
engineering manual, volume 3. **M3** = IBM A22-6535 and GA22-6703, reference and operator's manuals.

MEASURED: from a photo with a solved camera or from a published figure. SCALED: by proportion. ESTIMATE: our own.

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Outer size | 1524 x 1041 x 1245 mm | M1, 60 x 41 x 49 in | MEASURED |
| Table, desk panel, upright face | table 737 mm high, desk panel 8.5 degrees, face 17 degrees from upright and 351 mm long | three photos solved together | MEASURED |
| Lamp panels | 746 x 131 mm (two), 266 x 283, 246 x 283; lamps 19.05 mm apart, rows 36 mm | C3, fits within 1.5 pixels | MEASURED |
| Wording of the panels | all letters | C3, P1, M2, M3 | read |
| Lit caps and power strip | places and order | P1, C3 | MEASURED |
| Entry keys, sense switches, buttons | places, colours in groups of three | C3, Commons photo of the keys, P1 | MEASURED |
| Index register display on the roof | 746 x 107 x 172 mm, D to G | P1, P2 | SCALED |
| Name plate | 488 x 33 mm | P1 | SCALED |
| Hour meters in a loose box | on the table at the right | P1, P2 | SCALED, meters' faces ESTIMATE |
| Customer engineer's panel | lamps, switches, wording | M2, figure 105 | place MEASURED, details SCALED from a drawing |
| Marginal check panel under the lid | two voltmeters, keys, toggles | M2, text and figure | arrangement in part ESTIMATE |
| Lamp without words above the channel lamps | one lamp, unlettered | the letters on the collection's machine are its owner's tape | left blank |
| Hinges of the kick plate | two, at the foot of the frame | P1 | SCALED |
| Rear doors | eight, 175 x 635 mm, hinged at the top | M1 | size MEASURED, look ESTIMATE |
| Colours | cream, two greys, olive | P1, P2, by eye | ESTIMATE |

Red marks and labels that an owner has put on the machine are left out, and so is every serial number.

## Lamps

| Lamps | Lights when | Kind |
|---|---|---|
| `storage_*`, `accumulator_*`, `mq_*`, `index_a` to `index_g`, `instruction_*`, `counter_*` | the bit is a one | M2, M3 |
| `address_*`, `tally_*`, `cycle_*` and the others behind the door | the register bit or trigger named is on | M2 |
| `channel_busy_a` to `_h` | the channel is selected (CHANNEL SELECT) | M2 |
| `command_trap_*`, `tape_check_trap_*`, `channel_tape_check_*` | the channel's trap or check is set | M2 |
| `trap_control` | no channel trap is being carried out | M2 |
| `ready`, `automatic`, `program_stop`, `io_check` | state of the machine | M3 |
| `power`, `console_power` | the power is on | M3 |
| `mod_check_*`, `cpr_power_check`, `io_power_check` | a fault in the voltages | M3 |

Lit colours are ESTIMATE: incandescent bulbs behind clear or tinted caps.

## Inside

| Item | Source | Kind |
|---|---|---|
| Contact gate, bundles of yellow wire, power section with two rows of capacitors, steel tube, posts | P1 | SCALED, depths ESTIMATE |
| Gates A to H at the rear, power supply in A, tail gate in H | IBM 223-6895, 7094 customer engineering manual, page 182, figure 7.6-1 | places read |
| Tail gate: twelve signal connectors of 40 contacts, three power connectors at a slant | the same figure and its text | SCALED |
| Gates B to G: cards on one side, wrapped yellow wire on the other | photos of an SMS gate in an IBM 1401, ibm-1401.info, a sister machine | rows and columns ESTIMATE, wires drawn by a rule |
| Parts in the power supply gate, cable colours, how the gates turn | | ESTIMATE |
| Order and paths of the parts, apart from doors, lid and kick plate | | ESTIMATE |

## Placing of the set

The frames stand 1.4 m behind the console, so that their gates can come out between. The three tape units continue the row, as tape units stood in a row behind the
console at Lawrence Livermore and at Columbia University; next to these two frames it is an ESTIMATE.

## Views beside photos

| View | Photo |
|---|---|
| `ref_square` | P1 |
| `ref_room` | P2 |
| `ref_corner` | L, console seen from the corner |
