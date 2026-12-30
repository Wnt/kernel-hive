# cdc6600: CONTROL DATA 6600, sources and measures

Pictures are private references for comparison; none is in the repository, everything printed is drawn. Folders outside the repository:
`muut/kuvat/cdc6600/` and `liittimet/ref/uudet/cdc6600/` (each with a LAHTEET.md: page, author, licence). Below only the file names.

**What it is.** The central computer 6601 (a complete cross of four wings) and its display console 6602 (type dd60A). Main reference: serial 1
as it stands in the Computer History Museum (CHM) in Mountain View, for colours, fronts, open wing and console: `cdc-6600-jc-3840.jpg` (jc, main
photo), `konsoli-chm.jpg` (KC), `cdc-6600-chassis-and-cooling-panel-at-chm.jpg` (CC), `vcnet-cdc-6600-system.jpg` (VC),
`chm-artifacts-6600-2288734575.jpg` (door plate straight on), `chm-4045.jpg` (its thickness). The museum shows parts of a machine at an angle that is
not the factory's; the shape and all sizes come from the maker's drawing instead. The small plate on top of the console is not on the CHM console:
it follows `llnl-cdc-dd60-console.jpg` (Livermore) and `control-data-6600-terminal.jpg` (Living Computer Museum, LCM). Left out: tape
units, disk file, card reader, printer, motor-generator, peripheral controllers, cables under the floor, museum labels and stickers.

**Manuals (bitsavers).** SP = 60142400B, 6000 Series Site Preparation, September 1965: PDF page 55 photo of the cross, 58 plan and elevation, 59 table,
71 console photo and drawing, 72 table. DD = 82100010, dd60A, March 1965: page 10 photo, 15 controls, 17 keyboard. TH = Thornton, "Considerations in
computer design": page 14 the system, page 27 a wing with its narrow door shut and its chassis swung out.

**Size, settled.** Published figures disagree (1710 x 810 mm a bay, 136 in across at CHM). SP 58 and 59 agree with each other: 79 3/4 in high, 165 x 165 in,
bays 66 1/2 x 32 in, core 32 in (2 x 66 1/2 + 32 = 165). Checked by perspective: a camera solved on the photo SP 55 with these sizes meets
twelve corners of the cross within 9 px of 3314. In jc the same bay sizes fit within 6 px if the picture is taken as stretched 10 % sideways.
The other figures were not used.
SP 60 and 61 show the 6604, a T of three wings with the same bays, height and door radii; it is another model of the same system and not this exhibit.

**Second look, 23 December 2026.** 28 colour photos from Wikimedia Commons were laid beside the model. The console stays the pale one of the CHM (the one in London has a
wooden top). Changed: the plate and letters on the door are pale satin (`CHM Artifacts 6600 (2288734575)`), and the drawn wiring hides the white sheet between the lower
supply modules, with more orange pairs in rows C to K (`CDC 6600 chassis and cooling panel at CHM`, `CHM Artifacts (2635798252)`). The glass of the tubes is dark grey green, as in a dim room
(`CDC 6600 console (4358935870)`, `CDC 6600 console in Science Museum, London`): the pale look of the other photos is a lit room on tubes that are off, and it drowned the text.
Gauges, keyboard and cordwood module agreed.

**Third look, 26 December 2026,** against KC. Changed: the brown cast of the frame and doors is gone; the large violet, red and white bundles are wider, looser and fan out
downward, with strands of slightly different tone; red leads at the lower right edge; in the refrigeration unit a dark shelf, a slanting beam under the spring and duller copper and brass.
The deep layer of wires is still darker and more even than in KC.

**Placement.** The cross is turned 45 degrees, so the two front wings open toward the console as at CHM. Footprint 3.54 m wide, 4.57 m deep with the
console. A machine room had 36 in or more before every door; the console stands nearer here (ESTIMATE, chosen for the exhibit).

