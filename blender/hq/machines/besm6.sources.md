# besm6: BESM-6, sources and measures

Pictures are private references for comparison; none is in the repository, everything printed is drawn. Folders: `ref/uudet/besm6/` (Wikimedia Commons;
its LAHTEET.md gives page, author and licence) and `muut/kuvat/besm6/`. Below only the file names.

**What it is.** The BESM-6 of the Science Museum, London (object 2014-10): four cabinets, from the left as the operator sees them BRUS (buffer registers), UU
(control unit), AU (arithmetic unit), UVU (control of external units), each with a desk. Main photos: `c-besm-6-london-science-museum-.jpg` (L1),
`c-besm-6-science-museum-london-2018.jpg` (L2), close-ups `c-console-besm-6-brus.jpg` (it shows the UU desk, L3), `c-console-besm-6-cu.jpg` (it shows the AU
desk, L4), `c-console-besm-6-icu.jpg` (UVU desk, L5). The machine of the Polytechnic Museum in Moscow (`c-besm-6-politech-museum-moscow.jpg`, M1;
`c-besm-6-stoika-n.jpg`, M2; card ends `c-besm-6-platy-v-stoike.jpg`, `c-besm-6-tez-*.jpg`, M3) is blue and cream and was used only where said.
Left out: the museum's clear covers over the desks and their wire holders, number tags, tape and loose papers on the boards.

