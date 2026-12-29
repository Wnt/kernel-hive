"""Rear of the Power Mac G4 (FW 800): slot well with five slots, port column, air holes, mains inlet, latch lock.

Measured in u, millimetres to the right as seen from BEHIND (u = -x), and z. SCALED from a photo of the M8570 laid flat with a camera
solved from ten known points of the shell, widths stretched by 1.05 to bring the slots to 20.32 mm; the FireWire 800 port from the
drawing in Apple's service manual. The grey face is sawn along its joint: the part with slots and ports belongs to the side door."""

import math

import geo
import ports

from machines import g4_rear as gr
from machines import g4_shell as sh
from machines import g5_ports as gp
from machines import g4hd_front as front

_uz = gr._uz
JOINT = [(-130, 354), (20, 354), (31.2, 343), (31.2, 95), (22, 85.4), (-130, 82.6)]
HOLE, COLS = 5.8, [-39.5, -19.5, 0.5, 20.5, 40.5, 60.5, 80.5]
ROWS = [236.6 - 17.7 * i for i in range(9)]
UPPER = [341.5 - 18.6 * i for i in range(4)]
SCREWS = [(10.5, 210), (10.5, 121.5), (50.5, 210), (50.5, 121.5), (50.5, 313.5)]
WELL = (-90.0, 29.6, 244.6, 352.4)  # opening of the slot well: u0, u1, z0, z1
DEEP, SLOT_Y = 171.0, 165.0  # its floor, and the slot covers behind the window in it
WINDOW = (-88.0, 15.4, 252.0, 351.6)
CARD_Z, PITCH = 262.4, 20.32  # slot 1 lies lowest
ADC_U, DVI_U = -66.0, -19.0
POWER = (62.0, 264.0)
INLET_Y = 6.5  # depth of the socket's face
COLUMN = -70.0  # middle of the port column
PORTS = [("usb", 197.0), ("usb", 187.5), ("fw4", 177.0), ("fw4", 166.2), ("fw8", 153.4), ("net", 136.3)]
MODEM, JACKS = (-53.6, 134.2), [(-75.0, 120.4), (-62.6, 120.4)]
SPEAKER = (-75.0, 107.0)


def surf(u, z):
    return front.skin(-u, z)


def on(u, z, d=0.0):
    return geo.Vector((-u, surf(u, z) + d, z))


def _loop(w, h, r, u, z, n=2):
    return [(-x, q) for x, q in geo.rrect(w, h, r, n, u, z)]


def _cut(loop):
    return geo.prism("c", loop, "y", 150, 215, None)


def _flip(ob):
    ob.data.flip_normals()
    return ob


SIZE = {"usb": (16.4, 8.4, 1.4), "fw4": (15.6, 9.4, 2.0), "fw8": (12.4, 11.4, 1.6), "net": (17.6, 17.8, 1.6)}


def holes(u):
    return [(q, z) for q in COLS for z in ROWS + (UPPER if q > 31 else []) if (q < 31.2) == u]


def face(m):
    """(fixed part, door part) of the rear moulding with all openings cut."""
    ob = sh.blue("rear", "end", 1, m["rear"])
    fixed, door = geo.part(ob, geo.prism("s", ports.rounded(_uz(JOINT), 9, 4), "y", 100, 260, None))
    u0, u1, z0, z1 = WELL
    geo.cut(door, [_cut(_loop(u1 - u0, z1 - z0, 6, (u0 + u1) / 2, (z0 + z1) / 2))])
    cuts = [_cut(_uz(ports.circle(HOLE, 14, u, z))) for u, z in holes(True)]
    cuts += [_cut(_loop(*SIZE[k], COLUMN, z)) for k, z in PORTS]
    cuts += [
        _cut(_loop(13.6, 13.4, 1.4, *MODEM)),
        _cut(_loop(25.4, 12.4, 6.1, -68.0, JACKS[0][1], 5)),
        _cut(_uz(ports.circle(5.6, 18, *SPEAKER))),
    ]
    geo.cut(door, cuts)
    cuts = [_cut(_uz(ports.circle(HOLE, 14, u, z))) for u, z in holes(False)] + [_cut(_loop(34, 27, 6, *POWER, 4))]
    geo.cut(fixed, cuts)
    wide = [(-140, 354.9), (20.4, 354.9), (32.1, 343.4), (32.1, 94.6), (22.4, 84.5), (-140, 81.7)]
    geo.cut(fixed, [geo.prism("s", ports.rounded(_uz(wide), 9, 4), "y", 100, 260, None)])  # the joint shows
    for o in (fixed, door):  # the inner sheet between the holes: dark screens stand there
        sh.gut(o, lambda p: abs(p.x) < 97 and 52 < p.z < 380 and surf(-p.x, p.z) - p.y > 1.6)
    return [fixed], [door]


