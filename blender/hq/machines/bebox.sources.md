# BeBox (Dual603, production) - sources

Modelled: the production tower as sold, PowerPC 603e model of 1996, blue painted steel with a light front.
Abbreviations: **OS** = `open-sources-2026-12-22/bebox/`; **G** = `spa/public/posters/beos/gallery/` (openly licensed);
**VP** = stills in `video-frames/bebox/` from the video E0yv3veebDc, a production unit whose label reads BEI-2-603-133 (main reference, front and rear);
**VR** = stills there from _OHkrQYSmtE, an early blue unit (label "has not been approved by the FCC"), used for sizes and for how the case opens;
**JH** = rear photos on jdhodges.com/blog/bebox-beautifully-overbuilt-computer (production); **Be** = Be's own Dual603 page and hardware document of 1995.
**VM** = stills there from ylVbjqrJ3gk, a production front and top in close view; **VS** = from RkM9WbB8cWM, a 66 MHz unit without pillar caps;
**VQ** = from QhSdvigAVaA, a unit with a blue shell and a grey front; **VL** = from L1z1Uw4hKDY, insides only.
None of the 58 frames in `video-frames/bebox/` shows an all-grey prototype. VR, VS and VQ have a flat blue rear without the moulded port bezel, and VS and VQ have
the mains inlet above the outlet, so the rear follows VP and JH only. VM confirms the front, caps, badge and load bars. The underside is in no photo.
All stills and web photos were used for looking and measuring only; nothing of them is in the artwork.
MEASURED = from a published figure or connector standard; SCALED = read off photos after a camera or plane fit; ESTIMATE = not proved.

## The same mouldings on grey pre-production machines and blue production ones
Compared: pillars and caps, ribs, bay block, load-bar slots, badge recess, side combs (G 01, OS esiversio, against G 03, OS kotelo-edesta-2, VP). They match,
so G 01 and OS esiversio were also used for the camera fit of the front. Colours come from production photos only. G 02, a prototype rear, was not used.

## Main dimensions
| Item | Modelled | Source | Kind |
|---|---|---|---|
| Height, width, depth | 398 x 210 x 461 mm (15.68 x 8.28 x 18.15 in) | Be, via OS LAHTEET.md | MEASURED |
| Cover top without pillar caps | 388 | camera fit of G 03, G 01, OS (about 1.5 px) | SCALED |
| Steel cover width | 199 | rear fit with D-sub pitches as scale, VR rear | SCALED |
| Pillar plan | nose 28 wide, inner face from 74.6/8.5 back to 62/33 (x/y) | camera fit, foot and top outlines | SCALED |
| Ribbed panel | 11 peaks, 10.5 pitch, bowed 12 mm, z 9 to 388 | peaks counted in VP be-kilpi-etu; fit | SCALED; rib depth 3 is ESTIMATE |
| Bay block | 148.4 wide, z 190.7 to 367.5, 8.5 behind the nose | fit | SCALED |
| Rear recess depth | see "Rear" below | four-photo fit | SCALED |
| Feet | four, 9 high, 20 across | VR side still, VP | height SCALED, positions ESTIMATE |

## Front
| Item | Modelled | Source | Kind |
|---|---|---|---|
| Colours | cream, blue, navy, badge inks and load-bar green matched by eye and by sampling | VP, VR, VM, G 03 | ESTIMATE (each photo has its own light) |
| Badge | brushed plate 27.8 x 28.2, "Be" blue and red, two-colour bar, TM | outline traced from VR be-kilpi, size from VP be-kilpi-etu | SCALED |
| Load bars | slot 4 x 150 each side on the slanted faces, 16 LEDs on the left and 17 on the right behind clear strips, pitch 8.3; left lit 7, right 10, the 17th amber | G 03 (state shown), counted on the VR board still | SCALED |
| Two blanks, top | plain blue, 43 high | VP, G 03 | SCALED |
| CD-ROM | 148 x 42: door, jack, volume wheel, eject, lamp | VP etu, G 03 | SCALED. Moulded disc mark on the door traced from the drive front in VR, size and place from VP be-kilpi-etu |
| Floppy | 100 x 25 light bezel in a blue surround: open trough with flap, notch, ramp | VP etu-ja-kylki-b, VM etu-lahi, G 03 | trough depth ESTIMATE; rest SCALED |
| Pillar caps | 10 high, with seam | VP, G 01, OS kotelo-edesta-2; missing in G 03 | SCALED |
| Side combs | 62 slots a side, pitch 6.05, 23.5 long | count from VR side still, VP kylki-taka | SCALED |

