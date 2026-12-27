# IBM Deep Blue, the 1997 match machine: sources and sizes

Left and right as seen from the front. Millimetres. The set is two RS/6000 SP frames of IBM's 2.01 m generation. The left one is modelled on the frame at the
Computer History Museum (CHM); the right one is the same frame with the nodes that remain. Pictures and manuals are references only and are not in the repo.
K = `muut/kuvat/deepblue/` of the work folder; notes on each picture: `ref-deepblue/LAHTEET.md`.

IBM's manuals: PLAN = planning guide volume 1 (`ohje-sp_site_planning_old.pdf`), V1 to V3 = installation, maintenance and service volumes (`ohje-sp_mim_v1..3.pdf`),
PARTS = parts catalogue GA22-7378 (`ohje-sp_mim_v4.pdf`). Page = page of the PDF. PAPER = Campbell, Hoane, Hsu, "Deep Blue", Artificial Intelligence 134 (2002).

## Sizes and places
| What | Value | Kind | Source |
|---|---|---|---|
| Frame with covers and skirts | 915 x 1118 x 2007 (W x D x H) | MEASURED | PLAN 364 |
| Frame without covers, spacing of two frames | 712 x 915, 1118 from middle to middle | MEASURED | PLAN 367, 359 |
| Which frame generation | 2.01 m: door with a groove, separate deep skirts | seen | PARTS 32 to 38 against CHM's frame |
| Door face, bevel, side covers | 686 wide, bevels to 734, covers 784 over all | SCALED | solved from front-1 and front-3 together, 1 to 3 px |
| Door foot 405, skirt 25 to 343, skirt front 105 before the frame, joint with the side skirts at the plane of the frame | | SCALED | same; the depths are the weakest numbers (about 20 mm) |
| Door perforation | round holes, 4.76 between rows, staggered; hole 3 | SCALED | spectrum of front-2 |
| Marks, both oval plates, hinges and lock plates behind the mesh | deepblue_layout.py | SCALED | front-1, 2, 3 |
| Lettering RS/6000 SP | Bodoni, set tight | near match | front-2 |
| Label strip | grey blocks, too small to read; no wording is invented | seen | front-2; the museum's barcode is left out |
| Main power switch box, dark red, on the front left of the skirt | 130 x 140 x 44 | SCALED | front-1; PARTS 46, V3 fig. 1-1. The window for its lamp: PARTS 46 only |
| Rear door | shallow point, plain borders, oval plate, foot at 40 | SCALED | PARTS 34 (its proportions beside the front door's) |
| Rear door: perforated fields | | ESTIMATE | cooling air must leave through it; no photograph |
| Rear door: beige | | SECOND HAND | a search summary of the Smithsonian's text; its page was not opened |
| Colours of door, skirt, box | near black, slate blue, dark red | seen | front-1, 2, 3 |
| Eight drawers of 177.8, switch of 2 units, power unit of 6 | | MEASURED | V1 (thin node), V3 fig. 1-1 |
| Thirty nodes: 28 at 120 MHz (thin), 2 at 135 MHz (wide) | | MEASURED | PAPER; PLAN 368 for the sizes 285 x 158 x 684 and 572 x 175 x 670 |
| Left frame: sixteen thin nodes | | seen | two rows of eight handles in front-1 and front-3 |
| Right frame: twelve thin, two wide | | inferred | thirty nodes are exactly sixteen drawers. The two lowest drawers being the wide ones: ESTIMATE |
| Which frame stood left | | ESTIMATE | no open picture of both together |
| Faces and backs of the nodes | | SCALED | V3 169, 190; colours ESTIMATE |
| Face and back of switch, back of power unit | | SCALED | PARTS 160 to 164, V3 38; colours ESTIMATE |
| Cables behind | | ends seen, ways and colours ESTIMATE | V3 35, 78, 169 |

## Lamps and parts that open
| What | Lit means | Source |
|---|---|---|
| nodes_power (green, one on each node) | the node runs | V2 tables 1-1, 1-2; both lenses seen beside the handles in front-2 |
| nodes_environment (yellow, below it) | a fault of temperature, fan or voltage; dark when all is well | same |
| switch_power, switch_environment | the same pair on the switch | V2, V3 fig. 1-1; place SCALED from PARTS 164 |
| mains_power (green) | mains on, window on the red box | PARTS 46; colour ESTIMATE |
| frame_supply (three green, rear) | 48 volts and supervisor supply | V2, frame supervisor card; places ESTIMATE |
| frame_fault (seven yellow, rear) | supervisor bus or control workstation has lost contact; dark when all is well | V2, same card |
| Front doors | hinges at the right, lock at the left | PARTS 32; hinges seen in front-1, 2 |
| Rear doors | hinges on the right as seen from behind | PARTS 34 |
Opening angle of 112 degrees and the time: ESTIMATE.

## Inside
No photograph of an open node or switch of Deep Blue was found, so those parts follow IBM's exploded views of exactly these models, and photographs and
drawings of sister parts of the RS/6000 family. K files named `sisar-` come from the RS/6000 pages of ardent-tool.com. DBCHIP = `ohje-hotchips10.pdf`, the talk on
the chess chip at Hot Chips 10. Tables of every board: deepblue_inlay.py.

| What | Kind | Source |
|---|---|---|
| Thin node: places of fans, memory, Micro Channel slots, switch adapter, disks, supervisor and power card | SCALED | V3 41, 44 (figures 1-10, 1-12), read at 285 x 684; heights ESTIMATE |
| Its sheet metal: fan brackets, card guide with slotted fingers, isolators of fan 3, disk bracket, breaker with lamp card, card holders under the cover | seen | PARTS 72, 74, 76 (assemblies 26, 27) |
| System board: all chips, connectors and their numbers | SCALED | K `sisar-397-planar.gif`, the board of the RS/6000 7012-397. It has the same P2SC processor, connector numbers and memory places as V3 44, so it stands in for the node's own board; small parts ESTIMATE |
| Processor: P2SC at 120 MHz under a tall block of fins | seen | PAPER; PARTS 72; size of the fins ESTIMATE |
| Memory card: eight leaning modules, three controllers | seen | PARTS 74 item 6; K `sisar-muisti-s5.gif`. Two cards in the node: ESTIMATE |
| Disks, flat cable and supply | seen | PARTS 74 items 4, 7, 10; the drives are plain 3.5 inch drives with blank labels |
| Supervisor card and its power card: connectors, blocks of fins, posts | SCALED | V3 44; PARTS 72 items 7, 9, 12; small chips ESTIMATE |
| Ways of the leads in the node | ends seen, ways and colours ESTIMATE | PARTS 72, 74 |
| Switch adapter: round cooler, two square modules, tall chip | seen | PARTS 74 item 9; the rest ESTIMATE |
| Two chess cards, eight chips each | seen in a block diagram | DBCHIP page 8: two boards beside one P2SC; PAPER: sixteen chips to a node, on the Micro Channel bus |
| Form of the chess card: length, holder, contacts, bracket, green and white print | sister part | K `sisar-foto-gxt2-etu.jpg`, `sisar-foto-gxt-etu.jpg`, `sisar-foto-scsi44-etu.jpg`, `sisar-foto-9k-taka.jpg`: long Micro Channel cards of the RS/6000 |
| Parts, print and tracks of the chess card | seen on an earlier card | FILM, see "Chess card" below. The die of the 1997 chip is 14 x 14 (DBCHIP 18; CHM photograph of it); no picture of a card of 1997 was found |
| Switch: board with eight finned chips in a chevron, 34 cable connectors, three edge connectors, air baffle, two power cards, supervisor card, five fans on shock mounts, harness | SCALED | PARTS 160 to 164, V3 315, 318; small parts ESTIMATE |
| Power unit: three modules with round grille, handle, breaker, two thumbscrews; blank fourth place; foam filter in its bracket | SCALED | PARTS 40, 42; V3 303 to 306 |
| Bus bars and the blind connector behind a module, louvres of its side | ESTIMATE | hidden in every drawing |
| Colours: boards, contacts, brackets, sheet metal | sister parts | the photographs above; R `sisus-kehikot-3.jpg`, `sisus-muisti-1.jpg`, `sisus-emolevy-2.jpg` (R = `muut/kuvat/rs6000/`) |
| Labels | left blank | nothing could be read or seen |
| 126 million positions a second | MEASURED | PAPER: average of the searches longer than a minute in the match |

### Chess card
FILM = IBM Research's own film of Deep Blue, YouTube KFSVZlkHHmM, about 2:00: a hand-held chess card, and the open frame. The frames are references only; everything is
drawn anew in deepblue_incard.py. **The filmed card is of the first generation, from 1995. The machine of the 1997 match had a later chip, and no picture of its card was
found, so the look of the 1997 card is still ESTIMATE.** Scale: 21 contacts of the socketed chip on 1.27, 14 pins of the packages on 2.54; about 1 mm.

| Part | Basis | From |
|---|---|---|
| Height of the card, 113 without the contacts | kept | the film gives 112 |
| Length, holder, bracket, contacts | sister part, as before | outside the frames of the film |
| Chess chips U2, U3, U8, U11, U12: ceramic package 35.6 square, 14 pins a side, gold lid 21.8, their places | SCALED | FILM. The codes on the lid are grey rows only |
| The other three packages and the headers beside them | ESTIMATE | the same steps continued; DBCHIP page 8 gives eight chips to a board |
| Socketed chip in its brown frame, blank label | SCALED | FILM. The handwriting on the label is left out |
| Delay module with seven legs a side, 16 MHz oscillator, resistor networks RN1 and RN3, small outline chips from U6 to U21, headers, loose resistor | SCALED | FILM; heights 1 to 2 mm uncertain |
| Card's name and numbers of parts | seen | FILM; only what can be read. The name may start with more letters outside the picture |
| Tracks between the packages | drawn after FILM | their number and bends are simplified, the vias are placed at random |
| Everything from U9 to the bracket, tracks at that end, solder side | ESTIMATE | outside the frames |

### Faces of the nodes
FILM also shows the open frame from the front. Its nodes are the thin ones of V3 figure 3-3: a large and a small screw at each side, handle in the middle, breaker at the top
right. The open model therefore has round holes in shifted rows (pitch 6.3, SCALED), a bright knob at the breaker, and dim parts behind the holes (ESTIMATE). The closed model
keeps its square holes and grey knob. Wide nodes are not in the film and keep the older face.

## Rear
The open model draws the rear, the cables and the empty place of the node in more detail than the closed one (deepblue_inrear.py, deepblue_inrart.py). SISTER = photographs of a
later IBM SP frame on kiwigeek.com, K `sisar-sp-img-*.jpg`: the same kind of frame, but with POWER3 nodes and, by its photographs, an SP Switch2. Its nodes, boards, disks and switch board are other
parts and were not copied. Its labels, numbers and handwriting are left out.

| What | Kind | Source |
|---|---|---|
| Switch bulkhead: J2, J1, 32 upright data jacks J3 to J34, J35, one row of hexagonal holes above; which jack serves which node | seen | V1 60 (figure 2-16) |
| Rear of the thin node, rear of the wide node, rear of the power unit with its connectors | SCALED | V3 169 (figure 3-2), V3 figure 3-18, V3 38 (figure 1-7); depth of plugs, posts and screws ESTIMATE |
| Shelf that stands out behind every drawer | seen | V3 35 (figure 1-4) |
| Its rounded corners, black toothed trim, rows of slots with ties | SISTER | 6394, 6399, 5779, 5780; number of slots ESTIMATE |
| Side on which the data cables of a node go down | seen | V3 78, 79 (figure 1-50, table 1-6) |
| Cables bundled and tied, a plate for hook-and-loop bands, straps on top of the power unit | seen | V1 (cable steps), PARTS 28, 29; V3 35 |
| Look of the cables: thick, black, soft bends, white ties, grey bands, white and lilac sleeves, paper tags | SISTER | 6397, 6399, 5636, 5777 to 5782. Tags carry grey rows only |
| Square blue-grey hoods with a pale latch; ribbed black hoods with two thumbscrews | SISTER | 5636, 5782; IBM's text only says that the data plugs seat with a click. ESTIMATE that the 1997 plugs looked the same |
| Black switch box on each 48 volt lead under the shelf | SISTER, presence ESTIMATE | 5777 to 5779. V2 and V3 say that some 48 volt cables have breakers in line, not which |
| Two leads to one hood at the power unit, exact ways and lengths of all cables | ESTIMATE | no drawing or photograph of the 1997 frame shows them |
| Strips with round holes, plated strip with rivets and woven gasket round the nodes | seen, form SISTER | PARTS 28, 29 (mounting angles); 5777, 5780 |
| Yellow label on the ledge under the power unit | SISTER, presence ESTIMATE | 5782, 5783; its print is only rows of dots |
| Empty place: bright floor with raised fields, runner, double lip, latch | SISTER | 5627, 5630; ESTIMATE for the shelf of the thin nodes |
| Bright plated finish with faint streaks | SISTER | 5627, 5631, 6405 |
| Bulkhead of the switch checked against a second film of a later SP frame | kept as in V1 figure 2-16 | YouTube vh23SPTpjo4, whose caption calls its switch an SP Switch, not Switch2. It has the same connectors, but prints J numbers above the jacks and has two lamps by the small connector; IBM's figure prints them below and shows no lamps |
| Left out: striped tape on the node, perforated covers with bent levers, fields of hexagonal holes in the power unit | - | on the sister frame only. V1 to V4 do not mention the tape; V3 figures 1-7 and 3-3 show other faces |

## Views beside photographs
| View | Photograph |
|---|---|
| ref_front_a | K `commons-chm-front-1.jpg` (Christina Xu, CC BY 2.0) |
| ref_front_c | K `commons-chm-front-3.jpg` (Anton Chiang, CC BY 2.0) |
| ref_flash | K `commons-chm-front-2.jpg` (Erik Pitti, CC BY 2.0) |
