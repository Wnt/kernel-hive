# IBM RS/6000 7020-40P: what each detail is modelled from

Code: `model.py`, `front.py`, `rear.py`, `art.py`, `live.py` (lamps, door, drawer, flap); keyboard, mouse and leads in `input.py`.
Photos are private references for comparison only (`ref/muut-lahteet-2026-12-22/rs6000/`), neither in this repo nor on any page.
R3 = `liittimet-taka-3.jpg` (rear, type 7020 model 1U0), F4 = `logo-etu-4.jpg` (front, same unit), F1 = `logo-etu-1.jpg` (front, another unit),
F2 = `kotelo-etu-2.jpg` (door open), T1 = `kotelo-takaa-1.jpg` (second rear), S = `sisus-*.jpg` (chassis without its cover).
V = 12 frames of the same unit in `ref/video-frames/rs6000/` (`case/`, `drives/`, `logos/`, `vents/`, video Im5ATk5YXLA). Its P70 frames show another
monitor; the brochure names no monitor model, so the P70 is not tied to the 40P and is not used. The 14V beside the unit comes from announcement 194-338.
BR = IBM brochure, `ref/open-sources-2026-12-22/rs6000/_40p-brochure.pdf`.
MEASURED = printed in a document or a connector standard; SCALED = measured in a photo whose camera was solved; ESTIMATE = no source shows it well enough.
`pilvi-refs/rs6000/unit-front-01` and `unit-rear-01` are the same pictures as F1 and T1, not further evidence.
KB = straight top view and a close-up of IBM 51G8572 (deskthority wiki, ctrl.act collector page), KS = side, rear, cable and plug views of its sister 1391406 (deskthority wiki),
MO = M. Kraemer's opened 40P with an IBM three-button mouse lying on it (the photo called V under "Inside"); all in `pilvi-refs-v2/rs6000/`.
The photos of the later 43P (7248, 7043) and the station's gallery show other machines and were not used.