## Rear (viewed from behind)
| Item | Modelled | Source | Kind |
|---|---|---|---|
| Arrangement of all ports | camera fit to the D-sub screws, about 1 mm | VP takapaneeli-suoraan, takaliittimet-lahi; agrees with VR, JH and the Commons photo Le_dos | SCALED |
| Depths and side margins of the recessed field | plate 16.6 behind the flush strip (22.5 fits nearly twice as badly), side margins from the same fit | camera fit of four photos together (VP x 2, VR x 2; 1-5 px) | SCALED |
| Mains switch | rocker in 26 x 29 frame | VP | SCALED |
| SCSI-2 | 50-pin high density, vertical | VP; Be | SCALED |
| Parallel | DB-25 female, vertical | VP; Be | MEASURED (standard) |
| Keyboard | 5-pin DIN, steel ring | VP; Be | SCALED |
| Mains outlet and inlet | C13 above, C14 below, red selector "230" | VP (the early unit VR has them the other way round) | MEASURED (standard), places SCALED |
| Fan grille | radius 39.6, three rings of four round-ended slots, four hub holes; light fan frame with paired struts, brown blades | VP | blade count and strut angles ESTIMATE; rest SCALED |
| Joysticks | 2 x DA-15 female | VP; Be | MEASURED (standard) |
| Serial | 4 x DE-9 male | VP; Be | MEASURED (standard) |
| Infrared | 3 x mini-DIN 6 | VP; Be | SCALED |
| Mouse | mini-DIN 6, PS/2, key up | VP; Be | SCALED |
| Jack posts | hexagonal with a round bore; copper coloured in the port field, steel on the parallel port | VP takapaneeli-suoraan | SCALED |
| GeekPort | DC-37 female | VP, JH; Be | MEASURED (standard) |
| MIDI | 4 x DIN 5: in, out, in, out | VP; Be | SCALED |
| Audio | phones and mic 3.5 mm; out and in RCA pairs, white left, red right | VP; Be | SCALED |
| Plastic port bezel, raised lettering, outlined Be mark | drawn lettering, wording and places from the photo | VP | SCALED; step heights ESTIMATE |
| Expansion slots | 8 (3 PCI above 5 ISA), pitch 20.32, blanks with a raised rib 80 x 10.4 and flat ends, "MADE IN TAIWAN" | VP label still; Be | pitch MEASURED; blanks in all slots: the cards in the photos are options and are left out |
| Approval label | silver, 74 x 37.5, CE / Canada / FCC / BEI-2-603-133 | VP taka-tyyppikilpi | SCALED; the serial label above it is left out on purpose |
| Cover screws | two brass slotted | VP | SCALED |

## Opening and inside faces
| Item | Modelled | Source | Kind |
|---|---|---|---|
| Cover and front | slide off forwards as one assembly after two rear screws | video QhSdvigAVaA 87-107 s; VR etu-ilman-etulevya | SCALED |
| Underside | plain sheet, four feet | in no photo | ESTIMATE |
| Chassis | bare sheet, viewer's left side open, right side closed, drive opening | VR etu-ilman-etulevya | openings simplified, ESTIMATE |
| LED board | green, 16 and 17 LEDs, four chips, header, two buttons, etched Be mark | VR etu-ilman-etulevya, VP led-etukortti | SCALED; other small parts left out |
| Power supply | plain closed sheet box | VR taka-ja-kylki-auki | height SCALED, length ESTIMATE; the slot for the leads is a real hole, open below (ESTIMATE) |

## Desk set
Tower alone. The monitor in G 03 is seen only from the front and carries a house brand, and the keyboard is not identified, so neither can be modelled truthfully.

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Monitor shown beside the tower | Gateway 2000 Vivitron 1572, `mon_bebox`, at (385, 0, 60) mm, turned -0.2 rad | `gateway.sources.md` | a stand-in of the period chosen for the hall, NOT a documented BeBox monitor |

## Photo requests
104 (rear), 105 (sides, top, load bars), 106 (production front, rear, badge). The stills answer nearly all of them; only the underside is still unseen.

## Views to compare
| view | photo path |
|---|---|
| ref_front03 | G 03-production-bebox-in-use-386488165.webp |
| ref_front133 | video-frames/bebox/case/etu-ja-kylki-b-E0yv3veebDc-09m00s.jpg |
| ref_side | video-frames/bebox/case/kylki-taka-E0yv3veebDc-02m00s.jpg |
| ref_rear | video-frames/bebox/case/taka-E0yv3veebDc-02m05s.jpg |
| ref_ports | video-frames/bebox/ports/takapaneeli-suoraan-E0yv3veebDc-05m50s.jpg |
| ref_badge | video-frames/bebox/logos/be-kilpi-etu-E0yv3veebDc-07m45s.jpg |
| ref_label | video-frames/bebox/logos/taka-tyyppikilpi-E0yv3veebDc-11m25s.jpg |

## Inside

The open unit is a Dual603e-133, the machine the closed model follows (rear label BEI-2-603-133). Files: `bebox_layout.py` (places),
`bebox_inart.py` (drawn artwork), `bebox_boards.py`, `bebox_units.py`, `bebox_open.py`.

| What | From |
|---|---|
| Main board, places of all visible parts | Photo "Bebox.les entrailles", Popolon, CC BY-SA 3.0, Wikimedia Commons. The camera was solved from 26 contacts of the ISA and PCI connectors and the corners of the analyser socket; about 0.4 mm is left over |
| Upper front corner of the board | video `_OHkrQYSmtE`, 06:30, squared up on the same frame |
| Heat sinks, two processors, four memory modules, supply labels and louvres, drive cage, shelf, loudspeaker lead | video `E0yv3veebDc`, 04:20 to 11:35 |
| Port board (ASSY 830 0002-08): chips, solder joints, print | the Commons photo, squared up; connectors where the closed model has them |
| Hard disk lying across the shelf, ribbon over its edge | video `QhSdvigAVaA`, 01:30 |
| Hard disk's lid and label | video `_OHkrQYSmtE`, 06:40, a Quantum Fireball; without its numbers and the logo of the computer maker it came from |
| Names of the chips | print in the photos; MPC105, 82378ZB and 53C810 also in the dingusppc notes on the BeBox and in Be's hardware page as kept at ludd.ltu.se |

ESTIMATE:

- the main board behind the power supply (rear upper corner), where the 53C810 is placed because the documents name it and no photo shows it elsewhere
- the rear edge of the board, its solder side, and the bodies of the connectors behind the port board
- heights of the small parts; standard package sizes for the rest
- bodies and rear connectors of the two drives, inside of the diskette drive
- how the shelf, the cage and the port panel are fastened; vent slots of the side sheet
- route of the diskette cable, lengths and bends of all cables

Left out: the additional front fan and the memory card adapter of the machine in the video, expansion cards, a cable between the LED
board and the main board (none can be followed in a photo). Serial numbers and dates are not drawn.
