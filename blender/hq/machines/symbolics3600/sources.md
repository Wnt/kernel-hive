# Symbolics 3600: sources and estimates

One configuration: the processor cabinet of 1983, model 3600, as in the photos of a real machine at the Retro-Computing Society of Rhode
Island, without the later Connection Machine interface, the owners' plates, the stickers and the serial number. The console
is a unit of its own, `set_symbolics3600/sources.md`. The model is drawn from the pictures; no picture is used as a texture.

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
and tape drive, cards, blower, disk drive, backplane, power, disk enclosure. The I/O panel stays on the frame because the console's lead is
plugged into it. Main source: Symbolics, 3600 Series Basic Field Maintenance, July 1986 (page numbers are those of the PDF).

- Disk drive: Fujitsu M2351, 474 MB. The front in the photo with the door open is the front of page 307. Enclosure of disks after pages 289 and
  292 (ribs, joint flange, fins, hub, caps; the motor sits on the spindle, there is no belt), chassis after 296, card cage and its fold after
  291 and 300, indicator board 303, interface board chip by chip after the drawing on page 302, blower with one long wheel 296 and 297.
- Tape drive: Cipher Quarterback, sold as Symbolics TD20: page 232 (photo) and 229 (roller, head, sensors, switches, cartridge). Colours from
  Cipher's product line brochure.
- Power control box: page 65 to 68, the wiring drawing of the 3600 power sequencer: solid state relay, breaker, speed controller of the blower,
  5 volt starter supply, plugs and their order, colours of the leads. Mains filter, breaker, lamp and inlet behind the I/O panel: page 64.
- Supplies: terminals, their order and the colours of the leads after page 69, which names the maker, AC/DC. Sheet and perforation after a
  supply of AC/DC Electronics of 1983 (moca.ncl.ac.uk). Inside of the 5 volt supply in the manner of a Qualidyne 5 volt supply (djerickson.com).
- Backplane: places of the cards page 87, terminals page 69. Sockets and bar after the photo of a 3670.

## ESTIMATES

- The rear above the I/O panel: a plain door hinged at the right with three louvred fields; its latches. No picture shows it.
- Height of the I/O panel on the rear (its top level with the foot of the grille).
- The plain plate in the I/O panel where the photographed machine has the plate of the Connection Machine interface.
- Lit colours of the lamps; the clear lamp POWER AVAILABLE is taken to glow orange. The read-out stays dark, as its text is not known.
- All depths inside; the back of the doors with two stiffeners; side covers in one piece.
- Chips of the input-output, front end, memory control and sequencer cards; the lower half of the memory cards follows the visible rows.
- Boards of the disk drive other than the interface board and the power amplifier: rows of chips in the manner of the drawings on page 300.
- Size of the disk drive's parts: scaled from the drawings to the front in the photo. Metal colours of the drive.
- Tape drive: castings, motors, screw of the head, chips of both boards. NanoFEP board: layout. Cable cards: form.
- Inside of the 5 volt supply; perforation, handle, trimmers and empty type plates of both. That they are yellow chromated is from the sister.
- Depth of the parts in the power control box; the filter's case; how the leads and flat cables run. The lower front of the 5 volt supply is open.
- The two wheels in the blower: number of blades and size of the inlets.
- The manual is three years younger than the machine. The mains cord is left out.
