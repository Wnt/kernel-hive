# Commodore VIC-20 desk set: sources

Computer: one early unit, West German plate, two-pin 9 V AC inlet, coloured VIC=20 badge. Recorder: the wide cream C2N (1530)
with the brushed plate. Monitor: Commodore 1702, shared model (`commodore.monitor1702`, sources in its own header;
`lamp_monitor` and `door_monitor` as in the C64 set).
Photo folders are local reference only; nothing is copied from them.
Short names: **A** = `ebay-2026-12-22/vic-20/227650700929/`, **H** = computinghistory.org.uk photos in
`open-sources-2026-12-22/vic20/` (`kotelo-sivu-oikea-1`, `kotelo-sivu-vasen-1`, `kotelo-takaa-1`, `nappaimisto-ylhaalta-1`; same variant),
**W** = `kotelo-edesta-viisto-1.jpg` (Wikimedia Commons, Evan-Amos, public domain: same case, older gold badge; the page photo, `spa/public/posters/vic20/gallery/01-commodore-vic-20-fl.webp`, is the same picture),
**X** = `ebay-2026-12-22/vic-20/117552642926/01` (carton), **R** = `ebay-2026-12-22/commodore-64/840218937331/` (C2N),
**P** = `open-sources-2026-12-22/vic20/muu-c2n-datasette-1.jpg` (popcorn.cx, CC BY-SA 2.5 AU).
**V** = `video-frames/vic20/` (frames of six videos, named by view, video and time; private reference only).
MEASURED = published figure; SCALED = from a photo against a known size; ESTIMATE = no photo settles it.

## Computer

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Outer size | 404 W x 216 D (with shroud) x 75 H mm | sleepingelephant.com VIC-20 wiki; rigpix.com; museum.wales gives 405 x 206 x 70 | MEASURED |
| Side profile, parting line | own profile: flat top 60 mm deep, key slope 8.1 degrees, 16 mm curve at the lower front edge, parting at 28 mm | H right and left, A/03, A/06 | SCALED |
| Case colour | #cfc7b2 | A/01, H top (least yellowed) | SCALED |
| Ribs | 6 grooves 2.1 mm wide at 4.0 mm over the full width, the first 59 mm behind the middle, ending in slots 8 mm deep on both flanks; one runs free behind the badges, two in front | A/01, A/03 | SCALED; depth of the grooves ESTIMATE |
| Place of the keys | upper edge of the number row 18.5 mm behind the middle of the case; fine line 10 mm behind it | camera fitted to A/01 (18 to 20 mm); H right and A/03 give 14 to 15 mm before correction for perspective | SCALED, +-3 mm |
| Badge | oval 109 x 9.4 mm, dark 65 mm + silver; C=, commodore, VIC=20 | A/01 for place and size, X for letter shapes and colours ; the same badge on H top | SCALED; finest colour edges ESTIMATE. V shows two other badges (silver VIC 20 COMPUTER, black with stripes) on other units |
| POWER badge, light | oval 26 x 9.4 mm; red dome 4.6 mm in a black clip 7.2 mm; `lamp_power` | A/01, H top | SCALED; red when lit ESTIMATE from the red dome |
| Keys | 66 keys, 19.05 mm pitch, dark brown, 4 tan function keys | H top, W | SCALED; cap height ESTIMATE |
| Symbols on the key fronts | 30 pairs in thin boxes, filled suits, checker of small dots, bold pi; shared with the C64 (`FRONTS` in `c64/art.py`) | "Commodore-VIC-20-FL.jpg" (Evan-Amos), every key compared one by one | SCALED |
| Place of the main block | 1.7 mm further right than on the C64 (function keys unchanged) | camera fitted to A/01 (1.1 to 1.9 mm) | SCALED |
| Legends | tops and fronts incl. slashed 0, RVS ON/OFF, colour names, graphics pairs, pi | W, H top | SCALED |
| Right side panel | dark blue-grey, 105.6 x 24.8 mm, in a bevelled recess | H right (6.41 px/mm), A/04 | SCALED |
| Control port | DE-9 male, 5 + 4 pins, 2.77 mm pitch, moulded pin numbers | H right, A/03 | SCALED; pin size is the D-sub standard |
| Power switch | slide switch, slot 14.6 x 7.8 mm, OFF left, ON right, metal edge | H right, A/03 | SCALED |
| 9 V AC inlet | frame 29.6 x 19.8 mm, two pockets with one round pin each, 10.2 mm apart | H right, A/04 | SCALED; pin 3.1 mm ESTIMATE |
| Side legends | CONTROL PORT, OFF, ON, 9V, AC, 2.1 mm high | H right | SCALED |
| Memory expansion | opening 141.9 x 17.2 mm; edge socket with 2 x 22 contacts, 3.96 mm pitch, two mounting holes | A/05, H rear; 44 contacts: VIC-20 Programmer's Reference Guide | SCALED; set back 30 mm ESTIMATE |
| Video | 5-pin DIN (180 degrees) in a U opening 19.2 mm wide | A/05 left socket | SCALED |
| Serial | 6-pin DIN in a U opening | A/05 right socket | SCALED |
| Cassette port | board tongue, 6 contacts, 3.96 mm pitch, one key way, opening 50.5 mm | A/05, H rear | SCALED |
| User port | board tongue, 12 contacts, 3.96 mm pitch, key ways after contacts 1 and 10, opening 77.2 mm | A/05, H rear | SCALED |
| Shroud | 145 mm wide, flush with the rear wall and 2 mm lower than the floor, tab under the divider | A/02, A/05 | SCALED |
| Floor slots | rows of 21, 19 and 21 cross slots at 6.4 mm, 3 x 4 long slots in front | A/02 | SCALED |
| Screws | 3 Phillips screws in front wells | A/02 | SCALED |
| Feet | 4 black rubber feet 12.6 mm in cream rings, 8 moulding knobs | A/02 | SCALED; height ESTIMATE |
| Rating plate | 45 x 35.4 mm, German text; number left blank | A/02 | SCALED |
| Opening | upper half with the keyboard swings back on its rear edge after the 3 screws | A/02 screws; `c64/sources.md` for the same moulding | SCALED; angle ESTIMATE |

