"""SV-328: what is behind the openings of the rear and the right side, the plugs, the modulator, the SV-201 power supply
and the leads. The rear parts are in the computer's frame (sv328_case.py), the boxes each in their own."""

import math

import geo
from commodore import rounded
from machines import sv328_case as case
from machines import tv_fidelity14 as tv
from machines.spectrum_ports import circle, cone, shift
from parts import mark

DIN = (-159.0, 16.8)  # middle of the aerial socket (x, z)
DIN_Y, POWER_X = 210.5, 190.4  # faces the plugs push against


def pins(m, name, pts, x0, x1, r, axis="x"):
    out = []
    for at in pts:
        ring = lambda q, s: geo.yz([(at[0] + q * math.cos(math.tau * i / 8), at[1] + q * math.sin(math.tau * i / 8)) for i in range(8)], s)  # noqa: B023, E731
        out.append(geo.loft(name, [ring(r, x0), ring(r, x1 - 1.2)], m["shaft"], False, False))  # in the dark of the shroud
        out.append(geo.loft(name, [ring(r, x1 - 1.2), ring(r, x1 - r), ring(r * 0.55, x1)], m["pin"], False, True))
    return out


def side(m, arts):
    """Right side, front to rear: joystick 1, joystick 2, switch, power."""
    p = []
    for q in (case.J1, case.J2):
        y, z = (q[0][0] + q[1][0]) / 2, (q[0][1] + q[2][1]) / 2
        big = [(a + (0.5 if a > y else -0.5), b + (0.5 if b > z else -0.5)) for a, b in q]
        inn = [(a + (-1.5 if a > y else 1.5), b + (-1.2 if b > z else 1.2)) for a, b in q]
        o, i = case.corners(big, 2.0), case.corners(inn, 1.6)
        # shroud: a black collar round a floor 6 mm down
        p.append(geo.loft("shroud", [geo.yz(o, 181.5), geo.yz(o, 189.0), geo.yz(i, 189.2), geo.yz(i, 183.4)], m["black"], True, True))
        row = lambda n, zz: [(y + (k - (n - 1) / 2) * 2.77, zz) for k in range(n)]  # noqa: B023, E731
        p += pins(m, "pin", row(5, z + 1.7) + row(4, z - 1.14), 183.2, 189.3, 0.5)
    # rocker: ON end (front) pressed in, the machine is running
    y0, y1, z0, z1 = case.SWITCH
    p.append(geo.box("fill_switch", (1.5, y1 - y0 + 1.4, z1 - z0 + 1.4), (184.0, (y0 + y1) / 2, z0 - 0.7), m["void"], 0))
    prof = [(184.4, 139.1), (191.0, 139.1), (191.6, 145.3), (192.6, 149.3), (193.9, 153.5), (195.3, 158.6), (184.4, 160.5)]
    p.append(geo.prism("rocker", prof, "z", z0 + 0.3, z1 - 0.5, m["black"], 0.35, 2))
    d = geo.cylinder("dot", 0.62, 0, 0.25, "x", m["white"], (0, 0), 12)
    geo.move(d, (191.78, 146.0, z0 + 3.0), (0, 0, -14))
    p.append(d)
    # power: black shroud with four pins
    y0, y1, z0, z1 = case.POWER
    y, z = (y0 + y1) / 2, (z0 + z1) / 2
    rr = lambda i, x, r: geo.yz(geo.rrect(y1 - y0 - 2 * i, z1 - z0 - 2 * i, r, 2, y, z), x)  # noqa: E731
    p.append(geo.loft("shroud", [rr(-0.4, 181.6, 1), rr(-0.4, POWER_X - 0.3, 1), rr(1.0, POWER_X, 0.8), rr(1.1, 182.6, 0.8)], m["black"], True, True))
    p += pins(m, "pin", [(y - 6.3, z + 3.2), (y + 6.3, z + 3.2), (y - 2.7, z - 0.3), (y + 2.7, z - 0.3)], 182.4, 188.9, 0.95)
    # raised lettering, read from the right
    r, u, x = (0, 1, 0), (0, 0, 1), case.PLATE + 0.06
    for n, yy, zz in (("JOYSTICK", 120.0, 21.5), ("one", 98.8, 9.3), ("two", 131.2, 9.0), ("ON", 142.2, 19.8), ("OFF", 157.9, 19.8), ("POWER", 182.1, 25.3)):
        p.append(mark(m, arts, n, arts["h"][n], (x, yy, zz), r, u))
    return p


