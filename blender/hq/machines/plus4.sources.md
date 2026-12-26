# Commodore Plus/4 with Commodore 1551 and 1702 monitor: sources

MEASURED: a published figure. SCALED: from a photo, tied to a published size or to the 19.05 mm key pitch.
ESTIMATE: no source gives it. Photo numbers are listing/picture in `ebay-2026-12-22/plus-4/`; `ch-` and
`kotelo-` pictures are in `open-sources-2026-12-22/plus4/`. All were compared locally only; none is in the repository.
The rear and the rating plate follow one unit, 267855432066.

## Computer

| Item | Modelled | Source | Basis |
|---|---|---|---|
| Outer size | 335 x 202 x 65 mm with feet | c64-wiki.com/wiki/Plus/4 (335 x 202 x 65); rigpix 335 x 65 x 200; commodore-info 333 x 200 x 66 | MEASURED (secondary) |
| Side section: wedge, flanks, parting line, key field | `plus4_case.py`, field 7.75 degrees | kotelo-sivu-1, scaled by the depth | SCALED |
| Opened case, keyboard on its plate | hollow halves, plate with the keys as one panel | 860184880762; 257884241295/20; `video-frames/plus4/internals/` | SCALED |
| Rear outline, ledge, lower tray | tray 298 mm wide at the ledge | kotelo-takaa-1, scaled by the width | SCALED |
| Raised rear deck and its bevels | 299 mm wide top | 267855432066/01, /02 | SCALED |
| Cooling ribs | 48, pitch 6.22 mm | 267855432066/01 (counted by brightness), rear 267855432066/06 | SCALED |
| Slots between the ribs | two rows, 47 each | 257884241295/20 (from inside) | SCALED |
| Wall thickness | 2.5 mm | none | ESTIMATE |
| Keys (66 and space) | pitch 19.05 mm, tops 13.7 x 12.5 mm | 267855432066/01, /02; 267678352374/01 | SCALED; the pitch is the standard |
| Key legends, front and top | text, place, colour | 267855432066/02; 267678352374/01 to /03 | SCALED |
| Graphic symbols on the key fronts | 31 pairs, the set of `c128_symbols.py`, compared key by key; suits, disc and ring free of a box on this machine; script pi beside a line arrow | 267855432066/02; 128023601928/01 | SCALED; checker dots simplified |
| Function keys | four, 33 x 5.5 mm, grey: F1/F4, F2/F5, F3/F6, HELP/F7 | 267855432066/01, /02 | SCALED; travel above the deck ESTIMATE |
| Cursor keys | four arrows, tips 17 mm from the centre | 267855432066/01 | SCALED; height ESTIMATE |
| Power light | red window 6.6 x 2.3 mm, front left; `lamp_power`, dark red when off, red with a touch of pink when lit | 267855432066/01 (off); 860184880762/12 (lit) | SCALED |
| Name strip | 145 x 10.5 mm, sunk, C= commodore, 37 stripes, plus/4 in lighter letters than on the rating plate | 267855432066/01; 267875797911/01; 267810772787/01 | SCALED, stripes counted |
| Mark "plus/4", emblem | drawn outlines | 267855432066/12 | SCALED |
| Rating plate | 50 x 50 mm, white, number left blank | 267855432066/12, place from /10 | SCALED |
| POWER | 7-pin DIN in a square body | 267855432066/07 | SCALED |
| SERIAL | 6-pin DIN | 267855432066/07 | SCALED |
| CASSETTE | 7-pin mini-DIN | 267855432066/07 | SCALED |
| USER PORT | board edge, 12 ways a side in tongues of 2, 8 and 2 | 267855432066/08; 257884241295/05, /06 | SCALED |
| MEMORY EXPANSION | edge socket, 25 ways a side, set back behind the opening, metal shield at both ends | 267855432066/08; 257884241295/05, /06; `video-frames/plus4/ports/1551-moduuli-portin-vieressa-*`; `video-frames/plus4/ports/memory-expansion-takaa-tyhja-*` | SCALED; depth of the socket ESTIMATE, from the length of the nose |
| JOY 0, JOY 1 | 8-pin mini-DIN, holes 3 + 3 + 2 | 267855432066/09; 257884241295/06 | SCALED |
| VIDEO | 8-pin DIN | 267855432066/09 | SCALED |
| RESET button, power switch | right side, white button; rocker OFF ON | 267855432066/04 | SCALED |
| RF socket, H-L switch | left side, phono and slide switch | 267855432066/05 | SCALED |
| Port names | moulded, raised | 267855432066/04, /05, /07, /09 | SCALED; relief ESTIMATE |
| Vents underneath | 17 at the side, 18 and 18 in front | 267855432066/10 | SCALED, counted |
| Feet | four, 13.4 mm, in square recesses | 267855432066/10 | SCALED |
| Screws | three under the rear ledge, two at the front corners | kotelo-takaa-1; 267855432066/10 | SCALED |
| Front lip | plain outside, six webs in the channel behind it | 267855432066/03, /10, /11 | SCALED; depth ESTIMATE |
| Keyboard plate | bright steel, 318 x 119 mm | 257884241295/20; 860184880762 (opened) | SCALED; its depth below the keys ESTIMATE |
| Dark rim round the keyboard plate | closes the gap to the case | none | ESTIMATE |

