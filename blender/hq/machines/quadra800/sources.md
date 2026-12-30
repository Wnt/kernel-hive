# Macintosh Quadra 800 desk set: sources

Photos E = `ref/ebay-2026-12-22/quadra-800/` (local comparison only). E-disp = 318941758321 (M1298), E-kbd = 920223338756 (M3501, M2706),
E-800 = 355434090906 (loose Quadra 800 front panel), E-840 = 307270227961 (Quadra 840AV: same case, other badge and other ports).
DN = Apple Developer Note "Macintosh Centris 610, Centris 650 and Quadra 800" (macdat.net, developer_notes/macintosh_quadra800_centris610_650.pdf).
SS = Apple Service Source "Quadra 800/WS 80" (macdat.net, servicesource/quadra_800-ws80.pdf). G = `spa/public/posters/macos753/gallery/01-q8002.webp`
(GeneralFreddy, CC BY 4.0); GA = `spa/public/posters/aux/gallery/03` (an 840AV with its original bezels, M1298, M3501, M2706).
Display: the seven E-disp photos were solved together as cameras (least squares, width 406 and depth 447 mm given; residuals mostly under 9 px of 1600).
V = `ref/video-frames/quadra800/` (local comparison only): frames of real Quadra 800s, named by file below. Requests 158 and 159 were answered in part:
V/ports/q800-takaa-suoraan (rear straight on, board out, hands in front), V/vents/q800-takaritila-lahelta and V/ports/q800-takalevy-lahelta (openings and icons,
4K), V/ports/q800-takaa-viistosta (lower ports in place, 480p). Still PENDING: an unobstructed rear and close-ups of the 800's own connectors.
Frames of the Power Macintosh 8100 in the same folder show other video ports and prove nothing for the 800.
The rear panel drawing in SS shows the 840AV order of ports and was not used; the logic board drawing in SS (661-1676) agrees with DN Fig 1-6.

## Quadra 800