def din5(m):
    """Five-pin socket with its pins on the lower half, turned to the rear."""
    x, z = DIN
    y = DIN_Y
    body = case.arch(x - 9.7, x + 9.7, 6.6, 27.8, 16)
    p = [geo.loft("dinblock", [geo.xz(body, y - 9), geo.xz(body, y - 2.2)], m["din"])]  # housing that fills the arch
    ring = lambda r, yy: circle(r, yy, (x, z), 32)  # noqa: E731
    p.append(geo.loft("dinring", [ring(8.0, y - 3), ring(8.0, y - 0.3), ring(7.7, y), ring(6.9, y), ring(6.9, y - 2.4)], m["black"], False, False))
    p.append(geo.loft("dinface", [ring(6.9, y - 2.4), ring(6.1, y - 2.4), ring(6.1, y - 0.4), ring(5.9, y - 0.2)], m["dinface"], False, True))
    v = lambda a, r: (x + r * math.cos(math.radians(a)), z + r * math.sin(math.radians(a)))  # noqa: E731
    for a in (180, 225, 270, 315, 360):
        cx, cz = v(a, 4.0)
        for w, h in ((1.0, 2.9), (1.75, 1.3)):
            o = geo.box("way", (w, 0.1, h), (0, 0, -h / 2), m["void"], 0)
            p.append(geo.move(o, (cx, y - 0.17, cz), (0, -a - 90, 0)))
    p.append(geo.box("key", (2.0, 0.1, 1.8), (x, y - 0.17, z + 4.0), m["void"], 0))
    p.append(geo.box("tab", (5.0, 1.2, 1.4), (x, y + 0.1, 7.2), m["tin"], 0.2, 1))
    p.append(geo.box("board", (19.6, 5, 1.6), (x, 208.6, 4.9), m["pcb"], 0))
    return p


def rear(m, arts):
    """Expansion edge connector in its metal bracket, cassette edge connector, aerial socket."""
    p = [geo.box("fill_rear", (212, 1.0, 24), (-61, 199.5, 3.0), m["void"], 0), geo.box("fill_vents", (122, 0.6, 46), (101, 207.0, 2.6), m["void"], 0)]
    # bracket: a steel plate with a long hole
    plate = geo.box("bracket", (89.5, 0.9, 19.5), (-16.7, 203.6, 1.6), m["tin"], 0)
    geo.cut(plate, [geo.prism("t", geo.rrect(71, 6.4, 3.1, 6, -16.8, 16.0), "y", 195, 215, None)])
    p.append(plate)
    for x in (23.4, -51.4):
        p.append(geo.cylinder("rivet", 1.9, 204.4, 204.9, "y", m["nickel"], (x, 9.2), 14, 0.2))
        p.append(geo.cylinder("rivethole", 0.9, 204.7, 204.95, "y", m["void"], (x, 9.2), 10))
    # the board: 50 ways, 25 a side, a key way after the 21st
    zb, y0, y1 = 11.6, 200.5, 212.6
    x0, x1, k0, k1 = 18.2, -46.0, -36.6, -38.0
    for a, b in ((x0, k0), (k1, x1)):
        p.append(geo.box("edge", (a - b, y1 - y0, 1.6), ((a + b) / 2, (y0 + y1) / 2, zb), m["pcb"], 0.25, 1))
    for i in range(25):
        c = x0 - 1.5 - i * 2.54
        if k1 - 0.6 < c < k0 + 0.6:
            continue
        for zz in (zb + 1.6, zb - 0.05):
            p.append(geo.box("way", (1.55, y1 - y0 - 1.2, 0.05), (c, (y0 + y1) / 2 - 0.5, zz), m["finger"], 0))
    for i in range(6):  # six tinned lugs of the screen under it, the same above
        c = 12.0 - i * 9.1 + (0 if i < 5 else -0.2)
        p.append(geo.box("lug", (7.6, 3.2, 0.6), (c - 1.5, 209.0, 5.6), m["cream"], 0.15, 1))
        p.append(geo.box("lug", (1.4, 6.0, 0.6), (c - 5.9, 205.6, 6.6), m["tin"], 0))
        p.append(geo.box("lug", (7.6, 2.2, 0.5), (c - 1.5, 205.4, 17.2), m["tin"], 0))
    # cassette: green board, two tabs
    q = [(-85.5, 200), (-85.5, 205.6), (-95, 205.6), (-95, 212.4), (-114.0, 212.4), (-114.0, 206), (-115.6, 206), (-115.6, 212.4), (-128.4, 212.4), (-128.4, 205.6), (-139.5, 205.6), (-139.5, 200)]
    p.append(geo.prism("cassette", q, "z", 8.0, 9.6, m["pcb"]))
    i = [(-95.4, 201), (-95.4, 212.1), (-113.6, 212.1), (-113.6, 205.6), (-116.0, 205.6), (-116.0, 212.1), (-128.0, 212.1), (-128.0, 201)]
    p.append(geo.prism("resist", i, "z", 9.6, 9.66, m["green"]))
    p += din5(m)
    return p


