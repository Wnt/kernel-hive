# HP Integrity rx2660: sources

MEASURED = stated by the maker or a standard. SCALED = read off a photo squared up over a millimetre grid.
ESTIMATE = judged by eye, or from the sister server; kept plain. Pictures are named as in the private reference folder `rx2660/`.

## The unit

A dealer's AH235A server with two 9140M processors is the model: `kotelo-flagship-1` (front and top), `kotelo-flagship-s2` (right ear and drive bays), `tarra-orig` (cover label), `taka-orig` (rear).
It is the rack chassis, lying flat. HP also sold an office version with a pedestal and side covers; no photo or drawing of it was found, so it is not modelled.

Differences from that unit, on purpose: all lamps are dark; the address sticker at the rear carries zeros and bars that code nothing; stickers of the dealer and the regulatory labels on the side are left out.
Two 72 GB disks (AD141A) stand in bays 1 and 2, where the photographed unit has blanks throughout.

## Server

| Item | What | Source | Status |
|---|---|---|---|
| Body | 85.9 x 445.4 x 660.7 mm | HP ProLiant DL380 G5 user guide 403166-003; the rx2660 has the same case outline in the photos | MEASURED for the sister server |
| Width over the ears | 482.6 mm | EIA-310 rack | MEASURED |
| Front: grille, eight slats, drive, sockets, buttons, bays | positions about ± 1 mm | `kotelo-flagship-1`, corners set by the DL380 G5 drawings | SCALED |
| Diagnostic panel | frames, POWER SUPPLY, DIMMS, PROC, fans, riser with three slots | same | SCALED; two framed legends unreadable: plain marks |
| Order of the four health signs | pulse, case, case with cord, network | signs hardly resolved in the photo; meanings as on the DL380 G5 | ESTIMATE |
| Blanks | open frame, tab, bowed bar, air holes | `kotelo-flagship-s2` | SCALED |
| Disk carrier | label, bowed lever, maroon catch, two lamp windows | `sisus-levy-ad141a` | SCALED, windows' place ESTIMATE |
| Ears | rounded head, name plate, finger pocket, lever | `kotelo-flagship-s2` | SCALED, depth 34 mm ESTIMATE |
| Itanium sticker | pale oval over a dark foot | `kotelo-flagship-1` | place SCALED, small letters by eye |
| Cover label "Component Locator" | all cards and headings redrawn | `tarra-orig` | SCALED; small drawings simplified |
| Cover latch, air field, front strip | | `kotelo-flagship-1` | SCALED, depth ESTIMATE |
| Side air slots, rail studs, underside | | none | ESTIMATE, plain |
| Rear: all openings, legends, sockets | positions about ± 1 mm | `taka-orig` | SCALED |
| Depth of the I/O recess | 23 mm | parallax in the same photo | ESTIMATE |
| Sockets | VGA, DE-9, RJ-45, USB A, C14 | DIN 41652, ISO 8877, USB, IEC 60320 | MEASURED |
| Supply AD254A | punched face, handle, spring catch, inlet | `taka-orig`, `sisus-psu` | SCALED; the white cord clip of the photo is left out |

## Desk set

Monitor HP L1950g, keyboard HP KU-0316 and the mouse's body come from the dc5800 set, see `dc5800/sources.md`. The USB two-button scroll mouse is DC172B, same body as the PS/2 one; `hiiri-hp-paalta-01` shows it with a USB plug.
The set is a period HP choice, not one named by HP for this server. The picture on the screen is the museum station's own capture, 1280 x 1024.

## Lamps and parts that open

Code: `live.py`.

| Lamp | Place | Meaning | Basis |
|---|---|---|---|
| `lamp_power` | ring round the power button | green on, amber standby | DL380 G5 guide |
| `lamp_health_power`, `lamp_internal_power`, `lamp_external_power` | first three windows beside the UID button | system, internal and external health: green well, amber degraded, red critical | DL380 G5 guide; order ESTIMATE |
| `lamp_net` | fourth window | network link | DL380 G5 guide |
| `lamp_uid`, `lamp_uid_rear` | UID buttons, front and rear | unit being identified, blue | DL380 G5 guide |
| `lamp_hd_0`, `_1`, `lamp_disk_0_fault`, `_1_fault` | foot of each disk carrier | activity green, fault amber | DL380 G5 guide; which is which ESTIMATE |
| `lamp_mp_link`, `_active`, `_power`, `_beat` | four windows beside MP LAN | management processor | place SCALED; meanings ESTIMATE |
| `lamp_cd` | window in the DVD drive's front | drive at work | colour ESTIMATE |
| `lamp_monitor`, `lamp_num`, `lamp_caps`, `lamp_scroll` | monitor, keyboard | as in the dc5800 set | see there |

