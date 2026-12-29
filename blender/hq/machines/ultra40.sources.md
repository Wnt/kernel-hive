# Sun Ultra 40: what each detail is modelled from

Code: `ultra40.py`, `ultra40_rear.py`, `ultra40_art.py`, `ultra40_live.py`; inside `ultra40_layout.py`, `ultra40_board.py`, `ultra40_units.py`, `ultra40_inart.py`, `ultra40_open.py`. Everything the machine shares with the Ultra 45 is drawn by that machine's modules, so its rows are in `ultra45.sources.md`.
Short names: HB = Sun System Handbook, page of the Ultra 40, with straight-on photos: front 4.94, rear 5.12, left side open 4.75 pixels a mm. SM = service manual 820-0123-13, text and drawings.
The photos were looked at and measured; nothing of them is in this repo. MEASURED: a figure printed by Sun. SCALED: read off a photo or a drawing.

## Same as the Ultra 45, and different

| Part | Compared | Result |
|---|---|---|
| Size | HB: 445 x 205 x 569 mm | same |
| Bezel, mesh, disc slot, badge, side cover, stabilizer, access panel | HB front and side photos of both machines laid over each other | same, to 0.5 mm |
| Name plate and service label | HB | "Ultra 40" |
| Front controls | HB front photo | one lamp, no fault lamp; two FireWire sockets that the Ultra 45 lacks |
| Rear hole fields | HB rear photos of both | same pitch and place; the big field reaches further down beside the ports |
| Rear ports | HB rear photo and callout | six sound jacks, optical and coaxial digital sound out and in, two network ports (port 0 below), six USB; no serial ports |
| Slots | HB; print on the board and the label | PCI-E 3, 2, 1, PCI 1, 0, PCI-E 0 |
| Board tray, latch, fan tray, disks, module, DVD drive, supply | HB open photos of both; SM's drawings | same, drawn once |
| System board, processors, coolers, memory, graphics card, cables, both backplanes | HB open photo | different, drawn for this machine |

## Outside

| Item | Modelled | Source | Status |
|---|---|---|---|
| Port plate, its signs, slot label | places, colours, wording | HB, rear photo | SCALED; wording at the limit of legibility |
| Approvals label | wording as far as it can be read; numbers left out | HB, rear photo | SCALED |
| Padlock staple, two round holes | pushed in, as in the photo | HB, rear photo | SCALED, depth ESTIMATE |
| Graphics card's bracket | two DVI-I sockets and a three-pin stereo socket | HB, rear photo | SCALED |
| Monitor | 24.1-inch LCD X7203A, 1920 x 1200: `mon_x7203a.sources.md` | on sale from August 2006 | document, choice of model |
| Monitor cable | DVI at both ends | sockets of card and display | document; route and plug ESTIMATE |
| Keyboard and mouse | the Ultra 20's Type 7 set | `ultra20.sources.md` | see there |

## Lamps and parts that open

| Lamp or part | Place | Status |
|---|---|---|
| `lamp_power` | the only lamp of the front | HB front photo; shade when lit ESTIMATE |
| `lamp_link`, `lamp_net`, `lamp_link_1`, `lamp_net_1` | beside the two network sockets, port 0 is the lower | HB rear photo and callout; shades ESTIMATE |
| `lamp_num`, `lamp_caps`, `lamp_scroll`, `lamp_compose`, `lamp_mouse` | keyboard and mouse | see `ultra20.sources.md` |
| `button_cd`, `button_power` | as on the Ultra 45 | travel ESTIMATE |
| No tray, no door | slot drive | HB front photo |

## Inside

| Item | Modelled | Source | Status |
|---|---|---|---|
| System board | connectors, slots, sockets, chips, coils, capacitors, copper fields, printed names | HB open photo; names checked against SM's drawing | places SCALED, heights ESTIMATE |
| Smallest parts, tracks, solder side | drawn by lot | not legible | ESTIMATE |
| Two Opteron processors, sockets | Socket 940, 40 mm square, 31 x 31 field of pins with an empty middle | SM; the maker's data | size document; engraving, exact pins ESTIMATE |
| Two coolers | cap with six copper pipe ends, four screws, faint arrow and "Air Flow"; two stacks of fins with a fan between | HB open photo (cap, foot), SM's exploded drawing (stacks, fan) | outline SCALED, height 92 mm ESTIMATE |
| Memory | four modules at processor 0, the slots of processor 1 empty | HB open photo | number and slots as in the photo; chips and label ESTIMATE |
| Graphics card | Quadro FX class, one slot high, black cooler, polished pipe, three big capacitors, six-pin power socket | HB open photo (edge), SM (cards that need the lead) | edge SCALED; blower, fins and back ESTIMATE; no maker's name |
| Power lead of the graphics slots | from P4 to GFX2_PWR_IN on the board and to the card | HB open photo, SM's table of leads | SCALED |
| P1 to P4 and the board's small lead | plugs, wire colours in the order seen, violet, green and brown sleeves, shrink tube | HB open photo | SCALED; hidden ends ESTIMATE |
| Disk cables | four red flat cables and one grey, two ties, black block with yellow clips | HB open photo | SCALED |
| DVD cable | flat grey, green tab "M/B", two folds | HB open photo | SCALED; the stretch behind the module ESTIMATE |
| Leads of the module, fans and disk backplane | plugs and visible stretches | HB open photo | SCALED; the way of the two black cords along the partition ESTIMATE |
| Disk backplane | grid of green spots, tracks, four sockets, three holes, mark and "PCB:PWA-Chicago_HDD BD." | HB open photo | print SCALED; the sockets stand where the Ultra 45's disks need them |
| Fan backplane | green board with an upright black socket and the mark | HB open photo | SCALED |
| Numbers 7 to 0 on the partition's edge, two yellow warning labels | wording and places | HB open photo | SCALED; depth of the edge ESTIMATE; the picture on the label simplified |
| Order of taking apart | ten steps | SM, chapters 3 to 7 | document; length of the moves chosen for the display |

Left out: serial and part numbers, bar codes with numbers, approval numbers, power cords.

## Views that match a photo

| View | Photo it is set beside |
|---|---|
| `ref_edesta` | HB, front |
| `ref_takaa` | HB, rear |
