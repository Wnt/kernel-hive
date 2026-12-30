# Home-built PC in a black Corsair 4000D Airflow: what each detail is modelled from

Code: `model.py`, `case.py`, `tray.py` (shroud, tray, cable cover, floor), `rear.py`, `c4000d_in.py`, `art.py`, `board.py`, `far.py`, `k380.py` (keyboard); the monitor and mouse are imported from `h500/desk.py` and `h500/desk_art.py` (see `h500/sources.md`).
The photos are private references for comparison only: neither in this repo nor on any page, and never a texture. All artwork is drawn.
Short names. C1 = Corsair's straight front picture of the black Airflow; C2 = Corsair's front three-quarter picture; R = review photos of the white Airflow (same frame, other colour); V1 = video `NclNV9gj6kw` and V2 = `KwgliCFg6lA` (black Airflow); B = review photo of one built machine, straight from the left (bit-tech); S = review photo of the empty white case, straight from the left; U = the same case from below; AM = ASUS Maximus VI Formula manual, p. 2-16; K = Logitech's 2015 straight-down picture of the grey US K380 (650 x 360); KJ = sharp photo of the Japanese K380, Wikimedia Commons, `Logicool_K380_Japanese_bluetooth_keyboard.jpg`.
V2 also shows a 4000X with a glass front, and the plain 4000D has a closed front: neither was used.
MEASURED = printed by a maker or a standard; SCALED = read off photos against a known size; ESTIMATE = no source shows it well enough; PENDING = unknown, needs a photo.

W = Wikimedia Commons, an empty black Airflow without its glass, oblique from the front left: <https://commons.wikimedia.org/wiki/File:Corsair_4000D_Airflow_mid-tower_ATX_case.tif>
(author and licence are on that page; they were not in the list it came with). Only looked at.

How the scaling was done: C1 is 900 x 1837 pixels for 230 x 466 mm. The white rear was squared up from its corner points to 4 pixels a mm. B was scaled by the ATX board (244 x 305 mm).

