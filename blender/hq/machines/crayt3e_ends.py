"""What the two doors of a T3E cabinet hide, in the cabinet's own frame: plates of the power box at the control end, modules, hoses and
manifolds at the module end. The lamps are returned apart: {name: [objects]}."""

import math

import geo
from machines import crayt3e_art as prints
from machines import crayt3e_layout as lay

MID = (lay.INNER[0] + lay.INNER[1]) / 2
PLATE_X = (lay.INNER[0] + 28, lay.INNER[1] - 28)
FACE = lay.BOX_Y - 5  # front of the plates


def quad(name, pts, normal, mat):
    return geo.face(name, pts, normal, mat)


def screws(m, x0, x1, z0, z1, nx, nz, y=FACE):
    pts = [(x0 + (x1 - x0) * k / nx, z) for k in range(nx + 1) for z in (z0, z1)]
    pts += [(x, z0 + (z1 - z0) * k / nz) for k in range(1, nz) for x in (x0, x1)]
    return [geo.cylinder("screw", 5, y - 3, y + 1, "y", m["chrome"], p, 6) for p in pts]


def spot(key):
    """Middle of a key of the switch plate in x, z and its size."""
    x, y, w, h = prints.KEYS[key][:4]
    px, py = prints.on_plate(x, y)
    return lay.SWITCHES[0] + px, lay.SWITCHES[3] - py, w * prints.S, h * prints.S


def wacs_plate(m, art):
    """Upper plate with switches, keys and display: (objects, lamps)."""
    x0, x1 = PLATE_X
    a, b, c, d = lay.SWITCHES
    out = [geo.box("wacs", (x1 - x0, 5, lay.WACS[1] - lay.WACS[0]), (MID, FACE + 2.5, lay.WACS[0]), m["plate"], 1.2, 1)]
    out += screws(m, x0 + 12, x1 - 12, lay.WACS[0] + 12, lay.WACS[1] - 12, 5, 4)
    out.append(geo.box("switches", (b - a, 3, d - c), ((a + b) / 2, FACE - 1.4, c), m["plate"], 0.8, 1))
    y = FACE - 3
    out.append(
        geo.decal(
            "switches",
            b - a - 2,
            d - c - 2,
            ((a + b) / 2, y - 0.4, (c + d) / 2),
            (1, 0, 0),
            (0, 0, 1),
            m["print"],
            art["xt"]["switches"],
        )
    )
    lamps = {}
    for n, k in prints.KEYS.items():
        x, z, w, h = spot(n)
        mat = m["stop"] if n == "stop" else m["button"]
        out.append(geo.box("key", (w - 1, 8, h - 1), (x, y - 4, z - h / 2 + 0.5), mat, 1.5, 1))
        out.append(geo.box("lip", (w - 3, 3, h * 0.42), (x, y - 9, z - h / 2 + 2), mat, 1, 1))
        if k[4]:
            lamps[n] = [geo.cylinder("lens", 4.2, y - 9.6, y - 7, "y", m["lens"], (x, z + h * 0.24), 10)]
    for tx, ty in prints.TOGGLES:
        px, py = prints.on_plate(tx, ty)
        x, z = a + px, d - py
        out.append(geo.cylinder("nut", 7, y - 4, y, "y", m["chrome"], (x, z), 6))
        out.append(
            geo.move(
                geo.cylinder("bat", 2, y - 20, y - 3, "y", m["chrome"], (x, z), 6), rot=(-22, 0, 0), about=(x, y - 3, z)
            )
        )
    sx0, sy0 = prints.on_plate(*prints.SCREEN[:2])
    sx1, sy1 = prints.on_plate(*prints.SCREEN[2:])
    u0, u1, w0, w1 = a + sx0, a + sx1, d - sy1, d - sy0
    t = 7
    for p0, p1, q0, q1 in (
        (u0, u1, w1 - t, w1),
        (u0, u1, w0, w0 + t),
        (u0, u0 + t, w0 + t, w1 - t),
        (u1 - t, u1, w0 + t, w1 - t),
    ):
        out.append(geo.box("bezel", (p1 - p0, 6, q1 - q0), ((p0 + p1) / 2, y - 3, q0), m["frame"], 1, 1))
    lamps["display"] = [
        quad(
            "glass",
            [(u0 + t, y - 1, w0 + t), (u1 - t, y - 1, w0 + t), (u1 - t, y - 1, w1 - t), (u0 + t, y - 1, w1 - t)],
            (0, -1, 0),
            m["lcd"],
        )
    ]
    return out, lamps


def strip(m, art):
    """Middle plate: two control supplies and three breakers behind windows."""
    x0, x1 = PLATE_X
    z0, z1 = lay.STRIP
    out = [geo.box("strip", (x1 - x0, 5, z1 - z0), (MID, FACE + 2.5, z0), m["plate"], 1.2, 1)]
    out += screws(m, x0 + 12, x1 - 12, z0 + 12, z1 - 12, 3, 2)
    for x, n in ((x0 + 128, "supply"), (MID, "breakers"), (x1 - 128, "supply")):
        zc = (z0 + z1) / 2
        out.append(geo.decal(n, 190, 120, (x, FACE - 0.6, zc), (1, 0, 0), (0, 0, 1), m["print"], art["xt"][n]))
        for dx, dz, w, h in ((0, 62, 200, 6), (0, -68, 200, 6), (-97, -62, 6, 124), (97, -62, 6, 124)):
            out.append(geo.box("window", (w, 5, h), (x + dx, FACE - 2.5, zc + dz), m["black"], 0))
        if n == "breakers":
            out += [
                geo.box("lever", (38, 12, 9), (x - 56 + 56 * k, FACE - 7, zc + 5), m["button"], 1, 1) for k in range(3)
            ]
    return out


