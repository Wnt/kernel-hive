# Keyboard, mouse and leads of the Symbolics XL1200: what was modelled from what

Photos: K = muut/kuvat/xl1200/ on the modelling Mac, for comparison and measuring only; none is in the repo. C = Computer History Museum, catalogue 102718088, "3-Button Mouse", Logitech P7-3F-SS01 (https://www.computerhistory.org/collections/catalog/102718088): its table of sizes only.

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Scale of the keyboard | 19.05 mm from key to key | usual pitch; K/chai-keyboard | assumed standard |
| Case | 414.5 x 194.5 mm | K/chai-keyboard, by homography | SCALED |
| Keys: 88, places and widths | block of 20 x 6 units | K/chai-keyboard | SCALED |
| Legends and colours | read one by one | K/chai-keyboard, K/nappaimisto-hacklab-1 to -4 | copied text |
| Typefaces | Optima for words, Helvetica for letters and figures | nearest match by eye | ESTIMATE |
| Slope 6 degrees, heights of case and keys, travel 3.8 mm, underside, feet | - | no picture from the side | ESTIMATE |
| Word mark | white, 47 mm wide | K/chai-keyboard | SCALED |
| Lead of the keyboard | grey, coiled, leaves at the rear | K/chai-keyboard; number of turns ESTIMATE | SCALED |
| Mouse, outline | 66.7 x 95.2 x 25.4 mm | C (the XL1200's own is a P7-3F of another suffix) | MEASURED on a sister |
| Mouse, form and three dark keys | - | K/chai-xl1201x2, -xl1200-2, -xl400, all small | SCALED, rough |
| Mouse, sides, seam, underside | - | no picture | ESTIMATE |
| Plugs of keyboard and mouse | modular, in the sockets marked KYBD (left pair) and MOUSE (right pair) | labels in K/naytto-4199 | plugs ESTIMATE |
| Lead from display to tower | 12-way Hirose at both ends, to the I/O board | XL User's Guide; socket of the display K/naytto-4111 | form of the plugs ESTIMATE |
| Mains lead | IEC plug, North American plug | the display's label says 100/117 volts | ESTIMATE |
| Where the leads run, places on the table | - | composed | ESTIMATE |

Caps Lock and Mode Lock have a round window with rings in the upper right corner. No picture shows it lit and no text says that it lights, so it is drawn on the key and is not a lamp. The mouse keys do not move.

## Keys

Node `key_<id>` under the empty node `keys`. Octal numbers from section 7 of the emulator's KEYBOARD_REFERENCE.md; all 88 numbers, 000 to 127, occur once. Row 1 is the rear row; x is the left edge in units of 19.05 mm.

| Node | Legend | Colour | Octal | Row | x | Width |
|---|---|---|---|---|---|---|
| key_function | Function | black | 060 | 1 | 0 | 2 |
| key_escape | Escape | black | 120 | 1 | 2 | 2 |
| key_refresh | Refresh | black | 121 | 1 | 4 | 2 |
| key_square | (square) | black | 122 | 1 | 6 | 2 |
| key_circle | (circle) | black | 123 | 1 | 8 | 2 |
| key_triangle | (triangle) | black | 124 | 1 | 10 | 2 |
| key_clear_input | Clear Input | black | 125 | 1 | 12 | 2 |
| key_suspend | Suspend | black | 126 | 1 | 14 | 2 |
| key_resume | Resume | black | 127 | 1 | 16 | 2 |
| key_abort | Abort | black | 027 | 1 | 18 | 2 |
| key_network | Network | black | 050 | 2 | 0 | 2 |
| key_colon | : | black | 100 | 2 | 2 | 1 |
| key_1 | ! over 1 | black | 110 | 2 | 3 | 1 |
| key_2 | @ over 2 | black | 101 | 2 | 4 | 1 |
| key_3 | # over 3 | black | 111 | 2 | 5 | 1 |
| key_4 | $ over 4 | black | 102 | 2 | 6 | 1 |
| key_5 | % over 5 | black | 112 | 2 | 7 | 1 |
| key_6 | ^ over 6 | black | 103 | 2 | 8 | 1 |
| key_7 | & over 7 | black | 113 | 2 | 9 | 1 |
| key_8 | * over 8 | black | 104 | 2 | 10 | 1 |
| key_9 | ( over 9 | black | 114 | 2 | 11 | 1 |
| key_0 | ) over 0 | black | 105 | 2 | 12 | 1 |
| key_minus | long dash over - | black | 115 | 2 | 13 | 1 |
| key_equals | + over = | black | 106 | 2 | 14 | 1 |
| key_backquote | ~ over grave accent | black | 116 | 2 | 15 | 1 |
| key_backslash | { over \ | black | 107 | 2 | 16 | 1 |
| key_bar | } over &#124; | black | 117 | 2 | 17 | 1 |
| key_help | Help | black | 037 | 2 | 18 | 2 |
| key_local | Local | red | 000 | 3 | 0 | 2 |
| key_tab | Tab | black | 070 | 3 | 2 | 1.5 |
| key_q | Q | black | 071 | 3 | 3.5 | 1 |
| key_w | W | black | 061 | 3 | 4.5 | 1 |
| key_e | E | black | 072 | 3 | 5.5 | 1 |
| key_r | R | black | 062 | 3 | 6.5 | 1 |
| key_t | T | black | 073 | 3 | 7.5 | 1 |
| key_y | Y | black | 063 | 3 | 8.5 | 1 |
| key_u | U | black | 074 | 3 | 9.5 | 1 |
| key_i | I | black | 064 | 3 | 10.5 | 1 |
| key_o | O | black | 075 | 3 | 11.5 | 1 |
| key_p | P | black | 065 | 3 | 12.5 | 1 |
| key_paren_open | [ over ( | black | 076 | 3 | 13.5 | 1 |
| key_paren_close | ] over ) | black | 066 | 3 | 14.5 | 1 |
| key_backspace | Back Space | black | 077 | 3 | 15.5 | 1 |
| key_page | Page | black | 067 | 3 | 16.5 | 1.5 |
| key_complete | Complete | black | 047 | 3 | 18 | 2 |
| key_select | Select | black | 010 | 4 | 0 | 2 |
| key_rubout | Rubout | black | 040 | 4 | 2 | 1.75 |
| key_a | A | black | 051 | 4 | 3.75 | 1 |
| key_s | S | black | 041 | 4 | 4.75 | 1 |
| key_d | D | black | 052 | 4 | 5.75 | 1 |
| key_f | F | black | 042 | 4 | 6.75 | 1 |
| key_g | G | black | 053 | 4 | 7.75 | 1 |
| key_h | H | black | 043 | 4 | 8.75 | 1 |
| key_j | J | black | 054 | 4 | 9.75 | 1 |
| key_k | K | black | 044 | 4 | 10.75 | 1 |
| key_l | L | black | 055 | 4 | 11.75 | 1 |
| key_semicolon | : over ; | black | 045 | 4 | 12.75 | 1 |
| key_quote | " over ' | black | 056 | 4 | 13.75 | 1 |
| key_return | Return | black | 046 | 4 | 14.75 | 2 |
| key_line | Line | black | 057 | 4 | 16.75 | 1.25 |
| key_end | End | black | 017 | 4 | 18 | 2 |
| key_caps_lock | Caps Lock | red | 001 | 5 | 0 | 1 |
| key_symbol_l | Symbol | red | 011 | 5 | 1 | 1.25 |
| key_shift_l | Shift | red | 030 | 5 | 2.25 | 2 |
| key_z | Z | black | 020 | 5 | 4.25 | 1 |
| key_x | X | black | 031 | 5 | 5.25 | 1 |
| key_c | C | black | 021 | 5 | 6.25 | 1 |
| key_v | V | black | 032 | 5 | 7.25 | 1 |
| key_b | B | black | 022 | 5 | 8.25 | 1 |
| key_n | N | black | 033 | 5 | 9.25 | 1 |
| key_m | M | black | 023 | 5 | 10.25 | 1 |
| key_comma | < over , | black | 034 | 5 | 11.25 | 1 |
| key_period | > over . | black | 024 | 5 | 12.25 | 1 |
| key_slash | ? over / | black | 035 | 5 | 13.25 | 1 |
| key_shift_r | Shift | red | 025 | 5 | 14.25 | 2 |
| key_symbol_r | Symbol | red | 036 | 5 | 16.25 | 1.25 |
| key_repeat | Repeat | red | 026 | 5 | 17.5 | 1.25 |
| key_mode_lock | Mode Lock | red | 007 | 5 | 18.75 | 1.25 |
| key_hyper_l | Hyper | red | 002 | 6 | 0 | 1 |
| key_super_l | Super | red | 012 | 6 | 1 | 1 |
| key_meta_l | Meta | red | 003 | 6 | 2 | 1 |
| key_control_l | Control | red | 013 | 6 | 3 | 1.75 |
| key_space | (none) | black | 014 | 6 | 4.75 | 9 |
| key_control_r | Control | red | 004 | 6 | 13.75 | 1.75 |
| key_meta_r | Meta | red | 015 | 6 | 15.5 | 1 |
| key_super_r | Super | red | 005 | 6 | 16.5 | 1 |
| key_hyper_r | Hyper | red | 016 | 6 | 17.5 | 1 |
| key_scroll | Scroll | black | 006 | 6 | 18.5 | 1.5 |

Two legends differ from the reference: the upper sign on `key_minus` is a long dash at mid height, not an underscore, and the grave accent on `key_backquote` leans like a small wedge. The photo was followed.

## Views beside photos

| View | Photo |
|---|---|
| ref_nappis | K/chai-keyboard.jpg |
| ref_vasen | K/nappaimisto-hacklab-2.jpg |
| ref_oikea | K/nappaimisto-hacklab-4.jpg |
