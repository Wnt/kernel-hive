# SGI Indy: what each detail is modelled from

Code: `sgi.py`, `sgi_rear.py`, `sgi_input.py`, `sgi_art.py`, `indy.py`,
`indy_inside.py`, `indy_boards.py`, `indy_layout.py`, `indy_inside_art.py`,
`indy_board_art.py`, `indy_points.json`. Seller photos are private references: they are
named here by what they show and are neither in this repo nor on any page.

| Detail | Source | Status |
|---|---|---|
| Rear sheet: slots, holes, printed symbols, cube and wordmark with corner marks | Commons "SGI indy back.jpg" (3840 px wide), measured in its pixels | photo |
| 13W3, DB-15 on its yoke, 60-way video, parallel DB-25, SCSI-2 with latch ears, hex posts | position and outline from the same photo; contact count and pitch from the connector standards | photo + standard |
| Mini-DIN: keyboard, mouse, two serial, stereo view, S-video | position and ring from the photo; pin pattern from the mini-DIN standard | photo + standard |
| Audio jacks, composite socket, ISDN and Ethernet jacks | same photo | photo |
| C14 inlet, power supply grille | same photo; inlet from IEC 60320 | photo + standard |
| Latch and padlock eye | same photo; how far the eye tilts is a guess | photo, tilt estimated |
| Front cube, INDY and SiliconGraphics marks, louvres, power button | Commons "SGI indy front.jpg", "Silicon Graphics Indy.jpg" | photo |
| Side louvres | seller photos of two machines, left and right flank | photo |
| Monitor grilles, rear shape, control strip | SGI monitor guide, figure 30; Commons "SGI Indy CRT Keyboard Mouse.jpg" | drawing + photo |
| Monitor back: recess 238 x 37 mm with C14 inlet and 13W3 socket, four screws, two knobs, slot row, yellow caution label, rating label 163 mm wide; back 274 mm wide | `video-frames/indy/monitor/naytto-takaa-kilpi-h8XmTiLuBGA-07m30s.jpg`, straight from behind, scaled on the 13W3 shell and the inlet; serial number, date and bar code left out | photo; depths ESTIMATED |
| Mouse: SGI 063-0001-001, 67 x 106 mm, thin upper shell, three keys, each with a round dimple | `video-frames/indy/mouse/*`; the dimples are cut 1.1 mm deep | photo; height and depth of the dimples ESTIMATED |
| SiliconGraphics lettering, legends of the keys | redrawn in a heavy condensed sans, slanted, after `video-frames/indy/keyboard` and the front photos; set in a font of this Mac, not in SGI's own | photo, letter shapes ESTIMATED |
| 13W3 plug hood, thumbscrews, strain relief | none found | ESTIMATED, photo requested |
| Keyboard and mouse plugs | none found | ESTIMATED, photo requested |
| IndyCam body, cradle, mark | Commons "IndyCam (1993).jpg"; seller photo | photo |
| IndyCam lens: small, in a ring and glass near the middle of an opening as high as the body, shutter beside it | `video-frames/indy/monitor/naytto-ylaosa-ja-indycam-*` | photo |
| IndyCam cable | left out until its plug and exit are seen | MISSING, photo requested |
| Main board top and underside, XL24 graphics board top, XL8 underside, R4400SC module top: outline, parts, vias, silk screen, chip markings | straight photos of each bare board, archive.irixnet.org (sgistuff), squared up on the board's corners; positions only, no picture is used as a texture | photo |
| Heights and shapes of sockets, memory modules, processor heat sink with its clip, loom, SCSI ribbon and terminator | slanted photo of an open Indy, same archive; Commons "SGI indy open.jpg" | photo, heights read by eye |
| Processor module's underside and black stand | still from a repair video, module in the hand | video, simplified |
| Power supply off the machine: vents, loom's exit, bumps, underside grille | stills from the same video, four sides | video |
| Drive brackets, chassis walls, disk's own board | stills from three videos | video, disk board simplified |
| Inside of the lid: ribs, metal shield | background of a video still | video, layout ESTIMATED |
| Chassis front, supply front, drive brackets, warning label | Commons "SGI indy open.jpg" | photo |
| Order of taking apart | Indy Owner's Guide 007-9804, chapter 8; the supply leaves before the memory, because its loom lies over the modules | document, order ours |
| Picture tube: type | GDM-17E11, a 17 in Sony Trinitron, curved sideways only; upright edges of the opening and of the reflections on the glass are straight in `video-frames/indy/monitor/kokoonpano-toinen-naytto-Jy90tmEayjo-00m25s.jpg` | document + photo |
| Picture tube: radius 1300 mm sideways, flat top to bottom (was 2269 mm) | same oblique frame, camera 13 degrees below and 19 aside: the opening's edges fit 1120 mm (1000 to 1400 possible). Raised a little because on the HP's Sony tube the picture is flatter than the opening | SCALED; the raise is an ESTIMATE |
| Picture tube: middle of the glass 8 mm behind the bezel's side edges | same frame | ESTIMATED |
| Picture 322 x 240 mm in a 328 x 241 mm opening | `video-frames/indy/monitor/naytto-edesta-kokonaan-h8XmTiLuBGA-03m10s.jpg` and `naytto-ylaosa-ja-indycam-*`: a narrow dark border all round | photo |
| Unlit phosphor #1c1b1e | border round the picture in the same frame and in `video-frames/indy/case/kokoonpano-edesta-h8XmTiLuBGA-19m20s.jpg` | photo |

