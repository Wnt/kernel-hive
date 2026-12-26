"""The eight lamps on the control panel of the CRAY X-MP (docs/lab/HQ-LIVE-PARTS.md). Sources: crayxmp.sources.md, "Lamps".

Two lamps marked LPN stand over the switch of every processor: its logical processor number, 0 to 3, in two bits."""

CPUS = (2, 0, 3, 1)  # upper pair of pairs, then the lower one, as printed
RED = "#ff2420"


def controls(parts):
    """The kit's "controls"; a lens and the bright spot in its tip are one lamp."""
    by = {o.name.split(".")[0]: o for o in parts}
    out = {}
    for i in range(2 * len(CPUS)):
        obs = [by[f"lens_{i}"], by[f"glow_{i}"]]
        co = [o.matrix_world @ v.co for o in obs for v in o.data.vertices]
        middle = tuple((min(c[k] for c in co) + max(c[k] for c in co)) / 2 for k in range(3))
        out[f"lamp_lpn_{CPUS[i // 2]}_{'low' if i % 2 else 'high'}"] = {
            "of": "tower",
            "parts": obs,
            "at": middle,
            "on": RED,
        }
    return out
