"""Logic board of the Quadra 800 with everything on it, its plastic guard, the 68040, the heat sink and the battery.
Places: quadra800_layout.py. The board stands on the right of the case, its parts facing left (-x)."""

import geo
from machines import quadra800_case as case
from machines import quadra800_layout as lay
from machines import quadra800_rear as rear
from machines.ibm5160_boards import Kit

BOARD = ((0, 0, -1), (-1, 0, 0), (0, 1, 0))  # own x runs to the front, own y up, own z out of the board to the left


def kit(arts):
    return Kit(arts["in"], (lay.X, lay.Y + lay.W, lay.Z), BOARD)


def mid(box):
    """(u0, v0, u1, v1) -> middle and size in the board's own frame."""
    u0, v0, u1, v1 = box
    return lay.W - (u0 + u1) / 2, (v0 + v1) / 2 * lay.SV, u1 - u0, v1 - v0


def sheet(k):
    """The board itself, 1.6 mm, printed on both sides."""
    pts = [(lay.W - u, v * lay.SV) for u, v in reversed(lay.OUTLINE)]
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1], strict=True)) < 0:
        pts.reverse()
    h = lay.H * lay.SV
    for z, name in ((0.0, "board"), (-1.6, "board_b")):
        k.at()
        n = k._add([(x, y, z) for x, y in pts])
        u0, v0, u1, v1 = k.rects[name][0]
        uv = [(u0 + (u1 - u0) * (x / lay.W if z == 0 else 1 - x / lay.W), v0 + (v1 - v0) * y / h) for x, y in pts]
        idx = list(range(n, n + len(pts)))
        k.poly(idx if z == 0 else idx[::-1], uv if z == 0 else uv[::-1])
    for i, (x, y) in enumerate(pts):
        x1, y1 = pts[(i + 1) % len(pts)]
        n = k._add([(x, y, -1.6), (x1, y1, -1.6), (x1, y1, 0), (x, y, 0)])
        k.poly([n, n + 1, n + 2, n + 3], "edge")


def chips(k):
    for c in lay.CHIPS:
        x, y, w, d = mid(c[1:5])
        h, nu, nv = c[5:8]
        k.at(x, y)
        k.box(w, d, h - 0.35, "body", z=0.35, top="ic:" + c[0], taper=0.25)
        z = h * 0.45
        for n, side in ((nu, 0), (nv, 1)):  # feet: one sloping strip a side, its pins drawn
            if not n:
                continue
            ln, half = (d, w / 2) if side == 0 else (w, d / 2)
            p = min(1.27, (ln - 0.8) / max(n - 1, 1)) * n / 2
            for s in (-1, 1):
                rows = ((half - 0.15, z), (half + 0.6, z), (half + 1.0, 0.12), (half + 1.9, 0.05))
                u0, v0, u1, v1 = k.rects[f"pins{n}"][0]
                vm = (v0 + v1) / 2
                for (r0, z0), (r1, z1) in zip(rows, rows[1:], strict=False):
                    a, b = (-p * s, p * s)
                    q = (
                        [(s * r0, a, z0), (s * r1, a, z1), (s * r1, b, z1), (s * r0, b, z0)]
                        if side == 0
                        else [(-a, s * r0, z0), (-a, s * r1, z1), (-b, s * r1, z1), (-b, s * r0, z0)]
                    )
                    m = k._add(q)
                    k.poly([m, m + 1, m + 2, m + 3], [(u0, vm), (u0, vm), (u1, vm), (u1, vm)])


def simms(k):
    for name, u0, v0, u1, v1, up, _key in lay.SIMMS:
        x, y, w, d = mid((u0, v0, u1, v1))
        ln, wide = (d, w) if up else (w, d)
        k.at(x, y, 0, 90 if up else 180)
        k.box(ln - 9, wide, 9.4, "simm", z=0.4)
        k.label("simm" + name.rstrip("01234"), ln, wide, z=9.84)
        for s in (-1, 1):  # end posts with their spring latches
            k.box(4.6, wide, 9.4, "simmdark", s * (ln / 2 - 2.3), 0, 0.4)
            k.box(3.2, wide * 0.34, 6.0, "simmdark", s * (ln / 2 - 2.4), -wide * 0.3, 9.8)
            k.box(0.5, wide * 0.5, 8.0, "pin", s * (ln / 2 - 0.6), wide * 0.1, 8.0)
            k.box(3.4, 0.5, 0.6, "pin", s * (ln / 2 - 2.2), wide * 0.32, 14.6)


