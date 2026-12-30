# Dell Dimension 8100 desk set: what each detail is modelled from

Code: `model.py`, `case.py`, `front.py`, `rear.py`, `e770.py`, `kbd.py`, `mouse.py`, `art.py`, `trace.py` (letter outlines), `live.py` (lamps and parts that open).
All photographs, video frames and manual pages are private references for comparison only: neither in this repo nor on any page.
New photos of 23 December, folder `pilvi-refs-v2/dim8100/`: PW-S = tower-inside-side-open-02-pcwatch, AT-S = tower-inside-side-open-01-atmarkit, PW-34 = tower-front-left34-02-pcwatch, SET = set-tower-monitor-keyboard-mouse-01-pcwatch.
Short names: RG1-RG6 = six photos of one 8100 on recycledgoods.com; RG3 shows only the name plate, RG4 only the stickers and the foot. AT = the @IT review of the 8100, atmarkit.itmedia.co.jp. PW = the PC Watch review, 9 January 2001.
MAN = Dell Dimension 8100 Solutions Guide, November 2000 (p. 13, 14, 42, 43, 47, 64). VF = `video-frames/dim8100/`. OT = `muut-lahteet-2026-12-22/dim8100/`; TORI = OT/logo-kotelo-edesta-tori-02, the sharpest front; IMP-F and IMP-R = OT/kotelo-edesta-impress and kotelo-takaa-impress.
E2-E8 = photos of the Dell E770s on crtdatabase.com (black and beige examples). SK = photos of the Dell SK-8100 on deskthority.net. IM = IntelliMouse Optical photos (deskthority.net, Wikimedia Commons) and VF/mouse.
MEASURED = printed in a document or a connector standard; SCALED = measured in photos through a fitted camera; ESTIMATE = no source shows it well enough.

## Which parts belong together

| Part | Choice | Evidence | Status |
|---|---|---|---|
| Display | shape of the black Dell E770s, 17 inch, label dated August 2001 | A 2001 packing slip for an 8100 names a "17in E771 Monitor", so the **documented model is the E771**. Only two dark frames of an E771a are at hand (VF/monitor/e771a), showing the front alone: four small buttons, power button at the right. The E770s has the same arrangement and is close in date; one owner's 8100 set (VF/monitor/dell-musta-crt-*-6Q7SrTopHCI) has a black CRT with the E770s front, label not seen. Dell's 2001 television advertisement shows the same layout, with the buttons a little further right and a darker power button. The E773p (about 2004) has another front and rear; another black Dell CRT (VF, chassis CM2317P) has other buttons | ESTIMATE, stand-in for the E771 |
| Display, other models seen | none of them modelled | A May 2001 Computerworld review names the 19 inch **M991** with the 8100; monitor-m991-* show a black one (label March 2001): taller tapering rear with a stepped, vented top, round badge, five small buttons. SET shows Dell's press set with a P-series Trinitron, flat face, printed logo, buttons under the bezel. Both are other cases than the E770s, so they neither confirm nor contradict its shape; the dark charcoal colour agrees | compared, E770s kept |
| Keyboard | Dell Enhanced QuietKey SK-8100, black | The slip names a "Keyboard 3Button Interne..." (part 9D334). The same owner's set shows a round key right of F12, as on the SK-8100 / RT7D00. Dell's driver page for that keyboard is reported to list the 8100 (second-hand, not opened). No photo ties 9D334 to a model name | ESTIMATE for 9D334 |
| Mouse | Microsoft IntelliMouse Optical, black | The slip names a Logitech three-button USB wheel mouse; no photo of it was found | stand-in; not confirmed for the 8100 |
| Speakers | left out | The slip names Harman Kardon speakers. Frames of a black HK-695 exist, but the triangle limit is used up | not modelled |

## Tower

