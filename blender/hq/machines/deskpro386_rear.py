"""Rear of the Compaq Deskpro 386s/20: the moulding, fan grille, lock, slots, port strip, inlet, screws.

`u` runs to the right as seen from behind (u = -x), z from the desk, both as measured in the rear photo.
Sizes and sources: deskpro386.sources.md.
"""

import math

import geo
import ports
from commodore import plate

from machines import deskpro386_unit as unit

FACE, BACK = 375.0, 369.0  # outer face of the moulding; where the cover ends
RIGHT, UP = (-1, 0, 0), (0, 0, 1)
PORTY, SLOTY = 370.6, 362.0  # port strip, slot covers
FAN = (-51.0, 88.5)
THUMB = ((-196.5, 57), (200, 57), (-20.5, 139.5))
CONNECTORS = {
    "keyboard": (-99.5, 24),
    "mouse": (-80.5, 24),
    "printer": (-40, 24),
    "serial": (6.5, 24),
    "vga": (48.5, 24),
}


def cutter(u0, u1, z0, z1, r, ys, grow, seg=3):
    lps = [
        geo.xz(geo.rrect(u1 - u0 + 2 * g, z1 - z0 + 2 * g, max(r + g, 0.1), seg, -(u0 + u1) / 2, (z0 + z1) / 2), y)
        for y, g in zip(ys, grow, strict=True)
    ]
    return geo.loft("s", lps, None)


def through(u0, u1, z0, z1, r, seg=3):
    """Opening through the moulding with a softened edge."""
    return cutter(u0, u1, z0, z1, r, (BACK - 4, FACE - 1, FACE + 3), (0, 0, 2.2), seg)


def pit(u, z, r, depth, n=20):
    lps = [
        geo.xz(ports.circle(q, n, -u, z), y) for q, y in ((r - 0.4, FACE - depth), (r, FACE - 0.4), (r + 3, FACE + 3))
    ]
    return geo.loft("s", lps, None)


def fan_shape(r=43.5, half=40.5, n=48):
    """Circle with its four sides cut flat."""
    return [(max(-half, min(half, x)), max(-half, min(half, z))) for x, z in ports.circle(r, n)]


def shell(m):
    """The moulding: full width down to z 24, narrower below, its rear edge rounded."""
    w, h, n, z0, lo = unit.W / 2, unit.H, 194.5, 8.0, 24.0

    def lp(i, y):
        p = [
            (n - i, z0 + i),
            (n - i, lo + i),
            (w - i, lo + i),
            (w - i, h - i),
            (-w + i, h - i),
            (-w + i, lo + i),
            (-n + i, lo + i),
            (-n + i, z0 + i),
        ]
        return geo.xz(ports.rounded(p, max(2.6 - i * 0.5, 0.6), 2), y)

    r = 2.2
    loops = [lp(0, BACK + 0.4)] + [lp(i, FACE - a) for i, a in reversed(geo.edge_arc(r, 3))]
    ob = geo.loft("rear", loops, m["case"])
    k = m["case"]
    fx, fz = -FAN[0], FAN[1]
    fan = geo.loft(
        "s",
        [
            geo.xz([(fx + x * q, fz + z * q) for x, z in fan_shape()], y)
            for q, y in ((1, BACK - 4), (1, FACE - 1.4), (1.1, FACE + 3))
        ],
        None,
    )
    geo.cut(
        ob,
        [
            fan,
            through(75.5, 161, 17, 113, 3),
            through(-112.5, 69, 10.5, 29, 2.5),
            cutter(-178.6, -151.4, 28, 47, 1.5, (BACK - 4, FACE - 0.4, FACE + 3), (0, 0, 2.5)),
        ],
        k,
    )
    geo.cut(ob, [cutter(-186.5, -125, 72, 104, 2.5, (FACE - 1.6, FACE - 0.8, FACE + 3), (-0.4, 0, 1.6))], k)
    geo.cut(ob, [pit(u, z, 5.4, 3.0) for u, z in SCREWS] + [pit(-166, 120, 5.6, 3.6), pit(12, 121.5, 13.6, 2.4, 28)], k)
    geo.cut(ob, [cutter(4, 61, 80.4, 96, 7.7, (FACE - 0.6, FACE + 3), (0, 0.5), 7)], k)
    geo.cut(ob, [geo.box("s", (12, 8, 14), (123, FACE + 1, 0), None, 0)], k)
    return ob


