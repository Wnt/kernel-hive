"""Leads and data cables of the HP Compaq dc5800. Machine frame as in dc5800_front.py.
Sources and estimates: dc5800.sources.md, "Inside".
"""

import math

import geo

from machines import dc5800_layout as lay
from machines.dc5800_board import spot
from machines.dc5800_units import bx
from machines.ibm5160_boards import Kit

# --- leads --------------------------------------------------------------------------------------------


def bundle(k, cols, pts, r=0.95, pitch=2.0, per=4, jitter=0.35):
    """Loose bundle through points. A list among them gives every wire a place of its own, as at a plug."""
    mids = [
        geo.Vector(q) if isinstance(q, tuple) else sum((geo.Vector(p) for p in q), geo.Vector()) / len(q) for q in pts
    ]
    last = len(pts) - 1
    for i, col in enumerate(cols):
        a, b = i % 5 - 2, i // 5 - (len(cols) - 1) // 10
        path = []
        for j, q in enumerate(pts):
            if isinstance(q, list):
                path.append(q[i])
                continue
            d = mids[min(j + 1, last)] - mids[max(j - 1, 0)]
            u = d.cross(geo.Vector((1, 0.1, 0.05))).normalized()
            v, w = d.cross(u).normalized(), jitter * math.sin(i * 2.4 + j * 1.7)
            path.append(mids[j] + u * (a + w) * pitch + v * (b + w) * pitch)
        k.at().lead(path, r, col, 5, per)


def tie(k, at, ry=0, rz=0, rx=0, r=6.0, col="nylon"):
    k.at(*at, rz, ry, rx).tube([(r, -1.3), (r + 0.5, -1.0), (r + 0.5, 1.0), (r, 1.3)], col, "z", 14)
    k.box(3.4, 3.4, 4.0, col, x=r, z=-2)


