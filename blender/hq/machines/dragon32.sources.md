# Dragon 32, power supply, joystick and Fidelity 14 inch television: sources

MEASURED: a published figure. SCALED: from photos through a numeric camera fit (six photos of one machine, 1.1 px rms in a
2000 px frame), tied to the published depth of 375 mm; the key pitch then comes out at 19.05 mm, which confirms the scale.
ESTIMATE: no source gives it. All photos were compared locally only; none is in the repository and all artwork is drawn.

Photo names: "more" = `dragon32-refs/more/` (kotelo-ylhaalta-logo, kotelo-sivu-vasen, kotelo-sivu-oikea, kotelo-takaa,
kotelo-edesta, kotelo-pohja, kotelo-pakkauksessa-johdot, pistoke-virtalahde, pistoke-joystickit). Numbers =
`dragon32-refs/photos/<listing>/<picture>`. "gallery" = `spa/public/posters/dragon32/gallery/`.
"open" = `dragon32-refs/open-sources/`.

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
| Keyboard plate, board and brackets | seen only with the case open | open/muu-sisus-nappaimisto-1 | ESTIMATE |
| TRANS. SUPPLY | 9 way D plug, pins, in a sunk field | more/kotelo-takaa; 287771296325/13 | SCALED |
| ON/OFF | black push button | same | SCALED; travel ESTIMATE |
| MONITOR | 5 pin DIN, 180 degrees, set back | same | SCALED |
| J.STK left and right, TAPE | 5 pin DIN behind one long opening; joysticks 240 degrees, tape 180 | 287771296325/17 | SCALED about 1.5 mm |
| RESET, small adjusting hole, P I/O (2 x 10 pins) | holes, button, header | 287771296325/17 | SCALED; depth ESTIMATE |
| TV | phono socket of the modulator | place from 287771296325/17 (a French machine with a round 8 way socket there); that British machines have a phono socket: open/muu-sisus-nappaimisto-1 and the lead in more/kotelo-pakkauksessa-johdot | place SCALED, look of the socket in its hole ESTIMATE |
| Moulded words on the skirt and the rear | TV, RESET, L J.STK, TAPE, R J.STK, P I/O; TRANS. SUPPLY, ON/OFF, MONITOR | 287771296325/13, /17; more/kotelo-sivu-vasen, -takaa | SCALED; relief 0.4 mm ESTIMATE |
| Cartridge port | mouth, black guide, 40 way edge socket | more/kotelo-sivu-oikea; 287771296325/14 | SCALED; depth of the guide ESTIMATE |
| Underside: feet, pegs, hole, label | `dragon32_case.py` | more/kotelo-pohja | SCALED |
| Rating label | text; the serial number is left out | 287771296325/12 | SCALED, drawn |
| Red seals over the four screws | text | more/kotelo-pohja | SCALED, drawn |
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
| Aerial lead | grey, moulded phono plug, metal aerial plug | more/kotelo-pakkauksessa-johdot | SCALED roughly |
| Mains plugs | leads run over the rear edge of the desk | more/pistoke-virtalahde shows the plug | left out on purpose |
| Colours | case, keys, supply | more/*, gallery 01, 03, 05 | by eye |

## Television

Shared model `tv_fidelity14.py`; its sources are in `spectrum.sources.md`. A Fidelity set with the Dragon is a typical
pairing, not a documented one: ESTIMATE. The picture is the station's own `desktop.webp`.
