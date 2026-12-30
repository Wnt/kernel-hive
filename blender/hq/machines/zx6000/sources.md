# HP Workstation zx6000 with the HP L1825 display: what each detail is modelled from

Code: `model.py`, `case.py`, `front.py`, `rear.py`, `art.py`, `live.py`; the inside in `layout.py`, `board.py`, `units.py`, `inart.py`, `open.py`; the display in `mon_l1825/model.py`, `mon_l1825/art.py`.
TS = Thomas Schanz's photographs on Wikimedia Commons, category HP Workstation zx6000, CC BY-SA 3.0 (Workstation 35 to 38: CC BY-SA 4.0), by their numbers: Workstation 1 to 38, SystemBoard 35 to 43, CPU-Assembly 44, SCSI-DiskDrive 46 and 47, PowerSupply 50, PCI-AGP-Cage 52 and 53.
OM = HP's Operation and Maintenance Guide for the zx6000 and rx2600; QS = HP's quick specifications; BR = HP's brochure.
The photographs were looked at and measured; nothing of them is in this repo. SCALED: read off a photograph. ESTIMATE: no source found.

| Item | What is modelled | Source | Status |
|---|---|---|---|
| Tower | 495 high, 297 wide over the feet, 673 deep | QS, BR | MEASURED by HP |
| Silver sides with their feet | bent section, notches in the top edge, seven slots a side, pressed mark | HP's straight-on front picture; TS 35 to 38 | SCALED |
| HP mark | the shared outline of the dc5800 | see `dc5800/sources.md` | drawing |
| Itanium 2 sticker | place, size | TS 35 | SCALED |
| Top cover, front cap, badge | arch, seam, badge on the round | TS 35 to 38 | SCALED |
| Front panel | five fins, strip with drive, power key and lamps, name plate, information card, legends | TS 18 to 21, 35 | SCALED, depths ESTIMATE |
| Three disk carriers | ejector, ring, scoop, two lamps, honeycomb, labels 73 GB 15K, 73 GB 15K, 146 GB 10K | TS 35, 46, 47 | SCALED |
| Faces of the power supplies | black perforated sheet, silver lever | TS 21, 50 | SCALED |
| Rear wall | every hole, socket, legend, screw | TS 30, straight on, the same chassis lying | SCALED |
| Yellow cap in the upper mains inlet | | TS 30, 36 | photo |
| Card cage at the rear | two DVI sockets, socket for stereo glasses, two blank covers | TS 30, 52 | SCALED |
| Frames inside the feet, channel under the rear | outline seen from the front and the rear | TS 35, 36 | outline SCALED, places along the depth ESTIMATE |
| Keyboard, mouse | HP KU-0316 and HP's optical scroll mouse, shared with the dc5800 | `dc5800/sources.md` | HP parts of a later year; QS lists a keyboard and mouse of its own, of which no usable photo was found |
| Display | HP L1825, 18.1 inches | BR names it first among the displays | document |
| Cords | keyboard and mouse in the two USB sockets, DVI from the first head, mains in the lower inlet | places free to choose | routes ESTIMATE |

Left out: serial numbers, bar codes with content, the owner's stickers, the keys that hang at the rear.

## Display, `mon_l1825`

| Item | Modelled | Source | Status |
|---|---|---|---|
| Picture | 359.0 x 287.2 mm, 1280 x 1024 | data of the 18.1-inch panel | document |
| Head 396 x 337, bezel, badge, keys, name | | a dealer's straight-on front photo | SCALED |
| Back, vents, column, foot, sockets | | the same dealer's rear, side and underside photos | SCALED; depth of the socket recess ESTIMATE |
| Height on the column | lower edge 90 mm over the desk | side photo gives about 92; the column slides | SCALED |
| Rating plates | bright plates without print | rear photo, not legible | left empty |

The dealer's own stickers are left out. Known fault: two notches at the rear of the column's foot are not modelled.

## Lamps and parts that open

