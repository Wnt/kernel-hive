# Three Rivers PERQ 1A: what each detail is modelled from

Code: `perq.py`, `perq_case.py`, `perq_rear.py`, `perq_monitor.py`, `perq_desk.py`, `perq_art.py`. The photos are private references for comparison only: neither in this repo nor on any page.

**Variant: the Three Rivers badge.** It is the one whose photos cover the most: the 3RCC colour advertisement and hardware sheets (cabinet, monitor, keyboard, tablet and pen together), the 1979-80 brochures
(straight prints of both logos), and video frames of a surviving machine from the front, side, rear and with its covers off. The ICL badge (square ICL mark before "PERQ") is in the photos of the Centre for
Computing History, York and Edinburgh; these serve only for shapes that both share, and are marked "ICL sister". The PERQ 1A differs from the PERQ 1 in its processor board (16K control store), not outside.

Short names (folders under `M/ref/` unless told otherwise):
AD = `muut-lahteet-2026-12-22/perq/kotelo-edesta-3rcc-mainos-01.jpg`; HW = `open-sources-2026-12-22/perq/kotelo-edesta-3-3rcc-varikuva-jarjestelma-taulu.jpg`; SW = `.../naytto-edesta-3-3rcc-varikuva-kylki.jpg`;
B79 = `.../naytto-sivu-2-3rcc-1979-sivuprofiili.jpg` (side silhouette); B80 = `.../naytto-sivu-3-takaviisto-3rcc-1980-commons.jpg` (logos); ICL5 = `.../mitat-icl-1981-joulu-s5.jpg`, ICL6 = `.../mitat-icl-1981-s6.jpg`;
ICLD = `.../nappaimisto-hiiri-1-taulu-kyna.jpg`; CCH = `pilvi-refs/perq/front-01-computinghistory.jpg`, CCH3 = `pilvi-refs/perq/three-quarter-viewer-right-01-computinghistory.jpg` (ICL sister);
V = `video-frames/perq/`, frames of video QJY9k6KB66M: V-front `case/perq-paneelit-ja-naytto-…01m40s`, V-off `case/ilman-etupaneelia-…02m05s`, V-all `case/kokonaisuus-…02m10s`, V-badge `logos/perq-kilpi-…02m00s`,
V-fans `internals/takaa-tuulettimet-kortit-…02m35s`, V-side `internals/kylki-auki-kiintolevy-…02m45s` (the rear panel leans in its background), V-back `internals/taustalevy-…07m25s`, V-mon `monitor/naytto-viistosta-…08m00s`,
V-disk `monitor/naytto-ja-levykeasema-…01m55s`; VK = `keyboard/nappaimisto-ja-naytto-GdajQh0rC4o-03m00s`; VT = `case/naytto-nappaimisto-ja-piirtotaulu-09mC7LwwK-4-00m05s`.
KT = "KeyTest", Three Rivers' own keyboard test program (source at github.com/skeezicsb/PERQemu, a listing of 1980-83): it draws the keyboard with its real key positions.
MEASURED = printed in a document or a connector standard; SCALED = measured in a photo; ESTIMATE = no source shows it well enough; PENDING n = photo request n.

Video frames, checked one by one: QJY9k6KB66M and GdajQh0rC4o show a PERQ 1 with the Three Rivers badge (used); 09mC7LwwK-4 a PERQ 1 set, badge not visible (used for tablet and display glow only);
Fap-mXY80ls (`sisar-perq2-*`, `kriz-puck-*`) a PERQ 2 and its puck (not used). The landscape monitor in V-front is another machine's.

Which dimensions? The published ones disagree. Cabinet: ICL6 360 x 670 x 670 mm (w x h x d), Computer History Museum (CHM) 362 x 660 x 680, Davis 387 x 660 x 762. The front in V-front was straightened as a plane:
at 362 mm wide its opening for the 8-inch drive becomes 221 x 118 mm, which fits the drive's standard 217 x 117 mm bezel, and the front is 630 mm high over a 40 mm foot. Used: 362 (CHM) x 670 x 670 (ICL).
Monitor: ICL6 330 x 480 x 480, CHM 330 x 464 x 457 and 333 x 445 x 457. A camera fitted to SW/AD with the width fixed at 330 gives a height of 483 and a 381 mm high housing; the side in V-front has length : height 1.27 without the
hood. Used: 330 x 478 mm, housing 462 deep, 507 with the hood: the published depths can only be the housing without its hood.