def _hood(m, loop, u, z, depth, mat="liner", lip=1.0):
    """Lining of an opening: a thin raised edge and walls down to `depth`."""
    y = surf(u, z)
    w = max(p[0] for p in loop) - min(p[0] for p in loop)
    h = max(p[1] for p in loop) - min(p[1] for p in loop)
    big = [(-u + (p + u) * (1 + 2 * lip / w), z + (q - z) * (1 + 2 * lip / h)) for p, q in loop]
    ob = geo.loft("r_hood", [geo.xz(big, y - 0.4), geo.xz(big, y + 0.25), geo.xz(loop, y + 0.35)], m[mat], False, False)
    return [ob, _flip(geo.loft("r_wall", [geo.xz(loop, y + 0.35), geo.xz(loop, y - depth)], m[mat], False, False))]


def _socket(m, made, u, z, depth, turn=0, bed=None):
    """A socket of g5_ports at the bottom of its opening; `bed` is the outline of the dark plate round it."""
    out, parts = [], [*made[0]]
    if bed:
        plate = geo.prism("r_bed", bed, "y", -1.0, -0.3, m["sock"])
        if turn:
            geo.move(plate, (0, 0, 0), (0, turn, 0))
        geo.cut(plate, [geo.prism("c", made[1], "y", -4, 4, None)])
        parts.append(plate)
    for o in parts:
        if turn:
            geo.move(o, (0, 0, 0), (0, turn, 0))
        out.append(geo.move(o, (-u, surf(u, z) - depth, z)))
    return out


def _audio(m, u, z, depth):
    """3.5 mm jack: pale collar, brass bore."""
    y, c = surf(u, z) - depth, ports.circle
    st = [
        (c(3.0, 14), y - 1.5),
        (c(3.0, 14), y + 0.4),
        (c(2.7, 14), y + 0.7),
        (c(2.0, 14), y + 0.6),
        (c(1.85, 14), y - 0.4),
    ]
    bore = _flip(ports.turned("p_bore", [(c(1.85, 14), y - 0.4), (c(1.85, 14), y - 5)], m["gold"], -u, z))
    return [
        ports.turned("p_jack", st, m["liner"], -u, z),
        bore,
        ports.plate("p_bore", c(1.85, 14), -u, z, y - 4.9, m["black"]),
    ]


