# DEC PDP-7: sources

One machine is modelled: the one on DEC's own photograph (soemtron.org, `soemtron-pdp7.jpg`, also figure 1-1 of the maintenance manual), three bays with table, console, reader, punch, two DECtape Transports Type 555 and a Teletype Model 33 KSR. The DECtape units were options.
Colours come from the machine of the University of Oslo (Wikimedia Commons, 2004 and 2005), because DEC's photograph is black and white.

Why not a machine of the Living Computers museum: video frames show two there.
- No. 129 (blue doors) has a different tape reader and no punch or tape boxes in its middle bay, its bays stand apart, and its Teletype is an ASR. It is none of the machines in the Commons photographs used here.
- The PDP-7A (1967, turquoise doors, more bays, laboratory instruments, ASR Teletype) is the machine in both Commons photographs from that museum (same display control box, Nuclear Data panels and reel rack).
Neither shows the basic three bays with reader and punch. They were used only for what all the machines share: materials of the knobs, keys and lamps of the console, and the plain rear doors and slatted roof.

Left out: the extra bays, oscilloscope, JANUS panels, TU55 transports, chair and paper copy holder of the Oslo machine; the chair and ceiling cables of DEC's photograph; everything inside the bays.

F-77A = DEC PDP-7 Maintenance Manual (1966), bitsavers.org. MEASURED = printed dimension; SCALED = measured in a picture; ESTIMATE = no picture shows it.

| Item | Modelled | Source | |
|---|---|---|---|
| Cabinet, overall | 1568 x 1756 x 845 mm | F-77A table 1-3, figure 1-4 | MEASURED |
| Middle bay stands out | 158 mm | F-77A figure 1-4 | MEASURED |
| Heights of strips, units, niche, console, doors | see `pdp7_layout.py` | camera solved on DEC's photograph and on Oslo 2005; the two agree within about 10 mm, table within 9 mm | SCALED |
| Console: slope 15 degrees | 211 mm along the slope | the same cameras | SCALED |
| Console: lamps, switches, keys, texts | positions in figure pixels, 0.311 mm each | F-77A figure 2-1 | SCALED |
| Indicator panel | as the console | F-77A figure 2-2 | SCALED |
| Name strip | own stroke letters | Oslo 2004, DEC's photograph | SCALED |
| Tape reader and tape boxes | niche 190 mm high | F-77A figure 2-3, Oslo 2004 | SCALED |
| Punch cover: ribs, chute | rib pitch 2.6 mm | Oslo 2004 | SCALED, pitch ESTIMATE |
| DECtape Type 555 | control strip 44, unit 224 mm high | DEC's photograph, PDP-7A photographs | SCALED; depth of the reels ESTIMATE |
| Table: plan | 1751 mm wide, wings 30 degrees | F-77A figure 1-4, DEC's photograph | SCALED |
| Table: frame and arms below | black steel | only the black frame shows in Oslo 2004 | ESTIMATE |
| Front doors: seams, magnetic catches | no handles | photographs; catch in the text of F-77A | SCALED, catches ESTIMATE |
| Rear doors, sides of the middle bay, roof slots | six plain leaves, slats | F-77A text (double doors, outlet at the top); same type of cabinet in the PDP-7A frames | ESTIMATE |
| Casters | wheel 54 mm, black plinth | position F-77A figure 1-4; look not seen | ESTIMATE |
| Teletype Model 33 KSR | 473 x 470 x 213 mm | F-77A table 1-3 | MEASURED |
| Teletype: keyboard, lid, letters | keys at 19.05 mm | F-77A figure 2-4, Oslo 2005 | SCALED; second legends of the keys ESTIMATE |
| Teletype: stand | 405 wide, top at 625 mm | DEC's photograph, Oslo 2005 | SCALED |
| Teletype: printer in the window, paper, cord | simplified | the cord's route is not seen | ESTIMATE |
| Teletype: the sheet over its window, node `paper` | 213 x 246 mm above the typed line, in the shape of the station's picture of it | no picture shows a sheet in this machine | ESTIMATE |
| How panels open | see `pdp7.py` | front and rear doors swing (F-77A); the rest | ESTIMATE |

