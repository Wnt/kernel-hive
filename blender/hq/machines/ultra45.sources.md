# Sun Ultra 45: what each detail is modelled from

Code: `ultra45.py`, `ultra45_case.py`, `ultra45_rear.py`, `ultra45_art.py`; monitor, keyboard and mouse are imported unchanged from `ultra.py` (their rows are in `ultra20.sources.md`).
"Handbook" is the Sun System Handbook's page of the machine: front zoom at 2.30 pixels a mm and rear zoom at 2.31, both straight on. "Service manual" is Sun 819-1892-12,
"Installation Guide" 819-1891-11, "Just the Facts" Sun's sales document of 10 December 2007. "Unit photos" are OSnews' pictures of a used machine; the stickers on it are left out.
The photos were looked at and measured; nothing of them is in this repo. MEASURED: a figure printed by Sun. SCALED: read off a photo or a drawing.

| Item | What is modelled | Source | Status |
|---|---|---|---|
| Case size | 445 high, 205 wide, 569.15 deep | Service manual, table B-1, figure B-1 | MEASURED |
| Size with the stabilizer out | 462.10 high, 274.78 wide; the lean of the case (1.74 degrees) follows from the height | Service manual, table B-1, figure B-2 | MEASURED, lean calculated |
| Front bezel, media panel, mesh opening | positions and radii | Handbook, front zoom | SCALED |
| Bezel depth | 20.2 mm | unit photo 4 (19.4) and service manual drawing (20.7 to 21) | SCALED, within 4 % |
| Front mesh | flat-topped hexagons, columns 4.35 apart, pitch 5.02, 4.1 across flats, about 2,800 holes | Handbook, front zoom | SCALED |
| Depth of the mesh behind the bezel | about 10 mm | unit photo 4, camera fitted to the case's corners | SCALED |
| Disc slot, eject and power buttons, two lights, their symbols | places, sizes; lights drawn unlit | Handbook, front zoom; unit photo 4 | SCALED |
| Front USB (2), microphone, headphones | places, order, colours | Handbook, front zoom; Installation Guide | SCALED |
| Badge and "Ultra 45" plate | places, sizes, colours | Handbook, front zoom; unit photo 4 | SCALED, thickness ESTIMATE |
| Sun mark (badge, side cover, rear label) | shared outline used on the Ultra 20 | see `ultra20.sources.md` | drawing |
| Mark on the side cover | 238 mm wide, 257 mm from the rear edge | unit photos 1 and 4, rectified by the case's corners | SCALED |
| Side cover, handles | 79 x 63 mm, 48 mm from the cover's ends; pale frame, latch, rib, hollow | unit photos 1 and 4 | SCALED, depth ESTIMATE |
| Stabilizer | loops, bar and disc, blue-grey plastic | Service manual, figure B-2; unit photo 4 | SCALED; disc and underside ESTIMATE |
| Right-hand side | plain folded sheet | none found | PENDING, photo requested |
| Underside, pads | four round pads | none found | PENDING, photo requested |
| Rear panel, folded rim, 40 rivets, lock slot, padlock staple | places and sizes | Handbook, rear zoom | SCALED, staple's reach ESTIMATE |
| Rear hole fields | 45 rows of 14 with the two steps, 40 rows of 2 beside the ports, 11 rows in the supply; pitches 5.70 x 4.82, 5.62 x 4.78, 5.70 x 4.86 | Handbook, rear zoom, rows and columns counted | SCALED |
| Port recess | outline SCALED, 24 mm deep | Handbook, rear zoom | depth ESTIMATE |
| Audio out and in, TTY B and A, four USB, two Ethernet | places, order, colours, symbols | Handbook, rear zoom and rear callout | SCALED; pin pitch from the connector standards |
| Five blank slot covers, round bars, slot label | PCI-E 2, 1, 0 and PCI-X 1, 0 with their small print | Handbook, rear zoom; slot types in the service manual | SCALED |
| Graphics card | Sun XVR-100 in PCI-X 0: HD-15 and DVI-I on a black bracket | Handbook, rear zoom and option list | SCALED; the two names pressed into the bracket are left out |
| Regulatory label | wording and marks as far as they can be read; model number left empty, approval numbers drawn as strokes | Handbook, rear zoom | SCALED |
| C14 inlet, earth pin up, volts label | place, size, wording | Handbook, rear zoom; inlet from IEC 60320 | SCALED |
| Parts seen through the holes | colour and place only | Handbook, both zooms | depth ESTIMATE |
| Clear access panel with its three slides | outline and slides | Handbook, left side open; service manual | SCALED, thickness ESTIMATE |
| Service label inside the cover | layout, headings, simplified drawings | unit photo of the inside of the cover | SCALED |
| How the panels come off | cover tilts out at the bottom, then the access panel; media module and supply slide | Service manual, chapters on replacement | document; length of the slides chosen for the display |
| Keyboard and mouse | Type 7 and three-button mouse, the Ultra 20's | "Just the Facts": kit X3738A (320-1367, 371-0788); it says the Type 6 kits do not work | document |
| Monitor | 24.1-inch LCD X7197A (365-1423), the Ultra 20's | service manual, table 1-4, lists a 24-inch 1920 x 1200 LCD; X7197A was on sale until 9 June 2006 and the Ultra 45 from March 2006. From August 2006 the successor X7203A (365-1427) took its place | document, choice of the earlier one |
| Monitor on the HD-15 port | the XVR-100's DVI port cannot drive 1920 x 1200 | Sun's data of the card | document |
| Keyboard on a rear USB port, mouse on the keyboard | which of the rear ports is free to choose | Installation Guide, step 2 | document |
| Tower on the left of the monitor | | Installation Guide, figure 1-7 | document |
| HD-15 plug, its thumbscrews, cable routes | | none found | ESTIMATE |

Left out: serial and asset labels, the stickers of the used machine, approval numbers that cannot be read, the names pressed into the card's bracket, the power cords, the inside.

| View | Photo it is set beside |
|---|---|
| `ref_edesta` | Handbook, Ultra45_front_zoom.jpg |
| `ref_takaa` | Handbook, Ultra45_rear_zoom.jpg |
| `ref_kylki` | OSnews, ultra45_4.jpg (camera fitted to 16 points, rms 5.5 pixels of 2,220) |
