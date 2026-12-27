# Dragon 32, power supply, joystick and Fidelity 14 inch television: sources

MEASURED: a published figure. SCALED: from photos through a numeric camera fit (six photos of one machine, 1.1 px rms in a
2000 px frame), tied to the published depth of 375 mm; the key pitch then comes out at 19.05 mm, which confirms the scale.
ESTIMATE: no source gives it. All photos were compared locally only; none is in the repository and all artwork is drawn.

Photo names: "more" = `dragon32-refs/more/` (kotelo-ylhaalta-logo, kotelo-sivu-vasen, kotelo-sivu-oikea, kotelo-takaa,
kotelo-edesta, kotelo-pohja, kotelo-pakkauksessa-johdot, pistoke-virtalahde, pistoke-joystickit). Numbers =
`dragon32-refs/photos/<listing>/<picture>`. "gallery" = `spa/public/posters/dragon32/gallery/`.
"open" = `dragon32-refs/open-sources/`. "video" = `dragon32-video-refs/dragon32/` (frames of three British machines).

## Computer

| Item | Modelled | Source | Basis |
|---|---|---|---|
| Outer size | 324 x 375 x 95 mm published; modelled 330.6 over the seam, 321 over the deck, 379.6 deep over both lips, 92 with feet | Computer History Museum catalogue; more/kotelo-* | MEASURED for the scale only. Against the catalogue the model is 2.0 % wider at the seam, 1.2 % deeper over the lips and 3 mm (3 %) lower; the photos agree with each other and with the key pitch, so the shape was not stretched |
| Section, step, deck, rear slope, seam, skirt, belly | `dragon32_case.py` | more/kotelo-sivu-vasen, -sivu-oikea, -takaa, -edesta, -pohja | SCALED, about 1 mm |
| Edge radii | 1.7 upper, 2.2 lower | same | SCALED by eye |
| Wall thickness, inside of the case | 2.5 mm, plain | none | ESTIMATE |
| Smooth field round the keys, and on the rear edge | 291 mm wide, corners 4 mm | more/kotelo-ylhaalta-logo, -edesta, -takaa | SCALED; step of 0.3 to 0.4 mm ESTIMATE |
| Key opening | stepped outline | more/kotelo-ylhaalta-logo | SCALED |
| Nine grooves | 3 mm wide, pitch 6.0 mm | more/kotelo-ylhaalta-logo, -sivu-vasen | SCALED; depth 2.6 mm SCALED from the notches at the side |
| Ventilation slots | 2 x 9, 3.1 mm, pitch 11.07 mm | more/kotelo-takaa | SCALED |
| Ribs behind the slots | one a slot | 287771296325/13 | place by eye, size ESTIMATE |
| Badge | 172.8 x 22.4 mm; dragon, DRAGON 32 in rainbow colours, DATA LTD. | more/kotelo-ylhaalta-logo; dragon traced from 287771296325/18 | SCALED, drawn |
| Keys | 53, pitch 19.05 mm, stepped 0.5, 0.25, 0.5; legends | more/kotelo-ylhaalta-logo, -edesta; gallery 05 | SCALED, drawn with a stroke font |
| Space bar | 152 mm, off centre by 8 mm | same | SCALED |
| Board under the keys | light tan, 301 x 96 mm, black switches on it, a small black bracket with a screw at each end | video/internals/avattu-suoraan; open/muu-sisus-nappaimisto-1 | SCALED about 3 mm; thickness and depth under the keys ESTIMATE |
| Black sheet under the key opening (`fill_gap`) | goes up with the lid, absent in the open version | more/kotelo-ylhaalta-logo: the gaps round the keys look black | stand-in |
| Screw posts in the lower half | four in the corners (x 151), two small ones in front of the space bar (x -39 and 40, y 13) | same two photos as the board | SCALED about 2 mm; heights ESTIMATE |
| TRANS. SUPPLY | 9 way D plug, pins, in a sunk field | more/kotelo-takaa; 287771296325/13 | SCALED |
| ON/OFF | black push button | same | SCALED; travel ESTIMATE |
| MONITOR | 5 pin DIN, 180 degrees, set back, dark grey face | more/kotelo-takaa; 287771296325/13 | SCALED; colour by eye |
| J.STK left and right, TAPE | 5 pin DIN behind one long opening; joysticks 240 degrees, tape 180 | 287771296325/17 | SCALED about 1.5 mm |
| RESET | black button, 8.5 mm, stands 7.5 mm out of an 11.2 mm hole | video/ports/vasen-kylki-din-lahelta, -liittimet; more/kotelo-pohja | SCALED, about 1 mm |
| P I/O | 2 x 10 pins in a blue shroud with ejectors | 287771296325/17; video/ports/vasen-kylki-kokonaan; colour, slots, ears and depth: opened issue 6 machine (257798554675) | SCALED; depth ESTIMATE |
| TV | phono socket, 8.3 mm, ends 1 mm inside the wall in a 14.5 mm hole; grey insulation, bright tin of the modulator behind it | place 287771296325/17; look and depth video/ports/vasen-kylki-liittimet, -kokonaan, -suoraan | SCALED, about 1 mm |
| Moulded words on the skirt and the rear | TV, RESET, L J.STK, TAPE, R J.STK, P I/O; TRANS. SUPPLY, ON/OFF, MONITOR | 287771296325/13, /17; more/kotelo-sivu-vasen, -takaa | SCALED; relief 0.4 mm ESTIMATE |
| Cartridge port | mouth, black guide, 40 way edge socket | more/kotelo-sivu-oikea; 287771296325/14 | SCALED; depth of the guide ESTIMATE |
| Underside: feet, pegs, hole, label | feet of grey blue rubber, sloping sides, flat top half as wide | more/kotelo-pohja; video/case/pohja-jalka-ja-sinetti | SCALED |
| Sunk strip in front of the belly | 21 mm front to back, between sloping walls at x 135 to 140, which run out at the front edge | more/kotelo-pohja (through the camera fit); video/case/pohja-jalka-ja-sinetti, -kokonaan | SCALED; depth 4.5 mm near the belly and the eased corner ESTIMATE |
| Joints of the mould | hair lines: rear x 11 to 19 and -97 to -105, left side y 111 to 107 and 316 to 319, all leaning (lower end to upper end) | more/kotelo-takaa, -sivu-vasen (through the camera fit) | SCALED; the line at y 316 is faint; relief 0.14 mm ESTIMATE |
| Rating label | text; the serial number is left out | 287771296325/12 | SCALED, drawn |
| Red seals over the four screws | 15.6 mm wide, 32 mm long in front (y 2.7 to 34.7), 27 mm at the rear; the first line of the text nearest the belly | more/kotelo-pohja (through the camera fit); video/case/pohja-jalka-ja-sinetti | SCALED, drawn |
| How the case opens | four screws under the seals, top half lifts off, keyboard stays | screws: more/kotelo-pohja; keyboard on the lower half: open/muu-sisus-nappaimisto-1 | order of steps SCALED from photos, lift height free |