def sockets(k):
    for b in lay.NUBUS:
        x, y, w, d = mid(b)
        k.at(x, y).box(w, d, 2.6, "nubus", z=0.2)
        k.box(w - 11.4, d - 0.8, 8.4, "nubus", z=2.8)
        k.label("nubus", w, d, z=2.86)
        u0, v0, u1, v1 = k.rects["nubus"][0]  # the raised middle shows the middle of the same picture
        f = 5.7 / w
        a, b2 = (w - 11.4) / 2, (d - 0.8) / 2
        k.quad(
            [(-a, -b2, 11.24), (a, -b2, 11.24), (a, b2, 11.24), (-a, b2, 11.24)],
            (u0 + (u1 - u0) * f, v0 + (v1 - v0) * 0.04, u1 - (u1 - u0) * f, v1 - (v1 - v0) * 0.04),
        )
        for i in range(9):  # keys along the wall
            k.box(4.4, 0.5, 6.4, "molex", -a + 7 + i * (2 * a - 14) / 8, b2 + 0.2, 2.8)
    x, y, w, d = mid(lay.PDS)
    k.at(x, y).box(w, d, 9.6, "simmdark", z=0.2)
    k.label("pds", w, d, z=9.84)
    x, y, w, d = mid(lay.CPU)
    k.at(x, y).box(w, d, 3.6, "simmdark", z=0.2)
    k.label("pga", 45.6, 46.2, z=3.84)
    for box, n, h in ((lay.FLOPPY, 10, 9.0), (lay.SCSI, 25, 9.0)):
        x, y, w, d = mid(box)
        k.at(x, y).box(w, d, 1.6, "simmdark", z=0.2)
        for s in (-1, 1):
            k.box(1.1, d, h - 1.6, "simmdark", s * (w / 2 - 0.55), 0, 1.8)
            k.box(w - 2.2, 1.1, h - 1.6, "simmdark", 0, s * (d / 2 - 0.55), 1.8)
        for i in range(n):
            for s in (-1.27, 1.27):
                k.box(0.64, 0.64, 6.2, "gold", s, (i - (n - 1) / 2) * 2.54, 1.8)
    for box, n in ((lay.POWER10, 5), (lay.POWER4, 2)):
        x, y, w, d = mid(box)
        k.at(x, y).box(w - 1.2 if n == 5 else w, 11.6, 12.6, "molex", z=0.2, top=f"molex{n}")
        k.box(6.0, 2.0, 9.0, "molex", 0, 6.4, 3.0)
        for s in (-1, 1):
            k.box(2.4, 5, 2.2, "molex", s * (w / 2 + 0.8), 1.5, 0.2)
    x, y, w, d = mid(lay.AUDIO)
    k.at(x, y).box(w, d, 6.4, "molex", z=0.2)
    for i in range(4):
        k.box(1.5, 2.2, 0.1, "black", (i - 1.5) * 2.6, 0, 6.6)
    x, y, w, d = mid(lay.LEDPINS)  # five black pin blocks bent over towards the board's upper edge
    for i in range(5):
        k.at(x + (i - 2) * 2.7, y).box(2.4, 8.6, 2.6, "capblack", 0, 1.6, 1.0)
        k.wire([(0, -2.8, 2.3), (0, -4.0, 2.2), (0, -4.8, 0)], 0.35)
    x, y, w, d = mid(lay.SPEAKERPINS)
    k.at(x, y, 0, 10)
    for s in (-1.3, 1.3):
        k.box(2.3, 6.4, 2.6, "tantgrey", s, 0.6, 1.0)
        k.wire([(s, -2.6, 2.2), (s, -3.6, 2.2), (s, -4.2, 0)], 0.35)