| Item | Modelled | Source | Status |
|---|---|---|---|
| Cabinet, outside | 362 x 670 x 670 mm, front 630 mm high, plinth 20 mm, feet 20 mm | ICL6, CHM, V-front | MEASURED + SCALED |
| Front panel, one moulding | upper part 138 mm, black strip in a 22 mm recess, lower part; 19 mm thick, edges 8 mm round | V-front, V-off, V-all (it stands apart from the machine there); depth from the 1979 brochure's side drawing | SCALED |
| Drive opening | 221 x 119 mm, middle 2 mm right of centre | V-front | SCALED |
| 8-inch floppy drive | black front, door shut: grooved handle whose ledge stands 15 mm proud and laps over the edge of the opening, fixed plate with two notches above it, dull grey latch in the slot behind it, lower plate with the push bar | V-front (tones: plate 41,50,57, latch 60,67,73), V-off, V-disk, CCH3 for the open door; AD, HW, B79 for the shut one | SCALED; depths of ledge and bar from CCH3, ±4 mm; see "Lamps and parts that open" |
| Black strip, front | OFF, toggle, ON in a light Clarendon, Three Rivers mark, two screws | V-front, V-badge | SCALED; typeface Superclarendon is a stand-in |
| PERQ word and stripes, front | word 91 mm, stripes 276 mm, 3.0 / 3.8 / 5.0 / 8.7 mm high | V-front; outlines traced from B80 | SCALED |
| Three Rivers mark, front | 63 x 22 mm | V-front; traced from B80 | SCALED |
| Grilles, front | four of 14 slots 5 x 31 mm, pitch 7.85, in two shallow sunk panels 266 x 50 mm | V-front, V-badge | SCALED |
| Asset tag of a university, front | left out: not part of the machine | V-front | - |
| Top cover | one folded sheet: top, both upper sides and the walls of the side grooves below them; two screws a side in the groove, two screw heads near the front edge | V-side (the lower sheets are off there), V-off, V-disk, CCH3, AD | SCALED |
| Lower side sheets | separate, top edge turned in 18 mm, which closes the groove from below | V-side, V-front, AD | SCALED |
| Frame | posts and bars in grey taupe, brown plinth (see "Frame, colour" below), cross bars at the height of the strip, plinth set back 14 mm | V-off, V-all, V-front | SCALED |
| Feet | four screw feet, bright steel: slender stem on a small disc, 21 mm wide | AD, HW, V-front | SCALED, ±4 mm |
| Rear panel, one moulding | as the front; two round fan openings 112 mm, cable opening 139 x 110 mm, mains opening 79 x 51 mm | V-side, straightened as a plane: 136 x 111, 78 x 52 | SCALED, ±5 mm; the cable opening is 6 mm further left (from behind) than the frame gives, so that the plug of J1 clears its edge |
| Black strip, rear | light print in three groups; the middle one has two lines, 106 mm wide | V-side and V-fans, enlarged | "No user serviceable parts inside. Refer servicing to qualified personnel." fits the widths of the blurred words: ESTIMATE. The word before it and the outer groups cannot be read and are only hinted by bars: PENDING 221 |
| Fans | two of the 120 mm class behind a taupe plate, square wire guards with four rings and four screws, light motor hub 51 mm, bright flashes swept nearly along its rim out to 64 mm; no crossbar in front of them | V-fans, scaled by the 105 mm between the screws | SCALED; depth ESTIMATE |
| Safety switch under the fans | slot, metal strip, knob and paper tag "PULL TO CHEAT"; seen only when the rear panel is off | V-fans | SCALED |
| Backplane | green board with printed names: J1 I/O OPTION, J2 TABLET, J3 KEYBOARD, J4 RS-232, J5 DISPLAY, J6, GPIB, J13, Three Rivers mark on its side; upper screws of J2 to J5 level, those of J1 3 mm higher | V-back | SCALED |
| J5 | 37-pin D, upright | V-back: flange 69 mm to scale | SCALED + MEASURED (connector standard) |
| J1 | DD-50, three rows of contacts, upright | PQL: "50-pin DD-50 IO Option connector"; its flange in V-back is as long as that of J5, within the error | kind from document, size MEASURED (connector standard) |
| Printer lead | black hood on J1, brown cord behind the desk set to a black 25-way joint, into which the plug of the printer (`lbpcx`) goes | PQL: on a PERQ-1 the laser printer is driven from J1, a split cable brings a 25-way connector out of it, and a 25 to 37-way cable goes on to the printer; no photo | kinds from document; the Ethernet branch left out; hood, colour, thickness and route ESTIMATE. The plug drawn on the printer side has the 37-way width |
| J2, J3, J4 | 9-, 15- and 25-pin D, female, upright | V-back: flanges 31, 40, 55 mm to scale | SCALED + MEASURED |
| J6 | BNC | V-back | SCALED |
| GPIB | 24-way ribbon type of IEEE 488, lying, dark shell | V-back | SCALED + MEASURED; its contacts ESTIMATE |
| Mains plate | light plate, "made in usa", breaker button, orange neon lamp, IEC inlet between two screws | V-back | SCALED; the row at its foot is half hidden and soft: only "120 VAC" is drawn. The serial number is left out |
| Monitor, outside | 330 x 478 mm, housing 462 deep, front edge leaning 15 degrees, step at the rear | camera fits to V-front and AD at once with the outline left free: every corner within 6 mm of the model; B79 | SCALED + MEASURED |
| Monitor sides | raised band over the front and the top, lower field 5 mm deeper | V-front, SW, B79 | SCALED; the 5 mm ESTIMATE |
| Seams of the monitor | side mouldings stand about 3 mm proud of the middle | V-mon, V-front, V-fans | SCALED |
| Slots behind the head | two groups of eight shallow upright slots in the slope | V-front | right-hand group SCALED; left-hand one, their number and depth ESTIMATE |
| Tilt of the housing on its foot | level | ICL6 gives an adjustable elevation of ±5 degrees; the video machine stands 5 to 6 degrees nose down (V-front, V-disk), B79 level, AD about level | MEASURED (range); the level position is a choice, ESTIMATE |
| Hood | brown, 278 mm wide, four plain slopes to the glass that meet in mitre lines, no lip at the glass, leaning 8 degrees | SW, AD, V-mon, V-disk, CCH3 | SCALED |
| Picture tube | see "Picture tube" below | | |
| Monitor prints | PERQ 43 mm with stripes 226 mm on the raised band, Three Rivers mark 64 mm low on the side, brown, both sides | V-front (left), SW and AD (right) | SCALED |
| Monitor foot | brown, 272 mm wide, two side cheeks round a set-back front, low front plate with a sloping edge | V-disk, V-side, SW, AD | SCALED |
| Monitor rear | plain, flat; a plate with two round, finely knurled nuts low on the foot | V-fans, V-front | SCALED; upper half ESTIMATE: PENDING 220. V-front shows a pale rectangle near the edge high on the rear wall: its outline is clear, what it is not, so it is left out |
| Monitor cable | brown, from a plug on a thin plate on the rear wall of the foot; black hood with bright screws on J5 | V-front (plate and cable), V-fans, V-side, V-back | SCALED; kind and size of the plug at the foot ESTIMATE |
| Keyboard, outside | 375 x 176 x 73 mm, 15 degree slope, light top tray with a rib round its edge, brown wedge under it | CHM; B79; ICLD, CCH3 | MEASURED + SCALED |
| Strip above the keys | sunk 3 mm at the rear, running out to nothing at the front, 314 mm wide | AD, ICLD, CCH3 | SCALED |
| Keys | 60 in the arrangement of KT: L-shaped Tab and Return, stepped Shift and Lock, space bar 9.25 units, placed after AD (KT draws it a third of a key further left) | KT, AD, ICLD, CCH3 | MEASURED (arrangement) + SCALED |
| Legends, letters and signs | the characters KT gives for each key, white on dark grey | KT, AD | MEASURED; typeface and places on the cap ESTIMATE: PENDING 218 |
| Legends, function keys | INS, DEL, HELP, CTRL, TAB, LOCK, SHIFT, BACK SPACE, RETURN, LF, OOPS | names after KT, the PERQ manuals and PERQemu's key map; not legible in any photo | ESTIMATE: PENDING 218 |
| Rear and underside of the keyboard | plain; cord from the right half of the rear, as seen from the front | no photo | ESTIMATE: PENDING 219 |
| Tablet | 395 x 395 mm, 40 mm high (ICL6 45, CHM 38): thin light slab on a dark, set-back base; fine line 57 and 55 mm from the left and rear edges | ICL6, CHM, AD, HW, ICLD | MEASURED + SCALED; base ESTIMATE: PENDING 222 |
| Pen | dark brown, 153 mm, lying where AD shows it, thin grey cord in an arc over the right edge | AD, HW, ICLD (cord grey) | SCALED; where the cord ends ESTIMATE: PENDING 222 |
| Plugs of keyboard and tablet cords, mains cord | D hoods, moulded IEC plug, three-pin 120 V plug at the wall end | sizes by standard; only the monitor's hood and the mains plug at the cabinet are in V-back; the wall plug follows from "120 VAC" on the plate | ESTIMATE (keyboard, tablet, wall plug, the way the cords lie) |
| Underside of the cabinet | open plinth, plain floor sheet | no photo | ESTIMATE |
| Colours | brown #675143, light #d9d0bd, tablet #cfc7b8, keys #4b5252 | brown beside the ivory stripe in V-front, compared with the finished render from the same camera (linear ratio .25 .16 .12 there); light: V-front; others AD, HW | SCALED, keys and tablet by eye; the brown was warmed in the second look, against V-front (124 96 80 in the shade, 135 103 80 on the foot), which is a warm-lit frame |