| Item | Modelled | Source | Status |
|---|---|---|---|
| Case, outside | 230 wide, 466 high, 453 deep with the thumbscrews (441 without) | Corsair CC-9011200-WW; two side photos agree on 441 | MEASURED, SCALED |
| Plastic front frame | 26 deep; opening 220 wide; cheeks curve in from 5 to 20 mm, then a black gap | C1, C2, V1 | outline SCALED, curve ESTIMATE |
| Arch and front feet | arch at 16.2 mm, legs to X 94 mm | C1 | SCALED |
| Front panel | steel, 179 x 432.6 mm, lifts off | C1, R | SCALED |
| Front holes | 14 columns of triangles, side 12.0 mm, ribs 1.9 mm, corners 0.8 mm, 924 places, six left out round the badge | C1, checked on V1 | SCALED |
| Sheet thickness | two see-through sheets 1.1 mm apart | - | ESTIMATE |
| Badge | sail mark, 13.7 x 13 mm, light grey print, middle 58.9 mm up | C1, traced from Corsair's enlarged picture | SCALED |
| Front dust filter | fine net 11 mm behind the panel, darkened | R, V1 | place SCALED, net ESTIMATE |
| Front fan | one 120 mm, middle place, taken to be the same fan as the rear one; steel sheet with three openings | R, V1; blades W | SCALED |
| Roof | recess 355 x 206 mm, front edge 44 mm behind the seam | R, V2 | SCALED |
| Roof holes and slots | triangles 12 mm, three groups of three slots | R from above | SCALED to about 2 mm |
| Magnetic top filter | triangle net of 2.0 mm pitch, frame; lifts off | V2 | SCALED |
| Lime pull tab | 26 x 11 mm, "CORSAIR", rear edge | R, V2 | SCALED |
| Power button | 13.2 mm square, X -30.5 | R, V2 | SCALED |
| Top USB 3.0 Type-A | yellow tongue, X -11.3, length along the depth | R, V2 | SCALED, mating size MEASURED |
| Top USB-C | X 2.9 | R, V2 | SCALED |
| Top headset jack | 3.5 mm, X 16.8, glossy black ring round a deep hole | R, V2 | SCALED |
| Reset button | 6.5 mm square, X 32 | R, V2 | SCALED |
| Icons | in front of the ports; second mark under the USB-C | V2 | SCALED |
| Glass door | smoked tempered glass, whole left side, 429 mm high | C2, V1 | size SCALED, tint ESTIMATE |
| Right door | plain steel | V1, V2 | SCALED |
| Case thumbscrews | four, knurled, black with a lime ring | V2 | SCALED |
| Rear feet, bottom filter with pull tab | 49 x 35 mm feet; six-window frame | R, V1, V2 | outline SCALED, depths ESTIMATE |
| Rear fan grille | 12 and 16 columns, triangle side 8.33 mm, 17 rows | R squared up, checked on V1 | SCALED |
| Rear fan | 120 mm, screws at the upper ends of their slots; seven broad curved blades, plain black hub on the inside, arms and label (mark, white half) on the rear | W, R, V1 | SCALED, small text ESTIMATE |
| Fan screw slots, rivets, screws, keyhole | four slots 32 mm long, eleven rivets | R | SCALED |
| Approval label | under the grille, as on the black case; no serial number | V1 | place SCALED, small text partly ESTIMATE |
| I/O opening and recess | 44.45 x 158.75 mm; recess 12 mm deep | ATX standard; R | MEASURED; depth ESTIMATE |
| Slot covers | seven, 20.25 mm apart, two rows of triangles | R, V1 | SCALED |
| Feet and screws of the slots | feet 11 x 20 mm folded to the rear, flat in the recess's side towards the glass, each with a notch and a hole; pan heads with a flange, 9.4 mm across, 6.6 mm above the middle of the slot and turned towards the glass; tips seen from behind. The graphics card's double foot has one screw; the hole above it is empty, as in the photo | B at 10.3 pixels a mm (scale from the 20.25 mm between slots); the tips on R | SCALED to about 1 mm, thickness ESTIMATE |
| Upright slots | two, own bracket with two knurled screws, folded feet; covers closed at both ends of their field of holes | R, V1, W | SCALED |
| Power supply opening | 142 x 72.1 mm in a raised frame: stepped corners, four slots, two notches, a pierced round tab | R, V1 (empty and with a supply) | SCALED |
| Power supply, rear | Corsair RM850, all black: hexagon holes 3.9 mm apart, standing inlet with two screwed ears, switch, upright label. V1 shows another, grey unit; an RM850 is what Corsair's own picture of a built 4000D shows (`sisus-oikea-koottuna.webp`), and in B the supply is hidden | Corsair's straight picture `psu-rm850-corsair-02.webp` at 9.57 pixels a mm, turned by half a turn because the fan looks down; place in the opening from its screw holes against the four case screws, which agree to 2 mm | SCALED; inlet and switch are the shared standard parts |
| Mains inlet and switch | IEC C14; left empty, no cord | IEC 60320 | MEASURED |
| Motherboard | ASUS Maximus VI Formula | B: name printed on the board | places SCALED, heights ESTIMATE |
| Rear ports of the board | two buttons, 4 x USB 2.0, 4 x USB 3.0, optical, HDMI, DisplayPort, LAN, 2 x USB 3.0, six audio jacks | AM | kinds and order MEASURED; order within the HDMI group, spacing, shield ESTIMATE (PENDING a photo) |
| Audio jack colours | pink, orange, green, black, blue, grey | common colour code | ESTIMATE of the places |
| Graphics card | Nvidia GeForce GTX 980 reference card, 267 x 111 mm | B: shape of the shroud and backplate | side SCALED; under side ESTIMATE |
| Card outputs | DVI-I, HDMI, 3 x DisplayPort | Nvidia's specification | kinds MEASURED, arrangement ESTIMATE (PENDING a photo) |
| Cooler | Gelid Tranquillo Rev.3, 120 mm fan, wire clips | B: name on the top fin; `cooler-tranquillo3-03.jpg` from behind; maker's figures 65 x 130 x 153.5 mm from a search summary, the maker's page was not opened | outline SCALED, 68 x 129 mm for the fins alone: 65 x 130 is therefore taken as the size without the fan, which adds 25 mm in B. Height 153.5 mm from the processor to the pipe ends after that summary; fin stack 107 mm and the gap of 43 mm under it SCALED from the photo from behind to about 5 mm |
| Name on the cooler | stamped "Tranquillo", "REV" and a large 3, only the edges shadowed, 57 x 24 mm | traced from B at 12 pixels a photo pixel | SCALED |
| Memory | one red module in the third socket | B | SCALED; make not seen |
| Leads inside | main lead with ten colours and black sleeve, two plugs in the card's side with a flat ribbon into the shroud's front gap, fan, board 12 V | B | routes SCALED, depth ESTIMATE; eight of the card's twelve leads are drawn |
| Shroud over the supply | field of triangular holes, 12 mm pitch, 11 rows of 10.4 mm, from 51 to 267 mm in front of the rear edge, 27 mm margin towards the glass; two cutouts of about 87 x 35 mm at the tray's edge; open gap from 350 mm forward; two screw heads; "//4000D" upright | V2 (black, from above), S | SCALED; dark plate under the holes stands for the supply |
| Motherboard tray | through window 185 x 120 mm with 12 mm corners, 46 to 231 mm from the rear edge; raised field with two ears and four slots; nine standoffs, nine screw bosses, six cable-tie slots, two cable openings in the upper edge, two lead clips | S and V2, each scaled by its own ATX standoffs (157.48 + 69.85 mm, 154.94 + 127 mm) | SCALED; the opening behind the cable cover and the heights are ESTIMATE; the stamped letters are left out |
| Cable cover | bent sheet, flat from 296 to 326 mm, slanting to the tray at 350 mm; "CORSAIR" upright, lime square | S, V1 | SCALED, 35 mm height ESTIMATE |
| Plate between cover and front fans | two raised squares, three small slots | S, V1 | SCALED |
| Lower edge of the right side frame | lip 6 mm high between two corner plates 20 mm high | `sisus-oikea-suoraan.jpg` | SCALED |
| Hook slots of the side frames | four in the front post, two in the rear one | S, V2 | SCALED; the right side is taken to be the same |
| Floor | shallow field 161 x 189 mm, three ribs across the case, square holes, four cable-tie slots | U, V1; squared up from the four feet | SCALED to about 5 mm, depths ESTIMATE; which way the field is pressed is not certain |
| Monitor | HP EliteDisplay E232, 23 inch, not the proposed 24: the only one shown from all sides | HP support pages; three videos | MEASURED panel, see `h500/sources.md` |
| Keyboard | Logitech K380, dark grey, 279 x 124 mm, 16 mm high | Logitech's figures | MEASURED |
| Keys | 79, US layout: round 18.15 mm apart, pills for the rest, yellow F1 to F3 | K at 2.28 pixels a mm | SCALED |
| Legends and pictures on the keys | all rows, second legends in grey, bars on F and J | K; shapes checked on KJ, whose layout is another | SCALED |
| Wordmark `logitech` | 21 mm wide, drawn from strokes, the g's tail a separate arc | K; the letters l, o, g, i, c also on KJ | SCALED |
| Lights | three small lenses, over F1 to F3, dark: see Lamps | K, checked on the video still `k380-us-asettelu-suoraan-ylhaalta` | SCALED |
| Key height and dish, slope of the case | 2.2 mm, 0.4 mm, 7.6 to 13.8 mm | an oblique video still | ESTIMATE |
| Power switch | left edge, 20 mm from the rear | the same still, partly visible | place SCALED, shape ESTIMATE |
| Underside: battery hump, feet | plain | no photo | ESTIMATE (PENDING a photo) |
| Mouse | Logitech M100, 113 x 62 x 38 mm | Logitech product page, one photo from above | MEASURED, profile ESTIMATE |
| Hooks of the glass door | steel strips inside with four hooks each, seen when it is open | after the steel door in V1, at the heights of the slots in S | ESTIMATE |
| Plugs | DisplayPort in the card, mouse in a blue USB port; the keyboard is wireless and has no lead | standards | mating sizes MEASURED, grips ESTIMATE |
| Screen picture | Haiku desktop, 1280 x 800 | the museum's own still | 16:10 on a 16:9 panel: unlit bars left and right, not stretched |

