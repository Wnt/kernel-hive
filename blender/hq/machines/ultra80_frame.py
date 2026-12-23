"""What the Sun Ultra 80 and the Sun Blade 1000 share inside their common enclosure: bare chassis, power supply, peripheral cage with
its drives, disk cage, fans, fan bracket, loudspeaker. Plain functions: each takes a `Shop` (material and atlas of the machine) first,
returns a list of Blender objects in the enclosure's own frame (ultra80_case.py) and takes what differs between the two as arguments.

Use: `s = Shop(m["inside"], arts["<key>"])`; the atlas must hold `ultra80_frame_art.pictures()` and the patches of its `COLOURS`.

Places come from Sun's straight photo of the open Ultra 80 (kasikirja-U80_left_zoom.jpg) through `place()`: its scale at the opening is
known from the chassis (538 x 440 mm) and at the main board from the 20.32 mm pitch of the card slots, which gives the camera's distance.
Drives and their openings follow the closed model's drive bezel instead, 8 mm lower than the photo has them.
Depths (x) that no photo shows: service manual 805-6618, exploded view and removal drawings, by eye. See ultra80.sources.md, "Inside".
"""

import math

import geo
import pipeline as pl

from machines import dim8100_boards as boards
from machines import ultra80_case as uc

XC = uc.XC
OPEN = -118.0  # the chassis's edge at the open side
TRAY = 13.0  # sheet that carries the main board; the power supply lies behind it
FLOOR = 79.0  # sheet behind the disks and drives, in front of the partition
WALL = -61.0  # partition between the main board and the drives
Z0, Z1 = 11.1, 446.5
FRONT = -256.5
FANS = (226.0, 86.0)  # middle height of the two 120 mm fans: processors, cards
FAN_X, FAN_Y = -48.0, (-64.0, -102.0)
PSU = (
    24.0,
    114.0,
    32.0,
    279.6,
    26.5,
    427.5,
)  # x, y, z limits; it has to pass the opening in the rear sheet, and its leads fold up in front of it
HOLE = (-98.0, 56.0, 292.0, 432.0)  # opening of the front sheet for the peripheral cage: x, z
BAY = (-112.0, 52.0, -242.0, -111.0, 19.5, 194.0)  # disk cage
CELLS = (117.0, 95.7)  # its two shelves
SPEAKER = (-130.0, 246.0)
CD_Z, FD_Z = (382.8, 424.2), (293.4, 318.8)


def place(px, py, x):
    """Pixel of the photo of the open side -> (y, z) for something `x` mm from the middle of the enclosure."""
    s = 0.5335 * (1 + (x - OPEN) / 840)
    return 11.0 - (px - 521) * s, 226.2 - (py - 437) * s


METAL = ("zinc", "zinclight", "zincdark", "lid")  # colours that are bare galvanised steel


class Shop:
    """Workbench of one machine: its inside material and atlas. `steel` is the same atlas as bare galvanised steel."""

    def __init__(self, mat, sheet):
        self.mat, self.sheet = mat, sheet
        self.steel = mat.copy()
        self.steel.name = mat.name + "_steel"
        for key, v in (("Metallic", 0.6), ("Roughness", 0.4)):
            self.steel.node_tree.nodes["Principled BSDF"].inputs[key].default_value = v

    def kit(self, origin=(0, 0, 0), axes=boards.ROOM):
        return boards.Kit({"dim": self.sheet}, origin, axes)

    def paint(self, ob, col):
        """Give a geo object the machine's one inside material, in one colour of its atlas."""
        me = ob.data
        me.materials.clear()
        me.materials.append(self.steel if col in METAL else self.mat)
        uv = self.sheet["patch"][col]
        for d in pl.layer(me, "art").data:
            d.uv = uv
        for p in me.polygons:
            p.material_index = 0
        return ob

    def plate(self, pts, axis, a, b, holes=(), col="zinc", name="plate"):
        """Sheet between a and b along `axis` with an outline (4 limits or points) and round-cornered holes (u0, u1, v0, v1[, r])."""
        if not isinstance(pts[0], tuple):
            u0, u1, v0, v1 = pts
            pts = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
        ob = geo.prism(name, pts, axis, a, b, None)
        if holes:
            for u0, u1, v0, v1, *r in holes:
                q = geo.rrect(
                    u1 - u0, v1 - v0, r[0] if r else 1.5, 5 if r and r[0] > 6 else 1, (u0 + u1) / 2, (v0 + v1) / 2
                )
                geo.cut(
                    ob, [geo.prism("c", q, axis, a - 1, b + 1, None)]
                )  # one by one: some openings run into each other
        return self.paint(ob, col)