def port_column(m, arts):
    out = []
    make = {
        "usb": (gp.usb_a, 0),
        "fw4": (gp.fw400, 0),
        "fw8": (gp.fw800, 90),
        "net": (lambda x: gp.modular(x, 12.0, 11.8, 8, 3.5), 180),
    }
    for k, z in PORTS:
        fn, turn = make[k]
        w, h, r = SIZE[k]
        loop = _loop(w, h, r, COLUMN, z)
        out += _hood(m, loop, COLUMN, z, 4.2) + _socket(
            m, fn(m), COLUMN, z, 4.0, turn, _loop(h if turn == 90 else w, w if turn == 90 else h, r, 0, 0, 1)
        )
    loop = _loop(13.6, 13.4, 1.4, *MODEM)
    out += _hood(m, loop, *MODEM, 4.2) + _socket(
        m, gp.modular(m, 9.8, 9.6, 4, 2.6), *MODEM, 4.0, 180, _loop(13.6, 13.4, 1.4, 0, 0, 1)
    )
    u, z = -68.0, JACKS[0][1]
    loop = _loop(25.4, 12.4, 6.1, u, z, 5)
    out.append(
        _flip(
            geo.loft(
                "r_wall", [geo.xz(loop, surf(u, z) + 0.05), geo.xz(loop, surf(u, z) - 3.4)], m["rear"], False, False
            )
        )
    )
    out.append(ports.plate("r_bed", _loop(25.4, 12.4, 6.1, 0, 0, 5), -u, z, surf(u, z) - 3.3, m["rear"]))
    for q, z in JACKS:
        out += _audio(m, q, z, 1.6)
        out.append(
            ports.turned(
                "r_collar",
                [
                    (ports.circle(4.2, 14), surf(q, z) - 3.4),
                    (ports.circle(3.6, 14), surf(q, z) - 2.4),
                    (ports.circle(3.0, 14), surf(q, z) - 2.4),
                ],
                m["black"],
                -q,
                z,
            )
        )
    u, z = SPEAKER
    st = [(ports.circle(5.6, 18), surf(u, z) + 0.05), (ports.circle(5.2, 18), surf(u, z) - 6)]
    out.append(_flip(ports.turned("r_wall", st, m["rear"], -u, z)))
    out.append(ports.plate("r_bed", ports.circle(5.4, 18), -u, z, surf(u, z) - 5.6, m["sock"]))
    out += _audio(m, u, z, 4.4)
    # prints
    out.append(_print(m, arts, "wording", 30.0, -62.6, 225.0))
    for n, h, u, z in (("i_usb", 5.0, -80.6, 192.2), ("i_fw", 4.6, -80.4, 171.6), ("i_fw", 4.6, -80.4, 153.4), ("i_net", 4.4, -81.8, 136.3), ("i_tel", 4.2, -42.8, 137.6),
                       ("i_in", 3.6, -83.0, 118.2), ("i_out", 4.0, -52.0, 120.4), ("i_ball", 4.0, -82.6, 107.0)):  # fmt: skip
        out.append(_print(m, arts, n, h, u, z))
    # configuration label, standing
    rect, asp = arts["conf"]
    h = 52.0
    out.append(
        geo.wrap_decal("r_conf", lambda u, v: on(-52.6 + h * asp * u, 174 + h * v, 0.25), m["sheet"], rect, 1, 6)
    )
    return out


def _print(m, arts, name, h, u, z, y=None):
    rect, asp = arts[name]
    if y is not None:
        return geo.decal("d_print", h * asp, h, (-u, y + 0.12, z), (-1, 0, 0), (0, 0, 1), m["decal"], rect)
    return geo.wrap_decal(
        "d_print", lambda p, q: on(u + h * asp * p, z + h * q, 0.14), m["decal"], rect, 1, 3 if h > 9 else 1
    )


def hexes(m, which):
    out, c = [], ports.circle
    for u, z in SCREWS:
        if (u < 31) == which:
            y = surf(u, z)
            st = [(c(4.1, 11), y - 0.2), (c(4.0, 11), y + 0.4), (c(3.2, 11), y - 0.2), (c(2.7, 11), y + 0.5)]
            out.append(ports.turned("hexs", st, m["steel"], -u, z, False, True))
            out.append(ports.plate("hexh", c(1.75, 6), -u, z, y + 0.55, m["black"]))
    return out


def well(m, arts):
    """The moulded well, its number strip, the window with five slots: four covers and the graphics card."""
    u0, u1, z0, z1 = WELL
    y = surf(-20, 300)
    n = 3
    a = _loop(u1 - u0, z1 - z0, 6, (u0 + u1) / 2, (z0 + z1) / 2, n)
    f0, f1, g0, g1 = u0 + 1, u1 - 1.2, 250.6, z1 - 0.4  # the shelf below climbs inwards
    b = _loop(f1 - f0, g1 - g0, 4, (f0 + f1) / 2, (g0 + g1) / 2, n)
    out = [
        _flip(geo.loft("r_well", [geo.xz(a, y + 0.02), geo.xz(a, y - 1.2), geo.xz(b, DEEP)], m["rear"], False, False))
    ]
    w0, w1, v0, v1 = WINDOW
    c = _loop(w1 - w0, v1 - v0, 1.5, (w0 + w1) / 2, (v0 + v1) / 2, n)
    out.append(geo.loft("r_floor", [geo.xz(b, DEEP), geo.xz(c, DEEP)], m["rear"], False, False))
    out.append(_flip(geo.loft("r_edge", [geo.xz(c, DEEP), geo.xz(c, SLOT_Y - 1)], m["greylo"], False, False)))
    for u in (17.6, 27.2):  # the numbers stand between two ribs
        out.append(geo.box("r_rib", (1.0, 1.6, 98), (-u, DEEP + 0.6, 252.4), m["rear"], 0))
    for i in range(5):
        z = CARD_Z + PITCH * i
        if z < g1 - 3:
            out.append(_print(m, arts, f"slot{i + 1}", 4.6, 22.4, z, DEEP))
    y = SLOT_Y
    out.append(geo.box("fill_void", (108, 1.0, 104), (34.5, y - 9, 249), m["black"], 0))
    for i in range(5):
        z = CARD_Z + PITCH * i
        out += slot(m, arts, z, i)
    return out + card(m, arts, CARD_Z, y)