## 1551 disk drive

| Item | Modelled | Source | Basis |
|---|---|---|---|
| Outer size | 97 x 200 x 374 mm | en.wikipedia.org/wiki/Commodore_1551 | MEASURED (secondary) |
| Case | the moulding of the 1541, dark | 257830355491/04, /12; 168939079813/06 | SCALED |
| Ribs | 23 grooves, pitch 4.21 mm, over the rear | `video-frames/plus4/drives/1551-ylhaalta-*` (square from above); 168939079813/06 | SCALED, counted |
| Name strip | C= commodore, 41 stripes, 1551 | ch-32124-105735 | SCALED, stripes counted |
| Mechanism front | 149 x 43 mm, round latch with lever | ch-32124-105735 | SCALED; depths ESTIMATE |
| Underside | 20 and 21 rows of three slots, round knob between them; drawn, not cut | 257830355491/13; 168939079813/04 | SCALED, counted; rows ESTIMATE near the feet |
| Lights | `lamp_drive_power` green, `lamp_fd0` red, in use or, flashing, an error | ch-32124-105735 (off); 1551 user's guide (ftp.funet.fi): "red LED light: active", "green LED light: power on" | SCALED; shades when lit ESTIMATE, those of the 1541 |
| Lever | `lever_fd0` turns a quarter counter-clockwise until it is level with the slot; shown shut, pointing down; no flap in the slot | the same guide | read; time 0.25 s ESTIMATE |
| Switch, mains inlet, fuse, cable outlet | rocker in a frame marked I-on and O-off, IEC C14, bayonet holder, strain relief | ch-32124-119799 | SCALED |
| Rating plate, warning, radio label | text; number left blank | ch-32124-119799 | SCALED |
| Emblem on top | sunk square, 28 mm | `video-frames/plus4/drives/1551-ylhaalta-*`; 257830355491/04 | SCALED |
| Plug | body 66 x 90 x 28 mm, falling 5 mm towards the nose; nose 59 x 34 x 19 mm, an open shroud round a set-back card edge, three spring windows; socket passed through, set back in the rear opening | ch-32124-105728; 257830355491/10; 168939079813/02, /10; `video-frames/plus4/cables/1551-liitinmoduuli-*`; `video-frames/plus4/cables/1551-moduuli-*` | SCALED from side and end views in perspective |
| Badge on the plug | sunk square, 23 mm, reads with the nose towards the reader | `video-frames/plus4/cables/1551-liitinmoduuli-paalta-*`; `video-frames/plus4/ports/1551-moduuli-portissa-takaviistosta-*` | SCALED |
| Pad under the plug | 46 x 40 x 8.9 mm block | `video-frames/plus4/cables/1551-moduuli-lapivientiaukko-lahelta-*` | outline SCALED; height ESTIMATE, taken so that it reaches the desk |
| Plug seated in the computer | nose wholly inside, body against the rear face under the ledge | `video-frames/plus4/ports/1551-moduuli-portissa-*` | SCALED |
| Lead | round, about 7 mm (the photographs show no flat lead) | 257830355491/10; 168939079813/02 | SCALED; its run ESTIMATE |