def done(k, s, name):
    """Object of a kit; its faces in the colours of METAL, and the perforated sheets, get the steel material."""
    ob = k.make("bits_" + name, s.mat)
    me = ob.data
    spots = [s.sheet["patch"][c] for c in METAL]
    fields = [s.sheet["rects"][n][0] for n in s.sheet["rects"] if n in ("f_floor", "f_front", "f_psu") or n[:2] == "m_"]
    uv = me.uv_layers["art"].data
    metal = []
    for p in me.polygons:
        u, v = (sum(uv[i].uv[j] for i in p.loop_indices) / p.loop_total for j in (0, 1))
        if any(abs(u - a) + abs(v - b) < 1e-5 for a, b in spots) or any(
            a < u < c and b < v < d for a, b, c, d in fields
        ):
            metal.append(p.index)
    if metal:
        me.materials.append(s.steel)
        for i in metal:
            me.polygons[i].material_index = 1
    return ob


def galvanise(s, obs):
    """The closed model's own sheets that only show in the open machine become the same steel: roof, bottom, inner side of the rear."""
    inner = None
    for ob in obs:
        n = ob.name.split(".")[0]
        if n == "ventb":  # the vents' print seen from inside
            if inner is None:
                nodes = ob.data.materials[0].node_tree.nodes
                tex = next(q.image.filepath for q in nodes if q.type == "TEX_IMAGE")
                inner = pl.material("vent_inside", "#98a2a4", 0.4, 0.6, tex=tex, blend=True)
            ob.data.materials.clear()
            ob.data.materials.append(inner)
        elif n in ("roof", "bottom", "pan"):
            s.paint(ob, "zinc")
        elif n in ("rear", "rib", "ribs", "lance", "tongue"):
            me = ob.data
            me.materials.append(s.steel)
            uv = pl.layer(me, "art").data
            for p in me.polygons:
                if p.normal.y < -0.5:
                    p.material_index = len(me.materials) - 1
                    for i in p.loop_indices:
                        uv[i].uv = s.sheet["patch"]["zinc"]


def screw(k, at, axis=(0, 0), r=3.2):
    """Pan head at a point; axis = (ry, rx) turns it from +z."""
    k.at(*at, 0, *axis).tube([(r, 0), (r, 1.1), (r * 0.6, 2.0)], "steel", "z", 10)
    k.at()


# --- chassis --------------------------------------------------------------------------------


