"""Small units inside the ThinkPad X200: backup battery, memory, disk, wireless card, speaker and the audio card.
Each is built on the bench of x200_board.py. Sizes and sources: x200.sources.md, "Inside".
"""

from machines import x200_layout as lay
from machines.x200_board import T, hole


def coin_cell(w):
    x, y, r = lay.CELL
    k = w.kit()
    z = T + 1.1  # it lies on foam
    k.at(x, y, z - 1.0).tube([(r + 0.4, 0), (r + 0.4, 0.4), (r, 0.6), (r, 1.0), (r - 0.8, 1.2)], "cellyellow", "z", 26)
    k.at(x, y + 9.6, z - 1.0).box(10, 4.4, 0.7, "cellyellow")
    k.at(x, y - 9.6, z - 1.0).box(10, 4.4, 0.7, "cellyellow")
    k.at(x, y, z + 0.22).label("celltag", 15, 8)
    k.at(x + 1, y - 13.6, z - 0.9).box(26, 7.4, 0.6, "black")
    for i, col in enumerate(("wred", "wblack")):
        k.at().wire(
            [(x - 4 + i * 2, y - 15, z - 0.5), (x - 5 + i * 2.4, y - 20, z + 0.6), (-55 + i * 2, y - 24.4, z + 0.9)],
            0.5,
            col,
            5,
        )
    k.at(-54.0, -53.2, T + 3.05).box(4.8, 4.6, 1.0, "wwhite")
    return [k.make("bits_cell", w.m)]


def memory(w, n):
    """One module, lying flat with its contacts in the socket; chips on both sides."""
    x, way = lay.MEMORY[n]
    mid = sum(lay.MEMORY_Y) / 2
    edge = x + way * 1.2  # end with the contacts
    k = w.kit()
    # frame of the module: a along the contacts, b away from them; seen from below
    k.low(edge + way * 15.0, mid, -12.5, 90 * way)
    k.quad([(-33.8, -15, 1.0), (33.8, -15, 1.0), (33.8, 15, 1.0), (-33.8, 15, 1.0)], "module_a")
    i = k._add(
        [
            (-33.8, -15, 0),
            (33.8, -15, 0),
            (33.8, 15, 0),
            (-33.8, 15, 0),
            (-33.8, -15, 1),
            (33.8, -15, 1),
            (33.8, 15, 1),
            (-33.8, 15, 1),
        ]
    )
    for f in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        k.poly([i + j for j in f], "ram")
    u0, v0, u1, v1 = w.rects["module_b"][0]
    k.poly([i + 3, i + 2, i + 1, i], [(u0, v1), (u1, v1), (u1, v0), (u0, v0)])
    for a in (-25.5, -9.5, 9.5, 25.5):
        k.box(9.0, 11.0, 1.0, "chip", x=a, y=3.4, z=1.0, top="ic:so")
        k.box(9.0, 11.0, 0.9, "chip", x=a, y=3.4, z=-0.9, floor=True)
    k.label("ramlabel", 46, 9, x=-3, y=3.4, z=2.06)
    return [k.make(f"bits_ram{n}", w.m)]


DISK = (45.6, 145.4, -13.4, 56.7, -16.8, -7.4)


def disk(w):
    x0, x1, y0, y1, z0, z1 = DISK
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    k = w.kit()
    k.at(cx + 1.4, cy, z0).box(x1 - x0 - 2.8, y1 - y0, z1 - z0 - 0.2, "alu", taper=0.3, floor=True)
    k.at(x0 + 1.4, cy, z0 + 0.8).box(2.8, 60, 3.0, "socket", floor=True)
    k.at(cx, cy, z1 - 0.18).label("disk", 62, 56, x=-6)
    k.low(cx + 1.2, cy, z0 - 0.03).label("diskboard", 96, 69)
    for s in (-1, 1):  # rubber rails
        y = cy + s * ((y1 - y0) / 2 + 0.75)
        k.at(cx + 2, y, z0 - 0.05).box(94, 1.4, 9.0, "black", taper=0.2, floor=True)
        for i in range(5):
            k.at(cx - 36 + 18 * i, y - s * 1.6, z1 - 0.6).box(5.0, 3.4, 0.6, "black")
    k.at(x1 - 8, cy, z1 - 0.15).box(18, 16, 0.2, "black")  # pull tab
    k.at(x1 - 1.6, cy, z1 - 0.17).box(3.2, y1 - y0, 0.1, "black")  # its fold along the end; it shows beside the keys
    return [k.make("bits_disk", w.m)]


