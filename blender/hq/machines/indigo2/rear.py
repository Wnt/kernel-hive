"""Rear of the Indigo2: power supply with its fan guard, connector plate, card cage with the video and graphics sockets, audio jacks.
Faces look to +Y; seen from behind, x grows to the left. Places: indigo2_layout.
"""

import math

import geo
import ports as pt
from machines.ultra20 import ports as up

from machines.dl380g9 import kit
from machines.indigo2 import kit as ik
from machines.indigo2 import layout as lay
from machines.c3700.kit import strip, upright
from machines.indigo2.layout import CAGE_Y, REAR, TOP

BACK = (-1, 0, 0)
Y = REAR


def screw(m, arts, x, z, y=Y, r=2.7):
    return kit.screw(m, arts, x, z, y, r, 1.7, 12, head="cross")


def well(name, pts, y0, y1, mat):
    """Walls of an opening, seen from inside it."""
    loop = [*pts, pts[0]]
    return ik.grid(name, [[(x, y, z) for x, z in loop] for y in (y0, y1)], mat, 40, y1 < y0)


def plate(m):
    """Bare sheet with the openings of the connectors and the punched fields, and the folded edge at the ribs."""
    holes = [kit.disc(x, z, 2.1, 7) for x, z in lay.vents()]
    holes += [kit.rect(*lay.CAGE, 6.0, 4), kit.rect(*lay.SLIT)]
    holes += [kit.rect(lay.RJ[0] - 8.0, lay.RJ[0] + 8.0, 13.0, 29.4), kit.rect(97.0, 228.0, 10.0, 109.6)]
    holes += [kit.disc(x, z, 1.6, 8) for x, z in ((-64.4, 27.4), (-187.0, 24.6))]
    out = [kit.sheet("rear", kit.rect(*lay.PANEL), holes, Y, Y - 1.0, m["galv"], short=1.95)]
    out.append(kit.block("fold", -221.6, -217.0, Y - 3, Y + 2.6, 13.0, 110.6, m["galv"], 0.6))
    out.append(
        kit.sheet(
            "fill_rim",
            kit.rect(-227.0, 230.6, 6.0, TOP - 3.0),
            [kit.rect(-217.0, 229.0, 8.4, 111.0)],
            Y - 0.6,
            Y - 1.0,
            m["teal"],
            rim=False,
            walls=False,
        )
    )
    out.append(kit.block("fill_vent", -77.0, -53.0, Y - 5, Y - 4.4, 9, 111, m["dark"]))
    out.append(kit.block("fill_vent", -217.0, -187.0, Y - 5, Y - 4.4, 9, 111, m["dark"]))
    out.append(kit.block("fill_slit", 90, 97, Y - 7, Y - 6.4, 84, 111, m["dark"]))
    return out