def chassis(s, notch=(-124.0, -107.0), lead_hole=(-59.6, 24.0, 398.0, 437.0), cable_hole=(-70.0, -26.0, 54.0, 112.0)):
    """Sheets of the frame behind the covers. notch: opening in the shelf (y) for the drive cables; lead_hole: cut-out of the
    board's sheet (y, z) through which the supply's leads come; cable_hole: the same for the disks' cable."""
    out = [
        # compartment of the power supply, behind the right cover
        s.plate([(79, -97), (122, -61), (122, 278.6), (120.8, 278.6), (120.8, -60.4), (79, -95.4)], "z", Z0, 439.6),
        s.plate([(79, -97), (122, -61), (122, 278.6), (79, 278.6)], "z", 439.6, 440.8),
        s.plate((WALL, 278.6, Z0, Z1 - 1.2), "x", TRAY, TRAY + 1.2, [lead_hole, cable_hole]),
        s.plate((-256, WALL, Z0, Z1 - 1.2), "x", FLOOR, FLOOR + 1.2),
        # partition: an opening for each fan and one for the leads
        s.plate((OPEN, FLOOR, Z0, Z1 - 1.2), "y", WALL, WALL + 1.2, [
            (FAN_X - 63, FAN_X + 60, FANS[0] - 63, FANS[0] + 63, 8), (FAN_X - 63, FAN_X + 60, FANS[1] - 63, FANS[1] + 63, 8), (-104, 8, 298, 432, 8), (6, 70, 48, 140, 6),
        ]),
        s.plate((-108, FLOOR, Z0, Z1 - 1.2), "y", FRONT, FRONT + 1.2, [(*HOLE, 2.0)]),
        # shelf under the drives, open at the rear for their cables
        s.plate([(-113, -255), (FLOOR, -255), (FLOOR, WALL), (-113, WALL), (-113, notch[1]), (66, notch[1]), (66, notch[0]), (-113, notch[0])], "z", 290.2, 291.2,
                [(-99 + 11 * i, -94.4 + 11 * i, -101, -68, 2.2) for i in range(7)]),
        s.plate([(-246, 290.4), (notch[0] - 1, 290.4), (notch[0] - 14, 270), (-232, 270)], "x", -113.6, -112.6, [(-212, -203, 272.5, 286, 0.6)]),
    ]  # fmt: skip
    k = s.kit()
    # folded rim round the open side
    y0, y1 = -257.4, 279.0
    k.bx(OPEN, OPEN + 1.2, y0, y1, Z1 - 9, Z1, "zinclight")
    k.bx(OPEN, OPEN + 1.2, y0, y1, Z0 - 1, Z0 + 9, "zinclight")
    k.bx(OPEN, OPEN + 1.2, y1 - 6, y1, 170, Z1, "zinclight")
    k.bx(OPEN, OPEN + 1.2, y1 - 0.8, y1, Z0, 170, "zinclight")
    k.bx(OPEN, OPEN + 1.2, y0, y0 + 11, Z0, Z1, "zinclight")
    k.bx(OPEN, OPEN + 1.2, WALL - 2.5, WALL + 1.2, Z0, Z1, "zinclight")
    k.bx(OPEN, OPEN + 11, y0, y0 + 1.2, Z0, Z1, "zinc")
    # perforated fields: behind the disks towards the right cover's louvres, and in the front sheet
    k.bx(FLOOR - 0.3, FLOOR, -254, -152, 148, 288, "zinc", xn="f_floor", xp=None)
    k.bx(-105, 77, FRONT + 1.2, FRONT + 1.5, 16, 284, "zinc", yp="f_front", yn=None)
    k.bx(-105, 77, FRONT - 0.3, FRONT, 16, 284, "zinc", yn="f_front", yp=None)
    for i in range(8):  # ledge that the card brackets are screwed to, open where a bracket passes
        z = uc.card_z(i) + 10.1
        k.bx(-106.6, -105.2, 264, 278, z - 1.6, z + 1.6, "zinc")
    # flange beside the access panel: deep above the cards, a narrow edge beside them
    k.bx(-101.4, -99.3, 266, 281.6, 168, 440.5, "zinc")
    k.bx(-101.4, -99.3, 278.8, 281.6, 11.5, 168, "zinc")
    # power switch and lamp behind the drive bezel (service manual, figure 7-3), interlock switch on the shelf's flap
    k.at(XC - 68, FRONT + 1.4, 277, 0, 0, -90).tube([(5, 0), (5, 9), (3.4, 9.2), (3.4, 15)], "black", "z", 10)
    k.at()
    k.bx(XC - 80, XC - 74, FRONT + 2, FRONT + 14, 279, 285, "wred")
    k.bx(-116.4, -108, -211.6, -203.4, 273, 285.6, "nylon")
    for z in (60, 170, 340, 420):  # stand-offs of the main board
        for y in (240, 110, -10):
            if not (z > 380 and y < 0):
                k.at(TRAY, y, z, 0, -90).tube([(3.2, 0), (3.2, 3.2)], "zincdark", "z", 8)
    k.at()
    return [*out, done(k, s, "chassis")]


