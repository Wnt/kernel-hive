# Sun Fire V120 with PGX64: sources

MEASURED = stated by Sun or a standard. SCALED = read off Sun's drawing or a photo with a known scale. ESTIMATE = judged by eye.

## The unit

The Sun Fire V120 of 2001 with a 650 MHz UltraSPARC IIi, one memory module of 512 MB, one 36 GB disk, the slim CD-ROM drive and a PGX64 graphics card.
Left and right are as seen from the front.

- GUIDE: Netra 120 and Sun Fire V120 Server User's Guide, 816-2090-10, December 2001. It is also the service manual.
- HANDBOOK: Sun System Handbook 3.4, pages of the Sun Fire V120: front picture, line drawings of the rear and of the open server, part drawings.
- WIKI: photos of a real V120 on the Doge Microsystems wiki (dogemicrosystems.ca/wiki/Sun_Fire_V120), numbered 01 to 21.
- CARD: photos of a PGX64 (370-4362) at Flagship Technologies; PGX64 Installation Guide 806-6548-10, figures 1-1 and 1-2.
- FACTS: Sun Fire V120 Server, Just the Facts.

No licence is stated for any of these pictures. They were used for comparison only and everything here is drawn anew; that is also why the card has no photo.

On purpose: no mains leads and no network cables, so that the sockets stay visible; no serial numbers, bar codes with content, asset or owners' labels,
stamps or unit dates.

## Server, closed

| Item | Modelled | Source | Status |
|---|---|---|---|
| Size | 43.6 x 436.7 x 478 mm; 472.7 mm over the rack brackets; 476.4 mm from bezel to rear sheet; 490 mm with the lid's handle | GUIDE p. 1-3, FACTS p. 14 | MEASURED |
| Bezel | two eye-shaped openings, frame of the drive, grips, perforated screen, plain plate at the right | HANDBOOK front picture through a solved camera; WIKI 01 | SCALED |
| Depth of the bezel's shapes | 20 mm in all, screen 15.5 mm behind the face | WIKI 01, 06 | ESTIMATE |
| Sun mark, "SunFire V120" | raised silver mark; orange and white badge | WIKI 01, HANDBOOK | place and size SCALED, letterform close, not the same |
| Lid | one sheet, white mark 378.5 mm wide, captive screw, pressed handle | WIKI 02, 04; HANDBOOK top drawing | SCALED; height of the handle ESTIMATE |
| Runners and rack brackets | three-stepped plastic runner, 3 screws; bracket with 2 screws and an ear with 2 slots | WIKI 03, 01 | SCALED; the right side is the left one mirrored, no straight photo of it was found |
| Rear: supply, rocker, fan holes, earth studs, serial A and B, network 0 and 1, USB 0 and 1, SCSI, retention plate | places within about 0.5 mm; round holes in six rows of 13 and 14 | HANDBOOK rear drawing, WIKI 04 | SCALED |
| Legends at the rear | A LOM, B SERIAL, NET 0, NET 1, LINK, SCSI LVD/SE, 0 and 1 at USB, signs | WIKI 04 | read from the photo |
| Graphics card at the rear | nickel bracket with one HD15 | HANDBOOK rear drawing with a card in the slot; CARD | SCALED |
| Underside | nuts, holes, slots, rating label, caution label | WIKI 05, flat fit on the corners | places SCALED; the small print is drawn as lines |
| CD-ROM drive | black slim front, button, lamp window, pinhole, Compact Disc sign | HANDBOOK front picture; close-up of the sister V100's drive | SCALED |
| Colours | bezel slate violet, lid dark grey, runners black violet, steel blue grey | HANDBOOK front picture and WIKI, which differ in brightness; no Sun paint code found | by eye |

## The set

| Item | Modelled | Source | Status |
|---|---|---|---|
| Display | companion `mon_gdm5410` | see `mon_gdm5410/sources.md` | as there |
| Keyboard and mouse | Sun Type 6, USB, by the functions of `ultra80_desk` and `blade1000` | `blade1000/sources.md`; FACTS: the USB ports take a keyboard and a mouse | as there |
| Leads | keyboard in USB 0, mouse in the keyboard | sockets as on the machine | routes ESTIMATE |
| Server flat on the desk | - | made for a rack; Sun: "designed to be a headless server" | our choice |

## Lamps and parts that open

Code: `live.py`.

