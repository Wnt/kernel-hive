# NeXTcube N1000A with NeXTdimension: what each modelled item follows

Photographs are for comparison only; nothing of them is in this repository. Short names, all in the local folder `muut/kuvat/nextcube/` unless said otherwise:
**R** = `takaa-1.jpg` (straight rear view of a cube with a NeXTdimension), **N** = `n1000-*.jpg` (a cube taken apart), **D** = `naytto-ColorDisplay_*.jpg` (the 21-inch display, front, rear, plate),
**B** = brochure N6030 (`ohje-n6030.pdf`, `nd-n6030.jpg`), **S** = data sheet 1M4874, 1/92 (`ohje-NeXTdimension.pdf`), **P** = NeXT's French price list, spring 1991 (`ohje-TarifsPrintemps1991.pdf`),
**E** = `ebay-2026-12-22/nextcube/168810372056/`, **V** = `video-frames/next/`, **G** = the museum's own gallery picture `nextstep/gallery/05-nextcube-motherboard.webp`.
MEASURED = a document or a readable print; SCALED = off a photograph with a known size in it; ESTIMATE = neither.

## Which parts belong together

| Item | Decision | Source | Grade |
|---|---|---|---|
| Machine | NeXTcube N1000A, 68040 at 25 MHz, with a NeXTdimension board | P p. 10 lists this set as one configuration: N1000A with NeXTdimension, display N4005, Sound Box N4004, keyboard N8529 | MEASURED |
| Drives | 256 MB optical drive and 1.4 GB hard disk, no floppy drive | P p. 11, the dearest factory cube, N1000A-A08-0GH-32: 32 MB of memory, 8 MB on the NeXTdimension | MEASURED |
| Front | Lower slot open for the optical drive, the narrow floppy place closed by its blank | `living.jpg` | SCALED |
| Not chosen | NeXTcube Turbo: no set with an optical drive found, and too few pictures of its board | | |
| Display | MegaPixel 21-inch Color Display N4005 (Hitachi CM2186A3NE) | plate in D; S lists N4005 for the NeXTdimension; P p. 10 sells them as one set | MEASURED |
| Sound Box, keyboard, mouse | N4004 and the first generation, before ADB: the same models as in `next/model.py`, see `next/sources.md` | P p. 10; the display carries no sound sockets, so S asks for a separate Sound Box | MEASURED |
| Arrangement | Cube at the display's right and a little behind | B, picture of the whole set | SCALED |
| Sound Box at the left | | none shows it with this display | ESTIMATE |

NEXTSTEP 3.3 with the NeXTdimension is NOT proven: support began with Release 2.1 (S), and the release notes and the installation book of 3.3 do not name the board.
The museum's station `nextstep` is an emulated NeXTstation Color (32 MB, 4096 colours, 1120 x 832): another machine than the one modelled here.

## Cube

| Item | Modelled | Source | Grade |
|---|---|---|---|
| Size | 305 x 305 x 305 mm, one foot | NeXT's data sheet | MEASURED |
| Fins | Seven, 3 mm at 14.83 mm, in a band 104 to 201 mm from the front | `edesta.jpg`, E/06 | SCALED; depth of the groove, 8 mm, ESTIMATE |
| Front grille | 151 x 145 mm, 20 ribs at 7.06 mm, 3 x 12 air slots, eject hole | E/03, E/05, `living.jpg` | SCALED; section of a rib ESTIMATE |
| Rear | Four board places, 19 ribs, 17 rows of slots, printed field, inlet, four hexagon-socket screws | R, squared up at 5 pixels a millimetre | SCALED |
| Prints | Wording and places; the serial number strip is blank | R, E/09 | MEASURED (wording) |
| Connectors, 040 board | DSP DA-15, serial B and A, SCSI, printer DE-9, RJ45, BNC, monitor DB-19 | R, G | SCALED |
| Connectors, NeXTdimension | DE-9, S-Video and RCA out; S-Video and two RCA in; 13W3. The brochure's early board has another order | R | SCALED |
| Depth of the socket strips behind the cover | 8 mm | R | ESTIMATE |