## C2N recorder

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Outer size | 195 W x 150 D x 50 H mm | c64-wiki.com/wiki/1530; en.wikipedia.org/wiki/Commodore_Datasette | MEASURED (collector figures) |
| Case shape | broad shoulders, groove behind the keys, sloping front; parting line at 24 mm, lower half as round as the upper, raised plate 161 x 116 mm under it, groove running on below | V drives/c2n-takaa-johdon-lahto (two videos), c2n-kylki-lahelta, c2n-pohja-viistosti; R/02, R/05, R/07 | SCALED; height of the parting line and of the plate ESTIMATE (no straight side view) |
| Front frame | one U-shaped moulding round the keys, straight lower edge at 21 mm, bar a third of the front height | R/02, R/03, R/07, V drives/c2n-pohja-viistosti | SCALED; heights ESTIMATE |
| Lid and window | `lid_tape`, 118 x 71 mm, silver on a black frame, stepped smoked window 108 x 52 mm that one sees through, arrow and AUTO STOP; hinge along the rear edge | R/08; open in R/03 to R/06 | SCALED; angle 34 degrees ESTIMATE: in R/03 the camera looks along the lid |
| Cassette well (`shared/c2n_tape.py`) | cream, stepped at the sides, 25 mm deep; two spindles, grey plate, clip and small opening at the rear, slots at the sides; head, roller and capstan at the front, mostly under the deck; two holders under the lid | R/03, R/04, R/06, R/08; spindles 42.5 mm apart as in every cassette | places SCALED; depth, head, roller and the size of the holders ESTIMATE; the holders are clear plastic, here dark |
| EJECT | `button_eject`, the sixth key, opens the lid | R/03, R/08 | read; travel 3 mm ESTIMATE |
| Strip | C= commodore on black, 7 thinning bars, 6 key names with signs | R/08, R/02 | SCALED |
| Keys | 6, pitch 19.1 mm, ribbed pad set in from the edges | R/08, R/02, R/03 | SCALED |
| Counter, SAVE lamp | 3 digits, black reset button, red lamp, moulded lettering; `lamp_tape` stands for writing, not for reading | R/08, P | SCALED; colour when lit ESTIMATE from the red lens |
| Underside | 4 domed feet, 4 screw wells and a small hole, rating plate 54 x 34 mm (number left blank), two stickers, black origin plate | R/07, V drives/c2n-pohja-viistosti | SCALED |
| Lead | grey, through a round black grommet 14.6 mm across on the parting line, 23 mm right of the middle | V drives/c2n-takaa-johdon-lahto, c2n-kylki-lahelta; R/07 for the place | SCALED |
| Edge plug | black, 27 mm wide, grips, screw, ribbed neck | R/10, V cables/c2n-kasettiliitin | SCALED; thickness ESTIMATE |