| Lamp | Place | Meaning | Colour when lit |
|---|---|---|---|
| `lamp_power` | front, top left | the server runs; dark in standby | green (GUIDE p. 10-12, HANDBOOK picture) |
| `lamp_fault` | beside it, spanner | steady: a fault it can live with; flashing: a fatal one; dark in normal use | amber (GUIDE p. 10-12) |
| `lamp_rear_fault`, `lamp_rear_power` | rear, right end | repeat the two of the front | amber, green (GUIDE p. 10-13) |
| `lamp_link_0`, `lamp_link_1` | rear, beside the network sockets | the port has a link; dark, since no cable is plugged in | green (WIKI 04) |
| `lamp_cd` | CD-ROM drive | activity | green, ESTIMATE |
| `lamp_num`, `lamp_caps`, `lamp_scroll`, `lamp_compose` | keyboard | the lock and Compose lamps | green, as on the Blade 1000 |

| Part | Motion | Source |
|---|---|---|
| `tray_cd` | the whole front of the drive slides out 132 mm with the tray | GUIDE ch. 4 for the drive; hollow, hub and lens ESTIMATE |
| `button_cd` | pressed 0.9 mm, opens the tray | HANDBOOK front picture |

Not made to open: the disks, which are reached only without the bezel, and the rocker switch at the rear, which only sends a signal.

## Inside

Files: `inlayout.py` (places), `inart.py`, `inprints.py`, `inlabel.py` (prints), `board.py`, `units.py`, `open.py`.
Order of the steps: GUIDE chapters 4 and 11 and the service label under the lid (WIKI 08). One step differs: the support block comes off before the power
supply, not after it.

| Item | Modelled | Source | Status |
|---|---|---|---|
| System board | outline, 5 large chips, 26 smaller ones, capacitors, sockets, print | WIKI 11 laid over HANDBOOK's top drawing by 16 common points | SCALED, within 5 mm |
| Heights on the board, board 6.6 mm over the desk | - | from the sockets at the rear | ESTIMATE |
| Smallest parts, tracks, vias, solder side | drawn by lot, as dense as on the photo | WIKI 11 | ESTIMATE |
| Chip names | LSI Logic, SME2300BGA, SME2411BGA, SME2212QFP, ALi M1535D, Pulse H1012, M48T59Y, FJ2+ LOM, FJ2+ OBP | WIKI 11, 12, 13 | read from the photos |
| Processor | violet ceramic, metal lid, pins | WIKI 14, 15 | wording read, shape SCALED; number of pins simplified |
| Heat sink | grey hood, copper fins, clip, brown strip | WIKI 09, 20, 21 | SCALED; the clip simplified |
| Memory module | 133.35 x 43 mm, 512 MB, 370-4281 | WIKI 17; JEDEC length | MEASURED length, height SCALED, lean of 33 degrees ESTIMATE |
| PGX64 | parts, contacts, names | CARD | SCALED; length 174.6 mm taken as that of a short PCI card, ESTIMATE |
| Power supply | box, Delta and Sun labels, wires, fan 4 | WIKI 09, 10; HANDBOOK top drawing | SCALED; the course of the wires ESTIMATE; Chinese words and approval marks left out |
| Fans 1 to 3, duct, card rail | - | WIKI 09, 13; HANDBOOK top drawing; GUIDE figures 11-6, 11-10 | SCALED in plan, heights ESTIMATE |
| Card reader, configuration card, holder | - | WIKI 06, 09; HANDBOOK | SCALED in plan; the holder is shallower than the real one, ESTIMATE |
| Paddleboard, two ribbon cables, clamp | - | WIKI 09; HANDBOOK; GUIDE figure 11-3 | shapes SCALED, course ESTIMATE |
| Disk cages, grilles | - | WIKI 06, 07, 09 | SCALED; the pressed pads at the front edge of the cage are left out |
| Disk | Seagate ST336607LC on Sun's bracket | WIKI 18, 19, 07 | SCALED; latch simplified |
| CD-ROM drive body | cut corner, connector | HANDBOOK drawing | SCALED; no photo, details ESTIMATE |
| Service label | panels, headings, notes | WIKI 08 | wording read; the hand drawings simplified, ESTIMATE |

## Reference views

| View | Photo |
|---|---|
| `ref_etu` | HANDBOOK front picture (`v120/kasikirja-zoom-front.jpg`) |
| `ref_etu2` | WIKI 01 (`v120/doge-01-front.jpg`) |
| `ref_taka` | WIKI 04 (`v120/doge-04-rear.jpg`) |
| `ref_paalta` | WIKI 02 (`v120/doge-02-top.jpg`) |
| `ref_sivu` | WIKI 03 (`v120/doge-03-side.jpg`) |
| `ref_pohja` | WIKI 05 (`v120/doge-05-underside.jpg`) |
