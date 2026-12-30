# Spectravideo SVI-738 X'press: sources

MEASURED: a published figure. SCALED: from photos through a numeric camera fit of six pictures (rms 2 to 6 pixels of
1600), tied to the published outer size. ESTIMATE: no source gives it. The photos were compared locally only; none of
them, and no crop or texture made from one, is in the repository.

## Pictures

| Name here | Source | Licence |
|---|---|---|
| G1 | Spectravideo SVI-738 X'Press Tietokonemuseo, MKFI, https://commons.wikimedia.org/wiki/File:Spectravideo_SVI-738_X%27Press_Tietokonemuseo.JPG | public domain |
| G2 | SVI-738 PIC 0931, Miguel Durán (Museo8bits), https://commons.wikimedia.org/wiki/File:SVI-738_PIC_0931.JPG | CC BY-SA 2.5 |
| G3 | SVI-738 PIC 0930, Miguel Durán (Museo8bits), https://commons.wikimedia.org/wiki/File:SVI-738_PIC_0930.JPG | CC BY-SA 2.5 |
| S1 to S5 | Roger Samdal, https://samdal.com/svi738.htm: S1 front, S2 underside, S3 right side, S4 rear, S5 from above | copyright Roger Samdal, looked at only |
| O1 to O6 | MCbx, https://oldcomputer.info/gallery.php?p=Museum/8-bit/Spectravideo_XPress: right side, rear, badge, keyboard, opened machine, main board | CC BY-NC-SA, looked at only |
| W1 to W3 | MSX Wiki, https://www.msx.org/wiki/Spectravideo_SVI-738: W1 rear, W2 and W3 mains adaptors | not stated, looked at only |
| T1 to T5 | private photos of three machines: rear with plugs, right side, from above, adaptor and its label | not stated, looked at only |
| V1 | stills of a video review of one machine: left flank, underside, rear, drive, keys, inside | rights with the author, looked at only |
| B1 to B8 | 1000BiT, https://www.1000bit.it/scheda.asp?id=254: B1 from above (international keys), B2 carrying bag, B3 bag with the adaptor, B4 accessories, B5 manuals, B6 front (Polish key tops), B7 right side, B8 rear | copyright 1000BiT, looked at only |

## Documents

| Name here | Source | Used for |
|---|---|---|
| D1 | https://www.rigpix.com/vcomp/spectravideo_svi738xpress.htm | 375 x 60 x 295 mm, 2.9 kg, 16 V AC 2 A |
| D2 | SVI-738 service manual, scan at download.file-hunter.com | names of all connectors and case parts, power switch, channel switch, adaptor 220/16 V AC |
| D3 | https://www.samdal.com/svi738.htm | specification |
| D4 | https://oldcomputer.info/8bit/spectravideo/index.htm | connector types, 8-pin DIN for tape, cartridge door |

The sizes come from the fit of B1, B6 to B8 and G1 to G3. S, O, W, T and V came later: they confirmed or corrected the
shapes, and new parts seen only in them are placed by proportion to parts already sized (PROPORTION below).

## Computer

