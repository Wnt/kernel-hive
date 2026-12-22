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
| 8-inch floppy drive | black front: ribbed door whose ledge stands 15 mm proud and laps over the edge of the opening, open slot, dull grey latch, lower plate with a plain bar proud of it | V-front (tones: plate 41,50,57, latch 60,67,73), V-off, V-disk, CCH3 | SCALED; depths of ledge and bar from CCH3, ±4 mm |
| Black strip, front | OFF, toggle, ON in a light Clarendon, Three Rivers mark, two screws | V-front, V-badge | SCALED; typeface Superclarendon is a stand-in |
| PERQ word and stripes, front | word 91 mm, stripes 276 mm, 3.0 / 3.8 / 5.0 / 8.7 mm high | V-front; outlines traced from B80 | SCALED |
| Three Rivers mark, front | 63 x 22 mm | V-front; traced from B80 | SCALED |
| Grilles, front | four of 14 slots 5 x 31 mm, pitch 7.85, in two shallow sunk panels 266 x 50 mm | V-front, V-badge | SCALED |
| Asset tag of a university, front | left out: not part of the machine | V-front | - |
| Top cover | one folded sheet: top, both upper sides and the walls of the side grooves below them; two screws a side in the groove, two screw heads near the front edge | V-side (the lower sheets are off there), V-off, V-disk, CCH3, AD | SCALED |
| Lower side sheets | separate, top edge turned in 18 mm, which closes the groove from below | V-side, V-front, AD | SCALED |
| Frame | brown posts, cross bars at the height of the strip, plinth set back 14 mm | V-off, V-all, V-front | SCALED |
| Feet | four screw feet, bright steel: slender stem on a small disc, 21 mm wide | AD, HW, V-front | SCALED, ±4 mm |
| Rear panel, one moulding | as the front; two round fan openings 112 mm, cable opening 139 x 110 mm, mains opening 79 x 51 mm | V-side, straightened as a plane: 136 x 111, 78 x 52 | SCALED, ±5 mm; the cable opening is 6 mm further left (from behind) than the frame gives, so that the plug of J1 clears its edge |
| Black strip, rear | light print in three groups; the middle one has two lines, 106 mm wide | V-side and V-fans, enlarged | "No user serviceable parts inside. Refer servicing to qualified personnel." fits the widths of the blurred words: ESTIMATE. The word before it and the outer groups cannot be read and are only hinted by bars: PENDING 221 |
| Fans | two of the 120 mm class behind a brown plate, square wire guards with four rings and four screws, light motor hub 51 mm, bright flashes swept nearly along its rim out to 64 mm; no crossbar in front of them | V-fans, scaled by the 105 mm between the screws | SCALED; depth ESTIMATE |
| Safety switch under the fans | slot, metal strip, knob and paper tag "PULL TO CHEAT"; seen only when the rear panel is off | V-fans | SCALED |
| Backplane | green board with printed names: J1 I/O OPTION, J2 TABLET, J3 KEYBOARD, J4 RS-232, J5 DISPLAY, J6, GPIB, J13, Three Rivers mark on its side; upper screws of J2 to J5 level, those of J1 3 mm higher | V-back | SCALED |
| J1 / J5 | 37-pin D, upright | V-back: flange 69 mm to scale | SCALED + MEASURED (connector standard) |
| J2, J3, J4 | 9-, 15- and 25-pin D, female, upright | V-back: flanges 31, 40, 55 mm to scale | SCALED + MEASURED |
| J6 | BNC | V-back | SCALED |
| GPIB | 24-way ribbon type of IEEE 488, lying, dark shell | V-back | SCALED + MEASURED; its contacts ESTIMATE |
| Mains plate | light plate, "made in usa", breaker button, orange lamp, IEC inlet between two screws | V-back | SCALED; the row at its foot is half hidden and soft: only "120 VAC" is drawn. The serial number is left out |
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
| Colours | brown #635147, light #d9d0bd, tablet #cfc7b8, keys #4b5252 | brown beside the ivory stripe in V-front, compared with the finished render from the same camera (linear ratio .25 .16 .12 there); light: V-front; others AD, HW | SCALED, keys and tablet by eye |

## Picture tube

| Item | Value | Source | Status |
|---|---|---|---|
| Glass, visible outline | 227 x 292 mm, corners 6 mm, lower edge 144.5 mm below the middle of the hood | camera fits to AD (large and small picture) and SW with the 210 x 275 mm picture as scale: width 225 to 235, lower edge 138 to 155 below | SCALED, ±5 mm. An earlier version of this row gave 238 x 306 with 24 mm corners: wrong |
| Lit picture | 210 x 275 mm; dark margin 8.5 mm at the sides, about 13 below, 4 above | ICL6 ("raster 275 x 210 mm"); margins AD (small upright picture), SW, ICLD | MEASURED; margins SCALED |
| Curve | sphere, radius 580 mm, that of a 15-inch tube of the time | lit edges in V-mon, SW and B80 bow as in the views `ref_naytto` and `ref_viisto` | SCALED by comparison |
| Depth of the glass in the hood | middle 45 mm behind the hood's front | the same camera fits: 37 to 41, ±6 | SCALED, ±8 mm |
| Tilt | leans back with the hood, 8 degrees | SW | SCALED |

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
