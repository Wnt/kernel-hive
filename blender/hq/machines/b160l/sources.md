# HP Visualize B160L: what the picture tube is modelled from

Method: the edges of the picture and of the bezel's opening were traced to a fraction of a pixel in each photo and a camera
plus a curved face were fitted to them together. Seller photos and video frames are private references, named here by path only.

| Item | Modelled | Source | Status |
|---|---|---|---|
| Tube type | 20 in Trinitron: curved sideways only | badge A4033A in `posters/hpuxvue/gallery/02-hp-hp9000-b180-workstation-34.webp`; the control strip is the one on Sony's GDM-17E11; both upright edges of the picture are straight there within half a pixel in 490 to 600 | photo; Sony as the maker is inferred |
| Radius of the glass | 1500 mm sideways, flat top to bottom (was 4666 mm both ways) | the same oblique photo, camera 13 degrees above and 24 aside: five lines of the picture fit 1700 to 1800 mm (1300 to 2400 possible), the opening's edges 1190 mm | SCALED; the value between the two is an ESTIMATE |
| Depth of the middle of the glass | 7 mm behind the bezel's face | same photo | ESTIMATE |
| Picture | 386 x 289.5 mm in a 408 x 308 mm opening | same photo: 94 % of the opening's height, a wider dark border at the sides because that picture is 5:4; ours is 4:3 | SCALED |
| Unlit phosphor | #1c2120 | dark border in the same photo, #191d1e to #1e2422 | SCALED |

## System unit: what changed when it was made to open

`c..` = `massa/ref/hp-visualize-b160l/c...jpg`: a B180L, as its badge in c04 and the folder's SOURCES.md say; `B132L` = frames of
video hBn5U5xAd3Y, `B180L` = frames of P79zeH299dA, both in `massa/ref/video-frames/b160l`; `ebay 126075050753` = a B180L in
`massa/ref/ebay-2026-12-22/hp-visualize-b180l`. No photo of a B160L itself is at hand. The sister models prove the chassis; what
belongs to the B160L alone is taken from HP's own guides for the whole series: `owners` = b1xx-owners.pdf, `service` =
b1xx-service.pdf; page numbers are those of the PDF.

| Item | Modelled | Source | Status |
|---|---|---|---|
| Case | hollow: folded cover 1.6 mm, front moulding 2.6 mm, rim round the open rear; the tray's rear plate closes it with a thin joint | B132L 12m45s, 12m55s, 13m05s | outline MEASURED before; thickness ESTIMATE |
| Narrow SCSI and a blank plate in the wide place | 50-contact socket, plate with two screws (was a 68-contact socket with an orange "Ultra Wide" flag) | owners p. 179, Figure 66 draws the blank plate; pp. 23, 130 and 177 to 179: the wide controller is an option; Ultra Wide belongs to the B132L+ and B180L (service p. 32). Pressed shape of the plate: B132L 12m40s | document; shape SCALED |
| Network socket | steel housing as before, without the "10BT/100BTX" label | owners p. 24: 100BaseT on the B132L+ and B180L only; housing c74 | document |
| Option slots | both empty, two plain pressed covers | owners p. 28, Figure 2; c74, c85. The two-socket card seen in the B132L is left out | document |
| Floppy opening | grey blank between two squares in the case colour, no drive | c44, c75; the front drawing in the service guide (p. 28) shows a floppy drive there, so one could be fitted | SCALED |

## Inside

