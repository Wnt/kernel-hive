"""Inside the LK40 keyboard: key boards, transmitter, loudspeaker, brackets.  Frame of gt40_desk.keyboard: x from the
middle, y from the front edge, z from the desk.  "Plane" is the flat key plane that gt40_desk.lay puts on the slope."""

import math

import bits
import geo
import inside as ins
import pipeline as pl
from machines.gt40 import art as gt40_art, desk as gt40_desk
from machines.gt40 import keyboard_art as ka
from machines.gt40.inside import fit

W, D = gt40_desk.W, gt40_desk.D
FLOOR = gt40_desk.FOOT + gt40_desk.SKIN
U = gt40_desk.U
X0 = gt40_art.KX - W / 2 - 0.75 * U - 13.8  # left edge of the large board
REAR, UNDER, THICK = 44.6, -28.0, 1.6  # plane: rear edge of the boards, their underside (1.5 in below the key tops)
TOP = UNDER + THICK
FRAME = TOP + 15.2
PADX = gt40_art.PX - W / 2 + U  # middle of the cursor pad
SENDER = (70.0, 116.0, FLOOR + 8.0)  # middle of the M7011 and its underside
SPEAKER = (-29.0, 129.0)
SOCKET = ka.at(1492, 585)
SIDES = ((-120.0, -69.6), (140.5, 191.0))


def metals(a, materials):
    sheet = pl.material("bits", "#ffffff", 0.47, tex=f"{a}/gt40k_inside.png", shine=f"{a}/gt40k_shine.png")
    return {**materials(a), "bits": sheet, "boards": sheet}


def kit(arts):
    return bits.Kit(arts["in_uv"], arts["in_rects"])


def slope(x, y, z):
    """Plane -> keyboard."""
    t = gt40_desk.TILT
    h = gt40_desk.ztop(gt40_desk.Y_TOP - 5.6) + 5.6 * math.tan(t)
    return x, gt40_desk.Y_TOP + y * math.cos(t) - z * math.sin(t), h + y * math.sin(t) + z * math.cos(t)


def keyframe(k, x0, x1, keys, rows):
    """Channels of bright metal, one under each key row, between two side rails; plungers with their springs."""
    for r in range(rows):
        y = -(r + 0.5) * U
        k.box(x1 - x0 - 22, 17.6, FRAME - TOP, "bright", (x0 + x1) / 2, y, TOP + 0.05)
    for x in (x0 + 5.6, x1 - 5.6):
        k.box(11, rows * U + 2, FRAME - TOP + 1.6, "bright", x, -rows * U / 2, TOP + 0.05)
        for r in range(rows):
            k.at(x, -(r + 0.5) * U, FRAME + 1.6)
            k.screw(2.4, 0, 1.2)
        k.at()
    for q in keys:
        n = 3 if q.w > 60 else 1
        for i in range(n):
            k.at(q.x + q.w / 2 + (i - (n - 1) / 2) * 60, -(q.y + q.h / 2), FRAME)
            k.tube(
                [
                    (4.6, 0),
                    (4.6, 1.6),
                    (3.6, 1.8, "magnet"),
                    (3.6, 7.6, "stem"),
                    (2.2, 7.7, "stem"),
                    (2.2, 13.0, "stem"),
                ],
                "keyframe",
                "z",
                8,
            )
    k.at()