| Item | Modelled | Source | Basis |
|---|---|---|---|
| Width, height | 375 x 60 mm | D1 | MEASURED |
| Depth | 300 mm | D1 says 295; the photos fit 300 to 302 | SCALED |
| Bead round the key field | raised rim | S1, S5, V1 | PROPORTION; its height ESTIMATE |
| Slope of the deck, raised middle, parting line, skirts | `case.py` | B1, B6 to B8, G1 to G3 | SCALED |
| Wall thickness | 2.5 mm | none | ESTIMATE |
| Key pitch | 19.05 mm | standard; without the published size it gives a case 368 x 59 x 302 mm, 2 % off | SCALED |
| Key places, legends, tones | international layout | B1; places also B6, G1; tones S1, S5: light letter tops, every skirt grey | SCALED |
| Height and hollow of the caps | 11.4 mm | B6, B7 | ESTIMATE |
| Cursor pads, lamps with their signs | | B1, B6, G1 | SCALED |
| Blue badge on the deck | MSX, redrawn as outlines | S1, S3, S5; place B1, G1 | SCALED; colour ESTIMATE |
| Badge, SVI mark, SPECTRAVIDEO, X'PRESS | traced and redrawn, badge 35.6 x 20 mm | B1, B5, B7, G1, G2, O3 | SCALED; relief ESTIMATE |
| Cartridge door | 116.5 x 23.4 mm | B1, B6, D2 | SCALED |
| Ribs on the left, vents | 18 ribs, pitch 4.9 mm; five rear grooves with ten groups of slots | B1, B7, G2, S5 | SCALED; even spacing of the slot groups ESTIMATE |
| Disk drive: opening, finger notch, slot, eject button | right flank | B7, G2, S3, O1, V1; shutter pale, drive front black | SCALED; depth inside ESTIMATE |
| Joystick ports 1 and 2, tape socket | two 9-pin plugs, 8-pin DIN with its key on top | B7, D2, D4, S3, V1 | SCALED |
| RS-232, second drive, printer | DE-9 and DB-25 sockets with blue inserts, 14-way Centronics with wire bails | G3, B8, D2, D4, W1, O2, V1 | SCALED; screw spacing of the 14-way 34.8 mm |
| Channel switch with its sign 3 - ch - 4, name card | | G3, B8, D2, W1 | SCALED; corners of the card drawn square |
| RF, video, audio | three phono sockets, nickel flanges, pale insulator in the TV one | G3, B8, D2, W1, V1 | SCALED |
| Power socket and switch | | G3, B8, D2 | SCALED |
| Moulded signs of the connectors | | B7, B8, W1 | SCALED; RS-232C: the final C is seen in liittimet-takaa-msxwiki-1, the width in -mcbx-1 |
| Carrying handle, pulled out as a rear foot | tilts the computer 10.3 degrees | B7, B8, G2, G3, D2 | SCALED |
| Bar of the handle | two rubber pads, two sets of four grooves, X'PRESS | S2, V1 | PROPORTION |
| Left flank | lower wall with 21 upright slots, cover plate, five rear grooves running down the side | V1 | PROPORTION; number of slots counted |
| Underside | 56 slots in four rows at the front, 18 in two columns at the left, X'PRESS, sunk type plate, six screws, four pads | S2, V1; screws also D2 | PROPORTION; exact distance of the name and plate from the front edge ESTIMATE |
| Type plate | layout redrawn; the smallest lines are not readable in the photos, the serial field is empty | S2 | ESTIMATE for the small lines |
| Behind the slots | dark sheets just inside the shell, so that light does not show through the empty case | none | they stand in for the boards; left out of the case file |
| Colours | grey white case, grey key skirts | S1, S3, S5: the least yellowed machine | ESTIMATE; all photos have a cast |

## Adaptor and leads

| Item | Modelled | Source | Basis |
|---|---|---|---|
| Mains adaptor | black box 80 x 114 x 58 mm, two halves, model TP-259 | proportions T4, T5, W2 | PROPORTION; absolute size and height ESTIMATE |
| Its label | SVI mark, TP-259, 220 V 50 Hz to 16 V AC 2 A, importer's address | T5, D2 | redrawn; type face ESTIMATE |
| Mains lead and flat twin 16 V lead | leave at opposite ends, ribbed reliefs | T4, T5, W2 | thickness ESTIMATE |
| Plugs at the computer | black moulded phono and barrel plug | T1 | sizes ESTIMATE |
| Runs of all leads | | none | ESTIMATE |

## Television

The set is the Fidelity 14 inch television of `shared/tv_fidelity14.py`, a stand-in: no source shows which screen belonged to
this computer. The RF modulator feeds its aerial socket. Its own sources are in `spectrum/sources.md`.

Left out: the Philips mouse and the Polish key tops of the photographed machine, its owner's stickers and handwritten
label, the diskette in G2, the QuickShot accessories.

## Inside

Photos: **I1** opened machine, **I2** right half of the main board, **I3** its rear right with the drive taken out, **I4** power supply
corner (all four one machine, MCbx), **I5** main board of another machine (samdal.com). **M1** service manual, chapter 5 (order of work);
**M2** circuit diagrams STM-738-001 to -013 and the component drawing STM-738-014 v1.0 of 1985 (samdal.com). Pictures were compared
locally only; board, chips and labels are drawn from `layout.py`.

**Board revision.** Modelled is the later board of I1 to I4 (chips dated up to week 40 of 1986). The drawing of M2 and I5 show an earlier one: outline,
large chips and rear sockets agree, several small chips at the rear and by the tape socket sit elsewhere.

**Scale.** One camera a photo, fitted to pin rows at 0.1 inch and to the rear sockets of the closed model: 2.2 pixels rms, about 0.5 mm in
the middle of the board and 2 mm at its front left.

