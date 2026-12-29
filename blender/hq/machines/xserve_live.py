"""What lights and opens on the Xserve: docs/lab/HQ-LIVE-PARTS.md; sources: xserve.sources.md, "Lamps and parts that open"."""

from machines.apple_live import lamp, middle
from machines.xserve_front import SLIDE

BLUE, GREEN, WHITE, YELLOW, RED = "#4a8dff", "#4fe35a", "#ffffff", "#ffc62e", "#ff4a30"


def colour(name):
    if name.startswith(("lamp_cpu", "lamp_hd", "lamp_net")):
        return BLUE
    if name.startswith(("lamp_link", "lamp_ready", "lamp_supply", "lamp_caps", "lamp_fc")):
        return GREEN
    return YELLOW if name.startswith(("lamp_uid", "lamp_lock")) else WHITE


def controls(lamps, modules, tag, led, caps):
    """`lamps`: {name: lens}; `modules`: [(parts, [status lens, activity lens])]. All are placed already."""
    out = {n: lamp("system", [ob], colour(n)) for n, ob in lamps.items()}
    for n in ("lamp_supply", "lamp_supply_1"):
        if n in out:
            out[n]["red"] = RED
    for i, (parts, (ready, busy)) in enumerate(modules):
        out[f"lamp_ready_{i}"] = {**lamp("system", [ready], GREEN), "red": RED, "amber": YELLOW, "rides": f"tray_hd{i}"}
        out[f"lamp_hd_{i}"] = {**lamp("system", [busy], BLUE), "rides": f"tray_hd{i}"}
        plate = [o for o in parts if o.name.startswith("module_plate")]
        out[f"tray_hd{i}"] = {
            "of": "system",
            "parts": parts,
            "at": middle(plate),
            "name": f"Apple Drive Module {i + 1}",
            "open": {"move": (0, -SLIDE, 0), "time": 0.9},
        }
    out["tray_tag"] = {
        "of": "system",
        "parts": tag,
        "at": middle(tag[1:2]),
        "name": "System information tab",
        "open": {"move": (0, 52, 0), "time": 0.7},
    }
    out["lamp_monitor"] = lamp("monitor", led, WHITE)
    out["lamp_caps"] = lamp("keyboard", [caps], GREEN)
    return out
