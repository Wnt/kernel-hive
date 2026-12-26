"""What lights and opens on the Philips NMS 8250 set: the lamps, and the sprung dust flaps of the two cartridge slots with the shaft
and the connector behind them. docs/lab/HQ-LIVE-PARTS.md; sources and estimates: nms8250.sources.md, "Lamps and parts that open".
The diskette slot has no flap: a photo looks through it at the mechanism.
"""

import geo
from commodore_live import named

RED, AMBER, GREEN = "#ff3a26", "#ffa01e", "#5cf05a"
SLOTS = {1: 3.6, 2: 31.8}  # lower edge of each slot's frame
FACE, FLOOR = 180.6, 151.0  # x of the flap's inner side and of the end of the shaft
TOP = 24.2  # upper edge of a flap over the frame's lower edge


def shafts(m):
    """Dark shafts behind the flaps, each with its 50-way connector. Left out of the version that opens, which has the real holder."""
    out = []
    for z0 in SLOTS.values():
        a, b, y0, y1 = z0 + 3.4, z0 + 24.4, 98.2, 211.8
        ring = [(y0, a), (y1, a), (y1, b), (y0, b)]
        out.append(geo.loft("fill_well", [geo.yz(ring, x) for x in (179.6, FLOOR)], m["void"], False, True))
        z = z0 + 9.6
        body = geo.box("fill_wellplug", (11.5, 74, 8.8), (FLOOR + 5.75, 155, z), m["deckblack"], 0)
        geo.cut(body, [geo.box("t", (9, 68, 2.6), (FLOOR + 11.5, 155, z + 3.1), None, 0)], m["void"])
        out.append(body)
        for q in (0.9, 6.9):  # the tips of the two rows of contacts
            out += [geo.box("fill_wellpin", (0.3, 1.2, 0.9), (FLOOR + 11.6, 155 + (i - 12) * 2.54, z + q), m["gold"], 0) for i in range(25)]
        for y in (y0 + 7, y1 - 7):  # guides for the edges of a cartridge
            out.append(geo.box("fill_wellguide", (24, 2.0, 2.9), (FLOOR + 12.5, y, z0 + 3.4), m["deckblack"], 0))
    return out


def fills(m):
    """Dark stand-in for the inside, with room for the two shafts."""
    core = geo.box("fill_core", (330, 262, 54), (0, 170, 6), m["void"], 0)
    geo.cut(core, [geo.box("t", (40, 118, 60), (168.0, 155, 3.4), None, 0)], m["void"])
    return [core, *shafts(m)]


def middle(parts):
    co = [v.co for o in parts for v in o.data.vertices]
    return tuple((min(c[i] for c in co) + max(c[i] for c in co)) / 2 for i in range(3))


def controls(body, keys, monitor, at):
    """The placed parts of the set; `at` is where the computer stands."""

    def lamp(of, obs, name, on):
        p = named(obs, name)
        return {"of": of, "parts": p, "at": middle(p), "on": on}

    def push(name, depth, label):
        p = named(body, name)
        return {"of": "computer", "parts": p, "at": middle(p), "press": (0, depth, 0), "name": label}

    out = {
        "lamp_power": lamp("computer", body, "lamppower", GREEN),
        "lamp_fd0": lamp("computer", body, "lampdrive", AMBER),
        "lamp_caps": lamp("keyboard", keys, "lampcaps", RED),
        "lamp_monitor": lamp("monitor", monitor, "lamp", GREEN),
        "button_power": push("pushpower", 0.9, "Power button"),
        "button_fd0": push("eject", 1.2, "Eject button of the diskette drive"),
    }
    for n, z0 in SLOTS.items():
        out[f"flap_slot{n}"] = {
            "of": "computer",
            "parts": named(body, f"flap{n}", f"line{n}", f"d_slot{n}"),
            "at": (at[0] + FACE - 0.8, at[1] + 155, at[2] + z0 + TOP),
            "name": f"Flap of cartridge slot {n}",
            "open": {"axis": (0, 1, 0), "deg": 80, "time": 0.2},
        }
    return out
