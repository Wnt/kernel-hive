# Apollo DN10000 cabinet: sources

Marks: MEASURED (a figure the maker gives), SCALED (read off a photo whose camera was solved against the maker's size), ESTIMATE (our own
choice). The photos were used for comparison only; none of them is in the repository or in a texture.

The station runs the software of an Apollo DN3500 (Motorola 68030). The DN10000 ran the same system on Apollo's own PRISM processors, for
which we know of no emulator; the page says so.

## Sources

| What | Where | Used for |
|---|---|---|
| Series 10000 brochure, 1988 | the maker, six pages, scanned | size, front, right side, cabinet without its right side, disks |
| Series 10000VS sheets | the maker, front and back | front, set-up with the monitor |
| Configuration guides of 1989 and 1990, Datapro report, price list | the maker and a report of the time, scanned | order of the boards, numbers of cards and disks, memory, monitor |
| lz-10k series | an owner's fourteen photos of one machine, outside and opened | front, rear, both open sides, floppy drive, three boards, power supply |
| cl-kilpi | close photo of a badge | badge |

## Closed machine

| Item | What is modelled | Source | Mark |
|---|---|---|---|
| Size | 508 x 622 x 737 mm (width, height, depth) | brochure | MEASURED |
| Front | 32 louvres every 15.3 mm, chamfered right edge, sloping brow | brochure, lz-10k | SCALED |
| Floppy flap, control panel, badge | places and outlines | lz-10k, lz-10k-14, cl-kilpi | SCALED; what the small dark dots of the panel do is not known |
| Display | eight characters, all dots alight, green | lz-10k | place SCALED; colour and count ESTIMATE; its words cannot be read |
| Lids, side panels, grips | half of the top with a strip of the side; hooks behind square notches | brochure, lz-10k | SCALED |
| Rear | vents, card slots, sockets, fans, hood with its louvres | lz-10k-2 (small) | SCALED, a few mm either way |
| Mains inlet | in the lower sheet | two dark marks in lz-10k-2 | ESTIMATE |
| Labels of the rear | grey lines | not readable | ESTIMATE |
| Casters, 42 mm under the pan | four wheels | only their edges show | ESTIMATE |

Left out: rust, scratches, handwriting, an owner's stickers, serial numbers, bar codes.

## Lights and parts that work

| Name | What | Lit |
|---|---|---|
| lamp_display | display of the control panel | while the machine is on |
| lamp_floppy | light of the drive | while a diskette is read or written |
| flap_floppy | flap over the drive | opens on its lower edge; the angle is an ESTIMATE |
| lever_floppy | lever of the drive | turns a quarter, only with the flap open |
| button_front | key of the control panel | use not known |

## Inside

The right side comes from the brochure (drawn with every board in place) and from the owner's photos, the left side and the top from the
owner's photos alone, whose machine had lost its disks and some cards.

| Item | Source | Mark |
|---|---|---|
| Order of the boards: processor I/O, CPU 3, 2, 1, 4, graphics 1, 2, memory (two slots) | configuration guide 1990 | MEASURED |
| Nine rows 22.25 mm apart, edge bars with four hooks | brochure | SCALED |
| Processor board | lz-10k-9: large packages, chip rows, stiffener, blue wires | SCALED; the strip hidden in the cage ESTIMATE. The chip maker's logo on two packages is left out |
| Memory: carrier and one of its four boards | lz-10k-10 | SCALED; the photo has one place filled, ours has four alike: ESTIMATE |
| Graphics boards | lz-10k-8 | SCALED; that this is the graphics board follows from its memory chips and its analogue corner, and both boards are drawn alike: ESTIMATE |
| Processor I/O board | none | face ESTIMATE |
| Backplane, bracket, supply studs and leads, wire loom | lz-10k-1, -12, -13 | SCALED |
| VME cage, six slots, red guides | lz-10k-1, -12 | SCALED; faces of its network card and two disk controllers ESTIMATE |
| AT card and sockets | lz-10k-4, -6 | place SCALED, face ESTIMATE |
| White flat cable, three wide plugs | lz-10k-4, -5 | SCALED, folds by eye |
| Power supply, its label and holes | brochure, lz-10k-7, -11 | SCALED; under the maker's name grey lines |
| Disks 1 and 2 at the right, Maxtor full height | brochure | SCALED |
| Disks 3 and 4 at the left | the guide allows four; the bay is there in the photos | places ESTIMATE |
| Bulkhead behind the front | none | ESTIMATE |
| Order in which it comes apart | how the parts lie over one another; no service manual was found | ESTIMATE |

In the photos one long hinge carries both lids. Here each turns on its own upper edge so that they stand side by side: ESTIMATE.