| item | modelled | source | grade |
|---|---|---|---|
| Case | 196 W x 360 H x 396 D mm | SS Physical 11 | MEASURED |
| Drive bezels | 166.00 x 50.2, edge 5.00 thick, front bowed 6 mm in the middle, corner 2.5, edge 1.25 | DN Foldouts 5 and 6 | MEASURED |
| CD slot (caddy) | 133 x 11.2 inside, ends flare to 145, lower edge 21.6 from the bottom, 2 mm hole at 13.97 / 9.13 for a paper clip; dust door nearly in the case colour closes it; thumb hollow runs out at the door | DN Foldout 6; V/case/q800-etu-ylaosa, V/drives/applecd300i-luukku | MEASURED; flare and thumb hollow SCALED; door emblem simplified |
| Floppy slot (auto-inject) | 93 x 7 inside, ends flare to 112, scoop below, paper-clip hole in the right flare; no flap, one looks into the drive | DN Fig 1-5; V/case/q800-etu-ylaosa | SCALED |
| Lower panel, right strip | 195 high panel; strip 30 wide, set back 8 | E-840/01 rectified, E-800/01 | SCALED |
| Dust door, `door_cd` | swings inwards on its upper edge when a caddy is pushed in | open slot with a caddy in it: V/case/q800-etu-cd, V/drives/applecd300i-luukku | seen; hinge, 86 degrees and 0.4 s ESTIMATE |
| Behind the dust door | dark throat 60 deep, five metal fingers in the floor, a guide on each side | V/drives/pm8100-asemat-edesta (same drive without its bezel) | fingers SCALED by eye, depth ESTIMATE |
| Drive lamps | none: both small holes stay dark with the machine on and a caddy going in; the hole of the later AppleCD 300i Plus in the same place is for a paper clip | V/case/q800-etu-cd and q800-etu-valo; AppleCD 300i Plus manual 1994 (vintageapple.org), "Problems using CD-ROM discs" | seen |
| Power LED, two buttons | `lamp_power`, green when lit (V/case/q800-etu-cd), dark hole when off (q800-etu-ylaosa), 287 high; interrupt 69, reset 45 high, 6 mm in 11 mm rings | G, E-800/01, DN Fig 1-5 | SCALED; button marks ESTIMATE |
| Badge | rainbow apple about 0.41 of the word's width in height; words 25.4 and 23.1 wide, baselines 5.6 apart; the apple is drawn flat, the original is a moulded inlay | E-800/01 (sizes, spacing), E-840/02 (outlines), V/logos/q800-kilpi | SCALED, traced |
| Cover | 1 mm sheet, y 17 to 372; 4 bulges 60 wide, 14 deep, 139 high; folded rear edge 9 mm deep (depth ESTIMATE) | E-840/12, 08, 09; V/internals/q800-kuori-tyhja | SCALED, bulge depth ESTIMATE |
| Side louvres | 9 rows x 27 slots, 9.6 x 1.6, pitch 12.4 x 6.06 | E-840/12 counted | SCALED |
| Top dish and holes | 144 x 94 oval, holes 2.8 mm in a smile | E-840/05 rectified; present on the 800 in V/internals/q800-kuori-irti | SCALED, dish depth ESTIMATE |
| Rear order of ports | power, video DA-15F, SCSI DB-25F, Ethernet AAUI-14, printer DIN-8, modem DIN-8, ADB DIN-4 x 2, sound out, sound in | DN p. 8 Fig 1-6; icons top to bottom in V/ports/q800-takaa-suoraan and V/vents/q800-takaritila-lahelta | proved |
| Port positions | centres 279.5, 250.5, 201.5, 156.5, 129, 110, 92, 73.6, 56, 40 above the case bottom | DN Fig 1-6 rectified; agree with V/ports/q800-takaa-suoraan within about 3 mm | SCALED |
| Port openings | plain rounded rectangles 40.4, 53.8 and 29 high for video, SCSI and Ethernet (DN draws contoured ones, the made panel has none); round on one side and square on the other for the DINs | V/ports/q800-takaa-suoraan, q800-takalevy-lahelta | SCALED |
| Connector faces | light inserts in bright rings, bright surround of the Ethernet socket | colours V/ports/q800-takaa-viistosta (480p), pins from the connector standards | colours SCALED, pins ESTIMATE; PENDING 159 |
| Port icons, twice (beside the ports, on the case side) | power, video, SCSI, Ethernet, printer, modem, ADB x 2, speaker, microphone | V/ports/q800-takalevy-lahelta, V/vents/q800-takaritila-lahelta | presence and places proved for the upper ones on the side, the lower ones there ESTIMATE |
| Mains inlet C14, monitor outlet C13 | side by side, 20.8 x 27.8 and 25.6 x 33.2 openings, light grey bodies, near-white outlet face in a dark gap, earth to the right | DN Fig 1-6; V/ports/q800-takaa-suoraan | SCALED |
| Grille | 19 bowed bars, 18 openings, pitch 7.9, four upright ribs (DN draws 13 openings, the made panel has 18); the lowest 5 closed; bars and ribs in the plastic of the case to their full depth, the slotted sheet of the power supply behind them | V/ports/q800-takaa-suoraan, V/vents/q800-takaritila-lahelta counted | SCALED; number of closed ones ESTIMATE |
| NuBus / PDS covers | three, 77 x 17 in raised frames with a finger scoop | DN Fig 1-6, V/ports/q800-takaa-viistosta | SCALED |
| Lock slots, blank label recess | 7 x 2.6, 6.5 x 22; 22 x 69 | DN Fig 1-6, E-840/10 | SCALED |
| Thumbscrews | four, captive | SS Cover, E-840/09 | SCALED |
| Rating label | 117.5 x 47.5, M1206 / BCGM1206, 825-1841-A, approval marks in simplified form, no serial | V/ports/q800-takaa-suoraan, q800-takakilpi-ja-lukko | SCALED |
| Feet, underside | four discs 70 across, open wheels with eight spokes and a hub (drawn, not cut); long ribs and round vent of the floor | V/case/q800-pohja-jalat | SCALED |