def smalls(k):
    for col, u, v, a, b, h in lay.SMALL:
        x, y = lay.W - u, v * lay.SV
        k.at(x, y)
        if col == "crystal":
            k.box(a, b, h, col, z=0.3, taper=0.5)
        elif col in ("resist", "orange"):
            k.box(a, b, h, col, z=0.1)
            if col == "orange":
                for s in (-1, 1):
                    k.quad([(-a / 2 + 0.6, s * (b / 2 + (1.4 if s < 0 else 0)) - (0 if s < 0 else 0), 0.3), (a / 2 - 0.6, s * (b / 2 + (1.4 if s < 0 else 0)), 0.3), (a / 2 - 0.6, s * b / 2 + (1.4 if s > 0 else 0), 0.3), (-a / 2 + 0.6, s * b / 2 + (1.4 if s > 0 else 0), 0.3)], "pins8")  # fmt: skip
        else:
            k.box(a, b, h, col, z=0.15, taper=0.2)
            for s in (-1, 1):  # bright end caps
                if a >= b:
                    k.box(0.7, b * 0.6, h * 0.7, "pin", s * a / 2, 0, 0.1)
                else:
                    k.box(a * 0.6, 0.7, h * 0.7, "pin", 0, s * b / 2, 0.1)
    for b in lay.COILS:  # common-mode chokes: bright wire round a black core
        x, y, w, d = mid(b)
        k.at(x, y).box(w, d, 5.4, "simmdark", z=0.2)
        for i in range(5):
            k.box(w * 0.66, d / 9, 0.5, "tantgrey" if i % 2 else "clip", 0, (i - 2) * d / 5.6, 5.4)


def rears(k):
    for kind, u0, u1, v, w, h in lay.REAR:
        zc = lay.Z + v * lay.SV
        port = {
            "jack": ("mic", "speaker"),
            "din": ("adb2", "adb", "modem", "printer"),
            "aaui": ("ether",),
            "dsub": ("scsi", "video"),
            "power": ("power",),
        }[kind]
        zc = min(
            (case.Z0 + rear.PORTS[p] for p in port), key=lambda q: abs(q - zc)
        )  # the closed panel has the last word
        k.at(lay.W - (u0 + u1) / 2, zc - lay.Z)
        ln = u1 - u0
        if kind == "din":  # white label or tin on top of a shielded block
            k.box(ln, w, h, "din", z=0.2)
            k.box(ln * 0.55, w - 0.4, 0.2, "white", ln * 0.18, 0, h + 0.2)
            k.box(3.4, w * 0.8, h * 0.5, "simmdark", ln / 2 + 1.6, 0, 0.2)
        elif kind == "jack":
            k.box(ln * 0.38, w, h, "simmdark", ln * 0.31, 0, 0.2)
            k.box(ln * 0.62, w - 1, h - 0.6, "jack", -ln * 0.19, 0, 0.2)
        elif kind == "dsub":
            k.box(ln - 3, w, h - 1.6, "simmdark", 1.5, 0, 0.2)
            k.box(3, w + 6, h, "simmdark", -ln / 2 + 1.5, 0, 0.2)
            n = 13 if w > 40 else 8
            for i in range(n):
                k.box(3.4, 0.8, 0.8, "pin", ln / 2 + 1.4, (i - (n - 1) / 2) * 2.76, 3.0)
            for s in (-1, 1):
                k.box(6, 3, h - 5, "pin", 1.5, s * (w / 2 + 1.6), 0.2)
        elif kind == "aaui":
            k.box(ln - 2, w - 3, h, "simmdark", 1, 0, 0.2)
            for i in range(7):
                k.box(5, 0.7, 0.5, "copper", 0.6, (i - 3) * 2.2, h + 0.2)
        else:  # power switch with the spring and the rod of its button
            k.box(ln, w, h, "simmdark", z=0.2)
            k.box(ln - 6, w - 2, 1.0, "black", 1, 0, h + 0.2)
            zz = lay.X - rear.CX
            k.at(lay.W - u1, zc - lay.Z, zz).tube([(1.9, 0.2), (1.9, -8.2)], "pin", "x", 10)
            for i in range(4):
                k.tube([(2.7, -0.6 - i * 1.7), (2.7, -1.3 - i * 1.7)], "tantgrey", "x", 10)
    for b in lay.SWITCHES:  # their plungers point to the front of the case
        x, y, w, d = mid(b)
        k.at(x, y).box(w * 0.55, d, 5.8, "simmdark", w * 0.06, 0, 0.2)
        k.box(w * 0.4, d * 0.5, 7.4, "simmdark", -w * 0.26, 0, 0.2)
        k.box(3.0, 4.4, 4.0, "simmdark", w * 0.4, 0, 1.2)
        for s in (-1, 1):
            k.box(w * 0.5, 0.9, 0.5, "gilt", w * 0.12, s * d * 0.24, 6.1)
    x, y, w, d = mid(lay.BATTERY)  # holder: two black ends with spring contacts
    for s in (-1, 1):
        k.at(x, y + s * (d / 2 - 2.8)).box(15, 5.6, 10.0, "simmdark", z=0.2)
        k.box(8, 0.5, 9.0, "pin", 0, -s * 3.0, 1.0)
        for t in (-1, 1):
            k.box(4.0, 6.4, 3.2, "simmdark", t * 5.4, 0, 10.2)


