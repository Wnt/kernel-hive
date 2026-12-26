# Symbolics 3600: sources and estimates

One configuration: the processor cabinet of 1983, model 3600, as in the photos of a real machine at the Retro-Computing Society of Rhode
Island, without the later Connection Machine interface, the owners' plates, the stickers and the serial number. The console
is a unit of its own, `set_symbolics3600.sources.md`. The model is drawn from the pictures; no picture is used as a texture.

## Sources

- Symbolics 3600 brochure, July 1983 (scan, UK Mirror Service copy of bitsavers): size and weight, pictures of the cabinet and console.
- 3600 Technical Summary, February 1983: word of 36 data and 7 check bits, the front-end processor, the NanoFEP and its lights, console leads.
- 3600 Series Basic Field Maintenance manual, July 1986: units, power wiring and its colours, order of the parts, console rear.
- Wikimedia Commons: 3600-front.jpg, Symbolics-3600-on.jpg, Symbolics-3600-ports.jpg, Symbolics-3670-boards.jpg (a sister model).
- cca.org/blog (22 August 2011) pictures of the same machine: whole cabinet with its door open, card edges, front panel, Data Path card.

## Measured or scaled

| What | How |
| --- | --- |
| 610 x 1676 x 864 mm | brochure |
| Doors, grille, latches, plinth, castors, top | scaled from the square front photo by the width |
| Front panel: slot, read-out, keys, lamps, lock, words | scaled from its close photo, 9.23 pixels a mm |
| Rear I/O panel: sockets, screws, plates, words | scaled from its photo, 5 pixels a mm by the pitch of the 25-pin sockets |
| Card places, stiffeners, blower, drive front | scaled from the photo with the door open |
| Data Path card | chips column by column from its photo |
| The words "symbolics" and "3600" | own strokes drawn after the photos |

## Shade of the paint

#b5b4a4 for the whole outside, one paint front and rear. Warm or dim light tints every photo, so the paint was read against white things in the
same picture: each linear channel divided by that of the white, times a white taken as #dcdbd6 (an assumption).

| Picture | White | Paint comes out as |
| --- | --- | --- |
| Commons front photo, dim | YES, NO, ENTER keys | 183 182 159 |
| cca.org photo with the door open | the same keys | 187 186 165 |
| Commons photo of the I/O panel | type plate | red = green, blue 0.80 to 0.87 of green (linear); darker, as the light falls off |
| Brochure of July 1983, pages 2 and 5 | the same keys | 195 184 156 to 205 198 171, warmer: printed colour, given less weight |

A picture of another 3600 taken with flash was used as a check by eye: a pale grey beige beside white cards. The model's own renders were read
the same way.

## Inside

Seven cards: memory 2 MW and 1 MW, input-output, front end, memory control, sequencer, data path. Order of opening: doors, covers, top, panel
and tape drive, cards, blower, disk drive, backplane, power. The I/O panel stays on the frame because the console's lead is plugged into it.

## ESTIMATES

- The rear above the I/O panel: a plain door hinged at the right with three louvred fields; its latches. No picture shows it.
- Height of the I/O panel on the rear (its top level with the foot of the grille).
- The plain plate in the I/O panel where the photographed machine has the plate of the Connection Machine interface.
- Lit colours of the lamps; the clear lamp POWER AVAILABLE is taken to glow orange. The read-out stays dark, as its text is not known.
- All depths inside; the back of the doors with two stiffeners; side covers in one piece.
- Chips of the input-output, front end, memory control and sequencer cards; the lower half of the memory cards follows the visible rows.
- Shapes of the tape drive, NanoFEP board, two cable cards, supplies and power control box. That they exist, what they feed and roughly where
  they stand is from the manual. The manual is three years younger than the machine.
- The body of the Fujitsu disk drive behind its front.
- Leads between the units are not drawn; mains cord left out.