## Picture tube

| Item | Value | Source | Status |
|---|---|---|---|
| Glass, visible outline | 227 x 292 mm, corners 6 mm, lower edge 144.5 mm below the middle of the hood | camera fits to AD (large and small picture) and SW with the 210 x 275 mm picture as scale: width 225 to 235, lower edge 138 to 155 below | SCALED, ±5 mm. An earlier version of this row gave 238 x 306 with 24 mm corners: wrong |
| Lit picture | 210 x 275 mm; dark margin 8.5 mm at the sides, about 13 below, 4 above | ICL6 ("raster 275 x 210 mm"); margins AD (small upright picture), SW, ICLD | MEASURED; margins SCALED |
| Curve | sphere, radius 580 mm, that of a 15-inch tube of the time | lit edges in V-mon, SW and B80 bow as in the views `ref_naytto` and `ref_viisto` | SCALED by comparison |
| Depth of the glass in the hood | middle 45 mm behind the hood's front | the same camera fits: 37 to 41, ±6 | SCALED, ±8 mm |
| Tilt | leans back with the hood, 8 degrees | SW | SCALED |

## Lamps and parts that open

SAO = Shugart SA850/851 OEM manual 39017-0 (November 1980), SAS = service manual 39018-0 (December 1980), both on bitsavers; ACD = ICL drawing 5155220, mains distribution 110 V,
`open-sources-2026-12-22/perq/piirros-virtalahde-ac-jakelu-110v.png`.