| View | Picture |
|---|---|
| ref_dec | DEC's photograph, soemtron-pdp7.jpg (camera solved, residual at most 3.6 px of 615; its cabinets stand on a pallet, so the Teletype there is lower) |
| ref_oslo | Oslo 2005, Pdp7-oslo-2005.jpeg (camera solved, residual at most 4.3 px of 960; more bays, Teletype on the other side) |
| ref_fig21 | F-77A figure 2-1, square to the panel |
| ref_fig22 | F-77A figure 2-2, square to the panel |

## Lamps and switches

F-77A, figures 2-1 and 2-2, tables 2-1 and 2-2, name every lamp. All stand dark in the model; names in `pdp7_live.py`. **Bit 0 is DEC's bit 0: the leftmost, most significant one.** 179 lamps, one shared lens.

| Lamps, `lamp_...` | Count | Meaning (F-77A) |
|---|---|---|
| `mb_0..17`, `ac_0..17`, `mq_0..17` | 54 | memory buffer, accumulator, multiplier quotient (lit only with the EAE option Type 177) |
| `pc_3..17`, `ma_3..17` | 30 | program counter and memory address have 15 bits, numbered 3 to 17 (F-77A: "bits PC3 through PC17") |
| `ir_0..3` | 4 | operation code of the instruction |
| `link_0` | 1 | the link; not plain `link`, which is a network lamp in the hall |
| `pie`, `run` | 2 | program interrupt enabled; the computer executes instructions |
| `fetch`, `defer`, `execute`, `break` | 4 | major state of the next memory cycle |
| `trap`, `extend`, `single_step`, `single_inst`, `repeat`, `power` | 6 | beside the switch of that name |
| `break_started_0..15`, `channel_on_0..15` | 32 | channels of the priority interrupt Type 172, printed in octal: 8 to 15 are 10 to 17 on the panel |
| `read_1`, `read_2`, `inh`, `write_1`, `write_2` | 5 | flip-flops of the memory control |
| `ptr_run`, `ptr_binary`, `ptr_flag`, `ptr_buffer_0..17` | 21 | tape reader |
| `ptp_act`, `ptp_binary`, `ptp_flag`, `ptp_buffer_0..7` | 11 | tape punch |
| `tt_flag`, `tt_buffer_0..7` | 9 | Teletype, the last character struck |

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Colour of a lit lamp | #ffcf94, warm white at the edge of orange | video frame of a running machine; 28 V bulbs at about 14 V (F-77A 3.3.2.9) | SEEN; one brightness for all, the real ones glow by how often the bit is 1 |
| Colour of an unlit lens | #5f6266 | same frame | SEEN |
| Order of the eight lamps of `ptp_buffer` and `tt_buffer` | 0 at the left | not printed on the panel | ESTIMATE |
| Lamps of the indicator panel, colour | as the console | no colour photo of them lit | ESTIMATE |
| Switches TRAP, EXTEND, PUNCH, SINGLE STEP, SINGLE INST, REPEAT | down is off, up is on; 49 degrees | F-77A table 2-1 (EXTEND, PUNCH), video frame | SEEN, angle SCALED |
| Tape reader, POWER ON switch | as those | F-77A table 2-3 | direction ESTIMATE |
| Tape reader, READY/LOAD lever | turns clockwise to LOAD | F-77A table 2-3 | direction from the manual, 50 degrees ESTIMATE |

Not made to move: the 33 data and address switches (one draw each), POWER (the lamp beside it is lit while the machine is on), the six keys (they spring back, which the hall can only do along a straight line).

## Inside

