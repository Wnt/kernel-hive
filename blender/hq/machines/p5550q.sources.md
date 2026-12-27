# IBM System p5 550Q deskside tower (9133-55A): what was modelled from what

Machine: IBM System p5 550Q, type 9133, model 55A, announced October 2005, in the deskside enclosure on its foot plate. Fitted: one processor card with a quad-core POWER5+ module, two supplies, one GXT135P graphics card in slot C2, four 73.4 GB disks with the filler of the second four, half-high tape drive, slim DVD drive, slim filler. The badge reads "System p5".

Sources (`P/` = `pc/ref-p5550q/`, `I/` = `P/ibm/`, `K/` = `muut/kuvat/p5550q/`; none of the pictures is in the repo)

- RP: IBM Redpaper redp4138, "IBM System p5 550 and 550Q Technical Overview and Introduction" (`P/redp4138.pdf`).
- IC: IBM information centre for POWER5, pages and line drawings (`I/`): iphau721 rear of the tower, iphau760 covers taken apart, iphau750 and iphau751 machine taken apart, iphah703 front, iphah704 system board, iphaj602-611 door and covers, iphap607-616 drives, iphbd711 supply, iphas710 processor card, iphaq712 fans, iphak720 and iphak722 PCI cards and dividers.
- C1: `K/sisar-9407-515-commons.jpg`, Wikimedia Commons, Christine und Hagen Graf, CC BY 2.0: a running System i5 515 tower in the same cabinet, door off, from the front right.
- C2: `K/sisar-9131-52A-redp4137-suljettu.jpg`: deskside p5-520 with its door closed. IBM's part lists give it the same door, front cover and cap as the 550.
- F: `K/flag-55a-*.jpg`, Flagship Technologies: a 9133-55A in its rack build; panel, disks, badge.
- PS: `K/virtalahde-7889-1.jpg`, `-2.jpg`: the supply FC 7889, sold as 1475 W; its own label reads 1050 W output at most, so no figure is given to visitors. PC: `K/sisar-8312-prosessorikortti.jpg`: processor card of the older p5 550.

MEASURED = a document gives the number. SCALED = read off a photo or drawing with a known size in it. ESTIMATE = judged.

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Outer size | 201 x 533 x 779 mm | RP | MEASURED |
| Foot plate | 309 mm wide | iphau721, 0.593 mm to the pixel | SCALED |
| Door: glass panel, handle, slanting field, three ledges | places and heights; depth 45 mm, deepest field 28 mm | C2 | places SCALED, depths ESTIMATE |
| Door hinge right, handle left | turns 112 degrees | iphaj602; the angle | angle ESTIMATE |
| Front cover, grilles, latches, columns | places and sizes | C1, squared up | SCALED |
| "System p5" badge above the disks | left, over the columns | F and the small announcement picture of the p5 520 | SCALED, height ESTIMATE |
| Operator panel | keys, display, jack, two lamp squares | F close-up | SCALED |
| Type label | TYPE 9133-55A; no serial number | F | - |
| Tape, slim DVD, slim filler | on their edge | C1, iphap607 | SCALED |
| Tape as DAT 72 | print at its foot | C1 shows a DAT drive; the 72 | ESTIMATE |
| Four disks, filler for four more | 4 on top, filler below | F for the count, IC text for the place | SCALED from C1 |
| Side cover, wrap, cap, rear hood | parts and joints | iphau760 | places along the depth ESTIMATE |
| Rear ports, supplies, slots, grilles | every place | iphau721 | SCALED |
| USB sockets | 9 mm apart, 2 mm more than the drawing gives, so that two plugs fit side by side | - | ESTIMATE |
| Look of the rear sheets, mounts, print | zinc, dark signs | no photograph found | ESTIMATE |
| Two holes below each supply | taken for its green AC and DC lamps | iphau721 draws holes without a name | ESTIMATE |
| Three small lamps below the network jacks | modelled dark, not used | iphau721; their meaning was not found | - |
| GXT135P bracket | VGA and DVI side by side | the card is in RP's list; its bracket | ESTIMATE |
| Colours | charcoal door, black covers, light blue and terracotta touch points | C1, C2, by eye | ESTIMATE |

Mains cords are left out.

## Lamps and parts that open

| Lamp or part | Colour or travel | Source |
|---|---|---|
| power, attention | green, amber | IC, F for the place |
| display_power | back light of the panel's display, yellow-green, no text on it | C1 lit |
| hd_0..3, locate_0..3 | green activity, amber identify, on each carrier | IC; places C1 |
| tape, tape_fault | yellow-green, orange | C1 lit; which is which is ESTIMATE |
| dvd | green, on the drawer | colour ESTIMATE |
| supply_ac_0..1, supply_dc_0..1 | green | IC for the meaning; the place is ESTIMATE, see above |
| link_0..3, net_0..3 | green, at the jacks HMC 1, HMC 2, Ethernet 1, Ethernet 2 | RP table 2-9 |
| slot_0..4 | green, slots C1 to C5 | IC; the amber lamp of each slot is left out |
| door_front | 112 degrees on its right edge | iphaj602 |
| tray_dvd | 126 mm to the front, behind the door | travel ESTIMATE |

