"""Mechanical parts inside the Spectravideo SVI-738: posts and screws of the case, back of the keyboard, disk drive with its brackets
and leads, cartridge frame, clamps of the handle. In the machine's own frame, as svi738_case.py. Places: svi738_layout.py; sources:
svi738.sources.md, "Inside"."""

import math

import geo
import pipeline as pl
from bits import Kit
from machines import svi738_case as case
from machines import svi738_layout as lay

ZB = lay.ZB
CASE_SCREWS = [(x, y) for y in (11.0, 285.0) for x in (-168.0, 0.0, 168.0)]
FLOOR = case.FLAT + case.WALL
KB_LOW, KB_TOP = -14.6, -13.0  # the keyboard's circuit board, from the deck


def tapped(m, x, y, z0, z1, r, down=True):
    """Post with the hole of its screw in the lower or the upper end."""
    e = z0 if down else z1
    return [
        geo.cylinder("post", r, z0, z1, "z", m["case"], (x, y), 16),
        geo.cylinder("hole", r * 0.42, e - 0.03, e + 0.03, "z", m["void"], (x, y), 10),
    ]


def upper_posts(m):
    """Six posts for the case screws, ten for the keyboard: ESTIMATE."""
    out = []
    for x, y in CASE_SCREWS:
        out += tapped(m, x, y, case.seam(y) + 1.0, (case.deck(y) if y < 100 else case.REAR_TOP) - 2.2, 3.4)
    for x, y in lay.KB_SCREWS:
        out += tapped(m, x, y, case.deck(y) + KB_TOP + 0.2, case.deck(y) - 2.2, 2.3)
    return out


def lower_posts(m):
    out = []
    for x, y in CASE_SCREWS:
        z = case.under(y) + case.WALL - 0.4 if y < 100 else 28.6
        out += tapped(m, x, y, z, case.seam(y) - 0.2, 3.6, False)
    for x, y in [*lay.BOARD_SCREWS, *lay.DRIVE_SCREWS, *lay.PSU_SCREWS]:
        out += tapped(m, x, y, FLOOR - 0.3, lay.Z0 - 0.1, 2.5, False)
    for x in (-140.0, -60.0, 20.0, 100.0):  # ribs that stiffen the floor
        out.append(geo.box("rib", (1.6, 180, 1.0), (x, 160, FLOOR - 0.1), m["case"], 0))
    return out


def pocket(m, base):
    """The side wall is thin behind the joystick and tape sockets, so the board can come up: ESTIMATE."""
    body = next(o for o in base if o.name.split(".")[0] == "tray")
    tool = geo.box("t", (20, 105, 40), (173.95, 89.0, 9.5), None, 0)
    geo.cut(body, [tool], m["case"])


def shanks(m, uv):
    """Threads of the six self-tapping case screws."""
    k = Kit(uv)
    for x, y in CASE_SCREWS:
        z, ln = (case.under(y) + 0.6, 17.0) if y < 100 else (29.0, 15.0)
        k.at(x, y, z).tube([(1.5 if i % 2 else 1.2, i * ln / 11) for i in range(11)] + [(0.3, ln)], "steel", "z", 6)
    return k.make("bits_caseshanks", m["tinbits"])


# --- keyboard ----------------------------------------------------------------------------------


def keyboard_back(m, uv):
    """Red-brown circuit board under the keys, a dark frame with the switches between the two, crimped end of the film."""
    x0, x1, y0, y1 = lay.KB
    ob = case.slab(
        "bits_kbboard", geo.rrect(x1 - x0, y1 - y0, 1.5, 2, (x0 + x1) / 2, (y0 + y1) / 2), KB_LOW, KB_TOP, m["bits"]
    )
    ob.data.materials.append(m["kbback"])
    at = pl.layer(ob.data, "art").data
    for f in ob.data.polygons:
        f.use_smooth = False
        f.material_index = 1 if f.normal.z < -0.5 else 0
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            at[li].uv = ((c.x - x0) / (x1 - x0), (c.y - y0) / (y1 - y0)) if f.material_index else uv["keyphen"]
    frame = case.slab("bits_kbframe", case.inset(case.WELL, 0.9), KB_TOP, -10.4, m["bits"])
    for d in pl.layer(frame.data, "art").data:
        d.uv = uv["dark"]
    k = Kit(uv)
    x, _, n = lay.J16
    y = 24.0
    k.at(x, y, case.deck(y) + KB_LOW, 0, 0, case.ANG).box(n * 2.54 + 1, 3.0, 1.6, "nylon", z=-1.6, floor=True)
    for i in range(9):
        k.at(x + (i - 4) * 6.4, y + 2.6, case.deck(y + 2.6) + KB_LOW, 0, 0, case.ANG).box(
            6.8, 3.4, 1.0, "glue", z=-1.0, floor=True
        )
    return [ob, frame, k.make("bits_kbfilm", m["bits"])]


