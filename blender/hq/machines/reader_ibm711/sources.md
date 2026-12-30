# IBM 711 card reader: sources

Pictures are for comparison only and are not part of the repo. **P** = IBM GC22-6706-2, IBM 7094 Physical Planning, page 45: plan and photo. **C** = IBM 223-6841, 711 Card
Reader customer engineering manual of reference: photo of the outside (figure 1.0-1), left side, rear and right side without covers (figures 1.0-2, 1.0-3A, 1.0-3B), drive
(figure 2.0-1), card feed unit (figure 3.1-1), text. **L** = colour photo of a 711 beside a 7094 at Lawrence Livermore National Laboratory.

| Item | Modelled | Source | Kind |
|---|---|---|---|
| Size | 806 x 749 x 803 mm | P, 31 3/4 x 29 1/2 x 31 5/8 in | MEASURED |
| Casters | 3 in, 24 in apart both ways | P | MEASURED |
| Door of the control panel | 8 5/8 in wide, 6 in from the right edge | P | MEASURED |
| Travel of the door | tips on its foot until its top is 11 3/8 in out | P | MEASURED, the angle follows from it |
| Heights of the front: seam, door, switch, card opening | | C 1.0-1, L | SCALED |
| Hopper, guide fingers, bright plate, stacker tray | | C 1.0-1, 1.0-3B, L | SCALED |
| Cards | 187.3 x 82.6 mm | standard card | MEASURED |
| Number of cards in the hopper | a deck of 24 mm | | our choice |
| Keys | START, STOP, FEED, black | C, P, L | seen |
| Lamps | SELECT and READY white, three red; CARD FEED STOP in the middle of the red ones, POWER ON last | L for colours, C text for names | SCALED |
| Word on the first red lamp | FUSE | the 716 has such a lamp | ESTIMATE |
| Paint | dark grey brown | L | ESTIMATE, one photo in artificial light |
| Type plate | IBM 711, CARD READER | C 1.0-1, P: place; words as on other IBM plates | SCALED, second line ESTIMATE |
| Loose tray on the top | | C 1.0-1, L | SCALED |
| Rear cover | plain, with a row of louvres and an opening for the cables | no photo from the rear with the cover on | ESTIMATE |
| Cables | two, 3 in from the right edge | P | SCALED |

## Live parts

| Node | Moves or lights when | Source |
|---|---|---|
| `lamp_ready` | the computer has control of the reader | C 5.4.00 |
| `lamp_selected` | the computer has selected the reader | C 5.4.00 |
| `lamp_card_feed_stop` | the feed interlock is closed, a card did not move | C 5.4.00 |
| `lamp_power` | direct current is on | C 5.4.00 |
| `lamp_fuse` | never in the hall | ESTIMATE |
| `door_panel` | by hand | P |
| `drum_stacker` | cards are read, 250 a minute | C 1.0.00; one card for each quarter turn is ESTIMATE |
| `cards_hopper` | sinks as the deck gets thinner, 25.5 mm for the whole deck | our choice |

## Inside

The figures were scaled by the 24 inches between the casters. All places are SCALED unless the table says otherwise.

| Part | Modelled | Source | Kind |
|---|---|---|---|
| Frame | angle iron, shelf, middle beam, foot | C 1.0-2, 1.0-3 | SCALED |
| Card feed unit | black side plates, big gear with round openings, ten small gears, terminal strips, cover plate | C 1.0-2, 1.0-3B, 3.1-1 | SCALED |
| Rolls and the two rows of brushes | | C 3.1-1 | order seen, sizes ESTIMATE |
| Stacker drum | three rings with grippers | C 1.0-3B and text | simplified |
| Motor, gear reduction, pulley, clutch disk with four teeth | | C 1.0-2, 2.0-1 | SCALED |
| Dynamic timer | drum, dial in degrees, box below | C 1.0-2 | SCALED |
| Cam unit | three shafts with 44 cams, contacts, two rows of terminals, digit emitter | C 1.0-3A, 1.0-3B | SCALED, the number of cams ESTIMATE |
| Relay gate at the side | 19 relays, five below | C 1.0-3B | counted |
| Relay gate at the rear | 28, 13 and 7 relays, five resistors | C 1.0-3A | counted |
| Numbers on the relays | | | made up |
| Fuse panel | seven signal fuses, three cartridge fuses, terminals, outlet | C 1.0-2 | SCALED, places partly simplified |
| Control panel | 22 x 32 hubs and its wires | C 5.5-1 for the fields | simplified, the wiring is made up |
| Which face of the panel shows | the wired one | IBM's panels of that time | ESTIMATE |
| Colours of the inside | | black and white photos only | ESTIMATE |
| How each part comes out | | | ESTIMATE |