def slot_tabs(s, slots):
    """Folded ends of the card brackets in `slots` with their screws, on the ledge inside the open side."""
    k = s.kit()
    for i in slots:
        z = uc.card_z(i)
        k.bx(-107.8, -106.8, 265, 277.4, z - 7, z + 7, "steel")
        screw(k, (-107.8, 271, z - 4), (-90, 0), 3.0)
    return done(k, s, "tabs")


# --- power supply ---------------------------------------------------------------------------


def power_supply(s, box=PSU, label=True):
    """Box behind the supply's rear plate (the closed model's), open at that end behind the plate's vents."""
    x0, x1, y0, y1, z0, z1 = box
    k = s.kit()
    k.bx(x0, x1, y0, y1, z0, z1, "zinc", yn="f_psu", yp=None)
    k.bx(x0 + 1, x1 - 1, y1 - 28, y1 - 27, z0 + 1, z1 - 1, "black")  # the dark inside, seen through the vents
    k.bx(x0 + 1, x0 + 1.4, y1 - 27, y1, z0 + 1, z1 - 1, "zincdark", xn=None)
    k.bx(x1 - 1.4, x1 - 1, y1 - 27, y1, z0 + 1, z1 - 1, "zincdark", xp=None)
    for z, y, w, col in (
        (372, 236, 30, "alu"),
        (330, 240, 22, "wyellow"),
        (262, 238, 34, "alu"),
        (150, 238, 26, "copper"),
        (94, 240, 26, "nylon"),
    ):
        k.bx(60, 60 + w, y + 12, y + 24, z - 12, z + 12, col)
    if label:
        k.quad(
            [
                (x1 - 5, y1 - 4, z1 + 0.2),
                (x0 + 5, y1 - 4, z1 + 0.2),
                (x0 + 5, y1 - 66, z1 + 0.2),
                (x1 - 5, y1 - 66, z1 + 0.2),
            ],
            "f_psulabel",
        )
    for y in (y0 + 14, 110, y1 - 16):
        for z in (z0 + 10, z1 - 10):
            k.at(x0, y, z, 0, -90).tube([(2.8, 0), (2.8, 0.6), (1.8, 1.2)], "steel", "z", 8)
    k.at()
    return [done(k, s, "psu")]


# --- drives at the top front ----------------------------------------------------------------


def peripheral_cage(s, filler=True):
    """Steel cage for two 5.25 in drives and one 3.5 in drive; it slides out forwards. filler: metal panel in the free middle bay."""
    half = 75.0
    round_ = [
        (-160 + 30 * (1 - math.sin(math.pi / 2 * i / 7)), 430 - 30 * (1 - math.cos(math.pi / 2 * i / 7)))
        for i in range(8)
    ]
    side = [(-256.6, 327.6), (-160, 327.6), *round_[::-1], (-256.6, 430)]

    def p(a, b, c, d):
        u, v = [place(q / 3 + 560, 0, -96)[0] for q in (b, a)], [place(0, q / 3, -96)[1] - 8 for q in (d, c)]
        return (*u, *v)

    holes = [
        p(*q)
        for q in (
            (940, 1115, 208, 270),
            (1215, 1318, 208, 270),
            (1143, 1188, 232, 335),
            (930, 1083, 362, 435),
            (1150, 1310, 360, 470),
            (905, 1112, 455, 568),
            (1215, 1308, 484, 565),
            (1145, 1185, 538, 630),
            (943, 1110, 643, 678),
        )
    ]
    low = [(-256.6, 291.8), (-157, 291.8), (-157, 327.6), (-256.6, 327.6)]
    out = [
        s.plate(side, "x", XC - half - 1, XC - half, holes), s.plate(side, "x", XC + half, XC + half + 1, holes),
        s.plate(low, "x", XC - 53, XC - 52, [(-206, -186, 312, 328.6, 6), (-240, -224, 300, 322, 1)]), s.plate(low, "x", XC + 52, XC + 53, [(-206, -186, 312, 328.6, 6)]),
        s.plate([(XC - half, -256.6), (XC + half, -256.6), (XC + half, -160), (XC - half, -160)], "z", 326.6, 327.6, [(XC - 40, XC + 40, -240, -180, 4)]),
        # flange against the front sheet, with an opening for each drive
        s.plate((XC - 78, XC + 78, 290.6, 433), "y", -257.8, -256.6, [(XC - 73.6, XC + 74, 381.6, 425.4), (XC - 74, XC + 74, 328.6, 372.6), (XC - 51.4, XC + 51.4, 292.6, 319.6)]),
    ]  # fmt: skip
    k = s.kit()
    for x in (XC - 76, XC + 76):
        for z in (376.8, 324):
            screw(k, (x, -257.8, z), (0, 90), 2.4)
    for z in (404, 391):  # screws that hold the CD drive
        screw(k, (XC - half - 1, -172 - (404 - z) * 4, z), (-90, 0), 2.4)
    if filler:
        k.bx(XC - 73, XC + 73, -262, -261, 330, 371.4, "zincdark")
        for sx in (-1, 1):
            x = sorted((XC + sx * 73, XC + sx * 72))
            k.bx(*x, -261, -228, 340, 362, "zincdark")
    return [*out, done(k, s, "cage")]