The small amber windows inside the diagnostic panel mark a failed part; they stay dark and are printed.

| Part | How it opens | Source |
|---|---|---|
| `tray_cd` | the front of the slim DVD drive comes out 130 mm with its tray | front SCALED; inside, length and time ESTIMATE after slim drives of its kind |

The disks stay in: pulling one is a technician's work.

## Inside

Code: `open.py`, `layout.py` (all places), `board.py`, `units.py`, `inart.py`. Every photo shows a loose part; none shows the open server with its parts in place.
HP's cover label ("Component Locator", `tarra-orig`) gives the arrangement and the order of the steps. Two processors, two disks and one supply follow the photographed AH235A.

| Item | Modelled | Source | Status |
|---|---|---|---|
| System board AB419 | outline, slots, sockets, chips, capacitors, small power boards | `sisus-emolevy-1`, `emo-orig`, `sisus-emolevy-3`; solved from the vanishing point and the rear sockets | places SCALED, about ± 3 mm; heights ESTIMATE |
| Smallest parts, tracks, solder side | drawn by lot | not legible | ESTIMATE |
| Rear connector strip | the closed model's own strip, goes with the board | board photos | right end and top SCALED; its copper contact springs are left out |
| Processor cage | plate with two windows, words PROCESSOR 1 and 0, side walls, latch rod | board photos | SCALED; lifts off here as one part, really a hinged plate, ESTIMATE |
| Processor module AH237A | nickel shroud with notches and two windows, copper fins, green board, power converter with sink, coloured leads | `sisus-cpu-ah237a`, `-ah236a` | shape SCALED; length, height, underside and which end points forward ESTIMATE |
| Memory | DDR2 modules with HP label in four of eight slots | `sisus-muisti` | module MEASURED (133.35 x 30 mm); which slots are filled ESTIMATE |
| Air baffle | plain hood over the processors | outline on the cover label only | ESTIMATE |
| Fans | eight in front, four at the I/O side, in two rows | cover label; fan boards | number and places SCALED; housing, wheel and maroon grip ESTIMATE after the DL380 G5 |
| Fan boards AB419-67020 and -60004 | pale fields, one socket for each fan, connectors, display socket | `sisus-ab419-67020`, `sisus-tuuletinlevy` | outline SCALED, height in the case ESTIMATE |
| Fan board supports, board studs | plain angles and studs | keyholes of the board | ESTIMATE |
| Disks | 2.5 inch SAS on the carrier of the closed model | `sisus-levy-ad141a` | SCALED; label simplified, underside ESTIMATE |
| Bodies of the blanks, disk cage | plain | none | ESTIMATE |
| Disk backplane AB419-69003 | eight sockets, air openings (printed, not cut), copper-ringed holes | `sisus-ab419-69003` | front SCALED, rear ESTIMATE |
| DVD drive | slim drive with labels | `sisus-dvd` | SCALED |
| Power supply AD254A | zinc case, labels, contact edge | `sisus-psu` | outside SCALED, contact edge ESTIMATE |
| Power supply bay with its upright board | plain | only its socket on the system board is seen | ESTIMATE |
| I/O assembly AD247A | board with three PCI-X slots, three heat sinks in yellow frames, blue card holders and knobs, black side sheet | `sisus-riser-ad247a`, `sisus-ab419-60002` | SCALED; label on the sheet repeats the table of the cover label |
| Disk cables AB419-67013 | two round black cables with wide plugs, white tag | `sisus-sas-kaapeli` | plugs SCALED, path ESTIMATE |
| Disk power cable | white plugs, coloured leads | sockets on both boards | ESTIMATE |
| Core disk controller card | left out, its slot is empty | `sisus-ab419-60003` | the closed model has the slot closed by a cover |