| Item | What it is | Source | Status |
|---|---|---|---|
| `lamp_mains` | round orange lamp on the mains plate at the rear. A neon lamp between line and neutral ahead of the switch and the interlocks ("neon hot", "neon neutral"): it burns whenever the plug is in, machine on or off | place V-back; meaning ACD | SCALED; read from the drawing |
| its colours | lit #ff6a26, dark #b4431b | V-back shows it bright orange; whether it burns there cannot be told | ESTIMATE |
| `lamp_fd0` | In Use lamp of the diskette drive, a round window 4.8 mm in the middle of the push bar | "Activity LED mounted in the push bar on the front panel", SAO 7.6; V-front shows a reddish spot in the middle of the bar | place SEEN, size SCALED from a blurred spot, ±2 mm |
| its colours | lit #ff2a18, dark #4a1719 | the spot in V-front is dark red; no photo of it lit | ESTIMATE |
| `door_fd0`, shut | the handle stands 29 mm lower and covers the slot, its ledge just above the push bar; two dark notches show in the plate above it | AD, HW, B79: lower edge 53 to 58 % down the opening | SCALED, ±3 mm |
| `door_fd0`, open | the position of V-front, V-off, V-disk and CCH3 | those | SCALED |
| way of the door | the handle is screwed to the cartridge guide, which turns on an axle in the casting: 6.65 degrees about a point 250 mm behind the front | SAS 2.4.3, 2.4.13 and figure 48; the length of the arm is not given | kind from document, arm and 0.2 s ESTIMATE |
| `button_fd0` | push bar: "open cartridge guide by pressing pushbar on front of drive"; one shuts the door by pressing its ledge down | SAS 2.4.3 | document; travel 2 mm ESTIMATE |
| Slot behind the open door | 40 mm deep and dark, edges of the cartridge guide at both sides of the latch | V-off, V-disk | SCALED; depth ESTIMATE |
| Front panel, monitor, keyboard | no lamps; ON/OFF is a plain toggle | V-front, V-badge, V-mon, AD, ICLD | SEEN |