| Item | Modelled | Source | Basis |
|---|---|---|---|
| Order of opening | six screws underneath, upper case turned over towards the user, drive, board | M1 | the later steps (frame, supply, clamps) follow from what holds what: ESTIMATE |
| Main board | 288.5 x 227.4 mm, step at the rear right | I1 to I4, M2 | SCALED; thickness and height above the floor ESTIMATE |
| Chips | every chip in sight with its printed lines | I1 to I4 | SCALED; types of IC39, IC40 and IC9 (LM358) not readable in full: ESTIMATE |
| What the large chips do | processor, video, sound, disk controller, serial port, two gate arrays | M2 | PRIMARY |
| V9938 | 64 pins, pitch 1.9 mm, aluminium plate on top | I1, I4 | SCALED |
| ROMs | three, in sockets, paper labels; handwritten numbers left out | I1, I4 | SCALED; order RS-232, disk, BASIC from M2 |
| Resistors, capacitors, crystals | number and place as seen; colour bands only where readable | I1 to I4 | the rest of the bands and all values ESTIMATE |
| Under the cartridge frame | bare board and the socket's pins | none | ESTIMATE |
| Tracks, vias, solder side | main directions and ground areas; no net is traced | I2, I3; solder side none | ESTIMATE |
| TV modulator | Astec UM1286-2, tinned box with slotted lid | I1, I4 | SCALED; height ESTIMATE |
| Cartridge frame and socket | cream frame 119 x 27 mm, 50-way socket right of its middle, one post | I1, I4 | SCALED; depth of its floor and the right-hand screw ESTIMATE |
| Power supply | brown board, black finned heat sink, two coils, nine cans, six leads | I4 | SCALED; heights and solder side ESTIMATE |
| Disk drive | steel box with the slots of its cover, two brackets on rubber rings | I1, I2 | SCALED; underside plain and mechanism left out: no photo. Another machine (video) has a NEC drive with another cover |
| Drive cable | grey 34-wire ribbon with a loop, four-wire power lead | I1 | run of the ribbon SCALED, plugs ESTIMATE |
| Keyboard from behind | red-brown board, screws round its edge | M1, video frame | place of solder joints from the keys; tracks, screw places and thickness ESTIMATE |
| Keyboard film | 22 conductors in two strips, held with glue | I1, I2, M2 | place on the main board SCALED; place on the keyboard ESTIMATE |
| Handle clamps | cream plates, two screws each | I1, I3, I4 | SCALED; how they hold the arms ESTIMATE |
| Posts, ribs, screw lengths, thin side wall behind the joystick sockets | | posts at the six screws: I1 | the rest ESTIMATE |

## Lamps and parts that open

`live.py`. R = the stills of V1 in `video-frames/svi738`, F = `case/edesta-OQLoQpJVuc0-04m20s.jpg`, X = `kotelo-ylavino-tori-1.jpg`, a machine that is switched on.

| Item | Place, look, meaning | Source | Kind |
|---|---|---|---|
| lamp_power | oblong window under the raised I/O sign; almost black red when off, red when on: mains switch on | lit in X and F, off in R `virta-levy-ledit` | read |
| lamp_fd0 | oblong window under the raised diskette sign; the drive works | off in R; no photo with it lit | lit red ESTIMATE |
| lamp_caps | oblong on the low step before CAPS LOCK | B1, S5, off | lit red ESTIMATE |
| lamp_monitor | red mark in key 1 of the television, `shared/tv_fidelity14.py` | spectrum/sources.md | read |
| flap_cartridge | the sunk plate of the cartridge slot; swings down into the slot on its front edge, 87 degrees | shut in B1, S5; X and R `kansi-nappaimisto` show the dark gap of its free edge at the rear; the SVI-728 has its hinge at the front too | side of the hinge read from the gap; angle ESTIMATE |
| Slot under it | cream tub, 32 mm deep, 50-way socket right of its middle | R `moduulipaikan-kaukalo`, `moduulipaikka-ja-emolevy` | shape read; depth ESTIMATE, limited by the closed model |
| flap_fd0 | pale plate in the diskette slot, its taller middle goes with it; swings inwards on its upper edge, 82 degrees | T2, O1 | hinge ESTIMATE, as in other 3.5 inch drives |
| Room behind it | 28 mm deep, dark, two guide edges | none | ESTIMATE |
| button_fd0 | eject button, 1.2 mm | T2, O1 | travel ESTIMATE |

The power switch is at the rear and not modelled as a moving part.