`fill_` parts, absent from the `--case` build: everything the builder added (board, card, cooler, memory, supply, shield, leads).
Left out: mains cords, serial numbers.

## Lamps

Code: `live.py`. All stand dark in the model, as before. Nothing opens: the case has no drive bay to the outside.

| Lamp | Place and unlit look | Meaning | Colour when lit |
|---|---|---|---|
| `lamp_power` | the sign on the power button, grey when off: V2 (`must-etuportit`) | the machine is on | cold white, `liittimet-ylapaneeli-lahikuva.jpg` (a running white 4000D) |
| `lamp_monitor` | last button of the HP E232, see `h500/sources.md` | display on | white, ESTIMATE |
| `lamp_channel_0` to `_2` | lenses over F1 to F3, grey when off: K, `k380-us-asettelu-suoraan-ylhaalta` | "Bluetooth status lights: show state of Bluetooth connection" (Logitech's K380 guide); they are not lit in steady use | white, ESTIMATE |

The case has no drive lamp: the row of ports shows none and the reset button is plain black. The K380 has no lock lamps (Logitech lists a battery light and three channel
lights). Its battery light is on the side according to Logitech's guide; no photo here shows it, so it is left out: PENDING.

## Inside

Drawn by `open.py` (parts, steps, motions), `mb.py` (motherboard, processor, memory), `gpu.py` (graphics card and its
leads), `units.py` (cooler, power supply, drive cage, brackets, cables, dust filter), `layout.py` (tables of places),
`shop.py` (helpers), `inart.py` and `prints.py` (atlas). The set-up and the places are the closed model's.
Main sources: `muut/kuvat/c4000d/sisus-vasen-koottuna.jpg` (the built machine, left side, straight on), `sisus-oikea-suoraan.jpg` (empty
case, right side, straight on), frames of three videos in `videot/tulokset/c4000d/`, and photos of the bare parts in `muut/kuvat/c4000d-osat/`
(addresses in its `LAHTEET.md`).

| Part | What | Source | Status |
|---|---|---|---|
| Motherboard | ASUS Maximus VI Formula, 305 x 244 mm: slots, sockets, headers, holes, armour with its windows | `board-m6f-01.jpg` squared up; drawing in `ohje-m6f.pdf`; the built machine | SCALED, the three agree to 1 to 2 mm; heights ESTIMATE from oblique photos |
| Its prints | words of the armour, headers' names | the same, manual | SEEN or from the manual; tracks and small parts by density; serial label left blank. The board's revision was not read |
| Its back | armour plate, openings, screws, brand's eye | `board-m6f-02.jpg` squared up | SCALED; the solder side in the openings ESTIMATE; PENDING: request 459 |
| Rear sockets | bodies behind the shield | kinds and order of the closed model | depth and outline of the bodies ESTIMATE |
| Processor | LGA1150 package, 37.5 mm | `cpu-lga1150-01/03/04.jpg` | SCALED; model unknown, so only the family's name is printed; field of lands simplified |
| Socket latch | frame, bar and lever | `board-m6f-03.jpg` | SCALED, the turn of 118 degrees ESTIMATE |
| Memory | one red DDR3 module, 133.35 mm | the built machine; `ram-hyperxfury-red-*.jpg` for the kind of spreader | outline SCALED; the make cannot be read, so no name is given; pattern after the example |
| Cooler | Gelid Tranquillo Rev.3: 45 fins, four pipes | the built machine, `cooler-tranquillo3-*.jpg` | outline and pipe ends SCALED; the number of fins, the way of the pipes behind the first fin, the base, its underside and the mounting ESTIMATE, by the sister models `sisar-tranquillo1/4-*`; PENDING: request 458 |
| Cooler fan | 120 mm, two wire clips, lead | the built machine | SCALED from the side; back ESTIMATE |
| Graphics card | GeForce GTX 980, reference cooler: face, back plate, ends | `gpu-gtx980-01/02/03/06.jpg` | SCALED, 267 x 98 mm; the blower's 44 blades ESTIMATE |
| Power supply | Corsair RM850 of 2019, 150 x 86 x 160 mm; fan grille of 17 bars 7.9 mm apart and three rings of 25, 41 and 57 mm radius | `psu-rm850-corsair-*.webp`, `psu-rm850-11.jpg` | SCALED; label's small print shortened, serial number left out; pins of the sockets simplified; rear as in the closed model |
| Drive cage and trays | cage 110 x 152 x 84 mm, two trays with six windows, two knurled screws | `cage-4000d-levykelkat.jpg`, `sisus-levykelkat.jpg`, frames `must-levykehikko`, `must-levykelkka` | SCALED across and up; depth into the case ESTIMATE; no drives were seen, none are shown |
| SSD brackets | two frames, window 48 x 61.5 mm, one thumbscrew each | `sisus-oikea-suoraan.jpg`, `ssd-4000d-kiinnikkeet-01/02.jpg` | SCALED |
| Cable channel | three straps with the maker's sail, three screws, the front panel's leads | `sisus-oikea-suoraan.jpg`, `sisus-kaapelireitti.webp` | SCALED; number of leads and their ends ESTIMATE |
| Cables | 24-pin, processor and graphics leads | the built machine for all in front of the tray | colours and way in front SEEN; behind the tray and under the shroud ESTIMATE: the plugs hang free and they are not in the supply's sockets. In Corsair's own built 4000D (`sisus-oikea-koottuna.webp`, another board) the main and the processor lead run down the channel under the three straps to the supply; ours hang beside it, because the straps stay closed while the leads are pulled out; PENDING: request 460 |
| Front dust filter | net in a plain frame | the closed model's net | frame ESTIMATE |

Left out on purpose: serial numbers, bar codes and dates.

## Checked again on 26 December 2026

| Detail | Now | Source | Status |
|---|---|---|---|
| Black powder coat | a little glossier, with a grain that can be seen from near | V1 `must-taka-korttipaikat`, `must-takaritila` | SEEN, depth of the grain ESTIMATE |