| Item | Modelled | Source | Status |
|---|---|---|---|
| System unit, outside | 454.7 x 447 x 124 mm | BR p. 4, "17.9 x 17.6 x 4.9 in". Its "464 mm" contradicts 17.9 in; R3 solved with connector spacings gives about 450 | MEASURED |
| Bezel | 49 mm deep, corner radius 2.4, hollow, 2.8 mm wall | F4, F2; wall ESTIMATE | SCALED |
| Door | 310 mm wide, upper face 70.6 mm high, skirt set back 6.4 mm at its top, wedge gap at the right | F4, F2 | SCALED |
| Door hinge | lower edge, y 3, z 10, opens 88 degrees | F2 | hinge place ESTIMATE, PENDING: request 93 |
| Finger notch | 24 x 3.4 mm in the door's top edge | F4 | SCALED, depth ESTIMATE |
| Left grille | 12 x 5 holes of 5.5 mm, pitch 9.2 | F4, F1 | SCALED |
| Left grille, depth | dark ground 1.3 mm behind the plate's back, sharp hole edges | F4 | by eye |
| Door grille | 16 x 2 holes of 5.5 mm, pitch 9.1 | F4 | SCALED |
| Inner grille | 17 x 2 holes, pitch 9.14 | F2 | SCALED |
| Status lamps | two slots 2.4 x 5.4 mm with dark lenses, see "Lamps and parts that open" | F4 (slots), BR p. 1 and 2 (both lit), V (green) | SCALED; lamp holder behind them ESTIMATE |
| Lamp marks | ring with a wave, disk cylinder, moulded | F4 | SCALED, line shapes simplified |
| Badge | 30.2 x 21.3 mm capsule, eight-bar IBM and "RISC System/6000" climbing 33 degrees | F4 (turned for tower use), F1 and BR (lying as modelled) | SCALED, letters traced, small text in a stand-in Helvetica |
| PowerPC sticker | red word 48 mm wide on clear film | F4 and V (the same unit). F1 and BR have none | SCALED, letters traced |
| Door, inside | ledge with 28 square holes opening down, pivot of the badge, three ribs | V | SCALED; ledge depth ESTIMATE |
| Diskette drive front | 106 x 25 mm: slot, eject key, lamp, finger hollow | F2, V | SCALED; relief depths ESTIMATE |
| CD-ROM drive front | 143.4 mm wide, filler strips 5.6 mm left and 4.8 mm right: headphone jack, volume wheel, lamp, eject key, pinhole | V, mean of two oblique frames squared up on the bezel (01m05s: strips 6.8 and 5.5; 30m25s: about 4 and 3, the drive standing proud) | SCALED to about 2 mm, 1.5 mm proud ESTIMATE; top edge ESTIMATE, hidden by the lip; moulded disc trademark left out as illegible |
| Blank fronts | one 3.5 in, one 5.25 in 48 mm high. F2 has two 5.25 in blanks instead | V, F2 | SCALED |
| Power switch | white key 15.9 x 16.7 mm, ring with a bar above | F2, V | SCALED |
| Front type label | 29 x 6.6 mm, "Type: 7020 – 1U0", number left out on purpose | F2, V | SCALED |
| Bezel top | shelf and ledge behind the door, seams from both door corners back to the cover | F1, F4 | SCALED; 1.4 mm height ESTIMATE |
| Lip over the door | two steps | V, F2 | place SCALED, step heights ESTIMATE |
| Clip slits, corner holes | one slit in each side wall, one square hole in each lower corner | V | SCALED; right corner hole less clear |
| Sheet cover | seam at 49 mm, rolled rear rim, 1.2 mm sheet | F4, R3; sheet thickness ESTIMATE | SCALED |
| Rear panel | galvanised, 9 mm inside the cover rim | R3 | SCALED |
| Screws | 9 slotted hexagon screws, three of them larger | R3 | SCALED |
| Cover lock | 15.6 mm, flat key slot, padlock mark | R3 | SCALED |
| Rating label | 151 x 26.6 mm, full wording, GS, CE, UL twice, VCCI | R3 | SCALED, stand-in Helvetica; serial number and bar digits left out, bars invented |
| Supply panel | round for the fan run into a box with two cut corners | R3 | SCALED |
| Fan grille | three rings of four curved slots, cut through | R3 | SCALED; slots placed on one regular 90 degree step |
| Fan rotor | seven blades and a hub | R3 shows blades, not how many | ESTIMATE |
| Voltage selector | red slide, "115" | R3 | SCALED |
| Voltage caution label | 36.6 x 31 mm, yellow, hatched rim, hand | R3 | SCALED, drawn anew |
| Mains inlet | IEC C14, corners up, three blades, two cross-head screws | R3; IEC 60320 | SCALED + MEASURED |
| Parallel port | DB-25 female on end, 13-row to the viewer's right, jack posts 47.04 mm | R3; D-sub standard | SCALED + MEASURED; post length ESTIMATE |
| Audio | four 3.5 mm jacks: microphone, line out, line in, headphones | R3 | SCALED; the two loudspeaker marks are faint, their arrows ESTIMATE |
| SCSI | high-density 50, female, 25 + 25 contacts at 1.27 mm, spring latches | R3; SCSI-2 connector | SCALED + MEASURED; contact count from the standard |
| Serial S2, S1 | two DE-9 male, jack posts 25 mm | R3; D-sub standard | SCALED + MEASURED |
| Mouse M, keyboard K | two 6-pin mini-DIN female, copper-coloured gasket | R3 | SCALED |
| Stamped marks | icons under the jacks, SCSI, S2, S1, M, K | R3 | SCALED |
| Sill under the slots | folded strip under the PCI frame, one trough with a rolled edge under both | R3, T1 | SCALED, depths follow the 11 mm recess (ESTIMATE) |
| Blank slot covers | galvanised like the frame | R3, T1 | SCALED |
| Connector backs | plain black blocks inside | none | ESTIMATE |
| Dark backs in the bezel | black sheets behind grilles, slits and corner holes | none, they stand for the shade inside | ESTIMATE |
| Slot window | two PCI and three ISA openings, pitch 20.32 mm | R3, T1 | SCALED; 11 mm recess ESTIMATE |
| Graphics card | HD-15 female in the upper PCI slot | R3, T1 | SCALED + MEASURED |
| Ethernet card | BNC, DA-15 female, RJ-45 in the top ISA slot | R3 | SCALED + MEASURED |
| Chassis | base pan (bare zinc inside, painted outside), low sides, front frame, rails, long beam | S | ESTIMATE in size, shapes simplified |
| Case opening | bezel and cover slide forward together | none | ESTIMATE, PENDING: request 93 |
| POWERdisplay monitor | not modelled | BR shows the front only, in halftone; the POWERdisplay is not on IBM's list of monitors for the 40P (hardware maintenance manual) | not needed, the 14V is documented |
| Monitor shown beside the unit | IBM 14V (6324-001), `mon_14v`, at (-519, 0, 40) mm, turned 0.2 rad | IBM announcement 194-338: the special-price model 7020-SPE included the 14V, "No changes or substitutions"; its own sizes in `mon_14v/sources.md` | sold together with the 40P: documented; place and turn chosen for the hall. The photographed unit is type 7020 model 1U0, not the SPE |
| Which keyboard | IBM 51G8572, 101 keys, the RS/6000 version of the Enhanced Keyboard | an RS/6000 parts list names 51G8572; the maintenance manual H lists 1392090 and 82G3295 for the 40P, of which no photo was found | the type is documented for the RS/6000, not proved for this unit |
| Keyboard, shell and keys | 492 x 210 x 58 mm, key places and lock panel shared with `valuepoint/modelm.py` (IBM 1391401, the same shell) | KB, KS; size from the deskthority wiki | MEASURED outside, SCALED keys |
| Keyboard, prints | green Alt, "Ctrl/Act" with a brown Act, brown second functions on the number pad, F5 to F8 grey, pale oval badge with eight-bar IBM climbing 36 degrees | KB | SCALED, letters in a stand-in Nimbus Sans; the badge's height on the shell from KB |
| Keyboard, underside | feet folded out; type label left out, as its text on a 51G8572 is not legible | KS for the feet | label not shown |
| Mouse, outline | 64 x 104 mm, a little narrower at the hand; curved joint 44 mm behind the front edge at the sides; two slits 22.8 mm apart; front edge drawn back in the middle over the lip of the base; small dark IBM at the hand's left | MO, camera solved on 15 points of the chassis (most within 5 px); size falls 6 % if the mouse lies 27 mm higher than assumed | SCALED to about 5 % |
| Mouse, part number | none given: the picture shows no label. Probably IBM's "AIX Mouse (3-Button)" | MO | ESTIMATE |
| Mouse, height and profile, side joint, underside, cord boot | 33 mm at the highest | none, MO is from above | ESTIMATE |
| Keyboard and mouse leads | light grey, 5.4 and 4 mm, mini-DIN plugs in K and M | KS (keyboard lead and plug), MO (mouse lead) | mouse plug and both runs ESTIMATE |
| Display lead | from the 14V's own stub to the HD-15 of the graphics card, plug with two thumbscrews | socket R3; no photo of the lead or its plug | ESTIMATE |
| Places on the desk | keyboard in front of the display and clear of the opened front door, mouse in front of the computer | none | chosen for the hall |

