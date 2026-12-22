# Commodore VIC-20 desk set: sources

Computer: one early unit, West German plate, two-pin 9 V AC inlet, coloured VIC=20 badge. Recorder: the wide cream C2N (1530)
with the brushed plate. Monitor: Commodore 1702, shared model (`commodore.monitor1702`, sources in its own header).
Photo folders are local reference only; nothing is copied from them.
Short names: **A** = `ebay-2026-12-22/vic-20/227650700929/`, **H** = computinghistory.org.uk photos in
`open-sources-2026-12-22/vic20/` (`kotelo-sivu-oikea-1`, `kotelo-sivu-vasen-1`, `kotelo-takaa-1`, `nappaimisto-ylhaalta-1`; same variant),
**W** = `kotelo-edesta-viisto-1.jpg` (Wikimedia Commons, Evan-Amos, public domain: same case, older gold badge),
**X** = `ebay-2026-12-22/vic-20/117552642926/01` (carton), **R** = `ebay-2026-12-22/commodore-64/840218937331/` (C2N),
**P** = `open-sources-2026-12-22/vic20/muu-c2n-datasette-1.jpg` (popcorn.cx, CC BY-SA 2.5 AU).
MEASURED = published figure; SCALED = from a photo against a known size; ESTIMATE = no photo settles it.

## Computer

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Outer size | 404 W x 216 D (with shroud) x 75 H mm | sleepingelephant.com VIC-20 wiki; rigpix.com; museum.wales gives 405 x 206 x 70 | MEASURED |
| Side profile, parting line | that of the 1982 C64 (`c64.py`), parting at 28 mm | H right and left sides laid over it | SCALED |
| Case colour | #cfc7b2 | A/01, H top (least yellowed) | SCALED |
| Ribs | 6 grooves over the full width at 3.6 mm, ending in slots 2.2 x 8 mm on both flanks | A/01, W, H right and left | SCALED; pitch +-0.4 mm (top and side views differ), depth ESTIMATE |
| Badge | oval 109 x 9.4 mm, dark 65 mm + silver; C=, commodore, VIC=20 | A/01 for place and size, X for letter shapes and colours | SCALED; finest colour edges PENDING: request 151 |
| POWER badge, light | oval 26 x 9.4 mm; red dome 4.6 mm in a black clip 7.2 mm | A/01, H top | SCALED |
| Keys | 66 keys, 19.05 mm pitch, dark brown, 4 tan function keys | H top, W | SCALED; cap height ESTIMATE |
| Legends | tops and fronts incl. slashed 0, RVS ON/OFF, colour names, graphics pairs, pi | W, H top | SCALED |
| Right side panel | black, 105.6 x 24.8 mm, in a bevelled recess | H right (6.41 px/mm), A/04 | SCALED |
| Control port | DE-9 male, 5 + 4 pins, 2.77 mm pitch | H right, A/04 | SCALED; pin size is the D-sub standard |
| Power switch | slide switch, slot 14.6 x 7.8 mm, OFF left, ON right | H right | SCALED |
| 9 V AC inlet | frame 29.6 x 19.8 mm, two pockets with one round pin each, 10.2 mm apart | H right, A/04 | SCALED; pin 3.1 mm ESTIMATE |
| Side legends | CONTROL PORT, OFF, ON, 9V, AC, 2.1 mm high | H right | SCALED |
| Memory expansion | opening 141.9 x 17.2 mm; edge socket with 2 x 22 contacts, 3.96 mm pitch, two mounting holes | A/05, H rear; 44 contacts: VIC-20 Programmer's Reference Guide | SCALED; set back 30 mm ESTIMATE |
| Video | 5-pin DIN (180 degrees) in a U opening 19.2 mm wide | A/05 left socket | SCALED |
| Serial | 6-pin DIN in a U opening | A/05 right socket | SCALED |
| Cassette port | board tongue, 6 contacts, 3.96 mm pitch, one key way, opening 50.5 mm | A/05, H rear | SCALED |
| User port | board tongue, 12 contacts, 3.96 mm pitch, two key ways, opening 77.2 mm | A/05, H rear | SCALED |
| Shroud | 145 mm wide, flush with the rear wall and 2 mm lower than the floor, tab under the divider | A/02, A/05 | SCALED |
| Floor slots | rows of 21, 19 and 21 cross slots at 6.4 mm, 3 x 4 long slots in front | A/02 | SCALED |
| Screws | 3 Phillips screws in front wells | A/02 | SCALED |
| Feet | 4 black rubber feet 12.6 mm in cream rings, 8 moulding knobs | A/02 | SCALED; height ESTIMATE |
| Rating plate | 45 x 35.4 mm, German text; number left blank | A/02 | SCALED |
| Opening | upper half with the keyboard swings back on its rear edge after the 3 screws | A/02 screws; `c64.sources.md` for the same moulding | SCALED; angle ESTIMATE |

## C2N recorder

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Outer size | 195 W x 150 D x 50 H mm | c64-wiki.com/wiki/1530; en.wikipedia.org/wiki/Commodore_Datasette | MEASURED (collector figures) |
| Case shape | broad shoulders, groove behind the keys, sloping front, parting line at 12 mm | R/08, R/02, R/05 | SCALED; heights ESTIMATE, straight side view PENDING: request 152 |
| Door and window | door 118 x 71 mm, stepped smoked window 108 x 52 mm, arrow and AUTO STOP | R/08 | SCALED |
| Strip | C= commodore on black, 7 thinning bars, 6 key names with signs | R/08, R/02 | SCALED |
| Keys | 6, pitch 19.1 mm, ribbed pads | R/08, R/02 | SCALED |
| Counter, SAVE lamp | 3 digits, black reset button, red lamp, moulded lettering | R/08, P | SCALED |
| Underside | 4 domed feet, 4 screw wells, rating plate 54 x 34 mm; number left blank | R/07 | SCALED |
| Lead | grey, from a round-topped notch at the rear, 23 mm right of the middle | R/05, R/07, R/08 | SCALED |
| Edge plug | black, 27 mm wide, grips, screw, ribbed neck | R/10 | SCALED; thickness and length ESTIMATE, PENDING: request 152 |

## Leads

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Video lead, computer end | round moulded DIN plug, shared with the C64 | `commodore.din_plug` | PENDING: request 154 |
| Video lead, monitor end | white phono plug in AUDIO, yellow in LUMA | jacks of the 1702 model | PENDING: request 154; wiring ESTIMATE |
| 9 V supply lead | left out: no photo of the two-pin plug | | PENDING: request 153 |
