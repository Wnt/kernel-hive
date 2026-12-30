# Spectravideo SVI-728 and Fidelity 14 inch television: sources

MEASURED: a published figure. SCALED: from photos through a numeric camera fit, tied to the published outer size.
ESTIMATE: no source gives it. Photo numbers are listing/picture; "A" is 327141617674 (the unit followed) and "B" is
860228064122; "F" are the `-finn-` pictures and `muu-virtalahde-svi201` of the extra set, "V" video frames of other units (Klk, Yjam, a6e, YtX). They were compared locally only; none is in the repository.

The fit: photos A/03, /05, /06 and /07 solved together with one lens, residuals mostly 1 to 4 pixels of 1600; A/09 fitted
afterwards, up to 13 pixels at the front edge. Checks from outside the fit: joystick pins came out 2.77 mm apart
and header pins 2.53 mm. The closed model was made before the service manual was at hand; only "Inside" uses it.

## Computer

| Item | Modelled | Source | Basis |
|---|---|---|---|
| Outer size | 405 x 215 x 72 mm with the feet | side of the carton, A/23, /24 (a hobby site, rigpix.com, gives 77 mm high) | MEASURED |
| Profile, hump, bend, parting line, taper of the base | `case.py` | A/03, /05 to /07 | SCALED |
| Wall thickness | 2.5 mm | none | ESTIMATE |
| Panel on the hump, cartridge field, 8 slots | 4.9 mm pitch | A/03, /04; B/04, /05 | SCALED; sloping slats behind the slots V/vents, F, A/03 |
| Keys (90) and blank covers | pitch 19.0 x 18.85 mm | A/03; B/02 to /05; count on the carton A/19 | SCALED |
| Key legends | international caps | gallery 02; B/02 to /05 | SCALED |
| Lamps of CAPS LOCK and POWER ON | unlit | A/03 | SCALED |
| SVI 728 HOME COMPUTER badge | 90 x 17 mm, traced | A/04, /19; B/03 | SCALED |
| MSX badge | 15.8 x 6.6 mm, traced | B/05 | SCALED |
| ON/OFF switch, four-pin POWER inlet | right side | A/05 | SCALED; depth of the inlet ESTIMATE |
| JOYSTICK 2 and 1 | nine pins each, left side | A/06 | SCALED |
| TV, AUDIO, VIDEO, GND | rear; olive insulator in the TV socket (red in four other units), plain earth hole | A/07, /08 | SCALED |
| Tin behind the rear openings | bright sheet, painted light and almost not metallic so that it reads as in the photo | A/07, /08 | colour by eye |
| Expansion header | 50 pins, two latches, six earth springs (also on one V unit; five others lack them) | A/07, /08 | SCALED |
| Printer connector | 14 ways, two wire bails | A/07, /08, /09 | SCALED |
| Cassette socket | eight-pin DIN | A/07, /08 | SCALED |
| Rear screw pads | two | A/07 | SCALED |
| Underside: feet, slots, screws, channel switch | 4; 4 x 20 and 2 x 26; 3 + 3; one | A/09 | SCALED; depth of the holes ESTIMATE |
| Front slots | run round the edge, 5 mm below and 18 mm up the slope | V/case/pohja-viisto, pohja-suoraan | SCALED |
| Oval P sticker | 28.5 x 20.5 mm, red over white, handwriting left out | A/09, on four units | SCALED |
| Rating plate, FCC plate, QC sticker | 50.5 x 40 and 101.5 x 40.5 mm | A/09 | SCALED; the serial number is left blank |
| Moulded lettering | text and place | A/05 to /09 | SCALED; relief drawn, not modelled |

## Power supply, switch box and leads

| Item | Modelled | Source | Basis |
|---|---|---|---|
| Supply, plan | 73 x 84 mm | A/11, /02 | SCALED, about 10 % |
| Supply, height, joint, low-voltage exit | 65, 28 and 21 mm above the desk | F/pistoke-virtalahde-finn-1, camera solved from the computer beside it | SCALED, about 5 % |
| Mains exit | same height | seen from above only: F/svi201, V/cables | ESTIMATE of the height |
| Type label | 50.5 x 51 mm, SVI-201 version | F/svi201, V/cables/muuntaja-kilpi | SCALED; the supply in the finn picture has another label |
| Mains lead | flat twin, 5 x 2.8 mm | F/svi201 | width SCALED, thickness ESTIMATE |
| Power plug | block 24 x 14.4 mm with cross ribs, square slit neck | F/svi201, A/02 | SCALED to the inlet, about 10 % |
| Aerial switch box | 76 x 31 x 19 mm | A/16, /17 | SCALED to its 9.5 mm coaxial plug, rough |
| Print on the switch box | text and signs | A/16, /17 | SCALED |
| Phono plug at the computer and the plug at the box | black, moulded | not visible up close | ESTIMATE |
| Runs of all leads | free | none | ESTIMATE |

## Television

`shared/tv_fidelity14.py`, shared; its sources are in `spectrum/sources.md`. That this set stood with this computer is a choice, not a source.

Left out: the SVI-707 disk drive and the cassette recorder of the followed unit, the Nordic stickers on some of its keys,
and a small white mark on the power inlet that could not be identified.

## Inside

M is the service manual, `muu-svi728-service-manual.pdf` in the extra set, pages of the scan. P1 and P2 are `sisus-1` (shield on, lid turned over)
and `sisus-2` (shield off), photos by Roger Samdal. V are video frames of three other units (Klk, a6e, YtX).
N is the second set, `open-sources-2026-12-22`: the same manual at a higher resolution (figures 5-4 to 5-10, both sides of both boards).
The manual is used for shapes and places only; no drawing, track pattern or sentence of it is in the model.
Main board Version 1.4, Power and Video board ver 1.3. Their frames were laid over the drawings in M and checked against P2 and V.