def optical_drive(s, z=CD_Z, face=-292.0, back=-110.0):
    """5.25 in CD-ROM drive in the upper bay; the photo shows its rear end reach y = -110."""
    k = s.kit()
    x0, x1 = XC - 73, XC + 73
    k.bx(x0, x1, face + 4, back, *z, "lid", yp="f_cdrear")
    k.bx(x0 + 0.2, x1 - 0.2, face, face + 4, z[0] + 0.1, z[1] - 0.1, "ivory", yn="f_cd")
    k.bx(x0 + 14, x1 - 14, face - 1.0, face, z[1] - 21.6, z[1] - 7.4, "ivory")  # lip of the tray
    k.bx(x0 + 6, x1 - 6, face + 20, back - 12, z[1], z[1] + 0.4, "zinc", zn=None)
    return [done(k, s, "cd")]


def floppy_drive(s, z=FD_Z, face=-292.0, back=-146.0):
    k = s.kit()
    x0, x1 = XC - 50.8, XC + 50.8
    k.bx(x0, x1, face + 4, back, *z, "lid")
    k.bx(x0 + 0.2, x1 - 0.2, face, face + 4, z[0] + 0.1, z[1] - 0.1, "ivory", yn="f_fd")
    k.bx(x0 + 20, x0 + 65, back, back + 4, z[0] + 3, z[0] + 11, "black")
    k.bx(x1 - 24, x1 - 10, back, back + 4, z[0] + 3, z[0] + 11, "nylon")
    k.bx(x0 + 8, x1 - 8, face + 14, back - 10, z[1], z[1] + 0.4, "zinc")
    k.bx(x0 + 4, x1 - 4, face + 20, back - 2, z[0] - 0.3, z[0], "pcbg")
    return [done(k, s, "fd")]


# --- disks ----------------------------------------------------------------------------------


