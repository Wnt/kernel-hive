# Power Macintosh 9500/132 desk set: sources

The first table is the closed machine; "Inside" is the opened one. Photos are for looking and measuring; none is in the repo or in a texture.
SS = Apple Service Source, Power Macintosh 9500 Series. F, B, S = `PowerMac_9500_132_front`, `_back`, `_side.jpg`, a real 9500/132 in a studio
(Thomas Kaiser, Wikimedia Commons, CC BY-SA 3.0). MC = `mc-9500-01.jpg`, rear of another 9500 (Mac Cases). V-n = frame at second n of a video about the 9500.
The cameras of eight pictures were solved from the case's own corners and seams (least squares); the residual is in the table of views.
What comes from the Quadra 800 (flanks, louvres, top, base, funnels of the slots) is imported and graded in `quadra800/sources.md`.

| item | modelled | source | grade |
|---|---|---|---|
| Case | 430 H x 196 W x 400 D mm | SS specifications | MEASURED |
| Cover | the Quadra 800's sheet, 70 mm taller above z = 200 | SS; F, S | MEASURED height, SCALED seams |
| Bulges over the feet | round back 51 wide between hollow roundings, 68 with them, 148 high, standing out 8, top half a ball | outline and fall of the light in S; depth from their silhouette in F | SCALED |
| Louvres | 9 rows x 27 on each side | S, counted | SCALED |
| Top dish and holes | the Quadra 800's | Commons `Power_Macintosh_9500_150.jpg` shows the same field | places SCALED, dish depth ESTIMATE |
| Bezels | four, seams at 379.7, 328.7 and 277.3 high, bowed 6 mm | F, V-550-13, V-1230 | SCALED |
| CD slot and tray, `tray_cd` | slot 135 wide, thumb hollow, paper-clip hole, oval button, eject mark; opens 126 mm | F, V-428-09, V-935-05 | front SCALED; travel and inner part of the tray ESTIMATE (tray shape shared with another 1995 drive of the museum) |
| Diskette slot | 93 wide inside, open, no flap, thumb hollow, clip hole | F, V-428-09 | SCALED |
| PowerPC mark, badge | dark word in relief lettering; inlaid apple, sunk plate with a bowed lower edge, "Power Macintosh" and "9500/132" | F for the wording, V-1230-05 to -07 for the outlines, traced | SCALED |
| Power lamp and button | hole 3.2 mm at 66.6 high, ring 11.4 mm at 43.3 high | F, V-1800-31 | SCALED; green when lit seen in video, exact shade ESTIMATE |
| Order of the ports | SCSI, AAUI, 10BASE-T, modem, printer, blank video opening, ADB, sound out, sound in | SS; B | proved |
| Places of the ports | table PORTS in `rear.py`, mm from the left and from the top | B, MC, V-1534-05 | SCALED, about 1.5 mm |
| Pins and contacts | by the connector standards | - | ESTIMATE |
| Signs beside the ports | sunk in the plastic; speaker upright, microphone head down, desktop bus as a fork between two hooks, two links of a chain by the lock slot | B, V-935-02 | places SCALED, strokes simplified |
| Mains inlet, outlet, "100-240V ~ 3A" | side by side under the label | B, MC | SCALED |
| Grille | bars and ribs in the plastic, dark inside | B, MC, counted | SCALED; what is seen behind it ESTIMATE |
| Six PCI slots, bars with a groove | five covers and one card | B, MC | SCALED |
| Video card | bracket in the second slot with a DA-15 | MC, V-1015-02 | place SCALED; one socket only, simplified |
| Thumbscrews | six, captive | SS, B, S | SCALED |
| Lock block, two lock slots, empty label recess | the serial number label of the original is left out on purpose | B | SCALED |
| Rating label | 116 x 46 mm; wording as far as B can be read | B | SCALED; model number, FCC number, current and part number cannot be read for sure: grey bars; approval marks simplified |
| Colour of the plastic | front and rear warm light grey, cover greyer | F, B, S show the difference, but yellowed; level from V-1230 and the press picture V-0 | ESTIMATE |
| Keyboard, mouse, ADB leads | `shared/apple_ext2_input.py` | see `quadra800/sources.md` | as there |
| Routes of the leads, places on the desk | - | - | ESTIMATE |

## Lamps and moving parts

| part | meaning | grade |
|---|---|---|
| `lamp_power` | green while the computer is on | seen lit in video |
| `lamp_num`, `lamp_caps`, `lamp_scroll` | the three locks of the keyboard, green | as in `shared/apple_ext2_input.py` |
| `tray_cd` | comes out 126 mm; `button_cd` opens and shuts it | time and travel ESTIMATE |
| `button_power` | power button under the lamp | SCALED |

Neither drive has a lamp: the small holes are for a paper clip. The diskette drive takes the disk in and gives it out by itself.

## Views against photos

