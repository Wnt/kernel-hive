# SGI GDM-5411 display (061-0043-001): what each detail is modelled from

Code: `mon_gdm5411.py`, `mon_gdm5411_art.py`. The display stands beside the Fuel (`fuel`). Its rear label names it an SGI display; the slate set of display, keyboard and mouse was photographed with an SGI Octane2.
Photos are private references for comparison only, neither in this repo nor on any page. M3 to M7 = `m-3.jpg` front, `m-4.jpg` from the right, `m-5.jpg` from the left, `m-6.jpg` controls, `m-7.jpg` rear label (address in `ADDRESSES.txt`; the set came with an Octane2).
SM = Sony service manual GDM-5411, "N. Hemisphere Model, S. Hemisphere Model", chassis SCC-L22Q-A: page 1 sizes, section 1 front and rear figures.
MEASURED = printed in a document; SCALED = measured in photos whose cameras were solved, or in a figure to scale; ESTIMATE = no source shows it well enough.
The cameras of M3, M4 and M5 were solved together with the case, the front's width given as 498 mm. The solved head was 0.9 % larger than SM's figures, so width and height are brought back by 0.9915.

| Item | Modelled | Source | Status |
|---|---|---|---|
| Outside | 498 x 494 x 478 mm (W x H x D) | SM: 498 x 491 x 478 mm | MEASURED; the height came out 3 mm over |
| Visible glass, picture | 403.8 x 302.2 mm, flat; picture 388 x 291 mm | SM | MEASURED |
| Glass opening, black ring round the glass | 415 x 311 mm, ring about 9 mm deep | M3, M4, M5 | SCALED; the ring's profile ESTIMATE |
| Front shell, seam, second ring | flares to the rear up to the seam 103 mm behind the front | M4, M5 | SCALED |
| Stepped slope | 19 steps between 118 and 270 mm behind the front | M4, M5 | SCALED; number of steps counted to within one |
| Rear housing | 365 mm wide, 312 mm high, its wall 431 mm behind the front | M4, M5, M7, SM rear figure, solved together | SCALED, about 5 mm |
| Side grilles | 17 columns, thin bridges | M4, M5 | SCALED; depth and place of the bridges ESTIMATE |
| Raised rear panel | 254 x 194 mm, 47 mm high, 25 slots over its top, 24 notches below | M7 for the shape, SM rear figure for the size | SCALED; the top slots' last one lies outside the photo; depths ESTIMATE |
| Set-back wall under the panel | 10 mm deep | M7 shows its step on one side | ESTIMATE, depth and other end |
| Power inlet, "AC IN" | beside the panel, on its side, earth pin outward | SM rear figure; M7 shows two of its pins | place SCALED from the figure, about 5 mm |
| Video inputs 1 and 2 (HD15) with their signs | under the panel, facing down | SM rear figure | place across SCALED from the figure; depth ESTIMATE |
| Rear label | 182 x 78 mm, every line set to its place in the squared-up photo | M7 | SCALED; stand-in Helvetica, Times, Apple SD Gothic and Hiragino. Serial number, bar code, dates and the importer's telephone number left out |
| Moulded texts and marks under the label | drawn in the case's colour | M7 | SCALED; the approval marks are simplified. The inspector's letters "INY" left out |
| sgi mark | 24.9 mm wide, cream | M3; outline traced for the Fuel | SCALED |
| Control strip, buttons, switch, lamp hole, power key and signs | strip 290 mm wide | M3, M6, SM front figure | SCALED; button height ESTIMATE |
| Foot | trapezoid 286 mm wide in front, 214 mm at the rear, 316 mm deep, front edge arched | M3, M4, M5 | SCALED, about 5 mm (the head was turned between the photos); its top surface ESTIMATE |
| Swivel neck | bowl 202 mm across | SM rear figure | width SCALED, profile ESTIMATE |
| Colours | case #50535f, label #3e3c41 | M3 to M7 | ESTIMATE |

Not modelled: the writing and the scratches on the photographed display, the tilt.

| View | Photo (`tyo/fuel/ref/msu/`) |
|---|---|
| `ref_edesta` | `m-3.jpg` |
| `ref_oikea` | `m-4.jpg` |
| `ref_vasen` | `m-5.jpg` |
| `kilpi` | `m-7.jpg` (label only; the view is straight on) |

## Lamps

`lamp_monitor`: the lamp left of the power key (M6, SM front figure). SM: green in use, orange in power saving and at a fault. The shades are ours. Nothing opens.