| Item | Modelled | Source | Basis |
|---|---|---|---|
| Order of the steps | 8 | M 72 to 82, figures 5-1 to 5-10 | manual; 8 is ours, to show the chips |
| Main board: outline, every chip, connectors, screw holes, printed names | `layout.py` | M 147 to 149; P2, V/pcb | SCALED from the drawing, about 0.5 mm |
| Chip types | Z80A, TMS9129, AY-3-8910, 8255A, 32 KB ROM, 8 x 4164, 2 x 4416 | M 114 to 118; faces from V/pcb and P2 | print of some logic chips not readable: left blank |
| Three empty places beside the ROM | holes and outlines | M 148, V/pcb | SCALED |
| Plate on the video chip | aluminium, yellow glue | P2, V/pcb | SCALED; thickness ESTIMATE |
| Power and Video board: outline, parts, printed names | `layout.py` | M 142, 143; P2 | SCALED |
| Copper, upper side of the main board | broad areas and bundles | V/pcb | direction and number only; no single track is a copy |
| Copper, underside of the main board | outline, joints, border, corner fields, two hatched fields, comb behind the cartridge connector, supply runs, earth pins of the joystick sockets | N, solder side (drawn for the EPROM version 1.2) | joints and pins SCALED; fields simplified; the tracks are laid by rule from the rear to the front and are not those of the real board |
| Underside of the Power and Video board | outline, holes, joints, border, hatched field with the name of the board, broad supply runs, four bundles | N, copper side | joints and holes SCALED; fields and bundles simplified; tracks by rule, not those of the real board; colour ESTIMATE (no photo) |
| Colours of boards, glue, red lacquer | by eye | P1, P2, V/pcb | the two brown boards against colours read from P1 and P2 |
| Shield in two parts, holes, cut-outs | `SHIELD_*`, `FRONT_*` | P1; M 74 says that only some countries required it | plan SCALED; height, slope and step between the parts ESTIMATE |
| Heat sink plate and two regulators | louvres, screws at both ends and at the regulators | P1, P2; N figures 5-5 and 5-6 agree | plan SCALED; thickness ESTIMATE; the two plastic spacers under the regulators in figure 5-5 are left out |
| Board screws | 5 screws and 2 threaded posts; 3 and 1 on the smaller board | N figure 5-5: 7 and 4; P2 | place SCALED; lengths ESTIMATE |
| Third screw of the shield, on the post of the smaller board | one | P1 | which post it enters is ESTIMATE |
| Keyboard: board, black plate, 6 screws at the back and sides | board 367 x 121.6 mm, plate 384 x 138 mm | P1, squared up on 36 marks of keys that show through the board (1.9 mm rms) | SCALED; the front edge measures 1 to 3 mm further forward in P1 and in one V unit, but is held back by the posts of the case |
| Four screws along the front of the keyboard, front rim with room for three posts | `LID_FRONT` | N figure 5-7, measured between the posts of the case; two of the seats also in V (Klk) | SCALED, about 8 mm along the front; distance from the front edge ESTIMATE |
| Small screws of the keyboard board | 25 | N figure 5-10 counts 25; 19 are in P1, one more is in the V unit where P1 has an empty hole | places SCALED: all lie on screws or empty holes of P1; which one of its seven empty holes stays empty is ESTIMATE |
| Rubber sheet | hollow-topped dome under each key, opening at the front left | N figure 5-9 | form SCALED by eye; size of the opening about 3 mm; colour ESTIMATE |
| Two lamps on the keyboard board | in the opening of the rubber sheet | pairs of pins in P1 and V | place SCALED, shape and colour ESTIMATE |
| Contact side of the keyboard board | carbon field under each key, simple tracks | no picture | ESTIMATE |
| Flat lead of the keyboard | 25 ways; clear plastic drawn as pale strips between greyer conductors, not transparent | P1, P2, V, M 148; N figure 5-4 | ways and place SCALED; it leaves the board rearwards as in V; length ESTIMATE |
| Wires between the boards | 7 + 5 white, one orange | P2 | SCALED ends, free run |
| Inside of the lid | posts, ribs, back of the cartridge door | P1 | plan SCALED, heights ESTIMATE; the door's spring is left out |
| Heights of parts, posts and housing below the rim | | side views in V only | ESTIMATE |

Motion that no source shows: the regulators are turned up before the plate is lifted (M slides the plate out), the printer clamps fold aside,
and the rear opening for the right latch is a little wider than in the closed model, so that the board can come out.

## Lamps and parts that open

`live.py`. A, P1, P2 and V as above; F = `muut-lahteet-2026-12-22/svi728/kotelo-ylavino-finn-1.jpg`.

| Item | Place, look, meaning | Source | Kind |
|---|---|---|---|
| lamp_power | slit on the cover marked POWER ON, almost black red: mains switch on | A/03, F, off. V/monitor/kone-ja-televisio shows a running machine, but the lamp does not show in it | lit red ESTIMATE |
| lamp_caps | slit on the step before CAPS LOCK, the same lens | A/03, F, off | lit red ESTIMATE |
| lamp_monitor | red mark in key 1 of the television, `shared/tv_fidelity14.py` | spectrum/sources.md | read |
| flap_cartridge | the floor of the sunk field is the door of the slot; swings down on its front edge, 84 degrees | P1 shows it from inside: pins at both ends of its front edge and a wire spring in the middle | hinge read; angle and time ESTIMATE |
| Slot under it | cream housing, 37 mm deep, 50-way socket in a pale frame right of the middle | P2, V/internals/avattu | shape and place SCALED from P2; depth ESTIMATE |

The slide switch on the right side is not a moving part.
