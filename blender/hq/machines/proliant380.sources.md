# Compaq ProLiant DL380, first generation: sources

MEASURED = stated by Compaq or a standard. SCALED = read off Compaq's drawing or a photo with a known scale. ESTIMATE = judged by eye.

## The unit

The ProLiant DL380 as it was sold from December 1999 to 2001: three rack units, opal front, one 733 MHz Pentium III, four 18.2 GB hot-plug drives, one
supply. It is not the DL380 G2 of 2001 (two units, dark grey). The name "G1" is a later one.

No sharp photo of a whole one was found. The shape is measured from the vector drawings of Compaq's own guide; materials and colours follow photos of
its spare parts, Compaq's small web picture and one sister machine. Left and right are as seen from the front.

- GUIDE: Compaq ProLiant DL380 Setup and Installation Guide, 120133-002, second edition, December 1999. Figures 1-1 to 1-6, 1-10, 1-11, 3-1 to 3-36, 5-2, 5-6. The copy is a draft; only measures and words for parts were taken from it.
- WEB: Compaq's web pages on the DL380 of 2001 (web.archive.org): technical data, options, one picture of 178 x 270 pixels.
- PARTS: sellers' photos of its spare parts: system board 157824-001, riser 159128-001, fan 157383-003, supply 159125-001, drive 104663-001, processor kit 161085.
- DL580: a sister, not this machine. Photo "Compaq Proliant decomissioning - IMG 3487.jpg" (Wikimedia Commons, CC BY 2.0) for the wordmarks, handles and paint; its Maintenance and Service Guide 152301-003, p. 4-19, for the lamps of the hot-plug drives.

All pictures were used for comparison only; everything here is drawn anew. That is also why the card has no photo of this machine: the only openly
licensed one shows the DL580.

On purpose: no mains cords, so that the inlet stays visible; no serial numbers, bar codes with content or owners' labels; no model name plate, as no
source shows its wording; no cable arm and no rails, which belong to a rack.

## Server, closed

| Item | Modelled | Source | Status |
|---|---|---|---|
| Front plate | 482.6 x 131 mm | WEB (13.1 x 48.3 cm), EIA-310 | MEASURED |
| Body | chassis 426 mm wide, lid 444.6 mm, 561 mm deep | GUIDE table E-1 (45.0 x 56.1 cm), figure 1-4 | depth MEASURED, widths SCALED |
| Depth over all | 635 mm, handle to supply lever; WEB says 625 mm | figure 1-5, whose parallel projection was solved from known points | SCALED, about 10 mm over |
| Everything on the front: openings, screws, thumbscrews, panel, slot | places within about 0.3 mm | figure 1-2 | SCALED |
| Everything on the rear: fan grille of 25 slots, slot covers, connectors, bays | places within about 0.3 mm | figure 1-4 | SCALED |
| Handles, thumbscrews, levers in depth | handle 29.5 mm, lever 55 mm | figures 1-3 and 1-5 | SCALED |
| Bow of the oval panel, depth of the drive fronts | 4.8 mm; 1.2 mm behind the plate | figures 1-2, 1-3 | ESTIMATE, the drawings disagree by a few mm |
| Hot-plug drives | lever, burgundy tab, lamp window, label field, two cast plates each side, springs | PARTS drive 104663-001, sizes figure 1-2 | SCALED, wording read from the photo |
| Hot-plug drives, details | grey label field, lamp signs hardly visible when dark, row of air slots on the lever, flat contact springs, darker tab | PARTS drive 104663-001 and its Ultra3 successor 142673 for the slots and springs | by eye |
| Side wall of the drive cage beside the drives | plain sheet | none; hides the empty case | ESTIMATE |
| COMPAQ and PROLIANT over the drives | red and grey | DL580 photo, place figure 1-2 | shape traced from the sister |
| CD-ROM drive front, blanks with ribs | button, pinhole, step of the frame | figure 1-2 | SCALED |
| Supply | fan guard, inlet, burgundy lever and surround with its print | PARTS supply 159125-001, places figure 1-4 | SCALED |
| Cover of supply bay 2 | drawn with the same lever; colours as on the supply | figure 1-4 | shape SCALED, colours ESTIMATE |
| Latches of the slots | black | figures 1-4 and 3-11 | shape SCALED, colour ESTIMATE |
| Colours of the connectors | video blue, parallel burgundy, serial teal, mouse green, keyboard purple | GUIDE table 1-3 | MEASURED by name, tone ESTIMATE |
| Vent holes on the left side | 17 x 12 holes near the front | WEB picture | that they are there: seen; number and size ESTIMATE |
| Right side | plain, a step and rivets low down | figure 1-1 | SCALED |
| Paint | opal front; lid bluish grey; chassis zinc, the rear wall paler as in the photos of the supply | WEB picture, DL580 photo, option list ("Opal") | by eye |
| Signs beside the four front lamps | left out | not legible in any figure | - |

## The set

| Item | Modelled | Source | Status |
|---|---|---|---|
| Monitor | `mon_mv540`, Compaq MV540 | WEB option list names V500, V700, P700, S710 and flat panels, not the MV540 | a stand-in of the same maker and time |
| Keyboard and mouse | those of the Deskpro EN, by its own functions | `deskproen.sources.md` | their pairing with the server is an ESTIMATE; the sockets take them |
| Server flat on the desk | - | made for a rack; GUIDE shows it in one | our choice |