| View | Photo path (under `ref/muut-lahteet-2026-12-22/rs6000/`) |
|---|---|
| `ref_front` | `logo-etu-4.jpg` |
| `ref_rear` | `liittimet-taka-3.jpg` (the photo is cropped: compare with the top 84 % of the view) |
| `ref_video` | `ref/video-frames/rs6000/drives/luukku-auki-asemat-Im5ATk5YXLA-01m05s.jpg` (by eye, camera not solved; use `kiinni`) |
| `ref_open` | `kotelo-etu-2.jpg` (use `kiinni`, the door is hidden; crop 12 px left, 66 px top; its CD bay holds blanks) |

Depth: 447 mm is the announcement (194-338); the maintenance manual gives 429 mm and does not say what it leaves out. The model uses 447.

## Lamps and parts that open

HA = IBM announcement 194-338 for the 7020 (ibmfiles.com, `muut/kuvat/rs6000/ohje-7020_hardware_announcement.pdf`), HM = IBM maintenance manual for the 6015 and 7020 (`ohje-440hmm.pdf` there).
XR, XS = the same CD-ROM drive outside this machine: a dealer's picture and Sun's System Handbook drawing (`sisar-xm4101b-rg-1.jpg`, `sisar-xm4101b-sun-1.gif` there).
XN = the drive in a Sun Netra, `ref/ebay-2026-12-22/sparcstation-5/336896379328/04` (front, square on) and `/05` (its label: Toshiba XM-4101B). V 01m20s, 06m20s and so on are frames of the video V.

