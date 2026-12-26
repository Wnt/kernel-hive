"""What works on the SPARCstation Voyager set: its power lamp, the lock lamps of the Compact 1 keyboard, the diskette flap and the
eject buttons of the two card slots (docs/lab/HQ-LIVE-PARTS.md). Sources: voyager.sources.md, "Lamps and parts that open".

The diskette drive stands on its side behind the right cap, so its flap swings in about an upright line: the rear edge.
"""

import geo
import sun
from machines import voyager_layout as L
from machines.ss5_live import KEYS

GREEN = "#5fe03c"
TABLE = {
    "lamp_power": {"on": "#9be04f"},
    "lamp_caps": {"on": GREEN},
    "lamp_num": {"on": GREEN},
    "lamp_scroll": {"on": GREEN},
    "lamp_compose": {"on": GREEN},
    "flap_fd0": {"name": "Diskette flap", "open": {"axis": (0, 0, -1), "deg": 82, "time": 0.25}},
    "button_card_0": {"press": (-3, 0, 0)},
    "button_card_1": {"press": (-3, 0, 0)},
}
FACE = L.XC - 2.9  # front of the drive's bezel; it looks to +x
THICK = 1.4  # of the flap
HINGE = (FACE - THICK, 13.0, 103.4)  # inner rear edge: nothing of the flap then swings past the edge of the mouth
DRIVE = (140.0, FACE - 3, 1.4, 13.9, 52.0, 152.0)  # body: x, y, z


def box(name, x0, x1, y0, y1, z0, z1, mat=None):
    return geo.box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), mat, 0, 1)


def key_lamps(caps, keys, mat):
    """A round lens on the printed lamp mark of each lock key, lying along the hollow of its cap. `caps` still lies flat."""
    out = []
    for k in keys:
        text = next((i[4] for i in k.items if i[4] in KEYS), None)
        if text is None:
            continue
        _, x, y, size, _ = next(i for i in k.items if i[0] == "dot")
        px = k.x + sun.TOPCUT[0] / 2 + x + size / 2
        py = -(k.y + sun.TOPCUT[1] / 2 + y + size / 2) + 0.8
        hit, at, normal, _ = caps.ray_cast((px, py, 40), (0, 0, -1))
        if not hit:
            raise ValueError(f"no key under the lamp of {text!r}")
        lens = geo.cylinder(f"live_lamp_{KEYS[text]}", size / 2 + 0.1, -0.4, 0.16, "z", mat, (0, 0), 14)
        turn = geo.Vector((0, 0, 1)).rotation_difference(normal).to_matrix()
        for v in lens.data.vertices:
            v.co = turn @ v.co + at
        out.append(lens)
    return out


def flap(m):
    """The strip between the dark slits; its front edge is cut back at the top, where the slit is wider. That edge is dark: it
    lies deep in the slit, and once the flap is open it looks into the drive."""
    edge = [(5.5, 60.65), (13.0, 60.65), (13.0, 146.1), (6.6, 146.1), (6.6, 134.0), (5.5, 134.0)]
    ob = geo.prism("live_flap_fd0", edge, "x", FACE - THICK, FACE, m["cream"])
    ob.data.materials.append(m["black"])
    for p in ob.data.polygons:
        p.material_index = int(p.normal.y < -0.9)
    lip = box(
        "live_flap_fd0", FACE - THICK - 1, FACE - THICK, 4.7, 8.0, 60.1, 146.1, m["black"]
    )  # behind the front slit
    return [ob, lip]


def mouth(m, face):
    """Opening of the bezel `face`, with the slits that show round the shut flap."""
    x = (FACE - 4, FACE + 1)
    steps = [(4.6, 60.0), (13.6, 60.0), (13.6, 74.0), (13.03, 74.0), (13.03, 132.0), (13.6, 132.0), (13.6, 146.2), (4.9, 146.2), (4.9, 134.0),
             (4.6, 134.0)]  # fmt: skip
    geo.cut(face, [geo.prism("c", steps, "x", *x, None)], m["black"])


def drive(m):
    """The drive's body with a real slot for the diskette, 35 mm deep, and the two rails at each end of it."""
    x0, x1, *rest = DRIVE
    body = box("drive", x0, x1, *rest, m["cage"])
    geo.cut(body, [box("c", FACE - 38, x1 + 1, 4.4, 13.5, 60.0, 146.2)], m["black"])
    rails = []
    for a, b in ((60.0, 63.0), (143.2, 146.2)):
        rails += [box("rail", FACE - 38, FACE - 12, *y, a, b, m["dark"]) for y in ((4.4, 5.3), (9.0, 13.5))]
    return [body, *rails]


def room(m, sheet):
    """The mounting sheet makes way for the drive."""
    geo.cut(sheet, [box("c", DRIVE[0] - 1, 180, 0, 20, DRIVE[4] - 1, DRIVE[5] + 1)], m["steel"])
