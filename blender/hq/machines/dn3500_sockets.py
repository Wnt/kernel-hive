"""What one plugs into the rear of the Apollo DN3500: outlet, inlet and power switch, the bay with P1 and P2, the brackets of the slots."""

import commodore as cbm
import geo
import ports

from machines.dim8100_live import tag
from machines.dn3500_dim import BAY, CARD, INLET, IO, OUTLET, P1, P2, SHEET, SWITCH, slab, slot
from machines.symbolics3600_shape import panhead

T = 1.4
D37 = (55.4, 8.3, 63.5)
W3 = (24.0, 7.2, 33.3)
COAX = {3: [(-6.9, 0, 1.75), (0, 0, 1.75), (6.9, 0, 1.75)], 6: [(-6.9, 0, 1.75), (6.9, 0, 1.75)]}
PINS6 = [(-2.4, -1.4, 0.55), (0.0, -1.4, 0.55), (2.4, -1.4, 0.55), (-1.2, 1.4, 0.55), (1.2, 1.4, 0.55)]
Z3, Z6, Z2, Z7 = 83.9, 89.9, 75.8, 78.7
RXLK, CNCT = 58.3, 51.8


def dull(m, obs):
    """Drawn shells take a darker tone where they look up, or the light of the room turns them white."""
    for ob in obs:
        if ob.name.split(".")[0] in ("dshell", "rib_shell", "clip"):
            turn = ob.matrix_world.to_3x3()
            cbm.paint(ob, m["lip"], lambda f, turn=turn: (turn @ f.normal).z > 0.35)
    return obs


def shell(m):
    """The materials with drawn shells in their dull tin."""
    return m | {"steel": m["shell"]}


def mains(m, arts):
    """Outlet for the display, inlet, and the rocker switch."""
    out = []
    y = SHEET + 1.3
    for (x, z), male in ((OUTLET, False), (INLET, True)):
        fl = slab("flange", x - 24, x + 24, SHEET - 0.2, y, z - 13, z + 13, m["zinc"], 0.4, 1)
        o = ports.at(ports.iec_outline(27.8, 20.6, 5.2, down=False), x, z)
        geo.cut(fl, [geo.prism("c", o, "y", SHEET - 9, SHEET + 9, None)])
        out.append(fl)
        if male:
            a, b = ports.iec_outline(27.6, 20.4, 5.2, down=False), ports.iec_outline(24.2, 16.8, 4.6, down=False)
            out.append(
                ports.turned(
                    "inlet",
                    [(a, SHEET - 17), (a, y + 0.9), (b, y + 0.9), (b, SHEET - 15)],
                    m["black"],
                    x,
                    z,
                    False,
                    True,
                )
            )
            out += ports.blades(m, x, z, SHEET, down=False)
        else:
            a, b = ports.iec_outline(27.6, 20.4, 5.2, down=False), ports.iec_outline(25.0, 17.6, 4.8, down=False)
            c = ports.iec_outline(22.6, 14.6, 4.4, down=False)
            out.append(
                ports.turned(
                    "outlet",
                    [(a, SHEET - 10), (a, y + 0.9), (b, y + 0.9), (b, y - 5), (c, y - 5), (c, y + 0.3)],
                    m["black"],
                    x,
                    z,
                    False,
                    True,
                )
            )
            for dx, dz in ((-7, 0.0 - 2.0), (7, 0.0 - 2.0), (0, 2.6)):
                out.append(slab("slit", x + dx - 1.2, x + dx + 1.2, y, y + 0.36, z + dz - 2.3, z + dz + 2.3, m["void"]))
        out += [
            geo.cylinder("rivet", 3.0, y - 0.3, y + 0.8, "y", m["steel"], (x + s * 19.4, z), 14, 0.4) for s in (-1, 1)
        ]
    x, z = SWITCH
    f = slab("switch_frame", x - 13.2, x + 13.2, SHEET - 1, SHEET + 2.2, z - 16.4, z + 16.4, m["black"], 0.8, 2)
    geo.cut(f, [slab("c", x - 9.6, x + 9.6, SHEET - 0.4, SHEET + 9, z - 12.4, z + 12.4, None)], m["void"])
    out.append(f)
    s = SHEET
    prof = [
        (s - 0.2, z - 12),
        (s + 5.6, z - 12),
        (s + 5.0, z - 9.5),
        (s + 2.6, z),
        (s + 1.6, z + 12),
        (s - 0.2, z + 12),
    ]
    rock = geo.prism("rocker", prof, "x", x - 9.2, x + 9.2, m["cap"], 0.4, 2)
    marks = []
    for name, dz, dy, up in (("w_I", 6.0, 2.2, (0, -0.09, 1)), ("w_O", -5.0, 3.95, (0, -0.25, 1))):
        rect, aspect = arts[name]
        marks.append(
            geo.decal("d_mark", 4.0 * aspect, 4.0, (x, s + dy + 0.12, z + dz), (-1, 0, 0), up, m["decal"], rect)
        )
    out += tag("button_power", rock, *marks)
    out += panhead(m, [(84.6, 14.4)], SHEET, 4.4, 3.4, n=16, arts=arts)
    return out