def main_board(m, arts):
    k = kit(arts)
    sheet(k)
    chips(k)
    simms(k)
    sockets(k)
    smalls(k)
    rears(k)
    return k.make("bits_logicboard", m["inside"])


def cell(m, arts):
    """Half-AA lithium cell between the two contacts."""
    k = kit(arts)
    x, y, _w, _d = mid(lay.BATTERY)
    k.at(x, y, 8.4)
    k.tube(
        [
            (6.6, -12.6, "pin"),
            (7.2, -12.2),
            (7.2, 11.4, "pin"),
            (6.6, 12.2, "pin"),
            (2.6, 12.3, "pin"),
            (2.6, 13.4, "pin"),
        ],
        "battery",
        "y",
        20,
        "l_battery",
    )
    return k.make("bits_battery", m["inside"])


def processor(m, arts):
    k = kit(arts)
    x, y, _w, _d = mid(lay.CPU)
    k.at(x, y).box(45.6, 45.8, 2.6, "ceramic", z=4.9, top="cpu")
    k.quad([(22.8, -22.9, 4.88), (-22.8, -22.9, 4.88), (-22.8, 22.9, 4.88), (22.8, 22.9, 4.88)], "cpu_b")
    for i in range(18):
        for j in range(18):
            if min(i, j, 17 - i, 17 - j) == 0 or (min(i, j, 17 - i, 17 - j) < 4 and (i + j) % 3 == 0):
                k.box(0.5, 0.5, 3.0, "gold", (i - 8.5) * 2.54, (j - 8.5) * 2.54, 1.9)
    return k.make("bits_cpu", m["inside"])


def heat_sink(m, arts):
    """Black pin-fin sink, 10 x 16 fins, with the pale clip bars that show between them."""
    k = kit(arts)
    x, y, w, d = mid(lay.CPU)
    k.at(x, y, 7.6).box(w, d, 2.2, "sink", floor=True)
    nx, ny = 10, 16
    for i in range(nx):
        for j in range(ny):
            k.box(2.6, 1.7, 10.2, "sink", (i - (nx - 1) / 2) * w / nx, (j - (ny - 1) / 2) * d / ny, 2.2, taper=0.12)
    for u in (140.4, 144.6, 148.6, 164.9, 168.7, 172.6):  # read off the photo
        k.box(1.1, d + 1.6, 3.0, "clip", (lay.CPU[0] + lay.CPU[2]) / 2 - u, 0, 9.8)
    k.box(33.4, 1.1, 2.4, "clip", (lay.CPU[0] + lay.CPU[2]) / 2 - 156.5, 0, 9.9)
    return k.make("bits_heatsink", m["inside"])


GX = (82.4, 91.4)


