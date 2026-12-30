# IBM PS/2 Model 77 486DX2 (9577) with an IBM G40 display: what each detail is modelled from

Code: `model.py` (kit, desk set, cables), `live.py` (lamps, flap), `shared/ibm_live.py` (shared by the IBM sets), `unit.py` (case, front), `rear.py`, `monitor.py`, `mouse.py`, `art.py`.
The keyboard is `valuepoint/modelm.py`: its rows are in valuepoint/sources.md.
Photos named here are private references for comparison only: neither in this repo nor on any page.

Folders: M = `muut-lahteet-2026-12-22/ps2m77/`, O = `open-sources-2026-12-22/ps2m77/`, E = `ebay-2026-12-22/ibm-ps2-77/`.
A = IBM announcement 192-223 (PS/2 76 and 77), sharktastica.co.uk `resources/docs/IBM_192-223_PS2-76-77-M77-486-33-66_92.pdf`.
B = ardent-tool.com `76_77/Bermuda.html` (planar 39G6086 of the 9577 DX2).
V = `video-frames/ps2m77/` (frames of several Model 77s, named here by the part before the clip id). Frames named 77s-*, and those of one clip named 77-* whose badge reads 77s, show a Model 77s, another machine: used for nothing.
Sister machines: files `sisar-57-*` are a PS/2 57, `sisar-40-*` a PS/2 40 with the same case family, `sisar-ultimedia-*` the Ultimedia 77.
MEASURED = printed in a document or a connector standard; SCALED = measured in a photo rectified to a known size; ESTIMATE = no source shows it well enough.
Front positions are x from the left edge, y down from the top edge; rear positions are u from the left seen from behind, v down from the top.

**The rear.** First measured on a square photo of a Model 57 (M/sisar-57-kotelo-takaa-2.webp), then checked on an assembled Model 77 in
V/case/takaa-ja-kylki: a camera solved from 15 points of the cover puts every opening, cut outline and icon within 7 of 1500 pixels (3 mm at worst).
V/ports/takapaneeli-ala, V/ports/takapaneeli-kortit and V/ports/taka-77-kuori-malli-paatelty (type inferred from the case) show it close up. They prove the port set: SCSI, two 9-pin serial, parallel, keyboard, mouse,
no video on the planar. The display icon stands beside the numeral 1, because the display adapter sits in slot 1; on the 57 it is among the ports. IBM's drawing M/kotelo-takaa-1.gif is offered with the 77 but shows a 57SX.

