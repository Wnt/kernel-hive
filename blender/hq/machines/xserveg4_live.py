"""What lights and opens on the Xserve G4: docs/lab/HQ-LIVE-PARTS.md; sources: xserveg4.sources.md, "Lamps and parts that open"."""

from machines.apple_live import lamp, middle
from machines.xserve_live import BLUE, GREEN, RED, WHITE, YELLOW, colour
from machines.xserveg4_front import SLIDE


def controls(lamps, modules, body, screen, keys, caps):
    """`lamps`: {name: lens}; `modules`: [(parts, [status lens, activity lens])]. All are placed already."""
    out = {n: lamp("system", [ob], GREEN if n == "lamp_net_2" else colour(n)) for n, ob in lamps.items()}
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
    out["lamp_monitor"] = lamp("monitor", [o for o in screen if o.name.startswith("display_powerlamp")], WHITE)
    out["lamp_caps"] = lamp("keyboard", [o for o in keys if o.name.startswith("kbd_lamp")], GREEN)
    eject = [o for o in caps if o.name.startswith("caps_eject")]
    out["button_eject"] = {
        "of": "caps",
        "parts": eject,
        "at": middle(eject),
        "press": (-0.4, -0.5, -2.0),
        "name": "Media Eject key",
    }
    return out