def main_board(m, arts):
    k = kit(arts)
    keys = [q for q in gt40_art.keys() if q.x > X0]
    x1 = X0 + ka.BOARD[0]
    keyframe(k, X0, x1, keys, 5)
    cx, cy = X0 + ka.BOARD[0] / 2, REAR - ka.BOARD[1] / 2
    base = bits.Matrix.Translation((cx, cy, TOP))
    for i, q in enumerate(ka.PARTS):
        k.m = base
        fit(k, q, i, True)

    def on(px, py):
        x, y = ka.at(px, py)
        k.at(cx + x, cy + y, TOP)

    on(1093, 590)
    k.m = k.m @ bits.Matrix.Rotation(-math.pi / 2, 4, "Z")
    k.box(17.4, 52, 4.6, "socket", z=0.2)
    k.box(14, 51, 3.0, "rom", z=4.8, top="romtop")
    on(833, 618)
    k.box(20, 9, 5, "bright", z=0.3)
    k.box(5, 5, 3.4, "black", z=5.3)
    on(1492, 585)
    k.box(56, 9, 9, "black", z=0.2)
    k.at()
    return [
        k.make("bits_keys", m["bits"]),
        ins.plate(m, arts["in_boards"], "keys", "keys", X0, x1, REAR - ka.BOARD[1], REAR, TOP),
    ]


def cursor_board(m, arts):
    k = kit(arts)
    x0, x1 = PADX - 28, PADX + 28
    keyframe(k, x0, x1, [q for q in gt40_art.keys() if q.x < X0], 4)
    pcb = ins.plate(m, arts["in_boards"], "cursor", "cursor", x0, x1, REAR - 124, REAR - 18, TOP)
    return [k.make("bits_cursor", m["bits"]), pcb]


def split_caps(caps):
    """Keycaps of the cursor pad as an object of their own: (main, pad)."""
    pad = caps.copy()
    pad.data = caps.data.copy()
    pad.name = "caps_pad"
    geo.bpy.context.collection.objects.link(pad)
    for ob, left in ((caps, True), (pad, False)):
        bm = geo.bmesh.new()
        bm.from_mesh(ob.data)
        gone = [f for f in bm.faces if (f.calc_center_median().x < X0) == left]
        geo.bmesh.ops.delete(bm, geom=gone, context="FACES")
        bm.to_mesh(ob.data)
        bm.free()
    return caps, pad


def base_inside(m, arts):
    """Dark brackets that carry the two key boards, the holder of the switch, the clamp of the cord."""
    k = kit(arts)
    for x0, x1 in (*SIDES, (PADX - 19.5, PADX + 19.5)):
        f, r = slope(0, -80, UNDER - 0.3), slope(0, 34, UNDER - 0.3)
        for x in (x0 + 0.8, x1 - 0.8):
            n = k._add(
                [
                    (x + d, y, z)
                    for d in (-0.8, 0.8)
                    for y, z in ((f[1], FLOOR), (r[1], FLOOR), (r[1], r[2]), (f[1], f[2]))
                ]
            )
            for q in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
                k.poly([n + i for i in q], "keyframe")
        n = k._add([(x0, f[1], f[2]), (x1, f[1], f[2]), (x1, r[1], r[2]), (x0, r[1], r[2])])
        k.poly([n, n + 1, n + 2, n + 3], "keyframe")
        k.box(x1 - x0, 1.6, r[2] - FLOOR, "keyframe", (x0 + x1) / 2, r[1], FLOOR)
    x, z = gt40_desk.SWITCH
    k.box(40, 1.6, z + 8 - FLOOR, "bright", x, D - 7.6, FLOOR)
    k.box(40, 12, 1.6, "bright", x, D - 13, FLOOR)
    k.box(13, 16, 20, "black", x, D - 14.5, z - 10, floor=True)
    for s in (-1, 1):
        k.box(3, 6, 0.8, "brass", x + s * 3.5, D - 25, z - 1, floor=True)
        k.at(x + s * 14, D - 6.8, z)
        k.tube([(2.8, 0), (2.8, 1), (2.0, 1.6)], "solder", "y", 10)
        k.at()
    ex = gt40_desk.EXIT
    k.box(20, 9, 13, "black", ex[0] + 4, D - 14, FLOOR)
    k.wire(ins.smooth([(ex[0], D - 1, ex[2]), (ex[0], D - 9, 17), (ex[0] + 6, D - 24, 14)], 4), 3.0, "black", 8)
    for dx in (-55, 55):  # posts of the transmitter board
        for dy in (-26, 26):
            k.at(SENDER[0] + dx, SENDER[1] + dy, FLOOR)
            k.tube([(3.0, 0), (3.0, 7.9)], "bright", "z", 6)
    return [k.make("bits_kbase", m["bits"])]


