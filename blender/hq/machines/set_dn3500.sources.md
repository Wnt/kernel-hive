# Keyboard, mouse and leads of the Apollo DN3500: what was modelled from what

Photos: K = muut/kuvat/apollo/ on the modelling Mac, R = pc/ref-apollo/. They were used for comparison and measuring only; none is in the repo. TR = Apollo, Domain Series 3000/4000 Technical Reference (008778-03). UG = Domain User's Guide, GS = Getting Started, both of the maker.

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Keyboard | Domain Low-Profile Keyboard, Model II | UG figure 3-3, TR figure 12-1 | - |
| Scale | 19.05 mm from key to key | usual pitch; camera solved from 36 keys, rms 0.5 pixel | assumed standard |
| Case | 524 x 189 mm, rear part a step higher | K/dn3000-2141 | SCALED |
| Keys: 106, places and widths | five wells | K/dn3000-2141, TR figure 12-1 | SCALED |
| Legends of the light keys | read one by one | UG figure 3-3, K/dn3000-2141 | copied text |
| Legends of the left block | two lines, plain and boxed arrows | GS keyboard drawing | copied text |
| Legends of the right row, POP, number pad | first word above | TR tables 12-1 and 12-2 | copied text; that the pad shows bare figures: TR figure 12-1 |
| Print on the dark keys | black: the photo shows it darker than the key | K/dn3000-2141, not sharp | SCALED, colour near ESTIMATE |
| Typeface | Helvetica | nearest match by eye | ESTIMATE |
| Colours of case and keys | the photo has a warm cast and a flash | by eye | ESTIMATE |
| Slope 7 degrees, heights, sculpted rows, travel 3.6 mm, underside, feet | - | no picture from the side | ESTIMATE |
| Rear sockets | two 9-contact D sockets in one bay, mouse left and system unit right, seen from behind | TR figure 12-2 | places SCALED from the drawing, depth ESTIMATE |
| Mouse | wedge 67 x 91 x 27 mm, three light grey buttons, lead from the front | K/dn3000-2141 | SCALED; seam, sides, underside ESTIMATE |
| Lead of the keyboard | partly coiled, 8-pin DIN at the system unit (P1) | K/dn3000-2141, TR | number of turns and plugs ESTIMATE |
| Video lead | three BNC tails, small box, one round lead, hood with three coaxial contacts, blue green red from above | TR figure 10-6 | SCALED from a drawing; coloured sleeves ESTIMATE |
| Mains leads | display to the outlet of the system unit; the unit's own lead goes away behind the desk | sockets of the system unit | form of the plugs ESTIMATE |
| Where the leads run, places on the table | - | composed | ESTIMATE |

Left out on purpose: the owner's paper strip above the function keys.

## Lamps

`lamp_caps`: round light in the CAPS LOCK key. UG figure 3-3 draws it as a circle and the photo shows a small dark green dot. No picture shows it lit; green light is an ESTIMATE. The mouse buttons do not move.

## Keys

Node `key_<id>` under the empty node `keys`; a dot in an id becomes "_". Numbers are the maker's (TR figure 12-1, tables 12-1 and 12-2). Row 1 is the rear row; x is the left edge in units of 19.05 mm from the left edge of ESC. Words are given upper line / lower line.

