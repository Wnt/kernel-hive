# hp workstation c3700: sources

MEASURED = stated by HP. SCALED = read off a photo or HP's drawing with a known scale. ESTIMATE = judged by eye.

## The unit

The hp workstation c3700 of 2001, product A6057B, one PA-8700 at 750 MHz, for HP-UX 11i. It carries HP's new wordmark. Its sisters C3000 and C3600 sit in
the same case but say "HEWLETT PACKARD" and "VISUALIZE" on the front and carry a large print on the right side: none of that is on this model.
Left and right are as seen from the front.

- DATA: HP data sheet 5981-3990EN, "hp workstations c3700 and c3750", November 2002. Sizes, slots, drives, list of displays.
- HANDBOOK: HP Service Handbook, B1000/C3000, May 2001. It lists the processor assembly of the C3700. Chapter 4 gives the order of taking apart; p. 21 to 26 the front, the display, the rear.
- AD: nine photos of one c3700 in a private seller's ad: front square on, front at an angle, rear connectors, card slots, front panel off, disk, inside.
- COMMONS: photos of an open c3700 and of its system board A6057-66515 (Wikimedia Commons, CC BY-SA 3.0); the fx10 Pro card (CC BY-SA 4.0).
- C3600: a dealer's two photos of an A5992A: front with the right side, and the whole rear.

All pictures were used for comparison only; everything here is drawn anew. There is no openly licensed photo of a closed c3700, so the card has none.

On purpose: no mains cords, so that the inlet stays visible; no serial number, no network address; bar codes are plain bars without content, small print is grey lines.

## Computer, closed

| Item | Modelled | Source | Status |
|---|---|---|---|
| Case | 445 x 229 x 495 mm | DATA | MEASURED |
| Front: openings, slats, plates, lettering | places | AD front photo, solved with the outer size | SCALED |
| Bow of the front, lean of the display panel, depth of the drives | 9.5 mm, about 14 degrees running out into the face in a soft curve, 4 mm | AD angle photo | ESTIMATE |
| hp mark, "hp workstation c3700" | redrawn | AD front photo | SCALED |
| Display | 2 x 16 characters, unlit cells, no text | AD, HANDBOOK p. 21, 22 | SCALED |
| Lock, blue frame, blank of the diskette bay | - | AD, front on and front off | SCALED |
| DVD-ROM drive | tray, headphone socket, wheel, lamp, button | AD front photo | SCALED |
| Blue latch buttons | two on the right edge | C3600 photo, HANDBOOK p. 98 | SCALED |
| Right side | bare | C3600 photo without its print | that a c3700 has no print: an inference, ESTIMATE |
| Left side, two thumbscrews, padlock pin | - | AD, C3600 rear, HANDBOOK p. 30, 100 | SCALED |
| Rear plate, holes, fans, ribbed slot covers, one unbroken blue strip of slot numbers, inlet | places | C3600 rear, solved with the outer size | SCALED |
| Connector strip and its signs, rear labels | places, wording | AD rear photo | SCALED |
| Graphics card in slot 2 | VGA, stereo, DVI | AD slot photo | SCALED |
| Blue feet, underside | plain underside | AD, C3600 | feet SCALED, underside ESTIMATE |
| Paint | warm dark grey, lavender blue, beige | AD, C3600, COMMONS, whose light differs | by eye |

## The set

| Item | Modelled | Source | Status |
|---|---|---|---|
| Display | `mon_p1130` | DATA names the p1130 | see `mon_p1130/sources.md` |
| Keyboard and mouse | the B160L's, from `hp.py`, with USB plugs | HANDBOOK p. 95 lists USB keyboard A4983-60401 and mouse A4983-60101; no picture of them was found | STAND-IN; AD shows a similar beige HP keyboard on an adapter |
| Tower on the desk, right of the display | - | - | our choice |
| Course of the cables | from the USB sockets and the VGA socket | - | ESTIMATE |

## Lamps and parts that open

Code: `live.py`.