## Display N4005

| Item | Modelled | Source | Grade |
|---|---|---|---|
| Size | 480 wide, 476 high, 517 mm deep | data sheet; given to the whole mm | MEASURED |
| Picture | 379.3 x 281.8 mm: 1120 x 832 at 75 dots an inch, ratio 1.346 | S (resolution and pitch) | MEASURED |
| Front, seam, opening | through a camera fitted to one photograph | `muut/kuvat/next/naytto-vari-edesta-viistosti-05.jpg`, D front | SCALED |
| Front box 168 mm deep, rear box, its width and height, top slits, neck and saddle of the foot, curve of the glass | the fit leaves width and depth of the rear box open | D | ESTIMATE |
| Plate, side plate, controls, rocker | wording and places; date and serial fields blank | D rear, D front | MEASURED (wording) |
| Vents on the rear box | none, as no picture shows any | | ESTIMATE |
| Cables | plugs as photographed, routes free | N, D | ESTIMATE (routes) |

## Inside

| Item | Modelled | Source | Grade |
|---|---|---|---|
| Order of opening | Cover with the fan, boards, cage with drives and supply, backplane. It follows photographs and films of machines being taken apart; NeXT's own service guide was not found | N, V | SCALED |
| Rear cover, inside | Bare casting, fan of 120 mm with a guard, bright strips over the empty places | V/case | SCALED; thickness of the fan ESTIMATE |
| 68040 board | Every larger chip, socket, header and can at its place; markings that can be read | G, square-on | SCALED; heights ESTIMATE |
| Its solder side | Feet of the known parts; the words "© 1990 NeXT INC, MADE IN USA, PN-1698.AE" | V/pcb | words MEASURED, the rest ESTIMATE |
| Its memory | 8 of 16 modules, 4 MB each | P (32 MB); how they are spread ESTIMATE | |
| NeXTdimension | Places from the brochure's picture, flattened on the corners of the board (4 to 6 mm); i860, Brooktree Bt463, 32 video memory chips on edge, 8 modules, three Philips chips, stiffener | B, `nd-kevra-1.jpg` | SCALED; heights and small parts ESTIMATE |
| Colour of its mask | Dark brown, as in the later small picture; the brochure's early board is tan | `nd-kevra-1.jpg`, `nd-kevra-2.jpg` | ESTIMATE |
| Compression chip | Left out, its holes empty: S says it was not delivered, and `nd-kevra-1.jpg` shows none. The brochure shows one | S | MEASURED (absence); the holes ESTIMATE |
| Its solder side | Feet of the known parts | none | ESTIMATE |
| Backplane | Long bare board with four places and a plug for the supply | N cubless | SCALED; height, sockets ESTIMATE |
| Supply | Sony CR-61C, NeXT part 983: plate, inlet, holes over the rear end, coiled lead for the fan | E/10, N | wording MEASURED; depth ESTIMATE |
| Hard disk | Seagate ST41200N in the upper bay, green board over its rear end, front plate with a V | N, "Internal_ST41200N" | SCALED; small parts of the green board ESTIMATE |
| Is it NeXT's 1.4 GB disk? | Not proven. The price list and B name the size (1.4 GB formatted) but no maker. The photographed disk was put into that cube by its owner, and its type number suggests a smaller disk | | ESTIMATE |
| Fan lead | Coiled lead on the supply; the plug is shown free once the cover is off | E/10, N | ESTIMATE (route) |
| Optical drive | Lower bay; rear end as photographed | N "fan-removed" | SCALED; body plain, depth ESTIMATE |
| Ribbons | Grey 50-way for the disk, black for the optical drive | N, E/10 | routes and header places ESTIMATE |
| Cage | Walls, roof, shelves, bright sheet | V/internals, E/10 | ESTIMATE in its details |
| Shell inside | Bare casting, ribs, black slotted guides, screw bosses | V/case, N | SCALED by eye |
