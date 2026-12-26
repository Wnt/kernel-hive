"""I/O panel at the foot of the rear, every socket, screw and word at its place in the photo of a real 3600 (commons-3600-ports.jpg).

Left out: the owner's label, the serial number, a strip of tape, and the Connection Machine plate "H BUS", which has a plain plate in its stead."""

import math

import geo
import ports

from machines import symbolics3600_art as prints
from machines import symbolics3600_layout as lay
from machines.dim8100_live import tag
from machines.es40_rear import holed
from machines.symbolics3600_shape import panhead, slab

Y = lay.Y1 + 14.0  # face of the panel, between the side covers
X, Z = lay.rx, lay.rz
D37 = (55.4, 8.3, 63.5)
SCREWS = [(440, 176), (941, 176), (1441, 176), (1945, 173), (155, 1076), (155, 1318), (2197, 1071), (2196, 1315), (308, 966), (558, 966), (806, 967), (1053, 966), (1301, 966), (1548, 966), (1795, 966), (2044, 966),
          (314, 1420), (560, 1420), (806, 1420), (1053, 1420), (1300, 1420), (1546, 1420), (1791, 1420), (2040, 1420), (455, 1521), (948, 1521), (1440, 1521), (1932, 1521),
          (282, 285), (564, 286), (142, 425), (709, 426), (148, 704), (709, 704), (291, 842), (571, 842), (921, 286), (1202, 287), (784, 425), (1343, 425), (785, 702), (1342, 702), (921, 842), (1201, 842)]  # fmt: skip
SMALL = [
    (1822, 633),
    (2007, 633),
    (1783, 671),
    (2046, 672),
    (1780, 855),
    (2044, 855),
    (1816, 893),
    (2004, 893),
    (790, 1075),
    (882, 1076),
    (793, 1326),
    (884, 1326),
]


def text(m, arts, word):
    u, v, cap = prints.REAR[word]
    rect, aspect = arts["r_" + word]
    h = cap / 0.72 * 0.72 * (1.0 if word not in ("60 Hz",) else 1.02)
    return geo.decal("d_text", h * aspect, h, (X(u), Y + 0.12, Z(v)), (-1, 0, 0), (0, 0, 1), m["decal"], rect)


def cover(m, u0, u1, v0, v1):
    """Plate let into one of the panel's three openings, with its hairline joint."""
    a, b, c, d = X(u1), X(u0), Z(v1), Z(v0)
    joint = ports.plate(
        "joint", geo.rrect(b - a + 0.9, d - c + 0.9, 3.6, 4), (a + b) / 2, (c + d) / 2, Y + 0.06, m["black"]
    )
    face = geo.prism(
        "cover", geo.rrect(b - a, d - c, 3.2, 4, (a + b) / 2, (c + d) / 2), "y", Y - 1, Y + 0.3, m["paint"]
    )
    return [joint, face]


def round_socket(m, arts, u, v, art, r, bore, ln, mat="steel", n=24):
    x, z = X(u), Z(v)
    st = [(r + 1.2, 0.0), (r + 1.2, 1.2), (r, 1.6), (r, ln), (bore + 0.6, ln + 0.5), (bore, ln), (bore, ln - 3.5)]
    out = [ports.turned("socket", [(ports.circle(q, n), Y + k) for q, k in st], m[mat], x, z)]
    out.append(
        ports.plate(
            "socket_face", ports.circle(bore, n), x, z, Y + ln - 3.4, m["print"], arts[art][0], (2 * bore + 0.6,) * 2
        )
    )
    return out


def inlet(m):
    """Flanged 30 A locking inlet: nylon ring, three screws, deep well with its three curved blades."""
    x, z = X(401), Z(1183)
    st = [(35.0, 0.0), (35.0, 5.0), (33.6, 6.6), (24.5, 6.6), (23.2, 5.4), (22.4, -18.0)]
    out = [
        ports.turned("inlet", [(ports.circle(r, 36), Y + k) for r, k in st], m["nylon"], x, z),
        ports.plate("inlet_floor", ports.circle(22.6, 36), x, z, Y - 17.8, m["nylon"]),
    ]
    for deg in (35, 150, 270):  # angle from the viewer's right, seen from the rear
        ring = []
        for q in (15.2, 17.0):
            row = [
                (x - q * math.cos(math.radians(deg + d)), z + q * math.sin(math.radians(deg + d)))
                for d in (-19, -9, 0, 9, 19)
            ]
            ring += row if q < 16 else row[::-1]
        out.append(geo.prism("blade", ring, "y", Y - 18, Y - 2, m["brass"]))
    return out + panhead(m, [(X(401), Z(1032)), (X(267), Z(1263)), (X(537), Z(1262))], Y + 6.6, 4.4, 2.4, 1, 12)