def supply(m, arts):
    """Rear face of the power supply: fan behind its wire guard, inlet on its own plate."""
    x0, x1, z0, z1 = lay.SUPPLY
    ix, iz = lay.INLET
    y = Y + 0.7
    socket = kit.rect(ix - 14.0, ix + 11.0, iz - 16.0, iz + 16.0, 0.8, 2)
    out = [
        kit.sheet(
            "supply", kit.rect(x0, x1, z0, z1, 1.5, 2), [kit.rect(*lay.FAN_HOLE, 3.0, 2), socket], y, y - 1.0, m["galv"]
        )
    ]
    out.append(kit.sheet("inletplate", kit.rect(96.4, 124.6, 27.0, 79.0, 3.0, 3), [socket], y + 0.8, y, m["galv"]))
    inlet = up.inlet(m, 0, 0, 0)
    for ob in inlet:  # stands on end, earth pin towards the fan's far side
        geo.move(ob, (0, 0, 0), (0, 90, 0))
        geo.move(ob, (ix - 1.5, y - 3.0, iz))
    out += inlet
    for z in (34.2, 72.6):
        out.append(
            kit.turned("nut", [(2.6, y + 0.8), (2.6, y + 2.0), (1.5, y + 2.1), (1.5, y + 0.9)], m["steel"], ix, z, 6)
        )
    x, z, r = lay.FAN
    out.append(well("fanwall", kit.rect(*lay.FAN_HOLE, 3.0, 2), y - 1, y - 30, m["dark"]))
    a, b, c, d = lay.FAN_HOLE
    out.append(kit.block("fill_fan", a, b, y - 30.4, y - 30, c, d, m["dark"]))
    f = m["fan"]
    out.append(kit.turned("hub", [(16.5, y - 30), (16.5, y - 6), (15.4, y - 5)], f, x, z, 20))
    out.append(kit.turned("hublabel", [(12.4, y - 4.95), (12.4, y - 4.7)], m["steel"], x, z, 20))
    for i in range(7):
        t = 2 * math.pi * i / 7
        q = [(16, t, y - 6), (44, t + 0.3, y - 6), (44, t + 0.95, y - 25), (16, t + 0.75, y - 25)]
        rows = [[(x + g * math.cos(e), h, z + g * math.sin(e)) for g, e, h in part] for part in (q[:2], (q[3], q[2]))]
        out.append(strip("blade", rows, f, (0, 1, 0)))
    ring = kit.sheet(
        "fanring", kit.rect(a - 1, b + 1, c - 1, d + 1), [kit.disc(x, z, 45.4, 28)], y - 4.4, y - 8, f, rim=False
    )
    out.append(ring)
    for i in range(5):
        g = r - 8.7 * i
        n = max(14, round(g * 0.9))
        pts = [
            (x + g * math.cos(2 * math.pi * k / n), y + 3.0, z + g * math.sin(2 * math.pi * k / n))
            for k in range(n + 1)
        ]
        out.append(geo.tube("guard", pts, 1.15, m["steel"], 6, 1))
    for s in (-1, 1):
        ends = [q for q in lay.FAN_SCREWS if (q[0] - x) * s > 0]
        ex, ea, eb = ends[0][0], max(q[1] for q in ends), min(q[1] for q in ends)
        pts = [
            (ex, y + 1.4, ea),
            (ex - s * 5, y + 1.6, ea - 5),
            (x + s * 22, y + 1.4, z + 23),
            (x + s * 7, y + 1.4, z + 8),
            (x + s * 4, y + 1.4, z),
            (x + s * 7, y + 1.4, z - 8),
            (x + s * 22, y + 1.4, z - 23),
            (ex - s * 5, y + 1.6, eb + 5),
            (ex, y + 1.4, eb),
        ]
        out.append(kit.cord("guard", pts, 1.15, m["steel"], 6, 14))
    for u, v in lay.FAN_SCREWS:
        out.append(kit.turned("washer", [(4.6, y), (4.6, y + 2.6), (3.0, y + 2.8)], m["steel"], u, v, 14))
        out += screw(m, arts, u, v, y + 2.6, 3.2)
    return out