| Lamp | Place | Meaning | Colour when lit |
|---|---|---|---|
| `lamp_display` | glass of the display | back light, on while the machine runs. HP's heart, disk and network symbols stand in the text and are not drawn | yellow-green, AD |
| `lamp_cd` | front of the DVD drive | in use, HANDBOOK p. 23 | yellow-green, AD |
| `lamp_link`, `lamp_net` | in the LAN socket, upper and lower | that there are two: AD. Meaning not found: link and traffic, and which is which, ESTIMATE | green, ESTIMATE |
| `lamp_caps`, `lamp_num`, `lamp_scroll` | keyboard | lock keys | as in the B160L |

The power button has no lamp: none is seen in the photos or named in HANDBOOK.

| Part | How it opens | Source |
|---|---|---|
| `tray_cd` | comes out 132 mm with its front | place AD; travel and inside of the tray ESTIMATE |
| `button_cd` | works the tray | AD; travel ESTIMATE |
| `button_power` | goes in | HANDBOOK p. 21; travel ESTIMATE |

The front panel, the side panel and the disks are service work and belong to the version that opens. The TOC button at the rear stays still.

| View in `spec.json` | Compared with |
|---|---|
| `ref_2`, `f_lcd`, `f_levyt` | AD front photo |
| `ref_1`, `f_levyviisto` | AD angle photo |
| `oikea` | C3600 front and right side |
| `takaa`, `r_virta`, `r_lukko` | C3600 rear |
| `r_portit_yla`, `r_portit_ala`, `r_kilvet` | AD rear connectors |
| `r_kortti` | AD card slots |

## Inside

The machine of the photos: one processor, four memory modules (which sockets: COMMONS), one graphics card, two 18.2 GB disks, a DVD drive.
Order of taking apart: HANDBOOK chapter 4. The handbook lays the machine on its side for the supply; here it stays upright.

| Item | Modelled | Source | Status |
|---|---|---|---|
| Places of the units | x, y, z of their edges | COMMONS photo of the open machine, straight on, scaled by the case | SCALED, depth towards the right side ESTIMATE |
| System board | outline, sockets, slots, chips, heat sinks, connectors | COMMONS photo from above, laid over the rear connectors | places SCALED, heights ESTIMATE |
| Print of chips | only names that can be read; the others plain | same | - |
| Small parts, tracks, solder side | thick and thin after the photo, single places by lot | same | ESTIMATE |
| Processor and its cooler | round cooler with a fan | COMMONS, AD | SCALED, height ESTIMATE |
| Fan of the cards | inside a round blue tube, no square frame to be seen | COMMONS | SEEN, size of the frame ESTIMATE |
| Graphics card | fx10 Pro, two heat sinks | COMMONS fx10 photo, AD | SCALED; that the photographed machine has this very card: ESTIMATE |
| Power supply | box, grids, handle, screws, hinge pins | HANDBOOK p. 102 to 105, AD | shape SCALED, coils behind the grid and its plain label ESTIMATE |
| Housing of the mains socket | stays in the chassis when the supply is out | COMMONS photo of the open machine | place SCALED, depth ESTIMATE |
| Disks | IBM Ultrastar on a rail bracket | AD | SCALED, without the serial number |
| Front plate of the chassis | holes, bay numbers, openings | AD, front panel off | SCALED; what stays of the plate behind the display ESTIMATE |
| DVD cage, diskette cage | sheet cages, screws | AD, COMMONS, HANDBOOK p. 118 to 127 | outside SCALED, details ESTIMATE |
| Fans, air divider, card holder | places, blue parts, PULL | COMMONS, HANDBOOK p. 107 to 115 | SCALED |
| Display unit | holder, board, ribbon | AD, HANDBOOK p. 145 | front SCALED, rear ESTIMATE |
| Disk cage, board with the disk sockets | plain sheets, two sockets | HANDBOOK p. 135, 136 | ESTIMATE |
| Cables | flat and round strands | COMMONS | ends SCALED, course ESTIMATE |
