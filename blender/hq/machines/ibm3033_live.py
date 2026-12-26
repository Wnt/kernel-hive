"""What works on the IBM 3278 in front of the 3033: its three lights and the flap over the Problem Determination Guide
(docs/lab/HQ-LIVE-PARTS.md). Sources: ibm3033.sources.md, "Lamps and parts that open"."""

LIT = "#ff3a26"
LIGHTS = {"lens_1": "sweep_power", "lens_2": "tube_power", "lamp": "power"}  # lights 1, 2 and 3 of the manuals


def controls(system, flap, keys):
    """The kit's "controls"; `keys` is the keyboard's place on the desk."""
    out = {}
    for ob in system:
        name = LIGHTS.get(ob.name.split(".")[0])
        if name:
            co = [v.co for v in ob.data.vertices]
            middle = tuple((min(c[i] for c in co) + max(c[i] for c in co)) / 2 for i in range(3))
            out["lamp_" + name] = {"of": "terminal", "parts": [ob], "at": middle, "on": LIT}
    out["flap_guide"] = {
        "of": "keyboard", "parts": flap, "at": (0, keys[1] + 8.5, 12), "name": "Flap over the Problem Determination Guide",
        "open": {"axis": (1, 0, 0), "deg": 160, "move": (0, -3, 5), "time": 0.6},
    }  # fmt: skip
    return out
