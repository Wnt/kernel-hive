# mon_ms20: sources

Apple Multiple Scan 20 Display, family number M1823, 1994, 20-inch Trinitron. Closed only.

SS = Apple Service Source, Multiple Scan 20 Display (service manual). V = a video of a real one, frames named by second; the front's three cameras (325-10, 500-01, 500-04) were solved together, error 2 pixels, about 1 mm. C = Wikimedia Commons, "Apple Multiple Scan 20 Display.jpg", 416 x 359. No picture is in the repo.

| What | From | Certainty |
|---|---|---|
| 474 W x 474 H x 501.5 D mm | SS p. 18 | MEASURED |
| Front: bow 23.5 mm, height 397, opening 398 x 298.5, small round at the sides, slope along the lower edge | V, cameras solved | SCALED |
| Tube: upright straight, radius about 908 mm sideways; picture 380 x 285 | V, fitted 378 x 282 to the lit picture; SS gives 19.1 in viewable | SCALED |
| Rainbow apple, strip under the front, places of buttons, lamps and signs | V 0-09, 500-01, 500-04 | SCALED |
| Signs over the buttons and lamps | SS p. 103-120 (drawings), outlines seen in V | SCALED |
| Depth of the front moulding, flange, hollow, taper, 41 slots, side pockets | exploded view SS p. 122, checked on the photographs SS p. 43, 99 and on C | SCALED, about 4 mm |
| Two lower case screws | not seen clearly: left out | |
| Opening at the back, comb, sill, gap between the legs | SS p. 122, V 385-01 to -08 | SCALED |
| Connector sheet: inlet, lead under its split cover, socket, switch 2K / 75 ohm, white plug in a hole | SS p. 122, V 385-* | SCALED |
| The round socket on the sheet | an 8-pin mini-DIN for Apple's service tool, SS p. 26-27: not an ADB socket | MEASURED kind, SCALED place |
| ADB sockets: one on each side of the stand near its rear edge, one in the middle of the rear | SS p. 122, photographs p. 43 and 99; the words of SS say "front of the stand", no picture shows a socket there | SCALED |
| Stand 312 x 334 mm, front edge bowed, side sockets, notch and clip at the rear | V 500-*, SS p. 122, C | SCALED |
| Swivel: low rings and the bowl with its row of openings | C, V 385-*; radii and number of openings | ESTIMATE |
| Rating label, 198 x 45 mm | words read in V 355 to 395 s; what cannot be read is left out, marks of the test houses drawn plainly | SCALED |
| Sticker | V 385-*: month of manufacture; its bars hold no number, the number is left out | SCALED |
| Colour | the platinum of the Quadra 800 set; the one in V has yellowed at the back | ESTIMATE |
| Video plug | V 500-09 to -26: pale, screen sign, long thumbscrews | SCALED look, ESTIMATE size |
| Underside of the head, inside of the opening, run of both leads | | ESTIMATE |

The video lead ends at the DA-15 socket of the video card of `pm9500`; the mains lead is cut on the desk. The ADB sockets are empty.

## Lamps and parts

- `lamp_monitor`: on the power button. Green while the display is on: V 0-09, SS p. 103.
- `lamp_standby`: left of the power button. Yellow while the display saves energy, no signal: lit in V 500-06 to -08.
- `lamp_color`, `lamp_convergence`, `lamp_rotation`, `lamp_size`, `lamp_centering`: lit while the select button has chosen that adjustment, SS p. 31-38 and 103-116. The lamp for colour is steady at 9300 K, blinks slowly at 6500 K and fast at 5000 K. No picture shows one lit: green is an ESTIMATE.
- `button_power`: goes in 1.2 mm when pressed; the travel is an ESTIMATE.
