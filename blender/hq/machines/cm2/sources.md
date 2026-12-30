# cm2: Connection Machine CM-2, sources and measures

Pictures are private references for comparison; none is in the repository, everything printed is drawn. Page, author and licence of each are in
`ref-cm2/LAHTEET.md` of the work folder; below only the file names.

**What it is.** A CM-2 (Thinking Machines, 1987) of full size: 65 536 processors, eight cubes in four towers. The CM-1 of 1986 stands in the
same case (the designer's page says so), so CM-1 photos and the CM-1 record of the Computer History Museum count for the outside.
Left out: the front end computer (Symbolics 3600, VAX or Sun-4) and the DataVault disk cabinet, which stand beside it in the maker's pictures.

**Cameras** were solved for `commons-cma30.jpg` and `commons-cma51.jpg` together (corners within 4 to 5 px of 2350) and, by itself, for the
maker's photo `thiel-CM2-BWc_1024w.jpg` (3 px of 1024). The two agree on the door, the gaps and the lower edge within about 5 mm.

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Width, depth, height | 1473 x 1448 x 1575 | catalogue X1124.93 of the Computer History Museum: 58 x 57 x 62 in (CM-1) | MEASURED |
| Doors, side covers | 660 x 663 and 658 x 663 | the three cameras | SCALED |
| Thickness of doors and covers | 19 | `thiel-cm-2_eggcrateTopGrating...` | ESTIMATE |
| Channel at the front, at the side | 108, 90 | the cameras | SCALED |
| Band between the cubes | 108 high, fins 74 behind the doors | `commons-cma30.jpg`, `-cma51.jpg` | SCALED |
| Fins in the band | 22 leaning pairs to a side | same, `thiel-KnucklesGrating...` | SCALED, about |
| Fins in the channels | 9, 13 apart, joint at the band | same | SCALED; cross ties ESTIMATE in number and place |
| Slotted cap, bar over the channel | two rows of ten slots | `commons-cma30.jpg` | SEEN there; on the side with the control panel ESTIMATE |
| Which side is the rear | the one without a control panel | `commons-cma30.jpg` shows no panel, the maker's photo shows one | INFERRED |
| Control panel | 75 x 145, middle at 1204 | proportions `thiel-cm-2_frontPanel...`, height the maker's photo | SCALED |
| STOP button | 49 x 71 plate, middle at 971 | `thiel-frontPanel-StopButton...` | SCALED; the small lines over and under STOP cannot be read and are bars |
| Key locks | one in the channel wall for each door | `commons-cma30.jpg`, `-cma51.jpg` | SCALED; at the front ESTIMATE |
| Gratings on the tops | square cells of 14 | `thiel-cm-2_eggcrateTopGrating...` | SEEN; cell size ESTIMATE |
| Base | 590 to the sides, 640 to the front, perforated | cameras, maker's photo | SCALED; casters after the maker's section |
| Side channel | plain recessed sheet | `commons-cma30.jpg`, in deep shade | ESTIMATE |

| View | Photo |
|---|---|
| ref_a | `commons-cma30.jpg` |
| ref_b | `commons-cma51.jpg` |
| ref_tmc | `thiel-CM2-BWc_1024w.jpg`; aimed by eye, as that picture is cropped off centre |

## Lamps

- Number: "there is one light for every sixteen physical processors" (Connection Machine Model CM-2 Technical Summary, version 6.0): 4096 on a machine of 65 536.
  `trmm-32907926133.jpg` shows 32 red LEDs on the front edge of each processor board and a card rail marked CM8 to CM15, I/O1, one unread, UC0, I/O0, CM7 to CM0: 16 boards, so 512 LEDs behind each of the eight doors.
- Place: 12.7 mm apart down the board, boards 20.32 mm apart, four other slots between the two blocks of eight (`trmm-33337079670.jpg`, with a tape measure). The maker's photo of a running machine shows the same 2 x 8 columns; columns and rows fit it within 1.3 px.
- The LEDs sit on the boards behind the doors. The closed model shows them on the face of the door, where one sees them; depth ESTIMATE.
- Lit colour: red LEDs; the shade is an ESTIMATE from `thiel-CM2_HD_1024w.gif` and `commons-cma30.jpg` (there a later replica).

| Lamp | Meaning | Source |
|---|---|---|
| `lamp_leds_front_0..7`, `lamp_leds_rear_0..7` | the 4096 processor lamps in eight interleaved groups a side, 64 LEDs of every door in each | see above; grouping is ours |
| `lamp_alpha_power`, `_beta_`, `_gamma_`, `_delta_` | over the rotary switch that turns on the power of that tower | `thiel-cm-2_frontPanel...` and its caption; lit in the maker's photo |

How they play: the idle machine shows the OR of the memory of each chip; the programme "random and pleasing" fills that with random bits, half of them lit, with
a new picture every 100 to 250 ms (a former engineer, quoted at trmm.net). User programmes set the lamps with `latch-leds` (Technical Summary).
Give each of the sixteen nodes a new random state every 100 to 250 ms. Any choice of four of the eight looks like half of the LEDs at random.

## Inside

Photos of the inside show two machines; all were looked at enlarged. The Technical Summary (version 6.0) holds text and block diagrams, no drawing of a board, a fan or a supply.

| Item | Source | Kind |
|---|---|---|
| Door slides outwards on a telescopic rail under the card cage | `trmm-33565162382.jpg`, `commons-nardone.jpg` | SEEN |
| Dark red window with a black border in the door | `trmm-33565162382.jpg` | SEEN; width of the border ESTIMATE (the photo gives more on the inner side than the lamps allow) |
| Card cage, rails and their marks, order of the boards | `trmm-32907926133.jpg` | READ; one mark cannot be read and is blank |
| Processor board: place and size of every chip, socket, resistor pack, capacitor, rod, clamp and connector | `trmm-36604998476.jpg`, straight from above, 2.06 px a mm; `rcf-c47475.jpg` shows the same layout | SCALED |
| Lettering on its chips | same photo | READ in part; date codes and lot numbers left out, unreadable chips blank, a type read on one chip repeated on its like |
| Its two white labels | same photo | SEEN; blank, as they carry numbers of the one board |
| Its printed wiring, heights of the parts | none | ESTIMATE |
| Pads under the chips that lift off | square rows of pins under such packages | ESTIMATE |
| Which way the components look, which end is up | none | ESTIMATE |
| Sequencer board: bar with a white label and no lamps, yellow packs behind it, seven pairs of standing memory cards | `trmm-33337079670.jpg`, `trmm-32878843504.jpg`, seen between the boards | SEEN; sizes SCALED, about |
| Sequencer board: logic chips, three large chips, rods and connectors behind the memory cards | rows and connectors like those of the processor board | ESTIMATE; chips unmarked |
| Backplanes with rows of pins, cross bars, light edge strips with red blocks | `icm-IMG_2792.jpg`, oblique | SEEN; sizes and number of pins ESTIMATE |
| Grey round cables with yellow and white sleeves, grey flat cables with pale tabs, brown ties, thin red-brown leads | same | SEEN; number, routes and sizes ESTIMATE |
| Brown woven cables with wide black plugs (part `straps`, named "Woven cables") | same | SEEN; they look like bundles of signal wires, so the name may be wrong; use unknown, ends ESTIMATE |
| Breaker box, red switch, small white terminal board with red leads, uprights with slotted tan strips | same | SEEN; number of breakers and knobs about |
| Towers part from each other | same photo; casters in the maker's section | SEEN; the way and the turn ESTIMATE |
| Fans | `thiel-CM-1_CrossSection_500h.jpg`: one propeller in the depth of a base | place SEEN in a sketch; two side by side, blades, guard, tray and leads ESTIMATE |
| Power supplies | same section: two by two in a tower | place and number SEEN in a sketch; vents, terminals and bus bars ESTIMATE |
| Filter | same section | ESTIMATE in shape |
| How grating, side cover, grille and base sheet come off, order of the steps | none | ESTIMATE |
| Cables from tower to tower | in the section, left out | - |

Looked for without result (sequencer from the side, fans, supplies): trmm.net, retrocomputingforum.com, the ICM pages, the Technical Summary and web searches for a service manual.