def keyboard_screws(m, uv):
    k = Kit(uv)
    for x, y in lay.KB_SCREWS:
        k.at(x, y, case.deck(y) + KB_LOW, 0, 180 + 0.0, -case.ANG)
        k.tube([(3.0, 0.05), (3.0, 0.8), (2.4, 1.6), (0.9, 2.0)], "steel", "z", 14)
        for w, d in ((3.2, 0.7), (0.7, 3.2)):
            k.box(w, d, 0.05, "black", z=1.98)
        k.tube([(0.3, -9.0), *((1.3 if i % 2 else 1.0, -8.0 + i * 1.1) for i in range(8))], "steel", "z", 6)
    return k.make("bits_kbscrews", m["tinbits"])


# --- disk drive ----------------------------------------------------------------------------------


def slots(k, x, y0, ln, z, r=1.35):
    """One of the rounded slots of the drive's cover."""
    pts = [(x + r * math.cos(math.pi * i / 6), y0 + ln - r + r * math.sin(math.pi * i / 6), z) for i in range(7)]
    pts += [(x - r * math.cos(math.pi * i / 6), y0 + r - r * math.sin(math.pi * i / 6), z) for i in range(7)]
    n = k._add(pts)
    k.poly(list(range(n, n + len(pts))), "void")


def drive_body(m, uv):
    """Steel box behind the closed machine's drive front, on its two brackets. Underside and mechanism: ESTIMATE, left plain."""
    x0, x1, y0, y1, z0, z1 = lay.DRIVE
    cx, cy, w, d = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    k = Kit(uv)
    k.at(cx, cy, 0).box(w, d, z1 - z0 - 1.2, "tin", z=z0, floor=True)  # frame
    k.box(w + 0.6, d + 0.6, 1.2, "steel", z=z1 - 1.2, taper=0.5, floor=True)  # cover, folded down along three sides
    for s in (-1, 1):
        k.box(w - 8, 0.5, 11.0, "steel", y=s * (d / 2 + 0.05), z=z1 - 12.2, floor=True)
    k.box(0.5, d - 6, 11.0, "steel", x=-w / 2 - 0.05, z=z1 - 12.2, floor=True)
    k.at()
    for y, ln, cols in lay.VENTS:
        for i in cols:
            slots(k, lay.VENT_X + i * lay.VENT_PITCH + (1.0 if i > 13 else 0), y, ln, z1 + 0.04)
    k.at(99.7, 204.0, z1 + 0.04).tube([(3.0, 0), (3.0, 0.02)], "void", "z", 14)
    for y in (y0 + 7, y1 - 7):
        k.at(x0 + 4.4, y, z1 + 0.04).tube([(1.7, 0), (1.7, 0.02)], "void", "z", 10)
    k.at(cx - 10, cy, z0).box(w - 40, d - 16, 0.8, "steel", z=-0.8, floor=True)
    # brackets with their rubber rings and feet
    for s, y, (xa, xb), tabs, feet in (
        (-1, 146.2, (76.0, 171.0), (100.0, 153.0), lay.DRIVE_SCREWS[:2]),
        (1, 256.4, (74.0, 166.0), (96.0, 150.0), lay.DRIVE_SCREWS[2:]),
    ):
        edge = y0 if s < 0 else y1
        k.at((xa + xb) / 2, y, 0).box(xb - xa, 1.0, 13.6, "brass", z=23.0, floor=True)
        k.at((tabs[0] + tabs[1]) / 2, y, 0).box(tabs[1] - tabs[0] - 15, 0.05, 2.0, "void", y=s * 0.52, z=28.4)
        for x in tabs:
            k.at(x, 0, 30.0).tube([(5.6, min(edge, y) - 0.6), (5.6, max(edge, y) + 0.6)], "rubber", "y", 14)
            k.tube(
                [(2.6, y + s * 0.7), (2.6, y + s * 1.7)] if s > 0 else [(2.6, y - 1.7), (2.6, y - 0.7)],
                "steel",
                "y",
                12,
            )
        for x, yf in feet:
            k.at(x, (y + yf + s * 4.2) / 2, ZB).box(10.0, abs(yf + s * 4.2 - y) + 1.0, 1.0, "brass", z=0.05, floor=True)
            k.at(x, y, ZB).box(10.0, 1.0, 14.0, "brass", z=1.0, floor=True)
    # sockets on the rear end of the drive, which looks to the left in this machine
    k.at(x0 - 3.0, 220.0, 0).box(6.0, 47.0, 8.4, "black", z=29.4, floor=True)
    k.at(x0 - 2.6, 248.6, 0).box(5.2, 9.0, 7.0, "nylon", z=30.0, floor=True)
    return k.make("bits_drive", m["tinbits"])