| Item | Modelled | Source | Status |
|---|---|---|---|
| System unit, outside | 440 x 394 x 168 mm (W x D x H) | A, specifications | MEASURED |
| Front moulding | 19 mm deep, face 156 mm high, corner radius 6, lower edge turned in 7 mm | M/sisar-57-kotelo-etu-1.webp rectified to 440 mm, M/kotelo-sivu-1.jpg | SCALED |
| Badge | capsule 35 x 24.2 mm, 2 mm proud, at x 47, y 33; raised blue eight-bar IBM 24 mm wide at 38 degrees, bars with blunt rounded ends; raised pale "PS/2 77 486DX2" 20 mm long | M/logo-etu-1.jpg, V/logos/ibm-kilpi | SCALED; bars and letters traced |
| Key lock | conical recess 24 mm at x 48.5, y 113; flat steel disc 19 mm, 2.5 mm deep, with a small slot for a flat key at three o'clock; embossed closed padlock above, open padlock to the right | V/logos/77-ibm-kilpi-ja-lukko, V/case/kokoonpano-edesta, V/case/etu-viistosta, M/kotelo-sivu-1.jpg. The tubular lock of M/sisar-40-kotelo-etu-1.webp belongs to the PS/2 40: not used | SCALED; depth ESTIMATE |
| Front openings | x 150-301.5 and 315.5-424.5, y 15-147.5 | M/sisar-57-kotelo-etu-1.webp, checked on the 77 in M/naytto-kokoonpano-1.jpg (within 1 mm) and hw-refs-case/pizzabox-d.jpg (within 2.5 mm) | SCALED |
| Projecting hood | wedge y 17-47, lower edge 9 mm proud, across drive front, pillar and right blank | M/sisar-40-kotelo-etu-1.webp and M/naytto-kokoonpano-1.jpg, two solved cameras agree | SCALED, depth +-2 mm |
| Diskette drive front | slot 92 x 5.5, notch 33.5 x 12, scoop 34 mm wide, blue-green eject button 13 x 7 with "2.88", lamp 6 x 4 mm whose lens fills its window | M/sisar-40-kotelo-etu-1.webp, M/kotelo-sivu-1.jpg, V/drives/etupaneeli-lahelta | SCALED; depths ESTIMATE |
| Blank below the drive | 148.5 x 49 mm | M/naytto-kokoonpano-1.jpg (this machine) | SCALED |
| Left grille | 23 slots 2.8 x 36 mm, pitch 6.17, round tops, scooped lower ends | M/sisar-57-kotelo-etu-1.webp; count confirmed on M/kotelo-sivu-1.jpg | SCALED |
| Right grille | 16 slots, same size and pitch | same | SCALED |
| Openings under the hood | lower ends of 16 slots 3.2 mm wide, pitch 6.17, round bottoms | V/case/etu-viistosta, M/sisar-57-kotelo-etu-1.webp | SCALED |
| Control panel | disk lamp, power lamp, embossed disk and power icons, white dished button 18 x 21.5 mm | M/naytto-kokoonpano-1.jpg, M/sisar-57-kotelo-etu-1.webp | SCALED |
| Side vents, left | 3 rows x 4 blocks x 12 slots, 2.8 x 23 mm, pitch 6.3 | M/kotelo-sivu-1.jpg rectified | SCALED; pitch +-0.3 mm; slot sides darker than the paint, for the shade in them; square slot ends ESTIMATE, not resolved |
| Right side | plain | V/case/takaa-ja-kylki, O (IBM exploded view of the 9577) | photo |
| Sheet cover | wrap from the front moulding to the rear, 0.7 mm sheet, lower edge 16 mm above the desk | M/kotelo-sivu-1.jpg, M/sisar-57-kotelo-takaa-2.webp; thickness ESTIMATE | SCALED |
| Rear cover | 430.5 x 149.5 mm plastic, dark gap to the sheet cover | M/sisar-57-kotelo-takaa-2.webp rectified, checked in V/case/takaa-ja-kylki | SCALED |
| Fan opening | octagon u 30-118, v 25-112, walls 5 mm deep | same | SCALED |
| Fan guard | bright wire, 6 rings to 41 mm radius, two wires bent round the middle; seven-blade fan behind | V/case/takaa-ja-kylki | rings SCALED; blades ESTIMATE |
| Mains inlet | IEC 60320 C14 in a pocket u 34.5-64, v 119.5-142.5, 6 mm deep | same | connector MEASURED (standard), pocket SCALED |
| Mains symbol | embossed round sign with a lead over the inlet | same, too small to read | place SCALED, drawing ESTIMATE |
| Voltage switch | pocket u 86-116, v 120.5-143 with break-out slits, window 13 x 11 mm, red slider with "115V" reading downwards | V/case/takaa-ja-kylki, V/ports/takapaneeli-ala; A ("manual switch on back") | SCALED |
| Cover screws | two black knurled thumbscrews with slot, u 142 and 260, v 14, 14 mm, 12 mm proud; captive in the frame | V/case/takaa-ja-kylki, V/internals/runko-takaviisto | SCALED |
| Knockouts | two round 9 mm, two square 15.5 and two square 12.4 mm, as cut outlines | V/case/takaa-ja-kylki, V/ports/takapaneeli-kortit | SCALED |
| Rear emblem | sunk oval 25 x 19 mm with raised IBM and PS/2 | M/sisar-57-kotelo-takaa-2.webp, V/case/takaa-ja-kylki | SCALED |
| Card slots | window u 313-407, v 14-114.5; five slots, pitch 20.4, bright steel bars and blanks, knurled steel screws with dark slotted ends (another 77 has them all black), numerals 5-1 | V/ports/takapaneeli-kortit, V/case/takaa-ja-kylki | SCALED; depth 20 mm ESTIMATE |
| Video | XGA-2 card in slot 1, female DE-15 at u 381 when 20 mm deep; the card's own label is left out | V/ports/taka-77-kuori-malli-paatelty, V/case/takaa-ja-kylki, A (XGA-2) | connector MEASURED (standard), place SCALED (request 128 answered by the frames) |
| SCSI port | 60-contact shielded connector u 184.8, long hexagonal posts | V/ports/takapaneeli-ala, B ("mini-C60") | SCALED |
| Serial ports | two DE-9 male, u 270 (B) and 306 (A) | V/ports/takapaneeli-ala, A, B | shell MEASURED, place SCALED |
| Parallel port | DB-25 female, u 354.5 | same | shell MEASURED, place SCALED |
| Keyboard and mouse | two 6-pin mini-DIN in black flanges, u 393 and 411 | same; flange M/sisar-40-liittimet-taka-3.webp | SCALED |
| Port icons | display beside slot 1; SCSI, two serial signs (two square waves each), printer, keyboard, mouse, embossed above the ports | V/ports/taka-77-kuori-malli-paatelty-b, V/ports/takapaneeli-ala, V/case/takaa-ja-kylki; strokes of printer, keyboard and mouse from M/sisar-57-kotelo-takaa-2.webp | SCALED |
| Serial number label | left out | only on sister machines, carries a serial number | - |
| Display, choice | IBM G40, type 6542 | its badge is read on the display of a Model 77 in M/kotelo-etu-2.jpg, M/naytto-kokoonpano-1.jpg and M/hiiri-kokoonpano-1.jpg. Sides and rear from G = the M/*g40* photos of another G40. The computer and the keyboard in G are an Aptiva's: used for nothing | photo; made in 1996, later than the computer |
| Display, outside | 359 x 395 mm, 367 mm high on its stand | IBM fact sheet, as quoted in M/RAPORTTI.md | MEASURED; front moulding 352 x 312 mm SCALED against the 440 mm of the unit |
| Display, shape | hood widening from 352 to 359 mm, seams 13 and 129-137 mm behind the front, flange, two hipped slopes that nearly meet, tail 287 mm wide sloping down to the rear | G, front, rear and both sides: four cameras solved together, 4 of 1400 pixels rms | SCALED, +-3 mm |
| Display vents | 43 slots over the rear edge on to the top, 31 below, pitch 5.95 mm, cross bars behind | G, rear; the same bars under the top slots are left out, not visible | SCALED; slot depth 5 mm above and 3.4 mm behind ESTIMATE |
| Display inlet, plate, lead | IEC 60320 C14 in a pocket whose inner side slopes over a quarter of its width; rating plate 218 x 33 mm with its texts; lead out of the lower edge | G, rear | SCALED; pocket depth 16 mm ESTIMATE. Serial number, date and bar code left out |
| Display front | funnel 325 x 218 mm, oval badge, "G40", power sign, lamp, dished button, strip of nine buttons and two blanks in a thin frame | M/naytto-kokoonpano-1.jpg; badge ground, button symbols and dimples G, front and buttons from above (M/naytto-g40-napit-ylhaalta.jpg) | SCALED |
| Glass, picture | 284 x 215 mm, picture 262 x 196 mm, radius 1000 mm; middle of the glass 7 mm behind the front and 165.5 mm above its lower edge | corners of the glass and of the funnel in M/naytto-g40-edesta.jpg and M/naytto-kokoonpano-1.jpg, both cameras together; IBM's default picture is 250 x 187 mm | SCALED; radius +-15 %, depth +-5 mm, height +-3 mm |
| Display stand | grey rim 220 mm with a joint, dark bowl; tilted back 4 degrees | G; tilt M/naytto-kokoonpano-1.jpg | rim SCALED, bowl ESTIMATE |
| Display, still open | rear three-quarter view, straight from above, the plug of the lead | - | `PENDING: request 129` (part), `130` (part); 131 answered |
| Steel frame | front wall with the drive openings, rear wall, floor, mid-grey galvanised; no side walls | V/internals/tyhja-runko, V/internals/kansi-auki, M/kotelo-sivu-2.jpg | ESTIMATE in size, laid out as in the frames |
| Opening | front moulding 30 mm forward, then the sheet cover up with the display on it, then the rear cover back | M/kotelo-avaus-1.gif: moulding and sheet cover are one assembly that goes forward, then up. Shown as two panels, because a panel has one move only | order as drawn, distances ESTIMATE |
| Keyboard | Model M of `valuepoint` with a blue IBM on a grey oval, and "SysRq" (green) and "Break" on the front faces of two keys | badge: chosen as on the keyboard photographed with this display, M/naytto-kokoonpano-1.jpg, drawn after V/keyboard/model-m-1995-paalta-suoraan; other 77s have a grey badge on a pale oval (V/case/kokoonpano-edesta). Front prints V/case/kokoonpano-edesta, V/case/etu-viistosta. Size and weight of the legends V/keyboard/model-m-1995-paalta-suoraan | shape: see valuepoint/sources.md |
| Mouse | IBM 33G5430: size, underside and logo of `valuepoint`, own shell with arched back and joint | V/case/kokoonpano-edesta shows an off-white two-button mouse of this outline; its logo is not readable; outline V/mouse/ibm-hiiri-paalta-suoraan, type number V/mouse/ibm-hiiri-pohja, side V/mouse/ibm-hiiri-kylki | type probable; heights of the arch SCALED on a tilted view, +-3 mm |
| Cables | coiled keyboard cord (24 turns, 18 mm across), mouse cord, display cable with a 15-pin plug | coil V/case/kansi-ylaviisto; keyboard plug V/cables/model-m-ps2-pistoke; other plugs ESTIMATE | route on the desk ESTIMATE |
| Left out | mains cords, the owners' CD-ROM drive, sound and network cards, labels | - | - |

Views that repeat a photo's camera:

| View | Photo |
|---|---|
| `ref_naytto` | M/naytto-kokoonpano-1.jpg |
| `ref_g40_front` | M/naytto-g40-edesta.jpg (display only, as in the next three) |
| `ref_g40_rear` | M/kotelo-takaa-g40-naytto.jpg |
| `ref_g40_vasen` | M/kotelo-sivu-g40-naytto-vasen.jpg |
| `ref_g40_oikea` | M/kotelo-sivu-g40-naytto-oikea.jpg |
| `ref_sivu` | M/kotelo-sivu-1.jpg |
| `ref_etu40` | M/sisar-40-kotelo-etu-1.webp (sister machine) |
| `ref_taka77` | V/case/takaa-ja-kylki |
| `ref_taka57` | M/sisar-57-kotelo-takaa-2.webp (sister machine, camera placed by eye) |

## Inside

Code: `open.py` (parts, steps), `layout.py` (places on the boards), `boards.py`, `frame.py` (steel, drives, supply, cables), `inart.py` (pictures).
K = the private photos `ps2m77/sisus-*`. B and V as above; HUtaTQGOLRE, MBAzcO1D3dE and GjCUsmro2VY are clips of V. Clip qx5Y_4k1yPo shows a Model 77 with another planar: used for the case only.
Which planar: the closed model's rear has SCSI, two serial, parallel, keyboard and mouse ports and no video. That is the "Bermuda" planar of B. The places of its ports in K/sisus-emolevy-4.jpg agree with the closed model within 2.6 mm.

| Item | Modelled | Source | Status |
|---|---|---|---|
| Planar | 39G6086, for the 486DX2; chips, sockets, headers, oscillators and jumpers with their markings and reference numbers; the empty place U48 | K/sisus-emolevy-4.jpg (flat scan, 23.72 px/mm across, 22.5 px/mm along), B for the functions | SCALED; heights ESTIMATE; tracks drawn, not copied; date codes left out |
| Planar, solder side | rows of soldered pins under the parts, small parts | K/sisus-emolevy-taka-1.jpg shows the sister planar 39G2668 | ESTIMATE |
| Processor | 486DX2-66 in a pin grid socket under a gold heat sink of four blocks | V, HUtaTQGOLRE 08m15s | heat sink SCALED; print on the hidden processor ESTIMATE |
| Memory | two 72-pin modules, in J9 and J10 | V shows a module in J9 | second module and the chips on both ESTIMATE |
| Riser | FRU 87F4836, five Micro Channel sockets (J1 the longest), battery holder, resistor networks, steel plate with its openings; bar code label left blank | K/sisus-riser-1.jpg (7.9 px/mm from the 20.4 mm pitch of the slots), rear K/sisus-riser-3.jpg | SCALED; small parts on the rear by eye |
| Display adapter | XGA-2, FRU 87F4774, with its blue extension | V, HUtaTQGOLRE, squared up on the board's outline | SCALED, about 1 mm; solder side ESTIMATE |
| Case | pan, rear wall, drive cage with its windows and black clips, top plate with dimples | V, HUtaTQGOLRE 09m15s, MBAzcO1D3dE, GjCUsmro2VY 01m10s; K/sisus-asemat-1.jpg | by eye, about 5 mm; shelves in the cage and holes in the floor ESTIMATE |
| Drive retainer | strip with a blue handle across the front of the cage | V, HUtaTQGOLRE 09m15s | SCALED by eye |
| Card guide | cream plastic, a shelf for each slot | V, clips above | outline by eye, depth ESTIMATE |
| Diskette drive, hard disk | 2.88 MB drive, 200 MB SCSI disk WDS-3200; label without its serial number | V, GjCUsmro2VY | tops by eye; undersides and the disk's mounting frame ESTIMATE |
| Control panel, rear side | power switch, loudspeaker, lead | none found | ESTIMATE, kept plain; `PENDING: request 289` |
| Power supply | stepped box, vents, yellow DANGER label; 197 W, FRU 92F0058 | V, HUtaTQGOLRE 08m15s; rating label from the same supply in a sister Model 57; IBM's Hardware Maintenance Manual | SCALED; length of the low part ESTIMATE |
| Leads and ribbon cables | colours, plugs, blue edge | V, HUtaTQGOLRE 08m15s, GjCUsmro2VY 01m10s | route simplified, ESTIMATE; the spare drive plugs are left out |
| Order of taking apart | cover, rear cover, cables, adapter and guide, drives, riser, supply, planar | IBM's drawings K/kotelo-avaus-1.gif and K/sisus-virtalahde-1.gif; V | follows the drawings and clips |
| Left out | bar codes, serial numbers, dates of one machine, owners' extra cards | - | - |

## Lamps and parts that open

No manual with the colours of the lamps was found. The running set in M/naytto-kokoonpano-1.jpg shows three of them lit.

| Item | Modelled | Source | Status |
|---|---|---|---|
| `lamp_power` | window beside the power sign; dark when off, green when lit | M/naytto-kokoonpano-1.jpg, lit | READ. It was drawn lit before |
| `lamp_hd` | window beside the disk sign; dark when off | place and sign same photo; dark there while the set idles | READ; colour lit ESTIMATE (green) |
| `lamp_fd0` | small window low on the left of the drive front | M/naytto-kokoonpano-1.jpg, V/drives/etupaneeli-lahelta, dark | READ; colour lit ESTIMATE (green) |
| `lamp_monitor` | window under the power sign of the G40 | M/naytto-kokoonpano-1.jpg, lit green | READ. It was drawn lit before |
| `lamp_num`, `lamp_caps`, `lamp_scroll` | lenses over the three dark windows of the lamp panel, 4.6 x 1.9 mm | M/naytto-kokoonpano-1.jpg: Num Lock lit green, the others dark; panel K/01, K/04 of `valuepoint` | READ; Caps Lock and Scroll Lock take the green of Num Lock |
| `flap_fd0` | dark grey plate right behind the slot and its notch, turns in and up about its upper edge; the dark way into the drive behind it | M/naytto-kokoonpano-1.jpg: a grey plate fills the notch; V/drives/etupaneeli-lahelta, brightened: the plate and the shadow of the front's edge on it; V/drives/77-asemat-lahelta: a diskette in its place | plate READ; its hinge, angle and speed ESTIMATE |
| `button_fd0` | blue-green eject button, "2.88" rides with it | V/drives/etupaneeli-lahelta | READ; travel 2 mm ESTIMATE |

No tray: this set has a blank where other Model 77s carry a CD-ROM drive.