def board(m, arts):
    """Sockets of the processor board: serial, keyboard, mouse, two networks, parallel."""
    out = []
    for (x, z), n in (*((q, "din8") for q in lay.SERIAL), *((q, "din6") for q in lay.PS2)):
        out += pt.minidin(m, arts, x, z, Y + 1.0, n, 5.1, 0.9)
        out.append(kit.turned("dincase", [(7.0, Y), (7.0, Y + 0.6), (6.0, Y + 0.7)], m["dark"], x, z, 20, False, False))
    x, z = lay.AUI
    lock = kit.sheet(
        "slide",
        kit.rect(x - 6.0, x + 6.0, z - 21.6, z + 21.6),
        [kit.rect(x - 5.0, x + 5.0, z - 14.6, z + 14.6)],
        Y + 1.4,
        Y,
        m["steel"],
    )
    out.append(lock)
    for s in (-1, 1):
        out.append(
            kit.block(
                "slidelug",
                x - 5.4,
                x + 5.4,
                Y + 1.4,
                Y + 6.4,
                z + s * 19.0 - 2.4,
                z + s * 19.0 + 2.4,
                m["steel"],
                0.8,
                2,
            )
        )
        out += kit.screw(m, arts, x, z + s * 16.7, Y + 5.6, 2.6, 0.7, 12, head="cross")
    out += upright(pt.dsub(m, arts, 15, 0, 0, Y + 0.8, "d15", posts=False), x, z)
    out += upright(pt.dsub(m, arts, 25, 0, 0, Y, "d25"), *lay.PAR)
    out += pt.rj45(m, *lay.RJ, Y + 0.2, 15.6, 15.8, up=False)
    x, z = lay.ISDN
    out.append(
        kit.sheet(
            "cover",
            kit.rect(x - 8.6, x + 8.6, z - 8.4, z + 8.4),
            [kit.rect(x - 7.6, x + 7.6, z - 7.4, z + 7.4)],
            Y + 0.5,
            Y,
            m["galv"],
        )
    )
    x, z = lay.SCSI
    out.append(kit.sheet("scsiplate", kit.rect(x - 32.8, x + 32.8, z - 5.0, z + 5.0), [], Y + 0.9, Y, m["galv"]))
    out += pt.scsi50(m, arts["scsi50"][0], x + 1.0, z, Y + 0.9)
    out += screw(m, arts, x + 23.6, z + 0.6, Y + 0.9, 1.9)
    out += screw(m, arts, x - 27.6, z + 0.6, Y + 0.9, 1.9)
    a, b = lay.AUDIO[0], lay.AUDIO[-1]
    z = lay.AUDIO_Z
    out.append(kit.sheet("audioplate", kit.rect(b - 7.4, a + 7.4, z - 4.6, z + 4.6), [], Y + 0.5, Y, m["galv"]))
    for x in lay.AUDIO:
        out += pt.jack(m, x, z, Y + 0.5, 3.7, 1.9, 2.8)
    return out


def mark(unit, obs):
    """Notes with what these objects leave when the machine is opened: indigo2_open."""
    for ob in obs:
        ob["unit"] = unit
    return obs


def cards(obs):
    """What of the card cage belongs to the video board and to the graphics boards: by the slot it stands in."""
    for ob in obs:
        z = [v.co.z for v in ob.data.vertices]
        mid = ob.location.z + (min(z) + max(z)) / 2
        slot = [i for i, (lo, hi) in enumerate(lay.CARDS) if lo - 1.2 < mid < hi + 1.2]
        stays = ob.name.startswith(("cage", "bar", "press")) or max(z) - min(z) > 30
        ob["unit"] = "chassis" if stays or not slot else ("chassis", "video", "vb2", "chassis")[slot[0]]
    return obs


