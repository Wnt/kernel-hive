# Apollo DN3500 system unit: sources

Marks: MEASURED (a figure the maker gives), SCALED (read off a photo whose camera was solved against the maker's size), ESTIMATE (our own
choice). The photos were used for comparison only; none of them is in the repository or in a texture.

## Sources

| What | Where | Used for |
|---|---|---|
| Apollo, Domain Series 3000/4000 Technical Reference, 008778-03 | scanned manual, 209 pages | size, lights (3.7), supply (chapter 4), disk controller (fig. 5-3), front without cover (fig. 6-1), drives (figs. 6-2, 7-2), tape controller (fig. 8-2), main board (fig. 3-2) |
| kotelo-etu, logo-etu | one seller's photos of a real DN3500 | front, badge, lights, floppy drive |
| kotelo-takaa, liittimet-io, liittimet-kortit, kilpi | the same machine | rear, sockets, slots, the maker's label |
| sisus | the same machine from above, cover off | the whole inside |
| dn3000-2141 | a museum visitor's photo of a running DN3000 | which lights glow, the display on the middle of the unit |
| ocm-foo-apol | small photo of a stacked pair | vents of the side |

## Closed machine

| Item | What is modelled | Source | Mark |
|---|---|---|---|
| Size | 531 x 169 x 437 mm | Technical Reference | MEASURED |
| Louvre | ten bars every 12.74 mm, five of them short, chin below | kotelo-etu, logo-etu | SCALED |
| Badge | "apollo" drawn from circles and strokes, "DOMAIN SERIES 3500" | logo-etu | SCALED |
| Lights | PWR, D, C, B, A from the top, windows 11 x 2.5 mm in long grooves | logo-etu, 3.7 | SCALED |
| Floppy drive | lever, arrows, vents, green window | logo-etu | SCALED; its inside ESTIMATE |
| Vents of the sides | two rows of slots near the top | kotelo-etu | SCALED; the right side is taken as the left: ESTIMATE |
| Rear sheet, fans, sockets, switches | places to about 1 mm | kotelo-takaa, liittimet-io | SCALED |
| Depth of P1, P2 and the card brackets | 21 mm behind the sheet | from the scale of the close photos | SCALED, 6 mm either way |
| Slots | 7, 6, 3 and 2 in use, 5, 4 and 1 covered, 20.32 mm apart | liittimet-kortit | SCALED |
| Maker's label | words as printed, the name on one line in one letter size, test marks redrawn; no serial number, no bar code | liittimet-kortit | SCALED |
| Bare sheet | light galvanised steel, faint uneven tone; the photo's stains and rust left out | kotelo-takaa, liittimet-io | tone judged by eye |
| P1 | seven long openings in a ring, one in the middle, a contact in each | liittimet-io | SCALED |
| Labels | radio rules, voltage arrow, OUTPUT | kotelo-takaa | SCALED; the arrow label is taken for the maker's |
| Feet and underside | four round feet | none | ESTIMATE |

Left out: the paper label with handwriting, stains, scratches, serial number.

## Lights and parts that work

| Name | What | Lit |
|---|---|---|
| lamp_pwr | PWR, green | while the power is on |
| lamp_a to lamp_d | diagnostic lights, orange-red | set by software; in the photo of a running DN3000 A and D glow, B and C are dark. Meaning in normal use not known |
| lamp_floppy | window of the drive, green | while a diskette is read or written |
| lamp_rxlk, lamp_cnct | green and yellow light on the ring card | meaning not found, only the names |
| lever_floppy | lever of the drive | turns a quarter |
| button_power | rocker at the rear | the machine's power |

The angle through which the lever turns and the rocker's tilt are an ESTIMATE.

## Inside

One photo from straight above, its camera solved against the case (3.5 pixels mean error). Everything in it was placed from there; heights are
less sure than places, about 5 mm.

| Item | Source | Mark |
|---|---|---|
| Supply 212.6 x 150 mm, height 150, lid with its labels | sisus, chapter 4 | MEASURED, places SCALED. Small print one cannot read is grey lines; the two last, Japanese lines too |
| Drive cover with two steps and the battery label | sisus | SCALED; the Japanese line is a grey line |
| Floppy 41 x 145 x 201 mm, disk 83 x 146 x 208 mm | figs. 7-2, 6-2 | MEASURED; their looks under the cover ESTIMATE |
| Front sheet: air holes, window, notch | fig. 6-1, sisus | fields SCALED from a sketch, window ESTIMATE |
| Lamp board | its lead, which sisus shows passing behind the top edge of the front sheet and through the hole of the memory bracket | board and plug ESTIMATE; the lead passes the window of the front sheet |
| Plugs of the drives, the fan and the lamp board | none can be seen well | ESTIMATE; they come off before the parts they join |
| Middle fan, its holder and red plug | sisus | SCALED |
| Main board: 72 chips, packs, sockets, white-labelled memory chip, square chip, black sleeve | sisus | SCALED; what cards and drives hide is an ESTIMATE, as are the outline under the drives and the corner cut away under the supply |
| 68882 and 68030 in gold and purple | sisus | SCALED; the numbers follow the manual, the photo's print is too small |
| Memory: three boards with rails, fourth socket empty | sisus | SCALED; their chips ESTIMATE |
| Bracket over the memory boards | sisus | SCALED; the upright tongues ESTIMATE |
| Cards in slots 7, 6, 3, 2: row of parts along the top edge | sisus | SCALED; the faces below ESTIMATE. The color board is not laid out as fig. 10-5: the photo was followed |
| Network card in slot 6 | sisus, liittimet-kortit | the photographed machine has a Domain ring card, and the model shows it; the museum's emulated machine talks through a 3C505 Ethernet card, which no photo shows |
| What the card in slot 2 is | not found | it has a 37-way socket, a white plug and a red switch block |
| Cable looms | sisus | colours SCALED, routes simplified |
| Rail along the cards | sisus | its height ESTIMATE |

Order of taking apart: ESTIMATE from how the parts lie over one another; the manual gives none. That cover and plastic front come off together is
taken from fig. 6-1, "with the top cover removed", which shows the drives and the bare front sheet.

## Views and photos

| View | Photo |
|---|---|
| ref_etu | kotelo-etu |
| ref_paneeli | logo-etu |
| ref_taka | kotelo-takaa |
| ref_io | liittimet-io |
| ref_kortit | liittimet-kortit |
| [[-0.0035, 0.8037, -0.276], [0.017, -0.1598, -0.0091], 35.49, 1280, 960], turned 4.82 degrees, opened, first step | sisus |

## Table

`table_onyx`, 1200 x 800 x 720 mm: the unit (437) and the keyboard in front of it need more than the 700 mm of `table_es40`.
