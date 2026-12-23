"""Main board of the CBM 8032 with everything on it, its heat sink, processor, sounder and plugs. Places: cbm8032_layout.py.
Built in the measuring frame of cbm8032_case.py; `case.desk` sets the finished objects on the desk."""

import math

import bits
import geo
import pipeline as pl
from machines import cbm8032_case as case
from machines import cbm8032_inart as ia
from machines import cbm8032_layout as lay

Z = lay.ZT
KEY_WIRES = ("#e8e4d6", "#262628", "#7a4a2c", "#c8323c", "#e07a30", "#e8d24a", "#3f9b4f", "#3b62b8", "#7d56a8", "#8c8c8c",
             "#e8e4d6", "#262628", "#7a4a2c", "#c8323c", "#e07a30", "#e8d24a", "#3f9b4f", "#3b62b8", "#7d56a8", "#8c8c8c")  # fmt: skip


def at(x, y, z):
    """Point of the measuring frame on the desk."""
    return (x, y + case.Y0, z + case.FEET)


def unit(*v):
    n = math.hypot(*v)
    return tuple(c / n for c in v)


def outline():
    """Edge of the board, anticlockwise from the front left: notched right side, rear tongues with their key slits."""
    a, b, c, d = lay.NOTCH
    x0, y0, y1, slit = lay.TAPE
    pts = [(lay.X0, lay.Y0), (lay.X1, lay.Y0), (lay.X1, a), (x0, a), (x0, b), (lay.X1, b)]
    pts += [(lay.X1, slit - 0.5), (x0 + 1, slit - 0.5), (x0 + 1, slit + 0.5), (lay.X1, slit + 0.5)]
    pts += [(lay.X1, c), (x0, c), (x0, d), (lay.X1, d), (lay.X1, lay.Y1)]
    for x0, x1, first, _, slits in lay.TONGUES:
        pts += [(x1, lay.Y1), (x1, lay.REAR - 1), (x1 - 1, lay.REAR)]
        for s in slits:
            x = first - 3.96 * (s - 0.5)
            pts += [(x + 0.8, lay.REAR), (x + 0.8, lay.Y1 + 1), (x - 0.8, lay.Y1 + 1), (x - 0.8, lay.REAR)]
        pts += [(x0 + 1, lay.REAR), (x0, lay.REAR - 1), (x0, lay.Y1)]
    return [*pts, (lay.X0, lay.Y1)]


def board(m):
    ob = geo.prism("bits_board", outline(), "z", lay.ZB, lay.ZT, m["board"])
    ob.data.materials.append(m["solder"])
    art = pl.layer(ob.data, "art").data
    w, h = ia.BX1 - ia.BX0, ia.BY1 - ia.BY0
    for f in ob.data.polygons:
        f.material_index = 1 if f.normal.z < -0.5 else 0
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            art[li].uv = ((c.x - ia.BX0) / w, (c.y - ia.BY0) / h) if abs(f.normal.z) > 0.5 else (0.004, 0.5)
    return ob


def place(k, x, y, pins, wide):
    """Middle of a chip from its first pin and front row; pins along x, its print readable from the front."""
    return k.at(x + (pins / 2 - 1) * lay.P / 2, y + wide / 2, Z, -90)


def socket(k, rects, pins, wide):
    """Open chip socket: two rails with contacts and two cross bars."""
    ln = pins / 2 * 2.54
    u0, v0, u1, v1 = rects["rail"][0]
    v = v0 + (v1 - v0) * pins / 40
    for s in (-1, 1):
        x = s * (wide / 2 - 0.3)
        k.box(4.6, ln + 0.6, 3.6, "socket", x)
        k.quad(
            [(x - 2.2, -ln / 2, 3.62), (x + 2.2, -ln / 2, 3.62), (x + 2.2, ln / 2, 3.62), (x - 2.2, ln / 2, 3.62)],
            (u0, v0, u1, v),
        )
    for y in (-ln / 2 + 1, 0, ln / 2 - 1):
        k.box(wide - 3, 3 if y == 0 else 2, 3.2, "socket", 0, y)


