# TRS-80 Model III: sources

Version modelled: the 48K computer with two disk drives, catalogue number 26-1066, for 120 V and 60 Hz, silver-grey case, captive mains cord.
Reference pictures are private comparison material (`muut/kuvat/trs80m3/`, list in `LAHTEET.md` there); nothing is copied from them, all
artwork is drawn. **adam** = 55 photographs of one opened machine, retrorepairsandrefurbs.com, 2024-12-23; **digibarn** = digibarn.com, TRS-80 Model III;
**commons**, **hcm**, **uwaterloo**, **gonk** = Wikimedia Commons, HomeComputerMuseum, University of Waterloo, keyboard repair page at gonk23.github.io. **SM** = Radio
Shack Service Manual 26-1061/1062/1063 (archive.org, RadioShackTRS80ModelIIIServiceManual); **Sams** = Sams Computerfacts for the Model III, 1985 (archive.org).

"SCALED" sizes are measured in photographs. For the outside, nine photographs were solved together (camera and case at once); the remaining error is
1 to 2.5 pixels, a few millimetres at most.

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Height, width, depth | 318 x 479 x 520 mm | published 12.5 x 18.875 x 20.5 in | MEASURED |
| Shape of the case | face leans 10.2 degrees, keyboard deck 8.3, top falls 10.9 to the rear | the nine photographs | SCALED |
| Seam, pan, feet | upper shell stands on the pan at 32.4 mm, four round rubber feet | the same, adam (underside) | SCALED |
| Vents | slots in the top and rear edge, all slots of the underside counted | hcm-top, adam | SCALED; depth of the hollows ESTIMATE |
| Picture tube | 12 in, face curved with a 500 mm radius, picture 202 x 156 mm lying on the glass | digibarn, commons; SM | SCALED; radius ESTIMATE |
| Picture shown | 64 x 16 characters in 512 x 192 dots, drawn at 1024 x 768; start of TRSDOS 1.3 | own drawing with an own 5 x 7 character set | ESTIMATE: a plausible first picture |
| Keyboard | 65 keys, pitch 19.05 mm, black caps, light ENTER keys, numeric pad | hcm-top, gonk, adam | SCALED; height of the caps ESTIMATE |
| Reset button | orange, in a sunk seat right of the numeric pad | commons, hcm-top | SCALED |
| Plate beside it | light plate with the memory size | hcm-top, commons | SCALED |
| Power switch | black rocker with a white dot, under the right edge near the front | adam (underside) | SCALED |
| Brightness and contrast | two thumbwheels under the left edge | adam (underside), SM | SCALED |
| Connectors | card edges for I/O bus, printer and external drives and the RS-232 socket look down at the rear; cassette socket and mains cord on the rear plate | adam, SM | SCALED |
| Edge contacts of the boards | tinned, light grey | adam-3081, adam-9875, adam-9950 | checked |
| Colours | silver case with a smooth coat, dark grey moulding round darker keys | adam-9946, hcm-top, digibarn-1135 | SCALED |
| Name plate and rating label | redrawn; serial number left blank | commons, adam | SCALED |
| Mains lead | captive, black, US plug; its path on the desk | adam | ESTIMATE: length and path |

## Lamps and doors

The machine stands with both drive doors shut and both lamps dark. The front, door and well of the drive come from the Kaypro II
(`kaypro_case.py`, `kaypro_live.py`), which has the same make of drive.

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Make of the drives | Tandon TM100-1 | front and logic board in adam-1106, adam-2442 | SCALED |
| `lamp_fd0`, `lamp_fd1` | red lens to the left below the slot; drive 0 is the lower one | adam-1106, commons | SCALED; colour when lit ESTIMATE |
| Other lamps | none: no photograph and no page of the manual shows one | commons, digibarn, SM | checked |
| `door_fd0`, `door_fd1` | door across the slot, swings out and up by 90 degrees and runs back into the drive | shut: adam-1106; open: after the Kaypro II | SCALED; the path ESTIMATE |

## Inside

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Order of opening | screws, case top with the tube, keyboard, boards, drives, supplies, bracket, tube | SM disassembly; the drives leave before the supplies and the last three steps are ours | ESTIMATE from step 6 on |
| Case screws | eight at the sides and front edge, two under the rear edge, one in the rear wall | adam, SM | SCALED |
| CPU board | 8709132-F, 336.6 x 226 mm, all chips in place, 24 memory chips, three ROMs, Z80 | adam-9875 | SCALED; traces simplified |
| Disk controller | FD1793B-02, WD1691, WD2143 | adam-3081 | SCALED; traces simplified |
| RS-232 board | 8709134-B | adam-3086 | SCALED; traces simplified |
| Logic board of the drives | 142 x 146 mm | adam-2442 | SCALED; its height over the drive ESTIMATE |
| Power supplies | two alike, Astec, 110 x 150 mm, one on the chassis, one on the drive bracket | adam-1106, adam-1109, adam-1118 | SCALED places of the parts; size of the board ESTIMATE |
| Video board | 1422446-31, 137 x 178 mm | SM page 76 | layout SCALED from the figure; size ESTIMATE |
| Picture tube inside | 215 mm deep, steel band with four ears, yoke, neck board | adam, SM | depth ESTIMATE |
| Chassis, shield, drive bracket | galvanised sheet, bent; the CPU board stands behind the chassis, the two small boards between them | adam-1106, SM drawings | SCALED widths; heights, slots of the shield and cross bars of the bracket ESTIMATE |
| Works of the drives | from the drive of the Kaypro II | `kaypro_drive.py` | ESTIMATE for this machine |
| Keyboard inside | plate and board, Alps 12KC018C | gonk-keyboard-back | SCALED; solder side ESTIMATE |
| Wires | harness, mains leads, drive ribbon, flat cables between the boards | adam-1106, adam-1109, adam-9875 | routes SCALED where seen, hidden stretches ESTIMATE; the small repair wires on the photographed CPU board are left out |
| Solder sides | drawn as plausible patterns | none | ESTIMATE |
