# Panasonic FS-A1GT (MSX turbo R, 1992): sources

Station `msxturbor`. Photo paths are below `ref/fsa1gt/fsa1gt/`, kept for local comparison only; nothing in the
repository is copied from them. Letters used below:

| | photo | what it shows |
|---|---|---|
| A | `open-sources/muu-1000bit-1.jpg` | whole computer from the front, slightly above |
| B | `more/case/etuviisto-pQ0KiWGLr6I-00m10s.jpg` | front right, powered on |
| C | `more/case/kylki-viisto-6NM0hILxL2E-03m15s.jpg` | left side |
| D | `more/case/taka-ylaviisto-6NM0hILxL2E-04m20s.jpg` | rear edge, from above only |
| E | `more/keyboard/paalta-suoraan-6NM0hILxL2E-03m05s.jpg` | keyboard |
| F | `more/vents/ylaritilat-ja-moduulipaikat-6NM0hILxL2E-05m25s.jpg` | lid, right part, one plug at the rear |
| K | `more/logos/gt-kilpi-ja-nappaimet-6NM0hILxL2E-03m40s.jpg` | GT mark, front strip, notice film |
| L | `more/logos/paalikansi-teksti-pQ0KiWGLr6I-00m25s.jpg` | print on the lid |
| M | `more/logos/gt-kilpi-moduulipaikka-pQ0KiWGLr6I-00m20s.jpg` | GT mark, cartridge in the upper slot |
| N | `more/cables/av-johto-6NM0hILxL2E-02m20s.jpg`, `more/cables/virtapistoke-6NM0hILxL2E-06m15s.jpg` | AV lead, mains plug |
| ST | the museum's gallery photo of the sister model FS-A1ST (CC BY-SA 2.0, Tilemahos Efthimiadis) | lower shell, key legends only |

The gallery photo shows an FS-A1ST, not a GT, so the page has no photo.

**Scale.** No published dimensions were found. All six cameras were solved together (error 0.1 to 1.5 pixels on the
points used); the scale comes from a key pitch of 19.05 mm, itself an assumption (the standard pitch). SCALED therefore
means about 2 percent, plus that assumption. Everything measured from the desk upward also rests on the lid being level.

| item | modelled | source | |
|---|---|---|---|
| Overall size | 418 W x 292 D x 87 H mm | A to F | SCALED; height +-5 mm, ESTIMATE of the desk level |
| Deck | 401 mm wide, 7.5 degree slope, front corners R22 | A, B, C, E | SCALED |
| Hump and front strip | strip 32 mm high, top falling at both ends, sloping cheeks beside the deck | A, B, C, M | SCALED |
| Rear block | lid 65.7 mm high, round ridge, seams, step at the right | A, D, F | SCALED |
| Vents | 24 gaps, pitch 15.0 mm, 4.7 wide, running down the rear edge; fine ribs in the floor | A, D, F, L | SCALED; rib count ESTIMATE |
| Upper cartridge slot | flap 119 mm wide, finger recess 18 mm, hinge at the rear | A, F, M | SCALED |
| Lower shell, feet | dark, set in about 13 mm, four round feet | ST | ESTIMATE; no photo of a GT's underside |
| Keyboard | 88 keys: pitch 19.05, white and grey caps, low function keys, number pad, four cursor keys with two round dishes, raised oval on PAUSE | A, B, E, K | SCALED |
| Key legends | Latin, kana, small kana, framed graph characters | A, E, K, ST | drawn from photos. Uncertain: graph characters on -, yen and [; upper legends of CAPS, INS and DEL |
| Function table over F1 to DEL | three printed tables | A, M | drawn; row 2 of columns 1 and 2 uncertain. Missing on the unit of E |
| Notice film | seven lines about the backup batteries | K, B | drawn from K |
| MSX VIEW badge | 44.6 x 17.8 mm, a black and a clear half | A, B, E | SCALED; the tiny line under the words cannot be read and is left out |
| A1 and GT mark | traced as polygons from K and A squared up | K, A, M | SCALED |
| Panasonic wordmark | Nimbus Sans Bold, thickened | A, B | close to the real letters, not traced |
| Front strip | autofire lamp and slider, software switch, reset lever, lamp window with six lamps, MIC hole, 11 ribs | A, B, K, M | SCALED |
| Lid prints | DOUBLE SLOTS, PERSONAL COMPUTER FS-A1GT, turbo R mark, FDD arrow | L, F, A | SCALED; second line of the slot caution uncertain |
| Power switch | ivory slide on the left flank | C, D | place SCALED, size ESTIMATE |
| Joystick sockets | two 9-pin male sockets in the right edge of the deck | B shows one plug; kind and count from faq.msxnet.org/connector.html | second position ESTIMATE |
| Disk slot and eject button | 94 mm slit in the right side | arrow on the lid proves the side; no photo | ESTIMATE |
| Rear cartridge slot | collar standing out of the rear, x -104 to +49 mm | D (its top edge) | width SCALED, height and flaps ESTIMATE |
| Rear socket panel | from left to right in front view: 14-pin printer, MIDI OUT, MIDI IN, 8-pin DIN (RGB), S-Video, video phono, audio phono | kinds: tromax.webnode.es and faq.msxnet.org/connector.html; F proves only one round plug at x = 146 mm | order, spacing and height ESTIMATE; labels unknown and left out; a possible second RGB socket is not modelled |
| AV lead | round plug, yellow and white phono plugs | N | SCALED; that it belongs in the 8-pin socket is an ESTIMATE |
| Mains lead | captive two-core cord at x = -126 mm | A, D, N | place SCALED, height ESTIMATE; its plug is beyond the desk edge |
| Case parting, screws | upper half lifts 120 mm | none | ESTIMATE |
| Colours | case #81878c, keys #d3d2cc, #8e9192, #a5a8a9, PAUSE #73797f | A, B, C against each other | ESTIMATE |

**Screen.** `tv_fidelity14.py`: a British Fidelity 14 inch television of the early 1980s. It takes the place of a
Japanese monitor and was never sold with this computer; its own table is in `spectrum.sources.md`. It has only an aerial
socket and the FS-A1GT has no aerial output, so no signal lead joins the two: the AV lead ends free on the desk.
The mouse is left out.

Fonts: Noto Sans JP and Michroma (both OFL, google/fonts), Nimbus Sans.
