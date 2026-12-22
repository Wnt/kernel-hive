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
