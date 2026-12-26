# Amstrad CPC 6128 and CTM644: what each detail is based on

British set (QWERTY, "AMSTRAD" plate). Paths starting with `ebay-2026-12-22/`, `open-sources-2026-12-22/` and `video-frames/` are local comparison
pictures that are not in the repository. "Gallery" is `spa/public/posters/amstradcpc/gallery/`. "Service manual" is
`open-sources-2026-12-22/cpc/` (CPC 6128 service manual, scanned pages). Abbreviations: S = `ebay-2026-12-22/amstrad-cpc/860208947430`
(Schneider unit: same mouldings, other badge), F = `.../960295790867` (Amstrad unit with a French keyboard), M = `.../189042090483`
(Amstrad CTM644), N = `.../267749293207` (Schneider CTM644). V = `video-frames/cpc/` (stills of an
Amstrad 6128 and of three Amstrad CTM644). MEASURED, SCALED and ESTIMATE as in `HQ-MODELS.md`.

**Rear of the computer:** places scaled from S, then checked against V `ports/takaa-*`, which show an Amstrad unit: same comb, openings,
sockets and moulded words. The bare edge connectors follow F, gallery 04 and V, because the Schneider has Centronics sockets there. This
settles request 147. V also settles request 149, and request 150 but for the words by the preset controls.

