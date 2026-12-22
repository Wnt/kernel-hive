# Atari 800XL, 1050 disk drive and Fidelity 14 inch television: sources

MEASURED: a published figure. SCALED: from photos through a numeric camera fit (computer: five photos solved together and
held by the 19.05 mm key pitch, about 2 %; drive: held by the maker's outer size, about 3 %). ESTIMATE: no source gives it.
Photo numbers are listing/picture. They were compared locally only; none is in the repository.

## Computer

| Item | Modelled | Source | Basis |
|---|---|---|---|
| Outer size | 380.4 x 212 x 57 mm, 63 mm on its feet without keys | 366129839839/01, /09, /12, /14, /17. No maker's figure found; hobby pages say 375-380 x 215-220: worldofspectrum.org/files/large/2b88caa6dfc70f1, computersmuseum.com/?p=4183 | SCALED; depth is 1 to 4 % under the hobby figures |
| Section, slopes, chamfers, parting line | `atari800xl_case.py` | 366129839839/09, /12, /17, /14 | SCALED |
| Wall thickness | 2.5 mm | none; no photo of the inside | ESTIMATE |
| How the case opens | six screws underneath, top lifts, keyboard lifts out | screws: 366129839839/18 | screws SCALED; keyboard as a loose part ESTIMATE |
| Vents along the rear edge | 46 at 7.57 mm, first and last blind | 366129839839/14, /15, /16 | counted; SCALED |
| Vents along the side edges | 9 a side at 7.42 mm, last blind | 366129839839/01, /12, /17 | counted; SCALED |
| Vents underneath | two fields of ten; rows along the edges of the raised floor | 366129839839/18 | SCALED |
| Badge ATARI 800XL | 49.6 x 9 mm silver plate, drawn letters | 366129839839/01, /09 | SCALED |
| Cartridge slot | 76.4 x 24.7 mm, two sprung metal flaps | 366129839839/01, /14 | SCALED; depth ESTIMATE |
| Keys (62) and legends | pitch 19.05 mm, drawn legends | 366129839839/01, /09 | SCALED. That unit carries a second SHIFT where TAB belongs; TAB is from 267728295241 and 257892473040/04 |
| Function keys and dark strip | five metal keys, fixed end pieces, RESET OPTION SELECT START HELP, red light, POWER | 366129839839/01, /09 | SCALED |
| Controller ports | two 9-pin male, panel "1 CONTROLLERS 2" | 366129839839/12, /13 | SCALED |
| PERIPHERAL | 13 pins, 7 below and 6 above | 366129839839/14, /15 | SCALED |
| PARALLEL BUS | 50-way edge connector behind a loose cover | 366129839839/14 (cover), /15 (open) | SCALED; inside of the cover ESTIMATE |
| MONITOR | 5-pin DIN | 366129839839/15, /16 | SCALED |
| TV | phono socket | 366129839839/16 | SCALED |
| POWER IN (DC) | 7-pin DIN | 366129839839/16 | SCALED |
| Power switch | rocker, POWER ON / OFF | 366129839839/14, /16 | SCALED |
| Underside label | text as on the photo, serial number left blank | 366129839839/21; 267728295241/07 | SCALED |
| Colours | cream, charcoal brown | 366129839839 and 267728295241 (neutral light), 257892473040/04; computerhistory.org picture (open-sources-2026-12-22/atari800xl/ch-3959-77836.jpg) | by eye |

## Atari 1050

| Item | Modelled | Source | Basis |
|---|---|---|---|
| Outer size | 188.0 x 304.8 x 88.9 mm | Atari 1050 owner's manual, appendix M, p. 141 (open-sources-2026-12-22/atari800xl/mitat-1050-1.jpg) | MEASURED |
| Front: frame, slot, lever, finger notches, two lights | `atari1050.py` | 257892473040/02, /04; open-sources-2026-12-22/atari800xl/ch-11991-87100.jpg | SCALED |
| Metal strip ATARI 1050 | folded over the front edge | 257892473040/04; ch-11991-87100.jpg | SCALED. PENDING: request 146 (undamaged front) |
| Power switch, OFF POWER ON | slide in a window, tab under the frame | 257892473040/02 | SCALED; inside of the window ESTIMATE |
| Rear vents | 21 | 257892473040/09 (oblique); number also in the manual drawing piirros-1050-takaa-kaapelit.jpg | SCALED. PENDING: request 145 (square-on) |
| Side vents | 34 a side | 257892473040/04 (oblique) | SCALED, number ESTIMATE. PENDING: request 146 |
| Drive select, two I/O CONNECTORS | switch window set as drive 1, 13-pin sockets | 257892473040/09; owner's manual p. 2 and 4 (piirros-1050-takaa-kaapelit.jpg, piirros-1050-takaa-driveselect.jpg) | SCALED. PENDING: request 145 |
| POWER IN | barrel socket at the far end | owner's manual p. 2 (drawing); its plug in 257892473040/09 | place SCALED, size ESTIMATE. PENDING: request 145 |
| Feet, underside | four round feet, plain floor | none | ESTIMATE. PENDING: request 146 |

## Leads

| Item | Modelled | Source | Basis |
|---|---|---|---|
| Peripheral lead | two flat-sided 13-pin plugs with one screw | 257892473040/09, /12 | SCALED; run ESTIMATE |
| Aerial lead | phono plug to coaxial plug | phono end 257892473040/13; the aerial end is the plug of tv_fidelity14.py | run ESTIMATE |
| Power leads | DIN plug and barrel plug, run off the rear of the desk | DIN: 366129839839/01 (lead at the socket) | plugs ESTIMATE |

Left out: the two power supplies (only US 120 V units were photographed), the US switch box, the 1010 recorder.
CX40 joystick: left out, no openly licensed photo good enough. PENDING: request 144.

## Television

`tv_fidelity14.py`; its sources are listed in spectrum.sources.md.
