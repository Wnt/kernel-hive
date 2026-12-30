# Silicon Graphics 540 (Visual Workstation 540), sources and measures

MEASURED = from a maker's document or a standard part; SCALED = read off a photo or drawing of known scale; ESTIMATE = our own guess.

## Outer size: two sets of figures

| Source | W x H x D |
|---|---|
| SGI data sheet for the 540 | 10 x 26.5 x 24 in = 254 x 673 x 610 mm |
| Owner's guide 007-3882-001, table A-1; the irixnet hardware page gives the same figures in centimetres | 9 x 24 x 18 in = 228 x 609 x 457 mm |

The data sheet is followed:
- Width over height is 0.38 in both sets, so the front photo does not decide between them.
- Depth over height does: the owner's guide's own side figure (2-6) measures 0.86, against 0.91 in the data sheet and 0.75 in table A-1.
- Absolute scale: the straight rear photo, scaled on the 20.32 mm pitch of the PCI slots and on the 47.04 mm screw pitch of the parallel port, gives a body 243 mm wide and 650 to 660 mm high. Both are larger than table A-1.

Modelled: 243 mm wide (SCALED), 673 mm high with the feet (MEASURED), 587 mm deep (SCALED).

## References

Code: `model.py`, covers `kit.py` and `case.py`, `front.py`, `rear.py`, `keys.py`, `far.py`, artwork `art.py` and `keys_art.py`; the inside in `open.py`, `rest.py`, `layout.py`, `boards.py`, `units.py`, `inart.py`. The display is `mon_1600sw`.
Photos are private references for comparison only, neither in this repo nor on any page.

- G = SGI, "Silicon Graphics 540 Visual Workstation Owner's Guide", 007-3882-001, with a line drawing of every removal step; figure 2-6 shows the open machine straight from the side.
- P = SGI, "Silicon Graphics 540 Product Guide", studio photos of the blue side, the front, the keyboard and the open machine. D = SGI data sheet of the 540.
- F, B, O, C, I, V = photos of one machine on sgistuff.net: front, rear, open door, sockets, inside, video option.
- E = photo from the front right (esocop). K = the maker's guide to its slate keyboard and mouse.

Fitted out as the largest machine SGI sold: four processors, 24 memory modules, three disks, the SD1100 video option, the flat panel card. The six PCI slots are empty: no reference shows which cards a machine was sold with.

## Outside

| Item | Source | Status |
|---|---|---|
| Curves of front, roof, rear and seam | G 2-6, F, B | SCALED |
| Blue cover with its blade, the "sgi" on it | F, P, E | SCALED |
| Sixteen slots, 28.0 mm apart | F, P | SCALED; how far they run behind the blade is ESTIMATE |
| Sliding panel, its crescent scoop, travel and tilt when down | O, G | outline SCALED; travel ESTIMATE |
| Badge, processor sticker | F | SCALED; the lettering of the sticker is drawn freely |
| CD-ROM drive, diskette drive, blank of the option bay, black frame, power and reset buttons | O | SCALED; depths ESTIMATE |
| Tray of the CD-ROM drive | standard 5.25 inch tray, 12 cm disc | ESTIMATE |
| Colours of the lamps | O shows the power lamp only as pale green | ESTIMATE |
| Rear panel, vents, slats, sockets, screws | B, C | SCALED; the sockets have their standard sizes |
| Openings behind the rear slats | B | the perforated sheet is seen only in part: pitch ESTIMATE |
| Tarnished colour of the PCI blanks | B | SCALED by eye |
| Underside | G shows it only from the side | ESTIMATE |
| Swivel feet | G 1-5, 2-1, 2-6, F | outline SCALED, thickness ESTIMATE |
| Keyboard, 456 x 168 mm, and mouse | P, K, layout of the 104 keys | outline SCALED; heights, legends' colour and the lamps ESTIMATE |
| Course of all leads on the desk | none | ESTIMATE |

## Inside

| Item | Source | Status |
|---|---|---|
| Places on the system board | I at 3.35 px/mm: battery cell, PCI sockets and the slot heights of B agree | SCALED, about 3 mm. G 2-6 sets the processors 25 mm higher: the photo is followed |
| Board's size: 454 x 471 mm, stepped at the front | I, G | upper and rear edges SCALED; the part behind the disks ESTIMATE, only specks of green show there |
| Chips, capacitors, copper squares, connectors | I | SCALED; what the flat cable, the supply and the processors hide is filled in with small parts, ESTIMATE |
| Two large chips under a pin sink and a fan sink | I | SCALED; the right half of the fan sink is seen, the left mirrored |
| Processors | I, G chapter 6: black cartridge, black bar, brass screws, silver fins | places SCALED; depth 121 mm from the standard cartridge; the length of the fins ESTIMATE. I has two processors and two terminators: here are four processors |
| Retention brackets | I shows their front ends | depth ESTIMATE |
| Voltage regulators | I, G: seven places, as four processors need them | cans and ring core SCALED; height of the card ESTIMATE |
| Memory: 24 modules, 59 x 25 mm | sockets I and G | length SCALED; height ESTIMATE from the room under the supply; chips ESTIMATE |
| Power supply, label, yellow strip | I, G 7-4 to 7-7 | face SCALED; depth ESTIMATE. The serial number is left out, bars are random, the small print of the strip is lines |
| Drive cage, sheet round the open side, shelf, disk frame | I, G | SCALED in the plane, depths ESTIMATE |
| Disks | G: three SCA disks on brackets with two screws; I: the empty brackets | the disk is a plain 3.5 inch one with a label that names no maker: ESTIMATE. The sockets on the board are hidden in every picture: ESTIMATE |
| Fan on the shelf, its twisted lead | I | SCALED; the drawing on its label is simplified |
| Two front fans | G 2-6, I (edge only) | outline SCALED, blades ESTIMATE |
| Front wall with two round combs of holes | G 2-1 | SCALED, pitch ESTIMATE |
| Digital video option | I (front third), V (rear), G 5-15 to 5-24 | outline SCALED, chips ESTIMATE |
| Flat panel card | G 2-6 and chapter 5: an L | outline SCALED, chips ESTIMATE |
| Cables | I | course of the flat cable and the drive lead after the photo; colours of the wires by eye |

Order of the steps: that of the owner's guide, with two changes. The side cover comes off before the front cover, because the blade overlaps it. The fan on the shelf comes out first of all the inner parts, because it stands before the plug of the flat cable.

Where the parts lie once the machine is taken apart is ours. The display is put away while the machine is open, so its lead lies on the desk; the plug at that end is a copy of the one in the tower: ESTIMATE.