| view | photo | residual |
|---|---|---|
| `ref_front` | `commons/kone/PowerMac_9500_132_front.jpg` | 1.4 px of 784 |
| `ref_back` | `commons/kone/PowerMac_9500_132_back.jpg` (focal length held) | 3.0 px of 750 |
| `ref_side` | `commons/kone/PowerMac_9500_132_side.jpg` (focal length held) | 3.1 px of 738 |
| `ref_550` | `video/scribe-550-13.jpg` | 3.1 px of 1280 |
| `ref_1230` | `video/scribe-1230-12.jpg` | 3.3 px of 1280 |
| `ref_1256` | `video/scribe-1256-05.jpg` | 3.8 px of 1280 |
| `ref_1534` | `video/scribe-1534-05.jpg` | 3.1 px of 1280 |
| `ref_mc01` | `mc-9500-01.jpg` | 2.0 px of 512 |

The display stands in the way in `ref_side`: leave `with` empty for that view.

## Inside

M3, M5, M8, M15 = `mc-9500-03`, `-05`, `-08`, `-15.jpg`, an opened 9500 (Mac Cases). V-n = frame at second n of the video about the 9500. L = `levy-3` to `-7.jpg`,
a later board of the same family (820-0865-A, 1996, really a 9600's), used only for the look of connectors and pins. SS as above, with its "Take Apart" and exploded view.
M3 and M8 were solved as cameras from the closed model's corners (3.7 px of 512). `layout.py` holds the places on the board in millimetres.

| item | modelled | source | grade |
|---|---|---|---|
| Logic board | 820-0563-02 of 1994, olive green, 324 x 350 mm; all chips, sockets and connectors in their places | V-880-01, squared up against the rear ports and the PCI pitch | SCALED, about 1.5 mm; heights ESTIMATE; tracks and most small parts invented |
| Print on the board | board number, Apple, slot names A1 to B6 | V-880-03, -06, L | read; markings that cannot be read are grey bars |
| Solder side | pins under the connectors, a few chips and small parts | M8 | rows SCALED, the rest ESTIMATE |
| Six PCI slots, processor slot, ROM socket | cream, brown and white; the ROM socket is empty because the ROM is soldered to the board | V-880, SS | SCALED |
| Memory | twelve 168-pin modules, chips on both sides, all slots filled: 1536 MB with 128 MB modules. The /132 was sold with 16 MB or more | SS for the number and the most; V-880-03 for the look | size of a module MEASURED (standard), chips SCALED by eye |
| Cache | 512 KB, soldered: the chips between the processor slot and the lower front corner | SS | places SCALED |
| Battery | half-size AA cell, white with a pink band, in an open black holder | V-880-01 | SCALED; print is bars |
| Processor card | 604 at 132 MHz, 184 x 96 mm; aluminium sink in two halves with about 28 fins | M3, M5, V about 860 s; speed from SS | SCALED; what is under the sink ESTIMATE |
| Video card | Apple's accelerated graphics card by ATI, 178 x 98 mm, four memory chips (2 MB) and four empty places | V-1015-02, squared up | SCALED; year on the ROM label not certain, left as a bar. SS: this card came with other 9500s, the /132 was sold without one; it stands here because the closed machine shows it |
| Logic board carrier | plastic frame with nine windows, hooks and two finger tabs | M8 | SCALED, about 2 mm |
| Chassis | one light grey plastic frame: drive cage, partition with fan guard, shelf of the supply, card guides | M3, M8, M15, M5 | SCALED, 2 to 5 mm; the front of the cage stands at 18 mm, perhaps some 10 mm too far back, because the lining of the closed cover needs the room: ESTIMATE |
| Colour of the chassis | light grey all over | M3 to M15, SS; the machine in the video has a black upper part, another variant | SCALED by eye |
| Lining of the base, shield in the rear panel | bare sheet metal | M3, V-1262 | extent ESTIMATE |
| Power supply | 127 x 152 x 162 mm, two labels as grey bars, 22-way and 10-way plugs | M3; plugs and voltages from SS | outside SCALED; back wall and inside taken over from the museum's Quadra 800 supply: ESTIMATE |
| Case fan | 87 mm square, three curved arms, hinged on two stays of the base | M3, M5 | SCALED; stays ESTIMATE |
| Loudspeaker and housing | housing over the supply, 78 mm loudspeaker | M8, M15, SS | housing SCALED; loudspeaker from the Quadra 800 |
| CD-ROM drive | AppleCD 600i, 146 x 206 x 42 mm, laser label and paper label on the lid | M8, M15; type from SS | SCALED; rear connectors and underside ESTIMATE |
| Diskette drive, hard disk and their carriers | the museum's Quadra 800 parts, whose carriers look alike in M15 | M15; SS for the 2 GB disk in the lowest bay | place SCALED; make of the disk not known, underside ESTIMATE |
| Cables | SCSI with 50 wires, diskette with 20, sound, supply, fan, lamp | ends from the connectors; M3, M8 for the look | routes ESTIMATE |
| Actuator of the power button | plastic piece between button and switch | M8, SS drawing | form ESTIMATE |
| Dark sheets behind louvres, holes and slots | not in the real machine; they keep the closed and the open file alike | - | stand-in |

Order of the steps: SS. Its chapters name the fan last, but the chapters on the processor card and on the PCI cards ask for the fan to be out first, so it comes off before them.
The rear panel needs the loudspeaker housing off, the diskette drive needs the CD-ROM drive out, the board needs fan and cards out, all as SS says. The last two steps
(carrier, memory and battery off the board; supply, front and drives apart) go further than SS or bring together what it has in separate chapters.
