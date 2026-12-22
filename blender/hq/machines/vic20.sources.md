# Commodore VIC-20 desk set: sources

Computer: one early unit, West German plate, two-pin 9 V AC inlet, coloured VIC=20 badge. Recorder: the wide cream C2N (1530)
with the brushed plate. Monitor: Commodore 1702, shared model (`commodore.monitor1702`, sources in its own header).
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
| POWER badge, light | oval 26 x 9.4 mm; red dome 4.6 mm in a black clip 7.2 mm | A/01, H top | SCALED |
| Keys | 66 keys, 19.05 mm pitch, dark brown, 4 tan function keys | H top, W | SCALED; cap height ESTIMATE |
| Symbols on the key fronts | 30 pairs in thin boxes, filled suits, checker of small dots, bold pi; shared with the C64 (`FRONTS` in `c64_art.py`) | "Commodore-VIC-20-FL.jpg" (Evan-Amos), every key compared one by one | SCALED |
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
| Opening | upper half with the keyboard swings back on its rear edge after the 3 screws | A/02 screws; `c64.sources.md` for the same moulding | SCALED; angle ESTIMATE |

## C2N recorder

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Outer size | 195 W x 150 D x 50 H mm | c64-wiki.com/wiki/1530; en.wikipedia.org/wiki/Commodore_Datasette | MEASURED (collector figures) |
| Case shape | broad shoulders, groove behind the keys, sloping front; parting line at 24 mm, lower half as round as the upper, raised plate 161 x 116 mm under it, groove running on below | V drives/c2n-takaa-johdon-lahto (two videos), c2n-kylki-lahelta, c2n-pohja-viistosti; R/02, R/05, R/07 | SCALED; height of the parting line and of the plate ESTIMATE (no straight side view) |
| Front frame | one U-shaped moulding round the keys, straight lower edge at 21 mm, bar a third of the front height | R/02, R/03, R/07, V drives/c2n-pohja-viistosti | SCALED; heights ESTIMATE |
| Door and window | door 118 x 71 mm, stepped smoked window 108 x 52 mm, arrow and AUTO STOP | R/08 | SCALED |
| Strip | C= commodore on black, 7 thinning bars, 6 key names with signs | R/08, R/02 | SCALED |
| Keys | 6, pitch 19.1 mm, ribbed pad set in from the edges | R/08, R/02, R/03 | SCALED |
| Counter, SAVE lamp | 3 digits, black reset button, red lamp, moulded lettering | R/08, P | SCALED |
| Underside | 4 domed feet, 4 screw wells and a small hole, rating plate 54 x 34 mm (number left blank), two stickers, black origin plate | R/07, V drives/c2n-pohja-viistosti | SCALED |
| Lead | grey, through a round black grommet 14.6 mm across on the parting line, 23 mm right of the middle | V drives/c2n-takaa-johdon-lahto, c2n-kylki-lahelta; R/07 for the place | SCALED |
| Edge plug | black, 27 mm wide, grips, screw, ribbed neck | R/10, V cables/c2n-kasettiliitin | SCALED; thickness ESTIMATE |

## Leads

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Video lead, computer end | round moulded DIN plug with a long ribbed taper | V cables/din-rca-johto (a replacement lead, not Commodore's own) | SCALED against the 13.2 mm sleeve |
| Video lead, monitor end | composite: yellow phono plug in VIDEO, white in AUDIO, both on the front; SIGNAL SELECT at FRONT, rear jacks empty | 1702 manual (`open-sources-2026-12-22/c64/`, drawings of the front and rear connections) ; plugs with bodies in the colour of the jack: V cables/din-rca-johto | MEASURED wiring; plugs SCALED from a replacement lead |
| 9 V plug and lead | flat black plug with round ends 18.6 x 9.4 mm, ribbed relief, thin black lead to behind the desk; transformer not shown | V cables/9v-pistoke-ja-muuntaja, case/virtajohto-kytkettyna | SCALED against the pin spacing; from a 117 V unit, the 220 V one is unseen; length of the body ESTIMATE |