| Item | What it is | Source | Status |
|---|---|---|---|
| `lamp_power` | left slot, beside the ring with a wave; HM calls it the power-on indicator | F4, V 06m20s (lit, green); BR p. 1 (lit yellow-green) | place, meaning and colour READ |
| `lamp_hd` | right slot, beside the disk cylinder; HM: hard disk drive in-use light | V 06m20s (dark lens); BR p. 1, both lamps lit in the same yellow-green | place, meaning and colour READ |
| `lamp_fd0` | dark window low on the left of the diskette drive; HM: diskette drive in-use light | F2, V 12m40s, off | place READ; colour ESTIMATE (green) |
| `lamp_cd` | dark window left of the eject key; XS calls it the activity LED | V 31m10s, XN, off | place and meaning READ; colour ESTIMATE (green). It comes out with the drawer (`rides`) |
| `lamp_num`, `lamp_caps`, `lamp_scroll` | lenses over the three dark windows of the lamp panel | KB, off; colour as on the other Model M sets (`valuepoint/sources.md`) | place READ, colour from a sister |
| `door_front` | falls forward about its lower edge, 88 degrees | F2, V 00m55s | READ; hinge place and speed ESTIMATE |
| `tray_cd` | HA: "Double-speed Toshiba CD-ROM drive", 5.25-inch Slimline, tray-loading. No joint of a tray shows on its face in V, XR or XN, and XR shows the fixed strips at its two ends: the whole front with jack, wheel and key is the front of the drawer | HA, V, XR, XS, XN | maker, loading and front READ; that all of it travels is concluded from them |
| Drawer behind its front | dark deck with a hollow for the disc, spindle and laser on it as in other slim drives; 130 mm out in 1.2 s | none | ESTIMATE |
| `flap_fd0` | fills the whole outline of the slot, hump included, in the colour of the drive; turns in and up | F2 (shut, empty drive), V 01m20s (open to the top of the hump, diskette half out), V 12m40s (eject key out, so a diskette is in: slot dark) | READ; depth and turn ESTIMATE. The slot was drawn black before |
| `button_fd0` | eject key, flush when the drive is empty | F2, V 12m40s | READ; travel ESTIMATE |
| Shade behind the door's grille | dark face that shows only from the front, so that the holes are dark while the door is shut | F4 | stands for the shade there |

## Inside

Photos, all of the 7020-40P, under `muut/kuvat/rs6000/`: **P** `sisus-emolevy-2.jpg` (system board from above, squared up at 6 px/mm: 32 points, chip bodies agree within
1.2 mm), **I** `sisus-kehikot-3.jpg` (whole inside, camera solved on 14 points, 1 to 4 mm), **V** `sisus-pci-1.jpg` and **E** `sisus-isa-1.jpg` (a second unit), **D** `sisus-muisti-1.jpg` (one memory module).
**F** = seller photos `283379627209/01`, `/02` (bare system board, FRU 8185003). **H** = IBM hardware maintenance manual 83G7699 for "6015, 7020" (parts index, no usable drawings).
`sister-unit-exploded-6015` is the **sister model 6015**: used only for the names and the order of the parts. Not 40Ps, not used: seller sets `147731077641` (RS/6000 N40 notebook)
and `188916509402` (43P Model 150), the `aix432` gallery (7248 43P). P and I show the same unit as the rear photo R3.