def breaker(m, arts):
    """Two-pole breaker, its joined levers down at OFF."""
    a, b, c, d = X(933), X(744), Z(1273), Z(1094)
    out = [slab("breaker", a, b, Y - 2, Y + 2.0, c, d, m["black"], 0.8, 1)]
    for u in (791, 881):
        x = X(u)
        out.append(slab("breaker_well", x - 5.2, x + 5.2, Y + 1.9, Y + 2.15, Z(1252), Z(1110), m["void"], 0.0))
        prof = [
            (Y + 1, Z(1196)),
            (Y + 5, Z(1200)),
            (Y + 13, Z(1236)),
            (Y + 13, Z(1258)),
            (Y + 9, Z(1260)),
            (Y + 1, Z(1230)),
        ]
        out.append(geo.prism("lever", prof, "x", x - 4.4, x + 4.4, m["cap"]))
        rect, asp = arts["k_OFF"]
        out.append(geo.decal("d_off", 2.4 * asp, 2.4, (x, Y + 2.3, Z(1176)), (-1, 0, 0), (0, 0, 1), m["decal"], rect))
    out.append(slab("lever", X(881), X(791), Y + 9.5, Y + 12.8, Z(1258), Z(1240), m["cap"], 0.8, 1))
    return out


def panel(m, arts):
    # the panel fills the inner cabinet's width; its folded edge meets the rear door above
    w, z0, z1 = lay.BODY - 1, lay.SILL + 22, lay.WAIST - 3
    x, z = X(401), Z(1183)
    out = [holed("io_panel", -w, w, z0, z1, Y, [(x - 22.6, x + 22.6, z - 22.6, z + 22.6)], m["paint"], 2.0)]
    out.append(
        slab("io_dark", -w, w, lay.Y1, Y - 1, z1 - 4, lay.WAIST - 0.5, m["black"])
    )  # behind the joint under the door
    out += [slab("io_fold", *sorted((s * w, s * (w - 2))), lay.Y1, Y - 1, z0, z1, m["paint"]) for s in (-1, 1)]
    out.append(slab("io_fold", -w, w, lay.Y1, Y - 1, z1 - 2, z1, m["black"]))
    out += cover(m, 176, 679, 314, 808) + cover(m, 816, 1310, 315, 808) + cover(m, 1810, 2013, 660, 861)
    for v in (491, 638):
        out += ports.dsub(m, arts, 37, X(427), Z(v), Y + 0.3, "d37", male=v == 491, size=D37)
    for v in (344, 493, 641):
        out += ports.dsub(m, arts, 25, X(1539), Z(v), Y, "d25")
    out += ports.dsub(m, arts, 25, X(1537), Z(789), Y, male=True)
    for ob in out:  # the fourth has a blue insulator
        if ob.name.startswith("dface") and ob.data.materials[0] == m["dark"]:
            ob.data.materials[0] = m["blue"]
    out += ports.dsub(m, arts, 15, X(1915), Z(491), Y, "d15", posts=False)
    out += round_socket(m, arts, 1917, 342, "lemo", 8.2, 7.0, 4.0)
    for v in (344, 436, 531, 625, 717, 809):
        out += round_socket(m, arts, 2204, v, "bnc", 5.2, 4.2, 7.0, "gold", 16)
    x, z = X(1911), Z(811)
    out += [
        slab("telco", x - 6.4, x + 6.4, Y - 1, Y + 1.0, z - 7.6, z + 7.6, m["tan"], 0.4, 1),
        slab("telco", x - 5.0, x + 5.0, Y + 0.9, Y + 1.12, z - 3.2, z + 6.4, m["void"], 0),
        slab("telco", x - 1.7, x + 1.7, Y + 0.9, Y + 1.12, z - 5.6, z - 3.2, m["void"], 0),
    ]
    out += inlet(m) + breaker(m, arts)
    x, z = X(654), Z(1182)
    st = [(10.0, 0.0), (10.0, 2.0), (9.2, 3.0), (7.6, 3.0)]
    out.append(ports.turned("neon_ring", [(ports.circle(r, 24), Y + k) for r, k in st], m["steel"], x, z))
    dome = [(7.6, 2.6), (7.3, 5.0), (6.0, 7.6), (3.6, 9.2), (1.2, 9.8)]
    out += tag(
        "lamp_mains",
        ports.turned("neon", [(ports.circle(r, 20), Y + k) for r, k in dome], m["neon"], x, z, False, True),
    )
    out += [text(m, arts, w) for w in prints.REAR if w not in ("PARALLEL", "IN", "OUT", "MODEM TELCO")]
    for w in ("PARALLEL", "IN", "OUT", "MODEM TELCO"):
        ob = text(m, arts, w)
        out.append(geo.move(ob, (0, 0.3, 0)))
    for name, u0, u1, v in (("plate", 1056, 1363, 1177), ("danger", 1644, 2015, 1162)):
        rect, asp = arts[name]
        w = (u1 - u0) / 5.0
        out.append(
            geo.decal(
                "d_" + name, w, w / asp, (X((u0 + u1) / 2), Y + 0.14, Z(v)), (-1, 0, 0), (0, 0, 1), m["decal"], rect
            )
        )
    spots = [(X(u), Z(v)) for u, v in SCREWS]
    out += panhead(m, spots, Y, 3.4, 2.0, 1, 9, 4.6, arts)
    return out + panhead(m, [(X(u), Z(v)) for u, v in SMALL], Y, 3.0, 1.8, 1, 8, 3.7, arts)
