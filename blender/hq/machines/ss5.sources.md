# SPARCstation 5: what each detail is based on

"Frame" is a still from a video and "sales photo" a picture from an ended listing. Both are local
comparison pictures that are not in the repository, named by video id and time or by listing and
picture number. MEASURED, SCALED and ESTIMATED as in `HQ-MODELS.md`. The outside is listed in
the docstring of `sun_ports.py`.

| Part | Detail | Based on | Status |
|---|---|---|---|
| Case | Size | Service Manual 801-6396-11 | MEASURED |
| Case | Rear panel, places of the ports | sales photo 366808285223/07, square on | MEASURED |
| Case | Slot 1: empty, filler plate with two feet | sales photos 407374524036/11 and /15 | SCALED |
| Case | Lavender front plate, 23 mm high, its three catch holes behind the closed lid (they had shown under it) | lid off: `muut-ss5/sisus-edesta-popcorn-04.jpg`; lid on, no hole in sight: `kotelo-sivu-popcorn-02.jpg`, sales photo 366808285223/01 | SCALED, about 1.5 mm |
| Keyboard | Lavender shoes under the front corners, 56 mm wide and 5 mm high (were small dark feet) | `muut-ss5/kotelo-edesta-kokonaisuus-popcorn-01.jpg`, frame FLsMmtQOBzs 02m05s | SCALED; depth ESTIMATE |
| Case | Power lamp in the lid corner. The drive fronts are described under "Lamps and parts that open" | frames of three different machines | SCALED |
| Case inside | Walls, notches, speaker, wire clips, air slots, front perforation | frames FLsMmtQOBzs 04m45s, m9TKNoeuJEI 06m20s, 06m30s and 10m40s, wRVXdr3ESqc 04m20s | SCALED by eye |
| Main board | Every chip, socket, capacitor and header | two frames squared up by the board edges, within 0.7 mm of each other | MEASURED |
| Main board | Order of memory, SBus, AFX and drive connectors | Sun Field Engineer Handbook board plan | checked |
| TurboGX, wide SCSI card | Parts and connectors | squared-up frames | MEASURED |
| Hard disk, CD-ROM, floppy | Tops, labels, screws | squared-up frames; serial numbers left out | MEASURED |
| Drive bracket | Clear plastic frame, blue rollers | sales photos 165139958288/01 to /08 | SCALED |
| Power supply | Fan grids, vents, plate | sales photos 167728737862/01 to /03, frame FLsMmtQOBzs 04m40s | SCALED |
| Cables | Colours, ties, plugs | frames and two inside photos | SCALED by eye |
| Case colour | Grey of corners, grilles and rear, lighter and less blue than drawn at first | corner against front and white paper in the sales photos 366808285223/01 and 336896379328/01 | MEASURED from photos, tone in daylight ESTIMATE |
| Boards | Heights of the parts, undersides, small values printed on parts | none | ESTIMATED |
| Case inside | Sheet thickness, drive backplane behind its connector | none | ESTIMATED |
| Floppy drive | Body below its top plate | none | ESTIMATED |
| Caution label | French and German wording (English is as on the label) | too small to read | ESTIMATED |
| Cables | Course inside the case; mains plugs | none | ESTIMATED |

## Picture tube

Method: the edges of the picture and of the bezel's opening were traced to a fraction of a pixel in each photo and a camera
plus a curved face were fitted to them together. Seller photos and video frames are private references, named here by path only.

| Item | Modelled | Source | Status |
|---|---|---|---|
| Tube type | 20 in Sony Trinitron: curved sideways only | `video-frames/ss5/monitor/gdm-20e20-tuotekuva-CECtx8gG9FU-00m10s.jpg` (Sun GDM-20E20, a Sony model number); the upright edges of the glass are straight in `video-frames/ss5/monitor/sun-crt-etu-mgVmt1dU17E-01m50s.jpg` | photo; the exact model of the pictured monitors is not confirmed |
| Radius of the glass | 1500 mm sideways, flat top to bottom (was 2049 mm both ways) | the oblique `sun-crt-etu` frame: the opening fits 1020 mm, and a face curved both ways fits worse; the lit `sun-crt-ss4-nappaimisto-bA0wbeiHpWs-00m00s.jpg` gives only "more than 1300 mm" (small and blurred). Value taken from the 20 in Sony tube of the HP A4033A, see `b160l.sources.md` | ESTIMATE between the two |
| Depth of the middle of the glass | 14 mm behind the bezel's face | just behind the bezel's sloping frame, as in the same frame | ESTIMATE |
| Picture | 380 x 285 mm in a 388 x 302 mm opening | `sun-crt-ss4-nappaimisto-bA0wbeiHpWs-00m00s.jpg`: fills about 97 % of the opening each way; kept 4:3 like the picture | SCALED |
| Unlit phosphor | #1c2120 | the glass in `sun-crt-etu`, #181d19 to #242827 | SCALED |

