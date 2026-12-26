# Silicon Graphics Fuel: what each detail is modelled from

Code: `fuel.py`, `fuel_front.py`, `fuel_rear.py`, `fuel_keys.py`, `fuel_far.py`, helpers `fuel_kit.py`, artwork `fuel_art.py`, `fuel_keys_art.py`, `fuel_marks.py`. The display is `mon_gdm5411`.
Photos are private references for comparison only, neither in this repo nor on any page.
G = SGI, "Silicon Graphics Fuel Visual Workstation Hardware User's Guide", 007-4480-001, 2002.
F, D, B, I = `ss-front.jpg`, `ss-door.jpg`, `ss-back.jpg`, `inside/ss-interior.jpg` (sgistuff.net): the machine that is modelled.
C = `commons-front.jpg`, `commons-back.jpg`, `inside/commons-open.jpg` (Wikimedia Commons, Rules666, CC BY-SA 4.0). T = `tp-front.jpg`, `tp-rear.jpg` (tech-pubs.net).
S = `sgidepot-*.jpg` (sgidepot): `fuel4s` rear, `jonasfuel1` right side and top, `winters1` left side, `winters2` open door, `winters4` open side.
K = `msu/m-19.jpg` keyboard and mouse from above, `m-20.jpg` keyboard label, `m-21.jpg` mouse from below (address in `ADDRESSES.txt`; the set came with an Octane2).
MEASURED = printed in a document; SCALED = measured in a photo with a solved camera or squared up; ESTIMATE = no source shows it well enough.

Graphics: one VPro board without the Dual Channel Display option, its two extra DVI openings blanked. The V10 and the V12 carry the same bracket, and B cannot tell which one it is.

| Item | Modelled | Source | Status |
|---|---|---|---|
| Height, depth | 483 x 493 mm | G | MEASURED |
| Width of the case | 211 mm | G, page 120: 8.3 in | MEASURED |
| Width of the bezel | 213 mm | F, C, T | SCALED. G prints 8.9 in (226 mm) "at the bezel"; four photos give 211 to 215 mm, so the photos are followed |
| Curves of the front | radius 1875 mm upright, 394 mm across | F, D, C with solved cameras | SCALED |
| Door, clear strip, lower front, grille opening | outlines traced on the solved surface | F, D, C | SCALED |
| Grille | perforated bright sheet, 3.58 x 4.08 mm for two columns and two rows, holes about 0.73 of the pitch | F, C | SCALED |
| Depth of the grille | 3 mm behind the red; from 130 mm height downwards it falls back to pass behind the foot's upper edge | F, C show no red wall beside it | ESTIMATE |
| Slate foot | flat chamfer at each front corner, face 23 mm behind the foremost point, 36 mm at the corners; its upper edge under the grille | I, and F with C as a pair | SCALED; underside 6 mm above the desk ESTIMATE |
| Slate band between bezel and case | 9.5 mm wide, 3 mm lower than the red edge | width I; depth from what F and C hide and S winters1 shows | width SCALED, depth ESTIMATE |
| Finger scoop above the door | fades out to the right | F, D, S jonasfuel1 | outline SCALED, depth ESTIMATE |
| "sgi", "silicon graphics fuel" | outlines traced from the squared-up photo | F | SCALED |
| Inside of the door: frame, slots, power and reset buttons, lamps, jacks, drive cover | sizes read from one oblique photo | D, S winters2 | SCALED, about 5 mm; depths ESTIMATE |
| Roll below and beside the bays, shallow dishes of the buttons | the roll runs into the face without an edge, 14.6 mm below and 14 mm to the right; the buttons sit in shallow dishes; the shade map still draws a darker ring round them than the photos show | D, S winters2, VID (door open) | SCALED; depths ESTIMATE |
| CD drive | plain white front with tray, eject key, wheel, lamp, jack | D | SCALED; the drive's maker is not shown |
| Openings of the case behind the bezel | | G, installation figures | ESTIMATE |
| Rear plates, holes, screws, fan grille | every position from the squared-up photo | B, checked with C, T and S fuel4s | SCALED, about 1 mm |
| Power inlet and ring-shaped fan openings | | B | SCALED |
| I/O panel: keyboard, mouse, 2 USB, 2 serial, parallel, Ethernet, L1 port | order and signs | B, G | SCALED; depths ESTIMATE |
| Four PCI blanks with their cover | | B | SCALED |
| Graphics bracket: DVI-I, Swap Ready, stereo, Genlock | | B, G | SCALED |
| Rear label | text set in Helvetica stand-in, white sticker left blank | B, C | SCALED; serial number left out |
| Side panel, top | left panel flat; right side and top one flat sheet, more violet than the front | S winters1, jonasfuel1, winters4 | SCALED |
| Floor, inner edges, feet | | G, I | ESTIMATE |
| Keyboard | slate SGI 062-0046-001, 473 x 177 mm | K; its outline scaled by the 19.05 mm key pitch | SCALED from above; height and slope ESTIMATE, PENDING: request 391 |
| Mouse | slate Logitech M-S43, SGI 063-0009-002 | K, outline from below | SCALED; height 37 mm and side shape ESTIMATE, PENDING: request 392 |
| Leads | dark grey, blue plugs, white DVI-to-VGA adapter | K, `m-22.jpg` | plugs SCALED; course ESTIMATE. Mains leads of tower and display end in American wall plugs (NEMA 5-15) on the desk: ESTIMATE, no photo shows that end |
| Colours | front #8f2734, sides #9a3150, base #4b4e58, fine satin grain | F, C, S and the frames in video-frames/fuel, compared beside F and C with a grey in the same picture | ESTIMATE |

