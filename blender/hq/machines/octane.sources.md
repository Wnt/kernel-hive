# Silicon Graphics Octane: sources

The machine is the ORIGINAL Octane of 1997 (IP30): teal case, plated cube, "SiliconGraphics" and the wide OCTANE lettering, one graphics board.
Not the later one with the lower-case "sgi" print. Photos are for local comparison only; nothing of them is in the repo.

Short names: `ref/muut/octane/` = M; `tyo/octane/ref/` = T; both outside the repo.
FRONT = M/irixnet-octane-front-1802.jpg, SIDE = M/irixnet-octane-side-1802.jpg, DOOR = M/irixnet-octane-door-1802.jpg, BACK = M/irixnet-octane-back-1802.jpg
(later "sgi" print, same mouldings; lens data in the files); FS90 / FS93 = T/inside/FS0310090.jpg / FS0310093.jpg and VF / VR / VL = M/vcnet-SGI_Octane_front / rear / rear-label.jpg (original model).
m-N, k1 = T/fuel-set/ (an Octane2, same mouldings, blue). CF, CO, CD = SGI_Octane_Front, SgiOctane, SgiOctaneOpenDoor in M/sgi-ohje/_commons/ (Wikimedia Commons, original front; authors and licences in source.txt there).
RECESS, SLOTS, PLATE, PORTS, STRAIGHT, FOOT = video frames in massa/ref/video-frames/octane/ (etuluukku-auki, katto-ja-ylaraot, takakilpi, the four port close-ups, takaa-suoraan, kuutiologo-ja-jalusta; links in LAHTEET.md there; reference only).
OG = Octane Workstation Owner's Guide 007-3435 (figures and chapter 7).

"SCALED (camera)" = the photo's camera was solved from its lens data, SGI's outside size and connectors of standard size, then the point was read in mm. Spread between photos 1-3 mm.

**For the sister machines: the monitor is `mon_20d11`, the granite Silicon Graphics 20-inch colour monitor (Sony GDM-20D11), about 470 x 470 x 500 mm.**

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Case | 279 x 412.8 x 336.6 mm (W x H x D) | SGI physical specifications (T/docs/hwc_phys.html) | MEASURED |
| Width | the solved cameras alone give 282-289 mm; SGI's 279.4 is used | FRONT, SIDE, BACK | note |
| Roof, front and side curves | roof arched both ways; the front's belly is deepest near the light bar and the top leans back; side joint, seam at x -91 (top) to -20 (bottom) | cameras of m-8, m-9, m-10, SIDE, FRONT and FS90 solved from the case's corners, joints and slots; CF agrees | SCALED (camera), depth +-4 mm: no photo is straight from the side |
| Left strip | about 5 mm lower than the door at the front, level from 95 mm before the rear; rear rim set 6 mm forward left of x -73 | FS90, BACK, FS93 | SCALED (camera) |
| Side slots | four a side, y -246/-185, -165/-127, -104/-78, -53/-40, with slanting rib faces, rolled roof edge, brown mesh behind | SIDE, SLOTS | SCALED (camera); depth of the roll and of the mesh ESTIMATE |
| Same slots on the left side | mirrored; the photos show them only at an angle | FS90, FRONT, OG fig. 1-3 | SCALED |
| Light bar | clear bar over the full width, shut: dark edge with thin bright lines at height 236; 19 mm deep at the left, running out to 5 mm at the right, bare when the door is open | FS90, CF, CO; depth from DOOR, CD, RECESS | height SCALED +-3 mm, depth SCALED, thickness ESTIMATE |
| OCTANE lettering | 85 mm long, O 18.7 x 11.9 mm, small capitals 6.1 mm, traced letter by letter | VF, FS90; CF agrees | SCALED |
| Cube and "SiliconGraphics" | cube radius 9.7 mm at x 0.6, standing on the surface, pale metal a little warmer than the grey name; name 52.4 mm long | FS90, VF; size and tint CF, CO, CD | SCALED, tint ESTIMATE between photos |
| Behind the door | closed recess, two blank drive panels (97.6 mm wide, openings 36.5 mm high) in a raised frame, 6 rows of 14 holes 5.1 x 5.0 mm with a slanting lip under each, power button in the case's teal, black reset hole, zinc end of the lockbar | RECESS (straight on; scale from the 7.34 mm pitch), DOOR, CD, m-2, m-12 | SCALED +-1 mm; black flange behind the panels ESTIMATE |
| Door arm | solid grey plate 115 mm high, two prongs round the 41 mm wide switch plate, a pin below | RECESS, DOOR, m-2, m-12, CD | SCALED; its place with the door shut (folded into the recess) ESTIMATE |
| Signs beside power and reset | bar in a broken ring; arrow ring | m-12, CD, RECESS | SCALED |
| Base | dark tray with a closed finger scoop at the seam | FS90, FRONT, SIDE, m-8, CF | SCALED; underside and feet ESTIMATE. The teal tabs over the base in CF are taken as a badly seated bezel: no other photo shows them |
| Rear frame, louvres, boss | one casting up to both corners, four louvres shortening downwards, boss in the second, fan opening 87 mm | FS93, BACK, m-13 | SCALED (camera) |
| Type plate | 133 x 28.6 mm, silver foil with dark teal print (it turns dark with light print only against a flash, as in VL); address of the US-made machine from VL, the test sentence from PLATE; "CMNB015ANF" without its last digits, which differ between machines | VL, PLATE, BACK, STRAIGHT | SCALED, text READ |
| CPU label | three fields, bar code sticker left out | BACK | SCALED |
| System module | order, places and signs of all ports; Ethernet notch to the left, network sign beside it | FS93, BACK, m-16, PORTS; order also OG p. 28 (named drawing) | SCALED (camera); connector sizes standard |
| XIO module | original layout: one graphics board (13W3, stereo DE-9), two blanks | FS93, VR | SCALED (camera) |
| PCI blank, power supply, fan guard, black rod handle | supply 131 x 120 mm, 38 mm proud; blank plate, so the 413 mm depth that SGI gives with a PCI module does not apply | FS93, BACK; depth from SGI (375 against 337 mm) | SCALED / MEASURED |
| Mains inlet | under the supply, earth pin down | OG fig. 1-2 | SCALED, pin side ESTIMATE |
| Latches | four blue-black heads with captive screws, screws driven home | FS93, m-14, m-15 | SCALED; thickness ESTIMATE |
| Chassis under the cover | plain sheet box, so that the case is not empty from outside | OG chapter 7, T/inside | ESTIMATE; the openable machine has its own case, see Insides |
| Keyboard | RT6856T, SGI 062-0002-001, granite; 101 keys, panel with three lamps | T/fuel-set/k1-k4, ss-key-granite | SCALED on the 19.05 mm key pitch; side profile ESTIMATE |
| Mouse | oval, three buttons with a soft hollow in each, blunt front, button line bowed towards the lead, 66 x 114 mm | VF, T/fuel-set/ss-key-granite, Commons "Octane and SGI CRT monitor" (three Octane sets) | SCALED; height 34 mm ESTIMATE. The speckled mouse with round dimples in the video frames (part 063-0001-001, family S100) is another model |
| Monitor lead | granite 13W3 lead with ferrite; route on the desk | VR, OG fig. 1-3 | SCALED; route ESTIMATE |
| Colours | teal #195968, inside the recess #17505c, power button #1b5356, base #424b52 | FS90, FRONT, SIDE, BACK, CF, CO; the middle of the front is 0,90,112 in FRONT and 0,103,119 in VF | ESTIMATE between flash and daylight photos |