| Item | What is modelled | Source | Status |
|---|---|---|---|
| Computer, size | 510 W x 48 H x 170 D mm | service manual p. 31 | MEASURED |
| Case profile | rear band 27 mm deep at 44.5 to 43 mm, deck sloping from 40.5 to 28.3 mm, level drive housing | S side and rear photos, gallery 01 | SCALED |
| Rear comb | 89 notches at 5.08 mm pitch over the top rear edge, even from the plate to the drive; 11 of them have a floor; 7 tall slots by the drive | gallery 01, S and F rear, V `ports/takaa-*`; counted | SCALED |
| Keyboard | 74 keys, British QWERTY, 18 units of 19.05 mm wide, 5 rows | gallery 01 and 02; count: service manual p. 31 | MEASURED count, SCALED places |
| Key colours | every cap light grey with dark grey legends (the green and blue keys belong to the CPC 464) | gallery 01, 02 | SCALED |
| Cap shape | cylinder dished side to side out to the front edge, 10.4 mm high; RETURN with a ledge at its upper left, same grey, 2 mm lower | F side close-up, F 04, V `keyboard/nappaimisto-nimikilpi`, `open-sources-2026-12-22/cpc/nappaimisto-viisto-museo-1.jpg` | SCALED, height ESTIMATE |
| Legends | shifted sign above, words in small capitals, slashed 0 also on f0, italic f | gallery 01, museum photo as above; read key by key | SCALED |
| Name plate | 121 x 13.2 mm, solid AMSTRAD letters, "128k Colour Personal Computer" | gallery 01; letter shapes traced from the service manual cover | SCALED; square-on close-up PENDING request 148 |
| Colour plate and lamp | 35 x 13 mm, red, green and blue bars, "ON", red lens 6.5 x 3.2 mm, dark while off (`lamp_power`) | gallery 01, 02; lit: F 10 ("marche" on the French unit); off: `open-sources-2026-12-22/cpc/muu-levyasema-fnappaimet-1.jpg` | SCALED; lit colour #ff2438 by eye |
| Drive label | 95 x 139 mm, key numbers and master colour chart (27 colours), CPC6128 | British close-up from computinghistory.org.uk in `open-sources-2026-12-22/cpc/`, gallery 01 | SCALED; text read letter by letter |
| 3-inch drive front | slot 84 x 7.7 mm with flap, finger notch and pad, lamp, ribbed eject button | F and S drive close-ups | SCALED |
| Drive lamp `lamp_fd0` | red lens 6.6 x 3.6 mm at the lower left; lit while the disc is read or written | user manual, chapter 1 page 14 (archive.org, amstrad-cpc-6128-user-manual); unlit: S 05 | SCALED; no photo shows it lit, colour as the ON lamp: ESTIMATE |
| Flap `flap_fd0` | shut in the model as in S 05; swings inwards on its upper edge, 84 degrees in 0.25 s | S 05 (shut), F 06 (a disc in the slot, the flap out of sight) | shut state SCALED; hinge, angle and time ESTIMATE |
| Behind the flap | room 38 mm deep with a steel floor, two black rails and the hub | drive from above, V `drives/3-tuuman-asema-irti` | ESTIMATE; in the opened machine the works of `cpc_opendrive.py` stand there |
| Eject button | goes in 3.4 mm; it frees the disc and opens nothing | user manual, same page | travel ESTIMATE |
| Monitor lamp | none | M, N, V `monitor/*`, `logos/ctm644-alalista*` show no lamp | - |
| Printer edge connector | 17 contacts a side, 2.54 mm pitch, x -199.5 | F rear close-up, gallery 04; place from S | SCALED |
| Expansion edge connector | 25 contacts a side, 2.54 mm pitch, x -115 | same | SCALED |
| Disc drive 2 edge connector | 17 contacts a side, x +21 | same | SCALED |
| 12 V lead | fixed lead leaving the case at x -62.8 | S rear, F rear | SCALED |
| 5 V DC socket | 11 mm square hole with coaxial jack, x -45 | S rear | SCALED |
| Monitor socket | 6-pin DIN, x -24.8 | S rear; pins: service manual | SCALED |
| Power switch, volume wheel | slide switch x 75, wheel x 111 with fine teeth where it shows, "-" and "+" | S rear, V `ports/takaa-oikea-paa` | SCALED |
| Side panel | sunk 1.7 mm, black strip of the tray showing up to 10 mm below it | F and S left side | SCALED |
| Tape socket | 5-pin DIN on the left side | F and S left side | SCALED |
| Joystick port | male DE-9, black | same | SCALED |
| Stereo socket | 3.5 mm jack, bright ring | same | SCALED |
| Underside | vents, 7 screw wells, 6 feet, hatch, label 50 x 50 mm; the serial number box is left empty | F underside, rectified; label text V `logos/pohjan-kilpi` | SCALED |
| Opening | seven screws below and two on the right side, cover with the keyboard lifts off | service manual exploded drawing | SCALED |
| Monitor, size | 375 W x 340 H x 365 D mm | service manual p. 31 | MEASURED |
| Picture tube | 14 in, glass opening 296 x 224 mm, radius 580 mm, nearest point 30 mm behind the frame | M and N front photos; the curve of the lower hood edge in M agrees with this radius | opening SCALED; radius and depth ESTIMATE |
| Monitor front frame | flat face, flat chamfer, dark groove across the top and down both sides 28 mm behind the face | N 04, 06, 07, V `monitor/ctm644-kylki-lahelta` | SCALED; depth of the groove ESTIMATE |
| Monitor front | hood with a sloping floor, strip below with badge, 12 V socket, power button | M front, rectified | SCALED |
| Monitor badge | outline AMSTRAD letters, 45 mm wide | M 02; letters traced from the service manual cover | SCALED; checked against V `monitor/ctm644-alalista-lahelta` |
| Type plate on the strip | "CTM 644" over "Colour Monitor", grey on a dark plate | V `monitor/ctm644-alalista-lahelta` | SCALED |
| 12 V socket in the strip | arched opening, "12V DC" below it | same | SCALED |
| Handle | folds into a U-shaped recess in the top, ribbed | N and M top views | SCALED |
| Rear vents | 40 columns of slots on the slope and 7 short ones above the niche, sunk cross ribs, 17 on the neck box, 21 on the lower panel; counted | M and N rear, rectified; N 05, M 03 | SCALED |
| Screw recesses | two deep ovals in the rear-facing band, either side of the handle | M 03 | SCALED, depth ESTIMATE |
| Warning label | 112 x 57 mm, white on dark blue, CTM 644-2, 245 V; the serial number box is left empty | V `logos/ctm644-takakilpi`; place M rear | SCALED |
| Preset controls, cord hooks | a knob, a hole and two hooks whose end bars run outwards, on the lower rear | N rear, V `monitor/ctm644-takaa-*` | SCALED; the words by the knob are readable only on a Spanish unit and are left out, PENDING request 150 |
| Brightness knob | round knob, 11 mm, raised rim round a hollow centre, low on the right side of the front cabinet, the word in a sunk field above it | V `monitor/ctm644-kylki-*` | SCALED; the word is partly legible ("...HTNESS"); a Spanish unit has BRILLO |
| Mains lead exit | from under the rear edge, lower left seen from behind | V `monitor/ctm644-takaa-*` | side SCALED, exact place ESTIMATE |
| Mains lead and plug | round lead along the desk to a dark British 13 A plug, pins up | lead: V `monitor/ctm644-takaa-ala-nupit`; no photo shows the plug, an ordinary BS 1363 one stands in | lead SCALED, its length and the plug ESTIMATE |
| DIN lead | monitor to MONITOR socket, 6 pins | cable page of the user manual in `open-sources-2026-12-22/cpc/`, gallery 04 | SCALED |
| 5 V lead | monitor to 5V DC socket, barrel plug | same | SCALED |
| 12 V lead | computer to the 12V DC socket in the monitor front | same, N 02 | SCALED |
| Where the two leads leave the monitor | below the front edge, 28 mm left of the 12 V socket and 10 mm left of it | N 02, gallery 03, V `*/ctm644-alalista-*` | SCALED, about 10 mm |
| Lead lengths, coils | a coiled stretch in each of the three leads | same drawing, museum photo, gallery 04 | coils SCALED, lengths ESTIMATE |

