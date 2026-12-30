# Silicon Graphics 1600SW: sources

Companion of the O2 (`with` in `o2/spec.json`). The two belong together: `popcorn-01` shows a real pair, and SGI's 007-3921-001 is the
installation guide of the adapter board that an O2 needs for it. That adapter's plate and socket are modelled in the O2 (`o2/rear.py`).
Chosen marks: the early ones, cube and "SiliconGraphics", as on the O2 itself. Photos are for local comparison only and are not in the repo.
Paths relative to `pc/`: `ch` = `tyo/o2/ref/ch-1600sw.jpg` (Centre for Computing History), `popcorn-NN` = `ref/muut/o2/popcorn-o2-NN.jpg`,
`bolo-NNNN` = `tyo/o2/ref/SGI-O2-IMG-NNNN.jpg` (Wikimedia Commons, Rama & Musee Bolo, CC BY-SA 2.0 fr),
`guide` = `tyo/o2/ref/docs/007-3869-004.pdf` (owner's guide); `video-frames/` = `~/kernel-hive-3d/massa/ref/video-frames/`, single pictures from videos.

| Item | What is modelled | Source | Kind |
| --- | --- | --- | --- |
| Panel | 454 x 320.3 x 63.6 mm | guide, table of physical data | MEASURED |
| Foot | 356 x 171 x 19 mm | guide, same table | MEASURED |
| Picture area | 369.6 x 236.5 mm, flat | guide, table 3-1 | MEASURED |
| Height | lower edge 87 mm up, as in IMG 7209; the guide gives ten stops of 9.5 mm | bolo-7209 | SCALED |
| Tilt | upright; the real one tilts +15 / -5 degrees | our choice of setting | - |
| Outline | top nearly straight, 437 mm wide; widest under the middle; 449 mm below; lower edge bowed 10 mm; sharp corners with mitre lines | bolo-7208 | SCALED |
| Frame width | 38 mm above, about 40 mm at the sides and below | bolo-7208 | SCALED |
| Slope of the frame's face | ridge near the edge, 11 mm deep at the picture | shading in ch, popcorn-15 | ESTIMATE |
| Button, lamp | blue button, lamp in a drop-shaped dish; `lamp_monitor` green in use, yellow when saving power (guide, chapter 1; exact shades ESTIMATE) | bolo-7208, ch, guide | SCALED |
| Marks on the front | cube and the wordmark traced for the O2, pale | bolo-7208, ch | SCALED |
| Rear | six rows of vents along the top and round the corners, six round each lower corner, the field between left empty; socket shelf, swell to both sides | popcorn-16, laid out flat with a solved camera; a later "sgi" one | SCALED |
| Rear, behind the column | swell and lowest vents carried on | hidden in popcorn-16; `video-frames/o2/monitor/1600sw-varsi-takaa-5A0EgLXDKb8-04m20s` shows the swell on the right starting thick at the arm and fading out by the lower corner | SCALED / ESTIMATE |
| Height of the swell above the shell | 6 mm on the left, up to 9 mm on the right | popcorn-16 and the same frame, by eye | ESTIMATE |
| Mark on the rear | left out: only the later "sgi" is known from a photo | popcorn-16 | - |
| Rating plate | 66.5 x 87 mm, lower left corner cut in a wide curve; three lines and a bar code drawn. "sgi", part number, model number, rating and maker are left out: partly hidden or of the later version | popcorn-16 | SCALED |
| Shell from the side | tight curve above, long sweep below | bolo-7209 | SCALED |
| Column, side | 335 mm high, 45 mm deep above, 89 mm at the foot, its rear face nearly upright | bolo-7209 | SCALED |
| Column, front | off the middle, blue outer strip rounded from front to rear, sloping flank | bolo-7208 below the panel; popcorn-16 above | SCALED |
| Arm | in the case's colour, 40 mm from column to panel | bolo-7209; colour from `video-frames/o2/monitor/1600sw-varsi-takaa-5A0EgLXDKb8-04m20s`; its width is not seen | SCALED / ESTIMATE |
| Tilt lever | long curved blade that hangs free from the arm, clear of the shell | outline from popcorn-16, lean from bolo-7209, that it stands free from the frame | SCALED; 5 mm thickness ESTIMATE |
| Height lever | blue half-moon tab low on the column's rear, turned down | popcorn-16 and the same frame | SCALED; 12 mm reach ESTIMATE |
| Colours | grey and dull blue | guide ("gray/blue"), bolo-7208, popcorn-01 | SCALED |
| Desktop picture | the museum's own IRIX picture is 1288 x 1024: shown unstretched, black at both sides | - | - |
| Mains lead and power brick | left out | - | - |