## Macintosh 16 inch Color Display (shared/apple_16_display.py)

| item | modelled | source | grade |
|---|---|---|---|
| Overall | 406 W x 419 H x 447 D mm | support.apple.com/112042 | MEASURED |
| Front moulding | 369 high, 94 deep, bowed sideways 19.4 over its width, verticals straight | E-disp/01 to 07 solved | SCALED |
| Tube | cylinder of radius 940 mm, straight up and down; picture 320 x 236 | curve of the picture's top and bottom edges in E-disp/01 | SCALED |
| Rear box | 350 to 360 wide, 264 high, rear bowed 21 | E-disp/04 to 07 | SCALED |
| Cooling grooves | flanks 9 open, 6 blind, 9 open; rear 9; top 33 | counted E-disp/05, 06, 07 | SCALED |
| Controls | two swellings in the chin's own skin (contrast, brightness) that run out to nothing and dip below its lower edge, wheels behind them, power bar, LED bar (`lamp_monitor`, green when lit), rainbow apple | E-disp/01 (lit), 02, 03 | SCALED, height of the swellings ESTIMATE |
| Mains inlet | C14 upright, earth to the right, screw, wave mark | E-disp/06 | SCALED |
| Video lead | fixed, 9 mm, leaves through a split cover; DA-15 male plug with long thumbscrews | E-disp/06, 02 | SCALED |
| Rating label | 151 x 92, M1298 | E-disp/06, 08 | SCALED |
| Mains lead of the computer | ends in a plug on the desk; US pattern chosen | - | ESTIMATE |
| Upright sticker | month of manufacture; bars that hold no number, the number itself left out | E-disp/08 | SCALED |
| Base | round 266 mm, rear box 204 wide; front segment with microphone and headphone marks | E-disp/03, 01, 05, 06 | SCALED, heights ESTIMATE |
| Underside | five rubber pads, openings, clips and a pale label, flat | E-disp/03 | SCALED; the swivel dish itself ESTIMATE |
| Base sockets | rear: 3.5 mm, mini-DIN, 3.5 mm; one mini-DIN on each side | E-disp/04, 05, 06 | count proved, pins ESTIMATE |

## Apple Extended Keyboard II and ADB Mouse II (shared/apple_ext2_input.py)

| item | modelled | source | grade |
|---|---|---|---|
| Keyboard | 474 W x 195 D x 41 H mm, 19 at the front | support.apple.com specification | MEASURED |
| Key layout | 105 keys, 19.05 pitch, groups placed | E-kbd/01 rectified | SCALED |
| Legends | condensed oblique (Univers 57 Oblique on the original), size and weight compared with the photo | E-kbd/01, 02 | drawn, near font |
| Apple mark, lock lights, power key | `lamp_num`, `lamp_caps`, `lamp_scroll`: green when lit (parts list of ifixit.com, teardown 42138), exact shade ESTIMATE | E-kbd/01 to 04 | SCALED |
| Bus sockets | one mini-DIN-4 at each end near the rear | E-kbd/07, GA | SCALED, height and recess ESTIMATE |
| Leads | coiled keyboard lead, straight mouse lead, plug 11 mm wide with ribs and bus mark | E-kbd/05, 09, 10 | SCALED |
| Mouse | 108 x 63 x 32 mm, button seam 32 from the front | Computer History Museum catalogue; E-kbd/05, 06 | MEASURED, form SCALED |

## Inside

