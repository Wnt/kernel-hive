# Sun Ultra 80: sources

Photos are private references, named here by path only.

| Item | Modelled | Source | Status |
|---|---|---|---|
| Lower bezel | pale blue-grey, four short curved intakes with fine seams, arched foot | `muut/kuvat/ultra80/kasikirja-U80_front_zoom.jpg`; side profile from `kasikirja-U80_left_zoom.jpg` | SCALED; depth of the hollow round the drive panel ESTIMATE |
| Drive panel | grey-white, 169 x 183 mm, two 5.25 in blanks and one 3.5 in blank, power button | same | SCALED |
| Badge | ULTRA 80 elite, brush lettering, 52 x 14.6 mm | same, about 150 px wide | place and colours SCALED; lettering ESTIMATE; "3D" in the red box is not legible in the photo and rests on the picture team's reading |
| UltraSPARC Driven mark | 24 x 11 mm | same | SCALED, small print ESTIMATE |
| Keyboard socket | 8-way mini-DIN, no USB | `kasikirja-U80_rear_zoom.jpg`, manual p. 34 | SCALED |
| Ethernet | RJ45, "TP" | same | SCALED |
| Upper and lower rear vent | 11 and 16 rows of 6.8 mm holes | same, counted | SCALED |
| Slots 2-6 | plain covers | Sun's photo shows three open slots, an Ethernet card and a SCSI card there; plain covers are our choice | ESTIMATE |
| Label | part number 600-5948-05, no serial number | same | SCALED |
| Desk set | Type 6 keyboard, Crossbow mouse, 21 in monitor | service manual, table 1-1 | document |
| Enclosure without feet | 445 mm high, 254 wide, 602 deep over bezel and lock strip | Ultra 80 service manual 805-6618-11, PDF p. 206 (445 x 254 x 602; "17.50 in"); Blade 1000 manual 816-3217-10, PDF p. 241 (452 x 254 x 602) | MEASURED (documents) |
| Feet | five, 6.5 mm showing; 451.5 mm in all | manual drawings "Chassis Foot"; reading Sun's 445 and 452 as without and with feet is ours | ESTIMATE |
| Shared chassis | rear sheet, supply plate, covers and feet are one code for both | no Sun document says so. Rear photos scaled on the inlet: vent field 931 / 936 px, slot stack 381 / 380 px, screws, handle, SCSI within 0.6 %; open-side ratio 1.246 / 1.253 | SCALED |
| Right cover | 30 louvres, pale blades on the flat part, dark tapering slots up the step | `ref/uudet/blade1000/open/_commons/Sun_Blade_1000.jpg` (also for the Ultra 80, whose own side was not found) | SCALED |
| Left cover | 30 louvres over 130 mm, two press points, relief Sun logo | manual drawings of the side panel removal | louvre count and logo place ESTIMATE; PENDING: request 375 |
| Lock strip, lock | 27 x 18 mm strip, square plate with oval key slot | rear photo | SCALED; depth ESTIMATE |
| Supply plate vents | 15, 23 and 15 rows of 4.4 mm holes | rear photo, rows counted | SCALED |
| Handle | 7.4 mm rod, 150 mm between feet | rear photo; reach of 40 mm | SCALED; reach ESTIMATE |
| Mains inlet | C14 on its end, middle pin to the left seen from behind | rear photo; size from IEC 60320 | SCALED |
| Rating | 100-120V 9A AC, 200-240V 4A AC, 47-63Hz 875W, pressed | rear photo | SCALED |
| Serial A, B; parallel | DB-25 female on end | rear photo; pins from the connector standard | SCALED |
| SCSI | 68-way, on end | rear photo, manual figure of the rear | SCALED |
| Audio module | four 3.5 mm jacks, air holes | rear photo | SCALED |
| Graphics card | mini-DIN stereo and 13W3 | rear photo | SCALED |
| Underside | pan, two round openings, places of the feet | manual drawings only | ESTIMATE |
| Monitor | Sun 365-1399 (Sony GDM-5410), 501 x 498 x 498 mm, picture 388 x 291 mm | `ref/uudet/sunoheis/open/naytto-gdm5410-huolto-ohje-s1.jpg`; front, side and rear photos `muut/kuvat/sunoheis/naytto-prem-365-1399_*.jpg` | MEASURED; form SCALED |
| Tube | flat FD Trinitron, radius 20 m | manual names the tube only | ESTIMATE |
| Monitor buttons | reset, input + 2 lamps, power in the middle, brightness, menu, contrast, ASC | `naytto-gdm5410-ohje-s4.jpg` (manual page 5) | order MEASURED; drawing of the signs and sizes SCALED/ESTIMATE |
| Monitor lead | fixed 13W3 lead from the middle of the rear, ferrite core near the plug; mains at the left | same page | place SCALED; core size and routing ESTIMATE. The second input (HD15) is under the cover and is not modelled |
| Keyboard | Type 6, US UNIX layout, 19.05 mm pitch, Sun logo 35 mm wide | `muut/kuvat/sunoheis/type6-xah-*.jpg`, `type6-dex-835497.jpg` | SCALED; side profile, rear and underside ESTIMATE; PENDING: request 379 |
| Mouse | three-button Crossbow, 118 x 64 mm | `type6-dex-835497.jpg` | shape SCALED; size and underside ESTIMATE; PENDING: request 378 |

## View | photo