def cpu(m, uv, rects):
    """The processor above its socket, legs at full length."""
    k = bits.Kit(uv, rects)
    x, y, n = lay.CPU
    place(k, x, y, n, 15.24)
    k.box = lambda *a, **kw: None  # Kit.dip would draw a closed socket of its own
    k.dip(n, 15.24, "cpu", socket=True)
    del k.box
    return k.make("bits_ic_cpu", m["bits"])


def soldered(m, uv, rects):
    """Chips soldered to the board, sorted into parts so that each gets its name."""
    out = {}
    for part, label, x, y, n, w in lay.CHIPS:
        k = out.setdefault(part, bits.Kit(uv, rects))
        place(k, x, y, n, w).dip(n, w, label)
    return {n: [k.make("bits_" + n, m["bits"])] for n, k in out.items()}


def lying(k, kind, x, y, t):
    k.at(x, y, Z, 90 * t)
    if kind == "teal":
        k.axial(5.6, 1.3, 12.8, "teal", n=8)
    elif kind == "yellow":
        k.axial(6.4, 1.2, 12.8, strip="yellowres", n=8)
    elif kind.startswith("res"):
        k.axial(6.3, 1.15, 12.8, strip=kind, n=8)
    elif kind == "orange2":
        k.axial(5.6, 1.4, 12.8, "orange2", n=8)
    elif kind == "bead":
        k.axial(7.4, 1.75, 10.8, "greybead", n=10)
    elif kind == "diode":
        k.axial(4.6, 1.3, 12.8, strip="diode", n=8)
    elif kind == "elec":
        k.axial(12, 2.6, 17.2, strip="elec", n=12)
    elif kind == "orange":
        k.axial(12, 2.9, 17.2, "orange", n=12)
    elif kind == "elecbig":
        k.axial(17, 3.2, 22, strip="elec", n=14)
    else:
        k.axial(13, 3.4, 22, strip="elec", n=14)


def tag(k, turn, x, y, z, h=0.0):
    """TO-220 lying on its back, tab to -y before turning."""
    k.at(x, y, z, turn)
    k.box(10.2, 15.4, 1.3, "steel2", 0, -2.4, h, floor=True)
    k.box(10.2, 8.8, 4.5, "transistor", 0, 2.4, h, taper=0.3)
    k.tube([(1.9, h + 1.31), (1.9, h + 1.34)], "black", "z", 12)
    for q in (-2.54, 0, 2.54):
        k.wire([(q, 6.6, h + 2.6), (q, 11.4, h + 2.6), (q, 13, h - 0.4)], 0.5)


