# Sun SPARCstation Voyager: what each detail is modelled from

Code: `voyager.py`, `voyager_layout.py`, `voyager_case.py`, `voyager_rear.py`, `voyager_desk.py`, `voyager_art.py`, `voyager_screen.py`, `voyager_live.py`; opened: `voyager_open.py`, `voyager_units.py`, `voyager_boards.py`, `voyager_inlayout.py`, `voyager_inart.py`, `voyager_inprints.py`. Photos and manual pages are private references: nothing from them is in this repo.

**Main reference:** the machine of photo A, with the 12-inch colour panel (its HotJava window is in colour in photo E) and the Sun Compact 1 keyboard. Folder `muut/kuvat/voyager/`:
A = `pleonard-sparcstation-voyager-6319660621.jpg` (whole set), B = `pleonard-voyager-back-6319698215.jpg` (rear, cover off), C = `pleonard-sparcstation-voyager-6320196004.jpg` (front edge),
E = `pleonard-hotjava-6320244962.jpg` (screen), G = `pleonard-invalid-idprom-6319699253.jpg` (corner of the display). Video frames of another unit, folder `massa/ref/video-frames/voyager/`: VR = `case/oikea-kylki-iGglsYH8xeA-03m52s.jpg` (right side), VP = `ports/oikea-kylki-pcmcia-iGglsYH8xeA-03m47s.jpg`, VS = `vents/takakansi-rivat-iGglsYH8xeA-03m49s.jpg`, VT = `case/takaa-viistosti-ylhaalta-iGglsYH8xeA-03m50s.jpg`.
SM = Service Manual 801-3872-12, `ohje-huolto.pdf`, by figure.

How photos were measured: the camera of A was solved from corners of the case at the manual's width and depth (rms 1.4 px); the display's scale then comes from the panel's own 307 mm diagonal (SM table 1-1).
Check: the display's top edge comes out at 344 mm, which is the manual's height for the colour system. The scale of B was checked on the 13W3 socket: screws 47.07 mm apart, standard 47.04.
Other published size: Computer History Museum 102711753, 36.83 x 35.56 x 13.97 cm = 14.5 x 14 x 5.5 in, rounded to half inches; the manual's 14.3 x 13.5 x 5.4 in is used.
MEASURED = printed in the manual or a connector standard; SCALED = measured in a photo or a drawing; ESTIMATE = no source shows it well enough; PENDING n = photo request n.