| View | Photo |
|---|---|
| ref_edesta | `muut/kuvat/ultra80/kasikirja-U80_front_zoom.jpg` |
| ref_merkki | the same, upper half |
| ref_takaa | `muut/kuvat/ultra80/kasikirja-U80_rear_zoom.jpg` |
| ref_portit | the same, middle |
| ref_viisto | `ref/uudet/blade1000/open/_commons/Sun_Blade_1000.jpg` |
| ref_vasen | `muut/kuvat/ultra80/kasikirja-U80_left_zoom.jpg` (outline only, the photo is with the cover off) |
| ref_naytto_edesta, _sivu, _takaa | `muut/kuvat/sunoheis/naytto-prem-365-1399_front.jpg`, `_side.jpg`, `_rear.jpg` |
| ref_nappaimet | `muut/kuvat/sunoheis/type6-dex-835497.jpg` |
| ref_numerot | `muut/kuvat/sunoheis/type6-xah-right.jpg` |

## Inside

Drawn by `ultra80_open.py` (parts, steps, motions), `ultra80_frame.py` and `ultra80_frame_art.py` (chassis, power supply, cages, drives,
fans, speaker: shared with the Sun Blade 1000), `ultra80_boards.py` (boards and what is shaped round them), `ultra80_layout.py` (places of
the chips), `ultra80_inart.py` (atlas). Main sources: `muut/kuvat/ultra80/kasikirja-U80_left_zoom.jpg` (Sun's photo of the open machine,
straight on), `piirros-kasikirja-U80_left_callout.gif` (names) and `ohje-huolto.pdf` (service manual: parts, order of removal).
Bare parts: `muut/kuvat/ultra80-osat/`. Frames of two videos of opened machines, `massa/ref/video-frames/ultra80/` (sources in its `LAHTEET.md`): one is an "expert" version, its card and badge were not used.

| Part | What | Source | Status |
|---|---|---|---|
| Chassis | partition, floor, perforated front, slot tabs | Sun's photo, manual drawings | SCALED; sheets behind the power supply and the exact outline of the partition ESTIMATE |
| Main board | 292 x 416 mm, chips, slots, sockets, rear connectors | `emolevy-hj-1.jpg`, squared up; figures `emolevy-kasikirja-1/2.gif` | SCALED; words on chips only where read; small parts by density; solder side ESTIMATE, PENDING: request 442. The revision could not be read on the photo, the manual's part list gives 501-5168 |
| Memory riser | eight sockets, eight capacitors, two green brackets with captive screws | `muistinousu-ft-1/2.png`, `muistinousu-hj-1.jpg` | SCALED |
| Memory modules | sixteen, chips on one face | the riser's photos, Sun's photo | SEEN; label with bars and the part number of the manual; back plain |
| Processor modules | cream cover with two slits, black heat sinks on both sides, levers | `suoritin-ft5539-1/2/3.png`, chips `suoritin-kasikirja-1.gif` | SCALED; the cover's label, the sinks' printing and the screws of the solder side left out |
| Shroud and air guide | purple plastic, shelf and floor with oval openings | Sun's photo from the side, `suoritinkehikko`, `auki-ylaosa` | SCALED from the side; size of the ovals and depth ESTIMATE |
| Access panel, inside | steel sheet, pressed field, mesh, foam pads, service label | `kylkilevy-sisapuoli` | SCALED; lowest fifth is hidden in the frame, ESTIMATE; the label's layout follows the frame, its drawings are simplified, words left out |
| Galvanised steel | bare grey sheets of the chassis | `auki-*` frames, Sun's photo | SEEN |
| Floor label | name of the chassis, bars | `auki-suoraan` | SEEN; serial number and date left out |
| DC-to-DC converter | bracket, fan, two boards, two plugs | `dcmuunnin-ft-1/2.jpg`, Sun's photo | SCALED; chips of the upper board by eye; coils and parts between the boards ESTIMATE |
| Fans and bracket | 120 mm, round ring in front, square flange and sticker towards the boards | `tuuletin-ft-1/2/3.jpg`, Sun's photo | SCALED; date code left out |
| Drive bay and disk | two cells, green torque tool, one disk in the lower cell | Sun's photo | SCALED; SCSI board behind the disks and the disk's underside ESTIMATE |
| CD-ROM and diskette drive | in the peripheral cage | Sun's photo (cage), manual (places) | cage SCALED; drives ESTIMATE. The closed model shows blank covers in front of them |
| Elite3D graphics | two boards in slots 1 and 2 | edges in Sun's photo, bracket of the closed model | outline SCALED; faces ESTIMATE; PENDING: request 440 |
| Audio module | slot 0 | bracket of the closed model, manual | face ESTIMATE; PENDING: request 441 |
| Power supply | 300-1357, 670 W: outlet of the leads, two fan grilles, label on top | `blade1000-osat/virtalahde-ft-1/2/3.jpg` (the same part number as in the Ultra 80 manual's list) | front end and label SCALED; the clear cover round the leads is left out; inside ESTIMATE |
| Loudspeaker | stays in the chassis | Sun's photo, manual | place SCALED; depth ESTIMATE |
| Power leads | thick bundle of red, orange, brown and black over the memory to J4107, red and white to J4106 | Sun's photo | colours and route in front of the board's sheet SEEN; number of wires, and all behind the sheet, ESTIMATE |
| Leads | drive cable in clear film, power and lamp leads, disk cable | Sun's photo | SEEN in front of the partition; the blue leads end in a plug at the partition and the disk cable's way is ESTIMATE |

Left out on purpose: serial numbers, date codes and owners' labels seen in the photos.
