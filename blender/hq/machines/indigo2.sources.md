# Silicon Graphics Indigo2: sources

MEASURED = stated by Silicon Graphics. SCALED = read off a photo with a known scale or a solved camera. ESTIMATE = judged by eye.

## The unit

The teal Indigo2 of 1993 with an R4600 processor module and XZ graphics, SGI's 20-inch display, granite keyboard and mouse. Teal and not
the purple IMPACT 10000 of 1996: one and the same teal machine is photographed closed, with the door down, without the bezel, from the
rear, open from two sides and with every board and drive loose on a table. The purple one has good fronts but no such set. Left and right are as
seen from the front.

- OG: Indigo2 Workstation Owner's Guide, SGI 007-9096-050. Sockets, drives, lamps (table 7-1), order of taking apart (chapters 2, 3, 5, 8).
- OI: Indigo2 IMPACT Workstation Owner's Guide, SGI 007-2849-004, table 10-1: sizes of the same case.
- N1903: photos of one teal machine in the sgistuff collection (archive.irixnet.org). N1907, N1908: its purple and teal sisters there.
- OLDVCR: photos of an opened Indigo2 IMPACT 10000 at oldvcr.blogspot.com, September 2025 (Cameron Kaiser, CC BY-NC-ND 4.0); looked at, not copied.
- HCM: straight long-lens front of a teal machine, homecomputermuseum.nl.
- COMMONS: front and rear by Rules666, CC BY-SA 4.0 (Wikimedia Commons).

Pictures were used for comparison only; everything here is drawn anew.

On purpose: no mains cord, so that the inlet stays visible; no serial numbers, network addresses, lot or date codes; bar codes are plain bars
without content and small print is grey lines.

## Computer, closed

| Item | Modelled | Source | Status |
|---|---|---|---|
| Case | 470 x 466 x 127 mm, wide x deep x high | OI: 18.5 x 18.5 x 5 in | MEASURED |
| Ribs | 16 and the foot rail, pitch 7.36 mm, rib 4.4 mm, 6.3 mm deep | HCM at 0.3655 mm to the pixel; depth N1903 | SCALED |
| Smooth swelling at the right, its lower edge | up to 4 mm proud | HCM, N1903 front | SCALED |
| Door, bezel, catches, power button, reset hole, lock | places | N1903 with the door down, camera solved | SCALED |
| "Silicon Graphics" with the cube, INDIGO2, XZ badge | redrawn | HCM, N1903 | SCALED |
| Rear: supply, fan guard, sockets, card slots, audio jacks | places | N1903 rear, COMMONS rear, cameras solved | SCALED |
| Signs and type plates at the rear | words that can be read; no numbers of one machine | N1903 rear | SCALED |
| CD-ROM drive, black, Toshiba XM-3501B | front | N1903 | SCALED |
| Feet, plain lower corners at the rear | - | not on any photo | ESTIMATE |

## Display, keyboard, mouse

- Display: the museum's `mon_20d11` (its own sources file). SGI sold several 20-inch displays with this machine; which one a buyer got is not known.
  OG figure 2-7 puts the display on the computer, or the computer on a stand beside the desk. Here they stand side by side, because the
  cover could not open under the display: the museum's own choice.
- Keyboard and mouse: `sgi_input`, the granite AT-101 set of the museum's Indy. HCM and COMMONS show the same set with an Indigo2.
- Leads: keyboard and mouse to their round sockets, 13W3 video from the graphics board to the display. Their course is an ESTIMATE.

## Lamps and parts that open

| Node | Meaning | Source |
|---|---|---|
| `lamp_power` | end of the light pipe in the ninth slot, left of the door. `on` green: the machine runs; it blinks green while it starts. `amber`: self-test, or a failed board; blinking amber: no memory | OG p. 30 and table 7-1 |
| `lamp_cd` | the drive reads. Place: N1903. Colour amber | ESTIMATE for the colour |
| `lamp_num`, `lamp_caps`, `lamp_scroll` | keyboard lamps | `sgi_input` |
| `door_front` | drive door, tips down 108 degrees on its lower edge | OG chapter 2, N1903; angle SCALED |
| `tray_cd` | CD tray, 132 mm, only behind the open door | place N1903, length ESTIMATE |
| `button_cd`, `button_power` | eject button; power button behind the door | N1903 |

## Inside

The machine on N1903. Order of the steps: OG chapters 2 (bezel, cover, drives), 5 and 8. OG takes the processor module out after the backplane or by
itself, as here.

| Item | Modelled | Source | Status |
|---|---|---|---|
| Fan box, front plate, drive bays, card cage, folding side panel | places | N1903 open from the front and the left, camera solved; N1908 with the drives out | SCALED |
| Drive tray with its punched front and two captive screws | 154 mm wide | N1908; OG figure 8-18 | SCALED |
| GR5, VB2, Indigo2 Video (EV1) boards | 312 x 114 mm; chips, connectors | straight photos of the loose boards, squared up; length from the cage | SCALED |
| Processor module PM4 with R4600, pin cooler, four cache chips | 162 x 123 mm | straight photo of the loose module | SCALED |
| Backplane on its gold wall with the front fan | board, slots and resistor packs above the cards | N1903; OG: "the fan is attached to the backplane" | SCALED |
| Backplane, the part hidden behind the cards | rows of slots repeated | - | ESTIMATE |
| Processor board | outline, memory sockets in banks A to C, sockets at the rear edge, the three large chips of the drawing | OG figures 3-3 and 8-38 to 8-40 | SCALED from the drawing |
| Processor board: chips behind and beside the bus sockets, clock, crystals, coils, sound board, plug of the upright board | places and maker's names from the later sister board (IP28) of an Indigo2 IMPACT 10000, whose memory and two large chips on the card side sit where the drawing of this one has them | OLDVCR | ESTIMATE for this older board |
| Processor board: front half of the card side, small chips under the processor module | - | no picture found | ESTIMATE |
| Upright board behind the upper rear sockets | place | N1903, seen in part | ESTIMATE for its size |
| Upper disk Seagate ST32155N, lower black disk, yellow levers | - | N1903 | SCALED, depth ESTIMATE |
| Power supply | 121 x 206 x 101 mm, yellow label with lines for its words, which no photo shows sharply | N1903 from above | SCALED |
| Brown flat cable of the disks | course over the supply | N1903, N1907 | SCALED, lower end ESTIMATE |
| Front fan | 86 mm, 18 mm deep, aslant at about 40 degrees, its frame just under the top of the box; gold plate cut along the fan | N1903, N1908, measured on the top of the box | SCALED, lower parts ESTIMATE |
| Heights of chips and connectors, small parts, tracks | - | - | ESTIMATE |
| Sheet metal | grey zinc with faint clouds and rolling marks; gold parts yellow chromate | N1903, N1908, OLDVCR | colours by eye |