def slot(m, arts, z, i):
    """One bracket: face, bent tab with its screw at the right."""
    y, h = SLOT_Y, 19.4
    top = min(z + h / 2, 352.0)
    out = [
        geo.box(
            "sl_cover" if i else "agp_bracket", (91, 1.0, top - z + h / 2), (43.6, y - 0.5, z - h / 2), m["steel"], 0
        )
    ]
    if i:
        rect, _ = arts["cover"]
        pts = [(45, -h / 2), (45, h / 2 - 0.4), (-45, h / 2 - 0.4), (-45, -h / 2)]
        pts = [(p, min(q, top - z)) for p, q in pts]
        out.append(ports.plate("sl_print", pts, 43.6, z, y + 0.06, m["sheet"], rect, (92, 19.6)))
    tab = geo.prism(
        "sl_tab",
        [(-1.9, y - 0.5), (-1.9, y + 0.5), (-15.6, y - 3.6), (-15.6, y - 4.6)],
        "z",
        z - h / 2,
        top,
        m["steel"],
    )
    out.append(tab)
    if top - z > 5:
        out += [
            ports.turned(
                "sl_screw",
                [(ports.circle(3.0, 9), y - 3), (ports.circle(3.0, 9), y + 0.6), (ports.circle(2.2, 9), y + 1.3)],
                m["steel"],
                -8.4,
                z + 3.4,
                False,
                True,
            )
        ]
        out.append(geo.box("sl_slit", (4.4, 0.3, 0.8), (-8.4, y + 1.2, z + 3.0), m["dark"], 0))
    return out


def card(m, arts, z, y):
    """Radeon 9000 Pro: ADC at the left, DVI at the right."""
    out = []
    a, b = geo.rrect(33.6, 10.4, 4.6, 4), geo.rrect(30.6, 8.2, 3.6, 4)
    out.append(ports.turned("agp_adc", [(a, y), (a, y + 4.0), (b, y + 4.0), (b, y + 1.4)], m["steel"], -ADC_U, z))
    out.append(ports.plate("agp_adcin", b, -ADC_U, z, y + 3.0, m["c_white"]))
    out.append(
        ports.plate("agp_adcface", geo.rrect(25, 8, 0.6, 1), -ADC_U, z, y + 3.1, m["sheet"], arts["c_adc"][0], (25, 8))
    )
    for s in (-1, 1):
        out.append(geo.box("agp_clip", (3.4, 4.6, 6.4), (-ADC_U + s * 19.6, y + 2.2, z - 3.2), m["steel"], 0))
    o, v = geo.rrect(25.8, 10.2, 1.4, 1), geo.rrect(24.4, 8.8, 0.9, 1)
    out.append(ports.turned("agp_dvi", [(o, y), (o, y + 4.6), (v, y + 4.6), (v, y + 0.6)], m["steel"], -DVI_U, z))
    out.append(ports.plate("agp_dviface", v, -DVI_U, z, y + 3.9, m["sheet"], arts["dvi"][0], (24.4, 8.8)))
    for s in (-1, 1):
        p = ports.standoff(m, -DVI_U + s * 16.6, z, y, 4.6, 2.6)
        p.name = "agp_post"
        out.append(p)
    return out