# --- plugs ----------------------------------------------------------------------------------------------------------

DIN_END, POWER_END, PHONO_END = 40.0, 58.0, 34.0


def din_plug(m):
    """Smooth barrel that nearly fills the arch, then a ribbed neck."""
    p = [geo.cylinder("sleeve", 6.6, -1.6, 1.0, "y", m["nickel"], (0, 0), 20)]
    p.append(cone(m["lead"], [(7.6, 0.1), (8.4, 0.9), (8.5, 14), (7.9, 16.5), (5.6, 18.5), (5.3, 31), (4.6, 32), (3.0, 32.4), (3.0, DIN_END)], 20))
    p += [geo.cylinder("rib", 5.75, 20.0 + i * 2.3, 21.4 + i * 2.3, "y", m["lead"], (0, 0), 14) for i in range(5)]
    return p


def long_phono(m):
    """Phono plug with a long smooth barrel, two grooves near its end."""
    p = [geo.loft("cup", [circle(4.25, -2.6), circle(4.25, 0.2), circle(4.75, 0.4), circle(4.75, 7), circle(3, 7)], m["tvnickel"], False, False)]
    rings = [(4.9, 5.2), (5.4, 5.8), (5.4, 24.0), (4.9, 24.2), (4.9, 24.8), (5.4, 25.0), (5.4, 27.2), (4.6, 28.6), (3.0, 29.0), (2.4, 29.2), (2.4, PHONO_END)]
    p.append(cone(m["lead"], rings, 18))
    return p


def power_plug(m, at):
    """Moulded plug, straight out of the side: full where it fills the socket, a taper with cross ribs, a round sleeve."""
    x, y, z = at
    ring = lambda w, h, r, d: geo.yz(geo.rrect(w, h, r, 3, y, z), x + d)  # noqa: E731
    p = [geo.loft("plug", [ring(22.8, 12.6, 1.0, -6.0), ring(22.8, 12.6, 1.0, 1.0), ring(23.0, 13.4, 1.4, 14.5), ring(22.4, 13.2, 1.8, 16.0), ring(14.6, 11.4, 2.0, 31.0),
                          ring(12.8, 10.8, 2.2, 43.4), ring(12.0, 10.0, 2.2, 44.2)], m["lead"])]  # fmt: skip
    for d, w, h in [(17.5 + i * 2.5, 15.5 - i * 1.25, 13.0 - i * 0.3) for i in range(5)] + [(33.5 + i * 2.5, 10.0, 11.15 - i * 0.12) for i in range(3)]:
        p.append(geo.box("ridge", (1.1, w, 0.8), (x + d, y, z + h / 2 - 0.35), m["lead"], 0.3, 1))
    p.append(geo.loft("sleeve", [geo.yz([(y + q * math.cos(math.tau * i / 14), z + q * math.sin(math.tau * i / 14)) for i in range(14)], x + d)
                                 for q, d in ((4.4, 43.6), (4.4, 52.0), (3.9, 53.0), (2.8, 53.2), (2.8, POWER_END))], m["lead"]))  # fmt: skip
    return p


# --- modulator: 40 x 95 x 24 mm, its lead at the front end, the phono socket on the right -------------------------------