| Item | Modelled | Source | Status |
|---|---|---|---|
| Unit, outside | 362 x 138 x 344 mm; 213 mm to the top of the rear cover | SM tables A-1, A-3 | MEASURED |
| Base | 45.5 mm high; front half 62.5 mm deep, seam to the door 5 mm from the left end | SM fig. 1-5 (45.4), A | SCALED |
| Slots in the base's top | 34, 7.45 mm apart, y 24-52 mm from the front | A squared up; rear end of the slots from SM fig. 7-9 | SCALED |
| Lip under the front edge | 242 mm long, 5 mm high, running back at an angle | A, C | SCALED |
| Lamp and infrared window | lamp 2.2 x 6 mm, drawn dark; window 30 mm on the front, round the corner, 4.8 mm high | C, A | SCALED |
| "SPARCstation", "Voyager" | 43.5 and 26.8 mm wide, dark violet print | A (places, widths), C (letters of "Voyager": Futura) | SCALED; SPARCstation's letters are those of the SPARCstation 5 badge, A is too blurred to prove more than its length |
| Wings, recess, ribbed face | recess 229 mm wide, 9 mm deep, shelf at 167 mm | SM fig. 7-9, C | SCALED |
| Slots of the ribbed face | 30, 7.6 mm apart, 2.4 mm wide, a cross bar 13 mm above their feet | C, SM fig. 7-9 | SCALED (count +-2) |
| Right cap | to the desk; 53.9 mm deep; diskette slot, card opening with sloping walls and a ledge sunk 4.6 mm | A squared up, SM fig. 7-4, VR | SCALED; depth of the ledge ESTIMATE |
| Rubber plugs of the right cap | two, 12 x 13 mm, flush, a faint line round them, a little glossier than the case | A (both in place), SM fig. 7-4 | SCALED |
| Screw pockets under the plugs | sloping walls, the longest at the bottom, a cross-head screw in a dark hole; hidden until the plug (`capplug`) is taken out | VR, VP: that unit has lost its plugs; SM fig. 7-4 | place and outline SCALED, depth ESTIMATE |
| Diskette flap, card blanks, eject buttons | light flap with a dark slit along its front edge, wider at the top; two light card blanks, bowed, with a raised band; two blue-grey buttons; the cage and drive body behind them are plain blocks (SM fig. 7-4), ESTIMATE, the drive with a real slot; "1 \| 2" above them | VR, VP; A shows the same buttons, blanks and sign | SCALED; depths ESTIMATE |
| Left cap | to the base; recess 94 mm high with four 3.5 mm jacks at 126, 110, 86.5 and 70.5 mm, one rubber plug | SM fig. 1-1, 7-1, 7-3; jack kinds SM appendix B | SCALED from drawings, PENDING 364, 393 |
| Power supply door | takes the whole left end up to the seam behind the cap, mains inlet, arrow and marks | SM fig. 7-1, 6-3; its front edge A | SCALED from drawings; the inlet's two pins after SM fig. 1-1; PENDING 364, 393 |
| Rear cover | 328 mm wide, stands 8 mm above the caps and 11.6 mm behind them; 61 slots, 5.3 mm apart, running over its top edge; light inside | VT (slots counted on the squared-up top), VS (rear face, the slots turning over the edge), VR (fit against the right cap), A | SCALED, count +-1; the foot of the rear face and the fit at the left cap from SM fig. 6-3 only |
| Plate on the rear cover | 46 x 16 mm, plain, in the middle of the width, its lower edge at 180 mm | VT, VS: it spans 8.6 slots about the middle one | SCALED; no print on it can be made out in the frames |
| Port row, left to right from behind | switch, SCSI (50, high density), Ethernet, parallel (26, high density), 13W3, ISDN NT, ISDN TE, serial A (DB25 socket), keyboard (8-pin mini-DIN), DC input | B (dust plugs sit in both ISDN sockets there), SM fig. 1-5 and appendix B | SCALED places, MEASURED connectors |
| DC input's contacts | six small, two large | SM fig. B-1 | shape of the shell from B |
| Port marks | moulded in the case colour over the ports and again on the ledge above | B, SM fig. 1-5 | SCALED |
| Strip under the SCSI port | "SvCd: S240 Ser #:" without a number | B | SCALED |
| Display, outside | 334 x 270 x 31 mm at the edge, tilted 16.6 degrees, its middle 14 mm left of the hinge's | A; the offset also in B | SCALED |
| Curved back of the display | bows out 8 mm in the middle | SM fig. 1-2, 6-3 show the curve | ESTIMATE of its height |
| Picture | 245.6 x 184.2 mm, 1024 x 768, drawn for this model after A and E | SM table 1-1 (307 mm) | MEASURED size |
| Hinge | barrel 245 mm long in five lengths, joints at x 92, 6.5, -12.7 and -95.6 mm, rounded ends; its left end lies behind the front cover's strip | B (seen from behind at 0.9 m) and VT give the same joints and 251-257 mm over the ends; shortened to fit the pocket of SM fig. 7-9 | SCALED +-5; 22 mm thickness from VR |
| Soft stop over the hinge, plugs in the display's back | 14 x 4.4 mm; four round ones, 10.4 mm, brown | B, VS, VT | SCALED; that all four corners have plugs: SM fig. 11-2 |
| Display mark | diamond 15 mm, 42 mm from the left edge | A | SCALED |
| Case and base colours | #c4beb0 and #97949d, unchanged | base against cap on faces turned the same way, linear RGB: model 0.56 0.58 0.78, VR 0.53 0.57 0.82, A 0.66 0.59 0.71 | SCALED, between the two |
| Carrying handle | none | no photo or drawing shows one | - |
| Keyboard | Sun Compact 1, UNIX layout, 392 mm over the bowed ends, 144.5 mm deep, case 19.5 mm thick with a seam, sloping 6.3 degrees | A: pose solved from ten key corners (rms 1 px), case corners read in that frame; SM fig. 3-3 draws the PC layout | SCALED, +-4 mm |
| Two legs under the keyboard's rear | A shows the rear standing clear of the table | that it stands up SCALED; shape and place of the legs ESTIMATE, PENDING 365, 394 |
| Keys | main block 19.05 mm; function row and both side blocks 15.9 mm; light power key; calculator legends on the front of 16 keys | A | SCALED; the 16 small characters ESTIMATE, PENDING 365 |
| Not a Type 5 | no number pad, Num Lock and Alt Graph in the main block, 7.25-unit space bar, narrower side keys; only the four icons of the media keys are taken from `sun.py` | A against `sun.type5_keys` | - |
| Mouse | 65 x 99 mm, highest at the back and falling to the buttons, three buttons 21.5 mm apart, two-tone with a seam | A squared up | SCALED; height ESTIMATE |
| Cords | keyboard cord to the keyboard port, mouse cord to the keyboard, mains cord to the door | A, SM fig. 6-3 | routes ESTIMATE; plugs in the keyboard's rear edge ESTIMATE (A shows a cord there, no plug), PENDING 365, 394 |

## Lamps and parts that open

Code: `voyager_live.py`.