## Power supply, joystick, leads

| Item | Modelled | Source | Basis |
|---|---|---|---|
| Power supply | 92 x 60 x 48 mm, seam, notches, raised text | more/pistoke-virtalahde | SCALED, about 5 % |
| Its plug | blue grey hood, lead leaves at a corner | more/pistoke-virtalahde | SCALED; the skirt that goes into the computer ESTIMATE |
| Its feet and underside | plain | none | ESTIMATE |
| Joystick | head 65 x 73 x 34, 166 mm long, label, red button, dragon in relief | more/pistoke-joystickit; open/muu-joystick-1 | SCALED, about 5 % |
| Joystick underside | plain | none | ESTIMATE |
| DIN plug | metal sleeve, black grip | more/pistoke-joystickit | SCALED; pins not visible and not modelled |
| Aerial lead | grey, moulded phono plug pushed 6.5 mm into the hole over the socket, metal aerial plug | more/kotelo-pakkauksessa-johdot | SCALED roughly; how far it goes in follows from the depth of the socket |
| Mains plugs | leads run over the rear edge of the desk | more/pistoke-virtalahde shows the plug | left out on purpose |
| Colours | case, keys, supply | more/*, gallery 01, 03, 05 | by eye |

## Television

Shared model `tv_fidelity14.py`; its sources are in `spectrum.sources.md`. A Fidelity set with the Dragon is a typical
pairing, not a documented one: ESTIMATE. The picture is the station's own `desktop.webp`.

## Inside

Main board: **"DRAGON DATA LTD CPU UK 32K MKII ISSUE 6 (P/N.48127)"**, TCL 8322, with sixteen 4116 memory chips. Chosen because one
such machine is photographed straight from above, whole and in quarters, with its text readable. Power board: the blue "Iss. 3"
that the same machine has; its rear half, which those photos cut off, is filled in from open/muu-sisus-nappaimisto-1. It is the board of the Dragon 32, not of the 64: two PIAs, two 8 KB ROMs, no serial port.

| What | Source |
|---|---|
| Main board: every chip, connector and small part, print, outline, holes; the boards in the case; cartridge cover; both ribbons | sale photos of an issue 6 machine (listing 257798554675), for comparison only |
| Power board with a readable layout; heat sink, modulator, order of the parts along the rear | open/muu-sisus-nappaimisto-1 (blue board); video/internals/avattu-suoraan (brown board, same layout) |
| Heat sink and its three regulators from close by; solder side of the keyboard ("A/W 107044-1F"), its ribbon and white socket | exxosforum.co.uk, thread on a Dragon 32 repair |
| Heights of the parts, brackets, ribs and posts of the base, stripped power board | retrohax.net, "Dragon 32" (issue 2 main board) |
| Voltages, regulators, wiring of the power board | Dragon Data drawing "P.S.U.", 1-4-82, as shown at retrohax.net |
| Lid from inside; solder side of a main board | video/internals/kansi-sisapuoli-suoraan; video/pcb/emolevy-alta (an older issue) |

SCALED: main board squared up at 2400 x 1700 px, 0.1004 mm a pixel across and 0.0993 from front to rear, from the 2.54 mm pin
pitch. Reset button, three DIN sockets and printer port then land on the openings of the closed case within 0.7 mm; the cartridge
connector was 2.3 mm off and stands where the closed model has it. The power board is read from the video frame within about 2 mm.

ESTIMATE:
- solder side of the power board: no picture (requested); only the pads are known, the tracks between them are plain;
- solder side of the main board: colour, ground areas and character from an older issue, pads from the issue 6 front; a small router
  (dragon32_tracks.py) joins pads that stand near each other, so which pad goes to which is invented;
- heights of both boards over the floor, of the parts, of the heat sink (17 mm over the board) and of the modulator;
- walls of the cartridge cover: its top, hole, feet and screws are in the photos; the slit over the pins of the connector is closed by a
  black strip, because photos of the port show plain black there. Under the cover is the light floor of the case (listing 287771296325, 14);
- dark lip inside the seam, narrow flanges behind the printer port and the sockets, black shades at the rear ones: they close gaps to the case;
- the tan board of the keyboard is dark under the rim of the lid's opening, where photos of closed machines show black; a narrow black
  ledge in front of the space bar does the same there;
- which chips have sockets: the SAM and the two ROMs stand higher in the photos, the others look soldered in;
- posts under the boards, exact places of the ribs, length of all screws; values of small parts and minor copper;
- notch in the board under the printer header: the header of the closed model reaches lower than the board.

The printer header is blue with ejectors, open and closed, as on every opened machine; two closed machines seem to have a black one.
Keyboard board: 87 mm deep, 38.5 to 125.6 mm along the slope, SCALED from the straight photo of the open machine; its front edge ends
under the space bar. Its ribbon has sixteen ways for a matrix of eight columns and seven rows (PB0-PB7, PA0-PA6).
Numbers on stickers are left out. Voltage regulators are LM309K (+5 V), 7812 (+12 V) and LM7905 (-5 V, beside the heat sink).

## Lamps and parts that open

The computer has no lamp. The mouth of the cartridge port is open, without a flap: video/ports/oikea-kylki-moduulipaikka looks straight at the
edge socket. The television has the lamp of the chosen programme, `lamp_monitor`: see `spectrum.sources.md`, "Television".
