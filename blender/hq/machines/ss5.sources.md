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
| Case | Drive bezels lavender like the case; lavender front lip with three catches; green power lamp in the lid corner | frames of three different machines | SCALED |
| Case inside | Walls, notches, speaker, wire clips, air slots, front perforation | frames FLsMmtQOBzs 04m45s, m9TKNoeuJEI 06m20s, 06m30s and 10m40s, wRVXdr3ESqc 04m20s | SCALED by eye |
| Main board | Every chip, socket, capacitor and header | two frames squared up by the board edges, within 0.7 mm of each other | MEASURED |
| Main board | Order of memory, SBus, AFX and drive connectors | Sun Field Engineer Handbook board plan | checked |
| TurboGX, wide SCSI card | Parts and connectors | squared-up frames | MEASURED |
| Hard disk, CD-ROM, floppy | Tops, labels, screws | squared-up frames; serial numbers left out | MEASURED |
| Drive bracket | Clear plastic frame, blue rollers | sales photos 165139958288/01 to /08 | SCALED |
| Power supply | Fan grids, vents, plate | sales photos 167728737862/01 to /03, frame FLsMmtQOBzs 04m40s | SCALED |
| Cables | Colours, ties, plugs | frames and two inside photos | SCALED by eye |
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
| `lamp_cd` | small window left of the eject button: sales photos 366808285223/04 and 336896379328/04 | the drive reads; green | place: photo; meaning and colour ESTIMATE |
| No diskette lamp | the bezel has a slot, a finger notch and a small hole, no lamp: the same photos and 287536698725/01. The hole's use is not confirmed | the list had `fd0`: taken out | photo |
| `lamp_monitor` | beside the power button under the screen | the monitor is on; green | ESTIMATE, as is the row of buttons |
| `lamp_caps`, `lamp_num`, `lamp_scroll`, `lamp_compose` | round lens in the key's upper left part, dark when unlit: frame FLsMmtQOBzs 02m50s. The lens lies on the printed mark | Service Manual, section 3.1, names these four and shows faults with them at start-up | place: photo + document; lit colour green ESTIMATE |
| `tray_cd` | the wide panel in the CD-ROM's bezel is the front of a tray, not a caddy door: the bezel has an eject button and an emergency hole, and sellers and an SGI hints page call the Toshiba XM-4101B tray loading, "not a caddy" | comes 122 mm out of the right side in 1.6 s | kind: photo + sellers' text; form of the tray, its dark grey, travel and time: ESTIMATE |
| `button_cd` | the eject button right of the lamp | opens the tray | photo; travel of 0.8 mm ESTIMATE |
| `flap_fd0` | black sprung flap behind the bezel's slot: sales photo 287536698725/03 of the Sony MPF720-4 shows the black shutter across the mouth, with its rod and coil spring at the upper left corner | swings inwards about its upper edge | flap and hinge side: photo; angle of 78 degrees and thickness ESTIMATE |

The slot was 2.8 mm high, less than a diskette (3.3 mm). It is 4 mm now, after sales photo 366808285223/04, and its sloping
lip has the bezel's colour as in that photo. The drive ejects by motor: the bezel has no button for it.