**Size.** The museums disagree: London gives 1890 x 1260 x 1180 mm for a cabinet with its glass, desk and board, Moscow 1830 x 1240 x 830. The cameras of L1, L2
and L3 were solved together with the height fixed at 1890. That gives a width of 1260 (London 1260, Moscow's proportion would give 1281), a body 477 deep and a
desk that projects 340: 817 without the board, within 2 % of Moscow's 830; with the board let out about 1130, 4 % less than London's 1180. So the two depths
measure different things, with and without the board. The London height and width are used, the depth is from the photos. Mean error 3.2 px in L1 (3840 wide), 1.3 px in L2.

Frame of a cabinet: x along its front, y = 0 at the front of the posts, z from the floor. On a desk (x, w), w down the slope.

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Cabinet | 1890 high, 1260 wide | Science Museum object pages | MEASURED (museum) |
| Depth of the body | 474 | L1, L2 | SCALED |
| Plan | turned 68.2 and 22.0 degrees, gaps about 40-60 mm | L1, L2 (67.8, 21.7, 22.1, 68.7); a period plan drawing gives the same arc (`habr2-03`) | SCALED, made symmetrical |
| Desk | slope 325 x 120, front edge at 800, ends slanting by 22 degrees | L1, L3; plan drawing; M1 | SCALED |
| Board | 24 thick, top at 765, front at about -660; slanting ends | L1, corners one by one | SCALED |
| Brackets | two leaves with a bolt | L1, M1 | places SCALED, shape ESTIMATE |
| Frame, posts, sill, screws, holes | posts 47, window 952-1865, twelve screws | L1, L3, L4 | SCALED |
| Panes | two that slide and overlap in the middle | L1, L2 | SEEN |
| Rows of cards | four rows of 75 places, pitch 15; empty places as in London | L1 rectified; numbers 1-75 in M3 | COUNTED to about one place |
| Ends of cards | two kinds: four lamps and four sockets; a column of small lamps | M3, L3, L4 | first kind SCALED, second ESTIMATE in its number of lamps |
| Which card is where | the two kinds follow L1 in blocks | L1 | approximate, reflections hide part of BRUS and UVU |
| Lit lamps | about one in four, orange | colour from a photo of a running machine (`habr2-08`) | pattern ESTIMATE; in London the lamps are dark |
| Label strips | places and heights; the large words | L1; words read: RP, RZ, BRCh, BRS, BRZ, M, BAZ, BS, BLUS, BSL (in Cyrillic) | SCALED; one letter of the word in UVU rows 1 and 2 and all small text are strokes |
| UU desk | 98 keys, colours, which stand up, legends, engraving | L3 | COUNTED; legends that cannot be read are strokes |
| Sheets on the UU desk | two typed sheets, an orange strip, a small sheet | L1, L3 | SCALED, text as strokes |
| AU desk | 113 lamps in the fields for drums and tapes, words | L4 | COUNTED; numbers 3-6 of the tape directions: only 3 is legible, the rest ESTIMATE; six small lamps in each upper corner, the third pair on the right ESTIMATE |
| BRUS desk | two blocks of 7 rows x 24 keys, single keys beside them | L1 rectified, M1 | rows COUNTED, keys in a row SCALED from the pitch on UU; colours of the groups from L1; which stand up and the legends ESTIMATE |
| UVU desk | 16 keys, 21 lamps, voltmeter, thermometer, loudspeaker, black disc, hour counter, 9 pointer knobs, 9 tall knobs, 2 round plugs | L5, L1 | SCALED; the figures on the hour counter are zeros; figures under the first three knobs partly ESTIMATE |
| Handles | bright flat bar at both ends of each desk | L1, M1 | SCALED |
| Colours | pale grey-green, dark grey sheets, brown varnish | L1-L5 under different light | matched by eye |
| Side sheets | flat, in a frame | L1 | SCALED |
| Rear | two plain doors | no photo; PENDING: request 443 | ESTIMATE |
| Roof | eight louvred openings | `habr2-01`, `habr2-07` (other machines) | ESTIMATE; covers over the joints seen there are left out |

| View | Photo |
|---|---|
| ref_london | L1 |
| ref_london2 | L2 |
| ref_uu | L3 |
| ref_au | L4 |
| ref_uvu | L5 |

## Inside

One cabinet opens, the control unit (UU). The exhibit stays the London machine: its grey sheets, key colours and empty places. No picture shows the London
machine open, so cards, sockets and wiring follow photos of the Moscow machine and of working machines. **Construction was taken from them, not the colours of
their cabinets (blue sheets, other keys).** Pictures: `c-besm-6-tez-high.jpg` (T1: a card marked У half out, beside empty sockets), `c-besm-6-tez-in-da-hause.jpg`
(T2: a card marked УР, beside places without sockets), `c-besm-6-platy-v-stoike.jpg` (M3), `habr2-07` and `habr2-08` (cabinets with cards out), a slide in a
recorded lecture with an amplifier card and the solder side of a logic card (V1), frames of a machine at work (V2). Places on a card: u from its front, v from its foot.

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Card | 153 high, 13 wide, 186 deep to the rear of its connector | height and width as in the closed model; depth from the solved cameras of T1 and T2 (173-215) | depth SCALED to about 12 % |
| Frame of a card | cast bar in front, rails with a groove for the guide pins, brown connector at the rear | T1, T2, V1 | SEEN, thicknesses SCALED |
| Card marked У, side with parts | four equal circuits 32 apart: black and grey cans, transformer marked 016, resistors, diodes, green capacitors; pale front board | T1, about 110 places read through its camera; pitch from V1 | SCALED, 2-3 mm; what lies behind the cans is partly ESTIMATE |
| Card marked У, other side | tops of transistors in columns of 4, 8, 8 and 4, dark lines, joints | V1 | columns COUNTED; course of the lines and the joints ESTIMATE |
| Card marked УР | long tube, four transformers (016, 015), one carrier full of transistors, one nearly empty | T2 through its camera | SCALED; its other side ESTIMATE |
| End of a card | four lamps, four sockets marked П1-П4 with 1 2 3, name above | T1, M3 | SEEN |
| Leads on the cards | pale leads from the end to the connector | T1, T2, V1 | SEEN, courses ESTIMATE |
| Which cards are drawn | places 6, 5 and 10 counted from the right, beside places that are empty in London | - | chosen; that they are a У and two УР is ESTIMATE |
| Sockets | brown bar with heads, brass screw, two steel pins 45 long, tin tag with the number of the place, contacts 3.5 apart | T1 | SCALED |
| Wires over the sockets | bare common wires and insulated jumpers, mostly cream, some turquoise, tan, black | T1 | number and colours SEEN, courses ESTIMATE |
| Slotted sheet with eyelets | at two places of the second row | T2 | SEEN; that it is there in UU is ESTIMATE |
| Wiring behind the cards | runs of white wire, black bundle, blue groups, shelf with a row of ringed holes, uprights, brown busbars, plates with green dabs, black leads with grey sleeves | T2 and `habr2-07`, both from the front through empty places | parts SEEN; their view from the rear, depths, numbers and courses ESTIMATE |
| Lower room | dark rail, a few looms to the floor | glimpse in `habr2-07` | ESTIMATE |
| Panes | lift out of their tracks | M2 and `habr2-08` show windows without glass; two panes overlapping in V2 | SEEN that they come out; the way ESTIMATE |
| Sheets under the desk, rear doors | fold down; turn at the outer posts | no photo; PENDING: request 443 | ESTIMATE |

Not shown: power supplies (no picture of one in these four cabinets), the core memory and the power cabinet (they stood in rows of their own), what is under
the desk panels (no picture, so all desks stay closed), the backs of the other three cabinets.
