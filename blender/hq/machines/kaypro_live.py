"""What lights and opens on the Kaypro II: three lamps on the front, the one in CAPS LOCK, and the doors of the two drives.
docs/lab/HQ-LIVE-PARTS.md; sources: kaypro.sources.md, "Lamps and doors".

The door of the Tandon TM100 lies flush over the upper part of the finger opening. Drawn out at its lower edge it swings up and
runs back into the drive, like a garage door, until only its lower edge shows under the top of the opening.
"""

import geo

LOW, TOP, PIN = -2.3, 37.2, 36.0  # lower and upper edge of the shut door and the line it turns about, over the middle of the front
BACK = 36.0  # how far the door runs into the drive
RED = "#ff2f1c"


def door(m):
    """Shut: level with the face above and with the rim of the slot below."""
    prof = [(0, TOP), (0, 13.4), (-1.1, 13.0), (-1.1, LOW + 0.4), (-0.7, LOW), (4.0, LOW), (4.0, TOP)]
    out = [geo.prism("door", prof, "x", -19.4, 19.4, m["panel"])]
    for s in (-1, 1):  # clips on its inner side, seen from below when it is open
        out.append(geo.box("doorlug", (8.0, 3.4, 4.2), (s * 13.0, 5.4, 3.0), m["sheet"], 0.4, 1))
    out.append(geo.box("doorlug", (18.0, 1.6, 1.8), (0, 4.6, 5.0), m["sheet"], 0.2, 1))
    return out


def throat(m, w):
    """Black behind the slots, and behind the door a well 48 mm deep with the clamp's crossbar and arms: they stand in for the
    works of kaypro_drive.py, which take their place in the open machine. Two pale stops stand in the slots beside the door."""
    sheet = geo.box("throat", (w - 6, 1.0, 72), (0, 14.2, -30), m["void"], 0)
    geo.cut(sheet, [geo.box("s", (41.0, 6, 33.0), (0, 14.2, 5.6), None, 0)], m["void"])
    well = geo.box("fill_well", (45.0, 48.0, 38.0), (0, 38.6, 3.6), m["black"], 0)
    geo.cut(well, [geo.box("s", (41.0, 48.0, 33.0), (0, 36.6, 5.6), None, 0)], m["black"])
    out = [sheet, well, geo.box("fill_bar", (40.0, 7.0, 7.0), (0, 32.0, 7.2), m["ramp"], 0.6, 1)]
    out += [geo.box("fill_arm", (6.0, 25.5, 7.0), (s * 14.0, 47.8, 7.4), m["ramp"], 0.4, 1) for s in (-1, 1)]
    out.append(geo.cylinder("fill_cone", 9.0, 7.4, 20.0, "z", m["strap"], (0, 51.0), 18, 1.5))
    out += [geo.box("stop", (3.4, 3.0, 4.0), (s * 24.4, 5.0, 4.0), m["cordgrey"], 0.3, 1) for s in (-1, 1)]
    return out


def core(m):
    """Stand-in for the insides, hollow where the wells of the drives reach into it."""
    ob = geo.box("fill_core", (438, 280, 186), (0, -154, 8), m["void"], 0)
    geo.cut(ob, [geo.box("s", (47.0, 60.0, 40.0), (143.5, -280.0, z + 2.6), None, 0) for z in (139.4, 53.4)], m["void"])
    return ob


def controls(body, keys, spot, face):
    """`spot` puts a point of the case on the desk, `face` is the depth of the drive fronts."""

    def lamp(of, obs, name):
        parts = [o for o in obs if o.name.split(".")[0] == name]
        v = [p.co for p in parts[0].data.vertices]
        return {"of": of, "parts": parts, "at": tuple(sum(v, geo.Vector()) / len(v)), "on": RED}

    a, b = spot(0, 0, 0), spot(0, BACK, 0)
    out = {
        "lamp_power": lamp("system", body, "ledpower"),
        "lamp_fd0": lamp("system", body, "ledfd0"),
        "lamp_fd1": lamp("system", body, "ledfd1"),
        "lamp_caps": lamp("keyboard", keys, "lamp"),
    }
    doors = [o for o in body if o.name.split(".")[0] in ("door", "doorlug")]
    half = len(doors) // 2  # drive A is made first
    for i, (z, letter) in enumerate(((139.4, "A"), (53.4, "B"))):
        out[f"door_fd{i}"] = {"of": "system", "parts": doors[i * half : (i + 1) * half], "at": spot(143.5, face, z + PIN), "name": f"Door of drive {letter}",
                              "open": {"axis": (-1, 0, 0), "deg": 90, "move": tuple(q - p for p, q in zip(a, b, strict=True)), "time": 0.35}}  # fmt: skip
    return out
