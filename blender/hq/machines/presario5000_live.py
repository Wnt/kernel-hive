"""What works on the Compaq Presario 5000 set: its lamps, the trays of both CD drives, the diskette flap, the door in front
of the USB sockets and the lid of the CD store (docs/lab/HQ-LIVE-PARTS.md). Sources: presario5000.sources.md, "Lamps and
parts that open".

The drawing code marks the objects of a control with `tag`; `controls` gathers them when everything stands in its place.
What only shows when a part is open is named fill_<what>: near.glb keeps it, while the case and the opened machine, which
have drives of their own, leave it out.
"""

import math

import geo

from machines.dim8100_live import tag, tray

GREEN = "#8cef0c"  # the MV540's lamp, lit in a photo
AMBER = "#ffa31a"

LAMPS = {
    "lamp_power": {"on": GREEN},
    "lamp_hd": {"on": GREEN},
    "lamp_cd": {"on": GREEN},
    "lamp_cd2": {"on": GREEN},
    "lamp_fd0": {"on": GREEN},
    "lamp_monitor": {"on": GREEN},
    "lamp_mail": {"on": GREEN},
    "lamp_standby": {"on": AMBER},
    "lamp_num": {"on": GREEN},
    "lamp_caps": {"on": GREEN},
    "lamp_scroll": {"on": GREEN},
}
OUT = {"move": (0, -122, 0), "time": 1.6}
PARTS = {
    "tray_cd": {"name": "DVD tray", "open": OUT},
    "tray_cd2": {"name": "CD-RW tray", "open": OUT},
    "flap_fd0": {"name": "Diskette flap", "open": {"axis": (1, 0, 0), "deg": 84, "time": 0.25}},
    "door_usb": {"name": "USB door", "open": {"axis": (0, 0, 1), "deg": 88, "time": 0.5}},
    "lid_store": {"name": "CD storage door", "open": {"axis": (1, 0, 0), "deg": 93, "time": 0.7}},
    "button_cd": {"press": (0, 1.0, 0), "works": "tray_cd"},
    "button_cd2": {"press": (0, 1.0, 0), "works": "tray_cd2"},
    "button_fd0": {"press": (0, 1.4, 0)},
}
STORE_HINGE = (0.0, -379.5, 9.0)  # in the case's own frame


def controls(groups, hinges, about=None, turn=None):
    """The kit's "controls" from the tagged objects of {group: objects}; `hinges` {name: point}, the others get the middle
    of their own objects. `about` is the table of another machine that uses this function;
    `turn` the matrix by which the system unit leans."""
    found = {}
    for group, obs in groups.items():
        for ob in obs:
            if name := ob.pop("control", None):
                found.setdefault(name, (group, []))[1].append(ob)
    out = {}
    for name, what in (about or LAMPS | PARTS).items():
        group, obs = found[name]
        co = [v.co for o in obs for v in o.data.vertices]
        middle = tuple((min(c[i] for c in co) + max(c[i] for c in co)) / 2 for i in range(3))
        if turn and group == "system":
            what = what | {k: tuple(turn @ geo.Vector(what[k])) for k in ("press",) if k in what}
            if "open" in what:
                what["open"] = {
                    k: tuple(turn @ geo.Vector(v)) if k in ("move", "axis") else v for k, v in what["open"].items()
                }
        out[name] = {"of": group, "parts": obs, "at": hinges.get(name, middle), **what}
    return out


def drive_tray(m, y, z, back):
    """dim8100_live.tray for a drive whose thin front ends at `back`: what moves, what stays. `y` is the back of the door."""
    moving, still = tray(m, y, z)
    for ob in still:
        if not ob.name.startswith("fill_ledge"):
            geo.move(ob, (0, back - y - 9.6, 0))
    return moving, still


def usb(m, x, y, z):
    """What stands behind the USB door: two pressed strips and the pale module with a 1394 socket over two USB sockets, in a
    dark box. x, y, z: lower right corner of the door's back."""
    out = []
    box = geo.box("fill_usbbox", (45.0, 40, 52.4), (x - 21.7, y + 20.2, z - 1), m["void"], 0)
    geo.cut(box, [geo.box("s", (43.8, 40, 51.0), (x - 21.7, y + 18.8, z - 0.3), None, 0)], m["void"])
    out.append(box)
    for dz in (0.6, 25.8):  # rounded strips of the chassis
        strip = [
            (x - 42.6 + 5.2 * (1 - math.cos(math.pi * i / 6)), y + 9 - 5 * math.sin(math.pi * i / 6)) for i in range(7)
        ]
        out.append(geo.prism("fill_strip", strip, "z", z + dz, z + dz + 24.4, m["bright"]))
    cx, w = x - 17.4, 26.0
    plate = geo.box("fill_usb", (w, 26, 43.6), (cx, y + 17.5, z + 3.0), m["cream"], 0.6, 1)
    mid = cx - 0.2
    geo.cut(
        plate, [geo.prism("s", geo.rrect(18.2, 33.6, 1.6, 2, mid, z + 25.0), "y", y + 2, y + 5.3, None)], m["cream"]
    )
    sockets = [(mid - 4.2, z + 16.8, 5.2, 13.2), (mid + 4.2, z + 16.8, 5.2, 13.2), (mid + 1.0, z + 35.6, 11.4, 6.4)]
    geo.cut(plate, [geo.box("s", (a, 14, b), (u, y + 11.4, v - b / 2), None, 0) for u, v, a, b in sockets], m["void"])
    out.append(plate)
    for u, v, a, b in sockets:
        ring = [geo.rrect(a - 2 * d, b - 2 * d, 0.3, 1, u, v) for d in (0.0, 0.5)]
        out.append(
            geo.loft(
                "fill_shell",
                [geo.xz(ring[0], y + 5.2), geo.xz(ring[1], y + 5.1), geo.xz(ring[1], y + 14)],
                m["nickel"],
                False,
                False,
            )
        )
    for s in (-1, 1):
        out.append(geo.box("fill_tongue", (1.7, 8, 10.6), (mid + s * 4.2 + 0.9, y + 11, z + 11.5), m["usbw"], 0))
    return out