| Lamp or part | Place | Meaning and lit colour | Status |
|---|---|---|---|
| `lamp_power` | above the power key | OM, front panel: green when the power is on | photo + document |
| `lamp_system_power` | first lamp of the row | OM: green when the system runs, orange for a warning, red for a fault | photo + document |
| `lamp_net` | marked LAN | OM: blinks with traffic, off when the system is off | place and meaning: photo + document; colour ESTIMATE |
| `lamp_diag_1` to `_4` | marked 1 to 4 | OM, chapter 4: diagnostic lamps, dark in normal use here | place: photo + document; colours ESTIMATE |
| `lamp_hd_<n>`, `lamp_disk_<n>_fault` | two lenses over each carrier | activity and fault | place: photo; meaning and colours ESTIMATE |
| `lamp_link` | beside the 10/100 socket | | place: photo; colour ESTIMATE |
| `lamp_cd`, `tray_cd` | on the drive, which stands on edge | the drawer slides 130 mm | photo; travel and colour ESTIMATE |
| `lamp_monitor` | in the power key of the display | | ESTIMATE |

## Inside

| Item | Modelled | Source | Status |
|---|---|---|---|
| Order of taking apart | left side swings out and lifts off, metal side cover slides back, front panel swings out and lifts off, card cage lifts out, its cover slides away from the rear; the two power connectors are set aside before the system board slides to the front | OM, chapter 2 | document; length of the moves chosen for the table |
| Frames inside the left foot leave with the side | | not seen apart in any photograph | ESTIMATE |
| Floor of the board's room | open where the card cage plugs in and where the board slides past | TS 33 shows its edge only | size of the opening ESTIMATE |
| Top cover as a part of its own | | TS 35 shows the seam | that it comes off alone is an ESTIMATE |
| System board A7231-66510 | outline, twelve memory slots, connectors, chips, coils, capacitors, coolers, labels | TS SystemBoard 36, taken straight above; 4.27 pixels a mm, fitted to the rear sockets | places SCALED, heights ESTIMATE after TS 38 to 43 |
| Smallest parts, tracks, the board's rear | drawn by lot | not legible | ESTIMATE |
| Sockets under the processors | black field of contacts, eight bushes | hidden in every photograph | ESTIMATE |
| Two Itanium 2 modules | copper cooler of slanted blades, Panaflo fan, nickel base, four spring screws, power pod with its leads | TS CPU-Assembly 44, SystemBoard 36 | SCALED, heights ESTIMATE |
| Memory | eight modules in the outer slots of each group | TS SystemBoard 36 | places as in the photo; labels shortened |
| Card cage, riser, label | three PCI slots, AGP slot, label's wording and drawings | TS 31, 33, PCI-AGP-Cage 52 and 53 | wording read, drawings simplified; tracks ESTIMATE |
| Graphics card | red card with a black cooler and a small bright-covered board | TS PCI-AGP-Cage 53 | layout by eye; the maker's oval on the fan is not legible and left without words |
| DVD drive, lamp board A7231-66550 | labels, places | TS 33, 34 | SCALED, thickness ESTIMATE |
| Fans 1A, 1B, 2, 3 | ducts, lavender frames, plugs | TS 31 to 34 | SCALED, thickness ESTIMATE |
| Air cover | lavender hood, pale ramp to the rear, label | TS 32 | headings read, small print drawn as strokes |
| Disks | carrier with springs, label | TS SCSI-DiskDrive 46, 47 | label simplified, no maker's name or number |
| Disk backplane | two sides | TS 33 shows its edge | ESTIMATE |
| Power supplies DPS-650AB | step at the rear, plug, holes, springs | TS PowerSupply 50 | SCALED; the photographed machine has one, the second bay is filled here because the front shows two faces |
| Cables | drive cable, power leads, power connectors with their leads | TS 33, 34 | colours and courses by eye, far ends ESTIMATE |

The museum's station emulates one processor and one disk; the model shows the photographed machine with two processors and three disks.

## Views that match a photo

| View | Photo it is set beside |
|---|---|
| `ref_edesta` | TS 35 |
| `ref_takaa` | TS 36 |
| `vino` | TS 37 |
| open, step 2, from the open side | TS 34 and 32 |