def drive_cage(s, col="purple", box=BAY, cells=CELLS):
    """Plastic cage open to the left, with foam pads between the disks and the SCSI board behind it."""
    x0, x1, y0, y1, z0, z1 = box
    tall = [(x0 + 24, x0 + 64), (x0 + 76, x0 + 104), (x0 + 116, x1 - 14)]
    rows = [(z0 + 9, cells[1] - 8), (cells[0] + 8, z1 - 9)]
    windows = [(a, b, c, d, 5) for a, b in tall for c, d in rows]
    out = [
        s.plate((x0, x1, z0, z1), "y", y1 - 2.6, y1, windows, col), s.plate((x0, x1, z0, z1), "y", y0, y0 + 2.6, windows, col),
        s.plate((x0, x1, y0 + 2.6, y1 - 2.6), "z", z1 - 2.8, z1, [], col), s.plate((x0, x1, y0 + 2.6, y1 - 2.6), "z", z0, z0 + 2.8, [], col),
    ]  # fmt: skip
    k = s.kit()
    for z in cells:
        k.bx(x0 + 2, x1, y0 + 2.6, y1 - 2.6, z - 1.2, z + 1.2, col)
    for c in (z0, z1, *cells):  # raised lip round the mouth of each cell
        for y in (y0, y1 - 6.4):
            k.bx(x0 - 0.8, x0 + 3, y, y + 6.4, max(z0, c - 3), min(z1, c + 3), col)
    for a, b in (
        (z1 - 8, z1 - 2.9),
        (cells[0] + 1.3, cells[0] + 14),
        (cells[1] - 6.4, cells[1] - 1.3),
        (z0 + 2.9, z0 + 14.4),
    ):  # foam
        k.bx(x0 + 3, x1 - 12, y0 + 8, y1 - 10, a, b, "foam")
    for a, b in ((cells[0] + 14, z1 - 40), (z0 + 16, z0 + 46)):  # steel strip that a carrier's latch pulls against
        k.bx(x0 - 0.6, x0 + 5, y1 - 9.6, y1 - 6.4, a, b, "zinclight")
    # SCSI board: its tongue with the plugs stands above the cage
    k.bx(x1 + 3, x1 + 4.6, y0 - 1, y1 + 1, z0 + 1, z1 + 42, "pcbg", xn="f_plane")
    for z in (50.8, 151.0):
        k.bx(x1 - 9, x1 + 3, y0 + 26, y0 + 76, z - 4.4, z + 4.4, "black")
        k.bx(x1 - 9.2, x1 - 9, y0 + 29, y0 + 73, z - 1.6, z + 1.6, "gold")
    k.bx(x1 - 6, x1 + 3, -226, -176, z1 + 24, z1 + 32, "black")  # disk and CD cable
    k.bx(x1 - 6, x1 + 3, -166, -146, z1 + 10, z1 + 20, "nylon")  # power
    return [*out, done(k, s, "drive_cage")]


def disk(s, z=(36.5, 65.0), y=(-240.0, -129.0), back=40.0):
    """3.5 in SCSI disk in its carrier: handle and latch at the open side."""
    k = s.kit()
    x0 = BAY[0] - 2.0
    k.bx(x0, x0 + 9, *y, *z, "aludark", xn="f_disk")
    k.bx(x0 + 9, back, y[0] + 3, y[1] - 6, z[0] + 2.4, z[1] - 2.6, "cast")
    k.bx(x0 + 12, back - 14, y[0] + 6, y[1] - 9, z[1] - 2.6, z[1] - 1.6, "hdblack")
    a, b = y[0] + 20, y[1] - 18
    k.quad(
        [(x0 + 20, b, z[1] - 1.5), (x0 + 20, a, z[1] - 1.5), (x0 + 72, a, z[1] - 1.5), (x0 + 72, b, z[1] - 1.5)],
        "f_disklabel",
    )
    k.bx(x0 + 14, back - 2, y[0] + 6, y[1] - 9, z[0] + 1, z[0] + 2.4, "pcbg")
    for i, w in enumerate((22, 16, 24, 12)):
        k.bx(
            x0 + 22 + 30 * i,
            x0 + 22 + 30 * i + w,
            y[0] + 22 + 9 * i,
            y[0] + 22 + 9 * i + w,
            z[0] - 0.4,
            z[0] + 1,
            "chip",
        )
    k.bx(back, back + 2.2, -212, -170, 47, 54.6, "black")
    for yy in (y[0] + 2.8, y[1] - 6):  # guide rails of the carrier
        k.bx(x0 + 9, back - 30, yy - 1, yy + 1.2, z[0] + 6, z[0] + 11, "aludark")
    return [done(k, s, "disk")]


