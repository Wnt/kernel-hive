# Silicon Graphics O2: sources

One machine: an early O2 of the R5000 class with two drive bays and the AV module, with the cube mark and "SiliconGraphics" on
its front and the "O2" badge on its base. Later machines have an "sgi" base or "silicon graphics O2" lettering and are not mixed in.
The photos are for local comparison only and are not in the repo. Paths are relative to the modelling folder `pc/`:
`irixnet-*` = `tyo/o2/ref/irixnet-{front,back,side,av}.jpg` (one machine, sgistuff/irixnet), `popcorn-NN` = `ref/muut/o2/popcorn-o2-NN.jpg`
(a second machine of the same type, with keyboard, mouse and 1600SW), `vc-*` = `tyo/o2/ref/vc-*.jpg`.

## How the outline was measured

Seven cameras were solved together: irixnet front, back, side; popcorn 02, 04; and the two straight side views `side` =
`tyo/o2/ref/SGI-O2-side.jpg` and `7210` = `tyo/o2/ref/SGI-O2-IMG-7210.jpg`, with points seen in two or more photos and with the outline
of skin and base in all of them (`tyo/o2/tmp/k8.py`). Scale comes only from connector standards: 24.99 mm between the jack posts of the
serial and monitor ports. The skin's outline misses by 0.3 mm (`side`) and 0.35 mm (`7210`) on average, and by 1.2, 1.9 and 2.5 pixels in
irixnet front, back and side (about 5 pixels to the millimetre); the base by 1.1 to 5.7 pixels. The front is bowed: furthest forward at
mid-height, 5 mm further back at the foot of the skin. Skin width at the heights 55, 100, 150 and 210 mm: 205, 203, 199 and 191 mm.
Check that was not in the fit: laid over `tyo/o2/ref/SGI-O2-Front.jpg` from 0.87 m, front marks, buttons, slots and the whole outline of the
base fall on the photo's.

### Height, width and depth left free

Figures from 229 to 320 mm for the height and up to 295 mm for the depth are in circulation, so all three were solved with nothing but the
jack posts for a scale (`tyo/o2/tmp/k9.py`, `profiili.py`, `kuvittain.py`). Skin: H above the desk with feet; whole: with the base and its tray.

| Photo | Skin H x W x D, mm | Whole W x D, mm | Error |
| --- | --- | --- | --- |
| irixnet-back | 304.5 x 204.4 x 270.3 | 231.4 x 280.4 | 0.5 % |
| irixnet-side | 302.4 x 203.1 x 268.1 | 229.9 x 278.2 | 0.6 % |
| popcorn-04 | 302.3 x 207.7 x 276.3 | 235.1 x 286.7 | 2 to 3 % |
| `side` | 300.5 x (203) x 268.4 | - x 278.5 | 0.7 %; width 9 % |
| `7210` | 307.9 x - x 270.3 | - x 280.5 | 0.5 %; width not seen |
| irixnet-front, popcorn-02 | no connector in view: only proportions | - | 2 to 4 % |
| all together | **305 x 204 x 269.5** | **231 x 279** | 1 % (3 mm) |

SGI's data sheet (305 x 229 x 267: whole height, whole width, depth of the skin) holds. A height of 320 mm would make the posts 26.0 mm
apart and fits the outlines three times worse; a depth of 295 mm lies far outside the error. The model: 305.5 high, 228.6 wide, 281 deep with the tray.