Only the left bay opens. F-77A = PDP-7 maintenance manual, 1966. The frames of the PDP-7A and of machine no. 129 are used only for construction that both share with this machine: handles, plenum door, supply boxes, flat cables. The console bay and the right-hand bay stay closed: no picture proves what stands in them with this DECtape set.

| Item | What is modelled | Source | Kind |
| --- | --- | --- | --- |
| Contents of the bay | memory type 149 in four mounting panels, processor KA77A in six | F-77A figure 1-2, the figure 7-1 of the systems manual, module maps | MEASURED (order), SCALED (heights) |
| Module places and types | every slot of rows A, B, H, J (memory) and A to N (processor), without the EAE option, whose slots stay empty | F-77A module maps | MEASURED |
| Front of the logic | wiring side to the front, yellow passivated cover two panels high over the memory stacks, grille at the bottom | DEC factory photograph of open bays (soemtron-pdp7a), F-77A text on access; colour from the open bay of the Oslo machine (Commons, 2004) | SCALED; the Oslo bay has a second cover under the lower memory panel, left out because F-77A does not show it |
| Marginal check switches | four at the left of each panel, connector orange, red, black, blue, green | F-77A text | MEASURED (number, colours); size and grey end plate SCALED from Oslo 2004 |
| Bus bars | pins and slots of the processor buses | F-77A bus bar table | MEASURED |
| Wires | processor yellow, combed upright, with flat bundles along the panels; memory bare and bright | open bay of the Oslo machine (Commons, 2004) | SEEN; single routes ESTIMATE |
| Handles | blade and flag, type number; red, white and blue | video frames of no. 129 | SCALED |
| Green handles | G series; no G handle is seen in any picture | none | ESTIMATE |
| B210, component side | places and kinds of parts, outline, contacts, eyelets | photograph of a B210 in the hand | SCALED |
| B210, other side | conductors; the joints follow the parts. The handle is not on the photograph; two single handles from the four eyelets | none | ESTIMATE |
| Side the components face in the rack | towards the left bay side | none | ESTIMATE |
| Boards in the rack | drawn parts, four pictures shared by all | B210 photograph for the kinds of parts | ESTIMATE |
| Memory stack | housing 5 3/4 x 5 3/8 x 5 3/16 in, two bolted halves, sockets and lead colours | F-77A CL-D-149-0-52 and stack drawing | MEASURED (size), SCALED (rest) |
| Selector boards | outline, four a stack; which way they face, their diodes and brackets | F-77A WD-D-149-0-51 | SCALED, ESTIMATE |
| Resistor panels of the memory | left out: their place is not known | - | - |
| Plenum door | hinged at the outer side, order of 728, 728, 739 and relay panel | F-77A figures 1-2 and 1-4 | MEASURED (order), SCALED (size) |
| Its gold chromate panels, screws, blue edge | | PDP-7A rear frames | SCALED |
| Plenum door, outer face | plain blue | none | ESTIMATE |
| Supply 728 | transformer box, open box with six capacitors, tabs red, yellow, blue | PDP-7A rear frames, F-77A 728 schematic | SCALED |
| Supply 739 and relay panel | parts from the schematic, arrangement after the 728 | F-77A 739 schematic | ESTIMATE (arrangement) |
| Fan and filter | ten inch fan, its place, captive screws, filter size | F-77A figure 1-4 and maintenance text | MEASURED (place, sizes), ESTIMATE (height, blades, guard) |
| Power channel | terminal colours front and rear | F-77A power wiring drawings | MEASURED (colours), ESTIMATE (box) |
| Flat brown cables, white trunk | modules W020 to W028 have cables per the module maps; look from no. 129; routes | module maps, video frames | SCALED, ESTIMATE (routes) |
| Dark sheet towards the middle bay | hides the bay that is not modelled | none | ESTIMATE |
| How far parts travel, door angles | | none | ESTIMATE |