That the drive is a Shugart SA851 follows from R. D. Davis' PERQ notes (18.3); its front agrees with figures 48 and 50 of SAS.
Until December 2026 the model stood with this door open; the far version was made anew with the door shut.

## Views that match photos

Each camera was solved from the pixels of known points; the views look straight, so turn and crop the photo to match.

| View | Photo |
|---|---|
| ref_etu | `video-frames/perq/case/perq-paneelit-ja-naytto-QJY9k6KB66M-01m40s.jpg` (cabinet at the right) |
| ref_mainos | `muut-lahteet-2026-12-22/perq/kotelo-edesta-3rcc-mainos-01.jpg` (cabinet at the left) |
| ref_naytto | `muut-lahteet-2026-12-22/perq/kotelo-edesta-3rcc-mainos-01.jpg` (monitor) |
| ref_kylki | `video-frames/perq/case/perq-paneelit-ja-naytto-QJY9k6KB66M-01m40s.jpg` (monitor at the left) |
| ref_viisto | `video-frames/perq/monitor/naytto-viistosta-QJY9k6KB66M-08m00s.jpg` |
| ref_jalka | `video-frames/perq/monitor/naytto-ja-levykeasema-QJY9k6KB66M-01m55s.jpg` |
| ref_takalevy | `video-frames/perq/internals/kylki-auki-kiintolevy-QJY9k6KB66M-02m45s.jpg` (panel at the left) |
| ref_liittimet | `video-frames/perq/internals/taustalevy-QJY9k6KB66M-07m25s.jpg` (compare with the rear panel taken off) |
| ref_nappaimisto | `muut-lahteet-2026-12-22/perq/kotelo-edesta-3rcc-mainos-01.jpg` (keyboard) |
| ref_taulu | `muut-lahteet-2026-12-22/perq/kotelo-edesta-3rcc-mainos-01.jpg` (tablet, top right) |

## Inside

The version that opens: `perq.open.glb`, the cabinet only. Short names of the pictures used here:
FARA = `pc/pilvi-refs-v2/perq/inside-01-frame-no-case-maydell.jpg`, a sister model (page "PERQ 1", ICL-made, cream frame); FARD-1, -3, -4 = `inside-disk-01`, `-03`, `-04-…-maydell.jpg`, the disk of that sister.
SCAN = `inside-board-{cpu,mem,iob}-{top,bot}-bitsavers.jpg`, flat scans of Three Rivers boards; MEMP = `inside-board-mem-photo-maydell.jpg` (sister).
VR = `video-frames/perq/internals/takaa-tuulettimet-kortit-…-02m35s`, VP = `taustalevy-…-07m25s`, VQ = `korttikehikko-takaa-…-06m25s`, VS = `kylki-auki-kiintolevy-…-02m45s`: a Three Rivers machine in one video.
PQL = "Canon Laser Printer Notes" in the documents of the PERQemu project (github.com/skeezicsb/PERQemu, PERQemu/Docs/LaserCanon.txt), read 26 December 2026.
AD2 = `muu-3rcc-varikuva-sisus-runko.jpg`, Three Rivers' own colour picture of the open frame. LSSM = `sisus-korttikehikko-kortti-jatkokortilla-lssm-01.jpg`, `sisus-korttikehikko-lssm-02.jpg`, a Three Rivers machine.
SA = Shugart, SA4000 OEM manual 39005-1 (April 1979), bitsavers.

