"""What works on the Sun Ultra 45 set: its lamps and two buttons (docs/lab/HQ-LIVE-PARTS.md). Sources: ultra45.sources.md,
"Lamps and parts that open".

Nothing opens: the DVD drive takes the disc through a slot, and the front has no door. The lamps of the keyboard and the mouse
are the Ultra 20's; the display's are in mon_x7203a. The second lamp of the front, for faults, is a plain lens here: Sun's manual
calls it not functional.
"""

from machines.ultra20_live import GREEN, LAMPS

AMBER = "#ffb21a"
TABLE = {
    k: v for k, v in LAMPS.items() if k not in ("lamp_power", "lamp_monitor", "lamp_source_0", "lamp_source_1")
} | {
    "lamp_power": {"on": GREEN},
    "lamp_link": {"on": GREEN},
    "lamp_net": {"on": AMBER},
    "lamp_link_1": {"on": GREEN},
    "lamp_net_1": {"on": AMBER},
    "button_power": {"press": (0, 0.8, 0)},
    "button_cd": {"press": (0, 0.8, 0)},
}
NETWORK = (
    ("net", "lanamber", 12.6),
    ("link", "langreen", 2.0),
    ("net_1", "lanamber", -2.0),
    ("link_1", "langreen", -12.6),
)
# the lamps in the double network socket, from the top: what, its unlit colour, height from the middle of the housing
