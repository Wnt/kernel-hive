# IBM z14, machine type 3906: sources

MEASURED = a figure given by IBM. SCALED = read from a drawing or a photograph whose scale was solved. ESTIMATE = neither.

- **Manual**: IBM, "3906 Installation Manual for Physical Planning", GC28-6965-01b (PDF pages in brackets).
- **Guide**: IBM Redbooks, "IBM z14 (3906) Technical Guide", SG24-8451 (figures).
- **front-a, front-b**: two photographs of a z14 on the factory floor by IBM Espana, public domain, Wikimedia Commons ("IBM Z14 (36084219181)", "IBM Z14 (36084220111)").
- **open**: a running radiator-cooled z14 with its front doors open, photograph by Elizabeth K. Joseph, CC BY 2.0, Wikimedia Commons.
- **sister**: LinuxONE Emperor of the z13 generation, five photographs by keyaki, CC BY-SA 2.0, Wikimedia Commons. Same frames, an earlier relief on the doors.

The pictures are references only; everything drawn on the model was drawn for it.

## The machine shown

The two-frame z14 of 2017, cooled by its own radiator and air, with the standard covers (feature 0160) and no cable towers on the roof: four processor drawers, five PCIe I/O drawers, three
batteries at each side, six power converters at each side, two Support Elements and their console. The single-frame z14 ZR1 (machine type 3907) is another machine and was not used.
It has no station yet, so `stations` is empty and the console glass (`screen`) stays dark. The keyboard and the display belong to the machine; there are no companions.

## Outside

| Item | What is modelled | Source | Grade |
|---|---|---|---|
| Width, depth, height | 1567.2 x 1860 x 2015 mm; the parts of the plan add up to 1862 | Manual (42) | MEASURED |
| Frames, gap, side covers, cover depths | 749.3 x 1272.6; 33.1; 17.8; 323.0 front, 266.7 rear | Manual (58) | MEASURED |
| Plan of the covers | inner door with sloping flanks, slab in front of it, rear hood | Manual (58), vector plan | SCALED |
| Relief of the front doors | twelve plates, three bent slits with blue mesh; fourteen corners | solved together from three views of a door in front-a and front-b, mean residual 1 px for one view, 3 and 8 px for the others; depths held to 323 mm | SCALED, depths within about 15 mm |
| Bright edges of the plates | 1.3 mm chamfer | front-a, front-b | width ESTIMATE |
| Blue mesh | hexagonal holes, 9 mm pitch, 13 mm behind the plates | front-a | SCALED, sunk depth ESTIMATE |
| IBM mark, Z mark | 90 x 36 mm on door A; 52 x 70 mm on door Z | front-a, front-b | SCALED |
| Pocket with paddle and lock | in the flank at the free edge, z 800 to 1480; the same mirrored on door A | front-a | SCALED, 13 mm deep ESTIMATE; the lock on door A ESTIMATE |
| Front door, inside | frame with three panels of woven wire | open | look from the photograph, sizes ESTIMATE |
| Rear doors | hood with twelve louvres round its outer face, grip in one flank | Manual (95) rendering and (58) plan | shape SCALED; colour as the front, number of louvres and their depth ESTIMATE. No photograph of a shut rear was found |
| Rear door, inside | wire in two panels, blue rail | sister | ESTIMATE of sizes |
| Side covers | four sheets a side, large eight-bar IBM mark on end | Guide fig. 2-3 | drawing only; tone of the mark (dark on dark), its size and place ESTIMATE |
| Roof | flat, two round closed openings at opposite corners of each frame, plates | Guide fig. 2-3 | ESTIMATE of sizes |
| Casters, skirt | four a frame | Manual (52, 54) | SCALED, wheels' look ESTIMATE |
| Paint | dark grey with a fine grain | front-a, open | colour from photographs |

## Behind the doors

| Item | Source | Grade |
|---|---|---|
| Places and sizes of all drawers, front | Manual (52), drawing scaled on the frame, within 2 % of the given height | SCALED |
| Places and sizes, rear | Manual (54) | SCALED |
| Battery, converter, controller cards | Manual (52); colours and labels open | SCALED |
| I/O drawer: sixteen cards, two switch cards, blowers, cable bar | Manual (52), Guide fig. 2-4; colours open | SCALED; which slots are filled ESTIMATE |
| Processor drawer, front | Manual (52), Guide fig. 2-6; blue levers open | SCALED; which fanouts are fitted ESTIMATE |
| Processor drawer, rear; blowers; steel plate | Manual (54); colours sister | SCALED, colours from the sister |
| Hub between the drawers | open: black, table of sockets with DRAWER A27A, A23A, A19A, A15A and LG 01 to 16 | SCALED |
| Servers | Manual (52), open (black, green lamp) | SCALED, details of the front ESTIMATE |
| Pumps, blue couplings, hoses | Manual (52), open | SCALED, ways of the hoses ESTIMATE |
| Console | open: display, six touch marks, keyboard, wing with holes. Scaled on the 19 mm pitch of its keys and a 16:9 glass 388 x 218 mm | SCALED within about 5 %; key legends US English ESTIMATE |
| Display | the photographs show the glass and, on the sister, a picture on it: hence the node `screen` | SCALED |
| Cords and fibres | the main ways as in open | number, ends and colours ESTIMATE |
| Small print and bar codes | grey rows and random bars, no words or numbers | not readable, left out |

## Lamps and parts that open

| Part | Meaning | Source |
|---|---|---|
| `door_front_z`, `door_front_a` | front doors, hinged at the outer edges, 115 degrees | Manual (84, 86) swing plan; open. Angle ESTIMATE |
| `door_rear_z`, `door_rear_a` | rear doors, both hinged at the viewer's right; Z 115 degrees, A 112. A is `behind` Z: its free edge would sweep through the other door, so Z opens first and shuts last | Manual (84, 86); sister. Angles ESTIMATE |
| `lamp_se1_power`, `lamp_se2_power` | power lamps of the two Support Element servers, green while the machine is on | seen lit in open; that they are the power lamps is an ESTIMATE |
| `lamp_supply` | "DCA PWR" and "Logic PWR" on the eight supplies of the processor drawers, green | Manual (54) names them; lit green on the sister |
| `lamp_blower_normal` | "Blwr Good" on the same supplies, green | same |

The small green lamps on the I/O cards are printed, not lit. The console tray swings out on hinges at its right edge (front-b), but only in the version that comes apart: the picture of a console would not follow it.

## Inside

| Item | Source | Grade |
|---|---|---|
| Processor drawer from above | Guide fig. 2-5, scaled on the 656 mm of its front: cage of the fanouts, storage controller, processor modules under copper cold plates, water line, 25 memory slots, blue latches left out | SCALED; heights ESTIMATE |
| One socket and one memory slot are empty after their parts are lifted out | | |
| Bodies of all other drawers | plain boxes, 440 to 560 mm deep | ESTIMATE |
| I/O card | board of 240 x 160 mm with a heat sink | ESTIMATE, no photograph |
| Radiator | Guide fig. 2-28 shows fins and pipe bends behind the blowers | ESTIMATE of size |
| Order of the steps | doors, console, then drawers forwards, rear last; no service manual was found | ESTIMATE |
| Ten cores at 5.2 GHz, up to six processor modules and 25 memory modules a drawer | Guide, chapter 2 | |
