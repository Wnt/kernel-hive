"""What works on the DPS 8/70M cabinets: the eight lamps of each operator's panel, the seventeen of each regulator control panel, and the two front doors of each cabinet
(docs/lab/HQ-LIVE-PARTS.md). Sources: dps8_racks.sources.md, "Lamps and parts that open".

The operator's panels hang on the right-hand front doors, and their lamps ride with them. The right door laps behind the left
one, which carries the unit's configuration panel and opens first. What shows behind them is the closed model's own (dps8_racks_inside.py)."""

import geo
import pipeline as pl
from commodore import swatch

RED, GREEN = "#ff3a30", "#2df5a0"
STRIP = ("overtemp", "trouble", "ready", "normal", "test", "ac_power", "power_off", "power")  # from the left
# the regulator control panel in the power column: (name, x on its print, green); the upper row, then the lower one
CONFIDENCE = [(f"confidence_{a}", 104 + 18 * i, True) for i, a in enumerate(("a1", "a2", "a0", "a3", "a4"))]
ALARMS = [("ac_on_power", 28, False), ("low_air", 66, False), ("ot_shutdown", 106, False), ("ot_reg", 131, False), ("ot_logic", 148, False), ("ot_24v", 162, False),
          ("ot_a0", 175, False), ("ot_a1", 189, False), ("ot_a2", 203, False), ("ot_a3", 217, False), ("ot_a4", 231, False), ("cont_reg", 251, True)]  # fmt: skip
NAMES = {"iom": "I/O multiplexer", "mmu": "Memory unit", "cpu": "CPU"}
RIGHT = {"iom": 90, "mmu": 90, "cpu": 100}  # degrees; at 115 the last one would cut into the end panel
PAINTS = {
    "dr_door": "dr_leafdoor",
    "dr_louvre": "dr_leafdoor",
    "dr_metal": "dr_steel",
}  # material: patch on the printed sheet


def one_sheet(door, a, flat, letters=True):
    """The door's paints and prints in one material, but for the black behind its louvres, which only shows from outside.
    `letters` False leaves the lettering as it is, out of the shade: large letters would cast a dark rim on a bright panel."""
    import bpy

    leaf = bpy.data.materials.get("dr_leaf") or pl.material(
        "dr_leaf", "#ffffff", 0.42, tex=f"{a}/dps8_racks_print.png", normal=0.4, grain=a
    )
    swatch(door, {m: flat[p] for m, p in PAINTS.items()}, leaf)
    for ob in door:
        for i, m in enumerate(ob.data.materials):
            if m.name == "dr_print" or (letters and m.name == "dr_lettering"):
                ob.data.materials[i] = leaf


def power_lamps(m):
    """The seventeen small lamps of the regulator control panel, on the places drawn in dps8_racks_art.power."""
    x0, x1, z0, z1 = -432, -161, 776.5, 945.5  # that print on the power column, as in dps8_racks_inside.fronts
    out = []
    for row, down in ((CONFIDENCE, 18), (ALARMS, 172 * 0.31)):
        for name, x, green in row:
            at = (x0 + (x1 - x0) * x / 280, z1 - (z1 - z0) * down / 172)
            out.append(geo.cylinder("pl_" + name, 1.8, 90.4, 91.8, "y", m["dim" if green else "dimred"], at, 8))
    return out


def controls(groups, panels):
    """The kit's "controls" from the doors in `panels`."""
    out = {}
    for unit, name in NAMES.items():
        lamps = [o for o in panels[f"panel_{unit}_front_right"]["parts"] if o.name.split(".")[0] == "lamp"]
        for i, (what, ob) in enumerate(zip(STRIP, lamps, strict=True)):
            co = [v.co for v in ob.data.vertices]
            middle = tuple((min(c[j] for c in co) + max(c[j] for c in co)) / 2 for j in range(3))
            out[f"lamp_{unit}_{what}"] = {
                "of": unit,
                "parts": [ob],
                "at": middle,
                "on": RED if i < 2 else GREEN,
                "rides": f"door_{unit}_right",
            }
        for what, _, green in CONFIDENCE + ALARMS:
            ob = next(o for o in groups[unit] if o.name.split(".")[0] == "pl_" + what)
            co = [v.co for v in ob.data.vertices]
            middle = tuple((min(c[j] for c in co) + max(c[j] for c in co)) / 2 for j in range(3))
            out[f"lamp_{unit}_{what}"] = {"of": unit, "parts": [ob], "at": middle, "on": GREEN if green else RED}
        for side, door in (("left", f"door_{unit}"), ("right", f"door_{unit}_right")):
            d = panels[f"panel_{unit}_front_{side}"]
            out[door] = {
                "of": unit,
                "parts": [o for o in d["parts"] if o not in lamps],
                "at": d["pivot"],
                "name": f"{name}, {side} door",
                "open": {"axis": d["axis"], "deg": d["deg"] if side == "left" else RIGHT[unit], "time": 1.4},
            }
        out[f"door_{unit}_right"]["behind"] = f"door_{unit}"
    return out