def power_leads(m, arts):
    """The supply's leads: 24-pin plug, processor plug, one string for the drives."""
    k = Kit(arts)
    out_ = [(46, 298, 343), (46, 286, 343), (46, 274, 343), (46, 262, 342)]
    # main plug on the board
    ax, ay, az = spot(lay.ATX, 12.6)
    bx(k, ax, ax + 11, ay - 25.4, ay + 25.4, az - 4.6, az + 4.6, "ivory")
    bx(k, ax - 6, ax + 6, ay - 2, ay + 2, az - 7.0, az - 4.6, "ivory")
    cols = (
        "orange",
        "orange",
        "ink",
        "red",
        "ink",
        "red",
        "ink",
        "grey",
        "wviolet",
        "wyellow",
        "wyellow",
        "orange",
        "orange",
        "blue",
        "ink",
        "green",
        "ink",
        "ink",
        "ink",
        "ivory",
        "red",
        "red",
        "red",
        "ink",
    )
    ends = [(ax + 11, ay + 23.1 - 4.2 * (i % 12), az + (2.1 if i < 12 else -2.1)) for i in range(24)]
    ends2 = [(ax + 19 - 4 * (i // 12), ay + 20 - 3.6 * (i % 12), az + 29) for i in range(24)]
    mid = [(4 + 2.2 * (i // 12), 352 - 2.2 * (i % 12), 226 + 1.0 * (i % 12)) for i in range(24)]
    bundle(
        k,
        cols,
        [
            *out_,
            (46, 254, 338),
            (44, 250, 318),
            (40, 246, 296),
            (40, 262, 276),
            (34, 290, 268),
            (24, 320, 260),
            mid,
            ends2,
            ends,
        ],
        0.95,
        1.9,
        per=3,
    )
    tie(k, (33, 300, 267), ry=0, rx=70, r=6.6, col="ink")
    # processor plug, four leads down behind the drive cage
    px, py, pz = spot(lay.ATX12, 12.6)
    bx(k, px, px + 11, py - 4.8, py + 4.8, pz - 4.8, pz + 4.8, "ivory")
    e = [(px + 11, py + a, pz + b) for a in (-2.1, 2.1) for b in (-2.1, 2.1)]
    e2 = [(px + 18, py + 15 + a, pz + 8 + b) for a in (-1.6, 1.6) for b in (-1.6, 1.6)]
    bundle(
        k,
        ("brown", "brown", "ink", "ink"),
        [
            *out_,
            (45, 254, 339),
            (28, 252, 328),
            (-12, 256, 300),
            (-42, 226, 276),
            (-47, 186, 256),
            (-48, 158, 236),
            (-47, 173, 219),  # past the front panel's leads, not through them
            e2,
            e,
        ],
        0.95,
        1.5,
    )
    # drives: from the supply to the DVD writer, on past the open side of the cage to the disk
    q = ("wyellow", "ink", "red", "ink", "orange")
    y = 189.4
    bx(k, 28, 58, y, y + 15, 326, 334, "plug")
    e = [(32 + 5 * i, y + 15, 330) for i in range(5)]
    e2 = [(33 + 4 * i, y + 26, 331) for i in range(5)]
    bundle(k, q, [*out_, (48, 254, 345), (50, 240, 352), (48, 226, 346), e2, e], 0.95, 2.0)
    # angled plug on the disk
    bx(k, 71.0, 80.0, 48.5, 69.5, 171.5, 183.5, "plug")
    e = [(76, 51.5 + 4.2 * i, 171.5) for i in range(5)]
    e2 = [(77, 52.5 + 4.0 * i, 158) for i in range(5)]
    bundle(k, q, [[(34 + 4 * i, y + 24, 334) for i in range(5)], (60, 226, 318), (68, 214, 284), (71, 190, 244), (73, 160, 214), (76, 136, 204),
                  (52, 112, 180), (46, 100, 142), (46, 86, 116), (54, 66, 108), (68, 58, 114), [(76, 56 + 3.4 * i, 128) for i in range(5)], e2, e], 0.95, 1.7)  # fmt: skip
    bx(k, 72.5, 79.5, 55, 77, 120, 127, "p4")  # spare plug on the same string
    tie(k, (75.6, 139, 206), rx=40, r=4.6)
    return [k.make("bits_leads", m["inside"])]


def flat(k, pts, col="sata"):
    """SATA cable: two round cores side by side, 7 mm wide. pts = (place, direction of the width)."""
    for s in (-1, 1):
        k.at().lead([geo.Vector(p) + geo.Vector(w).normalized() * (1.6 * s) for p, w in pts], 1.75, col, 6, 5)


def data_leads(m, arts):
    """Two SATA cables and the front panel's leads."""
    k = Kit(arts)
    x, y, z = spot(lay.at(*lay.SATA[3][:3], 8), 3.4)  # dark blue: disk
    bx(k, x, x + 15, y - 8, y + 8, z - 3.4, z + 3.4, "plug")
    side = (0, 1, 0)
    flat(k, [((x + 14, y, z), side), ((x + 36, y - 1, z - 2), side), ((x + 64, y - 3, z - 16), side), ((20, y - 10, z - 34), (0, 0.6, 1)), ((34, y - 40, z - 42), (0, 0.2, 1)), ((36.4, 262, 99), (0, 0, 1)), ((36.4, 226, 92), (0, 0, 1)), ((36.4, 196, 90), (0, 0, 1)),
             ((35, 160, 86), (0, 0, 1)), ((36, 122, 86), (0, 0, 1)), ((48, 102, 92), (0, 1, 1)), ((62, 91, 112), (0, 1, 0.3)), ((67, 84, 136), side), ((75, 77.5, 158), side), ((76, 76.5, 171), side)])  # fmt: skip
    bx(k, 71.0, 80.5, 70.6, 82.4, 169, 183.5, "plug")
    x, y, z = spot(lay.at(*lay.SATA[1][:3], 8), 3.4)  # white: DVD writer
    bx(k, x, x + 15, y - 8, y + 8, z - 3.4, z + 3.4, "plug")
    flat(
        k,
        [
            ((x + 14, y, z), side),
            ((x + 40, y + 1, z + 3), side),
            ((30, y + 2, z + 20), side),
            ((44, y - 1, 176), side),
            ((47, y - 3, 206), side),
            ((54, y - 8, 232), side),
            ((63, 312, 246), side),
            ((64, 272, 244), (0, 1, 0.6)),
            ((40, 236, 246), (0, 1, 0.6)),
            ((8, 224, 280), (1, 0, 0)),
            ((-6, 222, 316), (1, 0, 0)),
            ((-6, 216, 329), (1, 0, 0)),
            ((-6, 203, 331), (1, 0, 0)),
        ],
    )
    bx(k, -12, 0, 189.4, 204, 327.4, 334, "plug")
    # front sockets and switch: sleeved leads through the gap between the disk cage and the duct
    for (n, a, b, h), dx, dz, col, plug in (
        ((3, 1245, 953, 8.5), 6, 0, "ink", "ink"),
        ((3, 1520, 890, 8), 0, 3, "ink", "navy"),
        ((3, 1565, 790, 7), -6, -2, "wood", "ink"),
    ):
        x, y, z = spot(lay.at(n, a, b, h), 3.4)
        bx(k, x, x + 13, y - 6.6, y + 6.6, z - 2.8, z + 2.8, plug)
        k.at().lead(
            [
                (x + 12, y, z),
                (x + 24, y - 2, z - 2),
                (-22 + dx, 156, z - 10 if z < 196 else 186),
                (-18 + dx, 153, 168),
                (-12 + dx, 142, 158.6),
                (-4 + dx, 90, 157.6),
                (dx * 0.6, 54, 157.6),
                (dx * 0.6, 34, 158),
            ],
            2.1 if col == "ink" else 1.4,
            "ink",
            8,
            5,
        )
        bx(k, dx * 0.6 - 3.2, dx * 0.6 + 3.2, 28, 36, 155.4, 160.6, plug)
    return [k.make("bits_data", m["inside"])]