SCREWS = ((-183.5, 139.0), (182.5, 139.0), (-165.5, 15.0), (-123, 14), (183.5, 15.0))


def torx(m, u, z):
    """Pan-head screw with a six-lobed socket."""
    x, y = -u, FACE - 3.0
    c = ports.circle
    star = [
        (
            (1.28 + 0.22 * math.cos(math.pi * i * 2 / 3)) * math.cos(math.pi * i / 9),
            (1.28 + 0.22 * math.cos(math.pi * i * 2 / 3)) * math.sin(math.pi * i / 9),
        )
        for i in range(18)
    ]
    head = ports.turned(
        "torx",
        [(c(3.1, 18), y - 0.2), (c(3.1, 18), y + 0.8), (c(2.6, 18), y + 1.6), (star, y + 2.0), (star, y + 0.6)],
        m["bright"],
        x,
        z,
    )
    return [head, ports.plate("torxpit", star, x, z, y + 0.65, m["void"])]


def thumb(m, u, z):
    """Captive knurled screw with a slot."""
    n = 25

    def k(r, d):
        return [
            ((r - d * (i % 2)) * math.cos(math.pi * i / n), (r - d * (i % 2)) * math.sin(math.pi * i / n))
            for i in range(2 * n)
        ]

    y = FACE
    head = ports.turned(
        "thumb",
        [
            (k(2.9, 0), y - 2),
            (k(2.9, 0), y + 1.6),
            (k(4.3, 0), y + 1.7),
            (k(4.7, 0.28), y + 2.2),
            (k(4.7, 0.28), y + 9.6),
            (k(4.2, 0), y + 10.2),
        ],
        m["bright"],
        -u,
        z,
        False,
        True,
    )
    geo.shade(head, math.radians(24))
    slit = geo.box("slit", (8.0, 0.3, 1.1), (-u, y + 10.15, z - 0.6), m["void"], 0)
    geo.move(slit, (0, 0, 0), (0, 25 + u, 0), (-u, 0, z))
    return [head, slit]


def thumbscrews(m):
    return [p for u, z in THUMB for p in thumb(m, u, z)]


def fan(m):
    """Grille in the moulding's own plastic, the fan's hub and blades behind it."""
    k, y0, y1 = m["case"], FACE - 3.6, FACE - 1.2
    fx, fz = -FAN[0], FAN[1]
    out = []
    for r in (36.7, 29.8, 22.7, 15.7):
        n = 40 if r > 20 else 28
        a, b, c = ports.circle(r + 1.0, n), ports.circle(r - 1.0, n), ports.circle(r, n)
        out.append(ports.turned("fring", [(a, y0), (a, y1 - 0.5), (c, y1), (b, y1 - 0.5), (b, y0)], k, fx, fz))
    out.append(
        ports.turned(
            "fhub",
            [(ports.circle(9.5, 24), y0), (ports.circle(9.5, 24), y1 - 0.4), (ports.circle(8.9, 24), y1)],
            k,
            fx,
            fz,
            False,
            True,
        )
    )
    for i in range(4):
        a = math.radians(45 + 90 * i)
        rod = geo.box("spoke", (37.5, 2.2, 3.4), (27, y0 + 1.0, -1.7), k, 0.5, 1)
        geo.move(rod, (0, 0, 0), (0, -math.degrees(a), 0))
        out.append(geo.move(rod, (fx, 0, fz)))
    y = FACE - 13
    out.append(ports.turned("motor", [(ports.circle(19, 24), y - 14), (ports.circle(19, 24), y)], m["black"], fx, fz))
    out.append(ports.plate("motorlabel", ports.circle(19, 24), fx, fz, y, m["fanlabel"]))
    for i in range(7):
        a = 2 * math.pi * i / 7
        blade = geo.hull(
            "blade",
            [(18, y - 3, -7), (39, y - 3, -13), (39, y - 13, 11), (18, y - 13, 6)],
            [(18, y - 1.6, -7), (39, y - 1.6, -13), (39, y - 11.6, 11), (18, y - 11.6, 6)],
            m["black"],
        )
        geo.move(blade, (0, 0, 0), (0, -math.degrees(a), 0))
        out.append(geo.move(blade, (fx, 0, fz)))
    # the fan's square frame: a black tube behind the opening
    sq = [
        geo.xz(ports.at(fan_shape(44.5 + g, 42 + g, 24), fx, fz), q)
        for q, g in ((FACE - 5.9, 0), (FACE - 32, 0), (FACE - 32, 1.5), (FACE - 5.9, 1.5))
    ]
    out.append(geo.loft("fanframe", sq, m["void"], False, False, True))
    ends = [geo.xz(p, FACE - 6.2) for p in (ports.at(fan_shape(45.5, 43, 24), fx, fz), ports.circle(38.8, 24, fx, fz))]
    out.append(geo.loft("fanedge", ends, m["void"], False, False))
    out.append(geo.box("fill_fan", (96, 1, 96), (fx, FACE - 33, fz - 48), m["void"], 0))
    return out


