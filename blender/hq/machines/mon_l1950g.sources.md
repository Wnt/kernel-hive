# HP L1950g monitor on its own, for the simatic

The model is the monitor of the HP Compaq dc5800: `mon_l1950g.py` imports `dc5800_lcd.py`. Every detail, with its source, is in `dc5800.sources.md` (rows "Monitor").
It is a stand-in of the period (2008, the SIMATIC's manual is from 2010), not a documented monitor of the SIMATIC box.

| Item | Modelled | Source | Status |
|---|---|---|---|
| Whole monitor | 414 mm wide, 440 mm high as set | `dc5800.sources.md` | as there |
| Border of the panel | the empty side faces of the shared mesh are removed: they streaked the black bars | - | repair, no change of shape |
| Video and mains cords | left out | - | - |

`lamp_monitor` is the lamp of the dc5800's monitor: place, colours and source are in `dc5800.sources.md`.