| Item | Modelled | Source | Status |
|---|---|---|---|
| Order of removal | thumbscrews, case, tray cover, drives, storage tray, retainers, system board, modules, fans, supply | five drawings on the label of the tray's cover (B132L 12m55s, B180L 00m05s); b1xx-service.pdf | document |
| Main tray | sheet with rows of 24 mm holes at 33 mm pitch, low lips, keyhole studs | c85, c90; B132L 13m20s | SCALED; thickness and lips ESTIMATE |
| Storage tray | 170 x 420 mm, right wall steps in 35 mm for the cables, floor climbs over the port sheet, 60 mm fan under the disk | B132L 14m05s; B180L 00m05s, 00m15s | SCALED by the 101.6 x 146 mm disk; heights ESTIMATE |
| Tray cover and its label | 171 x 418 mm; five redrawn pictograms with their headings | B132L 12m55s, 13m20s; B180L 00m05s | SCALED; the small drawings are simplified |
| CD-ROM drive | 149 x 188 x 42 mm; yellow laser label and white label under the pan, strip of jumper cells behind it | front from the closed model; body B180L 00m05s; labels c85 | SCALED; label wording ESTIMATE |
| Floppy pan | empty; 103 x 128 mm with two wings, six holes of 24 mm over the CD-ROM drive's labels | c85 | SCALED |
| Hard disk | 101.6 x 146 x 25.4 mm on a black slide; label drawn, capacity and wording not read from a picture | B180L 00m05s; slide B132L 14m05s | size MEASURED (standard form); label ESTIMATE |
| SCSI cable | 50 round wires, red edge, tied bundles; plugs: rear, disk, board, CD-ROM (white) | B132L 14m05s | SCALED |
| Drive power cable | red, yellow, two black; two four-pin plugs, black sleeve; route on the tray's floor under the SCSI bundle | B132L 14m05s, c19 | SCALED; route ESTIMATE |
| System board | 270 x 416 mm; outline, keyholes, memory and cache sockets, header, video socket and network shield where the drawing has them; part number A4190-66513 | b1xx-service.pdf, Figure 26 (page 134: one drawing for the B132L, B132L+, B160L and B180L), Figure 20 (page 128); part number: sister model B132L 15m40s | SCALED, about 1 mm; the strip in front of the cache sockets is drawn out by about 23 mm to reach the bezel (ESTIMATE) |
| Chips, capacitors, sockets of the board | 50 chips, 35 tantalum capacitors, 6 memory and 2 cache sockets, two 2 mm connectors (94 and 47 mm), 50-pin header, battery, pin-fin heat sink | sister model B132L 15m40s, tied to Figure 26 by 15 shared points; heights c90. Figure 26 shows a third backplane connector and the battery near the front edge: the photographed boards (B132L, B180L) have the battery where it is modelled | SCALED, about 3 mm; small resistors stand in groups, count ESTIMATE |
| Prints on chips | only those a frame shows: 1FT1-0002, MOTOROLA, CRYSTAL, XILINX; others left plain | B132L 15m40s, 13m20s | photo |
| PA-7300LC | 51 mm violet ceramic, gilt lid, five chip capacitors in each edge (count ESTIMATE) | sister model B132L 15m40s | SCALED; second line of its label unreadable, drawn as grey text |
| Heat sink | 54 x 79 x 26 mm, 11 black fins, four sprung screws, no fan | outline and screws b1xx-service.pdf, Figure 26; fins sister model B132L 13m20s, 15m40s; the faster B180L has a fan (02m20s) | outline SCALED; height, and that it has no fan, ESTIMATE |
| Memory modules | 4 in 6 sockets, 108 x 34 mm, eight chips a side | c90, B180L 00m05s | length SCALED; count and height ESTIMATE |
| Cache modules | 2, 132 x 36 mm, four chips a side | B180L 00m05s; length by the sockets of Figure 26 | SCALED; chip layout ESTIMATE |
| Retainers | black mouldings over the memory and at the outer edge of the option slots | c85; B132L 12m55s, 13m20s | SCALED; undersides ESTIMATE |
| Backplane | 334 x 85 mm on a plated sheet; two PCI, one EISA, two GSC sockets | B132L 12m55s, 13m20s; c21 | SCALED; socket types read from their shape and colour |
| Power supply | 127 x 326 x 48 mm, Delta DPS-200QB, 0950-3021, 200 W, label and yellow warning redrawn | B180L 00m05s; ebay 376949473603/01 | SCALED; underside and front end ESTIMATE; warning text is grey filler under its real headings |
| Fans | two of 92 x 32 mm, seven wide curved blades, flat 38 mm hub; they lift out of the top of the holder | c21, c85; service, Figure 43 | SCALED |
| Loudspeaker | upright plate 45.6 x 66 mm, yellow-chromated with four holes; gasket, oval cone with round ends, round cap, two drops of glue; it pulls out of the front | c21; service, Figure 43 | SCALED; depth of the cone and magnet ESTIMATE |
| Fan and speaker holder | white moulding: pierced panel, arch, two hooks, four lugs round the speaker's plate | c21, c85 | SCALED; back side ESTIMATE; the moulded letters are left out |