MW, MD, MH = 40.0, 94.0, 24.0
MOD_LEAD, MOD_PHONO = (-7.0, -MD / 2, 11.0), (MW / 2, 34.0, 12.0)


def modulator(m, arts):
    body = geo.box("modbox", (MW, MD, MH), (0, 0, 0.3), m["plated"], 0.7, 2)
    p = [body]
    z = MH + 0.3
    p.append(geo.box("modfold", (0.5, MD - 1.4, 0.35), (MW / 2 - 5.6, 0, z - 0.1), m["screw"], 0))  # joint of the lid
    p.append(geo.box("modflap", (5.0, MD - 1.6, 0.35), (MW / 2 - 2.9, 0, z - 0.1), m["plated"], 0.15, 1))
    p.append(rounded(m, arts, "vma", 50.0, 30.5, 1.6, (-2.4, -2.5, z + 0.04), (0, -1, 0), (1, 0, 0)))
    p.append(mark(m, arts, "modqc", 9.4, (-7.6, -35.8, z + 0.05), (0, -1, 0), (1, 0, 0)))
    for x, y in ((14.6, -23.0),):
        p.append(geo.cylinder("modhole", 1.0, z + 0.2, z + 0.28, "z", m["void"], (x + 2.5, y), 12))
    # slide switch and phono socket on the right
    p.append(geo.box("slide", (0.6, 9, 4), (MW / 2 + 0.1, -31, 9.5), m["black"], 0.1, 1))
    p.append(geo.box("slider", (3.4, 3, 2.6), (MW / 2 + 1.4, -32.6, 10.2), m["black"], 0.3, 1))
    p.append(geo.cylinder("phono", 4.2, MW / 2 - 0.5, MW / 2 + 6, "x", m["plated"], MOD_PHONO[1:], 18))
    x, y, zz = MOD_LEAD
    p.append(geo.cylinder("grommet", 5.0, y - 1.6, y + 0.5, "y", m["black"], (x, zz), 16, 0.4))
    for i in range(7):
        p.append(geo.cylinder("relief", 4.2 - i * 0.18, y - 3.4 - i * 2.6, y - 1.8 - i * 2.6, "y", m["black"], (x, zz), 12))
    p.append(geo.cylinder("relief", 2.6, y - 21, y, "y", m["black"], (x, zz), 10))
    for q in ((-16, -40), (14, -40), (-16, 40), (14, 40)):
        p.append(geo.box("pad", (3, 3, 0.4), (*q, 0), m["black"], 0))
    return p


# --- SV-201 power supply (its label says MODEL NO. 318-201) ----------------------------------------------------------------

PW, PD, PH = 104.0, 114.0, 62.0
OUT, IN = (-6.0, -PD / 2, 14.0), (-6.0, PD / 2, 14.0)


def supply(m, arts):
    """Plain black box, a lead out of either end; the label is on top, its head at the end of the mains lead."""
    lp = lambda i, z, r=3.0: geo.xy(geo.rrect(PW - 2 * i, PD - 2 * i, max(r - i, 0.6), 3), z)  # noqa: E731
    up = [lp(i + 0.9, PH - v) for i, v in reversed(geo.edge_arc(2.0, 3))]
    p = [geo.loft("psu", [lp(0.5, 18.9), lp(0, 19.4), *up], m["box"])]
    p.append(geo.loft("psulow", [lp(1.6, 2.0), lp(0.6, 3.0), lp(0, 17.8), lp(0.5, 18.3)], m["box"]))
    p.append(geo.loft("psugap", [lp(1.2, 17.6), lp(1.2, 19.8)], m["void"], False, False))
    for x in (-38, 38):
        for y in (-43, 43):
            p.append(geo.cylinder("pad", 5.5, 0, 2.2, "z", m["rubber"], (x, y), 18, 0.4))
    p.append(rounded(m, arts, "psu", 70.0, 63.0, 0.8, (0, 14.5, PH + 0.06), (1, 0, 0), (0, 1, 0)))
    for x, y, z in (OUT, IN):
        e = 1 if y > 0 else -1
        for i in range(6):
            p.append(geo.cylinder("relief", 5.0 - i * 0.24, *sorted((y + e * (-0.4 + i * 3.0), y + e * (1.6 + i * 3.0))), "y", m["lead"], (x, z), 14))
        p.append(geo.cylinder("relief", 3.2, *sorted((y - e, y + e * 20)), "y", m["lead"], (x, z), 10))
    return p