def wireless(w):
    """Wireless card, 51 x 30 mm, in the lower of the two sockets at the right."""
    k = w.kit()
    k.at(61.5, -67.6, -12.9).box(51.0, 30.0, 1.0, "cardgreen", floor=True)
    k.box(46.0, 25.4, 1.4, "steel", x=2.0, z=1.0)
    k.label("wlan", 45, 24.6, x=2.0, z=2.42)
    for i in range(24):
        k.box(1.6, 0.6, 0.04, "gold", x=-24.6, y=(i - 11.5) * 1.1, z=1.0)
    for y, col in ((8, "wgrey"), (0, "wblack")):  # aerial sockets, left open: the leads stay with the display
        k.at(85.0, -67.6 + y, -11.9).tube([(1.2, 0), (1.2, 0.8), (0.5, 0.9)], "gold", "z", 10)
    for y in (-12.6, 12.6):
        k.at(85.0, -67.6 + y, -11.9).screw(1.8, 0, 0.7)
    return [k.make("bits_wlan", w.m)]


def speaker(w):
    k = w.kit()
    k.at(59, -90.8, -9.3).box(46.0, 7.6, 5.6, "blackp", taper=0.3, floor=True)
    k.box(16, 6.0, 0.4, "black", x=-13, z=5.6)
    k.box(5, 5, 1.6, "blackp", x=-25, z=0)
    k.box(5, 5, 1.6, "blackp", x=25, z=0)
    k.at().wire([(78, -88, -6), (84, -86.5, -5), (86, -80, -5.4), (90, -76, -6.4)], 0.6, "wred", 5)
    return [k.make("bits_speaker", w.m)]


def io_card(w):
    """Card at the right front: USB, headphones, microphone, modem and the memory-card slot."""
    pts = [(88.0, -86.0), (143.2, -86.0), (143.2, -18.6), (88.0, -18.6)]
    board = w.slab(
        "bits_io", pts, -13.6, -12.6, "pcbg", None, None, [hole(94, -22, 1.4), hole(138, -36, 1.4), hole(93, -82, 1.4)]
    )
    k = w.kit()
    for x, y in ((94, -22), (138, -36)):
        k.at(x, y, -12.6).tube([(3.2, 0), (3.2, 0.06), (1.5, 0.07)], "copper", "z", 16)
    k.at(108.0, -70.0, -12.6).box(30.0, 31.0, 0.6, "socket")
    k.at(108.0, -72.0, -12.0).box(28.0, 38.0, 3.6, "steel", taper=0.3, floor=True)  # memory-card reader
    k.box(28.2, 11.6, 0.1, "black", y=13.0, z=3.6)  # tape over its rear third
    k.label("cardtag", 24, 3.4, y=-15.6, z=3.65)
    k.at(111.0, -34.5, -12.6).box(36.0, 27.0, 0.8, "cardgreen", z=2.6, floor=True)  # modem on its own small board
    k.box(34.0, 24.0, 1.0, "steel", z=3.4)
    k.label("modem", 32, 21.9, z=4.42)
    k.box(8.0, 16.0, 2.6, "socket", x=-10)
    for y, a, x0, z1, col in (
        (-74, 13.3, 130.0, -5.9, "steel"),
        (-59.5, 9.0, 132.0, -5.0, "socket"),
        (-46, 9.0, 132.0, -5.0, "socket"),
        (-24, 11.0, 131.0, -4.0, "socket"),
    ):
        k.at((x0 + 143.4) / 2, y, -12.6).box(143.4 - x0, a, z1 + 12.6, col)
    for x, y, a, b, h, col in (
        (132, -68, 0, 0, 0, None),
        (128, -56, 5, 5, 1.2, "chip"),
        (126.6, -64, 3, 6, 1.4, "tant"),
        (128, -83, 6, 4, 1.4, "chip"),
        (128, -44, 4, 2, 1.0, "resistor"),
        (94, -30, 5, 3, 1.0, "resistor"),
    ):
        if col:
            k.at(x, y, -12.6).box(a, b, h, col)
    for i in range(26):
        k.at(126 + (i * 7) % 5, -80 + i * 2.2, -12.6).box(1.2, 0.7, 0.5, "captan" if i % 2 else "resistor")
    return [board, k.make("bits_ioparts", w.m)]