def access(m):
    """Lower plate with a row of screws all round and the latch in its middle."""
    x0, x1 = PLATE_X
    z0, z1 = lay.ACCESS
    out = [geo.box("access", (x1 - x0, 5, z1 - z0), (MID, FACE + 2.5, z0), m["plate"], 1.2, 1)]
    out += screws(m, x0 + 12, x1 - 12, z0 + 12, z1 - 12, 5, 8)
    out += [
        geo.box("latch", (34, 4, 70), (MID, FACE - 2, 640), m["black"], 1, 1),
        geo.cylinder("latch", 8, FACE - 9, FACE - 3, "y", m["chrome"], (MID, 688), 10),
    ]
    return out


def control_end(m, art):
    top, lamps = wacs_plate(m, art)
    return [*top, *strip(m, art), *access(m)], lamps


# ---------------------------------------------------------------- module end

RED = ((764, 1812), (888, 1986))  # manifold plate in plan, cabinet x and y; the blue one is its mirror image


def slot_z(n):
    """Middle height of slot n, counted from 1 at the floor."""
    return lay.FIRST + lay.PITCH * (n - 0.5)


def flip(x, colour):
    return x if colour == "red" else 2 * MID - x


def manifold(m, colour):
    (ax, ay), (bx, by) = RED
    ends = [(flip(ax, colour), ay), (flip(bx, colour), by)]
    dx, dy = ends[1][0] - ends[0][0], ends[1][1] - ends[0][1]
    q = math.hypot(dx, dy)
    nx, ny = dy / q * 5, -dx / q * 5
    s = 1 if nx * (ends[0][0] - MID) + ny * -1 > 0 else -1
    plan = [*ends, (ends[1][0] + s * nx, ends[1][1] + s * ny), (ends[0][0] + s * nx, ends[0][1] + s * ny)]
    z0, z1 = lay.FIRST - 30, lay.FIRST + lay.PITCH * lay.SLOTS_N + 40
    return [geo.prism("sheet", plan, "z", z0, z1, m[colour + "sheet"])]


def hose(m, colour, n, sides=6, per=3):
    """Hose of slot n with its quick coupling; odd and even ones sit in two columns."""
    (ax, ay), (bx, by) = RED
    q = math.hypot(bx - ax, by - ay)
    s = (0.2, 0.62)[n % 2]
    nx, ny = -(by - ay) / q, (bx - ax) / q  # away from the sheet, towards the middle and the door
    px, py, z = ax + (bx - ax) * s, ay + (by - ay) * s, slot_z(n)
    zc = z + 6

    def at(d, dz=0.0):
        return (flip(px + nx * d, colour), py + ny * d, zc + dz)

    out = []
    for a, b, r in ((0, 26, 13), (24, 58, 16.5)):
        out.append(geo.cylinder("coupling", r, 0, b - a, "y", m["chrome"], (0, 0), 8))
        turn = -math.degrees(math.atan2(flip(px + nx, colour) - flip(px, colour), ny))
        geo.move(out[-1], at(a), (0, 0, turn))
    end = flip(lay.MOD_X[1] - 20, colour)
    tip = flip(lay.MOD_X[1] + (38 if n % 2 else 16), colour)
    wide = n % 2
    pts = [
        at(56),
        at(84 if wide else 92, 7),
        (tip, 1964 if wide else 1956, zc + 4),
        (end, lay.MOD_Y + 78, z - 9),
        (end, lay.MOD_Y - 4, z - 10),
    ]
    out.append(geo.tube("hose", pts, 10, m[colour + "hose"], sides, per))
    return out


def module_front(m, art, n):
    """Front edge of the module in slot n."""
    x0, x1 = lay.MOD_X
    z = slot_z(n)
    out = [geo.box("edge", (x1 - x0, 30, 44), ((x0 + x1) / 2, lay.MOD_Y - 15, z - 22), m["black"], 0)]
    rect = art["xt"]["clock" if n == lay.CLOCK else "edge"]
    out.append(
        geo.decal("edge", x1 - x0, 44, ((x0 + x1) / 2, lay.MOD_Y + 0.5, z), (-1, 0, 0), (0, 0, 1), m["print"], rect)
    )
    return out


def power_lamps(m, n):
    """Small lamps at the edge of a module that tell that its supplies are on."""
    y, z = lay.MOD_Y + 1.2, slot_z(n)
    out = []
    for k in range(4):
        x = MID - 42 + 9 * k
        out.append(
            quad(
                "led",
                [(x + 2.6, y, z - 10.6), (x - 2.6, y, z - 10.6), (x - 2.6, y, z - 6), (x + 2.6, y, z - 6)],
                (0, 1, 0),
                m["lens"],
            )
        )
    return out


def rails(m):
    """Side cheeks in which the modules slide."""
    z0, z1 = lay.FIRST - 20, lay.FIRST + lay.PITCH * lay.SLOTS_N + 20
    return [
        geo.box("rail", (22, 60, z1 - z0), (x, lay.MOD_Y - 14, z0), m["metal"], 1, 1)
        for x in (lay.MOD_X[0] - 14, lay.MOD_X[1] + 14)
    ]


def module_end(m, art):
    out = [*manifold(m, "red"), *manifold(m, "blue"), *rails(m)]
    lamps = []
    for n in range(1, lay.SLOTS_N + 1):
        out += module_front(m, art, n) + hose(m, "red", n) + hose(m, "blue", n)
        if n != lay.CLOCK:
            lamps += power_lamps(m, n)
    return out, {"modules": lamps}