## Monitor and video lead

| Item | Modelled | Source | Basis |
|---|---|---|---|
| 1702 | `commodore.py`, unchanged; `lamp_monitor` and `door_monitor` as in the C64 set | see `c64.sources.md` | |
| Video lead | 8-pin DIN to three phono plugs, plug shapes of `commodore.py` | `video-frames/plus4/cables/videojohto-tarvike-din8-*` (aftermarket, pins only); no original lead found | plug shell and run ESTIMATE |
| Power supply | not modelled | | |

## Inside

The open machine has the main board ASSY NO. 250455. Photos were compared locally only; board and labels are drawn from `plus4_layout.py`.
Board photographed bare and square on, both sides: 801049057255. It was checked against opened machines: its marks U1 to U27 lie as on the 310163 of 860184880762 and 257884241295, so it is a Plus/4, not a C16.

| Part | What | Source | Basis |
|---|---|---|---|
| Main board | outline, holes, pads, silk screen, places of all parts | 801049057255/01, /02, squared up on the four corners; the two sides agree within 0.4 mm, pin rows give the scale | SCALED |
| Rear edge and sockets | places follow the openings of the closed model; the board's own pads agree within 2.5 mm | the same | SCALED |
| Tracks | the visible bundles, not each single connection; short stubs at the small holes made up | the same | SCALED, simplified |
| Chip markings | 318006-01, 318005-05, 317053-01, 317054-01, 251641-02; 8501R1, 8551, 6529B, 8708, 8713, MT4264 | 257884241295/19; `video-frames/plus4/pcb/emolevy-irrallaan-O7HeUrUlCP8-01m40s.jpg` | read; date codes partly ESTIMATE |
| Video chip | face with grease where the lid's copper strip presses; no marking seen, so none drawn | 257884241295 | SCALED |
| Video shield | walls, six rows of holes, lid with a skirt, copper strip under it | 801049057255/01; `video-frames/plus4/pcb` | plan SCALED; height and bend of the strip ESTIMATE |
| Modulator | openings in the lid as on the bare board | 801049057255/01 | SCALED; height ESTIMATE; round sticker without its number |
| Socket of the expansion port | 2 x 25 ways, bent leads, tin tunnel with labels (numbers left out) | 801049057255/01 | SCALED; heights ESTIMATE |
| Rear sockets | black bodies with a groove and flat legs behind the closed model's faces | 801049057255/01 | SCALED; heights ESTIMATE |
| Values printed on capacitors, bands of resistors | 470 on the large one is read, the others are typical | 801049057255/01 | ESTIMATE |
| Two switches | bodies on the board; their caps stay in the case | 801049057255/01 | bodies SCALED; loose caps ESTIMATE |
| Heights of the small parts | usual sizes of the types | oblique photos in 257884241295 | ESTIMATE |
| Solder side | pads found in the photo; supply areas and the main bundles | 801049057255/02 | SCALED, simplified |
| Bottom shield | tinned plate, blue film, holes, cut for the ports; paper strip at the right | 257884241295; 860184880762 | outline SCALED; thickness ESTIMATE |
| Board screws, copper springs | five screws, two springs in front; a sixth hole lies under the modulator | 257884241295/20 | places SCALED; shape and lengths ESTIMATE |
| Keyboard from below | steel plate, 8 + 26 screws, windows with the brown board, flat lead with 18 wires, "251501" | 257884241295/20, squared up on the plate's corners | SCALED |
| Keyboard from above | black frame, switch housings, stems, lamp in a holder | `video-frames/plus4` | layout SCALED; thickness and housings ESTIMATE |
| Upper case inside | eight posts for the keyboard, two front and three rear posts, two rows of slots | 257884241295/20 | places SCALED; lengths ESTIMATE |
| Base inside | posts under the board screws, rings at the front corners, four ribs | 257884241295/20 (front part) | front SCALED; rest ESTIMATE |
- The openings of the slanted function keys are undercut below the visible rim, so that the keyboard comes out: ESTIMATE. The four ferrite beads at CN7 stand free behind the modulator, as in the board photo.
