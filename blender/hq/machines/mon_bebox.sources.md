# Gateway 2000 Vivitron 1572 display on its own, for the bebox

The model is the display of the Gateway 2000 P5-133: `mon_bebox.py` imports `gateway_monitor.py` and changes nothing but its place. Every detail, with its source, is in `gateway.sources.md` (section "Display").
It is a stand-in of the period, not a documented BeBox monitor: the one in the BeBox photo could not be identified (`bebox.sources.md`). Its badges are left as they are.
Chosen over the Compaq 151FS because its name is printed in grey on the case colour, while Compaq's is red on a white plate.

| Item | Modelled | Source | Status |
|---|---|---|---|
| Whole display | 368 x 373 x 384.5 mm | `gateway.sources.md` | as there: outer size MEASURED on the Sony twin, rear of the foot ESTIMATE |
| Captive video cable | with the bebox model, `bebox_desk.py`; only its short boot is here | - | - |
| Mains cord | left out | - | - |
| `lamp_monitor`, `lamp_saving`, `flap_monitor` | the two lamps and the control door, from `gateway_live.py` | `gateway.sources.md`, "Lamps and parts that open" | as there |