def cables(m, at_pc, at_tv, at_mod, at_psu):
    p = []
    w = lambda at, q: tuple(a + b for a, b in zip(at, q, strict=True))  # noqa: E731
    # five-pin plug in the computer, its lead to the modulator
    x, y, z = w(at_pc, (DIN[0], DIN_Y, DIN[1]))
    p += shift(din_plug(m), (x, y, z))
    mx, my, mz = w(at_mod, MOD_LEAD)
    e = y + DIN_END - 2
    p.append(geo.tube("dinlead", [(x, e, z), (x - 2, e + 9, z - 6), (x - 18, e + 17, 4.5), (x - 48, e + 12, 2.6), (x - 92, e - 20, 2.6), (x - 112, e - 52, 2.6), (x - 98, e - 74, 2.6),
                                  (x - 78, e - 64, 2.8), (mx - 1, my - 40, 5), (mx, my - 26, mz - 2), (mx, my - 18, mz)], 3.0, m["lead"], 8, 6))  # fmt: skip
    # phono lead to the aerial socket of the set, round its left side
    px, py, pz = w(at_mod, MOD_PHONO)
    plug = long_phono(m)
    for o in plug:
        geo.move(o, (px + 5.0, py, pz), (0, 0, -90))
    p += plug
    (ax, ay, az), _ = tv.AERIAL
    ax, ay, az = w(at_tv, (ax, ay, az))
    p += shift(tv.coax_plug(m), (ax, ay, az))
    s, f, t = px + 5.0 + PHONO_END - 2, ay + tv.PLUG_END - 2, at_tv[1]
    p.append(geo.tube("aerial", [(s, py, pz), (s + 9, py + 4, pz - 3), (s + 15, py + 18, 5), (s + 8, py + 50, 2.4), (s - 14, t + 130, 2.4), (s - 12, t + 236, 2.4), (-168, t + 290, 2.4), (-104, t + 298, 2.6),
                                 (ax + 30, t + 288, 16), (ax + 28, t + 262, 46), (ax + 13, t + 238, 65), (ax + 2, f + 9, az), (ax, f, az)], 2.3, m["lead"], 8, 6))  # fmt: skip
    # low voltage: straight out of the side of the computer, a loop on the desk, into the front of the supply
    y0, y1, z0, z1 = case.POWER
    q = w(at_pc, (POWER_X, (y0 + y1) / 2, (z0 + z1) / 2))
    p += power_plug(m, q)
    bx, by, bz = q[0] + POWER_END - 2, q[1], q[2]
    ox, oy, oz = w(at_psu, OUT)
    p.append(geo.tube("lowvolt", [(bx, by, bz), (bx + 12, by - 1, bz - 4), (bx + 38, by - 14, 4), (bx + 74, by - 40, 3), (bx + 112, by - 36, 3), (bx + 120, by - 4, 3), (bx + 92, by + 14, 3), (ox + 14, oy - 62, 3.2),
                                  (ox + 1, oy - 40, 6), (ox, oy - 26, oz - 2), (ox, oy - 17, oz)], 2.8, m["lead"], 10, 5))  # fmt: skip
    ix, iy, iz = w(at_psu, IN)
    p.append(geo.tube("psumains", [(ix, iy + 18, iz), (ix + 2, iy + 38, 6), (ix + 8, iy + 80, 3.4), (ix - 2, (iy + 330) / 2 + 40, 3.4), (ix - 6, 330, 3.4)], 3.1, m["lead"], 8, 5))
    p += shift(tv.mains(m, [(tv.CORD[0] + 3, tv.CORD[1] + 26, 10), (tv.CORD[0] + 14, tv.CORD[1] + 60, 3.4), (tv.CORD[0] + 12, 330 - at_tv[1], 3.4)]), at_tv)
    return p


def far_boxes(m, at_mod, at_psu):
    a = geo.box("f", (PW, PD, PH - 1), (at_psu[0], at_psu[1], 1), m["far_dark"], 0)
    b = geo.box("f", (MW, MD, MH), at_mod, m["far_dark"], 0)
    return [a, b]