| Item | What is modelled | Source | Kind |
| --- | --- | --- | --- |
| Size | 229 W x 305 H x 267 D mm | SGI O2 data sheet, last page: 9" W x 12" H x 10.5" D (`ref/docs/sgi-o2-datasheet.pdf`); confirmed by the table above. The table in 007-3275-003 names 9" and 5" the wrong way round | MEASURED |
| Depth with the tray | the base's rear edge bows out 13 mm over its width, the corners drawn in: 281 mm in all | `video-frames/o2/case/pohja-suoraan-6cpXuPiudE4-00m22s`, `pohja-lahelta-6cpXuPiudE4-14m25s` with popcorn-04, irixnet-back, -side, solved together; miss 1.1 to 1.8 mm (3 to 5 mm with the straighter edge before) | SCALED |
| Skin | bowed front, sides and rear, crowned top, by formulas | seven solved cameras, among them the straight side views `side` and `7210`; `shape.py` | SCALED |
| Base | steps out in front of the skin, flares to the desk, large rounded lower edge | `side`, `7210`, irixnet-back, `SGI-O2-back.jpg` | SCALED |
| Crease on the front | narrow bevel, 2 to 7 mm wide, from z 238 down to z 60, left of the middle | place and width: `SGI-O2-Front.jpg`, `SGI-O2-IMG-7208.jpg`; also in popcorn-02, `O2-large.jpg` | SCALED |
| Depth of the crease | 0.5 mm | no photo shows it | ESTIMATE |
| Joint of skin and base | low on the AV side, rising across the front to the other side | irixnet-front, -side, popcorn-02, -04 | SCALED |
| Joint on the right side | bows up from 72.5 mm at the front to 91.7 mm and falls to 90.5 mm; a step of about 1 mm at the rear corner | `video-frames/o2/case/silea-kylki-suoraan-Fj4Jqc4J_8U-03m55s`, camera solved; `edesta-vinosti-SKjjxBQ5DnI-03m40s` agrees | SCALED |
| Radius of the upright front corners | 18 mm at the foot to 9 mm at the top | irixnet-front, popcorn-02, by the light on them | ESTIMATE |
| Lid | dark top plate, pale bead along both sides, wavy front edge | irixnet-front, -back | SCALED |
| CD door | outline with round lower corners, joint as a shallow groove, oval eject button, pinhole, finger dip under the lid's edge | irixnet-front, `SGI-O2-Front.jpg`, 7208 | SCALED |
| Cube mark | round tubes with round corners and ends, inner bars lower, 15.8 x 16.5 mm | irixnet-front; Commons "Coolest ... logo ... ever.jpg" (blakespot, CC BY 2.0) | SCALED |
| "SiliconGraphics", "O2" | letter shapes traced as polygons, `marks.py` | irixnet-front laid flat | SCALED |
| Power button, lamp, reset hole, volume rocker | buttons on the joint, pressed signs; the power button is 1.35 times as wide as high; the skin's edge rises in two waves over lamp and reset, both in dimples; the lamp is off, so dark | `SGI-O2-Front.jpg`, 7208, irixnet-front | SCALED |
| Which dimple is lamp and which is reset | lamp next to the button, reset at the far left | 007-3275-003, figure of the front controls | MEASURED |
| Front slots | four, tapering, 3.6 mm high at the wide end | irixnet-front | SCALED |
| Slots on the left side | three | `side`, `7210`, irixnet-side | SCALED |
| Slots on the right side | five, close together | front half unrolled from `tyo/o2/ref/O2-large.jpg`; a sixth is not to be seen there | SCALED |
| Slots on the right side | five, curved, 170 to 173 mm long, 3.4 mm high | the same two frames | SCALED; the ribs seen behind them are left out |
| AV panel on the side | 2 S-video at the bottom of a common hollow, 6 RCA in round holes, 2 mini jacks; pitch 14.1 x 13 mm; round lip hanging over the base; signs and the words IN and OUT pressed in the body colour | `7210` (places of the signs), irixnet-side, -av, vc-side-ports | SCALED |
| System module plate | 81.4 x 230 mm with its step, recessed port field, screws, lever | irixnet-back, popcorn-10 | SCALED |
| SCSI, parallel, monitor, Ethernet, serial 2 and 1, keyboard, mouse | places from the photo, shells after the connector standards | irixnet-back, popcorn-10, 007-3275-003 | SCALED |
| Flat panel adapter | plate with "Flat Panel Monitor", its sign and the 36-way socket, in the option slot | popcorn-10, vc-rear-ports, 007-3921-001. The irixnet machine has a blank cover there | SCALED |
| PCI slot | recess with toothed zinc cover, light sloping foot | irixnet-back, popcorn-10 | SCALED |
| Power supply insert | blue, eleven openings, slats a third of the pitch, their edges 2 to 6 mm outside the band above, latch tab; "100-240V~ 2.5A-1.0A 50/60 Hz 245W" | `SGI-O2-back.jpg`, irixnet-back, `side`, `7210` | SCALED |
| Mains inlet | on its side: live and neutral above each other, earth towards the louvres, cut corners there; blue hollow with sloping floor and cheeks | `SGI-O2-back.jpg`; the hollow also in irixnet-back | SCALED |
| Depth of the inlet's hollow | 5 mm | by eye | ESTIMATE |
| Drive sled, second bay cover, AV module plate | levers, tracks, camera port, stereo out | irixnet-back, vc-rear-ports | SCALED |
| Lock plate, bar code label | oval plate with slot; label without its number | irixnet-back | SCALED |
| Depth of the side sockets | RCA mouths about level with the plate, S-video 5 mm below it | irixnet-side, vc-side-ports, by eye | ESTIMATE |
| Depth of the levers | 12 mm | popcorn-04, by eye | ESTIMATE |
| Underside | lower plate, four square pads of 27.6 mm, two sunk screws on the centre line, four catches and four slits by the AV side, open rear corners with a tongue between, joint lines | `video-frames/o2/case/pohja-suoraan-6cpXuPiudE4-00m22s`, `pohja-lahelta-6cpXuPiudE4-14m25s`, laid flat with a solved camera | SCALED; places towards the rear edge may be a few mm off |
| Depth of the steps, wells and openings below | 1.5, 1.3 and 2.5 mm; the openings are closed at the top with black, in the real one the modules show | by eye | ESTIMATE |
| Labels below | drawn from what can be read. Left out: the number beside the inspection mark, the patent number and the last line of the white label, the lines under the CSA mark, the text in the test mark's box, the small code at the lower right | the same | SCALED |
| Type on those labels | Nimbus Sans, and Noto Sans JP for the Chinese lines | by eye | ESTIMATE |
| Wall thickness | 2.5 mm | edge of the skin in popcorn-06 | ESTIMATE |
| Keyboard | granite NMB RT6856T (SGI 062-0002-001), US layout, early pale plate | layout and case: `ref/ebay-2026-12-22/sgi-oheislaitteet/267809056161/02.webp`; early plate: popcorn-01, `tyo/o2/ref/dt-rt6856t.jpg` | SCALED |
| Keyboard height and slope | 37 mm at the rear | popcorn-01, by eye | ESTIMATE |
| Mouse | granite three-button mouse, SGI 063-0009-001, from the shared `sgi_input.py` | popcorn-01, `ref/ebay-2026-12-22/sgi-oheislaitteet/237115061070/01.webp` | SCALED |
| O2Cam | left out: SGI's guide says "Not all models" | 007-3275-003, figure 1-5 | - |
| Colours | skin, base, lid, granite. The blue follows the photos on a white backdrop (medians `7210` 31,43,65; `side` 35,55,85; `SGI-O2-back.jpg` 34,53,80; `SGI-O2-with-monitor.jpg` 47,66,89: red 0.41 to 0.53 and green 0.65 to 0.74 of blue); ours renders 41,73,103 on the lit front. Base and lid a dark blue-grey | those four; irixnet-front | SCALED Skin `#284259` and lid `#1c222d` since 26 December 2026: ours was a shade lighter than these photos. |
| Leads | power, keyboard, mouse, monitor; their course is ours | - | ESTIMATE |