| Item | Modelled | Source | Status |
|---|---|---|---|
| Outside size | 208.5 wide (214 at the front of the foot) x 453 high x 455 deep | **Depth** measured in photos of the open side, which show PCI connectors (84.84 mm long, 20.32 mm pitch) and slot screws (20.32 mm pitch): PW-S 455 +-6, AT-S 452 +-8, VF/internals/sisus-kylki-suoraan 457 +-15 (470 by its connectors, 443 by its height). Cameras fitted to oblique photos agree but say less: AT 456 +-8, PW-34 472 +-12, SET 480 +-19, RG1 485 +-18, all four with one common depth 462 +-8. In PW-S the front panel is as high (497 px) as the tower is deep (502 px), so 491 cannot be right. Documents: MAN p. 64 "49.1 x 22.2 x 45.3 cm" as H x W x D fits in its depth, not in its height; AT 203 W x 487 D x 445 H and PW 203 x 445 x 487 as W x D x H differ only in which figure is the depth, and the photos side with PW's depth; manualmachine.com 445.3 H x 205.7 W x 437.5 D. **Height**: PW-S gives 449 +-4 with the foot, the PW front 446 +-5, documents 445; 453 is kept, within 2 percent, because heights and widths on the front agree with the photos to 2-4 mm. Width: height with foot over cover width is 2.15 in IMP-R and 2.17 in IMP-F | SCALED, depth +-6 mm, height -8 to +1 mm, width +-3 mm |
| Covers | two halves joined along the top, 2.5 mm thick, sides drawn in 6 mm over the top 41 mm | RG1, RG2, AT, VF/case/paalta; thickness ESTIMATE | SCALED |
| Joint of front and covers | 46 mm behind the foremost point of the front; covers 409 mm long | PW-S 412 +-4, AT-S 401 +-5, RG1 | SCALED |
| X on the sides | four tapering creases and a 27 x 29 mm field, its middle 209 mm behind the joint | RG1 through the fitted camera, RG2, PW-34 | SCALED +-5 mm, depth ESTIMATE |
| Front curve | leans forward 12 mm over the lower 246 mm, bowed 12 mm at the edges | RG1, TORI, VF | SCALED |
| Upper silver frame | 194 mm wide, z 246 to 442, drawn in with the covers at the top, edges rounded about 2.5 mm, dark joint to the covers | TORI, IMP-F, RG1 | SCALED, radii ESTIMATE |
| Diskette opening | 124 x 11 mm slot with a swelling to 26 mm, soft-edged funnel, domed eject button r 6, lamp hole | TORI, VF/drives | SCALED, funnel depth ESTIMATE |
| Drive opening | 148.8 x 144.8 mm with a sloping, soft-edged surround and two bars | TORI, IMP-F | SCALED |
| Drives | two black CD drives, 148 x 42 mm bay height, one silver blank below; disc mark in black relief on black | TORI, RG1, IMP-F | SCALED, relief ESTIMATE |
| Lower panel | 193 mm wide half ellipse, z 86.5 to 242.4, its top 19 mm rolled back; dark crescent with a thin lip under it | TORI, RG1, IMP-F, VF/case/etu-alaosa | SCALED, roll and crescent depth ESTIMATE |
| Dell badge | dome r 19 in a shallow dished ring, chrome relief logo 29 mm | TORI, VF/logos/dell-kilpi-napit | SCALED, letters drawn |
| Buttons and lamp | power r 7, second button r 5.7 with the maker's tilted E in relief, disk lamp r 2.9, joined by a silver groove 2.7 mm wide; moulded disk sign | TORI, IMP-F, VF/logos/dell-kilpi-napit; MAN p. 64 names the second one the E-Support button | SCALED |
| Name plate | 34.9 x 12.7 mm "Dimension 8100", corners r 0.65, thin shadow gap | RG3 | SCALED, letters traced |
| Cover release | round button r 8 and a groove at the lower left | RG1, PW front, MAN p. 43 | SCALED |
| Stickers | Pentium 4 20 x 24.6 mm, Windows 2000 / 98 19.6 x 26 mm, rounded corners | RG4; place RG1, TORI; the blue differs between photos (RG4 cyan, VF/logos/tarrat royal), royal used | SCALED, traced; the word "pentium" in a stand-in typeface (torn on RG4) |
| Connector sheet | 37.5 x 241.5 mm, teal, magenta, violet, green and black fields with signs | RG5, OT/kotelo-takaa-tori-03 | SCALED |
| Parallel port | DB-25 female, magenta, upright, 13-hole row to the right, round threaded inserts on rounded ears | RG5, MAN p. 13; pin places by standard | SCALED + MEASURED |
| Serial port | DE-9 male, teal, upright, 5-pin row to the right, same ears | RG5, MAN p. 13 | SCALED + MEASURED |
| PS/2 sockets | violet keyboard and green mouse, 6 pins, key slot to the right, metal ring r 7.1 | RG5 | SCALED |
| Diagnostic lamps | 4 holes in a row | RG5 | SCALED |
| USB | 2 upright pairs, marked 1 and 2 | RG5, MAN p. 14 | SCALED |
| Network | RJ45 with 8 contacts, on its side: contacts to the left, latch and two small lamp windows to the right | OT/kotelo-takaa-tori-03, RG5 | SCALED; corrected 26 December, it was drawn upright |
| Mains inlet | IEC C14 on end, three blades, earth pin to the left; no cord | RG5; blades IEC 60320 | SCALED + MEASURED |
| Fan grilles | square holes 6.7 mm at 8.1 mm: 11 rows at the top, 13 rows with a closed middle below; ring guard with diagonal struts behind the upper one | RG5, IMP-R | SCALED, counted; what else lies behind is a stand-in |
| Card slots | 6 at 20.32 mm | RG6; pitch by standard | SCALED + MEASURED |
| Cards | VGA DE-15; three blanks with two ribs and a pressed upside-down DELL; sound card with DA-15 (7 holes above, 8 below) and five jacks; modem with two RJ11; card plates warmer, blanks a darker zinc than the rear sheet | RG6 (this machine's cards; others had other cards) | SCALED, pressing depth drawn |
| Rear rim of the covers | 12.5 mm at the sides, 11.5 mm over the top | IMP-R (640 px) | SCALED +-1.5 mm |
| Rear label | 39.5 x 17 mm, bars invented, code left out on purpose | RG5 | SCALED |
| Padlock ring | bent tab with two holes in a T-shaped slot | RG6, MAN p. 42 | SCALED |
| Foot | thin plate, 381 mm long, ending about 28 mm before the rear edge of the covers, about 3 mm wider than the body a side in front, no wider than the covers at the rear, front and rear edges bowed outward 11 mm, arched underneath | IMP-F, IMP-R, RG4, OT/kotelo-takaa-tori-03, length PW-S, RG1; underside not seen | SCALED +-2 mm, underside ESTIMATE, PENDING: request 134 |
| Sides seen square on | outline from PW-S and AT-S (cover off); the cover itself from oblique photos only | PW-S, AT-S, RG1, RG2, AT | SCALED, PENDING: request 132 |
| How it opens | left cover swings out from the bottom, then the front tilts forward at the top off two lower hooks | MAN p. 43, 47; VF/case/kuori-aukeaa; angles ESTIMATE | order MEASURED |
| Chassis sheets | plain 1 mm walls | not studied yet | ESTIMATE |

## Display (E770s)

| Item | Modelled | Source | Status |
|---|---|---|---|
| Outside | 404 x 417 mm, about 435 deep | E2, E3, E5, E7, E8 fitted together; scale from the 16.0 inch visible picture | SCALED, depth +-10 mm |
| Edges of the bezel | arched 2.5 mm at the top and 9 mm at the bottom, front bowed 15 mm | E2 through a camera fitted to 14 points (view ref_e770_front) | SCALED +-1.5 mm |
| Glass outline | 326 x 245 mm opening, corner radius 5 | E2 | SCALED |
| Tube curvature | sphere, radius 1270 mm | E2 through the fitted camera: a free fit gives 870-900 mm, 900 to 1270 fit about equally well (0.5-0.7 px), a flat face does not (3.7 px). 1270 is the largest that also suits the bezel and the 16.0 inch figure | SCALED, 900-1500 |
| Lit raster | 319 x 239 mm, 16.0 inch | crtdatabase entry (17 inch tube, 16.0 visible) | MEASURED diagonal |
| Border round the picture | 2 to 3 mm, dark glass | no photo shows it: the lit frames at hand have a black boot screen, E2 is unlit | ESTIMATE |
| Front controls | four buttons r 4.5 and 6.2, power r 8.4, one lamp, EXIT and MENU, faint signs | E2; lamp: see "Lamps and parts that open" | SCALED, signs simplified |
| Front logo | 25 mm, printed | E2 | SCALED |
| Rear shell | half-round drum with D-shaped ends | E3, E7 | SCALED |
| Vented box | 39 slots over 209 mm in two rows, the middle 19 closed; 28 slots in two rows on each side | E3, E5, E7, E8 | SCALED, counted |
| Lower box | 202 x 170 mm, side vents | E3, E4, E7 | SCALED |
| Type label | full layout, unit numbers left out | E4 | SCALED, stand-in Helvetica |
| Signal cable | captive, with a core | E8; the place of the core ESTIMATE | SCALED |
| Mains inlet | not seen in any photo, left out | - | PENDING: request 203 |
| Foot | disc r 124 with a bowl | E2, E7 | SCALED, underside ESTIMATE |

## Keyboard (SK-8100)

| Item | Modelled | Source | Status |
|---|---|---|---|
| Key pitch | 19.05 mm, 104 keys, US layout; gaps of 0.4 key after Esc and 0.28 between the groups of the function row; stepped Caps Lock | standard; SK rectified by its letter keys | MEASURED pitch, gaps SCALED +-0.1 key |
| Case | 452 x 170 mm, 32 mm high at the rear, bowed rear edge | SK top view rectified by its keys | SCALED +-5 mm, heights ESTIMATE |
| Round keys | r 3.8, 5.8, 3.8 at 9.1, 11.3 and 13.4 keys and r 5.8 at 14.55 keys from the left edge of the main block | SK | SCALED +-3 mm |
| Legends | capitals 3.8 mm high, digits 2.9, words 2.3; Backspace and Enter arrows 11 mm, Tab arrows 12 mm against bars, hollow Shift arrow, old waving Windows flag | SK top left part, against the pitch; arrows also VF/keyboard/sk8110-vasen-puoli (sister model) | SCALED +-0.4 mm, stand-in Helvetica |
| Signs at the round keys | envelope, house, glass, moon: stand-ins, too small to read | SK | PENDING: request 216 |
| Lamps | three with keyhole recesses, Num / Caps / Scroll Lock | SK, VF/keyboard/rt7d20-merkkivalot (same family) | SCALED |
| Dell logo | moulded, 32 mm, above F2-F4 | SK | SCALED, relief drawn |
| Underside | plain | SK shows ribs, feet and a label | simplified |
| Plug | violet mini-DIN | SK | SCALED |

## Mouse (IntelliMouse Optical)

| Item | Modelled | Source | Status |
|---|---|---|---|
| Size | 126 x 68.1 x 39.3 mm | Microsoft data sheet | MEASURED |
| Shape | body with satin grain, silver nose in one piece with the skirt, wheel island, side buttons, red tail lens | IM | SCALED |
| Wordmark | "Microsoft" on the back | IM | SCALED, stand-in italic |
| Place | buttons and cord towards the machine, red tail towards the visitor | the way a mouse is used | cord's way ESTIMATE |
| Underside | plain red-tinted plate | VF/mouse/pohja | simplified |
| Plug | green mini-DIN (sold with a USB plug and an adapter) | place by the socket's colour | ESTIMATE |

## Inside

Code: `open.py` (parts, steps), `metal.py` (sheets, supply, cooling, drives, cables), `boards.py`, `layout.py` (places), `inart.py` and
`sheets.py` (print). Short names, all in `muut/kuvat/dim8100/` unless said otherwise: PW-S = `sisus-avattu-impress.jpg` (open side), PW-B = `sisus-emolevy-impress.jpg` (system board from
straight above), AT = the `sisus-*-atmarkit.jpg` set, TORI-04 / TORI-05 = `sisus-vrm-kortit-tori-04.jpg`, `sisus-avattu-tori-05.jpg`, MAN = `ohje-dell_servi.pdf`, VF = `video-frames/dim8100/`.
The set-up is that of the machine in VF, which has the cards of the closed model's rear. The memory is the pair of AT and PW-B's time; the machine in VF has black heat spreaders.

| Item | Modelled | Source | Status |
|---|---|---|---|
| Bare sheet metal | cool mid-grey zinc | PW-S, TORI-05 | SCALED by eye against the drive bodies |
| Order and hinges | cover, front panel, supply swung up on its upper edge, cards, drives, board | MAN; supply in VF/internals 03m32s and AT | SEEN |
| System board | Socket 423, Intel 850, 1 AGP, 5 PCI, 4 RIMM; places kept in PW-B's pixels at 0.64 mm | PW-B, scale from the PCI connectors (84.84 mm, 20.32 mm apart) | SCALED about 1 mm; heights ESTIMATE |
| Fit to the closed rear | 45 px between AGP slot and network socket stretched by 3.7 mm | closed model's slots against PW-B | adjusted: the photo's board and the closed rear differ by that much |
| Cooler on the memory controller | black, with a wire clip | VF/internals 04m06s | SCALED; the early board of PW-B has none |
| Tracks, small parts | areas where they stand close together | PW-B, TORI-04 | areas SCALED, single places invented |
| Solder side of all boards | pins of the parts in place, tracks invented | none, request sent | ESTIMATE |
| Processor, socket | 53 mm carrier, 423 socket | AT, VF/pcb | SCALED |
| Processor cooler | 16 plates with thick ends, no fan | PW-S, VF/internals 04m12s | SCALED 3 mm |
| Regulator | board in its own slot, ridged heat sink above, capacitors below | AT, TORI-04, PW-S | SCALED; height ESTIMATE |
| Memory | two RIMMs, two continuity modules | AT, VF/internals 03m41s | SCALED |
| Graphics card | GeForce2 MX, places from the squared frame; no TV socket, as the closed rear has none | VF/pcb 06m41s | SCALED 1 mm |
| Sound card | Sound Blaster Live! | VF/pcb 06m49s | SCALED 1 mm |
| Modem card | bracket as in the closed model, plain board | no photo, request sent | ESTIMATE |
| Power supply | 150 x 140 x 86 mm (ATX), cover plate with its windows, words and the spring tongue cut free on three sides | TORI-05 and PW-S for the plate, VF/logos for the label | plate SCALED; the box's far sides ESTIMATE; codes and dates left out |
| Air duct, fan | green moulding, 92 mm fan with label at the rear | VF/internals 03m32s, 06m05s | SCALED 5 mm; inside of the duct ESTIMATE |
| Drive cage, bracket | staggered slots, screw holes, shaped window with its lever, screw tongue; read off the squared side of PW-S | PW-S, VF/internals 03m41s | SCALED 3 mm |
| Drives | standard sizes 146 x 41, 102 x 25 mm; labels in own words | AT, VF/drives | rear of the optical drives SCALED; hard drive and undersides ESTIMATE |
| Card brace | bent bar | AT, MAN p. 48 | SCALED 5 mm |
| Spare rails, perforated floor, release tab | in place | PW-S, VF/internals 04m06s | SCALED |
| Front of the frame | plain sheet with the drive openings of the closed model | no photo, request sent | ESTIMATE |
| Cables | ribbons, sound lead, plugs; leads of the supply are drawn live | VF/internals | courses simplified, number of wires reduced |

## Lamps and parts that open

Names as in `live.py` and `live_parts.json`. "Lit" is the colour given to the hall; all lamps are drawn unlit.
MAN = Dell's guide for the 8100, November 2000 (`muut/kuvat/dim8100/ohje-dell_servi.pdf`; its text layer is shifted by 29 characters). Its table "Controls and Lights", p. 64, names every lamp with its colour, but has no picture of the front.

| Lamp | Place | Meaning | Lit colour |
|---|---|---|---|
| `lamp_power` | the clear sign in the power button: TORI shows it dark and glossy, let in flush. That this is the lamp is an ESTIMATE: MAN p. 64 has a "dual-color LED on front panel", and the front shows no other place for it than the button | on: MAN p. 21, 64; blinks green in sleep | green, `amber` = yellow for diagnostics: MAN p. 64; tones ESTIMATE |
| `lamp_hd` | hole under the two buttons, beside the disk sign: TORI, VF/logos/dell-kilpi-napit | hard-drive access: MAN p. 64 | green: MAN p. 64; tone ESTIMATE |
| `lamp_cd`, `lamp_cd2` | small window right of the volume wheel, upper and lower drive: RG1, IMP-F | busy: ESTIMATE; the guide of the sister model 8200 says so of its CD drive | pale window SEEN in RG1; green ESTIMATE |
| `lamp_fd0` | small hole under the diskette slot, left of the middle: TORI, IMP-F | drive in use: ESTIMATE, as in the guide of the 8200 | green ESTIMATE |
| `lamp_diag_0` to `_3` | four holes in a row under the serial and PS/2 sockets at the **rear**, from the left: RG5, VF/ports/taka-ylaosa-liittimet | all four green when all is well: MAN p. 22. That they are A, B, C, D from the left is an ESTIMATE | green: MAN p. 22; `amber` = yellow in fault codes: owners' reports on Dell's forum, amber and green in the guide of the 8200 (p. 94); tones ESTIMATE |
| `lamp_link`, `lamp_net` | two windows at the latch of the network socket: OT/kotelo-takaa-tori-03, RG5; which is which ESTIMATE | connection and speed; activity: MAN p. 64, also p. 30 | link green for 10 Mb/s, `amber` = orange for 100; activity yellow: MAN p. 64; tones ESTIMATE |
| `lamp_monitor` | left of the power button: E2 (unlit, near black) | on: SEEN lit in VF/monitor/dell-musta-crt-lahelta and -edesta | yellow-green, SEEN there |
| `lamp_num`, `lamp_caps`, `lamp_scroll` | under the printed names: SK, VF/keyboard/rt7d20-merkkivalot | the printed names; Num Lock SEEN lit on an 8100 set in VF/case/koko-setti-b (sister keyboard) | overexposed there; green ESTIMATE |

| Part | How it opens | Source | Status |
|---|---|---|---|
| Front door | **there is none.** The silver parts are fixed; the whole panel comes off only after the cover, tilting forward at the top | MAN p. 47; TORI, VF. The 8200 has a small door, the 8100 not | SEEN |
| `tray_cd`, `tray_cd2` | door and tray of the upper and lower drive come 122 mm straight out in 1.6 s | doors SEEN shut in TORI, RG1; no photo of an open one | travel, tray, its colour and the inside ESTIMATE |
| `button_cd`, `button_cd2` | goes in 1.2 mm, works the tray | place TORI, RG1 | travel ESTIMATE |
| Diskette slot | an open funnel; no flap can be seen, so none is made | TORI, IMP-F | SEEN |
| `button_fd0` | goes in 2 mm; it belongs to the diskette and works no part | place TORI | travel ESTIMATE |

## Views beside photographs

| View | Photo path |
|---|---|
| ref_tower_front | tyo/dim8100/web/rg1.jpg |
| ref_tower_rear | tyo/dim8100/web/rg2.jpg |
| ref_rear_ports | tyo/dim8100/web/rg5.jpg |
| ref_card_slots | tyo/dim8100/web/rg6.jpg |
| ref_tower_left34 | pilvi-refs-v2/dim8100/tower-front-left34-02-pcwatch.jpg |
| ref_tower_front_straight | pilvi-refs-v2/dim8100/tower-front-01-pcwatch.jpg |
| ref_tower_rear_straight | pilvi-refs-v2/dim8100/tower-rear-01-pcwatch.jpg (early unit without the coloured port strips, other cards) |
| ref_tower_right | tyo/dim8100/web/atmarkit-front.jpg |
| ref_tower_above | video-frames/dim8100/case/etuviisto-eyoUeFziFwc-00m02s.jpg |
| ref_tower_rear_high | video-frames/dim8100/ports/takaa-kokonaan-eyoUeFziFwc-02m15s.jpg |
| ref_e770_front | tyo/dim8100/web/e2.jpg |
| ref_e770_side | tyo/dim8100/web/e7.jpg |
| ref_e770_rear | tyo/dim8100/web/e8.jpg |
| ref_mouse_side | video-frames/dim8100/mouse/intellimouse-optical-sivulta-IM3Wbif_sek-11m52s.jpg |

The diskette drive's spindle disc is drawn a little flatter (ESTIMATE), so that the drive slides out without crossing the chassis.

## Checked again on 26 December 2026

| Detail | Now | Source | Status |
|---|---|---|---|
| Silver of the front | grey paint with fine metal flakes, darker than before; the mouse keeps its own lighter tone | TORI, RG1 | tone and grain by eye, ESTIMATE |
| Dark joint in the front | its fins stand 6 mm further back, in shadow | TORI, RG1 | depth ESTIMATE |
| Lamp windows of the drives, unlit | pale grey green | RG1 | SEEN |
| Disc marks and keyboard name | raised letters in the plastic's own colour | RG1, SK | SEEN |
| Caps Lock | the low step beside the letters slopes, no pale edge; the case's corners are rounder | SK | SEEN, size ESTIMATE |
| Serial port | the insert round the pins is teal | RG5 | SEEN |