def parts(m, uv, rects):
    """All else that is soldered in."""
    k = bits.Kit(uv, rects)
    for x, y, n in ((lay.CPU), *lay.SOCKETS):
        socket(place(k, x, y, n, 15.24), rects, n, 15.24)
    for label, x, y, n, w in lay.LOGIC:
        blue = label == "ls244"
        k.uv = uv | {"chip": uv["bluecer"]} if blue else uv
        place(k, x, y, n, w).dip(n, w, label)
    k.uv = uv
    for kind, x, y, t in lay.AXIAL:
        lying(k, kind, x, y, t)
    k.at()
    for x0, y0, x1, y1 in lay.JUMPERS:
        k.wire([(x0, y0, Z), (x0, y0, Z + 1), (x1, y1, Z + 1), (x1, y1, Z)], 0.3)
    for x, y, col in lay.TANTALUM:
        k.at(x, y, Z).tube(
            [(0.7, 1.5), (2.4, 3), (2.7, 5), (1.8, 7), (0.5, 7.8)], "ruby" if col == "red" else "orange2", "z", 10
        )
        for s in (-1.2, 1.2):
            k.wire([(s, 0, 2.4), (s, 0, -0.2)], 0.25)
    for x, y, n in lay.HEADERS:  # two rows of gilt pins for a memory expansion
        k.at(x, y, Z).box(5.2, n * 2.54, 2.6, "socket")
        for i in range(n):
            for s in (-1.27, 1.27):
                k.box(0.64, 0.64, 8.6, "gold", s, (i - (n - 1) / 2) * 2.54)
    for (x, y, n), p, turn in ((lay.KEYS, 2.54, 0), (lay.VIDEO, 2.54, 0), (lay.POWER, 3.96, 90)):
        k.at(x, y, Z, turn).box(n * p, 2.5 if p < 3 else 6, 2.4 if p < 3 else 3.2, "nylon")
        for i in range(n):
            k.box(0.65 if p < 3 else 1.1, 0.65 if p < 3 else 1.1, 9 if p < 3 else 12, "pin", (i - (n - 1) / 2) * p)
    x, y, d, h = lay.BIGCAN
    r = d / 2
    k.at(x, y, Z, 200).tube([(r * 0.92, 0.3), (r, 1), (r * 0.94, 2.4), (r, 3.4)], "blackcan", "z", 28)
    k.tube([(r, 3.4), (r, h - 0.8)], "blackcan", "z", 28, "elna")
    k.tube([(r, h - 0.8), (r * 0.94, h), (r * 0.86, h - 0.3, "caplid")], "blackcan", "z", 28)
    x, y, d, h = lay.SMALLCAN  # leans to the front left
    k.at(x, y, Z, 0, -14, 16).tube(
        [(d / 2, 1), (d * 0.46, 2.4), (d / 2, 3.2), (d / 2, h - 0.6), (d * 0.43, h, "caplid")], "blackcan", "z", 18
    )
    for x, y, w, d, h in lay.BLACK:
        k.at(x, y, Z).box(w, d, h, "chip", taper=0.5)
    for i in range(6):  # slots of plug J10
        k.at(lay.BLACK[2][0], lay.BLACK[2][1] + (i - 2.5) * 2.54, Z + 10).box(3.4, 1.2, 0.05, "black")
    tag(k, 0, *lay.TAB, Z, 0.4)
    for x, y in lay.FLAT:
        tag(k, -90, x, y, Z, 0.4)
        k.at(x - 5, y, Z + 1.7).screw(2.6, 0, 1.7)
    # oscillator shield: tinned box with its solder tabs
    x0, x1, y0, y1, h = lay.CAN
    k.at((x0 + x1) / 2, (y0 + y1) / 2, Z).box(x1 - x0, y1 - y0, h - 0.4, "can", z=0.4, top="shield", taper=0.3)
    for i in range(4):
        for s in (-1, 1):
            k.box(1.8, 0.5, 0.9, "black", (i - 1.5) * 9, s * (y1 - y0) / 2, h - 0.8)
    for x, y in lay.SCREWS:
        k.at(x, y, Z).screw(3.8, 0, 2.2)
    x, y = lay.POST  # nylon post whose tip shows on the board
    k.at(x, y, Z).tube([(2.6, -3), (2.6, 0.4), (2.2, 2.6), (0.7, 4.6)], "nylon", "z", 10)
    return k.make("bits_parts", m["bits"])


def sounder(m, uv):
    """Piezo disc on the front right corner: brass plate, grey ceramic, red lead to pad E1."""
    k = bits.Kit(uv)
    x, y = lay.SPEAKER
    k.at(x, y, Z).tube(
        [(14.6, 0.5), (14.6, 1.0), (10.2, 1.02, "sounder"), (10.2, 1.3, "sounder"), (9.8, 1.32, "sounder")],
        "brassring",
        "z",
        40,
    )
    k.tube([(1.6, 1.3), (1.2, 2.0), (0.4, 2.2)], "solder", "z", 10)
    k.at().wire(
        [(x, y, Z + 1.8), (x - 3, y + 8, Z + 4.5), (x - 6, y + 17, Z + 3.4), (x - 5.5, y + 22, Z)], 0.6, "ruby", 6
    )
    for a in (0.7, 2.6, 4.5):
        k.at(x + 13.6 * math.cos(a), y + 13.6 * math.sin(a), Z).tube([(2.2, 0), (2, 1.3), (0.8, 1.9)], "tan", "z", 8)
    return k.make("bits_sounder", m["bits"])


