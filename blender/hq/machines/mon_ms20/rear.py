"""Rear cover and connector panel of the Apple Multiple Scan 20 Display. Shapes after the exploded view and the photographs of the
service manual, the panel after the video. Seen from behind, the viewer's left is +X."""

import math

import geo
import ports
from commodore import rounded
from parts import mark

from machines.mon_ms20.art import LABEL, STICKER

W, H, LOW = 474.0, 397.3, 76.7
SEAM, LIP, SWEEP, REAR = -89.25, -67.5, -25.5, 250.75  # joint, rear end of the flange, end of the hollow, rear face
END = (141.0, 380.7, 139.0)  # rear face: half the width, top, bottom of the legs
WAIST = (211.0, 458.0, 88.7)  # the same at the end of the hollow
BAY = (127.5, 181.0, 222.0)  # opening: half the width, sill, lintel
PANEL = REAR - 27.0
LEAD, INLET, SOCKET, SWITCH = (-3.0, 198.5), (95.5, 201.5), (-96.5, 211.0), (-76.5, 216.5)
LABEL_Z = 260.0


def section(y):
    """(half the width, top, bottom) of the cover at depth y."""
    if y <= LIP:
        return W / 2, LOW + H, LOW
    if y < SWEEP:
        t = (y - LIP) / (SWEEP - LIP)
        hollow = 1 - (1 - t) ** 2
        return W / 2 - 10.6 * t - 15.4 * hollow, LOW + H - 11.8 * t - 4.2 * hollow, LOW + 7.7 * t + 4.3 * hollow
    t = (y - SWEEP) / (REAR - SWEEP)
    return tuple(a + (b - a) * t for a, b in zip(WAIST, END, strict=True))


def ring(y, r, seg=4, n=1, shrink=0.0):
    half, top, low = section(y)
    size = (2 * (half - shrink), top - low - 2 * shrink, r, seg)
    mid = (top + low) / 2
    return geo.xz(geo.rrect_n(*size, n, 0, mid) if n > 1 else geo.rrect(*size, 0, mid), y)


def cover(m):
    g = m["paint"]
    loops = [
        ring(SEAM + 0.4, 11, shrink=2.0),
        ring(SEAM + 1.0, 11.6, shrink=0.5),
        ring(SEAM + 1.6, 12),
        ring(LIP - 1.2, 12),
        ring(LIP, 11, shrink=1.2),
    ]
    loops += [ring(LIP + (SWEEP - LIP) * t, 11, shrink=1.2 * (1 - t) ** 3) for t in (0.15, 0.32, 0.5, 0.72, 1.0)]
    loops += [ring(REAR - 2.4, 9), ring(REAR - 0.7, 8, shrink=0.7), ring(REAR, 7, shrink=2.4)]
    body = geo.loft("cover", loops, g)
    slots = []
    for i in range(41):  # air slots in the sloping top, the outer ones cut short by the sides
        x = -188.4 + 9.42 * i
        y0, y1 = LIP + 7, REAR - 8
        while section(y1)[0] - 9.0 < abs(x):
            y1 -= 2.0
        ys = [y0, LIP + 18, SWEEP - 10, SWEEP + 4, y1]
        line = [(y, section(y)[1] - 3.6) for y in ys]
        slots.append(geo.prism("s", [*line, (y1, 500), (y0, 500)], "x", x - 2.0, x + 2.0, None))
    geo.cut(body, slots, m["slot"])
    for s in (-1, 1):  # pockets with the case screws
        pts = geo.rrect(60, 212, 14, 3, 0, 282.7)
        lo, hi = sorted((s * 213.0, s * 260.0))
        pocket = [(LIP - 0.2 + max(0.0, y + 30), z) for y, z in pts]
        geo.cut(body, [geo.prism("s", [(min(y, SWEEP - 1), z) for y, z in pocket], "x", lo, hi, None)], g)
    b, z0, z1 = BAY
    bay = [(PANEL, z0), (REAR + 9, z0), (REAR + 9, z1), (REAR - 4.6, z1), (REAR - 4.6, z1 + 13), (PANEL, z1 + 13)]
    geo.cut(body, [geo.prism("s", bay, "x", -b, b, None)], g)
    geo.cut(body, [geo.box("s", (2 * b, 240, 110), (0, 46 + 120, z0 - 7 - 110), None, 0)], g)
    geo.cut(
        body,
        [geo.prism("s", geo.rrect(LABEL[0] + 1.6, LABEL[1] + 1.6, 4, 3, 0, LABEL_Z), "y", REAR - 1, REAR + 9, None)],
        g,
    )
    geo.shade(body, math.radians(30))
    return body


def screw(m, x, z, y, r=3.0, tone="steel", turn=0.0):
    """Cross-head screw that looks to +y."""
    head = ports.turned(
        "screw",
        [(ports.circle(r, 12), y), (ports.circle(r, 12), y + 0.9), (ports.circle(r * 0.75, 12), y + 1.4)],
        m[tone],
        x,
        z,
        False,
        True,
    )
    cross = [
        geo.box("cross", (w, 0.06, h), (x, y + 1.42, z - h / 2), m["void"], 0)
        for w, h in ((r, r * 0.26), (r * 0.26, r))
    ]
    return [head, *cross]