def torque_tool(s, col="green"):
    """Torque driver for the board screws in its green carrier, kept in the narrow middle cell (Ultra 80 manual 9.6, Blade 1000 photo)."""
    k = s.kit()
    x, z = BAY[0] + 2.0, (CELLS[0] + CELLS[1]) / 2
    k.bx(x, x + 3, -236, -120, z - 7, z + 7, col)
    k.bx(x - 3, x, -211, -140, z - 9, z + 9, col)
    k.bx(x + 3, x + 78, -206, -150, z - 6.5, z - 4.5, col)
    k.lead(
        [(x + 7, -146, z), (x + 7, -190, z), (x + 9, -199, z), (x + 20, -201, z), (x + 74, -201, z)], 2.4, "steel", 6, 3
    )
    k.at(x + 7, -146, z, 0, 0, 90).tube([(5, -10), (5, 14), (3, 15)], "black", "z", 10)
    k.at()
    return [done(k, s, "tool")]


# --- cooling --------------------------------------------------------------------------------


def fan(s, i, lead=None, half=59.5):
    """120 mm fan number i (0 processors, 1 cards), 38 mm deep. lead: points of its two-wire lead, ending in the board's plug."""
    k = s.kit()
    cx, cz = FAN_X, FANS[i]
    y1, y0 = FAN_Y
    r, n = half - 2.4, 36
    ring = [(math.cos(2 * math.pi * (j + 0.5) / n), math.sin(2 * math.pi * (j + 0.5) / n)) for j in range(n)]
    rows = []
    for y in (y0, y1):
        for d in (0, 4.5) if y == y0 else (-4.5, 0):
            if y == y0:  # the intake side is a round flared ring, only the side of the boards is square
                sq = [(c * half, q * half) for c, q in ring]
            else:
                sq = [(c / max(abs(c), abs(q)), q / max(abs(c), abs(q))) for c, q in ring]
                sq = [(a * half * f, b * half * f) for a, b in sq for f in (1 if abs(a) + abs(b) < 1.86 else 0.95,)]
            rows.append(
                (
                    k._add([(cx + r * c, y + d, cz + r * q) for c, q in ring]),
                    k._add([(cx + a, y + d, cz + b) for a, b in sq]),
                )
            )
    body = [k._add([(cx + (r + 1.6) * c, y, cz + (r + 1.6) * q) for c, q in ring]) for y in (y0 + 4.5, y1 - 4.5)]
    for j in range(n):
        e = (j + 1) % n
        for (a, b), (c, d) in ((rows[0], rows[1]), (rows[2], rows[3])):  # square flanges
            k.poly([a + e, b + e, b + j, a + j], "fan")
            k.poly([c + j, d + j, d + e, c + e], "fan")
            k.poly([b + j, b + e, d + e, d + j], "fan")
        k.poly([rows[0][0] + j, rows[3][0] + j, rows[3][0] + e, rows[0][0] + e], "fan")  # bore
        k.poly([body[0] + j, body[0] + e, body[1] + e, body[1] + j], "fan")
    k.at(cx, y0 + 5, cz).tube([(19, 0), (20, 2), (20, 27)], "fanlight", "y", 24)
    k.at()
    for j in range(7):
        t = 2 * math.pi * j / 7
        g = []
        for q in range(4):
            rad = 19 + (r - 21) * q / 3
            tw, dt = 13 - 2.6 * q, 0.36 + 0.02 * q
            g.append(
                [
                    (
                        cx + rad * math.cos(t + 0.16 * q + e * dt),
                        y0 + 18 + e * tw,
                        cz + rad * math.sin(t + 0.16 * q + e * dt),
                    )
                    for e in (-1, 1)
                ]
            )
        for a, b in zip(g, g[1:], strict=False):
            for f in ((a[0], b[0], b[1], a[1]), (a[1], b[1], b[0], a[0])):
                m = k._add(f)
                k.poly([m, m + 1, m + 2, m + 3], "fanlight")
    for j in range(4):  # struts and the plate with the sticker, on the side of the boards
        a = math.radians(45 + 90 * j)
        k.wire(
            [
                (cx + 16 * math.cos(a), y1 - 3, cz + 16 * math.sin(a)),
                (cx + (r + 1) * math.cos(a), y1 - 3, cz + (r + 1) * math.sin(a)),
            ],
            2.6,
            "fan",
            6,
        )
    k.at(cx, y1 - 6, cz).tube([(28, 0), (28, 5.4)], "fan", "y", 28)
    k.quad([(19.7, 5.5, -19.7), (-19.7, 5.5, -19.7), (-19.7, 5.5, 19.7), (19.7, 5.5, 19.7)], "f_hub")
    k.at()
    if lead:
        k.twist(lead, 0.8, ("wred", "wblack"), 5)
        x, y, z = lead[-1]
        k.bx(x - 1, x + 9, y - 5, y + 5, z - 3.4, z + 3.4, "nylon")
    return [done(k, s, f"fan{i}")]


