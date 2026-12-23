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
| Which lamps are lit | a running state | photograph from the Living Computers museum | ESTIMATE |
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
| How panels open | see `pdp7.py` | front and rear doors swing (F-77A); the rest | ESTIMATE |

| View | Picture |
|---|---|
| ref_dec | DEC's photograph, soemtron-pdp7.jpg (camera solved, residual at most 3.6 px of 615; its cabinets stand on a pallet, so the Teletype there is lower) |
| ref_oslo | Oslo 2005, Pdp7-oslo-2005.jpeg (camera solved, residual at most 4.3 px of 960; more bays, Teletype on the other side) |
| ref_fig21 | F-77A figure 2-1, square to the panel |
| ref_fig22 | F-77A figure 2-2, square to the panel |
