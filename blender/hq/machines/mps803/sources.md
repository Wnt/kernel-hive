# Commodore MPS-803 with tractor unit TU-803: sources

Version: the beige 220 V printer with the beige tractor unit. C64-Wiki and HomeComputerMuseum describe two finishes, the typical brown
and a dark one for the 264 series (Plus/4, C16). The brown one belongs beside a brown Commodore 64.

**S** = service manual, June 1987 (funet.fi). **U** = user's guide, 1984 (funet.fi). **V** = photographs of an opened dark printer, Amedeo Valoroso
(valoroso.it). **L** = listing photographs of beige printers and of the TU-803 with its box. **P** = Plus/4 World, photographs of both units.
SCALED = measured in a photograph with the case width of 334 mm as the scale. ESTIMATE = not found in any source.

Two frames: the desk (x right, y back, z up) and the body, tilted 7.15 degrees. See `layout.py`.

## Outside

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Case | 334 x 206 x 95 mm | S; its drawing gives 202 for the depth, U gives 330 x 190 x 70 | stated |
| Tilt, seams, fins, grips, rounded front | | L, both sides, top and rear | SCALED |
| Case colour | `#b6ada0` | L, P; photographs differ | hue ESTIMATE |
| Badge strip | 274 x 19.9 mm, brown and near black | L, straight top view, compared at the same size | SCALED, drawn |
| Lamp | red, one, "Power"; also flashes for paper end and faults | S, U, L (lit) | stated, `#ff2436` from L |
| Button | one, "Paper Advance" | S, U, L | stated, travel of 1 mm ESTIMATE |
| Mains rocker | right side, "O POWER I" | L | SCALED |
| Rear, seen from behind, left to right | fixed mains cord, name plate, DEVICE 4/5, LPI 6/8, two 6-pin DIN sockets SERIAL INTERFACE | L, S | SCALED |
| No position T on the DEVICE switch | that is the MPS-801 | S, L | stated |
| Name plate | no serial number | L | left out on purpose |
| Mains plug | not modelled, the cord ends behind the printer | | simplified |
| Underside | feet, two grilles, a caution label | V shows grilles from inside | label text and places ESTIMATE |
| Paper release lever | at OPEN | S, page 2-11: open with the tractor unit | stated |

## Paper and tractor unit

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Widths the printer takes | continuous 101.6 to 254 mm with the tractor unit, A4 or Letter by friction | S, U | stated |
| Paper in the model | fan-fold, 241.3 mm with the strips | common 9.5 inch paper, inside the range above | chosen |
| Print | 480 dots to the line, 60 to the inch, 8 needles, 1/72 inch apart, 60 characters a second (the box says 50) | S, U | stated |
| Path | in behind the tractor unit, round the platen, up in front, over the pin wheels, down behind | L (box picture with paper), S | order from the sources, curve ESTIMATE |
| Supply | goes down behind the printer and ends there | | simplified |
| TU-803 | hooks on the platen's shaft and in two slots of the rear wall, square shaft, two pin wheels, middle wheel, two holders | L, P, S (part U23061001) | forms SCALED, small sizes ESTIMATE |
| Holders open 70 degrees | | P | angle ESTIMATE |

## Inside

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Print head, carriage, guide bar, belt, white rail, gears, platen | | V, exploded views in S | places SCALED, heights and hidden sides ESTIMATE |
| Ribbon cassette, blue guide | | V, L | SCALED |
| Circuit board B48W 005-2 | NEC D7811G, TD62308AP drivers, two large capacitors, two fuses, heat sink | V, bare base from above | places SCALED, tracks invented, smallest parts left out |
| Transformer | label U32149001 with its voltages | V | SCALED |
| Mains filter, cord grip, ferrite ring, plate | | V | places SCALED, heights ESTIMATE |
| Colour of the inside of the base | beige | V shows a dark printer, black inside | ESTIMATE |
| Paper feed motor | behind the platen, left | S, exploded view | place ESTIMATE |

## Motions

Order of opening: S, pages 2-10 and 4-2 to 4-7. Simplifications:
- In the closed model the top cover swings 50 degrees and moves 19 mm forward. The real cover is unhooked and lifted off; it has no hinge.
- The button's cap stays on its switch when the cover opens.
- In the openable version the paper holders move up and outwards, to let the paper out in one piece. Real ones only turn.
- The printout and the blank paper come out as two pieces.
