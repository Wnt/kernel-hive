"""The I/O drawers of the RS/6000 S80 as one sees them in their racks, the filler panels, the power strip and the cables behind. Places from the
service guide's drawings; the colours are ESTIMATE."""

from machines.rs6000s80 import layout as lay

F = lay.FACE
L = lay.MID - lay.PANEL_W / 2  # left edge of the 19-inch panels, seen from the front
RL = -lay.MID - lay.PANEL_W / 2  # and from the rear


def px(x):
    return L + lay.fx(x)


def blower(s, x0, x1, z0, z1):
    s.slab(x0, x1, F - 7, F + 2, z0, z1, "grille", "case", False)
    for x in (x0 + 7.2, x1 - 7.2):
        s.rod(x, 0, (z0 + z1) / 2, 6.2, F - 7, F - 14, "case2", n=16)
        s.bolt(x, (z0 + z1) / 2, F - 13.9, 4.6, 1.2, "zinc")


def handle(s, x, z0, z1):
    s.wire(
        [(x, F, z0), (x, F - 26, z0), (x, F - 32, z0 + 8), (x, F - 32, z1 - 8), (x, F - 26, z1), (x, F, z1)],
        5,
        "case2",
        8,
    )


def cd_tray(s, z, back=F - 9.0, sheet=None):
    """Drawer of the CD-ROM drive: its lip fills the slot printed on the cover."""
    x0, x1 = px(229.5), px(446.5)
    a, b = z + lay.fz(783), z + lay.fz(758)
    s.slab(x0, x1, back - 2, back + 3, a, b, "case", "case")
    y1 = back + 135
    s.block(x0 + 3, x1 - 3, back + 3, y1, a + 3, a + 7, "tray")
    x, y = (x0 + x1) / 2, back + 72
    for r, h in ((60, 0.4), (56, 0.8)):  # the well for the disc
        s.rod(x, y, 0, r, a + 7 - 0.1, a + 7 + h, "dark" if r == 60 else "case2", "z", 28)
    s.rod(x, y, 0, 15, a + 7, a + 9.5, "zinc2", "z", 16)


def flap(s, z):
    x0, x1 = px(262), px(421)
    s.slab(x0, x1, F - 9.2, F - 7.6, z + lay.fz(712), z + lay.fz(703), "dark", "dark")


def media(s, z, primary):
    """Cover of the media bay with what looks through it; the CD-ROM's slot and the diskette's are open behind."""
    x0, x1, z0, z1 = px(194), px(489), z + lay.fz(953), z + lay.fz(532)
    y = F - 9
    pic = "media1" if primary else "media2"
    if primary:
        a, b, c, d = px(228), px(448), z + lay.fz(784), z + lay.fz(757)
        w, h = x1 - x0, z1 - z0
        u = lambda p: (p - x0) / w  # noqa: E731
        v = lambda q: (q - z0) / h  # noqa: E731
        for p, q, r, t in ((x0, x1, z0, c), (x0, x1, d, z1), (x0, a, c, d), (b, x1, c, d)):
            s.front(p, q, r, t, y, s.bit(pic, (u(p), v(r), u(q), v(t))))
        s.well(a, b, c, d, y, F + 170, "dark", "void")
    else:
        s.front(x0, x1, z0, z1, y, pic)
    s.sides(x0, x1, y, F + 2, z0, z1, "case", False)
    for x in (227, 456):
        s.rod(px(x), 0, z + lay.fz(562), 6.2, y, y - 7, "case2", n=16)
        s.bolt(px(x), z + lay.fz(562), y - 6.9, 4.6, 1.2, "zinc")
    if primary:
        # diskette drive: slot with its thumb notch, button; tape drive below
        s.block(px(259), px(424), y - 1.2, y + 0.5, z + lay.fz(714), z + lay.fz(712), "case2")
        s.block(px(259), px(424), y - 1.2, y + 0.5, z + lay.fz(703), z + lay.fz(701), "case2")
        s.block(px(381), px(402), y - 3, y + 0.5, z + lay.fz(734), z + lay.fz(724), "case")
        s.block(px(419), px(448), y - 2, y + 0.5, z + lay.fz(811), z + lay.fz(806), "case")


def bank(s, z, mesh):
    """Frame that covers the disks; its window is perforated sheet."""
    x0, x1, z0, z1 = px(500), px(957), z + lay.fz(953), z + lay.fz(532)
    a, b = x0 + (x1 - x0) * 0.055, x1 - (x1 - x0) * 0.055
    c, d = z0 + (z1 - z0) * 0.085, z1 - (z1 - z0) * 0.185
    y = F - 9
    for p, q, r, t in ((x0, x1, z0, c), (x0, x1, d, z1), (x0, a, c, d), (b, x1, c, d)):
        s.front(p, q, r, t, y, "case")
    s.sides(x0, x1, y, F + 2, z0, z1, "case", False)
    s.sides(a, b, y, y + 5, c, d, "case2", False)
    for x in (x0 + 12, x1 - 12):
        s.rod(x, 0, z1 - 17, 6.2, y, y - 7, "case2", n=16)
        s.bolt(x, z1 - 17, y - 6.9, 4.6, 1.2, "zinc")
    mesh.append((a, b, c, d, y + 3))


def disks(s, z):
    s.front(px(505), px(955), z + lay.fz(952), z + lay.fz(580), F + 6, "disks")


