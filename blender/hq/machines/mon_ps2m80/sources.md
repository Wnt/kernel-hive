# Display of the PS/2 Model 80: sources

A unit of its own, with its lead, so that another display can take its place. It is the IBM 8514 of 1987: with the 8514/A card in the tower it shows 1024 x 768. The shape is in `ps2m80/ps2m80_8514.py`.
Pictures are references only and are not in the repository. The full list with addresses and licences is `ref-ps2m80/LAHTEET-8514.md` in the working folder.

- BY: BYTE, June 1987, photographs by Paul Avis: the cover and printed pages 101 and 102, each with a Model 80 and its display (infania.net/misc1/ibmart/BYTE_1987_06_IBM_PS2.pdf).
- SP: IBM, "8514 Color Monitor - Technical Specifications" (infania.net/misc/pcpartnerinfo/ctstips/a96a.html).
- RN: `retronn-8514a.jpg`, both boards of the 8514/A card (retronn.de).

SCALED: read from the three BY pictures with one shape and three solved cameras, tied to the width of 400 mm. The corners fall within 2 mm, one within 5 mm.

| Item | What is modelled | Source | Kind |
|---|---|---|---|
| Overall | 400 wide, 415 deep, 360 high with the stand, level | SP | MEASURED |
| Front | 400 x 324 mm, thin pearl rim, wide flat grey surround | BY | SCALED. 324 and a stand of 36 make the 360 of SP |
| Glass | 308 x 228 mm visible, radius 635 mm, node `screen`; the picture of 283 x 212 mm lies on the curved glass itself | SP for the curve and the picture; BY for the outline | MEASURED; outline SCALED; 9 mm behind the front ESTIMATE |
| Hood, step, lower rear part, sloping underside | high part 136 mm deep, step down of 54 mm, underside rising from 167 mm on | BY cover, page 101 | SCALED. The photographs fix the depth weakly, so 412 mm is from SP |
| Draw-in of the flanks to 344 mm at the rear | | BY, together with the depth of SP | SCALED, uncertain by about 10 mm |
| Joint round the hood | 78 mm behind the front | seen on the smaller sister display on the BY cover | ESTIMATE |
| Badge | oval, top left, only a little lighter than the grey | BY, place and outline | SCALED; its small lines are not readable and are taken from the 8513, ESTIMATE |
| Grey of the surround | darker than on the 8513, neutral | BY: 0.7 of the case on the cover, about 0.55 on page 102; the model lies between | by eye |
| Tilt | 5 degrees back | BY page 102: 5.4 against the desk | SCALED |
| Controls | on/off, contrast and brightness in one sunk field, right flank | SP: at the side. BY shows none on the front, the left flank or the hood | side by elimination; form, order and exact place ESTIMATE after the 8513 |
| Rear face | mains inlet, clamp of the lead, empty label field | no picture found | ESTIMATE after the 8513. The label is left empty: its wording is not known |
| Grooves on the top | 38 across | BY shows plain flanks; the top is not seen | ESTIMATE |
| Stand | square foot, swivel ring, bowl, plate under the front | SP: tilt and swivel stand, 36 mm of height left for it | form and size ESTIMATE after the 8513 |
| Lead | over the rear edge of the table to the 8514/A card in slot 6 of the tower | SP: 1.8 m; socket from RN, place in `ps2m80/rear.py` | route ESTIMATE |
| Place on the table | 10 mm right of the middle, foot well inside the rear edge | our choice | ESTIMATE |
| Mains cord | left out | - | - |

## Lamps and parts that open

`lamp_monitor`: the power lamp low on the right of the front, lit green in all three BY pictures: SCALED. The faint sign under it is not readable and is left out. Nothing opens.
