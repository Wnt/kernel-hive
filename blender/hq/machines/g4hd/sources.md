# Apple Power Mac G4 (FW 800), dual 1.42 GHz (2003), with the 23-inch Cinema HD Display: source table

Version: M8841LL/A of the family M8570, on sale from 28 January 2003, the fastest and dearest of its line. With it the Apple Cinema HD Display M8536 (clear acrylic, ADC),
the black Apple Pro Keyboard M7803 and the Apple Pro Mouse M5769. The aluminium display A1082 came in June 2004 with DVI, after this computer.

"SM" is Apple's service manual "Power Mac G4 (Mirrored Drive Doors / FW 800)" of 28 January 2003; "UG" the user's guide "Setting Up Your Power Mac G4". "front", "back", "side", "sideopen" are
"Apple PowerMac G4 M8570 MDD ..." by baku13, Wikimedia Commons, CC BY-SA 3.0; "MDD" and "MDD open" are "PowerMac G4 MDD(.open).jpg" there (CC BY-SA 2.0);
"JG" are the photos of Jeff Geerling's build log of this computer (2024). All served local comparison only.

| item | modelled | source | how |
|---|---|---|---|
| Which computer | dual 1.42 GHz, 2 MB L3 cache a processor, 512 MB, 120 GB, SuperDrive, Radeon 9000 Pro with ADC and DVI | support.apple.com/112558; Apple's press release of 28 January 2003 | stated |
| Sold with the display | the same release sets the new prices of the computer and of the flat displays | Apple's press release of 28 January 2003 | stated |
| Computer, over all | 226 W x 467 D x 432 H mm with the handles | support.apple.com/112558; same shell as `g4/shell.py` | MEASURED |
| Shell, side panels, screws, latch | shape of `g4/shell.py`, silver grey; pull ring clear | front, back, side | SCALED; agrees with the photos within 2 to 3 mm |
| Handles | the arches of `g4/shell.py`, smooth inside without grooves | JG, MDD | shape SCALED, thickness ESTIMATE |
| Front | loudspeaker, mirrored panel 149 x 110.5 mm, four intakes 19.5 x 35.5 mm | front, laid flat with a camera solved from twelve points of the shell | SCALED; widths stretched by 1.05, which brings the slots at the rear to 20.32 mm |
| Depths in the front | loudspeaker well 9 mm, mirror 1 mm deep, intakes 24 mm | JG, MDD | ESTIMATE |
| Loudspeaker | bright dome in a cream surround and a clear ring | JG | SCALED |
| Power button, headphone jack | 13 mm clear button with a white mark; 3.5 mm jack with its sign | front, JG; SM front panel board | SCALED |
| Rear moulding | round holes 11.6 mm in rows, joint of the door, slot well, mains inlet, hex screws | back, laid flat the same way; SM p. 149 | SCALED; depth of the slot well 19 to 25 mm from the photo |
| Port column | from the top: USB, USB, FireWire 400, FireWire 400, FireWire 800, Ethernet beside the modem, line in, line out, loudspeaker jack | SM p. 149 (drawing of the FW 800 rear), p. 147 (its board) | order PROVEN, places SCALED, sockets of standard size |
| Slots | five, 20.32 mm apart, digits 1 to 5; four perforated blanks | back | SCALED |
| Graphics card | ADC and DVI in slot 1 | support.apple.com/112558; back | SCALED |
| Configuration label | wording of the dual 1.42; bar codes neutral, no serial number | back; support.apple.com/112558 | layout SCALED, wording ESTIMATE |
| Wording under the slots | name, rating, agency marks, year 2003 | back (its year is 2002) | SCALED; year ESTIMATE |
| Mains inlet | C14, no outlet and no voltage selector | back | SCALED |
| Underside | sheet, pressed ovals and rows of holes of the graphite computer | `g4/art.py` | ESTIMATE, no photo of this model's underside |
| Display | `shared/cinema23_display.py`, unchanged | `shared/cinema23_display.py` and support.apple.com/112508 | see there |
| Keyboard, mouse | `shared/apple_pro_input.py`, unchanged | g4/sources.md | see there |
| Cables | display lead in the ADC socket: picture, USB and power in one; keyboard in a USB port of the display, mouse in the keyboard; white mains lead | UG "Setting Up" shows the ADC display and the keyboard in the display | connections stated; routes ESTIMATE |
| Screen picture | Mac OS X 10.3 desktop, 1680 x 1050 | the museum's `posters/macosx/desktop.webp` | 1.600, as the display's 1920 x 1200 |

