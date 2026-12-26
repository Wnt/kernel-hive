"""What works on the SIMATIC box PC: its four status lamps, the lamps of its two network sockets, and the plate over the
CompactFlash slot at the rear, which turns by hand. Meanings and colours: Siemens' operating instructions, pages 23, 70, 118 and
119; see simatic.sources.md, "Lamps and parts that open"."""

from machines.h500_live import controls, tag

GREEN, YELLOW, AMBER, RED = "#4be03c", "#ffd21a", "#ff9a1a", "#ff3b22"
STATUS = ("lamp_wd", "lamp_power", "lamp_run_stop", "lamp_sf")  # in the order of simatic_case.LEDS
LAMPS = {
    "lamp_power": GREEN,
    "lamp_wd": {"on": GREEN, "red": RED},
    "lamp_sf": RED,
    "lamp_run_stop": {"on": GREEN, "amber": YELLOW},
    **{f"lamp_lan_speed_{i}": {"on": GREEN, "amber": AMBER} for i in range(2)},
    **{f"lamp_lan_active_{i}": YELLOW for i in range(2)},
}
PARTS = {"door_card": {"name": "Memory card door", "open": {"axis": (0, 1, 0), "deg": 180, "time": 0.9}}}

__all__ = ["LAMPS", "PARTS", "STATUS", "controls", "tag"]
