"""What lights and opens on the TRS-80 Model III: the red lamp and the door of each of its two drives; the machine has no
other lamp. docs/lab/HQ-LIVE-PARTS.md; sources: sources.md, "Lamps and doors".

The drives are Tandon TM100-1, the make of the Kaypro II, whose front, door and well are used here. The door hangs from the
upper edge of the front: drawn out at its lower edge it swings up and runs back into the drive."""

from machines.kaypro import case as kaypro_case, live as kaypro_live
from machines.trs80m3 import case as tc

import geo

MIDDLES = (37.9, 176.0)  # height of the middle of a front along the face; drive 0 is the lower one
X, DEEP = 145.3, 4.7


def drives(m):
    """Both fronts, each a list of its own: [drive 0, drive 1]."""
    m = {**m, "cordgrey": m["stop"]}  # the stops in the slots are plain grey here
    return [
        [tc.onface(geo.move(p, (X, DEEP, u))) for p in kaypro_case.drive(m, f"ledfd{i}")] for i, u in enumerate(MIDDLES)
    ]


def named(obs, *names):
    return [o for o in obs if o.name.split(".")[0] in names]


def controls(fronts, desk):
    out = {}
    for i, obs in enumerate(fronts):
        lamp = named(obs, f"ledfd{i}")
        v = [p.co for p in lamp[0].data.vertices]
        out[f"lamp_fd{i}"] = {
            "of": "system",
            "parts": lamp,
            "at": tuple(sum(v, geo.Vector()) / len(v)),
            "on": kaypro_live.RED,
        }
    for i, obs in enumerate(fronts):
        u = MIDDLES[i] + kaypro_live.PIN
        a, b = (tc.facept(X, DEEP + d, u) for d in (0.0, kaypro_live.BACK))
        out[f"door_fd{i}"] = {"of": "system", "parts": named(obs, "door", "doorlug"), "at": desk(a), "name": f"Door of drive {i}",
                              "open": {"axis": (-1, 0, 0), "deg": 90, "move": tuple(q - p for p, q in zip(a, b, strict=True)), "time": 0.35}}  # fmt: skip
    return out