## Lamps and parts that open

`live.py`; names and movements follow docs/lab/HQ-LIVE-PARTS.md.

| Item | Modelled | Source | Status |
|---|---|---|---|
| `lamp_power` | the mark of the power button, white when on; slowly pulsing asleep in the real machine | UG, power button light; JG | place SCALED, exact shade ESTIMATE |
| `lamp_monitor` | power light of the display, white | UG of the display; `shared/cinema23_display.py` | see there |
| `lamp_caps`, `lamp_num` | green spots under the smoky caps | as in g4/sources.md | places SCALED, green ESTIMATE |
| `door_cd` | the upper mirrored door falls forward about its lower edge | SM, optical drive bezel; UG "Using the optical drive" | movement stated, pivot and 0.4 s ESTIMATE |
| `tray_cd` | tray of the SuperDrive, comes out 136 mm | UG | tray ESTIMATE, as in g4/sources.md |
| `button_eject` | Media Eject key of the keyboard | UG | function stated, travel ESTIMATE |

The lower door is the blank of the second optical bay: no drive stands behind it, so it does not open.

## Inside

"board" is the straight-on photo of the logic board in SM p. 147, an engineering sample; "sideopen" and "MDD open" as above. The parts come out in the order of SM, Take Apart, except that the outer panels wait until last.

| Item | Modelled | Source | Status |
|---|---|---|---|
| Side door | turns 90 degrees about x 82, z 39.5, with the logic board, the slots and the ports | SM "Opening the Computer"; sideopen | SCALED; on the way it slides out up to 21 mm and dips 14 mm with its hinge, so that its curled edge and the slot well clear the case; a corner of the lower rear handle foot and dark plates behind the moulding are trimmed in the openable model, ESTIMATE |
| Logic board | outline, holes, sockets, chips, cans, copper fields | board, laid flat, 4.43 and 4.54 pixels a mm | SCALED; tracks and the smallest parts invented |
| Colour of the boards | logic board blue, processor card blue green | sideopen, MDD open, JG; the sample in SM is green | agrees with three real machines; exact shade ESTIMATE |
| Logic board, solder side | pins and holes of what is on the front | none found | ESTIMATE |
| Heat sink | close fins from front to rear, stepped back over the ports, red triangle | sideopen | SCALED; count and metal ESTIMATE |
| Processor card | two processors, level 3 cache, coils, connector | JG; SM "Processor" | layout by eye, back ESTIMATE |
| Stiffener | black strip with a step | SM; sideopen | SCALED by eye |
| Memory | two PC2700 modules of 256 MB | 512 MB in support.apple.com/112558 | split in two ESTIMATE |
| Graphics card | solder side with labels | sideopen | SCALED by eye; component side ESTIMATE, kept plain |
| Modem, battery | card with black sheet and label; half AA cell | sideopen, board | SCALED by eye |
| Optical fan | small fan in a frame of foam beside the board | sideopen | SCALED by eye |
| AirPort | bracket and aerial lead, no card | sideopen, MDD open | card was an option |
| Case frame, shelf, far wall | folded sheet, shelf on stays, fields of holes | SM photos; sideopen; JG | SCALED by eye, about 5 mm; depths ESTIMATE |
| Power supply | grey box, two fans at the front end, label | JG; MDD open | SCALED by eye; mains rating and 25 V 4 A from UG, other values ESTIMATE |
| Optical drive carrier | two bays, tabs, ventilation holes | sideopen, MDD open; SM | SCALED; rear cover drawn over the lower bay only, so that the plugs show, ESTIMATE |
| SuperDrive | black front, label, plugs | SM "Optical Drive" | front ESTIMATE |
| Hard disk carriers | rear one upright with one 120 GB disk, front one empty | SM "Hard Drive Carrier"; sideopen | SCALED by eye; label without a maker |
| Lower fan, loudspeaker, front panel board | 120 mm fan, white box, board with button and jack | SM; JG | SCALED by eye; back of the board ESTIMATE |
| Cables | supply bundle behind the optical carrier; ribbons for the drives; ribbon and lead of the front panel in the guides | sideopen, MDD open; SM | routes by eye; colours by the 24 contact plug, partly ESTIMATE |
| Rest places | laid out on the desk to the left and in front | none | ESTIMATE; the leads and the plugs travel with the power supply |
