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
| Colour plate and lamp | 35 x 13 mm, red, green and blue bars, "ON", red lamp 6.5 x 3.2 mm | gallery 01, 02 | SCALED |
| Drive label | 95 x 139 mm, key numbers and master colour chart (27 colours), CPC6128 | British close-up from computinghistory.org.uk in `open-sources-2026-12-22/cpc/`, gallery 01 | SCALED; text read letter by letter |
| 3-inch drive front | slot 84 x 7.7 mm with flap, finger notch and pad, lamp, ribbed eject button | F and S drive close-ups | SCALED |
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