## Lamps and parts that open

Code: `machines/ss5_live.py`; the pieces are drawn in `sun.py` and `sun_ports.py`. "Service Manual" is 801-6396-11.

| Lamp or part | Place and unlit look | Meaning and lit colour | Status |
|---|---|---|---|
| `lamp_power` | clear light guide in the gap under the lid's right front corner. Unlit it is dark see-through plastic: sales photos 366808285223/01 and 336896379328/02. It was drawn lit before | Service Manual, section 3.7 and figure 3-5: on when the system runs normally. Lit yellow-green in frames m9TKNoeuJEI 24m55s and 25m20s | place, both looks: photo; meaning: document |
| `lamp_cd` | dark window left of the eject key: S5-110 | the drive reads; green | place: photo; meaning and colour ESTIMATE. It comes out with the drawer (`rides`) |
| No diskette lamp | the grey front has a slot, a finger notch and a small round hole, no lamp: S5-110. The hole's use is not confirmed | the list had `fd0`: taken out | photo |
| `lamp_monitor` | beside the power button under the screen | the monitor is on; green | ESTIMATE, as is the row of buttons |
| `lamp_caps`, `lamp_num`, `lamp_scroll`, `lamp_compose` | round lens in the key's upper left part, dark when unlit: frame FLsMmtQOBzs 02m50s. The lens lies on the printed mark | Service Manual, section 3.1, names these four and shows faults with them at start-up | place: photo + document; lit colour green ESTIMATE |
| `tray_cd` | the whole beige front, with jack, wheel and eject key, is the front of the drawer between two narrow fixed strips: S5-110 shows one plain face without a joint, a dealer's picture of the same drive (`muut/kuvat/rs6000/sisar-xm4101b-rg-1.jpg`) the strips. Sellers list it as tray load | comes 130 mm out of the right side in 1.2 s; it is clicked itself, the key has no node of its own | face: photo; that all of it travels is concluded from the photos; body, disc hollow, hub, laser, travel and time ESTIMATE, as in `rs6000_live.py` |
| `flap_fd0` | black sprung flap behind the bezel's slot: sales photo 287536698725/03 of the Sony MPF720-4 shows the black shutter across the mouth, with its rod and coil spring at the upper left corner | swings inwards about its upper edge | flap and hinge side: photo; angle of 78 degrees and thickness ESTIMATE |

"S5-110" is sales photo 336896379328/04, a machine with the same service code as ours (/08); the label on top of its CD-ROM drive
reads XM-4101B (/05).

| Drive fronts | Modelled | Source | Status |
|---|---|---|---|
| CD-ROM drive | slim, 25.6 mm of face in sight, the lid's beige; jack, wheel, lamp, key and hole at the photo's places | S5-110, scaled by the 148.8 mm width of the bay | SCALED, about 1 mm; width of the strips (4.6 mm) ESTIMATE |
| Diskette drive | 30.1 mm high front in the case's grey, slot 4.2 mm high, finger notch, round hole under the slot's right end | S5-110 | SCALED, about 1 mm |

Before this the fronts followed 366808285223/04, an S5-170: that one has a taller CD-ROM drive with a tray panel and "disc" mark
of its own, and a beige diskette front 20 mm high. The two were mixed here with the XM-4101B's label and the S5-110's code.
In the opened machine the CD-ROM drive's body is now 25.6 mm high, and the plug of the drive cable sits 11.4 mm higher (ESTIMATE).