def panel(m, arts):
    """Sheet with the inlet, the fixed video lead under its split cover, the impedance switch and the service socket."""
    y, out, left = PANEL, [], (-1, 0, 0)
    b, z0, z1 = BAY
    out.append(geo.box("sheet", (253, 1.0, z1 + 12 - z0), (0, y + 0.4, z0 + 0.2), m["panel"], 0))
    y += 0.9
    ix, iz = INLET
    shape = ports.iec_outline
    flange = shape(33, 27, 5)
    loops = [
        (flange, y - 0.4),
        (flange, y + 2.4),
        (shape(30.4, 24.4, 4.4), y + 3.0),
        (shape(26.4, 19.0, 4.4), y + 3.0),
        (shape(26.4, 19.0, 4.4), y + 0.2),
    ]
    out.append(ports.turned("inlet", loops, m["black"], ix, iz, False, True))
    out.append(geo.prism("ears", ports.at(geo.rrect(50, 13, 6, 3), ix, iz), "y", y - 0.2, y + 1.6, m["black"]))
    for s in (-1, 1):
        out += screw(m, ix + s * 20.2, iz, y + 1.6, 2.6)
    out += ports.blades(m, ix, iz, y - 6.5)
    lx, lz = LEAD

    def line(x0, x1, za, zb, tone="void"):
        out.append(geo.box("line", (x1 - x0, 0.1, zb - za), ((x0 + x1) / 2, y + 0.02, za), m[tone], 0))

    a, c = lx - 21.5, lx + 26.5  # split cover, 48 wide
    line(a, a + 0.6, z0, lz + 1.4)
    line(c - 0.6, c, z0, lz + 1.4)
    line(a, a + 2.6, lz, lz + 1.8)
    line(c - 2.6, c, lz, lz + 1.8)
    line(a + 9, c - 9, lz - 0.6, lz + 0.3)
    line(a + 8, a + 10, lz - 2, lz + 0.3)
    line(c - 10, c - 8, lz - 2, lz + 0.3)
    out.append(geo.cylinder("collar", 5.2, y, y + 1.2, "y", m["cable"], LEAD, 16, 0.4))
    out.append(mark(m, arts, "i_video", 6.8, (lx, y + 0.06, lz + 12), left))
    sx, sz = SOCKET
    c1 = ports.circle
    out.append(
        ports.turned(
            "socketring",
            [
                (c1(8, 24), y),
                (c1(8, 24), y + 1.2),
                (c1(7.2, 24), y + 1.8),
                (c1(5.2, 24), y + 1.8),
                (c1(4.9, 24), y + 0.3),
            ],
            m["ring"],
            sx,
            sz,
        )
    )
    out.append(ports.plate("d_din8", c1(4.9, 24), sx, sz, y + 0.3, m["print"], arts["din8"][0], (9.6, 9.6)))
    for s in (-1, 1):
        out += screw(m, sx + s * 12, sz, y, 2.2, "black")
    out.append(geo.cylinder("holeplug", 5.5, y, y + 1.0, "y", m["hole"], (sx - 3, sz + 12.6), 18, 0.4))
    wx, wz = SWITCH
    line(wx - 2.25, wx + 2.25, wz - 3.75, wz + 3.75)
    out.append(geo.box("slider", (3.4, 1.0, 2.6), (wx - 0.2, y + 0.3, wz + 0.4), m["black"], 0.3, 1))
    for n, z in (("o_2k", wz + 3.0), ("o_75", wz - 3.6)):
        out.append(mark(m, arts, n, 3.8, (wx + 8.6, y + 0.06, z), left))
    out.append(rounded(m, arts, "sticker", *STICKER, 1.2, (lx + 37, y + 0.08, 209.0), left, (0, 0, 1)))
    return out


def rear(m, arts):
    b, _z0, z1 = BAY
    out = [cover(m), *panel(m, arts)]
    for i in range(41):  # comb under the lintel
        out.append(geo.box("tooth", (2.9, 5.0, 7.4), (-122 + 6.1 * i, REAR - 3.1, z1 - 7.2), m["paint"], 0))
    out.append(
        geo.loft(
            "seam",
            [geo.xz(geo.rrect(W - 3.4, H - 3.4, 10, 3, 0, LOW + H / 2), y) for y in (SEAM - 1, SEAM + 1.4)],
            m["gap"],
            False,
            False,
        )
    )
    out.append(rounded(m, arts, "label", *LABEL, 3.4, (0, REAR - 0.9, LABEL_Z), (-1, 0, 0), (0, 0, 1)))
    for s in (-1, 1):
        out += screw(m, s * 224.6, 362, LIP - 0.4, 4.2)
    return out


def far_loops():
    """The cover for the far version, as rings that go on from those of the front."""
    return [ring(y, r, 1, 3) for y, r in ((LIP, 12), (SWEEP, 11), (REAR, 8))]


def far_bay(body, g):
    """Opening of the connector panel and the gap between the legs."""
    b, z0, z1 = BAY
    for y, za, zb in ((PANEL, z0, z1), (46.0, z0 - 117, z0 - 7)):
        geo.cut(body, [geo.box("s", (2 * b, 300, zb - za), (0, y + 150, za), None, 0)], g)


__all__ = ["far_bay", "far_loops", "rear"]