| Item | What is modelled | Source | Class |
|---|---|---|---|
| System board | 224.3 x 314.4 mm, top at 9.4 mm, 7 screws on copper pads | P, F | SCALED; thickness 1.6 ESTIMATE |
| PowerPC 601 | 304-lead flat pack of 40 mm under a black pin heat sink, 10 x 12 pins | P, I; H names a 66 MHz 601 | SCALED; pins 13 mm high ESTIMATE; the chip's own print is hidden |
| IBM chip 8190655 | 304-lead flat pack, blue lid, bare gold-coloured die | P | SCALED, print as read; lot number left out |
| Large chips | SB82378ZB and IBM 69G2271 (208 leads, 28 mm), NCR 53C810 and PC87312VF (100 leads, 20 x 14) | P | SCALED, leads from the package standards |
| Square J-lead chips | LSI L1B7796, label 65G3912 (68), AMCC S4403B (44), sound chip (68, print hidden), one blank (44), two small 20-lead with labels | P | SCALED |
| Boot flash | 32-lead chip in a socket, label 8184978 REV.BB | P | SCALED |
| Small chips | 25 small-outline chips at their places | P | SCALED; prints as far as legible |
| Regulator heat sink | black extrusion with 2 x 5 fins, one transistor bolted to its web | P | SCALED; height 26 ESTIMATE |
| Oscillator board | small teal board, 30 x 14.5 mm | P | SCALED; height over the board ESTIMATE |
| Coin cell | 20 mm cell in a 24.7 mm holder | P | SCALED |
| Memory sockets, modules | six sockets, six modules: five with 9 chips a side and a buffer, one of an older type | P, D | 133.35 x 25.4 mm SCALED from D; the older type's faces ESTIMATE |
| Cache socket | brown, 137.7 mm, empty: no photo shows the 256 KB cache card of H | P | SCALED |
| Riser socket | 160 mm, three contact fields | P, F | SCALED; height ESTIMATE |
| Box headers | SCSI 2 x 25, diskette 2 x 17, parallel 2 x 13 | P | SCALED |
| Power header | black, 12 blades in one row | P | SCALED; number of blades by the pitch |
| Ports | the closed model's own rows; they come out with the board | P, R3 | SCALED; bodies inside ESTIMATE in height |
| Riser card | 162 x 101 mm, two PCI sockets, three ISA sockets, row of openings along the top | I, V | SCALED; ISA side ESTIMATE |
| Graphics card | Diamond Viper Pro PCI/VP: Weitek Power 9100, blue IBM 8190429, 4 of 8 memory chips, 10 resistor networks, empty 28-pin socket | I | SCALED |
| Ethernet card | 3Com EtherLink III, yellow print, empty 28-pin socket, BNC, AUI, RJ-45 | I | SCALED; the strip under the beam (x -97 to -125) ESTIMATE; numbers left out |
| Beam over the riser | 29 mm wide, rib, two holes and a slot, rail with spring contacts at the rear | I, E | SCALED |
| Drive cages | 149 x 166 and 101 x 116 mm on top, holes, slots, dimples | I, V | SCALED; undersides and feet ESTIMATE |
| Push knob | white, on a bent tab between the cages | I | SCALED |
| Diskette drive, hard disk, CD-ROM drive | bodies behind the closed model's fronts | I, V show the rear edges and tops only | SCALED in place; undersides, bodies in the cage and connector sides ESTIMATE |
| Power supply | 152 x 142 x 90 mm, painted grey, two labels | I, V | SCALED; underside ESTIMATE; serial number and bar digits left out |
| Loudspeaker | oval, on a steel bracket beside the large cage | V | SCALED by the cage; height ESTIMATE |
| Fan, card guides | black fan of 92 mm behind the front vents; three white guides | I, E | SCALED; fan thickness and blade count ESTIMATE |
| Cables | SCSI ribbon to two drives, diskette ribbon, parallel port ribbon, supply leads, yellow lamp lead, fan lead | I, P, V | ends SCALED, runs under the cards ESTIMATE |
| Left out | loudspeaker lead (its plug on the board is drawn), the bundle of spare supply leads, labels on the CD-ROM drive and hard disk, stamped numbers on the cages | I, V | runs or prints not readable in the photos |
| Order of opening | front door, cover, cards, cables, beam and riser, cages, drives, supply, fan, system board, memory | H's index and what blocks what | ESTIMATE |
