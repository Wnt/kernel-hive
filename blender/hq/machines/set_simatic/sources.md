# Desk set of the SIMATIC IPC427C: keyboard, mouse and leads

The box is an industrial PC that is sold without keyboard, mouse or monitor, so the make is a free choice and everything
here is a stand-in. HP goes with the monitor shown (L1950g). Keyboard and mouse are the models of the `dc5800` set, built
by its own functions; `dc5800/sources.md` lists their pictures.

MEASURED = a published dimension or a drawing; SCALED = off a photo or another model's table; ESTIMATE = judged by eye.

| Item | Modelled | Source | Basis |
|---|---|---|---|
| Keyboard HP KU-0316, USB | 458 x 163 x 25 mm, keys, legends, lamps, silver band, hp mark, notice | `dc5800/kbd.py`; `dc5800/sources.md` (HP hardware guide figure 1-5, `ref/video-frames/dc5800/keyboard/ku-0316-*`) | size MEASURED, layout SCALED |
| Keyboard USB plug | moulded black plug with trident, steel nose 12 x 4.5 | `ultra_ports.usb_plug`, drawn from another maker's USB keyboard plug | ESTIMATE for HP |
| Mouse HP optical, two buttons and wheel | 62.1 x 117 x 39.5 mm, hp mark, "Optical" | `dc5800/mouse.py`; the pictures are of the PS/2 version (EY703AA) | size MEASURED for PS/2; the USB version looking the same is ESTIMATE (no picture in `ref/`) |
| Mouse USB plug | as the keyboard's, thinner relief | no picture | ESTIMATE |
| USB sockets used | the two lower ones of the four at the front | `simatic_ports.USB`, `simatic/sources.md` | places as in the box model |
| Video lead | DVI-D, black, 7.2 mm thick | a choice: the box has one DVI-I socket, the monitor DVI-D and VGA | ESTIMATE |
| DVI plug, both ends | nose 23.8 x 6.7 with its two cut corners, insert with 24 pins and flat blade, hood 39 x 14.6, two knurled thumbscrews, ribbed relief | DVI pin layout (24+1); no picture of a plug used | pin layout MEASURED (standard), sizes and hood ESTIMATE |
| Thumbscrew spacing | 32.4 mm at the box, 32.8 at the monitor, as the two socket models have their jack posts | `simatic_ports.post`, `dc5800_lcd.sockets` | follows the models |
| Box's DVI-I socket | plug seated 2 mm proud of the case face, hood just clear of the jack posts | `simatic_ports.DVI` | place as in the box model |
| Monitor's DVI-D socket | underside of the head, turned with the monitor as `simatic/spec.json` stands it | `dc5800/lcd.py` (`sockets`) | SCALED there |
| Where the devices stand | keyboard before the monitor, mouse to its right, turned a few degrees | our choice; front margin to the table edge over 100 mm | ESTIMATE |
| Run of the leads | on the table, the video lead over the monitor's foot tray; no loose ends | our choice | ESTIMATE |
| Mains leads | left out (monitor, and the box's 24 V supply) | as in the other parts of this set | on purpose |

No reference photo shows this set together, so there are no `ref_` views.
