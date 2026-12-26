# Apple ImageWriter, sources

The first ImageWriter, model A9M0303 with the 10-inch carriage, sold from December 1983, built for Apple by C. Itoh (its model 8510).
Not the ImageWriter II of 1985.

Sources
- M: "ImageWriter User's Manual, Part I: Reference", Apple, archive.org item `imagewriter-users-manual-part-1-reference_202610`
- P: "Imagewriter Illustrated Parts", 5/11/84, in "Apple Service Level I Technical Procedures", vol. V, archive.org item `AppleServiceLevelITechnicalProcedures0720062VolVFeb1986Ed`
- C1: Wikimedia Commons "Apple ImageWriter.jpg", Tig, CC BY-SA 2.5
- C2: Wikimedia Commons "Fatmac-imagewriteri.jpg", Guillermo Esteves, CC BY-SA 2.5

Pictures were used for comparison only. None of them is in the repo or in a texture.

## Outside

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Over all | 398 x 285 x 125 mm | M, appendix E | MANUAL |
| Share of feet, case and lever in the 125 mm | 10 + 110 + 5 mm | photos give a case 107 mm high | ESTIMATE |
| Joints, covers, window, ribs, panel, badge, knob | imagewriter_layout.py | cover of M and C1, cameras solved from the case corners, good to 3 mm | SCALED |
| Rear panel, sockets, air slots | same | M, figure 1-5, good to 4 mm | SCALED |
| Order of the buttons, words on the panel | on/off, select, line feed, form feed | M, figure 1-8 | MANUAL |
| Power lamp | green | M, C1 | MANUAL |
| Paper error lamp | red | C1, C2 | PHOTO |
| Select lamp | green | no text gives it | ESTIMATE |
| Release lever | at the rear for pin feed, forward for friction | M | MANUAL |
| Clear lid and clear rest | two pieces with a gap for the paper | P, figure 1, draws one large lid | ESTIMATE |
| Printer's socket and plug | DB-25, pins in the printer | M | MANUAL |
| Mains | 120 V, 60 Hz, 180 W | M, appendix E | MANUAL |
| Rating plate | only the maker, name, model and mains data | the small print cannot be read | ESTIMATE |
| Case colour | `#c9bf9f`, as the models of Apple's machines of the same years | apple.py | ESTIMATE |

## Paper

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Width | 241.3 mm, 9.5 in with the strips of holes; the printer takes 3 to 10 in | M | MANUAL |
| Page | 11 in from fold to fold | M | MANUAL |
| Way through the printer | in under the rear edge of the paper cover, over the pins, round the platen, up under the bail, back over the clear fingers | M | MANUAL |
| Printed end | 252 mm along the curve, its shape | our choice | ESTIMATE |
| Dots | the manual tells of 72 x 72 dots an inch, a line spacing in steps of 1/144 in and up to 160 dots an inch across; 144 x 144 follows from these and is not stated as such | M | MANUAL |

## Inside

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Which parts there are, order of opening | 20 parts, 8 steps | P, figures 1 to 7 | MANUAL |
| Form of head, holder, tractors, bail, frame | after the drawings | P, figures 3 to 6, and M, figure 1-7 | SCALED by eye |
| All sizes and exact places inside | fitted to knob, window and paper | none | ESTIMATE |
| Logic board | long heat sink at the front, three fuses, insulating sheet below | P, figure 2 | MANUAL |
| Its chips, tracks, capacitors, plugs | our layout | none | ESTIMATE |
| Two switch blocks with two trimmers beside them | right, on the board | M | MANUAL, place ESTIMATE |
| Transformer, noise filter, switch on its bracket | place after the drawing | P, figure 2 | size ESTIMATE |
| Colours inside | grey, black, zinc | black and white pictures | ESTIMATE |
| Arm of the release lever, clamps' hinges | plain forms | none | ESTIMATE |