Frame of a wing's face: s from the outer end inward, d into the cabinet, z up, millimetres.

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Height, span, wing width, bay length | 2025, 4191, 813, 1689 | SP 58, 59 | MEASURED (manual) |
| Wide door | s 628..1672, hinged in the inner corner | SP 58 (radius 41 1/2 in = 1054) and jc | MEASURED (manual), gaps SCALED |
| Narrow door | s 80..594, hinged at its inner edge | SP 58 (radius 19 1/2 in = 495), jc | MEASURED (manual), width SCALED |
| Door height, frame members, plinth 75 high and 50 back | see layout.py | jc and SP 55, rectified | SCALED |
| Handles and their heights, round lock | 24 x 88; z 1137 and 1166; lock z 385 | jc, SP 55 | SCALED; depth ESTIMATE |
| End panel: sheet between two bright edges 48 wide | 28 proud | jc | SCALED; that it covers the whole end SP 55 |
| Roof | bright edge 22 high; plain grey sheet | edge jc, SP 55 | edge SCALED, sheet and its colour ESTIMATE |
| Name plate | 496 x 94, digits 63 high | outline jc; letters traced as strokes from the straight photo; COMPUTER SYSTEM in Futura Condensed | SCALED; thickness ESTIMATE from chm-4045 |
| Plate only on one wing | front left | SP 55, SP 58, TH 27 show one | the other faces ESTIMATE |
| Rear wings | the same as the front ones, all doors shut | SP 58 (plan), SP 55, TH 14 | details ESTIMATE |
| Gauge panel | five gauges 144 over all, dial 98; lamps, fuses, words | jc rectified, KC for words and scales | SCALED; needle positions from KC, depths ESTIMATE |
| Fuse values | 1/4 A, 15 AMP, 1 1/2 AMP | KC, CC | read from the photos; the small ones are at the limit |
| Refrigeration unit | frame, condenser head, copper loop, control, compressor, starter box | KC, measured in the picture | SCALED across; depths and what lies behind ESTIMATE; many thin tubes left out |
| Chassis frame with letters A..R, T01..T12 | s 648..1556, z 150..1930 | jc, CC rectified | SCALED; letters below P are hidden in jc, taken from CC |
| Wiring | drawn picture, 190 modelled pairs, five upper supply modules in relief | jc, KC, `chm-2635.jpg` | character and large bundles SCALED; single wires invented; lower left part hidden by the console in every photo: ESTIMATE |
| Cables behind the hinge | simplified | jc, KC | ESTIMATE |
| Console: width, depth, height | 1524, 1321 (52 in), 1232 | SP 71, 72 | MEASURED (manual) |
| Desk outline, well, pedestals, step at the rear | see console.py | SP 71 drawing | SCALED |
| Desk top height | 748 | SP 71 drawing gives 744, a camera on VC 757 | SCALED, within about 8 mm |
| Face of the housing | leans 10.6 degrees, 476 along the slope | SP 71 drawing, cameras solved on LCM and VC | SCALED |
| Grooved panel, hood, tube plate | sizes in console.py | LCM, VC | SCALED; depths ESTIMATE |
| Tubes | round, 264 visible; 161 from the middle | LCM, VC; DD: 12 in tubes, 10 x 10 in raster, but adjusted so that its corners just touch the edge of the tube (page 4-2): 186 across here | SCALED; curve of the glass ESTIMATE |
| Keyboard | 13 + 12 + 12 + 12 keys and bar, pitch 19.05 | DD 17, LCM, KC | legends read; pitch ESTIMATE that fits LCM within 4 % |
| Drawers, aluminium fronts, sunk black plate | | VC, KC, LCM | SCALED |
| Rear doors of the console | two, hinged at the sides | SP 71 plan | MEASURED (arc); fasteners and hinge blocks ESTIMATE |
| Socket on the left pedestal | 52 x 62 x 62 | VC | SCALED; what it is for is not known |
| Colours | neutral grey frame and doors, cream ends and desk, dark blue gauge panel, dark ledge under the tubes | KC, jc | by eye; the photos differ in light: jc is browner, KC neutral to blue. KC is followed |

**The two pictures** (`screen.webp`, made by `screen.py`). No photo of a lit display was found. The form follows DD: 512 x 512 positions,
characters of 5 x 7 dots, 64 to a line. The words, names and numbers are invented and are not a record of any real operating system screen.

**Views and their photos**

| View | Photo |
|---|---|
| ref_chm | `cdc-6600-jc-3840.jpg`; approximate, for the museum's bays stand at another angle and the picture is stretched |
| ref_manual | SP 55; the principal point is far off centre: compare the crop described here (left of the middle 1612 of 3404, above it 1504 of 2832). Seen from the left of the model, console hidden; the open face shows at the far right |
| ref_lcm | `control-data-6600-terminal.jpg` |
| ref_museum | `vcnet-cdc-6600-system.jpg` |

## Lamps and parts that open

| Lamp | Where | Meaning | Source |
|---|---|---|---|
| `lamp_temp_high_1..4`, `lamp_temp_low_1..4` | gauge panel, TEMPERATURE, a row to each chassis; red | the chassis is too warm or too cold: INFERRED from the words | KC (place, count, words, red lenses, all dark), CC |
| `lamp_compressor_power` | gauge panel, COMPRESSOR ON; pale yellow lens | the compressor runs | KC, CC; colour when lit ESTIMATE |

The lamps are dark in the model, as in every photo. No lamp was found on the console: the light things on its face are plates and stickers.

| Part | Opens | Room | Source |
|---|---|---|---|
| `door_wide` | wide door of the rear right wing, on the face that looks to the front right; 80 degrees on its hinge in the inner corner | 1044 wide, swings about 1.03 m out over the floor between two wings, clear of the console | hinge and radius SP 58; angle ESTIMATE |

Behind it stands the wiring side of a chassis, the same as in the bay whose doors are off: that every wing is built alike TH5 says, but no photo shows
this bay, so its wiring is an ESTIMATE; the loose bundles and smallest parts are left out. The wide door beside the name plate would strike the console after 14 degrees.
The narrow doors stay shut: no photo shows what is behind one, except in the bay that stands open.

## Inside

