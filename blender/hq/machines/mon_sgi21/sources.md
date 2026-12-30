# Silicon Graphics 21-inch monitor (Hitachi CM2198MSG): sources

488 x 474 x 534 mm. The standard monitor of the Onyx. NO PHOTO of this type was found: its shape comes from line drawings, its colour from sister monitors. Pictures are for local comparison only; nothing of them is in the repo.

- F1 = Onyx Rackmount Owner's Guide, chapter 3, figure "21-inch monitor connections" (front and rear three-quarter view, rear elevation): tyo/set_onyx/ref/guide-3-x.21.in.monitor.connex.gif, from tech-pubs.net
- F2 = same chapter, figure 3-2, front controls: tyo/set_onyx/ref/guide-3-5.21in.mon.controls.gif
- F3 = SGI service note on monitors, drawings of the elder sister CM2187SG, same case with BNC sockets and another control strip: tyo/set_onyx/ref/sgi-monitors.pdf, page 4
- C = Computer History Museum, catalogue 102731563, "SGI Onyx monitor", CM2198MSG, made by Hitachi, October 1994: 48.26 x 47.62 x 53.98 cm, 72 lb; text only
- S = granite sister monitors, for colour, speckle and brass cube: Commons Silicon_Graphics_GDM-20D11.jpg (Peter Wallén, CC BY 3.0), SGI_Indy_CRT.jpg (Thomas Kaiser, CC BY-SA 3.0), SGI Indigo with large CRT (Wolfgang Stief, CC0)

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Which monitor | CM2198MSG | C names it as the Onyx's; the guide calls a 1600 x 1200, 21-inch monitor with 13W3 its standard one; size and sockets of the two agree | DOCUMENTED |
| Outside | 488 x 474 x 534 mm | guide ch. 3; C | MEASURED |
| Front moulding | 416 mm high at the middle, 117 mm deep, edges bowed 5 mm, face bowed 10 mm | F2, F3, F1 | SCALED; the face's bow ESTIMATE |
| Slope from moulding to cabinet | 40 mm in at each side, 61 above, 22 below | F1 | SCALED, +-8 mm |
| Opening and its four sloping walls | 453 x 351 mm outside; 425 x 300 at the corners and 436 x 336 at the middle on the glass | F3, F2 | SCALED |
| Glass | curved both ways, radius 1080 mm | bowed edges in F2 and F3 rule out a Trinitron; the radius is what makes those edges | ESTIMATE |
| Picture | 388 x 291 mm, dark | tube of its class | ESTIMATE |
| Name and cube | 115 mm in all, cube 18 mm | F2 | place and size SCALED; letter shapes and brass from S |
| Control strip | STORE, eight lamps and buttons with signs, minus and plus, DEGAUSS, red lamp, POWER | F2, about 1.15 mm a pixel of the original GIF (0.385 mm in the threefold enlargement it was measured in) | SCALED; signs are a few pixels there, redrawn; relief and button colour ESTIMATE |
| Cabinet | 407 x 320 mm, bulging rear face | F1 | SCALED; bulge of 14 mm ESTIMATE |
| Side louvres | 24 in a raised panel on both sides | F1, F3 | SCALED; number (F1 is too coarse to count) and relief ESTIMATE |
| Rear slots | two groups of six rows | F1 | SCALED; ribs ESTIMATE |
| Connector recess | mains inlet standing upright, round DIN socket, vent grid, 13W3 with one coaxial contact at the viewer's left and two at the right | F1 | SCALED; depth ESTIMATE |
| Foot | 380 x 390 x 28 mm plate, round swivel | F1, F2, F3; the oblique views of F1 and F3, scaled along the case's own depth, give 380 to 394 mm | width SCALED; depth (+-15 mm), thickness and place ESTIMATE |
| Colour, speckle | as mon_20d11 | S | ESTIMATE for this type |

The drawings show more air between the case and the foot than 474 mm leaves room for. The measured height was kept, so the foot is lower than drawn.
Left out: mains cord, type plate (no source shows one).

| view | photo path |
|---|---|
| ref_front | tyo/set_onyx/ref/sgi-monitors.pdf, page 4 (sister CM2187SG; camera set by eye) |
| ref_strip | tyo/set_onyx/ref/guide-3-5.21in.mon.controls.gif (by eye) |
| ref_iso, ref_isorear, ref_rear | tyo/set_onyx/ref/guide-3-x.21.in.monitor.connex.gif (by eye) |

Socket for the video lead: x -39.8, y 286, z 144.4 mm from the middle of the foot (z up, front -y).

## Lamps

`lamp_monitor`: the lamp between DEGAUSS and POWER, red in F2 (SCALED); dark red when off, ESTIMATE. Nothing opens. The eight lamps beside the signs show which control is chosen and stay dark.