| Item | What is modelled | Photo or document | Kind |
|---|---|---|---|
| Boards, outline | 304.8 x 393 mm, edges with their notches, 2 x 50 gold fingers a side towards the backplane, 13 or 25 a side in front | SCAN, scale from the 2.54 mm finger pitch | MEASURED |
| CPU board PRQ-PCB-CPU-D | 246 chips and 10 empty places, 8 resistor networks, about 130 capacitors, change wires, two stiffeners | SCAN | places MEASURED on the pins (about 1 mm), types read where legible; heights package sizes |
| Memory board PRQ-PCB-MEG-B-1 | 195 chips and 81 empty places: 4 filled rows of 17 TMS4164 and 4 empty rows, address chips, crystal can, change wires | SCAN; MEMP for the look from an angle | as above |
| I/O board | 155 chips and 49 empty places: Z80, its SIO, CTC, uPD765, TMS9914, two TMS2532 in 28-pin sockets, four 9403, two oscillators, resistor headers, regulator, electrolytic | SCAN | as above; small upright resistors and discs of the analogue corner are only partly there |
| Type lines of small chips | those that could not be read carry the type of the same chip elsewhere on the board | SCAN | ESTIMATE |
| Unit numbers beside the chips | left out except on empty memory places, where they are outlines only | SCAN | left out |
| Tracks | drawn pattern in the real colours, not the real tracks | SCAN | ESTIMATE |
| Solder sides | pins from the same table, white outlines on CPU and memory, none on I/O | SCAN | MEASURED; prints partly |
| Ejectors | lower corner white (CPU), green (memory), red (I/O), upper corner black | SCAN, LSSM | colour SEEN, shape SCALED |
| Board places | five slots 27.4 mm apart; CPU option, CPU, memory, I/O, I/O option from the disk side. The two option slots are empty | order VP, LSSM; pitch from a camera solved on VR (rest 3.5 px), checked on the ejectors in FARA (within 5 mm) | SCALED |
| Backplane | the closed model's board; ten sockets, two rows of 50 wire pins behind each, bus lines, stud pairs marked +5, slot names | VR, VP, VQ | SCALED; wire wraps left out |
| Card cage | galvanised divider, side sheet, floor with guides, label strip in colours, shelf with its orange label | LSSM; FARA for the outline | SCALED, about 5 mm; upper guides ESTIMATE |
| Power supply | black perforated box under the cage | LSSM (box, lid), FARA (front face) | outline SCALED; its inside is not shown by any picture and is not modelled: PENDING 307 |
| Disk, body | Shugart SA4000 series, 556 x 422.4 x 133.4 mm, shock mounts | SA, page of dimensions | MEASURED |
| Disk, logic side | belt cover, motor, actuator board with eight power transistors, heat sink, damper, box with caution label, start capacitor, three logic boards | FARD-3 squared up on the pan; VS for the Three Rivers machine (plain damper) | SCALED; heights ESTIMATE |
| Disk, type on its plate | "4008" is the type in the sister model; the Three Rivers plate is not legible | FARD-3 | ESTIMATE |
| Damper | plain, as in VS; AD2 shows a yellow label ring on it | VS, AD2 | two Three Rivers machines differ |
| Disk, platter side | smoked cover, hub clamp, arm, motor cap, caution label | FARD-1 (sister); how dark the cover is: FARA, AD2 | SCALED by eye |
| Under the smoked cover | one platter and the arm as they show through it | FARD-1 | SCALED by eye, number of platters ESTIMATE |
| Floppy drive | the closed model's front on a galvanised chassis with motor pulley | FARA, AD2 | sides SCALED; rear half ESTIMATE: PENDING 306 |
| Frame, added | crossbar switch, interlock knob (held in while the front panel is on), channel under the bar, floor rail, mid plate, perforated floor, side labels | FARA, AD2, LSSM, VR | SCALED; two bars under the floppy drive ESTIMATE |
| Frame, colour | posts, bars, fan plate, relay box and small plates taupe #8a7e71, perforated floor a little darker, only the plinth in the brown of the panels #675143 | LSSM, both pictures; VS and VR agree under warm light, AD2 in print | by eye against the white label on the post in LSSM: ESTIMATE of the exact shade; closed model changed with it |
| Frame, front upper bar | the closed model has one above the drive, hidden by the top cover; the open one leaves it out | FARA, AD2 show none | corrected |
| Danger box | taupe box with two relays, two white connectors and its print | VP, VQ | SCALED; words read in VP |
| Mains filter box behind the inlet | shorter than in the closed model, which had it reach into the disk | FARD-1 shows the disk pan there | corrected; depth ESTIMATE |
| Ribbon cables | I/O board JA and JB round the side sheet to latched headers, second pair to disk and floppy; the first pair with every fifth wire red and a slanted fold | FARA (course); LSSM (red wires and fold, there on the upper one of the pair) | ends SEEN, course ESTIMATE; lower cable taken to be the same: ESTIMATE |
| Wire bundles | red, black and brown bundle with white ties in front of the left rear post, down to the floor; black and white one behind the post; one along the rail of the upper bay; disk and floppy leads with their colours | VS, AD2 (both bundles, ties), VR (the one behind the post), VP (red wires under the backplane), FARD-3 | places SEEN; number of wires and where they end ESTIMATE; the one behind the post lies closer to it than in AD2, inside the closed rear panel |

Left out: serial numbers and hand-written board numbers, the stickers of later owners, the wire wraps on the backplane, the wiring of the option slots, which
are empty, and the wires between supply, backplane and fans except those named above. How far and where each part travels when the machine opens is chosen for the view.
