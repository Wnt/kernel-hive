"""What lights and opens on the Xserve RAID: docs/lab/HQ-LIVE-PARTS.md; sources: xserve_raid.sources.md, "Lamps and parts that open"."""

from machines.apple_live import lamp, middle
from machines.xserve_raid_front import SLIDE

BLUE, GREEN, WHITE, YELLOW, RED = "#4a8dff", "#4fe35a", "#ffffff", "#ffc62e", "#ff4a30"
FAULTY = (
    "power",
    "cooling_normal",
    "temperature_normal",
    "controller_normal",
    "a_normal",
    "b_normal",
    "left_normal",
    "right_normal",
)


def colour(name):
    if name.startswith("lamp_host"):
        return BLUE
    if name in ("lamp_lock", "lamp_uid_0", "lamp_uid_1") or name.startswith("lamp_warning"):
        return YELLOW
    if name.startswith("lamp_failure"):
        return RED
    return WHITE if name == "lamp_power" else GREEN


def controls(lamps, modules):
    """`lamps`: {name: lens}; `modules`: [(parts, [activity lens, state lens])]."""
    out = {}
    for n, ob in lamps.items():
        out[n] = lamp("unit", [ob], colour(n))
        if n != "lamp_power" and n.endswith(FAULTY):
            out[n]["red"] = RED
    for i, (parts, (busy, ready)) in enumerate(modules):
        tray = f"tray_drive_{i}"
        out[f"lamp_ready_{i}"] = {**lamp("unit", [ready], GREEN), "red": RED, "amber": YELLOW, "rides": tray}
        out[f"lamp_drive_{i}"] = {**lamp("unit", [busy], BLUE), "rides": tray}
        plate = [o for o in parts if o.name.startswith("module_plate")]
        out[tray] = {
            "of": "unit",
            "parts": parts,
            "at": middle(plate),
            "name": f"Apple Drive Module {i + 1}",
            "open": {"move": (0, -SLIDE, 0), "time": 0.9},
        }
    return out
