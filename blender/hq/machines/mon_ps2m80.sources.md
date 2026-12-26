# Display of the PS/2 Model 80: sources

A unit of its own, with its lead, so that another display can take its place. For 1024 x 768 that would be the IBM 8514: see `ps2m80.sources.md`, "Display, keyboard and mouse".

| Item | What is modelled | Source | Kind |
|---|---|---|---|
| Display | IBM 8513, 12-inch colour, built by `valuepoint_8513` | `valuepoint.sources.md`; the 8513 is on the list of supported displays in IBM's brochures of 1987 | as there |
| Glass | dark, node `screen`, the picture lies on the curved glass itself | as in the ValuePoint set | as there |
| Lead | from the back of the display over the rear edge of the table to the bottom socket of the tower | maintenance manual, page 207, number 10; place from `ps2m80_rear.py` | socket SCALED; route ESTIMATE |
| Place on the table | 10 mm right of the middle, near the rear edge | our choice | ESTIMATE |
| Mains cord | left out | - | - |

## Lamps and parts that open

`lamp_monitor`: the power lamp of the 8513 in the ValuePoint set, the same green. Nothing opens.