def sink(m, uv, rects):
    """Black channel over the left edge of the board; two regulators in metal cans on its floor."""
    k = bits.Kit(uv, rects)
    x0, x1, y0, y1, z, top = lay.SINK
    cx, cy, d, t = (x0 + x1) / 2, (y0 + y1) / 2, y1 - y0, 1.6
    k.at(cx, cy, 0).box(x1 - x0, d, t, "sheet", z=z, floor=True)
    for x in (x0 - cx + t / 2, x1 - cx - t / 2):
        k.box(t, d, top - z, "sheet2" if x > 0 else "sheet", x, 0, z, floor=True)
    for i, (a, b) in enumerate(
        ((-6, 30), (4, 12), (-9, 52), (3, 66), (-2, 88), (5, 100), (-4, 116))
    ):  # empty holes of the floor
        k.at(cx + a, y0 + 62 + b, z + t + 0.02).tube([(2.1 if i % 2 else 1.6, 0), (1.5, 0.01)], "black", "z", 12)
    for x, y, label in lay.TO3:
        k.at(x, y, z + t)
        pts = [(13.0 * math.cos(q), 13.0 * math.sin(q)) for q in [math.radians(v) for v in (38, 62, 90, 118, 142)]]
        flange = [(4.2 * math.cos(q) + 15.1, 4.2 * math.sin(q)) for q in [math.radians(v) for v in (-60, -20, 20, 60)]]
        rim = [*flange, *pts, *((-u, -v) for u, v in flange), *((-u, -v) for u, v in pts)]
        n = k._add([(-v, u, h) for h in (0, 1.6) for u, v in rim])  # long axis front to rear
        c = len(rim)
        for i in range(c):
            j = (i + 1) % c
            k.poly([n + i, n + j, n + c + j, n + c + i], "steel2")
        k.poly([n + c + i for i in range(c)], "steel2")
        k.tube([(11.2, 1.6), (11.0, 2.2), (10.2, 2.6), (10.0, 7.4), (9.2, 8.4)], "steel2", "z", 28)
        k.label(label, 15, 7.5, z=8.46)
        for s in (-1, 1):
            k.at(x, y + s * 15.1, z + t + 1.6).screw(3.1, 0, 1.8)
    return k.make("bits_regulators", m["bits"])


# --- plugs -------------------------------------------------------------------------


def comb(k, n, p, d, h, col, z=2.6):
    """Plug housing over a row of pins, with the slots of its contacts along both sides."""
    k.box(n * p + 0.6, d, h, col, z=z, floor=True)
    for i in range(n):
        x = (i - (n - 1) / 2) * p
        for s in (-1, 1):
            k.box(p * 0.4, 0.1, h * 0.5, "tan" if col == "whiteconn" else "black", x, s * (d / 2 + 0.03), z + h * 0.4)
        k.box(p * 0.5, d * 0.5, 0.06, "black", x, 0, z + h)


def plugs(m, uv, rects):
    out = {}
    for name, (x, y, n), p, turn, d, h, col in (("plug_keyboard", lay.KEYS, 2.54, 0, 6.4, 12.5, "whiteconn"), ("plug_video", lay.VIDEO, 2.54, 0, 6.4, 12.5, "whiteconn"),
                                                ("plug_power", lay.POWER, 3.96, 90, 9.5, 14, "orangeconn")):  # fmt: skip
        k = bits.Kit(uv, rects)
        comb(k.at(x, y, Z, turn), n, p, d, h, col, 2.6 if p < 3 else 3.4)
        out[name] = [k.make("bits_" + name, m["bits"])]
    return out


def supports(m, uv):
    """What stays in the pan: pillars under the three screws and the nuts of the feet."""
    k = bits.Kit(uv)
    for x, y in lay.SCREWS:
        k.at(x, y, 0).tube([(3.6, 1.2), (3.6, lay.ZB - 0.05)], "plate", "z", 6)
    for x in (-150, 150):
        for y in (100, 417):
            k.at(x, y, 0).tube([(4.4, 1.2), (4.4, 4.2)], "plate", "z", 6)
            k.tube([(2.0, 4.2), (2.0, 7.0), (1.4, 7.6)], "pin", "z", 10)
    return k.make("bits_supports", m["bits"])


def build(m, uv, rects):
    """{part: [objects]} on the desk."""
    out = {
        "mainboard": [board(m), parts(m, uv, rects)],
        "regulators": [sink(m, uv, rects)],
        "ic_cpu": [cpu(m, uv, rects)],
        "sounder": [sounder(m, uv)],
    }
    out |= soldered(m, uv, rects) | plugs(m, uv, rects) | {"supports": [supports(m, uv)]}
    for obs in out.values():
        case.desk(obs)
    return out