| Node | Legend | Number | Colour | Row | x | Width |
|---|---|---|---|---|---|---|
| key_ins_mark | INS / MARK | LA0 | dark | 1 | -4.42 | 1 |
| key_line_del | LINE / DEL | LA1 | dark | 1 | -3.42 | 1 |
| key_char_del | CHAR / DEL | LA2 | dark | 1 | -2.42 | 1 |
| key_cut_copy | CUT / COPY | LB0 | dark | 2 | -4.42 | 1 |
| key_undo_paste | UNDO / PASTE | LB1 | dark | 2 | -3.42 | 1 |
| key_move_grow | MOVE / GROW | LB2 | dark | 2 | -2.42 | 1 |
| key_home | (bar, arrow to the left) | LC0 | dark | 3 | -4.42 | 1 |
| key_shell_cmd | SHELL / CMD | LC1 | dark | 3 | -3.42 | 1 |
| key_end | (arrow to the right, bar) | LC2 | dark | 3 | -2.42 | 1 |
| key_box_left | (arrow to the left in a box) | LD0 | dark | 4 | -4.42 | 1 |
| key_up | (arrow up) | LD1 | dark | 4 | -3.42 | 1 |
| key_box_right | (arrow to the right in a box) | LD2 | dark | 4 | -2.42 | 1 |
| key_left | (arrow to the left) | LE0 | dark | 5 | -4.42 | 1 |
| key_next_window | NEXT / WNDW | LE1 | dark | 5 | -3.42 | 1 |
| key_right | (arrow to the right) | LE2 | dark | 5 | -2.42 | 1 |
| key_roll_up | (arrow up in a box) | LF0 | dark | 6 | -4.42 | 1 |
| key_down | (arrow down) | LF1 | dark | 6 | -3.42 | 1 |
| key_roll_down | (arrow down in a box) | LF2 | dark | 6 | -2.42 | 1 |
| key_f0 | F0 | A0 | dark | 1 | -0.55 | 1.5 |
| key_f1 | F1 | A1 | dark | 1 | 0.95 | 1.5 |
| key_f2 | F2 | A2 | dark | 1 | 2.45 | 1.5 |
| key_f3 | F3 | A3 | dark | 1 | 3.95 | 1.5 |
| key_f4 | F4 | A4 | dark | 1 | 5.45 | 1.5 |
| key_f5 | F5 | A5 | dark | 1 | 7.95 | 1.5 |
| key_f6 | F6 | A6 | dark | 1 | 9.45 | 1.5 |
| key_f7 | F7 | A7 | dark | 1 | 10.95 | 1.5 |
| key_f8 | F8 | A8 | dark | 1 | 12.45 | 1.5 |
| key_f9 | F9 | A9 | dark | 1 | 13.95 | 1.5 |
| key_again | AGAIN | RA0 | dark | 1 | 15.95 | 1 |
| key_read | READ | RA1 | dark | 1 | 16.95 | 1 |
| key_save_edit | SAVE / EDIT | RA2 | dark | 1 | 17.95 | 1 |
| key_abort_exit | ABORT / EXIT | RA3 | dark | 1 | 18.95 | 1 |
| key_help_hold | HELP / HOLD | RA4 | dark | 1 | 19.95 | 1 |
| key_escape | ESC | B1 | light | 2 | 0 | 1 |
| key_1 | ! / 1 | B2 | light | 2 | 1 | 1 |
| key_2 | @ / 2 | B3 | light | 2 | 2 | 1 |
| key_3 | # / 3 | B4 | light | 2 | 3 | 1 |
| key_4 | $ / 4 | B5 | light | 2 | 4 | 1 |
| key_5 | % / 5 | B6 | light | 2 | 5 | 1 |
| key_6 | ^ / 6 | B7 | light | 2 | 6 | 1 |
| key_7 | & / 7 | B8 | light | 2 | 7 | 1 |
| key_8 | * / 8 | B9 | light | 2 | 8 | 1 |
| key_9 | ( / 9 | B10 | light | 2 | 9 | 1 |
| key_0 | ) / 0 | B11 | light | 2 | 10 | 1 |
| key_minus | _ / - | B12 | light | 2 | 11 | 1 |
| key_equals | + / = | B13 | light | 2 | 12 | 1 |
| key_backquote | ~ / ` | B14 | light | 2 | 13 | 1 |
| key_backspace | BACK / SPACE | B15 | light | 2 | 14 | 1 |
| key_tab | TAB | C1 | light | 3 | 0 | 1.5 |
| key_q | Q | C2 | light | 3 | 1.5 | 1 |
| key_w | W | C3 | light | 3 | 2.5 | 1 |
| key_e | E | C4 | light | 3 | 3.5 | 1 |
| key_r | R | C5 | light | 3 | 4.5 | 1 |
| key_t | T | C6 | light | 3 | 5.5 | 1 |
| key_y | Y | C7 | light | 3 | 6.5 | 1 |
| key_u | U | C8 | light | 3 | 7.5 | 1 |
| key_i | I | C9 | light | 3 | 8.5 | 1 |
| key_o | O | C10 | light | 3 | 9.5 | 1 |
| key_p | P | C11 | light | 3 | 10.5 | 1 |
| key_bracket_open | { / [ | C12 | light | 3 | 11.5 | 1 |
| key_bracket_close | } / ] | C13 | light | 3 | 12.5 | 1 |
| key_delete | DELETE | C14 | light | 3 | 14.25 | 1 |
| key_control_l | CTRL | D0 | light | 4 | -0.75 | 1 |
| key_caps_lock | CAPS / LOCK | D1 | light | 4 | 0.25 | 1.5 |
| key_a | A | D2 | light | 4 | 1.75 | 1 |
| key_s | S | D3 | light | 4 | 2.75 | 1 |
| key_d | D | D4 | light | 4 | 3.75 | 1 |
| key_f | F | D5 | light | 4 | 4.75 | 1 |
| key_g | G | D6 | light | 4 | 5.75 | 1 |
| key_h | H | D7 | light | 4 | 6.75 | 1 |
| key_j | J | D8 | light | 4 | 7.75 | 1 |
| key_k | K | D9 | light | 4 | 8.75 | 1 |
| key_l | L | D10 | light | 4 | 9.75 | 1 |
| key_semicolon | : / ; | D11 | light | 4 | 10.75 | 1 |
| key_quote | " / ' | D12 | light | 4 | 11.75 | 1 |
| key_return | RETURN | D13 | light | 3 | 12.75 | 1.5 |
| key_backslash | \| / \ | D14 | light | 4 | 14.25 | 1 |
| key_repeat | REPEAT | E0 | light | 5 | -0.75 | 1 |
| key_shift_l | SHIFT | E1 | light | 5 | 0.25 | 2 |
| key_z | Z | E2 | light | 5 | 2.25 | 1 |
| key_x | X | E3 | light | 5 | 3.25 | 1 |
| key_c | C | E4 | light | 5 | 4.25 | 1 |
| key_v | V | E5 | light | 5 | 5.25 | 1 |
| key_b | B | E6 | light | 5 | 6.25 | 1 |
| key_n | N | E7 | light | 5 | 7.25 | 1 |
| key_m | M | E8 | light | 5 | 8.25 | 1 |
| key_comma | < / , | E9 | light | 5 | 9.25 | 1 |
| key_period | > / . | E10 | light | 5 | 10.25 | 1 |
| key_slash | ? / / | E11 | light | 5 | 11.25 | 1 |
| key_shift_r | SHIFT | E12 | light | 5 | 12.25 | 2 |
| key_pop | POP | E13 | dark | 5 | 14.25 | 1 |
| key_space | (blank) | F1 | light | 6 | 3.5 | 8 |
| key_kp7 | 7 | RC1 | dark | 3 | 17 | 1 |
| key_kp8 | 8 | RC2 | dark | 3 | 18 | 1 |
| key_kp9 | 9 | RC3 | dark | 3 | 19 | 1 |
| key_kp_plus | + | RC4 | dark | 3 | 20 | 1 |
| key_kp4 | 4 | RD1 | dark | 4 | 17 | 1 |
| key_kp5 | 5 | RD2 | dark | 4 | 18 | 1 |
| key_kp6 | 6 | RD3 | dark | 4 | 19 | 1 |
| key_kp_minus | - | RD4 | dark | 4 | 20 | 1 |
| key_kp1 | 1 | RE1 | dark | 5 | 17 | 1 |
| key_kp2 | 2 | RE2 | dark | 5 | 18 | 1 |
| key_kp3 | 3 | RE3 | dark | 5 | 19 | 1 |
| key_kp_enter | ENTER | RF3 | dark | 5 | 20 | 1 |
| key_kp0 | 0 | RF1 | dark | 6 | 17 | 2 |
| key_kp_period | . | RF2 | dark | 6 | 19 | 1 |

## Views beside photos

| View | Photo |
|---|---|
| ref_kuva | K/dn3000-2141.jpg |
| ylhaalta | UG figure 3-3, TR figure 12-1 |
| f_vasen_suora | GS keyboard drawing |
| hiiri | K/dn3000-2141.jpg |