Why the slate set: figures 1-1 and 2-1 of G show this keyboard and mouse, not the older granite ones, and the slate display of the same series is the GDM-5411.

## Lamps and parts that open

Written in `fuel_live.py`, for docs/lab/HQ-LIVE-PARTS.md. VID = two videos of running machines (C1kLB1DCW7g, eorf3CO9UX8).

| Item | What it does | Source | Status |
|---|---|---|---|
| lamp_power | the light bar, lit over its whole length. Solid white: running; blinking white: the power button was pressed; solid red: system board failure; blinking red: memory error or kernel panic; red and white in turn: graphics configuration error | G, table 5-1 "LED Lightbar Signals"; which part glows from VID | READ |
| its colours | white `#f1edff` with a violet tinge, red `#ff2a3c` | VID (C1kLB1DCW7g). The blue bar in eorf3CO9UX8 is not in G: taken as an owner's change | SCALED |
| lamp_cd | small dark window left of the eject key | D | place SCALED; green when lit ESTIMATE |
| lamp_num, lamp_caps, lamp_scroll | the three oval windows over the number pad | K, the signs under them | place SCALED; yellow-green when lit ESTIMATE, no photo shows one lit |
| door_front | turns 100 degrees to the right on two goose-neck arms | D and VID (door open), G figure 2-6 | angle SCALED +-10 degrees |
| hinge line | leans back with the front, 103.5 mm to the right of the middle and 7 mm behind the red face; the lower arm sits 13 mm over the groove | set so that the door and its arms pass clear of the frame; D for the height of the arms | ESTIMATE |
| rear lower edge of the door | cut back up to 7.5 mm towards the hinges, unseen when shut: it passes over the rising edge of the panel below | | ESTIMATE |
| tray_cd | the front of the tray comes 140 mm out with the tray; the eject key works it | D (front); the tray itself like common drives of 2002 | ESTIMATE |

## Units that come off

G opens the machine so: loosen the two captive thumbscrews at the rear, pull the side panel to the rear and lift it off its lower edge; then the bezel comes off, its drive bay cover and door with it. Each unit is a set of objects whose names start with the unit's name (`<unit>_<n>_<part>`).

| Unit | Name | Panel |
|---|---|---|
| Two thumbscrews | `side_screws` | `panel_screws`, 1 |
| Side panel | `side_panel` | `panel_side`, 2 |
| Bezel | `bezel_frame`, `bezel_strip`, `bezel_lower`, `bezel_lens`, `bezel_grille`, `bezel_base` | `panel_bezel`, 3 |
| Cover of the empty drive bay, snaps out of the bezel | `bay_cover` | `panel_bezel`, 3 |
| Door on the bezel | `door` | `panel_door`, 3 |
| CD drive | `cdrom` | stays |
| Power supply plate with inlet | `psu` | stays |
| I/O panel with its connectors | `io_panel` | stays |
| PCI blanks, their cover | `pci_blank_1` to `pci_blank_4`, `pci_cover` | stay |
| Graphics bracket with its connectors | `gfx_bracket` | stays |
| Rear fan | `rear_fan` | stays |
| Right side and top; case | `top_cover`, `chassis` | stay |

Dark backs that stand in for the inside are named `fill_*` and are dropped from the open version. The clear space inside is 205 x 392 x 464 mm.

| View | Photo (`tyo/fuel/ref/`) |
|---|---|
| `ref_edesta` | `ss-front.jpg` |
| `ref_edesta2` | `tp-front.jpg` |
| `ref_kulma` | `commons-front.jpg` |
| `ref_sisus` | `inside/ss-interior.jpg` |
| `ref_takaa` | `ss-back.jpg` |
| `ref_nappis` | `msu/m-19.jpg` (straight from above, no solved camera) |

## Insides

Code: `fuel_inside.py` (parts, steps), `fuel_layout.py`, `fuel_boards.py`, `fuel_units.py`, `fuel_case.py`, artwork `fuel_board_art.py`, `fuel_inside_art.py`.
P = photos of two opened machines (archive.irixnet.org, sgidepot.co.uk). 3-9, 4-19, 4-45, 4-46 = figures of G.

| Item | Source | Status |
|---|---|---|
| Side view: place and size of every unit | 3-9, read in pixels, with the case's 441 x 473 mm | SCALED, about 2 mm |
| Depth from the open side | standard sizes of drives and supply; supply, fan and graphics bracket from the rear photo, CD drive from the front photo | ESTIMATE between those |
| Front wall behind the bezel: about 480 openings, raised field, screws, covers of the two empty bays and of the lower drive cage | lines of 4-45 and 4-19, squared up on the wall's four corners | SCALED, about 1 mm; the field stands out 8.5 mm: ESTIMATE |
| Grey frame inside the bezel: windows, screws, hooks | 4-46, drawn obliquely | places SCALED, about 5 mm; depth ESTIMATE |
| Switch and lamp unit | 4-19, 4-45, 4-47 | shape SCALED, depth ESTIMATE |
| System board, processor board, graphics board, memory | P | places SCALED, small parts filled in |
| Air duct, fan housings, their labels | P | SCALED |
| Order of the steps | G, chapter 4; graphics module after sgidepot's photo guide, which tilts it out of its sockets | followed |

The bezel's tabs, the harness of the switches and the leads of the fans' plugs are simplified. Serial numbers are left out and bar codes are random.
