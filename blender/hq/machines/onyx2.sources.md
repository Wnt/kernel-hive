# Silicon Graphics Onyx2, rack: sources

Photos and manuals are in the shared reference folder `muut/kuvat/onyx2/` (local only, never in this repository).
Owner's guide = Silicon Graphics, "Onyx2 Rackmount Owner's Guide" (007-3457-004). Service manual = SGI field service manual 108-0155-003 (techpubs.jurassic.nl).
Wikimedia Commons photos: `sgi-onyx-2-x2-origin-2000` (Wolfgang Stief, CC0), `sgi-onyx2-1` (Pedro Lozano, CC BY 2.0), `silicon-graphics-onyx-2-and-origin-2000` (Gert Svensson, CC BY 3.0),
`onyx2`, `onyx2-ir3`, `onyx2-module` (Penalva, CC BY-SA 2.0 FR). They were looked at and measured; no picture is used as a texture.
MEASURED = a figure given by the maker or a standard. SCALED = read from a photo or drawing whose scale was solved. ESTIMATE = neither.

## The machine shown

- The Onyx2 of 1996 in one rack: a graphics module over a compute module, the display console of the multimodule controller (MMSC) between them.
- One InfiniteReality2 pipe (GE, one RM with its TM, DG5-2, KTOWN) and one node board, as the station's emulated machine has them.
- **The emulated machine is the deskside kind of Onyx2** with one R12000 processor and one raster manager. The rack holds the same boards spread over two modules, and is what a visitor would have met as "the refrigerator".
  The modelled node board has two processor modules, because SGI's figure of it does; the emulated one runs a single processor.
- The rear is open: SGI's own figure of the rear shows no door.
- The monitor, keyboard and mouse are units of their own, placed by `with`: `mon_20d11`, `set_onyx2`, `table_onyx`. SGI's guide offers a 24-inch wide monitor for this rack "and other compatible monitors";
  the station's picture is 1280 x 1024, so SGI's 20-inch monitor of the same years stands here. No document shows this very set on or beside the rack.

## Sources by item

| Item | What is modelled | Source | Grade |
|---|---|---|---|
| Width, height, depth | 740 x 1850 x 990 mm | owner's guide | MEASURED |
| Plan of the rack, bowed front and rear | `onyx2_shape.py` | owner's guide figures 2-1 and 2-2 | SCALED |
| Front: heights and widths of covers, console, louvres, baffle, foot | `onyx2_front.py` | `sgi-onyx-2-x2-origin-2000`, rectified on SGI's size; checked against `sgi-onyx2-1` | SCALED |
| Colours | dark violet covers, grey-violet frame, pink-grey posts | same photos, matched by eye | ESTIMATE, a few steps either way |
| ONYX2 lettering, cube, SiliconGraphics | drawn after the photo, the words from the outlines used on the older Onyx | same photo | SCALED |
| Picture on the console's display | cube between two blue bars | same photo; the words on it are left out | SCALED |
| Module controllers (MSC) behind the small doors | key switch, reset, NMI, eight-character display, lamps | owner's guide's figures of the MSC | SCALED, colours ESTIMATE |
| Dark sheet behind the top louvres | black mesh | the photos show no light there | ESTIMATE |
| Curved door over the cable channel, right front | hinged on the outer edge | `sgi-onyx2-1`, where it stands open | SCALED, hinge ESTIMATE |
| Rear board panels, screws, handles, slots | `onyx2_rear.py` | `onyx2-ir3` and `onyx2-module`, stretched to the 445 mm between the rails | SCALED |
| Connectors of the I/O panel and of the DG5 | keyboard, mouse, serial, parallel, SCSI, Ethernet, audio; four 13W3 | owner's guide figures 2-4, 2-7, 3-16 | SCALED |
| Crosstown cable between the modules | corrugated, 24 mm | `onyx2-ir3` | SCALED, route ESTIMATE |
| Power distribution unit, logic unit of the MMSC, cable guide | boxes at the foot and on the left side | owner's guide figures of the rear | SCALED, depth ESTIMATE |

## Inside

| Item | Source | Grade |
|---|---|---|
| Node board: size, processor modules, memory slots, hub | service manual figures 3-19 and 3-20; depth 230 mm on a 403 mm panel | SCALED |
| Midplane of the compute module | figure 3-38 | SCALED |
| GE, RM with TM, KTOWN | figure 3-44 | SCALED |
| DG5 | figure 10-55 | SCALED |
| Power supply, fan trays with nine fans, disk sled | figures 10-40, 10-44, 10-24 | SCALED |
| Component sides of the BaseIO and Crosstown boards | no figure or photo found | ESTIMATE |
| Tracks, small parts and labels of all boards | made up; no part number is printed | ESTIMATE |
| Midplane of the graphics module, bay walls and rails | after the other midplane and the openings in the photos | ESTIMATE |
| Order and direction of the steps | service manual, chapter 10: plastic at the front first, supply and fans out through the front, boards through the rear | SCALED; the distances are ours |

## Left out

Mains cords, the 7.3 m extension lead for keyboard and mouse, serial numbers, the network cable, drive bays' SCSI cabling.
