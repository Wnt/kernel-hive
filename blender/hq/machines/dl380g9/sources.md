# HP ProLiant DL380 Gen9: sources

MEASURED = stated by the maker or a standard. SCALED = read off a photo squared up over a millimetre grid.
ESTIMATE = judged by eye. PENDING = no photo or figure found yet.

## The unit

One real machine is the model: the front and rear of video `N3AKT2ugl4A`, seen straight on
in `case/taka-suoraan-c-…-02m00s` and `ports/taka-virtalahde-ulkona-…-02m40s`. It has the 2014 HP badge "ProLiant DL380
Gen9", the 8 SFF front without the locking bezel, a universal media bay with DVD drive, VGA and two USB 2.0, a
perforated blank in bay 2, six 146 GB 15K SAS carriers and two drive blanks; at the rear the primary riser with three
empty slots, the punched plate instead of the optional serial port, no secondary riser, no FlexLOM card, one 500 W Flex Slot supply in PS1 and the filler plate in PS2.

Differences from that unit, on purpose:

- All lamps are dark, as in a machine without power; the hall lights them (Lamps and parts that open).
- The front plate's labels with serial numbers, passwords or owners' stickers are left out, and so are the numbers and
  the bar code of the regulatory label.
- The sides, cover and underside do not show in the video. They follow other DL380 Gen9 units, named row by row below.
- No mains lead, as in the other sets: the inlet stays visible.

## Server

| Item | What | Source | Status |
|---|---|---|---|
| Body | 87.3 × 445.4 × 679.4 mm (SFF) | HP user guide, p. 208 | MEASURED |
| Width over the ears | 482.6 mm | EIA-310 19-inch rack | MEASURED |
| Where the 679.4 mm runs | front sheet edge to rear edge of the cover | none says it | ESTIMATE |
| Plate over the serial port's opening | 32.2 × 11.5 mm steel, two rows of seven slots, two screw holes 24.6 mm apart, lips above and below; no port | `case/taka-suoraan-c`; the same plate in `ports/taka-vga-ja-virta` and `case/taka-oikea-virtalahteet` | SCALED |
| Ears stand out from the front sheet | 27 mm | parallax in the oblique photos | ESTIMATE |
| Front: bays, slots, sockets, buttons | positions ± 0.7 mm | `case/taka-suoraan-c`; details `case/etu-oikea-*`, `etu-vasen-*`, `ports/etu-vga-usb-optinen` | SCALED |
| Slot field of the blank | 17 × 16 slots, pitch 6.52 × 3.53 mm | same | SCALED |
| Drive carriers | pitch 16.42 mm, label, lever, ring, maroon button | same, `drives/*` | SCALED |
| Icon in the ring | three short bars, unlit; meaning under Lamps | HP user guide, p. 27 | shape SCALED from `case/etu-oikea-levyt-ja-korva` |
| Ears | stepped column with comb windows (left ear two, one above the other; right ear one long), lever with rolled lip, badge 15.3 × 25.6 mm | left: `case/taka-suoraan-c`, `etu-vasen-ritila`; `case/etu-oikea-hp-kilpi`, `etu-oikea-levyt-ja-korva`, `etu-vasen-korva` | SCALED, depth ESTIMATE |
| Badge and HP mark | HP disc over three lines | `case/etu-oikea-hp-kilpi`; mark traced from `monitor/e-sarja-etu-suoraan` | SCALED; the Futura letters are drawn stroke by stroke after the photos |
| Rear: all openings, legends, screws | positions ± 0.7 mm | `case/taka-suoraan-c`, `ports/taka-virtalahde-ulkona`, `ports/taka-verkko-*`, `ports/taka-usb-lahelta` | SCALED |
| Arrows of the legends | iLO left, port 1 right, port 4 left; slots 1 and 4 up and right, the others right | `ports/taka-vga-ja-virta`, `case/taka-suoraan-c` | SCALED |
| Depth of the rear planes | 12-20 mm behind the cover's edge | `case/taka-viisto-*`, `taka-hyva-valo` | ESTIMATE |
| VGA, RJ-45, USB A, C14 | shell and opening sizes | DIN 41652, ISO 8877, USB, IEC 60320 | MEASURED |
| RJ-45 contacts, lamps | latch upwards, lamps in the upper corners | `ports/taka-verkko-ilo-vga` | SCALED |
| Supply: fan, hub label, handle, latch, inlet | 500 W, 94 % | `ports/taka-virtalahde-ulkona`, `internals/virtalahteet-kolme-mallia` | SCALED, fan blades ESTIMATE |
| Supply's latch: steel strip with maroon cap, 15 mm out | | `internals/virtalahteet-kolme-mallia` from above, `ports/taka-vga-ja-virta` | SCALED |
| Hook-and-loop strap rolled round the handle | 15 mm wide, matt | `case/taka-suoraan-c` | SCALED, how far it stands out ESTIMATE |
| Cover, latch, labels, rivets | front plate 108 mm, latch 25 × 74 mm | `case/kansi-ylhaalta`, `kansi-salpa`, `kansi-etuviisto` | SCALED |
| Side vents, rail studs, regulatory label | positions | `case/kylki-ja-tyyppikilpi`, `takakulma-kyljen-ritila`, `kylki-ja-kiskon-tapit` | SCALED |
| Regulatory label | places, English and Nordic lines, approval marks; 105 × 44 mm | `case/kylki-ja-tyyppikilpi`; maker's name in capitals from the HP-era unit in `case/kylki-kisko-kiinni` | SCALED |
| Small Chinese lines of that label | the standard wording that fits what can be made out | same | ESTIMATE |
| Pressed ribs, ringed stud, holes near the front | ribs 68 mm long either side of the first stud | `case/kylki-ja-kiskon-tapit` | SCALED |
| Underside | rows of pressed bars in the front part, two joints | `case/kylki-ja-kiskon-tapit`, front 300 mm squared up from the oblique view | SCALED ± 5 mm; the rear part hidden there, plain: ESTIMATE |

