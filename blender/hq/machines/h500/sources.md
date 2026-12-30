# NZXT H500 build: what each detail is modelled from

Code: `model.py`, `art.py`, `holes.py`, `case.py`, `rear.py`, `inside.py`, `tray.py`, `closed.py`, `desk.py`, `desk_art.py`. Photos are private references,
named here by file name only; they are not in this repository. `valk-` = white H500 (followed), `must-` = black H500 (same steel, other
colour), `h500i-` / `sisar-h500i-` = the sister model with a controller and light strips: not followed.
Kinds: MEASURED (maker's figure or standard), SCALED (read off a photo squared up to millimetres), ESTIMATE, PENDING (no source found).

Case unit followed for the rear and top: the white CA-H500B-W1 of Gamers Nexus. Built unit followed for the inside: Techtesters' white build.

## Case

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Size | 210 x 460 x 428 mm, feet 25 mm | NZXT; the manual's drawing has the 460 and 428 labels swapped, its proportions confirm the height | MEASURED |
| Skin | front, top and lower left side as one white sheet with sharp folds | valk-lasikylki-etuviisto, valk-nzxt-logo-etu, valk-katto-etuportit-b | SCALED |
| Front mark | 46 x 11.9 mm, middle 76 mm above the desk; faint, a shade LIGHTER than the paint (3-4 % in both photos of a white case) | valk-nzxt-logo-etu, valk-etu-suoraan; outline from the manual's title page (piirros-ohje-s1) | SCALED |
| Top vent | 33 x 33 holes, pitch 4.27, 2.9 mm, the outer four columns shrinking to 1.1; four diagonal slots on a 105 mm square | valk-katto-etuportit-b and must-ylaviisto-katto squared up | SCALED |
| Top ports | button with a ring that lights, 2 USB-A with purple tongues, headphones, microphone, drive lamp, symbols a shade lighter than the paint | valk-etuportit-lahelta, valk-katto-etuportit-b; light colour from valk-etuportit-lahelta | SCALED |
| Right side | flat tray, 8 x 102 holes of 2.7 mm, pitch 4.03; it ends 4 mm before the rear edge, where the black wall shows; two tabs with thumbscrews cross to the rear | valk-oikea-kylki-suoraan, valk-kylkipaneelin-ritila-* | SCALED |
| Glass | 4 mm, black border 28 / 20 / 12 / 5 mm, one thumbscrew at the upper rear corner | kotelo-sivu-lasi, must-lasi-irti, must-lasikylki-suoraan; tint matched by eye | SCALED; thickness and tint ESTIMATE |
| Rear wall | sunk field, raised fan plate, band and frames, screws | valk-takaa-suoraan squared up at 4 px/mm; check: slots 20.37 (20.32), fan holes 104.9 (105), I/O opening 44.25 x 159 (44.45 x 158.75) | SCALED |
| Exhaust grille | holes 5.0 mm, columns 5.17 apart, 5.97 in a column, corners cut out | same | SCALED |
| Slot covers | oval field of 3.1 mm holes, tab with one hole, ribs between, standing flange with screws, dimples | same, valk-taka-korttipaikat | SCALED; depth of the steps ESTIMATE |
| Label | part number CA-H500B-W1; the bars are filler and the serial number is left out | valk-taka-virtalahdeaukko-ja-kilpi | SCALED |
| Cable bar | white, slot in the upper part, which stands out from the tray; slanting step; the lower part lies close to the tray, foot across the shroud to the glass | valk-johtopalkki, valk-lasi-irti-gn, valk-koottu-sisus | SCALED; the two depths (27 and 9 mm) ESTIMATE |
| Embossed mark | on the lower part of the cable bar, 77 x 20 mm, reading upwards. It is not on the power supply shroud | must-koottu, logo-psu-suoja, valk-lasi-irti-gn | SCALED |
| Shroud roof | black punched steel with two raised drive sleds marked with the maker's name | valk-virtalahdekotelon-katto, valk-lasi-irti-tyhja | places SCALED; hole pitch, height of the sleds ESTIMATE |
| Motherboard tray | ends at the shroud roof; opening behind the processor, pressed field with 12 small holes and an upright plate, narrow pressed slot, 10 screw dimples, 10 standoffs, six cable openings in front of the bar, an opening behind the bar | valk-lasi-irti-tyhja, scaled on the opening behind the processor; valk-takapuoli-tyhja, valk-johtopalkki | SCALED; depth of the pressings ESTIMATE; the printed letters on the tray are left out |
| Cable bar from behind | hollow folded sheet, its slot open below the tray's edge | valk-takapuoli-tyhja | SCALED; sheet ESTIMATE |
| Rail above the glass | 13 holes and screws by their share of the length | valk-lasi-irti-tyhja, valk-johtopalkki | SCALED |
| Filter strip in the right door | black frame, one short and six long round-cornered windows | valk-kylkipaneelin-ritila-yla, -salvat | first window and width SCALED; length and number of the others ESTIMATE |
| Front frame | sheet the radiator hangs on, two large openings one above the other, long screw slots at both sides | valk-koottu-sisus, valk-lasi-irti-tyhja | that it is open is seen; sizes of the openings and slots ESTIMATE |
| Underside | filter with 3 x 3 windows under the power supply, front filter strip, three grooves of the drive cage, pressed line; embossed text left out | kotelo-pohja, valk-pohja-ja-suodatin; places as shares of the plate between its photographed corners | SCALED; heights ESTIMATE |

## The builder's parts (`fill_` objects; not part of the case)

The coloured lights belong to these parts. The H500 itself has only the ring of its power button and the drive lamp.

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Motherboard | NZXT N7 Z370, white covers | valk-koottu-sisus squared up on the board | SCALED; heights and bare board ESTIMATE |
| I/O plate | 2 + 1 + 2 USB 2.0, 4 USB 3, DisplayPort, HDMI, S/PDIF, LAN, 6 jacks, light grey CMOS button with a ring arrow, all legends | valk-taka-io-ja-tuuletin squared up at 10 px/mm | SCALED; socket faces from the connector standards |
| Cooler | Kraken with 240 mm radiator (X52 by its 275 mm length), two hoses from two swivelling elbows; they hang over the graphics card without touching it | valk-koottu-sisus, valk-lasikylki-etuviisto; elbows from cooler-krakenx52-17 | SCALED; hose depth ESTIMATE |
| Memory | four lit sticks, their middle 111.6 mm under the case top | valk-koottu-sisus | SCALED; make not provable |
| Graphics card | three-fan Asus ROG Strix, 298 mm | same; the exact chip is not readable | SCALED from the side; back plate and underside ESTIMATE |
| Card outputs | upper slot: 2 DisplayPort, 2 HDMI, small vents and screws; lower slot: DVI-D and nine vents. The monitor's cable sits in a DisplayPort | gpu-strix1080-03, turned over | SCALED; which of the two DisplayPorts is in use ESTIMATE |
| Graphics power leads | from the glass side of the card down in front of the tray, through the shroud | valk-koottu-sisus | route from the side SCALED; depth and the way through the shroud ESTIMATE |
| Fans | Aer RGB 120 mm: round frame, light ring (milky white when off), four corner blocks a little lower than the ring; hub print | fan-aerrgb-03, valk-koottu-sisus; hub from valk-takaa-suoraan | SCALED; small print filler |
| Power supply | NZXT E850, 150 x 150 x 86 mm | valk-virtalahde-ja-jalka (side print); inlet beside the tray and upright switch next to it: psu-e850-11, turned for the fan that looks down | ATX size MEASURED; rear SCALED |

## Inside

Code: `open.py` (parts, steps, ways out), `layout.py` (places on the board), `n7.py`, `gpu.py`, `units.py`, `steel.py`; drawings `inart.py`, `gpuart.py`.
Set-up and places are those of the closed model (Techtesters' white build). The parts themselves follow review photos of the same models:
`board-n7-*`, `cooler-krakenx52-*`, `fan-aerrgb-*`, `gpu-strix1080-*`, `psu-e850-*`, `cpu-lga1151-01`, and the board manual `ohje-n7z370.pdf`.

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Main board | 244 x 305 mm, print N7-Z37XT VERSION 1.0; slots, sockets, coils, capacitors, coolers, headers, two buttons, two-digit display | board-n7-09, board-n7-tom-07, board-n7-tom-04 squared up by the ATX screw holes; revision from the manual's drawing | outline and holes MEASURED (ATX); places SCALED; heights ESTIMATE |
| Coin cell, front edge sockets | places | manual, page 8, scaled by the board's outline | SCALED from a drawing |
| Smallest parts, tracks | how thickly they lie | board-n7-09 | single places ESTIMATE (drawn by lot); tracks invented |
| Solder side | solder points under the parts of the front | none found | ESTIMATE |
| White covers | large lower cover, corner cover with holes, M.2 covers | board-n7-tom-04, -07, board-n7-11 | SCALED; folds and undersides ESTIMATE |
| Socket and processor | LGA1151 frame, lever, contact field; 37.5 mm package with lid | board-n7-09, cpu-lga1151-01 | SCALED; print on the lid ESTIMATE, no model number |
| Memory | four sticks with light bars, no maker's name | closed model | make not provable; heat spreaders and contacts ESTIMATE |
| Liquid cooler | Kraken X52: pump with ring and mark, copper base with eight screws, bracket, two swivelling elbows, 275 mm radiator; pump, hoses and radiator leave as one piece | cooler-krakenx52-17, cooler-krakenx52-bt-04 | SCALED; block at the pump's side ESTIMATE |
| Fans | Aer RGB 120: round frame, four corner blocks, ring, hub mark, label | fan-aerrgb-03 to -07 | SCALED; the radiator's two fans are left unlit, ESTIMATE |
| Graphics card | board with its row of coils, GPU, memory, frame, two 8-pin sockets, back plate; cooler with five bare heat pipes, two fin blocks, three fans | gpu-strix1080-06, -08, -09 squared up | SCALED; depth of the fins ESTIMATE |
| Power supply | E850 with rating label, socket face, inlet face; serial number and dates left out | psu-e850-10, -13, -16 | body MEASURED (ATX), faces SCALED; which side the label lies on ESTIMATE |
| Steel | shroud roof with its openings, front frame and cable bar as in the closed model, two SSD trays, drive cage | the case photos above | roof and bar SCALED; way out of the bar for the wide lead, cage and the tray's cut-outs above the board ESTIMATE |
| Leads | 24-pin, 8-pin and two graphics plugs, front panel leads | plugs from the connector standards | routes behind the tray ESTIMATE |
| Front port board | board with button, two USB, two jacks and lamp | the H500i sister case | ESTIMATE |
| Order of taking apart | ten steps | set by what stands in the way | ESTIMATE, not a maker's list |

The closed and the open model share the cable bar, the front frame, the hoses, the height of the memory and the rear of the supply.
The leads laid out on the floor in the last step, and the short leads that stay on the supply's own plugs, are ESTIMATE.

## Lamps

Code: `live.py`. All stand dark in the model. Nothing opens: the case has no drive bay to the outside, and its doors come off only when the machine is
taken apart. The closed model's lights used to be drawn lit; they are drawn unlit now, in the far and the open version too.

| Lamp | Place and unlit look | Meaning | Colour when lit |
|---|---|---|---|
| `lamp_power` | ring round the power button, grey in a dark groove when off: valk-katto-etuportit-b, sisar-h500i-liittimet-ylapaneeli | the machine is on (NZXT's support page on power button lights) | bluish white, valk-etuportit-lahelta |
| `lamp_hd` | small round lens at the end of the row of ports, cylinder symbol beside it: same photos | reads and writes of a drive (same page; +HDD_LED in ohje-n7z370.pdf) | white: ESTIMATE, no photo of it lit |
| `lamp_rearfan_<n>_power`, `lamp_topfan_<n>_power` | light rings of the two Aer RGB fans, ten lengths each; milky white when off: fan-aerrgb-03, -05 | on with the machine | pink, violet and blue, valk-koottu-sisus |
| `lamp_memory<s>_<n>_power` | light bars of the four memory sticks, five lengths each; white when off, after ram-tridentz-01, -03 (make not provable) | on with the machine | red to pink, blue to green, yellow, yellow green: valk-koottu-sisus |
| `lamp_pump_<n>_power`, `lamp_pumpmark_power` | ring in fifteen lengths and the mark under the pump's dark mirror; off, the ring cannot be seen and the mark hardly: cooler-krakenx52-13, -bt-05 | on with the machine | round the colour wheel, mark orange: valk-koottu-sisus |
| `lamp_monitor` | right end of the last button in the lower frame, where e232-etu shows a small mark; round shape ESTIMATE | display on; HP's guide for the sister S231d: "Bezel Power LED", amber in the reduced power state | white: owners' reports on the sister E231, so ESTIMATE |
| `lamp_num`, `lamp_caps`, `lamp_scroll` | dark holes of about 1.1 mm below the padlocks 9, A and arrow: kb216-oikea-paa | lock keys | white: ESTIMATE, no photo of them lit |

A lamp has one colour, and these lights run through many: that is why they are cut into lengths.

## Desk

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Monitor | HP EliteDisplay E232, 23 inches, 549.3 x 336.9 x 49.6 mm, picture 509.2 x 286.4 | HP data sheet; hp-e232-etu, -taka, -takakulma, -kylki | MEASURED, details SCALED |
| Stand | column 112 mm with cut-out and round mark, base about 213 x 189 mm | hp-e232-taka, -kylki | SCALED |
| Rating label | headings only; serial, product and spare numbers left out | hp-e232-liitinsyvennys | SCALED |
| Monitor sockets | downward, DisplayPort in use | none shows the row | PENDING |
| Keyboard | Dell KB216, US layout, 441.7 x 127.3 x 24.3 mm | Dell data sheet; kb216 squared up at 3.996 px/mm | MEASURED, keys SCALED; side profile ESTIMATE |
| Mouse | Logitech M100; smooth barrel-shaped wheel, 13 printed cross grooves (about 8 in sight), in a stadium-shaped well of 13.2 x 20.4 mm with a raised rim | 113 x 62 x 38 mm: secure.logitech.com/en-my/product/m100r; m100, seen from above: outline measured row by row | size MEASURED, outline SCALED; side profile ESTIMATE |
| Mouse, sides | grey upper shell ends in an arch at each side, black side wall drawn in below it | frames of the M100 | by eye |
| USB plugs | shared model of the Sun Type 7 plug | `ultra20/ports.py` | ESTIMATE for these makers |
| DisplayPort plug | mating size from the standard | none for the grip | ESTIMATE |
| Dell, HP and Logitech marks | Dell: `xpst/art.py`; HP and Logitech drawn from hp-e232-taka and m100 | | SCALED |
| Power cords | left out | | not modelled |

## Hidden parts behind the white sheets

Dark dots and dashes on the white sheets came from parts seen edge-on behind them. A multisampled picture takes the depth of such a face
up to half a pixel off, so it comes through the sheet when its depth changes faster than that: the rail 1 mm under the roof did it
at a slant, a tray 25 mm behind the door only exactly edge-on. `closed.py` therefore leaves out of the closed version every face
from which no line leads out of the case, and a few parts right behind the front (`BEHIND`). `--case` and `--open` keep them.
What the window shows stays, so a camera exactly in the plane of such a part can still get a line of single pixels. When adding
parts inside, avoid tall faces square to the case close behind a white sheet, and long thin triangles.