## Reference views

The photos have other surroundings; cables, keyboard and mouse are hidden in these views. The front ones use solved cameras.

| view | photo path |
|---|---|
| ref_front | ref/muut/octane/irixnet-octane-front-1802.jpg |
| ref_fs | tyo/octane/ref/inside/FS0310090.jpg |
| ref_m8, ref_m9, ref_m10 | tyo/octane/ref/fuel-set/m-8.jpg, m-9.jpg, m-10.jpg |
| ref_side | ref/muut/octane/irixnet-octane-side-1802.jpg |
| ref_door (take it with `auki`) | ref/muut/octane/irixnet-octane-door-1802.jpg |
| ref_back | ref/muut/octane/irixnet-octane-back-1802.jpg |
| ref_rear | tyo/octane/ref/inside/FS0310093.jpg |

## Lamps and parts that open

Written in `octane_live.py`, for docs/lab/HQ-LIVE-PARTS.md. OG = Octane Workstation Owner's Guide 007-3435-003, chapter 8 and p. 235. VID = three videos of running Octanes (aqPFJK_GrfQ, loNFyZXqcnQ, XU3ROw3UwzI); LOCK = a video of the same keyboard in use (1hq6STbSPg8).

| Item | What it does | Source | Certainty |
|---|---|---|---|
| lamp_power | the light bar. White: the machine runs and its power-on tests passed. Solid red: a fault of an XIO module, the graphics, the system disk or a part; blinking red: memory; red, then white blinking: the flash PROM is being recovered | OG | READ |
| colours | warm white `#ffdca6`, red `#ff2447` | VID (the white is orange in dark rooms, OG calls it white) | SCALED between photos |
| which part glows | only the stretch before the light module: brightest 84 mm from the bar's left end, thinning out about 60 mm to each side; with the door open also a spot on the clear top | VID | SCALED +-5 mm; the outline of the glow ESTIMATE |
| lamp_num, lamp_caps, lamp_scroll | the three windows on the keyboard's name panel, from the left | the print beside them | READ |
| their colour | yellow-green `#d9f23a` | LOCK (Num Lock lit) | SCALED; the others the same, ESTIMATE |
| door_front | turns 72 degrees to the right and moves out 20 mm | DOOR: its near edge and outline solved with the photo's camera | angle SCALED +-5 degrees; the real one stands about 70 mm farther back, but its way there is not known: ESTIMATE |
| door_arm | the grey arm turns 155 degrees; in the hall it follows as a second step, on the real one together with the door | DOOR, RECESS; folded place ESTIMATE as above | SCALED |
| bezel_corner | the closed, rounded upper right corner behind the door; one surface with the band over the bays, the brow and the jamb, edge radius 4 mm | DOOR, RECESS | SCALED, 4.6 mm step ESTIMATE |

