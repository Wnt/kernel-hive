# Apple Xserve RAID (SFP), January 2004: sources

MEASURED = stated by the maker or a standard. SCALED = read off a scale drawing or a squared-up photo. ESTIMATE = judged by eye.

- UG = Apple, Xserve RAID User's Guide (SFP version): front p. 12 (PDF p. 11), rear p. 14, lamps and controls p. 63-64, rear drawing PDF p. 78.
- TO = Apple, Xserve RAID Technology Overview, January 2004.
- SG = Apple Service Source, Xserve RAID, 2003: features, and "Take Apart" pp. 2-31 with photos.
- PF = straight photo of the front of a working unit.
- PC = close photos of a controller by an owner: module closed, front and rear edge; production board "Apple Computer, Inc. 2003" with its processor card and memory; older test boards of the same family, both sides.
- TB = TidBITS, "Apple Releases Xsan 2, Discontinues Xserve RAID", https://tidbits.com/2008/02/19/apple-releases-xsan-2-discontinues-xserve-raid/ ; the same day MacRumors.

Photos and guides served for comparison only. All artwork is drawn; nothing of theirs is in the repository.

## The unit

The version with SFP Fibre Channel ports, on sale from January 2004 until Apple dropped it on 19 February 2008 (TB). It therefore fits a server of 2003 as well
as one of January 2008. The largest configuration: fourteen drive modules, two controllers, two cooling modules, two power supplies and
the two optional battery modules. No serial number, Ethernet address or board number is drawn.

## Outside

| Item | What is modelled | Source | Status |
|---|---|---|---|
| Width, height | 482.6 x 133 mm | TO; EIA-310, three units less a hair | MEASURED |
| Depth | 467 mm | TO. UG gives 442 mm, but a drive module, the midplane and a controller do not fit in that; TO is the later paper on this very version | MEASURED (sources differ) |
| Bezel | aluminium, two openings, rounded ears, captive screws in cups | PF, UG p. 12 | SCALED; thickness 8.4 mm ESTIMATE |
| Lock and buttons | lock with keyhole, system identifier, mute; signs beside them | PF, UG p. 12 | SCALED |
| Air slots | 14 on either side of the Apple mark | PF | SCALED |
| Host activity | two rows of 23 lamp holes, a link lamp under each | PF, UG p. 63 | SCALED |
| Status lamps | two groups of four: power, cooling, temperature, controller | PF, UG p. 63 | SCALED |
| Drive modules | fourteen, pitch 29.95 mm, face 24.6 mm wide, two lamp holes, small numerals below | PF, SG p. 2 | SCALED; carrier and disk behind the face ESTIMATE |
| Rear faces | controllers above and below, cooling modules between, supplies outside, batteries above them | UG PDF p. 78 (vector drawing), SG p. 4-10 | SCALED; depth of the faces ESTIMATE |
| Controller face | DE-9, RJ-45, SFP cage, lamps, ribbed levers | UG PDF p. 78, PC | SCALED position, standard size |
| Power supply | fan behind a wire guard, C14 inlet lying on its side, wire clip, handle, three lamps, warning label | UG PDF p. 78, SG p. 4 | SCALED; the label's text is unreadable and drawn as bars |
| Small panels | identifier and mute on the left, power button on the right (seen from behind) | UG PDF p. 78 | SCALED |
| Cover | plain sheet, eight screws in either side wall | SG p. 15 | number MEASURED, places ESTIMATE |

## Lamps and parts that open

| Item | Meaning | Source | Status |
|---|---|---|---|
| Host activity, 2 x 23 | blue, more lamps with more traffic | UG p. 63 | meaning MEASURED, shade ESTIMATE |
| Fibre Channel link, 2 | green | UG p. 63 | meaning MEASURED |
| Power, cooling, temperature, controller, 2 x 4 | green, yellow or red with a fault | UG p. 63-64 | meaning MEASURED |
| Drive activity / drive state | left blue / right green, yellow, red | UG p. 64, SG p. 2 | meaning MEASURED |
| Lock, identifier | yellow while locked / called | UG p. 63-64 | meaning MEASURED |
| Rear lamps | power button, controllers, network, SFP, batteries, supplies, cooling | UG p. 13-14, 64 | meaning MEASURED, some colours ESTIMATE |
| Drive modules | all fourteen slide out 165 mm with their lamps | SG p. 2-3 | way out MEASURED, length ESTIMATE |

## Inside

Order of steps after SG "Take Apart". In the guide the unit first comes out of the rack; here it stands on the desk from the start.

| Item | What is modelled | Source | Status |
|---|---|---|---|
| Drive cage | front half of the chassis: roof with a perforated band, rod across, lock barrel, oval hole with a rubber edge for the ribbon cable; turns up by 90 degrees | SG p. 19-24 | form SCALED by eye; sheet thickness, hole pitch and floor ESTIMATE |
| Midplane | green board across the unit; beige connectors for the controllers, black ones for cooling, supplies, batteries, cables | SG p. 23 | places SCALED by eye; drive side and small parts ESTIMATE |
| Front boards | left, right and centre, each with its screws and ribbon connector; the lock switch plugs into the right one | SG p. 16-31 | SCALED by eye |
| Light pipes | centre: two black strips with 24 clear pipes each; left and right: four | SG p. 27 (centre) | left and right, and the button carrier ESTIMATE |
| Lock switch | at the right-hand end of the front, twisted red and black leads; a rod joins it to the lock on the left | SG p. 16-17, 23 | places SCALED by eye |
| Cables | grey ribbons with a red edge | SG p. 19-23 | routes SCALED by eye |
| Controller board | blue, 134 x 223 mm: four HighPoint HPT370A, seven ACCUSYS chips, QLogic chip, two Lattice, SST flash in a socket, Dallas timekeeping RAM, SFP cage | PC, squared up | places SCALED, size from the width of the cage ESTIMATE; what the processor card hides, traces and small parts ESTIMATE |
| Processor card | MPC855T, two Broadcom chips, SDRAM, four bus switches, white posts | PC | places SCALED |
| Memory | one SO-DIMM with eight chips | PC; SG p. 3: 128 MB or more in each controller | SCALED |
| Controller case | tin tray, lid with a small field of holes | PC | SCALED by eye |
| Cooling module | perforated tin box, blower mouths in front | SG p. 6 shows the rear face only | box ESTIMATE |
| Power supply, battery | tin boxes with plain labels | SG p. 4 and 10 show the rear faces only | boxes ESTIMATE |
| Rear boards | red, behind the two small panels | SG p. 22-23 | ESTIMATE but for the colour |
