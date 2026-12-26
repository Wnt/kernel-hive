"""What works on the CDC 6600 (docs/lab/HQ-LIVE-PARTS.md): the nine lamps of the gauge panel, and the wide door of the rear right wing
that looks toward the front right, with the wiring side of a chassis behind it. Sources: cdc6600.sources.md, "Lamps and parts that open"."""

from machines import cdc6600_bay as bay
from machines import cdc6600_layout as lay

try:
    import bpy
except ImportError:
    bpy = None

RED, YELLOW = "#ff2a22", "#ffd95a"
SPLIT, DEEP = 600.0, 190.0  # the opened bay begins here along the wing, and ends here in depth
SWING = 80


def bay_behind(m, arts):
    """The dark filling of a wing with one bay left out of it, and the chassis that stands there."""
    f = lay.Face(*lay.LIVE)
    void, end, zs = m["cd_void"], lay.BAY, (80, 2000)
    out = [
        f.box("fill_wing", (40, SPLIT), (68, lay.WING - 68), zs, void),
        f.box("fill_wing", (SPLIT, end), (DEEP, lay.WING - 68), zs, void),
    ]
    # end wall at the core, ceiling and floor of the bay
    out += [
        f.box("fill_side", (end - 2, end), (66, DEEP), zs, void),
        f.box("fill_top", (SPLIT, end), (66, DEEP), (1996, 2000), void),
        f.box("fill_floor", (SPLIT, end), (66, DEEP), (80, 84), void),
    ]
    for ob in bay.chassis(f, m, arts):
        if ob.name.split(".")[0] in (
            "dot",
            "toggle",
            "rod",
        ):  # the smallest parts are left to the bay that always stands open
            bpy.data.objects.remove(ob)
        else:
            out.append(ob)
    return f.set(out)


def controls(fixed, panels):
    """The kit's "controls"; the lenses are found by their names."""
    out = {}
    for ob in fixed:
        kind, _, which = ob.name.split(".")[0].partition("_")
        if kind != "lens":
            continue
        co = [ob.matrix_world @ v.co for v in ob.data.vertices]
        middle = tuple((min(c[i] for c in co) + max(c[i] for c in co)) / 2 for i in range(3))
        red = which != "compressor"
        out["lamp_" + ("temp_" + which if red else "compressor_power")] = {
            "of": "frame",
            "parts": [ob],
            "at": middle,
            "on": RED if red else YELLOW,
        }
    d = panels[f"panel_wide_{lay.LIVE[0] + 1}{lay.LIVE[1]}"]
    k = lay.Face(*lay.LIVE).k
    out["door_wide"] = {
        "of": "frame",
        "parts": d["parts"],
        "at": d["pivot"],
        "name": "Door of a chassis bay",
        "open": {"axis": (0, 0, 1), "deg": k * SWING, "time": 1.4},
    }
    return out
