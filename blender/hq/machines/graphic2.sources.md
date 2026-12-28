# Bell Labs GRAPHIC-2: sources

The console that stood beside the PDP-7 on which Space Travel and the first Unix were written. **No photograph of a GRAPHIC-2 has been found**, neither of the one on the PDP-7 nor of a later one, so this model is put together from what the papers name.

What is known:

- D. M. Ritchie, "The Evolution of the Unix Time-sharing System": the PDP-7 was little used, had an excellent display processor, and the whole system was used as a Graphic-II terminal.
- W. H. Ninke, overview paper on GRAPHIC-2 (Bell Telephone Laboratories; mirrorservice.org, `att/Bell_Labs/graphics-2`), page E67: the picture tube of the console is **"a slightly modified D.E.C. Type 343 Slave CRT Display"** with 1024 x 1024 positions; the user has a light pen, a keyboard with the full ASCII code, and eight push buttons.
- Bell Labs' hardware memorandum of April 1968 and reference manual of September 1967 (same place): the program lights the push buttons one by one; the keyboard gives seven bits; four levels of brightness.

So the display processor, the keyboard and the push buttons were Bell Labs' own, but the tube stood in a monitor made by DEC. That is not the Type 340: the 340 is the display processor with its monitor, the 343 only the slave monitor of the same family.

**What is not known of the PDP-7 version.** All three papers describe the GRAPHIC-2 on a PDP-9. That the first one, on the PDP-7, had the same monitor, keyboard and buttons is an ESTIMATE. A blog post on that PDP-7's service list (D. Losh) gives a 340 display and a 370 light pen in 1965 and an unknown custom display in 1969.

P-343 = photograph of a DEC Type 343 at the Computer History Museum, catalogue number 102621962: its places and sizes were worked out from
the width of the cabinet. FILM = "The Incredible Machine", AT&T, 1968 (archive.org): a PDP-7's display and a light pen of Bell Labs at work, 9:19 to
10:30. G-1 = W. H. Ninke, "GRAPHIC 1", Fall Joint Computer Conference, 1965. H-340 = DEC Precision CRT Display Type 340 manual; F-75 = DEC Light Pen Type 370 manual; both mirrorservice.org. MEASURED = printed dimension; SCALED = measured in a picture; ESTIMATE = no source shows it.

| Item | Modelled | Source | |
|---|---|---|---|
| Cabinet: the display bay of a Type 340 | 559 x 845 x 1756 mm, with end panels on both sides | H-340, height and figure 1-1 | MEASURED; that a Type 343 had this bay is an ESTIMATE |
| Colours: blue, off-white, charcoal, aluminium | as our PDP-7 | text of H-340 | tones ESTIMATE |
| Table | 495 x 489 mm, top at 698.5 mm | H-340 | MEASURED |
| Tube plate | 480 x 465 mm, leans back 30 degrees | H-340 text; P-343 gives 488 +- 21 x 435 +- 18 mm and 22 +- 4 degrees | angle MEASURED in H-340, plate SCALED; the two do not agree on the angle |
| Glass | round, opening 356 mm, radius 1016 mm | H-340 (16ADP7A, 40 in) | radius MEASURED, opening SCALED |
| Picture | a square of 238 mm | H-340, 9 3/8 inches | MEASURED |
| Name strip, ribbed panels, dark brow over the tube, oval hole, two screws, knob | strip 1203 to 1244 mm; see `graphic2_layout.py` | P-343 | SCALED |
| Words on the name strip | DEC's name, PRECISION DISPLAY 343 | P-343 | drawn anew |
| Cord of the light pen | over the table, up the right edge of the plate, into the oval hole | P-343 shows a lead on that way | what it belonged to is not said: ESTIMATE |
| Rear doors | two leaves | H-340 text | shape ESTIMATE |
| Casters, two screw pads in front | as the PDP-7 | H-340 figure 1-1 | look ESTIMATE |
| Keyboard | four rows in the order of the Teletype Model 33 and a space bar | only "ASCII, seven bits" is known | shape, order, colours ESTIMATE |
| Push buttons | eight in a row, 0 to 7, in a low dark box | number and light: Bell Labs; box: brochures of DEC's 338 and 339 | arrangement, size, colour of the light ESTIMATE |
| Light pen | metal barrel with a thumb slide, black collar, white tip | FILM; F-75 | SCALED by eye |
| Holder of the pen | block with two forks | | ESTIMATE |
| Place beside the PDP-7 | at its right end, turned 30 degrees to the operator | DEC's PDP-7 brochure shows a machine with its display bay so | the place at Bell Labs is unknown: ESTIMATE |

## The picture

The machine drew on a square of 9 3/8 inches (238 mm) in the middle of the round tube, and so does the model. The station's stream shows the Teletype's
paper and the display side by side; the hall lays only the display on this glass (`spa/src/museum/hall/surfaces.ts`).

`graphic2_screen.webp` is a drawing of our own for the time before a stream arrives. It is made of dots, as the memorandum of 1968 has every
line and letter: 1 microsecond for a dot, and in scale 2, 4 or 8 only every second, fourth or eighth place is lit. Its colours are
those of phosphor P7 (tube 16ADP7A in H-340; G-1: a blue flash, a yellow glow that stays); the tones are an ESTIMATE.

## Lamps

`lamp_button_0` to `lamp_button_7`: the push buttons PB0 to PB7, lit by the program. The station sends them as `button` (docs/guests/pdp7.md). Unix and Space Travel leave them dark.

## Inside

After H-340, figures 1-1, 4-1, 4-2 and 4-3. The order of the steps is that of its pages 4-19 to 4-21, "removing the tube". What is shown is a Type 340's display bay; what a Type 343 held is not proven.

| Item | Source | |
|---|---|---|
| Two racks over the tube: deflection logic, deflection amplifiers | figure 1-1, racks R and S | places SCALED; every module, its colour, the transistors: ESTIMATE |
| Supplies 770 and high voltage below | figure 1-1, racks Y and Z | insides and heights ESTIMATE |
| Plenum door with a supply 728 | figure 1-1 | looks as on our PDP-7; height on the door ESTIMATE |
| Component mounting plate | figure 4-1 | layout SCALED, size and place in the bay ESTIMATE |
| Casting, shield, socket, centering magnet, danger label | figure 4-2 | shapes SCALED by eye, sizes ESTIMATE |
| Coils with main ring, retaining ring, bolts | figure 4-3 | the same |
| Tube, length 520 mm behind the glass | | ESTIMATE |
| Fan | from the PDP-7 | ESTIMATE |

Left out: the cables between the parts, the clear plastic sheet that lies on the tube, and the optional Sylvania data tablet and Data-Phone.