def guard(m):
    """Plastic frame outside the board: four windows, a rib along the rear, finger tabs in front, a clip on top."""
    y = lambda u: lay.Y + u  # noqa: E731
    z = lambda v: lay.Z + v * lay.SV  # noqa: E731
    k = m["frame"]

    def bar(u0, u1, v0, v1, d=0.0):
        size = (GX[1] - GX[0] - d, u1 - u0, (v1 - v0) * lay.SV)
        return geo.box("guard", size, ((GX[0] + GX[1] - d) / 2, (y(u0) + y(u1)) / 2, z(v0)), k, 0)

    out = [
        bar(-1, 244, 250, 270),
        bar(128, 143, 34, 250),
        bar(-1, 128, 131, 148),
        bar(143, 244, 131, 148),
        bar(-1, 244, 20, 34),
        bar(240, 244, 34, 131),
        bar(240, 244, 148, 250),
    ]
    out += [bar(-1, 6, 34, 131), bar(-1, 6, 148, 250)]
    for u0, v0, v1, h0, h1 in (
        (-19, 224, 269, 226, 244),
        (-23, 173, 224, 189, 206),
        (-17, 101, 131, 0, 0),
        (-18, 148, 173, 0, 0),
        (-13, 76, 101, 81, 97),
        (-9, 48, 76, 54, 71),
    ):
        if h0:  # finger tabs in front, each with its square hole
            out += [bar(u0, u0 + 4, v0, v1), bar(u0 + 4, -1, v0, h0), bar(u0 + 4, -1, h1, v1)]
        else:
            out.append(bar(u0, -1, v0, v1))
    for a, b, c, d in (
        (6, 128, 148, 250),
        (143, 240, 148, 250),
        (6, 128, 34, 131),
        (143, 240, 34, 131),
    ):  # step round each window
        out += [
            bar(a, a + 3, c, d, 2.4),
            bar(b - 3, b, c, d, 2.4),
            bar(a + 3, b - 3, c, c + 3, 2.4),
            bar(a + 3, b - 3, d - 3, d, 2.4),
        ]
    k = m["frame"]
    out += [
        geo.box("guardrib", (6.6, 26, 245), (86.0, y(257), z(20)), k, 0.6, 1),
        geo.box("guardrib", (4.4, 3.2, 245), (93.2, y(246), z(20)), k, 0.5, 1),
    ]
    out += [
        geo.box("guardclip", (8, 11, 17), (86, y(38), z(262)), k, 0.8, 1),
        geo.box("guardclip", (13, 7, 5), (86, y(38), z(274)), k, 0.8, 1),
        geo.box("guardclip", (7, 15, 3), (86, y(211), z(266)), k, 0.5, 1),
    ]

    # low ribs and steps on the outer face
    def rib(u0, u1, v0, v1, h=0.9):
        size = (h + 0.2, u1 - u0, (v1 - v0) * lay.SV)
        return geo.box("guardrib", size, (GX[1] + (h - 0.2) / 2, (y(u0) + y(u1)) / 2, z(v0)), k, 0)

    out += [rib(4, 240, v, v + 1.4) for v in (253, 265.6, 22.4, 30)]
    out += [rib(u, u + 1.4, 36, 129) for u in (130.4, 139.2)] + [rib(u, u + 1.4, 180, 248) for u in (130.4, 139.2)]
    out += [rib(u, u + 1.4, 254.4, 265.6) for u in (30, 70, 110, 160, 200)]
    out += [rib(u, u + 9, 136, 143, 1.4) for u in (20, 100, 170, 222)]
    out.append(geo.cylinder("guardboss", 7.0, GX[1] - 1.0, GX[1] + 0.2, "x", k, (y(141.5), z(171)), 24, 0.6))
    return out


def guard_screw(m):
    y, z = lay.at(141.5, 171)
    return [
        geo.cylinder("gscrew", 3.6, GX[1] - 0.4, GX[1] + 1.6, "x", m["steel"], (y, z), 18, 0.5),
        geo.cylinder("gscrew", 1.7, 63, GX[1], "x", m["steel"], (y, z), 10),
    ]


def actuator(m):
    """Bracket between the two buttons in the front and the switches on the board."""
    k = m["frame"]
    out = []
    for zz in (case.BUT_R[1], case.BUT_I[1]):
        out.append(geo.box("actuator", (5, 42, 6), (79, 45, zz - 3), k, 0.6, 1))
        out.append(geo.box("actuator", (8, 3, 9), (79, 66.4, zz - 4.5), k, 0.5, 1))
    out += [
        geo.box("actuator", (3.4, 9, 42), (79, 35, 36), k, 0.5, 1),
        geo.box("actuator", (9, 3, 14), (79, 30, 50), k, 0.5, 1),
    ]
    return out
