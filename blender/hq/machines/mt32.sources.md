# Roland MT-32 with two Fostex 6301 monitors and its leads: sources

Pictures are in `muut/kuvat/mt32/`, for comparison only; `LAHTEET.md` there gives address, author and licence of each. No picture is used in a texture.

**S** = Roland MT-32 Service Notes, first edition (exploded view, parts list, board layouts), **S3** = the third edition, **W** = Wikimedia Commons `MT 32.jpg` (front),
**R** = Commons `MT-32 f gen.svg` (drawing of the first version's rear), **B** = Commons `Roland MT-32 Oldtype Revision 1 PCB View.jpg`, **D** = dosdays.co.uk, photos of an MT-32 with the first board (outside, rear, inside),
**P** = polynominal.com, photos of an MT-32, **F** = Fostex 6301 catalogue page and outboard-gear catalogue of 1986 (preservationsound.com), **G** = Commons photo of a pair of 6301, **N** = Fostex's own pages and outline drawings of the later 6301B and 6301N,
**A** = `atarist*.py` in this folder.

**Version:** the first one, called "MT-32 (old, without headphones)" in S3, with main board 79377310 00. Its rear has two output jacks and no headphone jack.

x right, y back, z up, millimetres.

## The synthesizer, outside

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Case | 305 x 220 x 51, feet included | S, specifications | MEASURED |
| Front face | leans back 27.6 degrees, 44 mm down the slope; strip over the cover's edge | S exploded view, D W | SCALED |
| Smoked window, opening of the display | 111.8 x 34.3; 70.7 x 10.0 | W, D | SCALED |
| Characters of the display | one row of 20, pitch 3.30, each 2.65 x 4.4 of 5 x 7 dots | the unit is called DM2011 in S; no photo shows lit characters | the opening SCALED, pitch and size ESTIMATE: 20 cells with a common 5 x 7 character that fit the opening |
| Display | dark and blank; node `lcd` | requested | - |
| Buttons | six 7.5 x 8.0, four 19.8 x 8.0, named as printed | W D | SCALED |
| Travel of a button | 1.2 mm | none | ESTIMATE |
| Select/Volume knob | diameter 20.4, 13 deep, dark slot as pointer, 19 dots round it | W D P | SCALED; the pointer's position is free |
| MT-32, Roland | outlines traced from print | S title, carton lid in D | SCALED |
| Other lettering | drawn with Nimbus Sans | W D | wording MEASURED, letter shapes ESTIMATE |
| Rear sockets, from the left as seen from behind | power key, DC IN 9 V, MIDI THRU, OUT, IN, outputs R and L (MONO), FCC notice | R D S | SCALED |
| Power key | latched in, as when the set is on; it moves 1.5 mm | D | place SCALED, travel ESTIMATE |
| Colours | black cover, dark grey-blue front | W D P | ESTIMATE of the exact shades |
| Feet, screws underneath | four flat feet; five screws | S for the screws | places ESTIMATE |

## Lamps

| Lamp | Colour | Place | Meaning | Source | Kind |
|---|---|---|---|---|---|
| `lamp_midi` | green | in the window, under MIDI MESSAGE | a MIDI message arrives | W D; the meaning follows from the print above it | place SCALED, colour D |
| `lamp_speaker_left`, `lamp_speaker_right` | red | speaker's front panel, beside the print POWER | power | F G | colour and place SCALED |

The MT-32 has no power lamp: the lit display shows that it is on.

## Speakers

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Model | Fostex 6301 Personal Monitor, the first grey-beige version | F of 1986 | - |
| Why this one | small self-powered monitor sold for home studios and keyboards; in the catalogue the year before the MT-32 | F | no photo shows it beside an MT-32 |
| Size | 188 high, 120 wide, 118 deep | F | MEASURED |
| Grille, front panel, knob, stripe, mark | from photos | F G | SCALED |
| Rear panel | jacks and mains lead placed as on the later 6301B | N | ESTIMATE for the first version |
| Which jack is the input | the outer one | none | ESTIMATE; the panel's print is left out |

## Leads

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Place of the set | right of the Atari ST; origin at x 560, y -80 of the ST's model (page: 0.56, 0, 0.08) | requested | - |
| MIDI lead | from MIDI IN between the speakers, behind the ST and its monitor, along the ST's left flank to MIDI OUT. It passes under the monitor's hanging mains lead and over the ST's mains lead | A for the socket and the leads | socket MEASURED from the model, route ESTIMATE |
| Five-pin plug, quarter-inch plugs, DC plug | common moulded shapes of the time | none | ESTIMATE |
| Audio leads | L to the left speaker, R to the right | S for the outputs | route ESTIMATE |
| Adaptor's lead and mains leads | run off the rear edge of the desk; the adaptor is not modelled | S names the adaptor, 9 V DC, 650 mA | route ESTIMATE |

## Inside

The board was read from D's photo, squared up and scaled by the pitch of the 32-pin chips: 10 pixels to the millimetre. B is a later revision and served only for colours and type numbers that both share.

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Main board | 240 x 160, seven screws, print MT-32 MAIN BOARD ASSY 79377310 00 | D S | SCALED |
| Chips | 35 with places, cases and type numbers; date codes left out | D S | SCALED; lines too small to read follow the parts list |
| Tracks | invented pattern between the real pads | none | ESTIMATE |
| Capacitors, resistors, coils | places and kinds | D | SCALED, heights ESTIMATE |
| Labels of the control ROMs | A, B and C with figures and red dots | D | SCALED |
| Underside of the main board | tracks and solder | none | ESTIMATE |
| Chassis | grey-green sheet, low side walls, notched flange, seven posts | D S | SCALED, heights ESTIMATE |
| Power supply | none for the mains; converter on the main board, 7805 bolted to the right side wall | S D | MEASURED as to kind, place SCALED |
| Switch board, volume board, display unit | behind the front panel, brown boards | S exploded view and layouts | outline SCALED, details of the display unit ESTIMATE |
| Ribbons and wires | two ribbons, wires in the colours of D | D S | number of wires in a ribbon ESTIMATE (six drawn), route ESTIMATE |
| Order of opening | cover, front panel, main board | S exploded view | MEASURED; the chips are soldered in reality, except the control ROMs, and are lifted here to show them |
