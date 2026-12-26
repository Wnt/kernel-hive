# Sun Ultra 20: what each detail is modelled from

Code: `ultra.py`, `ultra_art.py`, `ultra_ports.py`, `ultra_ports_art.py`, `sun_mark.py`, `ultra_open.py`,
`ultra_kit.py`, `ultra_units.py`, `ultra_in_art.py`, `ultra_units_art.py`. Seller photos are private references: they are named here by what they show and are
neither in this repo nor on any page. "Handbook" is the Sun System Handbook's page of the machine. "Press photos" are PC Watch's of December 2005 (inside, parts and case,
800 by 600); like the drawings of the User Guide they were only looked at and measured.

| Detail | Source | Status |
|---|---|---|
| Case size | Sun "Just the Facts", 2006; its 467 mm depth includes the thumbscrews, the body is 456 mm in the straight side photo | document + photo |
| Front: door, buttons, ports, mesh, badge | Handbook, front zoom, measured in its pixels | photo |
| Tone of the front mesh | silver, as bright as the frame round it: Handbook front zoom and a press photo of the front. It came out dark before, because the rear one of its two sheets was drawn over the front one | photo |
| Blue of the badge | darker than first drawn, set beside the frame's grey in the same two photos | photo, tone in daylight ESTIMATED |
| Label on the processor fan's hub | silver, blue AVC inside a ring: Handbook, left side open zoom, and a press photo of the open side. It was modelled before but faced away from the visitor; the small print round it is left out | photo |
| Rear sheet, slots, screws, rivets, labels' places | Handbook, rear zoom | photo |
| Fan guard: 12 by 12 square holes, 7.46 mm pitch, solid corner cells, white snaps | same photo | photo |
| Fan and its Delta label | same photo; small print of the label is partly read, date left out | photo |
| VGA, audio, USB, RJ45: place, order, colours | same photo; pin pitch from the connector standards | photo + standard |
| DVI-I sockets, S-video | same photo; contact layout from the DVI and mini-DIN standards | photo + standard |
| C14 inlet, rocker switch, supply mesh | same photo; inlet from IEC 60320 | photo + standard |
| Parts seen through the supply mesh | same photo: colour and place only | photo, depth ESTIMATED |
| Sun mark | outline of Commons "Sun-Logo.svg"; compared with badge, rear panel and keyboard photos | drawing + photo |
| USB plug of keyboard and mouse | close-up photo of a Type 7 cable | photo |
| Which port the monitor uses | Ultra 20 User Guide 819-2146: the DVI port of the NVIDIA card | document |
| DVI plug: grip and thumbscrews | none found | ESTIMATED, photo requested |
| Monitor front, rear, stand | user guide of the X7197A and Sun's own pictures; feet thickness ESTIMATED | document + photo |
| Monitor's own connectors and where the cable enters | none found; modelled as hidden under the rear cover | ESTIMATED, photo requested |
| Keyboard top, underside, cable exits | seller photos, scaled by the 19.05 mm key pitch; height ESTIMATED | photo |
| Mouse 371-0788 | seller photos from above and below; side profile ESTIMATED | photo, side requested |
| Motherboard: places of slots, chips, chokes, sockets | Handbook, left side open zoom | photo |
| Depths inside | press photos from the side and from the front corner: both cameras solved, shared points triangulated, 1 to 4 px off | measured |
| Heights on the motherboard | connector standards and the same two photos; small parts ESTIMATED | partly estimated |
| Processor, Socket 939, retention frame | press close-up; lot number left out | photo |
| Quadro FX 1400: outline, cooler, fan, badge, memory, capacitors | press photo from straight above, squared up; small passives are filler | photo |
| Back of the graphics card, solder side of the disks | none found | ESTIMATED |
| CPU cooler with its duct and lever, disk bracket 540-3024, cage, backplane, drive bay lever | press close-ups of each | photo; cooler's underside ESTIMATED |
| Cables inside: colour, route, plugs | Handbook photo and three press photos; runs hidden behind parts ESTIMATED | photo |
| Order of the cables in depth | as they come off: audio and switch leads outermost, then the ribbon, the front panel leads, the supply's leads at the wall | ESTIMATED: the photos are taken straight on; drawn so that no lead runs through another |
| Clips of the ribbon and bands of the floor saddles | clips open towards the wall; bands come off with the leads | look: photo; opening ESTIMATED |
| Disk power lead | plug with the unused second plug on it; its wires up to the loom are drawn live | plug and colours: photo; hidden run ESTIMATED |
| Side panel's inner face with the service sheet | press photo | photo |
| Chassis front behind the bezel | User Guide drawings; its lower air holes from a press photo | drawing, partly ESTIMATED |
| Part numbers and names | Handbook, component list | document |
| Order of taking apart | Ultra 20 User Guide 819-2146, chapter 4 (replacement procedures) | document |
| Power cords | left out: no photo of the ones Sun supplied | MISSING |

The Ultra 20 M2 has the same chassis but another motherboard. Only its chassis was compared.

## Lamps and parts that open

Code: `machines/ultra20_live.py`; the pieces are drawn in `ultra.py`. "Owner's Guide" is Sun's guide of the 24.1-inch LCD monitor.

| Lamp or part | Place and unlit look | Meaning and lit colour | Status |
|---|---|---|---|
| `lamp_power` | the round "OK" lamp right of the power button; dark grey in Handbook, front zoom, and in two video frames of sister models that are off. It was drawn lit before | User Guide 819-2146, table 1-2: power LED; blinks in low-power mode. Green in the Handbook's front drawing | place, look, meaning: photo + document; shade of green ESTIMATE |
| No disk lamp, no DVD lamp | the front has one lamp only (table 1-2 and the front photo). The drive's own lamp sits behind the silver bezel | the list had `hd` and `cd`: taken out | photo + document |
| `lamp_monitor` | left of the display's power button: Handbook photo of the X7197A and Owner's Guide, figure 1-9 | Owner's Guide, page 12: green in use, amber in sleep mode | document; shades ESTIMATE |
| `lamp_source_0`, `lamp_source_1` | small lamps under the figures 1 and 2 beside the SOURCE button, 10.1 and 17.3 mm from its middle: figure 1-9, scaled by the button spacing. The figures stood in their place before and are now 4 mm higher | Owner's Guide, page 11: green, 1 for the workstation, 2 for an external video source. Number 2 stays dark here | document; shade ESTIMATE |
| `lamp_num`, `lamp_caps`, `lamp_scroll`, `lamp_compose` | in the strip above F5 to F12, in this order; dark dots in the seller photos and a video frame | the legends beside them | place: photo; lit colour green is an ESTIMATE, no photo of a lit one |
| `lamp_mouse` | light window in the underside, a round hollow with a wedge towards the heel: seller photos of the 371-0788 from below | the red light of the optical sensor, on while the mouse has power | window: photo; its depth (4 mm) and the red are ESTIMATES |
| `tray_cd` | the dark panel in the front opening is the front of the drive's own tray: press photo and a frame of the M2 show the DVD and CD marks on it. It has no flap. The sides of the opening are black, as in the Handbook photo | comes 122 mm out in 1.6 s | panel: photo; tray behind it (hollows of 121 and 82 mm, slot, slides) and the time: ESTIMATE, usual form of a half-height drive |
| `button_cd` | the silver bar under the opening's right end; User Guide, page 2-4, calls it the eject button | pushes the drive's own button | photo + document; travel of 0.8 mm ESTIMATE |

In the opened machine the front of the tray now comes out with the DVD drive, not with the bezel.