def lock(m):
    x, z, y, c = -12.0, 121.5, FACE - 2.4, ports.circle
    ring = ports.turned(
        "lockring",
        [
            (c(12.6, 28), y - 0.5),
            (c(12.6, 28), y + 3.2),
            (c(11.8, 28), y + 4.2),
            (c(10.4, 28), y + 4.4),
            (c(9.7, 28), y + 3.0),
        ],
        m["steel"],
        x,
        z,
    )
    face = ports.turned(
        "lockcore", [(c(9.6, 28), y + 2.4), (c(9.6, 28), y + 3.0), (c(9.2, 28), y + 3.3)], m["steel"], x, z, False, True
    )
    slot = geo.box("keyway", (2.6, 0.4, 9.6), (x, y + 3.2, z - 4.8), m["void"], 0)
    ward = geo.box("ward", (1.0, 0.5, 5.6), (x - 0.3, y + 3.25, z - 2.6), m["gold"], 0)
    return [ring, face, slot, ward]


def slots(m, arts):
    """Four galvanised covers behind the opening, the bracket shelf below them."""
    k = m["zinc"]
    out = [geo.box("fill_slots", (92, 1, 104), (-118.2, SLOTY - 7, 13), m["void"], 0)]
    for i in range(4):
        u = 86.5 + 20.32 * i
        out.append(geo.box("slotcover", (18.4, 0.9, 108), (-u, SLOTY, 9), k, 0.25, 1))
        out.append(plate(m, arts, "zinc", 17.6, 107, (-u, SLOTY + 0.52, 63), RIGHT, UP))
        if i:
            out.append(geo.box("slotbar", (6.6, 5.0, 108), (-u + 9.0, SLOTY - 0.4, 9), k, 0))
    out.append(geo.box("slotside", (6, 0.9, 108), (-76.2, SLOTY - 0.6, 9), k, 0))
    out.append(geo.box("slotside", (6, 0.9, 108), (-159.8, SLOTY + 0.6, 9), k, 0))
    out.append(geo.box("slotwall", (1, 14, 104), (-161.8, SLOTY + 2, 13), k, 0))
    out.append(geo.box("slotwall", (1, 14, 104), (-74.7, SLOTY + 2, 13), k, 0))
    out.append(geo.box("slotfloor", (88, 14, 1), (-118.2, SLOTY + 2, 15.6), k, 0))
    out.append(geo.box("slottop", (88, 14, 1), (-118.2, SLOTY + 2, 113.6), k, 0))
    return out