def bay(m, arts):
    """Plate at the foot of the main board: two toggles, P2 in its cutout, P1 in its hole."""
    b0, b1, b2, _b3 = BAY
    y, k = IO, m["zinc"]
    ob = slab("io_plate", b0 + 4, b1 - 6, y - 1.2, y, 14.0, 47.0, k)
    (px, pz), (qx, qz) = P1, P2
    cuts = [
        slab("c", 13.6, -45.8, y - 9, y + 9, 19.6, 42.0, None),
        geo.prism("c", ports.circle(9.0, 24, px, pz - 1.6), "y", y - 9, y + 9, None),
    ]
    cuts.append(geo.prism("c", geo.rrect(6.0, 5.0, 2.4, 3, 53.5, 21.5), "y", y - 9, y + 9, None))
    geo.cut(ob, cuts)
    out = [ob, slab("io_plate", 15.0, -47.0, y - 3.4, y - 2.2, 17.5, 46.0, m["bracket"])]
    out += ports.dsub(shell(m), arts, 25, qx, qz, y - 1.6, "d25", size=(38.9, 8.3, 47.04), posts=False)
    out += [ports.standoff(m, qx + s * 23.52, qz, y - 2.4, 6.2, 2.6, "gold") for s in (-1, 1)]
    ring_ = [
        (ports.circle(7.4, 24), y - 8),
        (ports.circle(7.4, 24), y + 1),
        (ports.circle(6.6, 24), y + 1),
        (ports.circle(6.6, 24), y - 3),
    ]
    out += [
        ports.turned("p1", ring_, m["shell"], px, pz),
        ports.plate("p1_face", ports.circle(6.6, 24), px, pz, y - 0.4, m["print"], arts["din8"][0], (13.4, 13.4)),
    ]
    for x, lean in ((46.0, -1), (23.5, 0)):
        st = [
            (ports.circle(5.0, 6), y),
            (ports.circle(5.0, 6), y + 1.8),
            (ports.circle(3.3, 6), y + 1.8),
            (ports.circle(3.2, 6), y + 5.0),
            (ports.circle(1.6, 6), y + 5.0),
        ]
        out.append(ports.turned("toggle_nut", st, m["steel"], x, 31.8, False, True))
        out.append(
            geo.tube(
                "toggle",
                [(x, y + 4, 31.8), (x, y + 7.5, 31.8 + lean * 1.4), (x, y + 11.0, 31.8 + lean * 3.4)],
                1.25,
                m["steel"],
                8,
                2,
            )
        )
    out += panhead(m, [(19.6, 21.2)], y, 4.0, 2.4, n=14, arts=arts)
    out.append(slab("io_floor", b0 - 1, b1 + 1, y - 1, SHEET - 1.4, b2 + 3.0, b2 + 4.0, m["lip"]))
    return dull(m, out)


def stood(obs, x, z, way=90):
    """Connectors drawn lying at the origin, stood on end in their slot."""
    for ob in obs:
        geo.move(ob, (x, 0, z), (0, way, 0))
    return obs


def ribbon50(m, arts):
    """Receptacle with two rows of 25 ribbon contacts, its shell and its two clips; drawn lying."""
    y = CARD
    a, b = ports.dshape(66.4, 11.8, 2.6), ports.dshape(64.4, 9.8, 2.0)
    out = [ports.turned("rib_shell", [(a, y - 0.5), (a, y + 5.8), (b, y + 5.8), (b, y + 0.6)], m["shell"], 0, 0)]
    out.append(ports.plate("rib_face", b, 0, 0, y + 1.6, m["print"], arts["rib50"][0], (64.8, 10.2)))
    for s in (-1, 1):
        out.append(ports.standoff(m, s * 36.4, 0, y, 6.0, 3.0, "gold"))
        out += [slab("clip", s * 33.6, s * 38.0, y, y + 3.4, q * 4.6, q * 5.6, m["shell"]) for q in (-1, 1)]
    return out


def plate_of(m, n, mat):
    """Bracket of a card, or the blank of an empty slot."""
    x = slot(n)
    return slab("bracket", x - 9.2, x + 9.2, CARD - 0.9, CARD, 22.0, 131.0, m[mat])


def bracket(m, arts, n):
    """What stands in the window at slot n."""
    return dull(m, standing(m, arts, n))


def standing(m, arts, n):
    x = slot(n)
    if n in (1, 4, 5):
        return [plate_of(m, n, "zinc")]
    out = [plate_of(m, n, "bracket" if n in (2, 7) else "zinc")]
    y = CARD
    if n == 7:
        return out + stood(ribbon50(m, arts), x - 0.6, Z7)
    if n == 2:
        return out + stood(
            ports.dsub(shell(m), arts, 37, 0, 0, y, "d37", size=D37, posts=False)
            + [ports.standoff(m, s * 31.2, 0, y, 5.4, 2.7, "gold") for s in (-1, 1)],
            x,
            Z2,
            -90,
        )
    face = "w3" if n == 3 else "w5"
    sock = ports.dsub(shell(m), arts, 15, 0, 0, y, face, size=W3, posts=False)
    if n == 3:
        return out + stood(sock + [ports.standoff(m, s * 16.4, 0, y, 5.4, 2.7, "gold") for s in (-1, 1)], x, Z3)
    out += stood(sock, x, Z6)
    out += [geo.cylinder("bore", 1.5, y, y + 0.12, "y", m["void"], (x, z), 12) for z in (106.3, 73.8)]
    for name, z, mat in (("rxlk", RXLK, "lens_rxlk"), ("cnct", CNCT, "lens_cnct")):
        st = [
            (ports.circle(2.5, 14), y - 1),
            (ports.circle(2.5, 14), y + 1.2),
            (ports.circle(1.8, 14), y + 2.6),
            (ports.circle(0.7, 14), y + 3.2),
        ]
        out += tag(f"lamp_{name}", ports.turned("led", st, m[mat], x - 0.6, z, False, True))
    for word, z, h in (("RXLK", 63.6, 1.7), ("CNCT", 46.1, 1.7), ("DOMAIN RING", 34.8, 12.6)):
        rect, aspect = arts["w_" + word]
        out.append(geo.decal("d_word", h * aspect, h, (x - 0.4, y + 0.1, z), (-1, 0, 0), (0, 0, 1), m["decal"], rect))
    return out
