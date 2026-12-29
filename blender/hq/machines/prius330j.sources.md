# Hitachi FLORA Prius 330J, BeOS model: sources

Code: `prius330j.py`, `prius330j_case.py`, `prius330j_rear.py`, `prius330j_monitor.py`, `prius330j_kbd.py`, `prius330j_mouse.py`, `prius330j_live.py`, `prius330j_art.py`; the opened machine in `prius330j_open.py`, `prius330j_layout.py`, `prius330j_units.py`, `prius330j_boards.py`, `prius330j_inart.py`.

Few pictures of this model exist. No photo of its rear or its inside was found: both follow a later sister in the same case and are marked so.

Short names. PR = Hitachi's press picture of the 330J with BeOS and the release of 11 November 1998 (hitachi.com/New/cnews/E/1998/981111B.html). HH = Hitachi Hyoron, August 1997, pages 39 to 41: large photo of the FLORA 330, the same case a year earlier. DR = Hitachi's dimension drawing of the case (hitachi.co.jp, img_photo/330.jpg, for the FLORA 330 DK3 of 2001). C99 = Hitachi's FLORA catalogues of October 1999 (331_99.pdf, 375_99.pdf). DC6 = Hitachi's data page of the FLORA 330 DC6 (November 1998, the office machine with the same 400 MHz processor). DK3 = photos of an opened FLORA 330 DK3 of 2001 (hse.dyndns.org, RFY_LAB). No picture is in the repository or in a texture.

## Which machine

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Model | 3304ST40JB: Pentium II 400 MHz, 64 MB, 6.4 GB disk, 24-speed CD-ROM, 100BASE-TX, with the 14.1-inch Super TFT panel; sold from 5 December 1998 with BeOS R4 in Japanese and Windows 98 | PR | MEASURED |
| Which of two panels | the one with two speakers and no buttons | PR shows it on the desk of the BeOS model. The release says the panel is joined digitally over DFP; C99 shows both panels on one FLORA 330, one analog and one digital, and only the analog one needs picture buttons | read, the last step is our inference |
| The other panel | with five buttons and no speakers, seen at the presentation in one press photo; not modelled | ASCII, November 1998 | - |
| Loose speakers | none: they are in the panel | PR | read |
| Release on the station | the station runs BeOS R5, later than the R4 the PC was sold with; said on the page | - | - |

## System unit

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Case | 78 x 300 x 321.6 mm, front moulding 29.5 mm deep | DR; 78 x 320 x 300 in the data of the 330 | MEASURED |
| Stand | two wings, 122.1 mm over all, 50 mm each, 10 mm high, from 15.6 to 269.6 mm behind the front moulding | DR | MEASURED; how the halves are joined ESTIMATE |
| Colour of the stand | dark blue-grey | PR, C99 | by eye |
| Seam on top, 18 mm right of the middle | cover and fixed side meet there | DR | MEASURED |
| Power button, lamps, sockets, drives on the front | power button from DR; the rest scaled from PR and HH against the height of the case | PR, HH, DR | SCALED |
| Front of 1998 | three lamps, infrared window left of three sockets, no USB | PR | read |
| Signs beside the lamps and on the button | small signs exist, but cannot be read; power, disk and rest are drawn | HH | ESTIMATE |
| Diskette slot | open dark slot in the moulding, dark eject button, notch for the finger | PR; button place HH | SCALED |
| HITACHI | 29.6 x 4.6 mm, letters redrawn after the maker's label and catalogue | HH, DK3, C99 | SCALED |
| Two rows of 16 slots in the right side, two rows of fine holes at its front edge | slots counted, the fine holes at an even 4.6 mm | HH, PR; rows of holes also DR | SCALED; pitch of the fine holes ESTIMATE |
| Left side | plain | no picture | ESTIMATE |
| Round rubber feet on the right side | left out: DR has them, PR and HH show none | PR, HH | read |

## Rear (no picture of a 330J from behind was found)

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Order of everything | from the top: power supply with rocker switch, inlet and square holes; two card openings; along the other edge parallel, network, keyboard, mouse, serial, USB, sound, panel power, digital panel, VGA | DK3 | SCALED from the sister, ESTIMATE for the 330J |
| Which sockets | VGA, DFP, PS/2 twice, USB twice, parallel, serial, network, sound three times, two short PCI slots | DC6 | read for the twin |
| Two USB sockets at the rear | none is at the front | PR, DC6 | inference |
| Power socket for the panel beside the digital port | both shown close up | C99 | shape read, place ESTIMATE |
| Digital port | 20 contacts, two clips, two screws | C99 close-up | SCALED |
| MIDI and joystick socket | left out: DC6 names one, its place is unknown | DC6 | - |
| Labels, signs over the sockets | none drawn | no picture | - |

## Panel

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Picture | 285.7 x 214.3 mm (14.1 inches, 1024 x 768) | PR | MEASURED |
| Width | 375 mm | C99: 453 mm together with the 78 mm computer | MEASURED for that panel of the same shape |
| Height, margins, speaker fields, word, lamp | 295 mm high, bottom edge 42 mm over the desk | PR, against the picture | SCALED |
| Holes of a speaker | 14 x 10 | PR, C99 (both coarse) | ESTIMATE |
| Step above and below the picture | the bezel slopes down to the picture from both sides | HH (the older panel of the same bezel), PR | SCALED, depth ESTIMATE |
| Rear housing | bowed, 330 mm wide, air slots on top | C99, views from above | SCALED; the rear face itself ESTIMATE, plain |
| Foot | 229 mm wide in front, 203 behind, bowed; upright 156 mm wide | C99 from above, PR | SCALED; upright from the side ESTIMATE |
| Two faint dots beside the picture in PR | not drawn: C99 does not show them | PR | open |

