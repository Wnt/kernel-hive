# Apple Xserve (Slot Load, RackMac1,2, early 2003): sources

MEASURED = stated by the maker or a standard. SCALED = read off a scale drawing or a squared-up photo. ESTIMATE = judged by eye.

- DS = Apple, Xserve data sheet (German edition), 2003: straight photos of the front and the rear, list of options, sizes.
- SG = Apple Service Source, Xserve (Slot Load), May 2003: "Take Apart" with photos, logic board p. 103, drive module p. 7.
- DN = Apple, Xserve Developer Note, 2003.
- TOP = Apple's straight photo of the open server from above.
- RG = Apple, Xserve RAID User's Guide: drawing of the Fibre Channel card and its leads.
- D23 = Apple, specification of the 23-inch Cinema HD Display (2002) and its service manual; photos of one taken apart.

Photos and guides served for comparison only. All artwork is drawn; nothing of theirs is in the repository.

## The unit

The richest configuration that DS lists: two 1.33 GHz PowerPC G4 processors, 2 GB of memory, four drive modules of 180 GB, the optional
CD-RW/DVD-ROM drive, the optional AGP 4X card with DVI, Apple's Fibre Channel PCI card and the Gigabit Ethernet card. AGP and Ethernet card
both want the single slot, so the Ethernet card stands in the lower PCI slot. It stands on an Xserve RAID, a model of its own
(`xserve_raid/sources.md`): the version with SFP ports came in January 2004, when this server was replaced, so the pair could meet in one
rack but was not sold together for long. No serial number is drawn. The museum runs Mac OS X Server 10.5 on it.

## Server

| Item | What is modelled | Source | Status |
|---|---|---|---|
| Size | 447 x 711 x 44 mm | DS: 44.7 x 71.1 x 4.4 cm | MEASURED |
| Bezel, buttons, lamp holes, air slots | aluminium face; the row of controls lies as on the Xserve of 2008 within half a millimetre | DS | SCALED |
| FireWire 400, front | six contacts in an oval cup | DS | SCALED |
| Optical slot | close under the upper edge, at the right | DS | SCALED |
| Drive modules | four, aluminium handle on two arms, two lamps each | DS, SG p. 7 | SCALED; depth ESTIMATE |
| Rear plate, power supply, fan, inlet | as in the photo | DS | SCALED; depths ESTIMATE |
| Ports | serial DE-9, two USB, two FireWire 800, Ethernet | DS | SCALED places, standard sizes |
| AGP card | DVI, S-Video, VGA | DS names the three sockets | order and places ESTIMATE |
| Fibre Channel card | two HSSDC2 sockets in the upper PCI slot | RG | SCALED; depth ESTIMATE |
| Ethernet card | one RJ-45, lower PCI slot | DS shows it in the other slot | place ESTIMATE |
| Cover | one sheet, band and two tabs at the rear | DS, SG | SCALED; thickness and rivets ESTIMATE |

## Desk mates

| Item | What is modelled | Source | Status |
|---|---|---|---|
| Rack | open frame of black steel, four units, 514 mm over the posts. No Apple product | unit height and hole spacing EIA-310 | ESTIMATE |
| Display | 23-inch Cinema HD Display in clear acrylic, 614 x 488 x 185 mm, picture 495.4 x 309.6 mm | D23 | sizes MEASURED, front and rear SCALED, lean of 12 degrees ESTIMATE |
| DVI to ADC Adapter | white box of 134 x 134 x 40 mm | D23 | SCALED; place of the inlet ESTIMATE |
| Keyboard, mouse | white Apple Keyboard A1048, white Apple Mouse | see `g5/sources.md` | as there |
| Fibre Channel leads | HSSDC2 at the server, SFP at the RAID, one to each controller | RG | form of the plugs ESTIMATE |
| Mains leads | black, end at the rear edge of the desk | IEC 60320 | standard size; route of all leads ESTIMATE |
| Screen | desktop of Mac OS X Server 10.5 with Server Admin; own drawing | general look of the system | ESTIMATE |

## Lamps and parts that open

| Item | Meaning | Source | Status |
|---|---|---|---|
| power, lock, uid_0, uid_1 | on; locked; identifier in front and at the rear | DS, SG | places SCALED, colours as on the Xserve of 2008 |
| cpu_a_0..7, cpu_b_0..7 | blue, load of the two processors | DS | place SCALED; order ESTIMATE |
| ready_0..3, hd_0..3 | state and activity of a drive module | DS, SG p. 7 | places SCALED |
| link_0..2, net_2 | Ethernet | DS, SG | places SCALED; colours ESTIMATE |
| monitor, caps | display and keyboard | the products | ESTIMATE |
| tray_hd0..3 | module slides out with its lamps | SG p. 7 | travel ESTIMATE |

## Inside

x and depth of the parts are SCALED from TOP and from the logic board in SG p. 103. All heights are ESTIMATE.

| Item | What is modelled | Source | Status |
|---|---|---|---|
| Logic board | outline, chips, capacitors, sockets, four memory slots | SG p. 103 | SCALED; tracks invented |
| Processor module, cooler | two PowerPC 7455 with 2 MB of level 3 cache each; one cooler with three screws | SG, TOP, DS | SCALED; regulator ESTIMATE |
| Option cards | hang with their parts down, as TOP shows and the PCI slot demands | TOP | outline SCALED; chips ESTIMATE |
| AGP card | taken as a card in the slot beside the power supply. DS calls the slot combined PCI/AGP | DS, DN | faces ESTIMATE |
| Risers | a double one for PCI, a single one for AGP or PCI | TOP, SG | SCALED |
| Blowers | two, radial | TOP, SG | SCALED |
| Interconnect board, ATA controller board, panel board | three blue boards | TOP, SG | SCALED where TOP shows them, else ESTIMATE |
| Cables | grey flat cable, orange film cable, braided FireWire lead | TOP | route SCALED |
| Power supply, optical drive, drives | boxes with simplified labels | TOP, SG | SCALED; undersides ESTIMATE |

One liberty: the real cover stays in the rack while the server slides out of it. Here it lifts off, so that the inside can be seen.