## Lamps and parts that open

Code: `live.py`. UG is HP's user guide `ohje-user-guide.pdf`: p. 10 front, p. 17 and 18 rear, p. 27 disks. Greens are read from
`case/etu-oikea-levyt-ja-korva` (power button and disk signs lit, the rest unlit and grey).

| Lamp | Place | Meaning | Colour when lit |
|---|---|---|---|
| `lamp_power` | the power button | UG: green on, amber standby | green, photo; amber UG |
| `lamp_health_power` | under the pulse sign | UG: green normal, amber degraded, red critical; lit as long as the machine is on and well | green, UG |
| `lamp_net` | under the network sign | UG: green link, flashing with traffic | green, UG |
| `lamp_uid` | the UID button in front and the UID lamp at the rear, one lamp in two places | UG: the unit is being identified | blue, UG |
| `lamp_disk_0_power` to `_5_power` | three bars in the ring of each carrier | UG "Drive status": green, the drive belongs to a logical drive | green, photo |
| `lamp_hd_0` to `_5` | the ring round them, four sectors | UG "Activity ring": turning green, drive activity | green, UG; the turning is not shown |
| `lamp_supply` | above the inlet of PS1 | UG: supply working | green, UG; unlit lens dark green, `liittimet-takaa-psu-sarja.jpg` |
| `lamp_nic_link_0` to `_3`, `lamp_nic_active_0` to `_3` | over the network sockets 1 to 4, seen from behind left link, right activity | UG p. 17, items 2 and 3 | green, UG; unlit lenses dark green, `liittimet-takaa-nic-ilo-vga.jpg` |
| `lamp_ilo_link`, `lamp_ilo_active` | over the iLO socket | as the others | ESTIMATE: UG names them for the network ports only |
| `lamp_cd` | window in the DVD drive's front | drive at work | green, ESTIMATE |
| `lamp_monitor` | right of the monitor's power sign, where `e232-etu` shows a faint mark | display on | white, ESTIMATE, as in `h500/sources.md` |
| `lamp_num`, `lamp_caps`, `lamp_scroll` | keyboard, under 1, A and the arrow | lock keys | green, ESTIMATE |

UG also names a blue "Locate" light beside the lever and a white "Do not remove" sign in the release button of each carrier. Neither shows in any photo when dark, so they are left
out. There is no Systems Insight Display on this unit. No network cable stands in the sockets, so their lamps stay dark.

| Part | How it opens | Source |
|---|---|---|
| `tray_cd` | the front of the slim DVD drive with its key and lamp window comes out 130 mm with the tray, disc hollow 121 mm, spindle and laser on the tray | front `ports/etu-vga-usb-optinen`; no photo of it open: inside, length and time ESTIMATE after slim drives of its kind |

The lamp sits in the drawer and comes out with it. The disks stay in: pulling one is a technician's work.

## Inside

Photos of loose parts are in `muut/kuvat/dl380g9-osat/`, video frames in `videot/tulokset/dl380g9/internals/`. The closed model's own unit is never seen open. The set-up is that of another
DL380 Gen9, video `pqWexa-8UHk` (frames 10m50s with the air baffle, 11m30s with the fans out): two processors, two memory modules, P440ar controller. Its secondary riser and FlexLOM card are left out, as the closed model has neither.

