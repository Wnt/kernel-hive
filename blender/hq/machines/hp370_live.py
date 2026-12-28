"""What works on the HP 9000 Model 370 set: the lamps of computer, drive and monitor, the LINE keys, the monitor's switch, the mouse
buttons (docs/lab/HQ-LIVE-PARTS.md). Sources: hp370.sources.md, "Lamps and parts that open"."""

GREEN = "#3fe81e"
TABLE = {
    "lamp_power": {"on": GREEN},
    "lamp_hd": {"on": GREEN},
    "lamp_monitor": {"on": "#5fe03c"},
    "button_line": {"press": (0, 5.0, 0)},
    "button_disc": {"press": (0, 5.0, 0)},
    "button_monitor": {"press": (0, 1.2, 0)},
    "button_mouse_left": {"press": (0, 0, -0.7)},
    "button_mouse_right": {"press": (0, 0, -0.7)},
}