def port_strip(m, arts):
    """Steel strip with the five connectors: origin of each in CONNECTORS (u, z)."""
    y = PORTY
    out = [geo.box("strip", (188, 0.8, 21), (21.7, y - 0.4, 9), m["strip"], 0)]
    for u in (-110, -87.5, -65, -43, -20, 2, 24, 46.5, 69):
        for d in (-2.0, 2.0):
            out.append(geo.box("clip", (1.6, 0.5, 4.8), (-u + d, y + 0.1, 10.2), m["void"], 0))
        out.append(geo.box("clip", (4, 0.5, 1.8), (-u, y + 0.1, 11.2), m["void"], 0))
    c = ports.circle
    for n in ("keyboard", "mouse"):
        u, z = CONNECTORS[n]
        out.append(
            ports.turned(
                "mdring",
                [
                    (c(5.6, 24), y - 1),
                    (c(5.6, 24), y + 1.2),
                    (c(5.3, 24), y + 1.5),
                    (c(4.8, 24), y + 1.5),
                    (c(4.8, 24), y),
                ],
                m["dark"],
                -u,
                z,
            )
        )
        out.append(ports.plate("mdface", c(4.85, 24), -u, z, y + 0.4, m["print"], arts["md6"][0], (9.6, 9.6)))
    u, z = CONNECTORS["printer"]
    out += ports.dsub(m, arts, 25, -u, z, y, "db25")
    u, z = CONNECTORS["serial"]
    out += ports.dsub(m, arts, 9, -u, z, y, male=True)
    u, z = CONNECTORS["vga"]
    out += ports.dsub(m, arts, 9, -u, z, y, "vga", size=(16.2, 8.2, 24.99))
    return out


def inlet(m):
    """IEC C14, both chamfers down, left empty."""
    x, z, y = 165.0, 37.5, FACE
    o = lambda w, h, c: ports.iec_outline(w, h, c)  # noqa: E731
    lps = [
        (o(27.0, 18.8, 5.4), y - 7),
        (o(27.0, 18.8, 5.4), y - 1.4),
        (o(24.4, 16.4, 5.0), y - 1.0),
        (o(24.2, 16.2, 5.0), y - 16),
    ]
    out = [
        ports.turned("inlet", lps, m["black"], x, z),
        ports.plate("inletfloor", o(24.4, 16.4, 5.0), x, z, y - 15.9, m["black"]),
    ]
    return out + ports.blades(m, x, z, y, True)


def sign(m, arts, name, u, z, w=None, h=6.4, y=None):
    y = FACE + 0.06 if y is None else y
    rect, asp = arts[name]
    return geo.decal("sign", w or h * asp, (w / asp) if w else h, (-u, y, z), RIGHT, UP, m["decal"], rect)


def panel(m, arts):
    out = [shell(m), *fan(m), *lock(m), *slots(m, arts), *port_strip(m, arts), *inlet(m)]
    for u, z in SCREWS:
        out += torx(m, u, z)
    out.append(ports.plate("hole", ports.circle(2.4, 14), 166, 120, FACE - 3.5, m["void"]))
    out.append(
        ports.turned(
            "nut",
            [
                (ports.circle(3.8, 14), FACE - 3.6),
                (ports.circle(3.8, 14), FACE - 2.6),
                (ports.circle(2.4, 14), FACE - 2.6),
                (ports.circle(2.4, 14), FACE - 3.6),
            ],
            m["steel"],
            166,
            120,
        )
    )
    out.append(plate(m, arts, "rearlabel", 50, 30, (154, FACE - 1.5, 88), RIGHT, UP))
    for n, u, z, w in (("s_keyboard", -103.5, 37.6, 13), ("s_mouse", -83, 38.2, 5.8), ("s_printer", -41, 37.8, 9.4), ("s_serial", 5.5, 37.2, 14.6),
                       ("s_display", 50, 37.2, 8), ("s_mains", -167, 52, 9.4), ("s_lock", 12, 139, 4.4), ("s_unlock", 30.5, 121, 6.2),
                       ("oval", 32.5, 88.2, 57)):  # fmt: skip
        out.append(sign(m, arts, n, u, z, w, y=FACE - 0.54 if n == "oval" else None))
    for n, u in (("4", 86), ("3", 107), ("2", 128), ("1", 148)):
        out.append(sign(m, arts, "s_" + n, u, 120, 5))
    return out