def drive_cable(m, uv, rects):
    """Grey ribbon with 34 wires and the power lead, both with their plugs."""
    k = Kit(uv, rects)
    x8, y8 = lay.J8
    half, ya, yb = 21.6, 220.0, y8
    k.at(x8, y8, 0).box(6.4, 45.6, 9.6, "black", z=ZB + 2.6, floor=True)
    k.box(5.4, 45.6, 2.6, "black", z=ZB + 12.4, floor=True)
    k.at(19.4, ya, 0).box(5.8, 45.6, 6.6, "black", z=30.4, floor=True)
    way = [
        (17.0, 33.8),
        (13.0, 36.6),
        (7.0, 38.0),
        (0.6, 36.8),
        (-3.0, 32.6),
        (-2.6, 28.4),
        (0.6, 26.0),
        (3.4, 24.6),
        (4.0, 22.8),
    ]
    u0, v0, u1, v1 = rects["ribbon"][0]
    vm, n = (v0 + v1) / 2, len(way) - 1
    for side in (0.0, 0.5):
        for i in range(n):
            q = []
            for j in (i, i + 1):
                a, b = way[max(j - 1, 0)], way[min(j + 1, n)]
                ln = math.hypot(b[0] - a[0], b[1] - a[1])
                nx, nz = -(b[1] - a[1]) / ln * side, (b[0] - a[0]) / ln * side
                yc = ya + (yb - ya) * j / n
                q += [(way[j][0] + nx, yc - half, way[j][1] + nz), (way[j][0] + nx, yc + half, way[j][1] + nz)]
            idx, t = [0, 1, 3, 2], [(u0, vm), (u1, vm), (u1, vm), (u0, vm)]
            if side:
                idx, t = idx[::-1], t[::-1]
            k.at()
            b0 = k._add(q)
            k.poly([b0 + c for c in idx], t)
    x7, y7 = lay.J7
    k.at(x7, y7, ZB).box(3.6, 11.2, 7.6, "nylon", z=2.0, floor=True)
    k.at(20.6, 248.6, 0).box(5.2, 10.4, 7.8, "nylon", z=29.6, floor=True)
    obs = [k.make("bits_ribbon", m["bits"])]
    for i, c in enumerate(("wred", "black", "black", "worange")):
        y = 245.0 + 2.4 * i
        pts = [
            (19.0, y, 33.6),
            (13.0, y - 0.6, 37.0),
            (6.0, 238.0 + 2.0 * i, 42.0),
            (-4.0, 226.0 + 1.6 * i, 39.0),
            (-12.5, 212.0 + 1.8 * i, 28.0),
            (x7, y7 - 3.8 + 2.54 * i, 20.0),
            (x7, y7 - 3.8 + 2.54 * i, ZB + 8.0),
        ]
        obs.append(geo.tube("lead", pts, 0.8, m[c], 6, 4))
    return obs


# --- cartridge frame, clamps ------------------------------------------------------------------------


def cartridge_frame(m, uv):
    """Plastic frame that leads a cartridge down to its socket, which stands to the right of its middle."""
    x, y, w, d, top = lay.FRAME
    c = m["case"]
    ob = geo.box("frame", (w, d, top - ZB - 0.3), (x, y, ZB + 0.3), c, 0.8, 1)
    geo.cut(ob, [geo.box("t", (w - 4, d - 4, 9), (x, y, ZB - 1), None, 0)], c)
    geo.cut(
        ob,
        [
            geo.hull(
                "t",
                [(x + a, y + b, 18.6) for a, b in ((-56.6, -10.6), (56.6, -10.6), (56.6, 10.6), (-56.6, 10.6))],
                [(x + a, y + b, 56.0) for a, b in ((-57.4, -11.4), (57.4, -11.4), (57.4, 11.4), (-57.4, 11.4))],
                None,
            )
        ],
        c,
    )
    geo.cut(ob, [geo.box("t", (lay.SLOT[2] * 2.54 + 13.6, 10.4, 30), (lay.SLOT[0], y, 10), None, 0)], c)
    k = Kit(uv)
    for sx, sy in lay.FRAME_SCREWS:
        k.at(sx, sy, 18.6).screw(2.7, 0, 1.6)
    return [
        ob,
        geo.cylinder("post", 2.6, 18.4, 31.0, "z", c, lay.FRAME_POST, 14, 0.4),
        k.make("bits_framescrews", m["tinbits"]),
    ]


def handle_clamps(m, uv):
    """Cream plates over the two arms of the handle, two screws each."""
    out, k = [], Kit(uv)
    for s in (-1, 1):
        a, b = sorted((s * 169.7, s * 180.2))
        plate = geo.box("clamp", (b - a, 59.0, 2.6), ((a + b) / 2, 241.5, 21.4), m["case"], 0.5, 1)
        geo.cut(plate, [geo.box("t", (3.4, 17.0, 8), (s * 176.4, 242.0, 18), None, 0)], m["case"])
        a, b = sorted((s * 169.7, s * 172.0))
        out += [plate, geo.box("clamp", (b - a, 59.0, 16.4), ((a + b) / 2, 241.5, FLOOR + 0.05), m["case"], 0)]
        for x, y in ((175.5, 259.3), (175.8, 224.0)):
            k.at(s * x, y, 24.0).screw(2.7, 0, 1.6)
    return [*out, k.make("bits_clampscrews", m["tinbits"])]