def fan_bracket(s, guides, col="purple"):
    """Plastic frame that both fans drop into; `guides`: heights of the boards whose front edges run in its slots, on the partition's far side."""
    x0, x1, y0, y1 = -112.0, 14.0, -106.5, -61.6
    out = []
    for i, c in enumerate(FANS):
        a, b = c - 64.0, c + (63.6 if i == 0 else 66)
        out.append(
            s.plate(
                (x0, x1, a, b), "y", y0, y0 + 2.2, [(FAN_X - 57, FAN_X + 57, c - 57, c + 57, 40)], col, "bits_plate"
            )
        )
        k = s.kit()
        k.bx(x0, x1, y0 + 2.2, y1, b - 2.2, b, col)
        k.bx(x0, x1, y0 + 2.2, y1, a, a + 2.2, col)
        k.bx(x1 - 1.6, x1, y0 + 2.2, y1, a + 2.2, b - 2.2, col)
        for z in (a + 2.2, b - 11):  # ribs that hold the fan's rear flange
            k.bx(x0 + 2, x1 - 2, y1 - 1.6, y1, z, z + 8.8, col)
        for z in (c - 34, c + 28):
            k.bx(x0 - 1.4, x0, y0, y0 + 4, z, z + 8, col)
        out.append(done(k, s, f"bracket{i}"))
    k = s.kit()
    k.bx(x0, x1, -84, -82, 152.0, 162.0, col)
    for z in guides:
        for d in (-3.6, 1.8):
            k.bx(x0 + 1, x0 + 60, -61.6, -52.0, z + d, z + d + 1.8, col)
        k.bx(x0 + 1, x0 + 60, -61.6, -60.0, z - 1.8, z + 1.8, col)
    return [*out, done(k, s, "guides")]


def speaker(s):
    """16 ohm loudspeaker: the magnet looks at the open side, sound goes out through the louvres of the right cover."""
    k = s.kit()
    y, z = SPEAKER
    k.at(FLOOR - 0.4, y, z, 0, -90).tube(
        [
            (35, 0),
            (35, 1.6),
            (32.6, 2.2, "steel"),
            (31, 9),
            (22, 17),
            (16.6, 18.6),
            (16.6, 21, "zinclight"),
            (15.6, 31),
        ],
        "steel",
        "z",
        28,
    )
    for i in range(10):
        a = 2 * math.pi * i / 10
        c, q = math.cos(a), math.sin(a)
        k.at(FLOOR - 13.6, y + 27.0 * c, z + 27.0 * q, 0, -90).tube([(3.6, 0), (3.6, 1.2)], "black", "z", 8)
    k.at()
    k.bx(FLOOR - 5, FLOOR - 2.4, y + 31, y + 41, z - 6, z + 6, "copper")
    screw(k, (FLOOR - 2.6, y, z - 38), (-90, 0), 3)
    k.bx(FLOOR - 2.4, FLOOR - 0.6, y - 6, y + 6, z - 43, z - 33, "steel")
    return [done(k, s, "speaker")]