## Lamps and parts that open

Code: `proliant380_live.py`.

| Lamp | Place | Meaning | Colour when lit |
|---|---|---|---|
| `lamp_power` | oval panel, first under the button | GUIDE table 1-7: amber standby, green on | green and amber, GUIDE |
| `lamp_hd` | second | activity of disks, CD-ROM and SCSI devices | green, GUIDE |
| `lamp_link` | third | network linked | green, GUIDE |
| `lamp_net` | fourth | network activity | green, GUIDE |
| `lamp_hd_0` to `_3` | arrow in the window of each drive, 0 is the lowest | drive access | green, DL580 guide |
| `lamp_disk_0_power` to `_3_power` | drive sign beside it | drive online | green, DL580 guide |
| `lamp_fault_0` to `_3` | crossed drive sign | drive failure, dark in use | amber, DL580 guide |
| `lamp_cd` | front of the CD-ROM drive, beside the button | in use | GUIDE p. 1-19 names it; place and green ESTIMATE |
| `lamp_fd0` | round window over the eject button | in use | GUIDE names it; that the round window of figure 1-2 is the lamp, and green, ESTIMATE |
| `lamp_supply` | rear, beside the inlet | power present and server on | green, GUIDE p. 1-20 |
| `lamp_nic_active`, `lamp_nic_link` | on the RJ-45, left and right seen from behind | activity, link; dark here, no cable stands in it | green, GUIDE figure 1-11, tone ESTIMATE |
| `lamp_num`, `lamp_caps`, `lamp_scroll` | keyboard | lock keys | as `deskproen.sources.md` |

| Part | How it opens | Source |
|---|---|---|
| `tray_cd` | the whole front of the slim drive comes out 128 mm with its button and lamp | front figure 1-2; inside, length and time ESTIMATE after slim drives of its kind |
| `button_fd0` | goes in 1.6 mm | figure 1-2, 3-19 (caution about the button); travel ESTIMATE |

Without tools only the lid comes off (three thumbscrews, slide back an inch, lift: GUIDE p. 3-3). The hot-plug drives stay in: pulling one is a technician's work.

| View in `proliant380.json` | Compared with |
|---|---|
| `f_suora`, `f_media`, `f_paneeli` | figure 1-2 |
| `f_levyt`, `f_levy` | photo of the drive 104663-001 |
| `f_logo` | DL580 photo |
| `r_suora`, `r_portit` | figure 1-4 |
| `r_virta` | photo of the supply 159125-001 |
| `ref_kuva`, `kylkireiat` | WEB picture |
| `ref_fig1_1` | figure 1-1 |

## Inside

A server as it left the factory: one processor, one power module, one memory module, no cards, one supply. Order of taking apart: GUIDE chapter 3;
the system board comes last, "single thumbscrew removal" (WEB), no figure shows it.

| Item | Modelled | Source | Status |
|---|---|---|---|
| Cages, fans, riser, brace, card support, places | x, y, z of their edges | figure 1-5, solved as above, within about 3 mm | SCALED |
| System board | outline, sockets, slots, chips, tantalum and purple capacitors, connectors, screws | photo of 157824-001 from above, laid over the rear connectors, 4.22 pixels a mm; names figure 1-6 | places SCALED (about 3 mm), heights ESTIMATE |
| Print of chips | ATI and COMPAQ on two; the others too small to read, grey lines | same photo | - |
| Small parts, tracks, solder side | thick and thin after the photo, single places by lot | same | ESTIMATE |
| Processor | Slot 1 cartridge, heat sink of 21 x 13 pins in three groups | PARTS kit 161085 (866 MHz, the same kit family), figure 1-6 for the side of the sink | SCALED, depth ESTIMATE, back of the cartridge plain |
| Power module | 11 blue capacitors, two wound cores, cooling tab | same photo, figure 3-6 | SCALED |
| Memory module | one 128 MB registered module in socket 1 | GUIDE p. 3-9 | chips and height ESTIMATE |
| Riser | four slots, the lowest 32-bit, texts | photo of 159128-001 flat | SCALED |
| Supply | box, label without its serial number, slotted end, card edge | three photos of 159125-001 | SCALED; long warnings as grey lines |
| Disk | sled, round cover, label, connector | photos of 104663-001 | SCALED; only the clear words of the label |
| Rear fan | 92 mm, guard towards the inside | photo of 157383-003 | SCALED |
| Fan before the supplies | rounded housing, round opening, guard | figure 1-5 | shape SCALED; black, and the fan's size, ESTIMATE |
| Smart Array memory card, battery | in their sockets | board photos | SCALED |
| CD-ROM and diskette drives | plain bodies on their sheets | figures 1-5, 3-17 to 3-19, 3-34 | outside SCALED, details ESTIMATE |
| Trays of the bay covers | two sheets | figure 3-23 | ESTIMATE |
| Disk backplane, board behind the supplies, board behind the lamps | plain green boards with sockets | only edges show in figure 1-5 | ESTIMATE |
| Cables | strands tied in two places | figure 5-6 | form SCALED, course, colours and the power wires ESTIMATE |