## Inside

The opened computer (`cpc_open.py`, `cpc_openboard.py`, `cpc_opendrive.py`, `cpc_layout.py`, `cpc_inart.py`). Board revision: Amstrad Z70290, "R1 6", "94HB",
copyright 1985, with the 40010 gate array and no heat sink. V = video stills in `video-frames/cpc/internals/sisus-*` (Amstrad 6128 with English keys),
G = gallery 04 (a second Amstrad 6128 with the same board), D = "Servicing the Amstrad CPC6128 Disk Drive" on dataserve-retro.co.uk, SM = Amstrad service
manual, which shows the earlier board Z70210. Pictures were used for comparison only; every label and both faces of the board are drawn.

| Part | What was read | Source | Status |
|---|---|---|---|
| Board outline, chips, screws | squared-up still, 7 pixels to 1 mm, tied to the 0.1 inch pin rows and to the three edge connectors of the closed model | V, checked against G | SCALED |
| Chip markings | read where legible: Z80, ROMs, AY-3-8912, 8255, 6845, RAM, HAL, 40010, Z765A, SED9420C, IC114, IC115, IC205, IC209 to IC212; maker's triangle on the 74LS chips; date lines left out | V, G | SCALED |
| Type numbers of IC101, IC104, IC105, IC106, IC109, IC110, IC112, IC113, IC203, IC206, IC207, IC208 | not legible in the photos; types as in the parts list for the earlier board | SM parts list | ESTIMATE for this revision |
| Earth wire | from the board's right edge over the floor to the front screw of the drive's angle | V, G | SCALED |
| Mould mark | four round marks and "D-4G13" on the floor | V | SCALED |
| Dark walls and ledge behind the rear openings (in the lid), black strip on the floor below them | not on the real machine: they keep light out, so that the closed state looks as the closed model does | - | added |
| What lies under the leads (IC203, audio amplifier, small headers, 12 V filter) | places from the board drawing | SM p. 16 | ESTIMATE for this revision |
| Copper traces, solder side | general run and pour only, pads under every part | V; no picture of the solder side | ESTIMATE |
| Resistor bands, capacitor values | not read | - | ESTIMATE |
| Heights of parts and connectors | usual sizes of the types | - | ESTIMATE |
| Leads to switch, volume control, drive | course, colours, cable tie, clip | V | SCALED; the ribbon under the drive ESTIMATE |
| Keyboard back plate | grey steel sheet 363 x 116 mm with a step at one corner, holes, label (numbers left out) | V | left half SCALED, right half ESTIMATE |
| Keyboard frame, plungers, contact foil | - | SM p. 3 | ESTIMATE |
| Loudspeaker, lamp board | 40 mm, in the lid | SM p. 3 | place ESTIMATE, behind the tall slots |
| Case posts | at the seven screws, two of them through the board | V, closed model | SCALED, heights ESTIMATE |
| Drive EME-155, top | loading plate, head lever, motor, stepper motor, sensors | V, `drives/` stills | SCALED, heights ESTIMATE |
| Drive, underside | control board PT NO. 30001, flywheel, belt | D, SM p. 37 | SCALED; single small parts on the board not placed one by one |
| Belt | 230 mm round, flat, 3 x 0.6 mm | sellers of spares | length from sellers, section ESTIMATE |
| Order of opening | screws below and at the side, lid turned over to the left, plugs, drive, board | SM p. 3, D | - |
