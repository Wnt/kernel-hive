"""The ARM Evaluation System's box coming apart: parts, steps and motions (docs/lab/HQ-MODELS.md, "Machines that open").

Laid out after the museum's two photos of the open box, with and without its memory card, and the close-ups listed in
sources.md. The lid's three screws follow the service manual of the 6502 second processor, which has the same case."""

import math

import bits
import geo
import openable as op
import pipeline as pl
from machines.armeval import model as unit
from machines.armeval import art as prints
from machines.armeval import box
from machines.armeval import layout as lay
from machines import place
from machines.bbc import model as bbc

X, Y, ZB = lay.X, lay.Y, lay.ZB
ZP = 28.4  # underside of the power supply's board
STEPS = ["Undo the three screws of the lid", "Lift the lid off", "Unscrew the memory card and lift it off", "Take the steel sheet off the power supply",
         "Pull off the power leads", "Lift the power supply out", "Unplug the Tube cable and push it out through the opening", "Undo the board and lift it out",
         "Unclip the ARM and pull the chips"]  # fmt: skip


def open_art(a):
    return bbc.art(a) | prints.artwork(a) | prints.inside(a)


def materials(a):
    m = unit.materials(a)
    tex = lambda n, f, r, k=0.0: pl.material(n, "#ffffff", r, k, tex=f"{a}/{f}.png")  # noqa: E731
    return m | {"abits": tex("abits", "arm_inside", 0.46), "aboard": tex("aboard", "arm_board_top", 0.42), "aback": tex("aback", "arm_board_back", 0.5),
                "acard": tex("acard", "arm_card", 0.42), "clamp": pl.material("clamp", "#7d7b77", 0.42, 0.7)}  # fmt: skip


def sheet(m, name, x0, y0, x1, y1, z, top):
    """A printed board: the drawing on top, the solder side below."""
    ob = geo.box("bits_" + name, (x1 - x0, y1 - y0, 1.6), ((x0 + x1) / 2, (y0 + y1) / 2, z - 1.6), m[top], 0)
    ob.data.materials.append(m["aback"])
    box.rect_uv(ob, lambda f: abs(f.normal.z) > 0.5, (0, 0, 1, 1), lambda c: ((c.x - x0) / (x1 - x0), (c.y - y0) / (y1 - y0)))
    for f in ob.data.polygons:
        f.material_index = int(f.normal.z < -0.5)
    return ob