## Parts that come off

Every row is a panel in `octane.py` (`sets` holds its objects before they are joined). Order as in OG chapter 7. Photos of the inside: tyo/octane/ref/inside/.

| Panel | How it comes off | Objects |
|---|---|---|
| panel_door | swings to the right (92 degrees in this older movement), then goes with the bezel | door, door_step, d_octane |
| panel_arm | swings with the door; stays on the bezel | door_arm, door_arm_pin |
| panel_supply | two thumbscrews, straight back | psu_face, psu_top, psu_side, psu_lip, psu_guard, psu_eye, handle, thumbscrew, thumb_tab, fan_hub, fan_blade, fan_ring, inlet, blade, screw, fill_supply, fill_fan |
| panel_pci | two screws, straight back | pci_plate, pci_dimple, screw, fill_pci |
| panel_system | two latches, straight back | system_plate, handle, latch, latch_neck, latch_screw, latch_rod; jacks and connectors (rca..., optical, scsi_..., rj45..., par_..., ps2_..., serial_...), screw, signs (d_...), fill_scsi |
| panel_xio | two latches on one rod, straight back | xio_plate_a (graphics board), xio_blank (two), xio_fold, xio_rod, xio_strap, latch, latch_neck, latch_screw, dish, dish_hole, jack, dshell, dface, pinhole, screw, fill_xio, signs (d_...) |
| panel_blanks | drive panels, after the bezel | blank_upper, blank_lower, blank_upper_flange, blank_lower_flange |
| panel_bezel | two release buttons, tips forward and lifts | every bezel_... object, power_button, reset_button, release_button, cube, d_sgw, light_bar, light_bar_line, light_bar_body, fill_vent |
| panel_cover | lifts straight up when the bezel is off | cover (top and both sides are one moulding) |
| stays | - | lockbar, base, base_floor, base_foot, frame, frame_beam, frame_screw, frame_label, grille, grille_slat, grille_boss, grille_rivet, cpu_label, fan_guard, fan_hub, fan_blade, fill_fan, rivet, chassis_side, chassis_mesh, chassis_top, chassis_front, chassis_floor |

The moves of the panels are only far enough to show the pieces; the opening itself is not designed here. The leads are named `fill_...`: they are pulled out first, so an opened machine has none.

## Insides

Code: `octane_inside.py` (parts, steps), `octane_layout.py`, `octane_boards.py`, `octane_units.py`, artwork `octane_board_art.py`, `octane_inside_art.py`.
Order of the steps: OG chapter 7 and two teardown films. X = photos of the bare boards at archive.irixnet.org; FILM = frames in massa/ref/video-frames/octane/
(etupelti, levypaikat, virtalahde-..., emolevy, grafiikkakortti, xio-liitin). All for local comparison only.

| Item | From | Kind |
| --- | --- | --- |
| Main board (IP30): outline, chips, sockets, solder points | X, flattened; scale from 28 mm chips | MEASURED on the photo, 1 mm; heights ESTIMATE |
| Where the main board lies in its module | its Ethernet jack under the opening of the closed machine's plate | SCALED |
| Rods and black bar of the module | FILM (emolevy) | SCALED; thickness ESTIMATE |
| Latches of the module | FILM shows a rod with the two heads beside the plate; how it passes the frame is not seen | stub between plate and head ESTIMATE |
| Processor module, sinks, memory | X, FILM | SCALED |
| Graphics board (SE), carrier with four slots | X, FILM; place from the closed machine's connectors | SCALED |
| Front sheet: outline, holes, rivets, screws, pressed marks, speaker, lamp holder, test plug | FILM, straight frame of the bare front | SCALED, 2 mm; depths ESTIMATE |
| Label on it | FILM; part number READ, the small table left as lines | SCALED |
| Drive bay: rails, springs, backplane with its fields of holes | FILM, straight frame into the empty bay | SCALED, 2 mm; depth ESTIMATE |
| Frontplane | its sockets stand where the modules' connectors come; its face towards the rear from X at an angle | outline ESTIMATE, 5 mm; small parts ESTIMATE |
| Power supply: face with plugs, openings, holes | FILM, two straight frames | SCALED, 2 mm |
| Power supply: honeycomb on the sides, warning label | FILM; the side towards the main board is not seen and is mirrored | SCALED / ESTIMATE |
| Strip with the mains inlet under the supply | FILM (takaa-suoraan) shows it belongs to the supply; cut from the closed machine's frame | SCALED |
| Fan behind the bay | size from the opening of the rear frame | SCALED; hood ESTIMATE |
| Steel case: dividers, floors, shelves | openings of the closed machine, X | SCALED at the openings; inside ESTIMATE |

Serial numbers on labels are left out.