def store(m, low, surface):
    """The tub behind the lid, in the outline `low` of the lid's opening: round bed for a disc, two finger hollows, speaker
    grille and the slotted bar of the hinge."""
    cx, cz, floor = 0.0, 78.0, -352.0
    low = [
        p for i, p in enumerate(low) if i % 5 == 0 or p[0] in (max(q[0] for q in low), min(q[0] for q in low))
    ]  # coarser: the frame covers the rim

    def rim(k, y=None, dy=0.0):
        out = []
        for x, z in low:
            u, v = cx + (x - cx) * k, cz + (z - cz) * k
            out.append(geo.Vector((u, surface(x, z) + dy if y is None else y, v)))
        return out

    wall = geo.loft(
        "store",
        [rim(0.905, floor + 1.5), rim(1.015, dy=3.6), rim(0.985, dy=3.6), rim(0.89, floor + 1)],
        m["cream"],
        closed=True,
    )
    tub = geo.box("store", (168.0, 4.0, 164.0), (0, floor + 2, 8.0), m["cream"], 0)
    geo.cut(tub, [geo.cylinder("s", 63.0, floor - 3, floor + 2.0, "y", None, (0, 76.0), 36)], m["cream"])
    geo.cut(
        tub,
        [geo.cylinder("s", 15.0, floor - 3, floor + 2.8, "y", None, (s * 59.0, 125.0), 14) for s in (-1, 1)],
        m["cream"],
    )
    y = floor + 2.0
    out = [wall, tub]

    def ring(r, d):
        return [
            geo.Vector((r * math.cos(2 * math.pi * i / 18), y + d, 76.0 + r * math.sin(2 * math.pi * i / 18)))
            for i in range(18)
        ]

    out.append(
        geo.loft(
            "store_grille",
            [ring(15.0, 0.1), ring(14.8, -0.8), ring(12.2, -0.8), ring(12.0, -0.05)],
            m["cream"],
            False,
            False,
        )
    )
    out.append(geo.face("store_dark", ring(12.4, -0.06), (0, -1, 0), m["void"]))
    for turn in (0, 90):
        out.append(
            geo.box(
                "store_bar",
                (*((24.6, 0.7) if turn else (1.8, 0.7)), 1.8 if turn else 24.6),
                (0, y - 0.4, 76.0 - (0.9 if turn else 12.3)),
                m["cream"],
                0,
            )
        )
    for a in (45, 135, 225, 315):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        out.append(geo.box("store_bar", (4.2, 0.6, 4.2), (7.4 * c, y - 0.35, 73.9 + 7.4 * s), m["cream"], 0))
    out.append(geo.box("store_hinge", (90.0, 3.4, 11.0), (0, floor - 1.4, 17.4), m["smoke"], 0.4, 1))
    for i in range(8):
        dot = [
            (-38.5 + 11 * i + 2.4 * math.cos(math.pi * a / 4), 22.6 + 2.4 * math.sin(math.pi * a / 4)) for a in range(8)
        ]
        out.append(geo.face("store_hole", geo.xz(dot, floor - 3.2), (0, -1, 0), m["void"]))
    return out


def spindle(m, back):
    """The clear holder for five discs on the back of the lid: two plates and a hub. `back` is the lid's back at its middle."""
    out = []
    for d, r in ((11.0, 45.0), (20.0, 45.0)):
        out.append(geo.cylinder("fill_plate", r, back + d, back + d + 1.6, "y", m["qblue"], (0, 78.0), 24))
    out.append(geo.cylinder("fill_hub", 13.0, back - 1, back + 20.5, "y", m["qblue"], (0, 78.0), 10))
    out.append(geo.cylinder("fill_hub", 7.2, back + 21, back + 25.0, "y", m["usbw"], (0, 78.0), 16))
    for s in (-1, 1):  # its two arms down to the hinge
        out.append(geo.box("fill_arm", (7.0, 5.0, 24.0), (s * 13.0, back + 18.0, 13.5), m["qblue"], 0))
    return out


__all__ = ["LAMPS", "PARTS", "STORE_HINGE", "controls", "drive_tray", "spindle", "store", "tag", "usb"]