## Lamps and parts that open

Code: `machines/b160l/live.py`; the pieces are drawn in `hp.py` and `machines/b160l/case.py`. `owners` pages are those of the PDF.

| Lamp or part | Place and unlit look | Meaning and lit colour | Status |
|---|---|---|---|
| `lamp_power` | flat window right of the power button; dark in c75. It was drawn lit before | owners p. 26: on when the power is on. Lit yellow-green in c02, c04, c44 and c61 | photo + document |
| `lamp_heartbeat`, `lamp_hd`, `lamp_net_0`, `lamp_net_1` | four upright windows with the figures 4, 3, 2, 1 above them, dark in c44 and c75. They were empty holes before | owners p. 26: 4 system heartbeat, 3 SCSI bus activity, 2 network receive, 1 network transmit; together they show error codes at a fault (p. 98). Amber by p. 98; number 4 is lit red-orange in c61 | photo + document |
| `lamp_cd` | small window left of the eject button: c44, c75 | owners p. 44 and 45, "Busy Indicator": on while data is read | place, meaning: photo + document; amber ESTIMATE |
| `lamp_monitor` | in the small door with the power button; lit in c02. It was drawn lit before | the monitor is on; green | photo; unlit look ESTIMATE. The lamp "POWER SAVING" beside it stays dark |
| `lamp_num`, `lamp_scroll` | round lens in the upper right of the key: `muut/kuvat/b160l/nappaimisto-hp-c3346-1.jpg` | the lock is on; green | place: photo; colour ESTIMATE |
| `lamp_caps` | right end of the Caps Lock key, same photo. The real key has a lower step there, ours is even | the same | place: photo; colour ESTIMATE |
| `tray_cd` | front of the disc tray: owners p. 47, Figure 4, and p. 48 | comes 122 mm out over the keyboard in 1.6 s | kind: document; form of the tray, its dark grey, travel and time ESTIMATE. The four disc holders of p. 47 are not modelled |
| `button_cd` | the button under the eject mark | opens the tray (owners p. 45) | photo + document; travel of 0.8 mm ESTIMATE |

In the opened machine the four lamps have light guides on the system board like the power lamp's; their form is an ESTIMATE.

## Second look: front, monitor and mouse

Method: twelve points of the front in the near-frontal photo `ebay 900157268690/01` were squared up on the case and carried by a
plane mapping into c44 and c75; the three photos agree within 1.4 mm. The old places had been off by up to 15 mm.

| Item | Modelled | Source | Status |
|---|---|---|---|
| Front | grille 10 slots at 8.5 mm pitch; joint of grille and drive bezel at x = 32 mm (was 17); badge 66 x 9 mm; buttons, lamps, jacks and their marks at the photos' places | ebay 900157268690/01, c44, c75 | MEASURED from photos, about 1 mm |
| Ribs behind the grille | far back, so that the slots look dark | c61 | place SCALED; depth ESTIMATE |
| PA-RISC sticker | 17 x 16 mm on the strip left of the grille, running on behind the grille's end | ebay 126075050753/07 | SCALED, about 2 mm |
| Monitor bezel | bowed sideways, radius 1500 mm; narrow edge; joint to the rear housing 148 mm back (was 78); letters under the controls, hardly darker than the plastic | c38 (camera fitted to the opening within 0.2 pixels), c02, c44 | SCALED; the bow's exact radius and the housing behind the joint ESTIMATE |
| Mouse | nearly straight front, hollow left side, narrower round back, short buttons, collar round the lead, badge at the left | c38, c02 | outline SCALED; length, height and underside ESTIMATE |
| Keyboard | shape as before | c44 shows a deck that curves up behind the keys; ours is flat | open |
