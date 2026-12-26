# Apple Xserve (Early 2008, A1246): sources

MEASURED = stated by the maker or a standard. SCALED = read off a scale drawing or a squared-up photo. ESTIMATE = judged by eye.

- UG = Apple, Xserve User's Guide, January 2008: front view p. 6, rear view p. 8, lamps p. 17-20.
- TO = Apple, Xserve Technology Overview, January 2008.
- EN = Apple, Enclosure Replacement Instructions, Xserve (Late 2006/Early 2008). Most of its photos show the machine of 2006.
- IM = Apple, iMac (Early 2008) User's Guide, drawing of the keyboard.
- PF, PR, PL = photos of the front, rear and open inside of one Early 2008 machine by htomari, CC BY-SA 2.0, Wikimedia Commons.
- RK = "Xserves in a short rack" by Blake Patterson, CC BY 2.0, Wikimedia Commons.

Photos and guides served for comparison only. All artwork is drawn; nothing of theirs is in the repository.

## The unit

Two quad-core Xeon processors, four of eight memory slots filled, three drive modules, one 750 W power supply and a filler in the second
bay, both expansion slots empty, the built-in Radeon X1300 with Mini-DVI. No serial number is drawn.

## Server

| Item | What is modelled | Source | Status |
|---|---|---|---|
| Depth, height | 762 x 44.2 mm | TO: 30 and 1.73 inches (762, 43.9 mm) | MEASURED |
| Width | 443.6 mm over the cover, 482.6 mm over the ears | TO gives 447 mm; EIA-310; UG p. 6 and 8 | SCALED (0.8 % under Apple's figure) |
| Bezel | aluminium, one bow over the drives, rounded corners, captive thumbscrews in the ears | UG p. 6, PF | SCALED; depths ESTIMATE |
| Buttons and lock | on/standby, lock with hexagon, system identifier, each with its lamp | UG p. 6 and 17-18, PF | SCALED |
| USB, front | one type A | UG p. 6, PF | SCALED position, standard size |
| FireWire, front | none: this model has no FireWire port in front | UG p. 6, PF | checked |
| Lamp holes | two rows of eight for activity, two for Ethernet, pitch 3.977 mm | UG p. 6, PF | SCALED |
| Air slots | 21 left and 18 right of the Apple mark | UG p. 6, PF | SCALED |
| Optical slot | 126.7 x 3.5 mm at the right | UG p. 6, PF | SCALED |
| Drive modules | three, 107.8 mm wide, plain aluminium face, two lamp holes, lock notice in four languages on the left one | UG p. 6, PF, EN | SCALED; depth ESTIMATE |
| Air intakes | two framed openings between the modules | UG p. 6, PF | SCALED; depth ESTIMATE |
| Rear plate | hexagon vents, two slot covers, identifier button and lamp, thumbscrews | UG p. 8, PR | SCALED; depth of the planes ESTIMATE |
| Serial | DE-9 | UG p. 8, PR | SCALED position, standard size |
| Video | Mini-DVI | UG p. 8, PR; TO | SCALED position, size ESTIMATE |
| Ethernet | two RJ-45, 2 left and 1 right, a lamp in each upper corner | UG p. 8, PR | SCALED position, standard size |
| FireWire 800 | two, 9 contacts | UG p. 8, PR | SCALED position, standard size |
| USB, rear | two type A, upright | UG p. 8, PR | SCALED position, standard size |
| Power supply | fan with wire guard, blue lever, C14 inlet, lamp, wire bail | UG p. 8, PR | SCALED; depths ESTIMATE |
| Second bay | filler plate | UG p. 8, PR | SCALED |
| Information tab | sheet tab under the rear plate; its print is drawn without numbers | UG p. 8, PR | SCALED; length ESTIMATE |
| Cover | one plain sheet with rear flange | PR, EN | SCALED; thickness ESTIMATE |

## Desk mates

| Item | What is modelled | Source | Status |
|---|---|---|---|
| Rack | open frame of black steel, four units, three blanking panels; 514 mm over the posts. No Apple product | unit height and hole spacing EIA-310; idea of a short rack RK | ESTIMATE |
| Display | 20-inch aluminium Cinema Display A1081, imported from `g5_display.py` | see `g5.sources.md` | as there |
| Video lead | the display's DVI plug in an Apple Mini-DVI to DVI adapter | TO: Mini-DVI, a VGA adapter was in the box | form of the adapter ESTIMATE |
| Keyboard | aluminium Apple Keyboard A1243 with keypad, US layout, 430 mm wide | IM | SCALED; thickness ESTIMATE |
| Mouse | wired Mighty Mouse A1152 | IM | ESTIMATE |
| Mains lead | black, NEMA 5-15 plug | IEC 60320, NEMA | standard size; route of all leads ESTIMATE |
| Screen | desktop of Mac OS X Server 10.5 with Server Admin, 1680 x 1050; own drawing | general look of the system | ESTIMATE |

## Lamps and parts that open

| Item | Meaning | Source | Status |
|---|---|---|---|
| power | white: on; pulsing: asleep | UG p. 17 | stated |
| lock | yellow: locked | UG p. 17 | stated |
| uid_0, uid_1 | front and rear identifier, yellow, flashing | UG p. 18 | stated |
| cpu_a_0..7, cpu_b_0..7 | blue, load of the processors; a = upper row, b = lower, 0 at the left | UG p. 18 | colour stated; which row is which processor, and the order, ESTIMATE |
| ready_0..2 | drive status, upper hole: green, yellow warning, red failed | UG p. 19 | stated |
| hd_0..2 | drive activity, lower hole, blue | UG p. 19 | stated |
| link_0, link_1 | front, Ethernet 1 (lower) and 2 (upper), green | UG p. 6, 20 | stated |
| link_2, link_3, net_0, net_1 | rear, in the corners of the sockets: link green, activity blue | UG p. 20 | stated |
| supply | green; red without mains | UG p. 20 | stated |
| monitor, caps | white; green | the products | ESTIMATE |
| tray_hd0..2 | module slides 150 mm out; its lamps stay in the chassis and show through the two holes | EN; UG | travel ESTIMATE |
| tray_tag | tab slides 52 mm out | UG p. 8 | travel ESTIMATE |

## Inside

x and depth of the parts are SCALED from PL unless told otherwise. All heights are ESTIMATE.

| Item | What is modelled | Source | Status |
|---|---|---|---|
| Logic board | blue, 288 x 422 mm, two sockets, eight memory slots, chipset coolers, battery, nine thumbscrews | PL | SCALED; front edge and the regulators under the duct ESTIMATE (hidden in PL, and EN shows the board of 2006) |
| Processors | two Xeon 5400; the socket has no load plate that swings | TO; PL | place SCALED; form ESTIMATE |
| Heat sinks | two of copper, 79 x 88.5 mm | PL, EN | SCALED |
| Memory | four of eight FB-DIMMs, up to 32 GB | TO; PL | SCALED |
| Fans | seven in one frame | TO: "seven", PL | count MEASURED; size ESTIMATE |
| Air duct | dark sheet over sinks and memory's edge | PL | SCALED |
| Risers | two, for the expansion slots | TO, PL | SCALED |
| Graphics card | Radeon X1300, 64 MB, with the Mini-DVI port | TO, PL | SCALED |
| Drive backplane, power board, front board | blue boards | PL, EN | SCALED where PL shows them, else ESTIMATE |
| Optical drive | slot-loading SuperDrive, 12.3 mm thick as modelled | TO, PL | SCALED; label simplified |
| Power supply | 750 W, box 345 mm long | TO; EN | power MEASURED; length ESTIMATE |
| Drive | 3.5-inch disk with a small board below | EN | standard size; board ESTIMATE |
| Cables, lock rod | one bundle to the front, one rod, one orange film cable | PL, EN | route ESTIMATE |
| Undersides of the boards, chip labels | general pattern | none | ESTIMATE |
