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
| What | Kind | Source |
|---|---|---|
| Thin node: places of fans, memory, Micro Channel slots, switch adapter, disks, supervisor and daughter card | SCALED | V3 41, 44 (figures 1-10, 1-12), read at 285 x 684; heights ESTIMATE |
| Cover with six captive screws, order of taking apart | seen | V3 169 to 176; PARTS 72 to 76 |
| Switch: tray that slides out of its shell, two supply cards, supervisor card, five fans, board with eight chips under heat sinks | SCALED roughly | PARTS 160 to 164, V3 315, 318 |
| Power unit: three modules and a blank place, foam filter in its bracket | SCALED | PARTS 40, 42; V3 303, 304 |
| Two chess cards, eight chips each | ESTIMATE | PAPER gives sixteen chips to a node on the Micro Channel bus; two cards of eight is from a search summary of Hsu, IEEE Micro 1999. No picture of the card was found: size, board and packages are ESTIMATE |
| Pattern, small parts and colours of every board | ESTIMATE | the manuals have line drawings only |
| 126 million positions a second | MEASURED | PAPER: average of the searches longer than a minute in the match |

## Views beside photographs
| View | Photograph |
|---|---|
| ref_front_a | K `commons-chm-front-1.jpg` (Christina Xu, CC BY 2.0) |
| ref_front_c | K `commons-chm-front-3.jpg` (Anton Chiang, CC BY 2.0) |
| ref_flash | K `commons-chm-front-2.jpg` (Erik Pitti, CC BY 2.0) |
