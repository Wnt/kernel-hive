# Sun SPARCstation Voyager: what each detail is modelled from

Code: `voyager.py`, `voyager_layout.py`, `voyager_case.py`, `voyager_rear.py`, `voyager_desk.py`, `voyager_art.py`, `voyager_screen.py`. Photos and manual pages are private references: nothing from them is in this repo.

**Main reference:** the machine of photo A, with the 12-inch colour panel (its HotJava window is in colour in photo E) and the Sun Compact 1 keyboard. Folder `muut/kuvat/voyager/`:
A = `pleonard-sparcstation-voyager-6319660621.jpg` (whole set), B = `pleonard-voyager-back-6319698215.jpg` (rear, cover off), C = `pleonard-sparcstation-voyager-6320196004.jpg` (front edge),
E = `pleonard-hotjava-6320244962.jpg` (screen), G = `pleonard-invalid-idprom-6319699253.jpg` (corner of the display). SM = Service Manual 801-3872-12, `ohje-huolto.pdf`, by figure.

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
| Lamp and infrared window | lamp 2.2 x 6 mm, upper half lit; window 30 mm on the front, round the corner, 4.8 mm high | C, A | SCALED |
| "SPARCstation", "Voyager" | 43.5 and 26.8 mm wide, dark violet print | A (places, widths), C (letters of "Voyager": Futura) | SCALED; SPARCstation's letters are those of the SPARCstation 5 badge, A is too blurred to prove more than its length |
| Wings, recess, ribbed face | recess 229 mm wide, 9 mm deep, shelf at 167 mm | SM fig. 7-9, C | SCALED |
| Slots of the ribbed face | 30, 7.6 mm apart, 2.4 mm wide, a cross bar 13 mm above their feet | C, SM fig. 7-9 | SCALED (count +-2) |
| Right cap | to the desk; 53.9 mm deep; floppy slot, card opening, two square rubber plugs | A squared up, SM fig. 7-4 | SCALED; card slots inside the opening ESTIMATE, PENDING 364, 393 (the owner's card is left out) |
| Left cap | to the base; recess 94 mm high with four 3.5 mm jacks at 126, 110, 86.5 and 70.5 mm, one rubber plug | SM fig. 1-1, 7-1, 7-3; jack kinds SM appendix B | SCALED from drawings, PENDING 364, 393 |
| Power supply door | takes the whole left end up to the seam behind the cap, mains inlet, arrow and marks | SM fig. 7-1, 6-3; its front edge A | SCALED from drawings; the inlet's two pins after SM fig. 1-1; PENDING 364, 393 |
| Rear cover | 328 mm wide, stands 8 mm above the caps, slots 5.25 mm apart running over its top edge | A (top, right end), SM fig. 6-3 (rear) | SCALED; the rear face itself PENDING 363, 393 |
| Small framed plate on the rear cover | 54 x 12.5 mm, blank | SM fig. 6-3, 11-2 | SCALED from drawings; what it carries PENDING 363, 393 |
| Port row, left to right from behind | switch, SCSI (50, high density), Ethernet, parallel (26, high density), 13W3, ISDN NT, ISDN TE, serial A (DB25 socket), keyboard (8-pin mini-DIN), DC input | B (dust plugs sit in both ISDN sockets there), SM fig. 1-5 and appendix B | SCALED places, MEASURED connectors |
| DC input's contacts | six small, two large | SM fig. B-1 | shape of the shell from B |
| Port marks | moulded in the case colour over the ports and again on the ledge above | B, SM fig. 1-5 | SCALED |
| Strip under the SCSI port | "SvCd: S240 Ser #:" without a number | B | SCALED |
| Display, outside | 334 x 270 x 31 mm at the edge, tilted 16.6 degrees, its middle 14 mm left of the hinge's | A; the offset also in B | SCALED |
| Curved back of the display | bows out 8 mm in the middle | SM fig. 1-2, 6-3 show the curve | ESTIMATE of its height |
| Picture | 245.6 x 184.2 mm, 1024 x 768, drawn for this model after A and E | SM table 1-1 (307 mm) | MEASURED size |
| Hinge | barrel 214 mm long in four parts with a small insert | B, SM fig. 1-2 | SCALED; its 24 mm thickness ESTIMATE |
| Display mark | diamond 15 mm, 42 mm from the left edge | A | SCALED |
| Carrying handle | none | no photo or drawing shows one | - |
| Keyboard | Sun Compact 1, UNIX layout, 392 mm over the bowed ends, 144.5 mm deep, case 19.5 mm thick with a seam, sloping 6.3 degrees | A: pose solved from ten key corners (rms 1 px), case corners read in that frame; SM fig. 3-3 draws the PC layout | SCALED, +-4 mm |
| Two legs under the keyboard's rear | A shows the rear standing clear of the table | that it stands up SCALED; shape and place of the legs ESTIMATE, PENDING 365, 394 |
| Keys | main block 19.05 mm; function row and both side blocks 15.9 mm; light power key; calculator legends on the front of 16 keys | A | SCALED; the 16 small characters ESTIMATE, PENDING 365 |
| Not a Type 5 | no number pad, Num Lock and Alt Graph in the main block, 7.25-unit space bar, narrower side keys; only the four icons of the media keys are taken from `sun.py` | A against `sun.type5_keys` | - |
| Mouse | 65 x 99 mm, highest at the back and falling to the buttons, three buttons 21.5 mm apart, two-tone with a seam | A squared up | SCALED; height ESTIMATE |
| Cords | keyboard cord to the keyboard port, mouse cord to the keyboard, mains cord to the door | A, SM fig. 6-3 | routes ESTIMATE; plugs in the keyboard's rear edge ESTIMATE (A shows a cord there, no plug), PENDING 365, 394 |

## Views that match a photo
| view | photo |
|---|---|
| ref_a | A |
| ref_b | B (there the rear cover is off) |
| ref_c | C |
| ref_63 | SM fig. 6-3 |
| ref_79 | SM fig. 1-1, 7-9 (the display hidden) |