def fixed_face(m, arts):
    """Latch lock, mains inlet, security port, screws and the dark sheet behind the holes: all that stays on the case."""
    s = hexes(m, False)
    # clear lock of the cover latch: it stands out of its pocket
    u, z = 10.0, 367.0
    st = [(1.0, -1.0, 0), (1.0, 6.5, 0), (0.98, 7.6, 0), (0.86, 8.2, 0)]
    loops = [[on(-x, zz, d) for x, zz in _loop(33 - (1 - k) * 9, 9.6 * k, 4.7 * k, u, z, 4)] for k, d, _ in st]
    lt = geo.loft("r_latch", loops, m["hclear"], False, True)
    tone(lt, 0.42)
    geo.shade(lt, math.radians(50))
    pocket = [
        [on(-x, zz, d) for x, zz in _loop(w, h, h / 2 - 0.1, u, z, 4)]
        for w, h, d in ((36, 12.4, 0.1), (35, 11.4, 0.45), (33.4, 10.0, 0.1))
    ]
    s += [geo.loft("r_pocket", pocket, m["groove"], False, False), lt]
    # mains
    u, z = POWER
    y = surf(u, z)
    a, b = _loop(37, 30, 7.4, u, z, 4), _loop(34, 27, 6, u, z, 4)
    s.append(
        _flip(
            geo.loft(
                "r_power", [geo.xz(a, y - 0.05), geo.xz(b, y - 1.0), geo.xz(b, y - INLET_Y)], m["rear"], False, False
            )
        )
    )
    n, o = ports.iec_outline(24.6, 17.0, 5.0, 1.4), ports.iec_outline(30, 22.4, 6.0, 2)
    s.append(ports.plate("r_powerbed", _loop(34.4, 27.4, 6, 0, 0), -u, z, y - INLET_Y - 0.1, m["sock"]))
    s.append(
        ports.turned("iec", [(o, y - INLET_Y - 0.1), (o, y - INLET_Y + 1.4), (n, y - INLET_Y + 1.4)], m["black"], -u, z)
    )
    s.append(ports.plate("iecin", n, -u, z, y - INLET_Y + 0.0, m["black"]))
    for dx, dz in ((-7, 2.0), (7, 2.0), (0, -2.0)):
        s.append(geo.box("blade", (2.0, 1.2, 4.0), (-u + dx, y - INLET_Y + 0.6, z + dz - 2.0), m["steel"], 0))
    # security port
    st = [(12.0, 0.1), (11.4, 0.9), (10.0, 0.7), (9.4, -0.2), (0.3, -0.2)]
    s.append(
        geo.loft(
            "r_lock", [[on(3 - x, 65 + zz, d) for x, zz in ports.circle(q, 20)] for q, d in st], m["rear"], False, False
        )
    )
    s.append(geo.box("r_lockslot", (7.4, 1, 3.2), (-3, surf(3, 65) - 0.62, 63.4), m["black"], 0.4, 1))
    s += (
        _screen(m, (30.2, 90, 88.5, 243.5))
        + _screen(m, (30.2, 90, 278.4, 350.0))
        + _screen(m, (30.2, 44.0, 243.5, 278.4))
        + _screen(m, (-92.0, 26.0, 351.6, 362.0))
        + _screen(m, (-92.0, 26.0, 75.0, 86.6))
    )
    return s


def tone(ob, k):
    lay = ob.data.uv_layers.get("art") or ob.data.uv_layers.new(name="art")
    for lp in lay.data:
        lp.uv = (k, 0.5)


def _screen(m, q):
    """Dark sheet behind the holes: nobody sees past it."""
    u0, u1, z0, z1 = q
    out = []
    for d, mat, way in ((-6.0, m["black"], 1), (-6.6, m["steel"], -1)):
        ob = geo.wrap_decal(
            "r_screen",
            lambda u, v, d=d: on((u0 + u1) / 2 + (u1 - u0) * u, (z0 + z1) / 2 + (z1 - z0) * v, d),
            mat,
            (0.5, 0.5, 0.5, 0.5),
            1,
            3,
        )
        if sum(p.normal.y for p in ob.data.polygons) * way < 0:
            ob.data.flip_normals()
        out.append(ob)
    return out


def door_parts(m, arts):
    return well(m, arts) + port_column(m, arts) + hexes(m, True) + _screen(m, (-45.6, 31.0, 88.5, 243.5))
