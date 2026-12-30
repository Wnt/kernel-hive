# Symbolics console display PE36-PCONS (part 365404): what was modelled from what

Photos: K = muut/kuvat/xl1200/ on the modelling Mac, by an owner of an XL1201 with the same display (symbolics.lisp.engineer) and by owners of XL1200s. They were used for comparison and measuring only; none is in the repo. Left and right as seen from the front.

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Scale | the jack posts of the 25-way socket stand 47.04 mm apart | K/naytto-4111, -4094 | MEASURED against a standard part |
| Size | 491.4 wide, 466.8 high on its feet, about 394 deep with the bowed front; no published figure was found for this model | cameras solved from K/naytto-4098, -4103, -4099, -4094 together, 2 to 4 px left over | SCALED |
| Head | bowed 32 mm at the front, frame, seams, place on the foot | the same four | SCALED |
| Tilt | drawn upright; K/naytto-4103 shows it tilted back 10.7 degrees | K/naytto-4103 | SCALED |
| Foot, closed | flap in front of the sockets, slots on top | K/chai-i-2_B_L, joey-xl1200, chai-xl1201x2; the flap stands open in K/naytto-4099 | SCALED |
| Rear | ribs, flutes, slots, hump, recesses, four screws | K/naytto-4094 | SCALED |
| Sockets | RS-232C 25-way, 5-way DIN, BNC, 12-way Hirose, BNC, mains inlet, switch | K/naytto-4111, -4107 | SCALED |
| Type label, warning, FCC text | wording read from the photo; the serial number is left blank | K/naytto-4105, -4111 | copied text |
| Word on the front | raised, drawn from K/naytto-4089 | | SCALED |
| Paint | pale warm grey, darker rear | by eye, photos differ | ESTIMATE |
| Rubber feet, latch at the left | - | feet hidden, latch seen from one side only | ESTIMATE |

Left out on purpose: the owner's paper seal, the blank label, the serial number.

## Picture (node `screen`)

K/chai-xl1201x2 shows a lit picture of 357 x 295 mm, ratio 1.21, which is that of 1024 x 846 and not of 1152 x 880. The dots are square, 0.3438 mm.

| | mm | dots | note |
|---|---|---|---|
| node `screen`, UV 0 to 1 | 352.05 x 290.85 | 1024 x 846 | the part Genera shows |
| whole active raster | 396.1 x 302.5 | 1152 x 880 | its edges would lie partly behind the frame, so it is not modelled |

An emulator that draws 1152 x 880 must hand over the part that starts at 61, 18 and is 1024 x 846 dots. A picture of 1024 x 846 fits as it is. The tube is monochrome white.

## Inside

| Item | Source | Kind |
|---|---|---|
| Four screws, back slides out with an L-shaped chassis | K/naytto-4114, -4298 | seen |
| Console controller, 464 x 263 mm; chips, their marks and places | K/naytto-4199, -4211, -4227, -4234 to -4238 | SCALED by the pitch of chip legs, about 4.1 px to the mm |
| Deflection board, 114 x 395 mm | K/naytto-4153 | SCALED |
| Power supply, 122 x 344 mm, Todd 5XS9216A, brass plate | K/naytto-4298 | SCALED |
| Video amplifier on the neck, 74 x 112 mm | K/naytto-4123 | SCALED |
| Place of the boards in the case | K/naytto-4114 (camera solved to 13 px only) | SCALED, rough |
| Sheet beside the supply | seen in K/naytto-4114 only | ESTIMATE of size |
| Yoke, bulb of the tube, depth of the high-voltage box, lining of the case | partly hidden | ESTIMATE |
| Order of the work after the back is out; that the front of the head parts from the tube | no picture | ESTIMATE |
| Small parts that no photo resolves | value and marking left blank | ESTIMATE |

## Moving parts and lamps

`flap_sockets`: flap over the sockets, open in K/naytto-4099 and -4098; the hinge line is an ESTIMATE. No lamp was found on the display.

## Views beside photos

| View | Photo |
|---|---|
| ref_edesta | K/naytto-4099.jpg |
| ref_takaa | K/naytto-4094.jpg |
| ref_kylki | K/naytto-4098.jpg |
| ref_kallistus | K/naytto-4103.jpg |
| ref_liittimet | K/naytto-4111.jpg |
| ref_merkki | K/naytto-4089.jpg |