Short names: V = `ref/video-frames/quadra800` (frames named `q800-*` show a Quadra 800); 8100 and 840AV = frames of the sister models, which share the case;
SM = Apple Service Source, Macintosh Quadra 800/WS 80 (https://www.macdat.net/files/pdf/apple/servicesource/quadra_800-ws80.pdf).
The sister models were used for the case, the chassis, the board guard and the loudspeaker only, never for the board.
The board photo was squared up; `layout.py` keeps the places in millimetres from the board's lower rear corner.

| Item | Modelled | Source | Status |
|---|---|---|---|
| Logic board | 820-0380-A, 304.5 x 270 mm, chips, sockets, connectors and slots | V/pcb/q800-emolevy-suoraan and -lahelta; parts named after SM | SCALED; heights ESTIMATE; tracks invented; chips whose marking cannot be read are blank |
| Solder side | pins under the connectors, holes, a few small parts | places from the front; look from V/pcb/pm8100-emolevyn-takapuoli | ESTIMATE |
| Rear connectors | the ones of the closed model, joined to the board; they lie within 2 mm of the board photo | as the closed model | SCALED |
| Processor and heat sink | 68040 in a pin-grid socket, black pin heat sink with a light wire clip | V/pcb/q800-emolevy-lahelta; bare chip with remains of paste V/pcb/q800-emolevy-ja-kuori | SCALED; pins and the socket under the chip ESTIMATE |
| Memory | 8 MB soldered, four empty 72-pin sockets, two video memory sockets, ROM soldered | board photo, SM | SCALED |
| Battery | half-size AA lithium cell in a holder at BT1 | missing in the photo; type from SM | ESTIMATE |
| Board guard | plastic frame with four windows, clips and one screw | V/pcb 8100 and 840AV, SM; screw hole from the board photo | SCALED by eye, about 5 mm |
| Reset and interrupt actuator | plastic piece between front buttons and board switches | SM drawing | form ESTIMATE |
| Chassis | one light grey plastic frame (not steel): cage, partition with 12 slots a row, two gussets and a fan guard of three arms and three rings, shelves with a springy tongue between two cuts, slanting strip | V/drives, V/internals q800-runko-*; 8100 for the left wall | SCALED by eye, about 5 mm |
| Lining of the base, springs, sheet in the rear cover | bare metal | V/internals q800-runko-tyhja, V/ports q800-takalevy | SCALED by eye |
| Power supply | 127 x 151 x 171 mm box (its left edge 16 mm inside the case, from the rear view 8100-kuoret-pois-takaa), lying slots in 8 columns, 13 rows and 6 more beside the sockets, labels of the Delta SMP-220DB without its numbers | V/internals q800-virtalahde-*, 8100 virtalahteen-kilpi | SCALED; back of the box ESTIMATE |
| Inside of the supply | three boards: main one opposite the fan, one with two 820 uF capacitors at the bottom, a small one in front; two copper chokes, mains choke, X2 capacitor, transformer, coolers, earth wire | V/internals q800-virtalahde-auki | kinds as in the photo, places ESTIMATE |
| Fan | 120 mm Sanyo Denki, seven blades | V/internals q800-virtalahteen-tuuletin | SCALED |
| Loudspeaker and housing | 78 mm square frame, cone with a domed cap, plastic housing with a latch | 8100-kaiutin, V/drives q800-asemakehikko | SCALED by eye |
| Floppy drive and carrier | 1.4 MB SuperDrive; mouth with two rails, lugs with rollers, metal bar, small capacitors and board edge | V/drives q800-asemakehikko, -levykeaseman-kehikko | front SCALED, underside ESTIMATE |
| Hard disk and carrier | 3.5-inch SCSI disk with a domed lid; make not known | V/drives q800-asemakehikko | front SCALED, rear and underside ESTIMATE |
| CD-ROM drive | AppleCD 300i box, dust door over a dark recess with metal fingers, two laser labels at the rear right of the lid | V/internals q800-kuori-irti, V/drives applecd300i-*, 8100 frames | SCALED; rear connectors ESTIMATE |
| SCSI and floppy cables | 50 wires with three plugs, 20 wires with two | V/internals, V/drives; plugs on the board from the board photo | route ESTIMATE |
| Supply cables | board cable to a ten-way and a four-way plug; drive leads with two ferrites | V/cables q800-virtajohdot, V/internals q800-virtalahde-pistoke | colours SCALED, route ESTIMATE |
| Order of taking apart | cover, loudspeaker, drives, cables, brace and supply, board, rear cover | SM, "Take Apart" | follows the manual |
| Dark sheets behind louvres, speaker holes, lock slots and light hole | not in the real machine; they keep the closed and the open file alike | - | stand-in |