Two units: `cdc6600` (the central computer) and `cdc6600_console` (the console). Further sources, same folders:
**TH5** Thornton's chapter on packaging, `h114/sisus-kaappi-thornton-s15.jpg` and TH page 27; **LP** `llnl-cdc-6600-packaging.jpg`, a wall of modules at
Livermore; **LM** `vcnet-cdc-6600-logic-modules1..4.jpg`; **TQ** `vcnet-cdc-6600-tq-front/-side/-reverse.jpg`, one module from three sides;
**DA** 82100010 (dd60A), Figures 6-2 to 6-5 with their parts lists; **DB** 82103500 (dd60B), Figure 7-2 and the photos of its supplies: a later sister
with another desk but the same assemblies in the housing, photographed far more clearly. DA decides where things stand, DB what they look like.
The photos of both manuals are black and white: **every colour inside the console is an ESTIMATE**.

**Central computer**

| Item | Modelled | Source | Status |
|---|---|---|---|
| Four chassis in a wing, two behind each long face, hinged at the core end like pages of a book | hinge at s 1590 | TH5, TH 27 | arrangement from the book; place of the axis ESTIMATE |
| Opening angles 85 and 38 degrees, doors 90 and 80 | | TH 27 shows a V of leaves | ESTIMATE |
| Narrow door of the left wing stays shut | | no photo shows what is behind it | left out on purpose |
| Chassis | 906 wide, 1780 high, 160 deep | frame jc, CC; depth from two leaves in half a wing | outline SCALED, depth ESTIMATE |
| Module wall | 42 places x 18 rows = 756, pitch 19.7 x 85.5 | count TH5; LP shows about 40 places in a crop that misses both edges | count from the book, pitch SCALED |
| Letters of the rows, strip along the edges | A..R | jc, CC (wiring side) | module side ESTIMATE |
| Which module type stands where, empty places | four types repeated at random | LP, LM for the types | ESTIMATE |
| Module | face plate 18.6 x 82, two boards, body about 65 deep | TQ, LM, and the 64 x 64 x 25 noted for a loose module in `muut/kuvat/cdc6600/RAPORTTI.md` | SCALED |
| Face plate: six test points, four screws, letters | | TQ, LM | SCALED |
| Transistors, resistors, diodes between the boards | 6 + 6 transistors on each open side, two to three rows of parts | TQ side views | outer rows SCALED; the inner parts, colour bands and tracks under parts ESTIMATE |
| Connector | 30 pins in two rows | TQ reverse | count read, length of pins SCALED |
| Wiring of the first chassis | five supply modules over each of two rows, yellow, red, white and violet bundles | jc, KC | large bundles SCALED; single wires invented |
| Wiring of the third and of the rear chassis | repeats the drawing of the right front one | no photo | ESTIMATE |
| Wiring drawn 77 mm deep in the leaf | | the modules need the rest of the depth | ESTIMATE |
| Hoses and cables at the hinge | simplified | jc, KC | ESTIMATE |
| Rear side of the gauge panel, capillaries, its leads | | front KC, CC; no photo of the rear | ESTIMATE |
| Gauge panel | 3 mm narrower on each side than in the closed model, to pass between the posts | | adapted |
| Refrigeration unit | the closed model's unit with more of the thin copper lines, rear added | KC, CC from the front | front SCALED, rear and depths ESTIMATE |

**Console**

| Item | Modelled | Source | Status |
|---|---|---|---|
| Housing lifts off, bezel stays on the desk | one piece: two sides, top, back | DA 6-2, DB 7-2 | that the four sheets come off together ESTIMATE |
| Divider 1A3 on the operator's right | open box 116 x 410 x 212 with a board | DA 6-2, 6-5; DB 7-2 | proportions SCALED, millimetres fitted to the housing |
| Two capacitors and a terminal strip on top | 116 long, 104 high | DA 6-2, DB 7-2 | SCALED; depth ESTIMATE |
| Focus amplifier 1A4 | box with a perforated cover | DA 6-2 | outside SCALED; its inside is not shown and not modelled |
| Clear cover over the divider | left out | DA 6-2 shows only its edges | left out |
| 22 kV supply | black box with a label, white leads | DA 6-2, DB 7-2 | front SCALED, depth and rest ESTIMATE |
| 2000 V supply 1A1 on the operator's left | plate 480 x 175 with terminals, strip, sockets, resistors | DA 6-2, 6-3; DB 7-2 | SCALED from DB; heavy parts behind the plate from the drawing 6-3, their height ESTIMATE |
| Analog preamplifier 1A7 | eleven cards in rails | DA 6-2, DB 7-2 | count read (about 11), faces of the cards ESTIMATE |
| Deflection amplifier 1A2 | 92 x 102 x 240, between the necks | DA 6-4 | proportions SCALED; which end faces the rear ESTIMATE |
| Tubes, shields, straps, neck clamps | shield 300 across, 492 long | DA 6-2, DB 7-2; 12 in tubes in the text | outside SCALED; the tube inside the shield, its base and leads ESTIMATE |
| Order: tube out with its shield, clamp loose, shield off over the neck | steps 7 and 8 | the manual's instructions for replacing a tube | from the manual; both tubes leave together here because the picture is one object |
| Under the desk: blower, 20 V supplies, converters | not opened | photographed only in the dd60B's other desk | left out on purpose |