def cage(m, arts):
    """Recess of the card slots: walls, bars between the slots, two blank covers, video board, graphics board."""
    a, b, c, d = lay.CAGE
    y = CAGE_Y
    g, k = m["galv"], m["slot"]
    x0, x1 = lay.CARD_X
    out = [well("cagewall", kit.rect(a, b, c, d, 6.0, 4), Y - 1, y, g)]
    lip = [(p, q, r) for p, q, r in ((0.0, 0.0, 6.0), (1.6, 1.2, 7.6), (2.4, 0.0, 8.4))]
    rows = [
        [(x, Y + h, z) for x, z in [*q, q[0]]]
        for q, h in ((kit.rect(a - i, b + i, c - i, d + i, r, 4), h) for i, h, r in lip)
    ]
    out.append(ik.grid("cagelip", rows, g, 60))
    holes = [kit.rect(x0, x1, *q) for q in lay.CARDS]
    out.append(kit.sheet("cageback", kit.rect(a - 1, b + 1, c - 1, d + 1), holes, y, y - 1.0, g))
    for (lo, _), (_, hi) in zip(lay.CARDS, lay.CARDS[1:], strict=False):
        mid = (lo + hi) / 2
        out.append(kit.pill("bar", x0 + 1, x1 - 1, mid - 1.7, mid + 1.7, y - 0.1, 2.6, k, 3))
    for i, (lo, hi) in enumerate(lay.CARDS):
        z = (lo + hi) / 2
        out.append(kit.block("bracket", x0 - 1, x1 + 3, y - 1.9, y - 1.0, lo - 1.2, hi + 1.2, k))
        out.append(kit.block("tab", x1 + 2, x1 + 11.4, y - 1.9, y + 1.0, lo + 1, hi - 1, k))
        if i in (0, 3):
            out.append(kit.pill("press", x0 + 5, x1 - 4, z - 4.4, z + 4.4, y - 1.05, 1.3, k, 5))
    f = y - 1.0
    z = sum(lay.CARDS[1]) / 2
    wide = (25.2, 8.3, 33.32)
    out += pt.dsub(m, arts, 15, lay.VIDEO26, z, f, "hd26", size=wide)
    out += pt.dsub(m, arts, 15, lay.VIDEO60, z, f, "dense", size=wide)
    z = sum(lay.CARDS[2]) / 2
    out += pt.dsub(m, arts, 25, lay.V13W3, z, f, "w3")
    out += pt.minidin(m, arts, lay.STEREO, z, f + 1.0, "stereo", 4.75, 0.4)
    ring = [(5.0, f), (5.0, f + 1.0), (3.9, f + 1.2), (3.9, f + 8.0), (3.2, f + 8.2), (3.2, f + 3.0)]
    out.append(kit.turned("sync", ring, m["steel"], lay.SYNC, z, 16, False, False))
    out.append(kit.turned("syncpin", [(1.3, f + 1), (1.3, f + 5.0), (0.5, f + 5.6)], m["steel"], lay.SYNC, z, 10))
    out.append(kit.block("syncback", lay.SYNC - 3.1, lay.SYNC + 3.1, f + 1.2, f + 2.6, z - 3.1, z + 3.1, m["dark"]))
    out.append(kit.ink(m, arts, "s_screen", 4.6, (-92.4, y - 0.93, z + 0.2), BACK))
    return out


def prints(m, arts):
    out = [kit.pic(m, arts, "model", *lay.MODEL, Y + 0.14, BACK), kit.pic(m, arts, "maker", *lay.MAKER, Y + 0.14, BACK)]
    signs = [
        ("two", 5.0, 83.4, 98.7), ("one", 5.0, 62.2, 99.0), ("keys", 2.7, 82.0, 74.6), ("mouse", 6.4, 61.6, 75.3), ("net", 3.4, 30.8, 104.6), ("net", 3.4, -0.8, 34.4),
        ("par", 4.2, 5.4, 104.6), ("scsi", 4.6, -83.0, 27.8),
    ]  # fmt: skip
    signs += [
        (n, 3.0, x, 12.4) for n, x in zip(("mic", "linein", "lineout", "phones", "digital"), lay.AUDIO, strict=True)
    ]
    for n, h, x, z in signs:
        out.append(kit.ink(m, arts, "s_" + n, h, (x, Y + 0.12, z), BACK))
    out.append(kit.ink(m, arts, "s_power", 12.6, (112.0, Y + 0.84, 18.0), BACK))
    return out


def rear(m, arts):
    out = mark("chassis", plate(m)) + mark("psu", supply(m, arts)) + mark("main", board(m, arts)) + cards(cage(m, arts))
    out += mark("chassis", [q for u, v in lay.SCREWS for q in screw(m, arts, u, v)])
    signs = mark("chassis", prints(m, arts))
    signs[-1]["unit"] = "psu"
    return out + signs