| Item | Modelled | Source | Status |
|---|---|---|---|
| System board | outline, sockets, slots, chips, coils, capacitors, connectors | `emolevy-cpum-729842.jpg`, board 729842 / 843307-001, scaled by the rear sockets | places SCALED, heights ESTIMATE |
| Smallest parts, tracks, solder side | drawn by lot | none legible | ESTIMATE |
| Processor sockets | load plate, levers, contact field with a bare middle | `emolevy-alta-1`, `-2`, board photo | by eye; the window is as large as the processor, so that it lifts out without opening the plate |
| Processors | two Intel Xeon E5 | sockets and coolers in the frames | model number left out, underside ESTIMATE |
| Coolers | fins, four spring screws, 777290-001 | `jaahdytin-1.jpg`, frame 11m30s | outline SCALED; height 51 mm and underside ESTIMATE |
| Memory | two DDR4 modules, slot 12-A of each processor | frame 11m30s; HP's population order | places SCALED, label and chips ESTIMATE |
| Disk controller | Smart Array P440ar | `p440ar-1` to `-4` | SCALED |
| Air baffle | clear sheet, slot letters, blue grips | frame 10m50s | outline SCALED, walls and heights ESTIMATE |
| Fans and cage | six fans, number strip, blue grips | `tuuletin-1` to `-6`, frame 10m50s | SCALED, depth ESTIMATE |
| Disk backplane | eight SAS sockets, 777279-001 | `taustalevy-8sff.jpg` | SCALED, rear details ESTIMATE |
| Disks | carriers from the closed model | `drives/*` | label and circuit board ESTIMATE, no serial number |
| Primary riser | three slots, bracket, warning labels, 777281-001 | `riser-ecs.jpg`, frame 10m50s | SCALED |
| Power supply | 500 W Flex Slot, HSTNS-PL40 | `psu500-1` to `-5` | SCALED; serial number and date left out |
| Media bay and DVD drive | steel box, slim drive | `mediapaikka-*.jpg` | box by eye; drive body, labels and control panel board ESTIMATE |
| Smart Storage Battery | black bar with blue grip and lead | frame 11m30s | place SCALED; printed rating and size ESTIMATE |
| Cables | disks, front panel, battery | frames 10m50s and 11m30s | visible runs by eye, hidden runs ESTIMATE |
| Service label inside the cover | two panels, warning strips | `logos/kannen-sisapuolen-tarra-09WBiXEHZJg-11m00s.jpg` | layout by eye, small text simplified, place on the cover ESTIMATE |
| Bare sheet metal | mid grey zinc with a sheen, same in the closed and open models; the rear wall is paler and less mirror-like, as `ports/taka-*` show it as pale as the cover | frames 10m50s and 11m30s; `ports/taka-verkko-*`, `ports/taka-vga-*` | colour and gloss by eye |
| Case floor | plain sheet | no photo of the bare floor | ESTIMATE |
| Order of taking apart | ten steps | HP's DL380 Gen9 maintenance and service guide | document; length of the moves chosen for the display |

Compared by eye with a photo: straight down with the cover off (frame 10m50s) and with fans and baffle out (frame 11m30s).

## Desk mates

| Item | What | Source | Status |
|---|---|---|---|
| Monitor | HP EliteDisplay E232, head 549.3 × 336.9 × 49.6 mm, foot depth 189 mm, tilt, 150 mm lift | BT Business Direct product sheet; the photo packet's notes give the same | MEASURED |
| Picture | 509.2 × 286.4 mm, 16:9; the 4:3 museum picture stands at full height, 381.9 mm wide, panel dark either side | product sheet, screen file 1024 × 768 | MEASURED |
| Bezel, mark, legends | mark 15.5 mm, keys lower right | `e232-alakehys`, `e232-etu`; an E240 of the same family in `e-sarja-etu-suoraan` | SCALED |
| Back, vent, mount, recess, stand | | `e232-taka`, `e232-kylki`, `e232-takakulma`, `e232-liitinsyvennys` | SCALED from oblique views |
| Curve of the back, lean of the column | | same | ESTIMATE |
| Foot | silver plate bowed 4 mm over a dark pad | `e232-taka`, `e232-kylki` | SCALED, rise ESTIMATE |
| Order of the downward sockets; the two USB in the side pocket | power, DisplayPort, HDMI, VGA, USB | kinds from the product sheet; no photo looks into the recess | PENDING |
| Keyboard | HP KU-0316, USB, 455 × 158 mm | `ku-0316-ylhaalta-*`, `-viisto`; key pitch 19.05 mm | SCALED, height ESTIMATE |
| Key legends | US layout | photos show Arabic and Spanish boards; words and places taken from those | ESTIMATE |
| Notice under the page keys | English wording | translated from the Spanish board | ESTIMATE |
| Keyboard's age | of the HP dc5800 era, older than the server | packet notes | known, kept: the fitting KU-1156 has no photo |
| Mouse | black HP business mouse with the round mark | `hp-myohempi-hiiri-*`; model number not confirmed | shape SCALED, 115 × 62 × 37 mm ESTIMATE |

Leads: VGA from the server to the monitor through the hole of the stand, keyboard to the lower rear USB 3.0 socket, mouse
to the left front USB 2.0 socket. Rails are not fitted.