The rear measurements that the group opening the machine sent (module 81.5 x 233 mm, bays 34, 36 and 31 mm, supply insert 120 x 92 mm) were
checked against our cameras: module 81.4 x 230, bays 31, 33 and 32, insert 112 x 96. The model follows our own.

`video-frames/` = `~/kernel-hive-3d/massa/ref/video-frames/`, single pictures from videos (the video's id and time are in the name), for local
comparison only. The size was not taken from them. `av-kylki-suoraan-Fj4Jqc4J_8U-04m55s` confirms the AV side: slots, sockets, their order and signs.

## What comes off when the machine is opened

Each is a panel of its own in the model, built of the named objects. Opening order as in the owner's guide's removal chapters.

| Panel | Objects | File |
| --- | --- | --- |
| `panel_system_module` | `module_plate`, `bracket`, `scsiplate`, `parplate`, connectors (`hdshell`, `rj`, `mdring`, `mdface` and the D-shells), flat panel adapter, `pcicover`, `pciwell`, `lever`, `screw` | `o2_rear.system_module` |
| `panel_psu` | the blue grille: insert, `louvre`, latch, mains inlet | `o2_rear.supply` |
| `panel_disk` | `disk_plate`, `lever` | `o2_rear.bays` |
| `panel_bay2` | `bay2_plate`, `lever` | `o2_rear.bays` |
| `panel_av_module` | `av_plate`, `camplate`, `ajack`; on the side `av_side`, `rcashell`, `minijack`, `svbridge` | `o2_rear.bays`, `side_sockets` |
| `panel_lid` | the black top plate `lid`, `bead` | `o2_case.lid` |
| `panel_door` | the front of the CD tray (a part of `skin`), `doorgroove`, `fingerdip`, `eject` | `o2_case.skin` |
| `panel_skin` | `skin`, `scoop`, cube mark, wordmark, signs | `o2_case.skin` |

What stays: `base`, `floorplate`, buttons, `lockplate`, and below (`under.py`) `bottomplate`, `frontplate`, `traydeck`, `pad`, `padseat`, `post`, `screw`, `screwslot`, `catch`, `catchmetal`, `slit`, `slitmetal`, `seam` and the labels `d_u_*`. Black stand-ins (`fill_*`) and the grey metal behind the louvres (`fill_psu*`) go when the inside is made.
In the real machine the lid and the skin unclip; how far the panels move in the model is ours.

## Lamps and parts that open

`live.py`. The tray moves 135 mm forward in 1.6 s.

| Item | What is modelled | Source | Kind |
| --- | --- | --- | --- |
| Power lamp | round lens in the right one of the two dimples left of the power button | 007-3275-003, figure 1-1 ("LED"); lit in `tyo/o2/ref/SGI-O2-Workstation-Desk.jpeg` and `SGI-O2-and-Toshiba-T1850-3551580653-.jpg` | MEASURED |
| Its colour | yellow-green when the machine runs (`#cdf51a`, off the same two photos); red solid: processor, solid amber: system board, blinking amber: memory | photos; 007-3275-003, figures 4-1 and 4-2 (they call it green) and "Power-On Tests" | MEASURED; the shades of red and amber ESTIMATE |
| Num, Caps, Scroll Lock lamps | behind the pale plate of the keyboard, not to be seen when dark; left of each sign | the early plate shows no window in `tyo/o2/ref/dt-rt6856t.jpg` and `SGI-1600SW-display-of-my-O2-workstation.jpg`; the places are the windows of the later "sgi" plate of the same keyboard, `ref/ebay-2026-12-22/sgi-oheislaitteet/267809056161/02.webp` | SCALED from the later plate |
| Their colour | yellow-green like the power lamp | no photo of a lit one | ESTIMATE |
| CD-ROM tray | the blue panel over the drive is no door: it is snapped on the front of the tray and rides out with it, with its eject button | `popcorn-03`, `popcorn-07`; 007-3275-003, "Replacing the CD-ROM Drive", steps 1 and 2 | MEASURED |
| Shape of the tray | cream, hollows for 12 and 8 cm discs, two round holes, wide opening for the laser, groove along the sides, blue bracket behind the panel | `popcorn-03`, `popcorn-07` | SCALED; the depth of the hollows ESTIMATE |
| How far and how fast it comes out | 135 mm, 1.6 s | length outside the lid in `popcorn-03`; the time by the class of the drive | SCALED; time ESTIMATE |
| Inside of the opening | dark sides and the front of the drive with the tray's slot, 160 mm deep | `popcorn-03` shows only darkness | ESTIMATE |

The eject button opens and closes the tray. The drive's own lamp, if it has one, is hidden by the blue panel in every photo. The monitor's lamp
belongs to `mon_1600sw`.

## Insides

Code: `inside.py` (parts, steps), `layout.py`, `boards.py`, `units.py`, artwork `board_art.py`, `inside_art.py`.
Order of the steps: owner's guide 007-3275-003, removal chapters. Films: frames of a teardown and a repair film (local comparison only);
P = popcorn photos and X = irixnet photos of loose modules.

| Item | From | Kind |
| --- | --- | --- |
| Main board: outline, edge fingers, large chips, sockets, screws | X, checked against two straight film frames of a bare board; the two agree to 1.5 mm | MEASURED on the photo, scale from the PCI socket (128 mm) |
| What lies under the processor board: gold chip with black pins, two adaptec AIC-7880P, two cream sockets, can and crystals | film frames | SCALED |
| Small parts and traces between them | same frames where legible, the rest by the look of the board | ESTIMATE |
| Rear sockets of the board | places of the closed machine's plate | SCALED |
| Processor module (R5000 class), heat sinks, plastic frame | P, X, film | SCALED |
| Six of eight memory modules | X | SCALED |
| Flat panel adapter "O2/LVD FP ADAPTER" | P and film; the machine shown has its socket in the option slot | outline SCALED; thickness and height over the board ESTIMATE |
| Card tray with riser, latch of clear plastic | X, film | SCALED |
| Disk sled, IBM disk with one 80-way connector | X, P | SCALED; label's small print left as lines |
| Audio and video module: slotted cover, tin box, black board edge | X, film. Its front end follows the skin's taper | SCALED; what the box holds is not seen |
| Power supply Sony APS-90: label, yellow warning, holes, springs, front connector | film | SCALED; number of contacts ESTIMATE |
| Fan of the supply | seen through the louvres | size SCALED, blades ESTIMATE |
| Steel case: dividers, shelf, holes, bosses, sockets on the front wall | film frames looking into the empty case, camera solved from the closed machine's openings | SCALED, about 2 mm; thickness of the sheet ESTIMATE |
| Front plane | its sockets as seen from inside the case; its front face is in no photo found | outline and front face ESTIMATE |
| CD-ROM drive, blue strip that holds it | film | SCALED; its underside ESTIMATE |

Serial numbers and MAC addresses on labels are left out. One contact remains in the motion check: the module of audio and video brushes
the lower lip of the supply's insert (1 mm) as it starts to move.

## Views at the camera of a photo

| View | Photo |
| --- | --- |
| `ref_edesta` | `tyo/o2/ref/irixnet-front.jpg` |
| `ref_takaa` | `tyo/o2/ref/irixnet-back.jpg` |
| `ref_sivu` | `tyo/o2/ref/irixnet-side.jpg` |
| `ref_pop02` | `ref/muut/o2/popcorn-o2-02.jpg` |
| `ref_pop04` | `ref/muut/o2/popcorn-o2-04.jpg` |
| `ref_side` | `tyo/o2/ref/SGI-O2-IMG-7210.jpg` (the monitor stands in the way) |
| `ref_large` | `tyo/o2/ref/O2-large.jpg` |
| `ref_frontbig` | `tyo/o2/ref/SGI-O2-Front.jpg` |