def lid_inside(m, arts):
    """Four tabs inside the lid that take its screws."""
    k = kit(arts)
    for x in (-150, 118):
        k.box(14, 12, 1.6, "keyframe", x, 9.0, FLOOR + 0.1, floor=True)
        k.box(14, 1.4, 15, "keyframe", x, 3.4, FLOOR + 0.1, floor=True)
        k.box(14, 9, 1.6, "keyframe", x, D - 7.0, FLOOR + 0.1, floor=True)
        k.box(14, 1.4, 15, "keyframe", x, D - 2.9, FLOOR + 0.1, floor=True)
    return [k.make("bits_lidtabs", m["bits"])]


def screws(m, arts):
    k = kit(arts)
    for x in (-150, 118):
        for y in (9.0, D - 8.0):
            k.at(x, y, 0)
            k.tube([(3.4, 5.7), (1.7, 7.4), (1.7, 14.4)], "solder", "z", 12)
            k.box(5.6, 0.8, 0.1, "black", 0, 0, 5.62, floor=True)
    return [k.make("bits_lidscrews", m["bits"])]


def sender(m, arts):
    """M7011: turns each key code into the serial signal."""
    k = kit(arts)
    x, y, z = SENDER
    w, h = ka.TRANSMIT
    base = bits.Matrix.Translation((x, y, z + THICK))
    for i, q in enumerate(ka.M7011):
        k.m = base
        fit(k, q, i, True)
    k.at(x - 12, y + h / 2 - 8, z + THICK)
    k.box(56, 9, 8.6, "black", z=0.1)
    k.at(x + 48, y + h / 2 - 6, z + THICK)
    k.box(22, 6, 7, "nylon", z=0.1)
    for dx in (-55, 55):
        for dy in (-26, 26):
            k.at(x + dx, y + dy, z + THICK)
            k.screw(2.8, 0, 1.6)
    k.at()
    return [
        k.make("bits_sender", m["bits"]),
        ins.plate(m, arts["in_boards"], "m7011", "m7011", x - w / 2, x + w / 2, y - h / 2, y + h / 2, z + THICK),
    ]


def loudspeaker(m, arts):
    """Cone up, on a square frame of about 70."""
    k = kit(arts)
    x, y = SPEAKER
    k.at(x, y, FLOOR)
    k.tube([(14, 0), (14, 9), (17, 10), (32, 17), (32, 18.4), (31, 18.6)], "magnet", "z", 24)
    k.box(70, 70, 1.4, "bright", z=17.0, floor=True)
    k.at(x, y, 0)
    ins.turned_top(k, 32, FLOOR + 19.0, "speaker", 32)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.at(x + sx * 30, y + sy * 30, FLOOR)
            k.tube([(2.4, 0), (2.4, 17)], "bright", "z", 6)
            k.at(x + sx * 30, y + sy * 30, FLOOR + 18.4)
            k.screw(2.6, 0, 1.4)
    k.at()
    k.box(7, 5, 2, "phenol", x + 31.5, y, FLOOR + 14, floor=True)
    return [k.make("bits_speaker", m["bits"])]


def plugs(m, arts):
    """Plug of the ribbon on the large board (built in the plane) and of the short flat cable on the cursor board."""
    k = kit(arts)
    cx, cy = X0 + ka.BOARD[0] / 2 + SOCKET[0], REAR - ka.BOARD[1] / 2 + SOCKET[1]
    k.box(52, 7, 5.4, "sinkblack", cx, cy, TOP + 9.3)
    return [k.make("bits_kplug", m["bits"])], (cx, cy + 3.6, TOP + 12)