def narrow_socket(k, x, y, z, pins, half, col="socket"):
    """Open chip socket that lies across the box."""
    ln = pins / 2 * 2.54
    k.at(x, y, z, 90)
    for s in (-1, 1):
        k.box(2.8, ln + 0.4, 3.6, col, x=s * half)
        for i in range(pins // 2):
            cx, cy = s * half, (i - (pins / 4 - 0.5)) * 2.54
            q = k._add([(cx + u * 0.45, cy + v * 0.6, 3.64) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
            k.poly([q, q + 1, q + 2, q + 3], "pin")
    for y in (-ln / 2 + 0.8, 0, ln / 2 - 0.8):
        k.box(2 * half - 2.8, 1.8, 3.0, col, y=y)


def discs(k, z, spots):
    """Orange-brown ceramic capacitors between the memory chips; every fourth place has a yellow tantalum bead."""
    for i, (x, y, bead) in enumerate(spots):
        if bead:
            k.at(x, y, z, 90).tube([(0.8, 1.4), (2.1, 2.6), (2.4, 4.2), (1.6, 5.8), (0.4, 6.3)], "tant", "z", 10)
            continue
        k.at(x, y, z, 90 + (i * 7 % 5 - 2) * 3).disc(8.2, (58, 46, 64, 52)[i % 4] * (1 if i % 3 else -1), 2.2)


def fixed_parts(k):
    """Everything soldered to the main board."""
    for ref, part, u, v, pins, style, _ in lay.CHIPS:
        half = 7.62 if style == "wide" else 3.81
        if part == "fixed":
            k.at(X(v), Y(u), ZB, 90).dip(pins, 7.62, ref)
        else:
            narrow_socket(k, X(v), Y(u), ZB, pins, half, "green" if part == "rom" else "socket")
    for v in lay.RAM_V:
        for u in lay.RAM_U:
            k.at(X(v), Y(u), ZB, 90).dip(16, 7.62, "ram")
    gap = [(a + b) / 2 for a, b in zip(lay.RAM_U, lay.RAM_U[1:], strict=False) if b - a < 60]
    discs(k, ZB, [(X(v), Y(u), i % 4 == 3) for v in lay.DISC_V for i, u in enumerate(gap)])
    for i, (u, v, dia) in enumerate(lay.DISCS):
        k.at(X(v), Y(u), ZB, (0, 12, -9)[i % 3]).disc(dia, (62, 70, 55)[i % 3] * (1 if i % 2 else -1), 2.3)
    for i, (u, v, ln, turned) in enumerate(lay.RESISTORS):
        k.at(X(v), Y(u), ZB, 90 * turned).axial(ln, 1.9 if ln > 8 else 1.15, ln + 6, "resistor", f"res{i % 3}")
    u, v = lay.CAN
    k.at(X(v), Y(u), ZB + 4.6, 90).tube([(3.2, -6.6), (4.2, -6.2), (4.2, -4.6), (3.7, -4.2), (4.2, -3.8), (4.2, 6.2), (3.2, 6.6)], "orange", "x", 16)
    for s in (-1, 1):
        k.wire([(s * 6.5, 0, 0), (s * 9, 0, 0), (s * 10, 0, -4.8)], 0.4)
    u, v = lay.XTAL
    k.at(X(v), Y(u), ZB, 180).box(10.6, 12.4, 4.4, "crystal", z=0.5, taper=0.5)
    k.box(11.4, 1.2, 4.9, "crystal", y=-6.6, z=0.3)
    for s in (-1, 1):
        k.wire([(s * 2.4, -7, 2.4), (s * 2.4, -9.4, 2.4), (s * 2.4, -10.2, -0.2)], 0.35)
    # connector of the memory card: 64 springs in two rows
    u, v, n = lay.SKT2
    k.at(X(v), Y(u), ZB)
    k.box(9.6, 94.0, 3.4, "din")
    k.box(8.4, 85.0, 7.2, "din", z=3.4)
    for i in range(n):
        for s in (-1.9, 1.9):
            y = (i - (n - 1) / 2) * 2.54
            q = k._add([(s + a * 0.85, y + b * 0.75, 10.64) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
            k.poly([q, q + 1, q + 2, q + 3], "dinhole")
    for u, v in lay.SPACERS:
        k.at(X(v), Y(u), ZB).tube([(3.9, 0), (4.2, 0.5), (4.2, 18.5), (3.9, 19.0), (2.2, 19.0, "brass"), (2.2, 18.2, "brass")], "nylon", "z", 18)
    # pins of the Tube connector
    x, y = X(lay.PLUG[1]), Y(lay.PLUG[0])
    k.at(x, y, ZB).box(59.0, 8.0, 2.4, "plug")
    for i in range(20):
        for s in (-1.27, 1.27):
            k.at(x + (i - 9.5) * 2.54, y + s, ZB).box(0.6, 0.6, 6.4, "gold", z=2.4)
    for u, v in lay.TABS:
        k.at(X(v), Y(u) - 2, ZB + 3.4).box(4.8, 15.0, 0.8, "pin")
        k.at(X(v), Y(u) + 5, ZB).box(4.8, 1.0, 3.6, "pin")
    # socket of the processor, 21 springs a side
    k.at(X(lay.ARM[1]), Y(lay.ARM[0]), ZB)
    for s in (-1, 1):
        k.box(38.0, 3.6, 5.4, "socket", y=s * 17.2)
        k.box(3.6, 38.0, 5.4, "socket", x=s * 17.2)
        for i in range(21):
            t = (i - 10) * 1.27
            k.box(0.75, 2.2, 0.35, "gold", x=t, y=s * 16.9, z=5.4)
            k.box(2.2, 0.75, 0.35, "gold", x=s * 16.9, y=t, z=5.4)
    k.box(32, 32, 1.6, "socket")
    for u, v, w, d in ((546, 536, 21, 8.4), (1150, 543, 17, 11.6)):  # paper labels; what is written on them is left out
        k.at(X(v), Y(u), ZB).box(w, d, 0.12, "sticker", z=0.02)


def small_screws(k, spots, z, r=3.0, ln=7.0):
    for x, y in spots:
        k.at(x, y, z)
        k.tube([(r, 0.05), (r, 0.9), (r * 0.8, 1.6), (r * 0.45, 1.9)], "pin", "z", 16)
        for w, d in ((r * 1.0, 0.6), (0.6, r * 1.0)):
            k.box(w, d, 0.06, "black", z=1.88)
        k.at(x, y, z + 0.1, 0, 180).tube([(1.3, 0), (1.3, ln - 1.5), (0.4, ln)], "pin", "z", 8)


def main_board(m, uv, rects):
    k = bits.Kit(uv, rects)
    fixed_parts(k)
    return [sheet(m, "aboard", lay.X0, lay.Y0, lay.X0 + lay.W, lay.Y0 + lay.H, ZB, "aboard"), k.make("bits_aparts", m["abits"])]


def memory_card(m, uv, rects):
    """64 chips on a card that stands on three pillars and plugs into the board below."""
    x0, y0, x1, y1 = lay.CARD
    z = lay.CZ + 1.6
    k = bits.Kit(uv, rects)
    for x in lay.CARD_X:
        for y in lay.CARD_Y:
            k.at(x, y, z, 90).dip(16, 7.62, "ram")
    mids = [(a + b) / 2 for a, b in zip(lay.CARD_Y, lay.CARD_Y[1:], strict=False)]
    discs(k, z, [(x, y, i % 4 == 2) for x in lay.CARD_DISC_X for i, y in enumerate(mids)])
    x, y = lay.CARD_CAN
    k.at(x, y, z + 4.2, 90).tube([(3.0, -6.4), (3.9, -6.0), (3.9, -4.6), (3.5, -4.2), (3.9, -3.8), (3.9, 6.0), (3.0, 6.4)], "orange", "x", 16)
    for s in (-1, 1):
        k.wire([(s * 6.3, 0, 0), (s * 8.4, 0, 0), (s * 9.2, 0, -4.4)], 0.4)
    k.at(-1.0, 137.5, z).box(8.6, 17.5, 0.12, "sticker", z=0.02)
    u, v, n = lay.SKT2
    k.at(X(v), Y(u), z)
    for i in range(n):  # solder points of the plug underneath
        for s in (-1.27, 1.27):
            k.at(X(v) + s, Y(u) + (i - (n - 1) / 2) * 2.54, z).box(0.6, 0.6, 1.2, "solder")
    k.at(X(v), Y(u), 0)
    k.box(10.4, 94.0, 7.6, "din", z=lay.CZ - 7.7, floor=True)
    return [sheet(m, "acard", x0, y0, x1, y1, z, "acard"), k.make("bits_acard", m["abits"])]


def processor(m, uv, rects):
    """The ARM in its ceramic carrier, and the sprung frame that holds it down."""
    x, y = X(lay.ARM[1]), Y(lay.ARM[0])
    k = bits.Kit(uv, rects)
    k.at(x, y, ZB + 1.7).box(29.2, 29.2, 2.6, "purple", taper=0.1, floor=True)
    k.box(20.2, 20.2, 0.3, "goldlid", z=2.6)
    k.label("armlid", 19, 19, z=2.94)
    for s in (-1, 1):
        for i in range(21):
            t = (i - 10) * 1.27
            k.box(0.7, 0.3, 1.9, "gold", x=t, y=s * 14.65, z=0.2)
            k.box(0.3, 0.7, 1.9, "gold", x=s * 14.65, y=t, z=0.2)
    chip = k.make("bits_arm", m["abits"])
    z = ZB + 5.9
    ring = geo.box("bits_clamp", (31, 31, 1.0), (x, y, z), m["clamp"], 0)
    geo.cut(ring, [geo.box("t", (23.6, 23.6, 6), (x, y, z - 2), None, 0)], m["clamp"])
    out = [ring]
    for i in range(4):
        a = math.radians(45 + 90 * i)
        arm = geo.box("bits_clamp", (12.6, 7.4, 1.0), (0, 0, 0), m["clamp"], 0)
        geo.cut(arm, [geo.box("t", (4.2, 1.6, 4), (2.6, 0, -1), None, 0)], m["clamp"])
        geo.move(arm, (x + 21.0 * math.cos(a), y + 21.0 * math.sin(a), z), (0, 0, 45 + 90 * i))
        out.append(arm)
    for s in (-1, 1):  # the two pressing bars with their rivets
        out.append(geo.box("bits_clamp", (3.6, 20.0, 0.8), (x + s * 13.6, y, z + 0.9), m["clamp"], 0.3, 1))
        for q in (-6.5, 6.5):
            out.append(geo.cylinder("bits_clamp", 0.9, z + 1.6, z + 2.1, "z", m["clamp"], (x + s * 13.6, y + q), 10))
    return [chip], out


def loose_chips(m, uv, rects):
    out = {}
    for ref, part, u, v, pins, style, _ in lay.CHIPS:
        if part != "fixed":
            k = out.setdefault(part, bits.Kit(uv, rects))
            k.at(X(v), Y(u), ZB, 90).dip(pins, 15.24 if style == "wide" else 7.62, ref, False, 3.6)
    return {n: [k.make("bits_" + n, m["abits"])] for n, k in out.items()}


def outline():
    """Edge of the power supply: a bay for the lid's pillar in front and one for the fuse block at the right."""
    return [(-99.3, 14), (-6.5, 14), (-6.5, 20.5), (6.5, 20.5), (6.5, 14), (99.3, 14), (99.3, 38), (90.3, 38), (90.3, 79), (99.3, 79), (99.3, 95), (-99.3, 95)]


def supply(m, uv, rects):
    """(the supply without its tray, its steel sheet)."""
    out = []
    for name, z, h, pic in (("bits_psuboard", ZP, 1.6, "copper"), ("bits_sheet", ZP + 1.9, 0.8, "warning")):
        ob = geo.prism(name, outline(), "z", z, z + h, m["abits"])
        u, v = uv["pcbg" if pic == "copper" else "plate"]
        r = rects[pic][0]
        box.rect_uv(ob, lambda f: f.normal.z > 0.5, r, lambda c: ((c.x + 100) / 200, (c.y - 13.5) / 82))
        lay_ = pl.layer(ob.data, "art").data
        for f in ob.data.polygons:
            if f.normal.z < 0.5:
                for li in f.loop_indices:
                    lay_[li].uv = (u, v)
        out.append(ob)
    k = bits.Kit(uv, rects)
    top = ZP
    for x, y in box.HOLES:
        k.at(x, y, 0).tube([(3.6, 7.6), (4.0, 8.0), (4.0, top)], "nylon", "z", 16)
        k.tube([(3.4, 7.2), (3.4, 7.7)], "sleeve", "z", 12)
    k.at(-43, 58.5, 0)
    for w, d, x, y in ((94, 1.2, 0, 30.4), (94, 1.2, 0, -30.4), (1.2, 62, 46.4, 0), (1.2, 62, -46.4, 0)):
        k.box(w, d, top - 5.6, "tray", x=x, y=y, z=4.6)
    # transformer with its copper band, seen between the supply and the boards
    k.at(45.5, 76, 0).box(37, 34, 16, "sleeve", z=top - 18)
    k.box(22, 35.6, 18.5, "copper", z=top - 19.6, floor=True)
    k.box(30, 26, 20.6, "yellowtape", z=top - 21, floor=True)
    for x, y, d in ((18, 44, 14), (34, 40, 16), (54, 42, 16), (72, 70, 12), (74, 52, 12)):
        k.at(x, y, top, 0, 180).can(d, 19, "canblue", z=0)
    k.at(91.5, 58.5, 0).box(13, 34, 17, "tray", z=top - 17.4, floor=True)
    k.at(76, 30, 0).box(30, 3, 19, "alu", z=top - 19, floor=True)
    return [out[0], k.make("bits_supply", m["abits"])], [out[1]]


def power_leads(m, uv):
    """Red and black, +5 V and its return, with shrouded push-on ends."""
    k = bits.Kit(uv)
    for i, (u, v) in enumerate(lay.TABS):
        x, y, side = X(v), Y(u), -95.4 if i else -98.2
        k.at(x, y - 11.0, ZB + 1.3).box(3.8, 15.0, 5.2, "wred", taper=0.5, floor=True)
        k.at().wire([(x, y - 17, ZB + 3.8), (side, y - 22, ZB + 5), (side, y - 32, ZB + 8.5), (side + 1.5, 97.4, 22)], 1.2, "wblack" if i else "wred", 8)
    return [k.make("bits_leads", m["abits"])]


def smooth(pts, n=5):
    p = [geo.Vector(q) for q in pts]
    p = [p[0] * 2 - p[1], *p, p[-1] * 2 - p[-2]]
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:], strict=False):
        for i in range(n):
            t = i / n
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3))
    return [*out, p[-2]]


def mains_lead(m, uv):
    """Black sleeved cable from the supply along the right side, and its cores to the switch, the fuse and the cord."""
    k = bits.Kit(uv)
    end = (89.0, 299.0, 24.0)
    way = [(70, 96.4, 17), (74, 112, 21), (85, 136, 23.5), (94.6, 152, 21.5), (92, 186, 23), (89, 216, 23.5), (94, 258, 22), (94.6, 282, 21.5), end]
    k.wire(smooth(way), 3.5, "sleeve", 10)
    sx, sz = box.SWITCH
    for pts, col in (
        ([end, (74, 294, 32), (52, 276, 41), (38, 267, 43), (26, 270, 43), (18, 284, 42), (16.6, 297, 41)], "wblue"),
        ([end, (70, 290, 30), (46, 273, 37), (34, 268, 40), (28, 276, 42), (28.4, 297, 41)], "wbrown"),
        ([(50, 293.0, 36), (46, 284, 38), (38, 277, 40), (33, 282, 42), (31.2, 297, 41)], "wbrown"),
        ([(69.7, 293.4, 37), (62, 283, 41), (45, 274, 44), (30, 276, 46), (21, 287, 44), (19, 297, 42)], "wblue"),
        ([(70.6, 293.4, 35), (72, 284, 38), (80, 284, 36), (90, 292, 30), (92, 304, 28), (88, 312, 27)], "wgreen"),
        ([end, (93, 306, 26), (90, 314, 26)], "wgreen"),
    ):
        k.wire(smooth(pts), 1.25, col, 6)
    for x, col in ((17.4, "wblack"), (29.4, "wred")):
        k.at(x, 307, sz + 0.6).box(7.2, 20, 7.0, col, z=-3.2, taper=0.5, floor=True)
    k.at(36, 270, 42).box(5, 4.6, 4.6, "tie", z=-2.4, floor=True)
    return [k.make("bits_mains", m["abits"])]


def base_inside(m, uv):
    """Posts and clips of the lower case, and the backs of the switch, the fuse and the cord."""
    out = [geo.cylinder("apost", 3.7, 2.2, ZB - 1.65, "z", m["case"], (X(v), Y(u)), 16) for u, v in lay.SCREWS]
    for x, y in box.HOLES:
        ring = [geo.xy([(x + r * math.cos(math.tau * i / 16), y + r * math.sin(math.tau * i / 16)) for i in range(16)], z) for r, z in ((3.7, 2.3), (4.7, 2.3), (4.7, 7.5), (3.7, 7.5))]
        out.append(geo.loft("apost", ring, m["case"], closed=True))
    k = bits.Kit(uv)
    for y in (152, 282):
        k.at(100.2, y, 0).box(1.4, 19, 25, "clip", z=2.6)
        k.box(11, 19, 1.4, "clip", x=-5, z=16.0, floor=True)
        k.box(1.4, 19, 4.4, "clip", x=-10.0, z=16.0, floor=True)
    sx, sz = box.SWITCH
    y1 = box.D - 2.6
    k.at(sx, y1 - 11, sz).box(24.4, 22, 28, "sleeve", z=-14, floor=True)
    for x in (17.4, 29.4):
        k.at(x, y1 - 27, sz + 0.6).box(6.2, 11, 0.8, "pin", z=0, floor=True)
    k.at(box.FUSE[0], 0, box.FUSE[1]).tube([(4.4, 295), (5.6, 296.5), (5.8, 318), (6.8, 321), (6.8, y1 + 1)], "sleeve", "y", 18)
    k.at(box.GLAND[0], 0, box.GLAND[1]).tube([(3.3, 295), (3.5, 295.4), (3.5, y1 - 4), (6.4, y1 - 4, "sleeve"), (6.4, y1 + 1, "sleeve")], "cordw", "y", 16)
    return [*out, k.make("bits_backs", m["abits"])]


def threads(m, uv):
    k = bits.Kit(uv)
    for x, z in box.REAR_SCREWS:
        k.at(x, box.Y1 - 0.4, z, 0, 0, 90).tube([(1.5, 0), (1.5, 11), (0.4, 13)], "pin", "z", 10)
    rear = k.make("bits_threads", m["abits"])
    k = bits.Kit(uv)
    k.at(*box.LID_SCREW, 2.8).tube([(1.5, 0), (1.5, 11), (0.4, 13)], "pin", "z", 10)
    return rear, k.make("bits_threads", m["abits"])


def screw_kit(m, uv, spots, z, ln=7.0):
    k = bits.Kit(uv)
    small_screws(k, spots, z, ln=ln)
    return [k.make("bits_screws", m["abits"])]


def open_kit(a, arts):
    m = materials(a)
    uv, rects = arts["arm_uv"], arts["arm_in"]
    s = unit.outside(m, arts)
    sheet_, steel = supply(m, uv, rects)
    arm, clamp = processor(m, uv, rects)
    ic = loose_chips(m, uv, rects)
    rear, below = threads(m, uv)
    lid_post = geo.cylinder("apillar", 4.4, 4.2, 36.0, "z", m["case"], box.LID_SCREW, 18)
    geo.cut(lid_post, [geo.cylinder("t", 1.7, 0, 18, "z", None, box.LID_SCREW, 12)], m["case"])
    at_rear = [o for o in s["screws"] if min(v.co.y for v in o.data.vertices) > 200]
    new = {
        "base": [*s["base"], *base_inside(m, uv)],
        "lid": [*s["lid"], lid_post],
        "screws_rear": [*at_rear, rear],
        "screws_case": [*(o for o in s["screws"] if o not in at_rear), below],
        "sheet": steel,
        "screws_psu": screw_kit(m, uv, box.HOLES, ZP + 2.7, 12.0),
        "psu": [*sheet_, *s["tray"]],
        "leads": power_leads(m, uv),
        "mains": mains_lead(m, uv),
        "end": s["end"],
        "cable": s["cable"],
        "card": memory_card(m, uv, rects),
        "screws_card": screw_kit(m, uv, [(X(v), Y(u)) for u, v in lay.SPACERS], lay.CZ + 1.6),
        "board": main_board(m, uv, rects),
        "screws_board": screw_kit(m, uv, [(X(v), Y(u)) for u, v in lay.SCREWS], ZB, 6.6),
        "clamp": clamp,
        "arm": arm,
        **ic,
    }
    for parts in new.values():
        place(parts, unit.AT)
        unit.colours(parts, m, arts)
    unit.underside(m, new["base"])

    P, up, spot = op.Part, op.move, lambda x, y, z: (x + unit.AT[0], y + unit.AT[1], z + unit.AT[2])
    bend = spot(0, *box.BEND)
    parts = [
        P("base", "Lower case", new["base"], ao=(1024, 1024), note="The same case that Acorn used for its other second processors, with the switch and the fuse at the rear."),
        P("screws_rear", "Lid screws at the rear", new["screws_rear"], [up(1, (0, 42, 0), (0, 0.6))], note="They go through the black plate into the lid."),
        P("screws_case", "Lid screw underneath", new["screws_case"], [up(1, (0, 0, -40), (0.45, 1))], note="It reaches up into a pillar at the front of the lid."),
        P("panel_lid", "Lid", new["lid"], [up(2, (0, 0, 190), (0, 0.6)), up(2, (0, 90, 60), (0.5, 1))], ao=(1024, 1024),
          note="Its slope follows the BBC Micro's, so that the two stand side by side as one."),
        P("shield_psu", "Steel sheet", new["sheet"], [up(4, (0, 0, 46), (0.4, 1))], "psu", ao=(512, 256), note="It covers the solder side of the power supply, which carries mains voltage."),
        P("screws_psu", "Power supply screws", new["screws_psu"], [up(4, (0, 0, 66), (0, 0.9))], "psu", note="Six screws hold the sheet and the board on white nylon pillars."),
        P("cable_power", "Power leads", new["leads"], [up(5, (0, -6.2, 0), (0, 0.25)), op.hinge(5, spot(-90, 97.4, 22), (1, 0, 0), 75, (0.25, 0.9)), up(5, (0, 6.2, 0), (0.45, 0.7))], "psu",
          note="They bring +5 volts to the board."),
        P("cable_mains", "Mains lead inside the box", new["mains"], [up(5, (0, -14, 0), (0, 0.2)), op.hinge(5, spot(70, 96.4, 17), (1, 0, 0), 12, (0.2, 0.4)), up(5, (0, 24, 0), (0.4, 0.6)),
          up(5, (0, 0, 90), (0.6, 1)), up(5, (40, 0, 0), (0.75, 1))],
          note="It runs from the switch and the fuse at the rear to the power supply at the front."),
        P("psu", "Power supply", new["psu"], [up(6, (0, 0, 44), (0, 0.5)), up(6, (0, -112, 0), (0.35, 1))], ao=(512, 512), note="It stands upside down across the front of the box and gives +5 volts."),
        P("connector_tube", "Tube connector", new["end"], [op.hinge(7, bend, (1, 0, 0), 90, (0, 0.5))], "cable_tube", note="Forty pins join the box to the BBC Micro."),
        P("cable_tube", "Tube cable", new["cable"], [up(7, (0, 0, -48), (0.5, 0.8)), up(7, (-105, 0, 0), (0.8, 1))],
          note="It plugs in under the BBC Micro, which then only looks after the keyboard, the screen and the discs."),
        P("card_memory", "2 MB memory card", new["card"], [up(3, (0, 0, 118), (0.15, 0.7)), up(3, (-138, 0, 0), (0.5, 1))], ao=(512, 512), note="It doubles the memory to 4 MB, 128 times as much as the BBC Micro has."),
        P("screws_card", "Memory card screws", new["screws_card"], [up(3, (0, 0, 142), (0, 0.7)), up(3, (-138, 0, 0), (0.5, 1))], note="They go into three nylon pillars on the main board."),
        P("mainboard", "ARM board", new["board"], [up(8, (0, 0, 3), (0.2, 0.3)), up(8, (0, -40, 0), (0.3, 0.6)), up(8, (0, 0, 52), (0.6, 0.9)), up(8, (0, 40, 0), (0.75, 1))], ao=(1024, 1024),
          note="Acorn part 0148,000. Half of it is memory: 64 chips that hold 2 MB."),
        P("screws_board", "Board screws", new["screws_board"], [up(8, (0, 0, 20), (0, 0.3)), up(8, (0, -40, 0), (0.3, 0.6)), up(8, (0, 0, 56), (0.6, 0.9)), up(8, (0, 40, 0), (0.75, 1))],
          note="Four screws hold the board to the lower case."),
        P("clamp_arm", "Clamp", new["clamp"], [up(9, (0, 0, 70), (0, 0.8))], "mainboard", note="A sprung metal frame that presses the processor against the socket's contacts."),
        P("ic_arm", "ARM processor", new["arm"], [up(9, (0, 0, 36), (0.3, 1))], "mainboard",
          note="The first ARM, made by VLSI Technology in 1986. This chip is why the machine is in the museum."),
        P("ic_tube", "Tube chip", new["ic_tube"], [up(9, (0, 0, 26), (0.2, 1))], "mainboard", note="Acorn's own chip. It passes messages between the ARM and the BBC Micro."),
        P("rom", "Boot ROM", new["rom"], [up(9, (0, 0, 26), (0.2, 1))], "mainboard", note="16 KB with the supervisor program that prints the A* prompt."),
        P("ic_pal", "Programmed logic chips", new["ic_pal"], [up(9, (0, 0, 20), (0.2, 1))], "mainboard", note="Five chips that time the memory and the ROM for the processor."),
    ]  # fmt: skip
    return {"parts": parts, "steps": STEPS, "replaces": ["armbox"], "cables": [], "at": (0, 0, 0), "motions": [up(1, (0, 0, 54), (0, 0.5))]}
