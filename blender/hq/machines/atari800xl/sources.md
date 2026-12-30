# Atari 800XL, 1050 disk drive and Fidelity 14 inch television: sources

MEASURED: a published figure. SCALED: from photos through a numeric camera fit (computer: five photos solved together and
held by the 19.05 mm key pitch, about 2 %; drive: held by the maker's outer size, about 3 %). ESTIMATE: no source gives it.
Photo numbers are listing/picture. They were compared locally only; none is in the repository. video:NAME is a frame in ref/video-frames/atari800xl; the web address of
each is in LAHTEET.md there.

## Computer

| Item | Modelled | Source | Basis |
|---|---|---|---|
| Outer size | 380.4 x 212 x 57 mm, 63 mm on its feet without keys | 366129839839/01, /09, /12, /14, /17. No maker's figure found; hobby pages say 375-380 x 215-220: worldofspectrum.org/files/large/2b88caa6dfc70f1, computersmuseum.com/?p=4183 | SCALED; depth is 1 to 4 % under the hobby figures |
| Section, slopes, chamfers, parting line | `case.py` | 366129839839/09, /12, /17, /14 | SCALED |
| Wall thickness | 2.5 mm | none; no photo of the inside | ESTIMATE |
| How the case opens | six screws underneath, top lifts, keyboard lifts out | screws: 366129839839/18 | screws SCALED; keyboard as a loose part ESTIMATE |
| Vents along the rear edge | 46 at 7.57 mm, first and last blind | 366129839839/14, /15, /16 | counted; SCALED |
| Vents along the side edges | 9 a side at 7.42 mm, last blind | 366129839839/01, /12, /17 | counted; SCALED |
| Vents underneath | two fields of ten; rows along the edges of the raised floor; at the rear 6 and 19 long slots that run over the step | 366129839839/18; video:case/pohja-suoraan | counted; SCALED |
| Badge ATARI 800XL | 49.6 x 9 mm silver plate, drawn letters | 366129839839/01, /09 | SCALED |
| Cartridge slot | 76.4 x 24.7 mm, two sprung metal flaps, `flap_cartridge` (front) and `flap_cartridge2` (rear); each swings down on its outer edge, 86 degrees in 0.3 s | 366129839839/01, /14; rods and springs of the flaps: oldcrap.org | SCALED; depth, angle and time ESTIMATE |
| Under the flaps | dark shaft 23 mm deep from the flaps, 26 mm from the top, with the raised block and slot of the connector | the guide of the opened model | ESTIMATE; the cream collar is left out, the flaps would meet it |
| Keys (62) and legends | pitch 19.05 mm, drawn legends, shallow smooth dish | 366129839839/01, /09; video:keyboard/nappaimisto-ylhaalta | SCALED; depth of the dish and key height ESTIMATE. The first unit carries a second SHIFT where TAB belongs; TAB is from 267728295241 and 257892473040/04 |
| Function keys and dark strip | five metal keys, fixed end pieces, RESET OPTION SELECT START HELP, red light shining through the strip, POWER (`lamp_power`, not to be seen while off) | 366129839839/01 (lit), /09 (off); video:logos/konsolinappaimet | SCALED; size of the spot ESTIMATE |
| Controller ports | two 9-pin male, upright panel down to the lower edge, "1 CONTROLLERS 2" | 366129839839/12, /13; video:ports/peliohjainportit | SCALED |
| PERIPHERAL | 13 pins, 7 below and 6 above, in a cavity that is wider below | 366129839839/14, /15; pin pitch 3.5 mm and depth from sisar-1050-etu-1.jpg (same connector) | SCALED |
| PARALLEL BUS | 50-way edge connector behind a loose cover | 366129839839/14 (cover), /15 (open) | SCALED; inside of the cover ESTIMATE |
| MONITOR | 5-pin DIN, key notch at the top, contacts in an arc through the bottom | 366129839839/15, /16; video:ports/takapaneeli-suoraan (machine upside down) | SCALED |
| TV | phono socket | 366129839839/16 | SCALED |
| POWER IN (D.C.) | 7-pin DIN, key notch at the top, contacts 45 degrees apart | 366129839839/16; video:ports/virtakytkin-ja-virtaliitin, ports/kanavakytkin (which shows this socket) | SCALED |
| Power switch | rocker, POWER ON / OFF | 366129839839/14, /16 | SCALED |
| Underside label | text as on the photo, serial number left blank | 366129839839/21; 267728295241/07 | SCALED |
| Colours | cream, charcoal brown | 366129839839 and 267728295241 (neutral light), 257892473040/04; computerhistory.org picture (open-sources-2026-12-22/atari800xl/ch-3959-77836.jpg) | by eye |

## Atari 1050

| Item | Modelled | Source | Basis |
|---|---|---|---|
| Outer size | 188.0 x 304.8 x 88.9 mm | Atari 1050 owner's manual, appendix M, p. 141 (open-sources-2026-12-22/atari800xl/mitat-1050-1.jpg) | MEASURED |
| Front: frame, slope below it, slot, lever, finger scallops, two lights | `shared/atari1050.py` | 257892473040/02, /04; ch-11991-87100.jpg; video:drives/800xl-ja-1050-edesta, 1050-kylki, 1050-etupaneeli | SCALED; how far lever and scallops stand out or in ESTIMATE |
| Lever `lever_fd0` | shut it hangs down across the slot; open it lies level over the slot, a quarter turn about its left end, 0.35 s | shut: video:drives/800xl-ja-1050-edesta; open: 1050-etu-suora-ylaviisto, 257892473040/02 | seen; shaft at the middle of the wedge SCALED; time ESTIMATE |
| Lamps `lamp_fd0`, `lamp_drive_power` | drive lamp in the black face, power lamp in the countersunk hole; both red, dull dark red while off | lit: video:drives/800xl-ja-1050-edesta; off: 257892473040/02, 1050-etu-suora-ylaviisto | seen; shades by eye |
| Slot | 37 mm deep, a pale guide at each end | 1050-etu-suora-ylaviisto shows the pale ends | depth ESTIMATE |
| Metal strip ATARI 1050 | 19.5 mm wide, folded over the front edge | 257892473040/04; video:drives/1050-kylki, 1050-paalta-lahelta | SCALED |
| Power switch, OFF POWER ON | slide at ON, filling 70 % of a black window in the block under the frame; light in a countersunk hole | 257892473040/02 (place of the window); video:drives/1050-etu-suora-ylaviisto, 800xl-ja-1050-edesta (complete units) | SCALED; inside of the window ESTIMATE |
| Section: parting line, leaning flanks, chamfers, height of the raised floor | parting line 49.3 mm up, panel's lower edge 9.6, floor 3.2 | open-sources-2026-12-22/atari800xl/sisar-1050-etu-1.jpg (the rear, square on); video:drives/1050-kylki | SCALED, about 3 % |
| Rear vents | 21 at 7.8 mm | sisar-1050-etu-1.jpg, sisar-1050-takaa-1.jpg | counted; SCALED; slit inside each channel ESTIMATE |
| Side vents | 31 a side at 7.92 mm | video:drives/1050-kylki | counted; SCALED |
| DRIVE SELECT, two I/O CONNECTORS | window 15.1 x 9.8 mm with its slide switch, 13-pin sockets 23.9 mm either side of the middle, bold raised letters 3 mm high with a bracket line at each end | sisar-1050-etu-1.jpg, sisar-1050-takaa-1.jpg; video:drives/1050-taka-suora | SCALED; the maker's print on the switch body is left out |
| POWER IN | barrel socket, 10.5 mm hole in a 13.5 mm countersink | sisar-1050-etu-1.jpg; its plug in 257892473040/09 | SCALED |
| Underside | raised floor, four round feet, rows of 27 vents along the sides, 15 open notches at 7.8 mm through its rear edge, two screw lugs of the front, label with the serial number left blank | video:drives/1050-pohja, 1050-taka-ja-pohja; sisar-1050-etu-1.jpg | counted; SCALED. The side vents are drawn as dark faces, not cut |

## Leads

| Item | Modelled | Source | Basis |
|---|---|---|---|
| Peripheral lead | two flat-sided 13-pin plugs with one screw | 257892473040/09, /12; video:cables/sio-pistokkeet, sio-ja-monitoripistoke | SCALED; run ESTIMATE |
| Aerial lead | phono plug to coaxial plug | phono end 257892473040/13; the aerial end is the plug of shared/tv_fidelity14.py | run ESTIMATE |
| Power leads | DIN plug and barrel plug, run off the rear of the desk | DIN: 366129839839/01 (lead at the socket) | plugs ESTIMATE |

Left out: the two power supplies (only US 120 V units were photographed), the US switch box, the 1010 recorder.
CX40 joystick: left out.

## Television

The set has no pilot lamp of its own; the red mark in key 1, `lamp_monitor`, shows the chosen programme while it is on (see `spectrum/sources.md`).

`shared/tv_fidelity14.py`; its sources are listed in spectrum/sources.md.

## Inside

Board: **CO61851 REV D**, GX-211, week 42 of 1984, PAL (GTIA C014889, ANTIC C021698, modulator C061659). Chosen because one
PAL machine is photographed straight from above on both sides, and the revision is printed on its solder side.

| what | source |
|---|---|
| Both sides of the board, lid from inside, both sides of the keyboard, bezel, flaps, base from below | oldcrap.org, "Atari 800XL" (2018) |
| Upper shield in place, its foam strips, spring cover of the expansion port, red resistor packs RN1 to RN4 | linuxjedi.co.uk, "Atari 800XL: Restoration Part 1" (a UK PAL machine, board CA024807-001 REV A) |
| Order of taking apart, four board screws, names of the parts, which chips have sockets | Atari 800XL Field Service Manual FD100740, revision 02, June 1985 |
| Edge and bare metal of the lower shield behind the vents, solder side of a second revision D board | sale photos and video frames, for comparison only |

SCALED: every chip and small part, squared up from the two photos at 10 px a millimetre, 2.54 mm pin pitch; 0.1004 mm a pixel across
and 0.0985 from front to rear, so that the sockets meet the openings of the closed case (within about 1.5 mm).
The machine in the board photo has hand-made resistor packs under tape; the red packs are taken from the other machine.
ESTIMATE:
- the lower shield, a plain pan: no picture of it off the board (requested); only its right edge and its metal are seen;
- height of the upper shield (14 mm over the board), of the modulator, of the foam strips and of all small parts;
- the slopes of the lower shield, set so that the board can slide out over the bosses and the well of the case;
- height of the screw bosses, the board posts and the ribs in the base; the cream frame under the bezel where the keyboard hides it;
- colour bands and values of resistors, numbers of resistors and capacitors in the silk screen, minor copper tracks;
- the narrow black lip round the keys: it is the key plate of the closed model, opened so that the keys pass;
- U4 is BASIC and U5 the operating system as in the silk screen of the photo; the parts list of the manual names them the other way round.

The expansion port's cover, the lid, the keyboard, the sockets and the base are the objects of the closed machine.
