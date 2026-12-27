# Power Macintosh G3 All-in-One: sources

SS = Apple Service Source "Power Macintosh G3 All-in-One", 1998 (macdat.net, files/pdf/servicesource/powermac_g3_aio.pdf), section named.
MB = oldcomputer.info, museum entry "Power Mac G3 AIO" (a real machine outside and taken apart, fifteen photos, CC BY-NC-SA 3.0).
MS = macstories.net, "The Power Macintosh G3 All-in-One" (six photos). WC = Wikimedia Commons, File:Power_Mac_G3_AIO.jpg (Justin Bakke, CC BY 2.0) and
the machine in the Apple Museum in Prague (CC0). All photos were used for local comparison only; every mark, label and picture is drawn anew.
The shape was solved from six of the photos together as cameras, with the width, height and depth of SS given.
Version shown: 266 MHz with the audio and video card and the optional Zip drive, as in MB and MS.

## Computer, outside

| item | modelled | source | grade |
|---|---|---|---|
| Case | 402 W x 498 H x 450 D mm | SS, Basics | MEASURED |
| Outline of sides, top, front and base | `g3aio_form.py` | MB, MS, WC solved together | SCALED |
| Milky top, rear panel and carrier door | translucent sheet with raised dimples; the steel shield shows through dimly; front bezel, door and sides are opaque. Photos in daylight and in flash light differ, the tint lies between them | MS-2, MS-4, MB-g007 | dimple pitch SCALED, degree of translucency ESTIMATE |
| Tube glass | 281 x 218 mm visible, lit raster 262 x 196.5 mm (4:3) on glass curved both ways, radius 900 | 13.8 inches viewable: SS; frame in MB | size SCALED, radius ESTIMATE |
| Picture | Mac OS 8 desktop at 800 x 600, drawn for this model, not a screenshot | resolutions in SS | drawn |
| Apple marks | rainbow apple on the bezel, grey apple on each side | MS-1, MS-2 | SCALED |
| Name plate | "Power Macintosh G3" in a lens-shaped plate; set in EB Garamond, the nearest free face | MS-3 | SCALED, letter shapes ESTIMATE |
| Holes of the sides | 26 x 13 holes of 4 mm at 8 mm; drawn, not cut | MB-g006 | counted, SCALED |
| Speaker grilles | fields of small round holes; drawn, not cut | MS-3 | SCALED |
| Headphone sockets | two, 3.5 mm, one at each end of the row over the drives, each with its mark | MS-3 | SCALED |
| Volume | one rocker shaped like an 8 in the middle, speaker mark beside it | MS-3 | SCALED |
| Microphone | slot at the upper edge of the bezel | MS-1; SS, "CRT Bezel" | SCALED |
| Zip and floppy slots | long lens-shaped mouths with a swelling in the middle. Neither has a flap: one looks into the drive. Paper-clip holes beside them | MS-3, MB-g002 | SCALED |
| CD-ROM drive | sloping recess, tray front 126 x 14 mm, clip hole, lamp hole, eject button under it with its mark | MS-3 | SCALED |
| Mains recess | spoon-shaped, rocker switch above an IEC inlet, groove for the cord below | MB-g007, MB-g014 | SCALED |
| Latch for a security cable | half-moon recess with posts, chain mark | MB-g007 | SCALED, depth ESTIMATE |
| Rear labels | rating label, laser label and an empty bar code plate, without a serial number | MB-g007, MB-g008 | SCALED; small print partly read, partly ESTIMATE |
| SCSI | DB-25, female | MB-g007; SS | place SCALED, size from the standard |
| ADB | mini-DIN 4 | MB-g007; SS | place SCALED, size from the standard |
| Ethernet | RJ-45, 10BASE-T | MB-g007; SS | place SCALED, size from the standard |
| Printer, modem | two mini-DIN 8, one above the other | MB-g007; SS | place SCALED, size from the standard |
| Monitor out | DB-15, two rows, female | MB-g007; SS | place SCALED, size from the standard |
| Audio and video card | six RCA sockets, two S-video, blank for the modem, sound out and in, printed marks | MB-g008 | SCALED |
| PCI covers | three, with a raised long oval | MB-g008 | SCALED |
| Screws | two in bosses at the upper edge of the carrier door, two at the lower edge of the tub | SS, "Chassis Carrier"; MB-g007 | places SCALED |
| Tilt and swivel base | wedge with a low tail | MB-g006, MS-1 | SCALED, underside and pads ESTIMATE |

## Lamps and opening parts

| item | modelled | source | grade |
|---|---|---|---|
| `lamp_power` | small round light to the right of the volume rocker, yellow-green #b6ee3c | lit in MB-g004 | place SCALED, colour read from the photo |
| `lamp_cd` | right one of the two tiny holes over the eject button, green #7be33c; the left one is the paper-clip hole | holes in MS-3; no photo shows it lit | which hole and colour ESTIMATE |
| `lamp_num`, `lamp_caps`, `lamp_scroll` | green, on the keyboard | usual for this keyboard | colour ESTIMATE |
| Zip and floppy lamps | none found on the front | MS-3 | seen |
| `tray_cd` | whole tray, hollows for 12 and 8 cm discs, 134 mm out | tray drives of the time | travel and time ESTIMATE |
| `button_cd` | oval button, 1.4 mm in; opens the tray | MS-3 | travel ESTIMATE |

