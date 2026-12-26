"""What lights and opens on the SAM Coupé: the lamp, the sprung flap and the eject button of each disk drive, and the shaft behind the
flap. docs/lab/HQ-LIVE-PARTS.md; sources: sam.sources.md. Frame of `sam_case.drive`.
"""

import geo

PIN = (4.4, 20.4)  # y, z of the flap's hinge, along its upper edge
GREEN = "#4dff6a"


def cut(ob, *boxes):
    for x0, x1, y0, y1, z0, z1 in boxes:  # one by one, as they overlap
        tool = geo.box("t", (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), None, 0)
        geo.cut(ob, [tool], ob.data.materials[0])


def shaft(m):
    """Black room for the disk, 37 mm deep: floor with the hub, two rails, the arm that opens the disk's shutter. Left out of the
    version that opens, which has the real drive."""
    back = geo.box("fill_mech", (106, 38, 20.6), (61.5, 21.55, 3.4), m["void"], 0)
    cut(back, (13.5, 113, 0, 39.0, 9.6, 21.8), (84.9, 101.4, 0, 8.6, 3.0, 11.0))
    out = [back, geo.box("fill_floor", (88, 28, 0.6), (62, 26, 11.4), m["nickel"], 0)]
    out += [geo.box("fill_rail", (3.4, 30, 7.0), (62 + s * 46.6, 25, 11.4), m["socket"], 0.3, 1) for s in (-1, 1)]
    out.append(geo.cylinder("fill_hub", 11.0, 12.0, 13.4, "z", m["screw"], (62, 34.0), 24, 0.4))
    out.append(geo.box("fill_arm", (20, 3.0, 1.4), (88, 27, 17.4), m["screw"], 0.3, 1))
    return out


def controls(left, right, places):
    """Drive 1 is the left one. `places`: the desk places of the two fronts' own origins."""
    out = {}
    for n, (parts, (x, y, z), word) in enumerate(zip((left, right), places, ("left", "right"), strict=True)):

        def pick(name, parts=parts):
            return [o for o in parts if o.name.split(".")[0] == name]

        out[f"lamp_fd{n}"] = {"of": "system", "parts": pick("lamp"), "at": (x + 28.6, y, z + 7.1), "on": GREEN}
        out[f"flap_fd{n}"] = {
            "of": "system",
            "parts": pick("door"),
            "at": (x + 63.6, y + PIN[0], z + PIN[1]),
            "name": f"Flap of the {word} disk drive",
            "open": {"axis": (1, 0, 0), "deg": 82, "time": 0.2},
        }
        out[f"button_fd{n}"] = {
            "of": "system",
            "parts": pick("eject"),
            "at": (x + 93.1, y + 0.4, z + 7.8),
            "name": f"Eject button of the {word} disk drive",
            "press": (0, 1.6, 0),
        }
    return out
