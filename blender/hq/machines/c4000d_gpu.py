"""The reference GeForce GTX 980 and the leads that feed it. The place and the side towards the glass are the closed model's;
the face, the back plate and the ends follow the straight photos of the card. Sources: c4000d.sources.md, "Inside"."""

import math

import geo

from machines import c4000d_layout as lay
from machines import c4000d_rear as rear
from machines.c4000d_case import TOP, B, W
from machines.c4000d_shop import bx, pic

Y0, Y1 = B - 290.5, B - 23.5  # front and rear end
XO, XI = -36.0, 62.0  # edge towards the glass, edge towards the motherboard
FACE = 213.6
PLATE = B - 13.7  # where the bracket stands, inside the case's rear wall


def from_below(d, e):
    """mm from the bracket's end and from the outer edge -> (x, y)."""
    return XO + e, Y1 - d


def card(s, m):
    out = []
    long = (0, Y0 - Y1, 0)
    # shroud with the fan's mouth cut through its face
    bx_, by_ = from_below(*lay.BLOWER[:2])
    body = geo.box(
        "solid", (XI - XO - 1, Y1 - Y0, 249.2 - FACE), ((XO + XI) / 2, (Y0 + Y1) / 2, FACE), s.inside, 1.2, 1
    )
    geo.cut(body, [geo.cylinder("c", lay.BLOWER[2], FACE - 5, FACE + 24, "z", None, (bx_, by_), 40)])
    face = ("gpuface", (0, 0, -1), (XI, Y1, 0), long, (XO - XI, 0, 0))
    end = ("gpuend", (0, -1, 0), (XO, 0, FACE), (XI - XO, 0, 0), (0, 0, 35.6))
    s.dress(body, "ink", [face, end])
    out.append(body)
    k = s.kit()
    pic(k, "gpuside", (XO - 0.06, (Y0 + Y1) / 2, 234.3), (0, -1, 0), (0, 0, 1), Y1 - Y0, 40.7)
    pic(k, "gpuside", (XI - 0.4, (Y0 + Y1) / 2, 234.3), (0, 1, 0), (0, 0, 1), Y1 - Y0, 40.7)
    # board, contacts and the name beside them
    bx(k, XO + 0.6, XI + 4, Y0 + 0.6, Y1 + 9, 249.4, 251.0, "edge")
    bx(k, XI + 4, 75.4, B - 160.4, B - 70.8, 249.4, 251.0, "pcb")
    for z, right in ((249.36, (0, -1, 0)), (251.04, (0, 1, 0))):
        pic(k, "gpupcb", (68.6, B - 115.6, z), right, (-1, 0, 0), 89.6, 13.6)
    for i in range(5):  # contacts of the bridge between two cards, on the outer edge
        bx(k, XO - 1.8, XO + 1, B - 70 + 7.4 * i, B - 64 + 7.4 * i, 249.5, 250.9, "gold")
    for d in (255.0, 270.5):  # the two power sockets look out of the side
        bx(k, XO - 0.2, XO + 8, B - d - 6.9, B - d + 6.9, 229.6, 239.4, "plug")
        pic(k, "p6", (XO - 0.24, B - d, 234.4), (0, -1, 0), (0, 0, 1), 13.8, 9.6)
    # blower: rings, blades and turned hub
    k.at(bx_, by_, FACE, rx=180)
    r = lay.BLOWER[2]
    k.ring([(r + 3.0, -1), (r + 3.0, 0.9), (r + 0.1, 0.9), (r + 0.1, -3)], "silver", 40)
    k.tube(
        [(18.5, -13), (18.5, -2.6), (17.4, -1.8), (15.4, -1.8), (15.0, -2.6), (14.4, -1.9), (0.5, -1.7)], "alu", "z", 28
    )
    k.tube([(23, -23), (23, -9), (18.6, -8.6)], "ink", "z", 28)
    for i in range(44):
        t = math.tau * i / 44
        a, b = (23 * math.cos(t), 23 * math.sin(t)), ((r - 1.6) * math.cos(t + 0.16), (r - 1.6) * math.sin(t + 0.16))
        n = k._add([(*a, -22), (*b, -22), (*b, -4.6), (*a, -8.6)])
        k.poly([n, n + 1, n + 2, n + 3], "chip")
        k.poly([n + 3, n + 2, n + 1, n], "chip")
    # what joins the shroud to the bracket: black duct, DisplayPort and HDMI bodies, DVI block
    bx(k, XO, XI - 2, Y1 - 1, PLATE - 1.2, 231.4, 248.8, "ink")
    bx(k, XO, XI - 2, Y1 - 1, PLATE - 1.2, FACE, 231.4, "silver")
    bx(k, -9, 27, PLATE - 1.2, PLATE - 1.0, 220, 226, "tin")
    out.append(s.done(k, "card"))
    back = geo.box("solid", (XI - XO, Y1 - Y0, 2.2), ((XO + XI) / 2, (Y0 + Y1) / 2, 252.8), s.inside, 0.5, 1)
    out.append(s.dress(back, "ink", [("gpuback", (0, 0, 1), (XI, Y0, 0), (0, Y1 - Y0, 0), (XO - XI, 0, 0))]))
    bracket = rear.card_bracket(m, s.arts)
    for ob in bracket:
        geo.move(ob, (0, PLATE - (B - 11.75), 0))
        ob.name = "bracket"
    x = W - 81
    out += bracket
    k = s.kit()
    bx(k, x - 49.4, x + 49.4, PLATE - 1.1, PLATE - 0.6, TOP - 246.4, TOP - 208.4, "nickel")
    for i in (1, 2):  # feet that turn outwards over the ledges
        z = TOP - 197 - 20.25 * i
        bx(k, -25.0, -15.0, PLATE - 1.1, B - 4.0, z + 5.4, z + 6.6, "nickel")
    out.append(s.done(k, "plate", True))
    return out


def screws(m, s):
    """The six screws at the rear that hold the card and the power supply."""
    out = []
    for i in (1, 2):
        out += rear.screw(m, s.arts, 136.5, 196.5 + 20.25 * i, 2.9, B - rear.POCKET + 1.4)
    for rx, dz in rear.PSU_SCREWS:
        out += rear.screw(m, s.arts, rx, dz, 3.4)
    return out


def leads(s, m):
    """Closed model's plugs and eight leads; below the shroud they end in the plug for the supply, which hangs free."""
    from machines import c4000d_in as shut

    out = shut.gpu_leads(m, s.arts)
    for ob in out:
        ob.name = "lead"
    k = s.kit()
    bx(k, 26.4, 45.6, B - 366, B - 356, 47, 63, "plug")
    pic(k, "p8", (36, B - 361, 46.96), (1, 0, 0), (0, -1, 0), 18.2, 9.8)
    for d in (255.0, 270.5):
        pic(k, "p6", (-35.98, B - d, 234), (0, 1, 0), (0, 0, 1), 12.8, 9.4)
    out.append(s.done(k, "plug"))
    return out