## Lamps and parts that open

Code: `indy_live.py`. Everything stands dark. OG = Indy Workstation Owner's Guide 007-9804; NAPIT = `video-frames/indy/case/etupaneeli-napit-lahelta-*`;
STRIP = `video-frames/indy/monitor/naytto-alaosa-kilpi-ja-saatimet-*` and `case/etupaneeli-virtanappi-*`; KB = `video-frames/indy/keyboard/granite-ylhaalta-ja-johto-*`.

| Lamp | Place | Meaning | Unlit lens | Lit colour |
|---|---|---|---|---|
| `lamp_power` | a 6.6 mm piece of the light slot, just left of the power button: NAPIT | amber during the start-up tests, then green (OG p. 20), blinks green and amber while it shuts down (OG p. 34), red on a fault (OG chapter 7) | dark: `ebay-2026-12-22/sgi-indy/206677933757/02` | green SEEN lit in NAPIT; amber and red: OG, their tone ESTIMATE |
| `lamp_monitor` | control strip, right of the joint, on the power button: STRIP | monitor on: OG p. 20 | near black: STRIP | green SEEN lit in STRIP |
| `lamp_saving` | left of the same joint, after POWER SAVING | the printed name | near black: STRIP | amber ESTIMATE, as on other Sony monitors |
| `lamp_adjust_0` to `_4` | over C.TEMP, CONV., GEOM., SIZE, CENT. | which adjustment SELECT has chosen: ESTIMATE from the names; dark in normal use, SEEN dark on a running monitor in STRIP | near black: STRIP (was green: corrected) | green ESTIMATE |
| `lamp_num`, `lamp_caps`, `lamp_scroll` | under the names in the keyboard's lamp panel: KB | the lock keys | mid grey: KB, `etupaneeli-viistosti-*` (was dark green: corrected) | green: Num Lock SEEN lit in KB |

| Part | Finding | Source | Status |
|---|---|---|---|
| Diskette drive | **this Indy has none.** The drive (a floptical) was an option for the upper bracket (OG p. 37 and chapter 5), and the upper bracket of this machine is empty. The slot in the right flank of the lid is there all the same, open, without a flap: one looks into the dark | `ebay-2026-12-22/sgi-indy/206677933757/03`, `366813316941/08` | SEEN; the black bar that filled the slot was wrong and is gone |
| Other openings | none on the outside; the power, volume and reset buttons open nothing | NAPIT, OG p. 19 | SEEN |