## Keyboard, mouse and leads

| item | modelled | source | grade |
|---|---|---|---|
| Which ones | AppleDesign Keyboard (M2980) and Apple Desktop Bus Mouse II (M2706) | SS lists both for this computer | MEASURED (Apple's list) |
| Keyboard | slab with a rounded front, keys and legends of the Extended Keyboard II (`apple_ext2_input.py`), label with three lamps, power key, one ADB socket at each end | keyboard in the Prague photo and WC; sizes of the keys as in quadra800.sources.md | outline SCALED, depth ESTIMATE |
| Mouse | shared part `apple_ext2_input.mouse` | its own sources: quadra800.sources.md | as there |
| ADB lead | keyboard to the port at the rear; the mouse is chained to the other end | usual use | route ESTIMATE |
| Power cord | IEC C13 to a North American plug | sold to schools in the USA | plug from the standard, route ESTIMATE |

## Inside

`g3aio_layout.py` keeps the places. The board table was read from Apple's own photograph of the board from above (SS, "Logic Board"), 3.14 pixels a millimetre.

| item | modelled | source | grade |
|---|---|---|---|
| Order of taking apart | carrier, front door, rear housing, shield, bezel, supply and analog board, front panel board, tube, speakers | SS, "Take Apart" | follows the manual; the bezel comes before the boards here, and the drives and the logic board come last to keep the table clear |
| How the housing leaves | straight back, then up | SS | distance ESTIMATE |
| Logic board | 820-0991-A, 275 x 205 mm, all large parts, slots and sockets | SS photo; colours and wording MB-g009, MB-g011 | places SCALED, scale fixed by the PCI slots |
| Tracks and smallest parts of the board | drawn pattern, not the real layout | | ESTIMATE |
| Prints on the large chips | ATI Rage Pro, Heathrow, Grackle, Cuda, video memory | types from SS; numbers | part numbers ESTIMATE |
| Processor module and heat sink | small green board with label "266 / 66 / 2:1", pin sink 53 x 60 mm, copper-coloured clip, ground wire | MB-g009, MB-g010; SS photo | SCALED; socket under it ESTIMATE |
| Memory | two SDRAM modules and one ROM module | SS photo | SCALED; how many were fitted varied |
| Audio and video card | 820-0971-A in the brown slot, two white sockets on the upper edge | MB-g010, MB-g011 | outline and sockets SCALED, small parts ESTIMATE |
| Carrier | pierced steel box round the board on a frame of beige plastic | MB-g009 to g013, MS-4 | box SCALED; openings in its front wall and the plastic frame ESTIMATE |
| Lower lip of the carrier | piece of the tub's rear wall between the two lower screws | the screws hold the carrier (SS) | where it divides ESTIMATE |
| Cable bracket, ribbons, power lead | pierced strip with ribbons and a black lead tied to it | MB-g009, MB-g010 | bracket SCALED, routes ESTIMATE |
| Floppy drive | Panasonic JU-268A, steel nose with spring fingers | MB-g013 | SCALED, underside ESTIMATE |
| Zip drive | Iomega Z100Si, 100 MB, an option | MB-g013 | SCALED, underside ESTIMATE |
| Hard disk | Quantum Fireball SE, 4 GB, on a plastic tray under the board | MB-g012 | SCALED; that it leaves to the right is ESTIMATE |
| CD-ROM drive | half-height box, 24-speed ATAPI | SS; no photo of it alone | box size from the standard, label ESTIMATE |
| Main chassis | pierced steel, rear deck for the tube electronics, bar code label on the rear rail | MB-g014, MS-5 | rear SCALED; front part, step and fan grille ESTIMATE |
| Fan | round fan under the deck | SS, "Fan" | size and exact place ESTIMATE |
| Picture tube | black coat, steel band and frame, yoke, neck, anode cup | MB-g014, MB-g015 | SCALED by eye; lower half and coil ESTIMATE |
| Video board | in a bright tin box with a block of foam | MB-g014, MB-g015 | box SCALED; the board inside is not modelled |
| Analog board | brown board in a white plastic frame, flyback transformer, sinks, capacitors | MB-g014, MB-g015 | large parts SCALED by eye, small ones and solder side ESTIMATE |
| Power supply | cage with an end plate "SHIELD POWER PA581", inlet and switch on it | MB-g014 | end plate SCALED, inside ESTIMATE |
| Shield | pierced steel tent with an opening for the mains recess | SS, "CRT EMI Shield"; seen through the plastic in MS-2 | shape ESTIMATE |
| Speakers | oval drivers in black boxes | SS, "Speakers" | ESTIMATE |
| Front panel board, microphone board | sockets, rocker, lamp on a green strip; small brown board | SS, "Front Panel Board", "CRT Bezel"; microphone MB-g014 | outline ESTIMATE |
