"""The IBM 3033 Processor, Model U16: seven frames in the shape of an H, 5.6 m wide.

Frames 04 (power), 03, 08 (cables) and 02 stand in the front row, 01 behind 08, 07 and 05 (channels) in the rear row. Sizes: IBM
GC22-7004-14. The status lamps of the complex are on the 3036 console; no source shows a lamp on these frames, so there is none here.
"""

from machines import cpu_ibm3033_art as pic
from machines import cpu_ibm3033_case as case
from machines import cpu_ibm3033_gate as gates
from machines import cpu_ibm3033_layout as lay
from machines import cpu_ibm3033_power as power
from machines import ibm7094_kit as kit
from machines.cpu_ibm3033_kit import K

art = pic.artwork
WHERE = {"04": "Frame 04, power supplies", "03": "Frame 03, logic", "08": "Frame 08, cables", "02": "Frame 02, logic"}


def about(name):
    f, x0, x1, side = lay.DOORS[name]
    left = side == "l"
    e = lay.GAP / 2
    word = {"left": "left ", "right": "right "}.get(name.split("_")[-1], "")
    return {
        "name": f"{WHERE[f]}: {word}front door",
        "at": (x0 + e if left else x1 - e, lay.FRONT, (lay.BOT + lay.TOP) / 2),
        "open": {"axis": (0, 0, 1), "deg": -92 if left else 92, "time": 1.3},
    }


def pieces(a, arts):
    """{group: {part: [objects]}} and the print material."""
    m = kit.flats(pic.FLAT)
    mat = m["print"] = kit.print_material(a, "cpu_ibm3033")
    shell = case.rest(m, arts, mat) | case.ends(m, arts, mat)
    for n in lay.FRAMES:
        shell[f"housing_{n}"] = case.housing(m, arts, mat, n)
        k = K(arts, mat)
        case.skeleton(k, n)
        shell[f"frame_{n}"] = [k.out(f"frame_{n}")]
    for n in lay.DOORS:
        plate = {"door_04_left": "l", "door_02_right": "r"}.get(n)
        shell[n] = [kit.mark(o, n) for o in case.door(m, arts, mat, n, plate)]
    inside = {}
    for f, covers in (("03", True), ("02", False)):
        k = K(arts, mat)
        gates.gate(k, f, covers)
        gates.backs(k, f)
        inside[f"gate_{f}"] = [k.out(f"gate_{f}")]
    for n, draw in (("inside_04", power.frame_04), ("inside_08", power.frame_08)):
        k = K(arts, mat)
        draw(k)
        inside[n] = [k.out(n)]
    out = {"shell": shell, "inside": inside}
    for parts in out.values():
        for n, obs in parts.items():
            kit.swatch(obs, arts, m)
            for o in obs:
                o["part"] = n
    return out, m


def build(a, arts):
    parts, m = pieces(a, arts)
    groups = {g: [o for obs in d.values() for o in obs] for g, d in parts.items()}
    return {
        "groups": groups, "controls": kit.gather(groups, about), "ground": m["blue"], "far": lambda: far(m), "far_size": 2048,
        "ao_size": {"shell": (2048, 2048), "inside": (2048, 2048)}, "under": 80,
    }  # fmt: skip


def far(m):
    kit.dull("cpu_ibm3033_print")
    return case.far(m, m["blue"])


def open_kit(a, arts):
    import openable
    from machines import cpu_ibm3033_open

    return cpu_ibm3033_open.kit(a, arts, openable.closed(build(a, arts), "shell", "inside"))