The disk levers do not move. Lamps on the parts inside (supplies, processor card, fans) are printed dark.

## Inside

The stand-alone machine is the rack drawer turned on its side: the open side is the left, the system board stands at the right. No photograph of the tower with its cover off was found.

Pictures marked F are from Flagship Technologies, product page (store.flagshiptech.com), licence not stated, reference only. "Sister" means a part of another machine; what was compared with IBM's drawings of ours is said beside it.

| Item | Modelled | Source | Kind |
|---|---|---|---|
| System board, places of sockets | 509 x 411 mm; slots C1 to C5, C8, C9, C11, C12, C6 and C14, fan sockets, supply sockets, disk backplane sockets | iphah704, scaled by the five slots of iphau721 | SCALED |
| System board, all else that stands on it | 16 can and 11 violet capacitors, three bare metal lids, two dies on white carriers, one aluminium sink, upright regulator, battery, card holder, headers, copper squares, screws, milky insulating sheets with their handles, steel carrier | F, boards 10N6472, 03N6961 and 03N6743 of this machine (9133-55A, 550); squared up on the sockets above | PHOTO, places to about 5 mm |
| Tiny parts, tracks, pads and what shows through the sheets | - | density after the same photos | ESTIMATE |
| Processor card | cover plate with label and two-piece blue latches, copper sink in two halves with clamp, two aluminium sinks, eight sockets in two groups, potted and open regulator, dark six-block plug | F, FC 8285 (ours) and FC 8286 (2.1 GHz card of the same machine) from three more sides | PHOTO, sizes SCALED by the plug's socket |
| Memory modules | four fitted, in the group beside the cover | number and group are ours | ESTIMATE |
| 1.2 V regulator card in C12 | gold contacts, heat sink of pins, six cans, coils on the back | place: IBM's location codes (C11, C12); form: F, 39J3615, the 1.3 V card of the sister 550 (9113) | place SCALED, form SISTER |
| Filler of the second card | sheet box with rows of holes | iphau750, 9 | ESTIMATE |
| Fans | black carrier with ring guards, two terracotta latches, green and amber lamp, plug | F, 39J2389; places iphaq712, plugs A1 to A4 of iphah704 | PHOTO, 118 mm SCALED |
| Two supplies | about 360 x 98 x 59 mm; two ring grilles with fans behind them, latches on black rollers, three lamps, labels, blade plug | PS (FC 7889); places iphau721, iphah704 | PHOTO, length ESTIMATE; words that cannot be read are grey bars |
| Graphics card | Matrox G550: pin sink, three flat packs, three regulators, header, DVI and VGA, three groups of contacts | F, FC 2849 / 1980 (GXT135P) | PHOTO |
| Disk backplane | four ivory sockets, two blue bars, two plugs and a guide pin at the edge, blue carrier | F, FC 6574 of the sisters 520 and OpenPower 720; iphau750 26 and iphal710 show the same sockets and edge plugs in ours | SISTER |
| Disks in their carriers | lid with groove and label, slotted rails, shield springs, perforated plate, yellow contact edge | F, pSeries disk 03N5260 | PHOTO |
| Operator panel, rear | open zinc tray, board with box header, blue latch | F, 97P4935 | PHOTO |
| Tape and DVD drive, bodies and rears | lids, screws, SCSI, power and address plugs; label text is grey bars | plug types are the standard ones of such drives; no picture of these drives' backs | ESTIMATE |
| Board and two flat cables behind the drives | - | iphap610 shows the enclosure with flat cables, pa550 lists the backplane; routes are ours | ESTIMATE |
| PCI dividers, retainers and card guides | four stepped sheets with round holes, terracotta retainers | iphak722; pa550 items 13, 29, 39 | hole pattern ESTIMATE |
| Card support, sheets above and below it, cages, bulkhead, walls with stamped fields, rivets and hand hold | - | iphau750, iphau751, iphal710; hand hold and vents after photos of the 55A in a rack | ESTIMATE |
| Service label in the side cover | headings, layout and colours; drawings simplified, small print is grey bars, bar codes left out | F, label of a 9133-55A | PHOTO |
| Order of the steps | door, covers, drives, fans, supplies, processor card, PCI, supports, board; the regulator follows the processor card because it stands behind that card's cover | IC | regulator's turn ESTIMATE |

Corrected on 27 December 2026: C11 and C12 hold regulator cards, they are not plugs of the processor cards; the board has one heat sink, not eight; the graphics card has a known form. Searched without result (English, German, Japanese, Russian, Chinese): the tower or the rack drawer with its cover off, the card filler, the media enclosure and its board, the card support, the PCI dividers, the backs of the tape and DVD drives.

The left wall of the rear hood comes off with the side cover: the thumbscrews of iphaj610 need it, IBM's drawing does not show the joint clearly (ESTIMATE). IBM's media enclosure stays in the chassis here.
