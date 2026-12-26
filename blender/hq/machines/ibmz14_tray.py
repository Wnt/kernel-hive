"""The console of the IBM z14: a steel frame on hinges in front of two drawers of frame Z, with the flat display and the keyboard of the
two Support Elements. Sizes SCALED from the photograph on the letter pitch of its keys and the shape of the glass."""

import geo

from machines import ibmz14_layout as lay
from machines.ibmz14_art import key_boxes

Y = 44.0  # depth of the steel's face


def frame(s):
    x0, x1, z0, z1 = lay.TRAY
    w, h = x1 - x0, z1 - z0
    s.picture("tray", (w, h), x0, z0, Y)
    s.quad([(x1, Y + 14, z0), (x0, Y + 14, z0), (x0, Y + 14, z1), (x1, Y + 14, z1)], s.uv["zx_black"] * 2)
    for a, b, c, d in ((x0, x1, z0, z0 + 2), (x0, x1, z1 - 2, z1), (x0, x0 + 2, z0, z1), (x1 - 2, x1, z0, z1)):
        s.block(a, b, Y - 9 if c != z1 - 2 else Y - 13, Y + 14, c, d, "zx_black")
    for x in (x0 + 78, x0 + 425):  # the display hangs on two bright hinges
        s.block(x, x + 62, Y - 5, Y, z1 - 46, z1 - 24, "zx_steel")
        s.block(x + 64, x + 122, Y - 5, Y, z1 - 58, z1 - 36, "zx_steel")
        s.rod(0, Y - 7, z1 - 47, 5, x, x + 122, "zx_steel2", "x", 8)
    for z in (z0 + 16, z1 - 16):  # its own hinge pins at the right, and the knobs that hold it at the left
        s.rod(x1 - 8, Y - 6, 0, 6, z - 14, z + 14, "zx_steel", "z", 8)
    for z in (z0 + 90, z1 - 60):
        s.rod(x0 + 14, 0, z, 8, Y - 34, Y, "zx_steel", "y", 10)
    for x, z in ((x0 + 40, 820), (x1 - 128, 872)):
        s.rod(x, 0, z, 8, Y - 26, Y, "zx_steel", "y", 10)


def display(s):
    """Body of the display; the glass is an object of its own."""
    x0, x1, z0, z1 = lay.BEZEL
    f, b = Y - 24, Y - 1
    a, c, e, g = lay.GLASS
    size = (x1 - x0, z1 - z0)
    for p in ((x0, z0, x1, e), (x0, g, x1, z1), (x0, e, a, g), (c, e, x1, g)):
        s.front(p[0], p[2], p[1], p[3], f, s.bit("bezel", size, (p[0] - x0, p[1] - z0, p[2] - x0, p[3] - z0)))
    for q in ((x0, x0 + 1.5, z0, z1), (x1 - 1.5, x1, z0, z1), (x0, x1, z0, z0 + 1.5), (x0, x1, z1 - 1.5, z1)):
        s.block(q[0], q[1], f + 0.2, b, q[2], q[3], "zx_deep")
    # signal and power plugs at its lower left corner
    for z, h, w in ((933, 22, 44), (900, 13, 34)):
        s.block(x0 - 34, x0 - 34 + w, Y - 20, Y - 4, z, z + h, "zx_black2")
        s.block(x0 - 14, x0 - 6, Y - 20.6, Y - 20, z + 1, z + h - 1, "zx_red")


def keyboard(s):
    x0, x1, z0, z1 = lay.KEYS
    size = (x1 - x0, z1 - z0)
    top, low = Y - 12, Y - 9
    s.front(x0, x1, z0, z1, low, s.rects["keyboard"][0])
    s.block(x0, x1, low + 0.3, Y, z0, z1, "zx_black")
    for _, a, b, c, d in key_boxes():
        s.proud(x0 + a, x0 + c, z0 + b, z0 + d, top, low, s.bit("keyboard", size, (a, b, c, d)))
    s.block(lay.WRIST[0], lay.WRIST[1], Y - 14, Y, lay.WRIST[2], lay.WRIST[3], "zx_black")
    s.rod(lay.WRIST[0] + 24, 0, lay.WRIST[2] + 20, 7, Y - 14.6, Y - 13, "zx_void", "y", 12)


def glass(m):
    a, b, c, d = lay.GLASS
    x = lay.FRAMES["z"] + (a + b) / 2
    pair = geo.crt_glass(
        b - a, d - c, 0, lay.Y0 + Y - 23.2, (c + d) / 2, (b - a - 1.6, d - c - 1.0), m["glass"], m["glass"]
    )
    for o in pair:
        geo.move(o, (x, 0, 0))
    return pair