| Lamp or part | Place and unlit look | Meaning and lit colour | Status |
|---|---|---|---|
| `lamp_power` | upper half of the upright lens left of the infrared window. It was drawn lit before; dark now, like its lower half: the lens is a dark mark in the video frame `logos/etulogo-ja-jalusta` | SM page 20 and fig. 3-2: stays lit while the system runs normally. C shows it lit yellow-green in its upper half | place, lit look, meaning: photo + document; shade of the dark lens ESTIMATE |
| `lamp_caps`, `lamp_num`, `lamp_scroll`, `lamp_compose` | a round lens in each of the four keys, dark when unlit: A shows the dots above the legends of Num Lock, Compose, Caps Lock and Scroll Lock | SM fig. 3-3 and table 3-1 name these four lamps of the Compact 1; Caps Lock flashes during the start-up test | place: photo + document; lit colour green ESTIMATE, no photo of a lit one |
| No other lamp | SM names no lamp for the disk, the diskette, the battery, the display or the card slots, and no photo shows one. The lamp in its fault table sits on the power supply, behind the door | | document + photo |
| `flap_fd0` | the light strip between the dark slits in the right cap: VR, VP | swings in about its rear edge: the slit is open along the whole front edge, but at the rear edge only near the two ends | flap and slits: photo; hinge side concluded from the slits; angle 82 degrees, time, thickness 1.4 mm, dark lip behind the front slit and the rails inside ESTIMATE |
| No eject button for the diskette | none in VR, VP or A | | photo + document: SM table B-14 has a line "Eject" from the computer to the drive, so the flap itself is clicked |
| `button_card_0`, `button_card_1` | the two blue-grey buttons over the card slots 1 and 2: VR, VP, A | push out a PCMCIA card; here they only go in, the slots hold blanks | photo; travel of 3 mm ESTIMATE |

The diskette slot between the slits is 86 mm long, scaled from photos, where a diskette is 90 mm wide: the outline in the cap is about 4 mm short. It is left as it was.

## Inside

Code: `voyager_open.py`. Short names: OS-nn = photos of an opened Voyager at https://oldsilicon.com/workstations/sparcstation-voyager/ (private reference, licence not stated); SM = service manual 801-3872-12; JF = Sun's "Just the Facts" for the Voyager.
OS-04 is square-on from behind: 0.217 mm a pixel at a width of 1800; OS-23 is square-on from the front: 0.1663 mm a pixel in the crop used. Both are fitted to the closed model's case.

| Item | Modelled | Source | Status |
|---|---|---|---|
| Order of the steps, screws, clips | power supply, end caps, rear cover, display, front cover, bottom covers, disk, diskette drive, memory, converter, CPU board, small boards | SM chapters 7 to 10 | document; the ways the parts travel and where they lie are chosen for the display |
| Battery pack | none as a part: it uses the same tunnel as the power supply, and the closed model has the supply | SM fig. 6-4, 6-5 | document |
| Chassis | upright wall, tunnel with slots, three copper springs, pins | OS-23, OS-26 | front SCALED; depths, folds, hole sizes ESTIMATE |
| CPU board | outline, chips, connectors, labels without dates and serial numbers | OS-04 | places SCALED; heights, edge connector, tracks, smallest parts, solder side ESTIMATE |
| Processor | microSPARC-II, violet ceramic with black lid | OS-04; 60 MHz: JF | SCALED |
| Memory card, its holder | 85.6 x 54 mm, 16 MB; up to 80 MB with two cards | OS-04; JF | SCALED |
| DC/DC converter | board, plug, coloured leads | OS-04 | front SCALED; its other side ESTIMATE |
| Card cage | tin box with copper springs | OS-04, closed model's slots | SCALED; inside ESTIMATE |
| Video board | outline, violet drawing chip, Bt445, memory chips, two sockets of the flex cable | OS-23 | places SCALED; heights, tracks, solder side ESTIMATE |
| Flex cable | shape and copper run | OS-23, OS-38, OS-07 | SCALED; its lower end ESTIMATE |
| Speaker | octagonal, clipped to the wall | OS-23 | SCALED; depth and run of its leads ESTIMATE |
| Hard disk | 2.5 inch, 340 MB, Toshiba, with ribbon cable and pull tab | OS-23, OS-05, OS-38; SM parts list | size of the kind of disk; label simplified |
| Diskette drive | steel case, blank label | OS-23 | outline SCALED; depth ESTIMATE; the cable's hidden run is left out |
| Power supply | aluminium case with holes, violet ends, ring, label's wording | OS-03, OS-21, OS-22 | SCALED; contact plate ESTIMATE |
| Foot of the display | plate, plug, two captive screws, label | OS-11 | by eye; the plug's place ESTIMATE |
| I/O board | ports from the closed model, brown socket for the CPU board | OS-04, OS-26 show its edge only | layout and socket's height ESTIMATE |
| Infrared board | three clear lamps, black receiver, short cable | OS-23, OS-38 | outline and small parts ESTIMATE |

## Views that match a photo
| view | photo |
|---|---|
| ref_a | A |
| ref_b | B (there the rear cover is off) |
| ref_c | C |
| ref_63 | SM fig. 6-3 |
| kyl_v | VR (near it, not solved) |
| ylareuna | VT (near it, not solved) |
| ref_79 | SM fig. 1-1, 7-9 (the display hidden) |