## Keyboard and mouse

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Keyboard | 109 keys, HITACHI over the number keys, three lock lamps under it, hollow side profile | PR, C99, HH | SCALED against a 19.05 mm key pitch |
| Widths in the bottom row | short space bar of 2.5 keys | HH, Hyoron September 1997 | SCALED |
| Legends on the fronts of four keys | 全候補, ローマ字, SysRq, Break | HH, Hyoron September 1997 (just readable) | read |
| Legends on the tops | the OADG 109 layout; places and sizes of the signs by eye | no picture is sharp enough | layout standard, places ESTIMATE |
| Rear edge, underside, cord exit | plain | no picture | ESTIMATE |
| Mouse | two buttons and wheel, seam that rises over the thumb's side | PR, C99 | shape by eye; 118 x 62 x 38 mm ESTIMATE |
| Print on the mouse | none seen, none drawn | C99 | - |

## Leads

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Panel lead | one lead out of the left side of the housing | C99, view from above | read; its fork into picture, power and sound, and the plugs, ESTIMATE |
| Keyboard and mouse | PS/2 plugs | DC6 | colours ESTIMATE |
| Mains lead | left out, as on the other sets | - | - |

## Lamps and parts that open

| Name | What | Source | Kind |
|---|---|---|---|
| lamp_power, lamp_hd, lamp_standby | the three lamps in their hollows; which is which is not readable | PR, HH | places SCALED, meaning and colours ESTIMATE |
| lamp_cd, lamp_fd0 | on the drawer; right of the slot | PR | SCALED, colour ESTIMATE |
| lamp_monitor | under HITACHI on the panel | PR | SCALED, colour ESTIMATE |
| lamp_num, lamp_caps, lamp_scroll | under HITACHI on the keyboard | PR, C99 | SCALED, colour ESTIMATE |
| tray_cd, button_cd | the slim drive's whole front is its drawer; 126 mm out | PR for the front; DK3 shows the slim drive | drawer inside ESTIMATE |
| flap_fd0, button_fd0 | flap just inside the slot | PR shows only a dark slot | ESTIMATE |
| button_power | round button | PR, DR | SCALED |

## Inside

No picture of an opened 330J, or of its main board, was found. The inside follows photos of the opened sister DK3 of 2001 (two views of the whole, one of its board), which has the same case. The electronics of 1998 differ from those of 2001, so the board is an ESTIMATE throughout. Nothing inside carries a type number, a maker's name or a label text.

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Order in the case | power supply at the top of the rear, slim CD-ROM drive in front of it with the hard disk behind, one steel cover over the lower half, board on the fixed side | DK3 | read from the sister |
| Sheet metal | blue-grey; steel cover with a long raised frame with round corners, an oval window, a short rib and hooks | DK3 | SCALED by eye, about 5 mm |
| Side that comes off | the left one: the cover side of DK3 lies on that side of the drives | DK3, DR | read from the sister |
| Diskette drive | on the steel cover, 12.6 mm thick | the slot is that close to the cover | place ESTIMATE |
| Drive bracket | sheet between the two drives, two round holes; it ends 46 mm before the rear of the hard disk, to leave room for the cables | DK3 | shape and length ESTIMATE |
| Places of the cable headers on the board, ways of the cables, power supply out before the hard disk | chosen by us so that the cables keep clear of the parts around them | - | ESTIMATE |
| CD-ROM drive | slim, one corner cut back, blank label | DK3 | SCALED; the drive of 1998 ESTIMATE |
| Hard disk | 3.5-inch, blank label | DK3 (a corner of it is seen); 6.4 GB from PR | ESTIMATE |
| Power supply | 151 x 135 x 117 mm, yellow warning field with its sign, black catch | DK3; the small print is left out | SCALED |
| Main board, size | 241 x 218 mm | DK3, scaled from the places of the sockets | SCALED |
| Main board, sockets | as on the rear | see "Rear" | as there |
| Main board, chips, headers, coils and capacitors | plain parts in the rough order of DK3 | - | ESTIMATE |
| Pentium II | in a cartridge of 140 x 62 x 16.5 mm that lies over the board, fins and a 52 mm fan | the 400 MHz Pentium II for desktop computers was sold as a cartridge; upright it would hardly fit between board and cover (71 mm). How it was mounted here is unknown | ESTIMATE |
| Memory | one module of 64 MB, one socket empty | 64 MB from PR, two sockets from DC6 | one or two modules ESTIMATE |
| Riser board | two PCI slots, no card | two short slots from DC6, slot in the board DK3 | shape ESTIMATE |
| Flat cables and leads | grey flat cables, bundle of coloured leads | DK3 | SCALED, run ESTIMATE |
| Parallel port | on a flat lead, not on the board | DK3 | read from the sister |
| Loudspeaker, front board, screws of the case | left out | nothing shows them clearly | - |