def front(s, top, primary, mesh, parts=None):
    """A whole drawer from the front; `top` is its upper edge."""
    z = top - 10 * lay.U
    s.slab(L, L + lay.PANEL_W, F, F + 3, top - 2 * lay.U + 0.6, top - 0.6, "case", "case", False)
    blower(s, px(380), px(759), top - 2 * lay.U + 2, top - 2)
    s.front(L, L + lay.PANEL_W, z + 0.6, z + 8 * lay.U - 0.6, F, "face")
    s.sides(L, L + lay.PANEL_W, F, F + 3, z + 0.6, z + 8 * lay.U - 0.6, "case", False)
    for x0, x1 in ((189, 567), (576, 954)):
        blower(s, px(x0), px(x1), z + lay.fz(513), z + lay.fz(374))
    for x in (166.5, 976):
        handle(s, px(x), z + lay.fz(866), z + lay.fz(467))
    media(s, z, primary)
    disks(s, z)
    bank(s, z, mesh)


def fillers(s):
    for top, n in lay.FILL:
        z0, z1 = top - n * lay.U + 1, top - 1
        s.slab(L, L + lay.PANEL_W, F - 6, F + 3, z0, z1, "case", "case", False)
        k = int((z1 - z0 - 20) / 11.1)
        a = (z0 + z1) / 2 - k * 11.1 / 2
        for i in range(k):
            s.front(L + 22, L + lay.PANEL_W - 22, a + i * 11.1, a + (i + 1) * 11.1, F - 6.2, "louvre")


# --- the rear ----------------------------------------------------------------------------------------------------------------------
def depth_back(unit):
    return lay.DEEP[unit] - F - lay.DRAWER_D


def qx(x):
    return RL + lay.rx(x)


def back(s, unit, top, primary):
    y = depth_back(unit)
    z = top - 10 * lay.U
    s.front(RL, RL + lay.PANEL_W, z + 0.6, z + 8 * lay.U - 0.6, y, "back1" if primary else "back2")
    s.sides(RL, RL + lay.PANEL_W, y, y + 3, z + 0.6, z + 8 * lay.U - 0.6, "chassis", False)
    s.block(RL + 20, RL + 462, y + 3, y + lay.DRAWER_D - 6, z + 1, z + 8 * lay.U - 0.8, "chassis")
    for x in (1307, 1711):  # handles of the supplies
        s.block(qx(x + 6), qx(x + 128), y - 5, y, z + lay.rz(692), z + lay.rz(686), "zinc")
    for x in (1512, 1916):
        lead(s, unit, qx(x - 0.5), z + lay.rz(517), y)


def lead(s, unit, x, z, y):
    s.block(x - 13, x + 13, y - 26, y - 1, z - 8, z + 8, "cord")


def outlet(i):
    x0, x1, z0, z1 = lay.PDU
    return (x0 + x1) / 2, z0 + (1032 - 793 - 34.7 * i) / 255 * (z1 - z0)


def uprights(s, rear=False):
    """The two pairs of mounting rails the drawers and fillers are screwed to."""
    x = RL if rear else L
    for a in (x - 1, x + lay.PANEL_W - 20):
        y = depth_back("io1") if rear else F
        s.block(a, a + 21, y + 3.2, y + 7, 134, lay.EIA, "rack")


def strip(s):
    """Power strip on the hinge-side column with its mains lead."""
    y = 52.0
    x0, x1, z0, z1 = lay.PDU_BOX
    s.slab(x0 + 2, x1 - 2, y + 16, y + 60, z0 + 4, z1, "case", "case", False)
    a, b, c, d = lay.PDU
    s.slab(a, b, y, y + 40, c, d, "strip", "case2", False)
    x = (a + b) / 2
    s.rod(x, 0, c + 20, 15, y, y - 16, "case2", n=16)
    s.cord(
        [
            (x, y - 10, c + 20),
            (x, y - 26, c + 14),
            (x + 4, y - 24, c - 20),
            (x + 10, y + 10, 70),
            (x + 20, y + 40, 22),
            (x + 20, y + 190, 10),
        ],
        8.5,
        "cord",
        8,
    )


def cords(s, rows=(0, 1)):
    """Mains leads of the four supplies of a rack to outlets CP1 to CP4."""
    for i in rows:
        top = lay.DRAWERS[i]
        z = top - 10 * lay.U
        for k, x in enumerate((1512, 1916)):
            y = lay.DEEP["io1"] - F - lay.DRAWER_D
            n = 2 * i + k
            ox, oz = outlet(n)
            p = (qx(x - 0.5), y - 24, z + lay.rz(517))
            s.block(ox - 12, ox + 12, 26, 53, oz - 8, oz + 8, "cord")
            lane = -183
            low = z + lay.rz(480) + 9 - 9 * k
            s.cord([p, (p[0] - 10, y - 34, p[2] + 6), (p[0] - 50, y - 30 - 6 * k, low), (-150, y - 28 - 6 * k, low - 4), (lane + 6 * k, 30 - 5 * n, low - 60), (lane + 5 * n - 8, 24, (low + oz) / 2 - 60), (lane - 4, 16, oz + 14), (ox + 8, 12, oz + 2), (ox, 28, oz)], 3.9, "cord", 6)  # fmt: skip
