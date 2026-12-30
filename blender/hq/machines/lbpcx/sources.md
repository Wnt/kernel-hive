# Canon LBP-CX: sources

Built from pictures and drawings only looked at locally; none is in the repo or in a texture.

| Short | What |
|---|---|
| SM | Canon, LBP-CX Service Manual, RY8-8301-020, Rev. 2, July 1985 (Bitsavers, `pdf/canon/printer/LBP-CX/`) |
| PC | Canon, LBP-CX Parts Catalog, RY8-8101-060, Rev. 6, Nov. 1988 (same folder) |
| VI | Canon, LBP-CX Video Interface manual, Rev. 3, Feb. 1984 (documents of the PERQemu project, github.com/skeezicsb/PERQemu) |
| PQ | PERQemu User Guide, page 57, and `Docs/LaserCanon.txt` (same project) |
| CS | Canon's company story, PDF, `global.canon/ja/corporate/history/pdf/story-history-ja.pdf`: press photo of the sister model LBP-8 |

## Why this printer beside a PERQ
PQ: the first PERQ laser printer was the Canon LBP-10 (240 dpi); the software was later extended to the 300 dpi LBP-CX over the same 37-way video interface.
PQ has hints of a rebadged CX printer from the maker of the PERQ, but no picture. **No picture, no PERQ badge.** US Letter only (PQ).
The LBP-8 has keys and a slot for font cartridges on its panel; the LBP-CX has a plain strip with symbols. The latter is modelled.

## Outside
| Item | Modelled | Source | Kind |
|---|---|---|---|
| Case | 475 x 415 x 290 mm | SM page 1-2 | MEASURED |
| Heights, depths, slopes | see `layout.py` | SM figure 1-6 (section), scaled by the size above | SCALED |
| Places across | cameras of SM figures 1-3, 1-4, 4-1 and CS solved together | same | SCALED, 5 mm |
| Left side: test button, grille, dial, screws, recess, cord | | SM figures 4-5 and 1-4 | SCALED |
| Slots right, louvres in the step | 4 x 12 and 4 groups | SM figures 1-3, 4-1 | SCALED, number of slots ESTIMATE |
| Rear slats | pitch 5 mm | SM figure 1-4 | SCALED, pitch ESTIMATE |
| Print tray | slope 13 degrees, 219 mm | four photos agree; figure 1-6 draws it steeper; the photos were followed | SCALED |
| Plate at the right of the lamps | blank | SM figure 1-3 | SCALED |
| Interface socket and the cable's plug in it | 37-way, DC-37S on the printer, DC-37P on the cable | VI | shell MEASURED (standard), hood ESTIMATE |
| The cable's plug for the PERQ | 25-way, with pins; it meets the joint drawn in `perq/model.py` | PQ `Docs/LaserCanon.txt` ("Physical connection to the printer is through a 25-pin to 37-pin cable", with a table of the pins) | number of ways SEEN in the text, shell MEASURED (standard); that this end has pins, the hood and the gold are ESTIMATE |
| Cord | 115 V, three-pin plug | SM page 1-2 | plug's shape ESTIMATE |
| Colours | light warm grey, dark brown-black trays | all pictures are black and white | ESTIMATE |
| Under side, feet | | figure 1-6 shows the height | places ESTIMATE |

The front carries no name. The name "Canon LBP-CX" is on the laser caution label at the right edge of the lower body (SM page A-23).
Canon's logo is traced from the cover of PC. Left out: serial number, rating plate.

## Paper
Face up in the print tray, upper edge ahead (SM figure 1-6 and its paper path). u = 0 is at +X and the page's top edge at the front.
The rear 35 mm of the sheet lie under the front panel. The slight bend beyond the tray's end is an ESTIMATE.

## Lamps (SM page 1-6 and figure 1-7)
| Lamp | Meaning | Colour |
|---|---|---|
| `ready` | steady: ready; flashing: warming up or test print | green |
| `paper` | cassette empty or missing | yellow |
| `jam` | paper jam | yellow |
| `service_a` | fault of the scanner motor or the laser beam | yellow |
| `service_b` | fault of the laser chip or of the fixing roller's heat | yellow |

Order, symbols and places: figure 1-7. Colour of an unlit lens: ESTIMATE.

## Parts that open
| Part | Motion | Source |
|---|---|---|
| `door_cartridge` | right door, hinged below, 84 degrees | SM chapter 4, cartridge; angle ESTIMATE |
| `tray_paper` | cassette forward, 240 mm along its slope of 3.2 degrees | figure 1-6; travel ESTIMATE |

The real first move is to swing the whole upper body up. The lamps and the right door sit on it, and a part of the closed model cannot carry others,
so this move is in the opened model only.

## Inside
| View | Picture |
|---|---|
| `ref_edesta` | SM figure 1-3 |
| `ref_takaa` | SM figure 1-4 |
| `ref_oikea` | SM figure 4-1 |
| `ref_lbp8` | CS, sister model |

| Part | Source | Kind |
|---|---|---|
| Rollers, cartridge, fixing unit, corona, pickup, laser box in depth and height | SM figure 1-6 | SCALED, 3 mm |
| Places across, fixing cover and its slots, laser box | SM pages A-23, A-24 | SCALED, 10 mm |
| Six-faced mirror, 300 lines to the inch | SM chapter 2 | count MEASURED, size SCALED |
| Lenses, long mirror | SM figure 1-6 | place SCALED, size ESTIMATE |
| Gears, high voltage unit, transformer, power supply | PC plates, SM page A-24 | place SCALED, form ESTIMATE |
| Boards: chips, tracks, connectors | | ESTIMATE |
| Labels: Canon LBP-CX, laser warning, heat warning | SM pages A-23, A-24, word for word | place and size SCALED, ground colour ESTIMATE; the high voltage labels are left out |
| Lift of the upper body, 32 degrees; hinge at y 165, z 146 | SM figure 1-6 | ESTIMATE |

Order of the steps: SM chapter 4. Changed: the units of the lower body come out before the upper body is lowered again.

## Checked again on 26 December 2026

| Detail | Now | Source | Status |
|---|---|---|---|
| Rear panel | the slats are shallow grooves in the panel's own colour, not dark openings | SM figures 1-4, 4-2 and 4-3 | SEEN, depth ESTIMATE |
| Four screws of the rear panel | two in the upper strip, two below | SM figure 4-2 | number SEEN, places to about 15 mm |
| Two screws of the top cover on the left side | near its front and rear ends | SM figures 1-4 and 4-3 | SCALED to about 10 mm |