## Leads

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Video lead, computer end | round moulded DIN plug with a long ribbed taper | V cables/din-rca-johto (a replacement lead, not Commodore's own) | SCALED against the 13.2 mm sleeve |
| Video lead, monitor end | composite: yellow phono plug in VIDEO, white in AUDIO, both on the front; SIGNAL SELECT at FRONT, rear jacks empty | 1702 manual (`open-sources-2026-12-22/c64/`, drawings of the front and rear connections) ; plugs with bodies in the colour of the jack: V cables/din-rca-johto | MEASURED wiring; plugs SCALED from a replacement lead |
| 9 V plug and lead | flat black plug with round ends 18.6 x 9.4 mm, ribbed relief, thin black lead to behind the desk; transformer not shown | V cables/9v-pistoke-ja-muuntaja, case/virtajohto-kytkettyna | SCALED against the pin spacing; from a 117 V unit, the 220 V one is unseen; length of the body ESTIMATE |

## Inside

Main board ASSY NO. 324003, FAB NO. 324002-02 REV D (1981), PAL: the early board. The closed model has the two-pin 9 V AC inlet and a
West German plate, and the dismantled West German unit L is just that machine; the later "CR" board with the round DIN power socket does not fit it.

L = the-liberator.net, "Commodore VIC-20 Rev D", photos 001-021 of a West German unit (© Avon Fox), looked at only.
M = Commons "VIC-20 Motherboard" (CC0), a 6560 board from straight above. P = Commons "4860 - VIC-20 Mainboard.JPG" (Sven Petersen, public domain), a PAL board in its case.
None of the photos is in the repo or in a texture.

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Board outline, holes, cut-outs | 390 x 179 mm, right edge trimmed 2 mm to stay clear of the closed side panel; 3 cut-outs, 7 screws | M for the frame, 5.935 px/mm from the 73.8 mm between user and cassette port; L/008 squared up to it over 8 holes (1.7 px) | SCALED |
| Chips | 32: 2 x 6522, 6561, 6502, 3 ROMs, 11 x 2114, 14 support chips, with their places | M and L/008; types read from L, M and P | SCALED; UC2, UC4, UC5 and UC6 have no print, as no photo shows it sharply |
| Sockets | under the seven large chips | L/005, L/008 | SCALED |
| Small parts | ceramic discs, resistors, beads, coils, trimmers, transistor D880, crystal can | L/008; places under other parts from P | SCALED; heights and colour codes of the resistors ESTIMATE |
| Traces | main bundles, parted copper pour, wide supply traces; not every trace | M, L/008 (top), L/009 (solder side) | drawn after the photos, simplified |
| Board lettering | VC 20, ASSY NO. 324003, © 1981, KU-141T 94HB; solder side FAB NO. 324002-02 REV. D | L/017, L/019 | read; serial sticker left out |
| Power supply | 4700 µF 16 V capacitor, fuse, toroid choke, bridge rectifier on long legs, 5 V regulator in a TO-3 can | L/005, L/007, L/008, L/018 | SCALED; the print LM323K follows "323" seen through the slots in M, L |
| Rear heat sink | one sheet: slotted roof, half-round roll, low plate under the regulator | L/005, L/010, M | SCALED; heights 20 and 3 mm ESTIMATE, from the camera of L/005 solved over the screw holes (3 mm); height of its last bend ESTIMATE |
| Front heat sink | L-shaped sheet, 8 slots, window for CN2, bolted to the rectifier | L/005, L/010, M | SCALED; heights 13.6 and 8.6 mm ESTIMATE, same way |
| Cartridge guide | roof with two side walls, two bent lugs on fibre insulators, felt pad | L/010, L/007, M | SCALED; how it sits under the rear sheet read through the slots, height ESTIMATE |
| Expansion port | blue-green 44-contact edge socket, pins bent into two rows | L/008, L/018 | SCALED: 4 mm further left than the stand-in of the closed model |
| Foil-faced card | under the board, up its front edge and back over the chips; L-shaped flap | L/004 closed, P opened over the front wall | SCALED flap; sheet under the board ESTIMATE |
| Video and serial sockets | flat black body, ivory carrier with sprung contacts | L/005, L/008 | SCALED; heights ESTIMATE |
| Side panel | black sheet with two feet under the board | L/008, L/009, L/018; video-frames/vic20/ports | SCALED |
| Keyboard | black frame, two rear bars and one front bar, brown contact board, tab with 20 wires, SHIFT LOCK switch with a yellow pair | L/011, L/013-016 | SCALED; plungers ESTIMATE |
| Leads | 20 coloured wires, lamp lead red and black, 9 V lead orange and white from CN1 to CN2 | L/005, L/011, P | SCALED ends; order of the colours simplified |
| Lid inside | 8 keyboard posts, 3 screw posts, 3 rear tabs with ribs, 4 rows of vent grooves | L/011, L/012 | SCALED |
| Base inside | 7 posts for the board, 3 screw bosses | L/006 | SCALED; heights ESTIMATE |
| Without the shield can | the tin border on the board is bare | L/008, M, P | some other units have a perforated can over the 6561 (video-frames/vic20/internals) |

Corrected 26 December 2026, small things: Power lamp when off dark crimson (227650700929/01, logo-power-1.jpg); expansion connector a lighter blue-green, as it reads in 227650700929/04.
