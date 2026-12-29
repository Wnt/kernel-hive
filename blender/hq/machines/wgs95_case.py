"""Case of the Apple Workgroup Server 95 (the Quadra 900/950 case): main housing without its rear face (wgs95_rear.py), the three
front bezels, key switch, buttons and the side cover. Own frame: x = 0 the middle of the body, y = 0 half its depth, z = 0 the desk.
Sizes and grades: wgs95.sources.md."""

import math

import geo
import ports
from commodore import plate
from commodore_live import named
from machines.apple_live import lamp
from parts import mark

XL, XH, XR = -103.0, 82.0, 103.0  # housing from and to, outside of the bezels and of the side cover
YF, YH, YR = -260.0, -235.0, 259.0  # face of the bezels, face and back of the housing
ZB, ZT = 8.0, 473.0  # housing
BX0, BW = -67.0, 170.0  # bezels: left edge, width
FLOP, TAPE, SPK = (396.2, 453.0), (337.0, 394.8), (5.0, 335.2)  # bezels: z from and to
FEET = (-189.0, 193.0)
SLOT_Z = (417.0, 423.6)
LOUVRES = [23.7 + 5.56 * i for i in range(19)]
LAMP, KEY, BUTTONS = (-87.0, 462.4), (-86.0, 402.0), ((-85.9, 310.0), (-85.9, 288.2))
TAPE_AT = {"door": (12.0, 377.0), "leds": ((-28.0, 358.0), (-19.0, 358.0)), "button": (48.0, 354.5)}


def bx(offset):
    return BX0 + offset


def housing(m):
    k = m["case"]
    ob = geo.box("housing", (XH - XL, YR - YH, ZT - ZB), ((XL + XH) / 2, (YH + YR) / 2, ZB), k, 2.2, 3)
    geo.cut(
        ob,
        [
            geo.box(
                "c",
                (XH - XL - 5.6, YR - YH - 6.2, ZT - ZB - 8.4),
                (XL + 3 + (XH - XL - 5.6) / 2, (YH + YR) / 2, ZB + 3.6),
                None,
                0,
            )
        ],
        m["inner"],
    )
    geo.cut(
        ob, [geo.box("c", (18, YR - YH - 12, 440), (XH, (YH + YR) / 2, ZB + 3.6), None, 0)], m["inner"]
    )  # the open side
    # shadow gap under the lid, along the front and the open side
    geo.cut(ob, [geo.box("c", (200, 4, 1.4), (BX0 + 99, YH, 455.4), None, 0)], k)
    # openings behind the bezels: drives above, speaker below
    geo.cut(ob, [geo.box("c", (136, 20, 108), (12, YH, 342), None, 0)], m["inner"])
    geo.cut(ob, [geo.cylinder("c", 60, YH - 9, YH + 9, "y", None, (18, 108), 32)], m["inner"])
    # ridged lid
    tools = [geo.box("c", (1.7, 462, 6), (XL + 12.5 + 11.43 * i, 8, ZT - 0.9), None, 0) for i in range(15)]
    geo.cut(ob, tools, k)
    # light, key switch and the two buttons in the strip beside the bezels
    geo.cut(ob, [geo.box("c", (9.4, 8, 3.8), (LAMP[0], YH, LAMP[1] - 1.9), None, 0)], m["inner"])
    geo.cut(ob, [geo.cylinder("c", 10.8, YH - 5, YH + 1.4, "y", None, KEY, 32)], k)
    geo.cut(ob, [geo.cylinder("c", 8.0, YH - 5, YH + 9, "y", None, q, 28) for q in BUTTONS], m["black"])
    return ob


def feet(m, side):
    """Half-round feet at the foot of both flanks."""
    p = []
    x = XR if side > 0 else XL
    for y in FEET:
        pts = [
            (x - side * 2, y - 9),
            *(
                (x + side * (9 * math.sin(math.radians(t)) + 0.2), y - 9 * math.cos(math.radians(t)))
                for t in range(0, 181, 15)
            ),
            (x - side * 2, y + 9),
        ]
        ob = geo.prism("foot", pts, "z", 0.8, 23.0, m["case"])
        geo.bevel(ob, 0.8, 2, 50)
        p += [ob, geo.box("pad", (6, 11, 0.8), (x + side * 3.6, y, 0), m["pad2"], 0)]
        if side > 0:
            p.append(geo.box("footgap", (0.3, 22, 25), (x + 0.02, y, 0.5 + SPK[0]), m["gap"], 0))
    return p


def tray(name, z0, z1, m):
    """A bezel: hollow behind, 2.6 mm of plastic."""
    k = m["case"]
    ob = geo.box(name, (BW, 26.2, z1 - z0), (BX0 + BW / 2, YF + 13.1, z0), k, 1.3, 3)
    geo.cut(ob, [geo.box("c", (BW - 5.2, 40, z1 - z0 - 5.2), (BX0 + BW / 2, YF + 22.6, z0 + 2.6), None, 0)], m["inner"])
    return ob


def floppy_bezel(m):
    k = m["case"]
    z0, z1 = SLOT_Z
    ob = tray("bezelf", *FLOP, m)
    geo.cut(ob, [geo.box("c", (BW + 8, 14, z1 - z0), (BX0 + BW / 2, YF + 1, z0), None, 0)], k)
    # the hollow band runs over the whole front
    zm = (z0 + z1) / 2
    pts = [
        (YF + 0.3, z1),
        (YF + 2.2, z1 - 0.7),
        (YF + 2.9, zm + 0.6),
        (YF + 2.6, z0 + 1.6),
        (YF + 0.6, z0),
        (YF + 7.6, z0),
        (YF + 7.6, z1),
    ]
    band = geo.prism("bezelband", pts, "x", BX0 + 0.5, XR - 0.5, k)
    geo.cut(band, [geo.box("c", (96.2, 30, z1 - z0 + 4), (bx(85.8), YF + 6, z0 - 2), None, 0)], m["black"])
    geo.cut(band, [geo.cylinder("c", 1.0, YF - 1, YF + 12, "y", None, (bx(139), 420.3), 10)], m["black"])
    return [ob, band, geo.box("fill_floppy", (104, 0.8, 14), (bx(85.8), YF + 9, 413), m["void"], 0)]


def tape_bezel(m, arts):
    """The bezel of the DDS-DC tape drive and what shows of the drive in it."""
    k = m["case"]
    ob = tray("bezelt", *TAPE, m)
    x, z = TAPE_AT["door"]
    geo.cut(ob, [geo.hull("c", [(x + a * 43.2, YF - 0.5, z + b * 8.7) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
                          [(x + a * 41, YF + 4, z + b * 6.9) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], None)], k)  # fmt: skip
    geo.cut(ob, [geo.box("c", (78, 12, 12.8), (x, YF + 4, z - 6.4), None, 0)], m["black"])
    geo.cut(ob, [geo.box("c", (4.6, 12, 2.4), (*(q[0], YF), q[1] - 1.2), None, 0) for q in TAPE_AT["leds"]], m["black"])
    bz = TAPE_AT["button"]
    geo.cut(ob, [geo.cylinder("c", 6.2, YF - 3, YF + 9, "y", None, bz, 28)], m["black"])
    p = [
        ob,
        geo.box("tapedoor", (77.2, 2.2, 12.2), (x, YF + 5.2, z - 6.1), k, 0.5, 2),
        geo.box("tapelip", (30, 0.7, 1.0), (x, YF + 4.0, z - 4.6), k, 0.2, 1),
    ]
    p += [
        geo.box("tapeled", (4.2, 1.2, 2.0), (q[0], YF + 1.6, q[1] - 1.0), m["ledoff"], 0.2, 1) for q in TAPE_AT["leds"]
    ]
    p.append(geo.cylinder("tapebutton", 5.8, YF + 0.7, YF + 7, "y", m["button"], bz, 28, 0.5))
    p.append(geo.box("fill_tape", (100, 0.8, 50), (x, YF + 14, 341), m["void"], 0))
    return p


def speaker_bezel(m, arts):
    ob = tray("bezels", *SPK, m)
    geo.cut(ob, [geo.box("c", (161, 9, 1.95), (BX0 + 85, YF, z - 0.97), None, 0) for z in LOUVRES], m["case"])
    p = [ob]
    a = bx(18.9)
    p.append(mark(m, arts, "apple", 12.6, (a, YF - 0.05, 320.0)))
    for n, z in (
        ("word1", 299.0),
        ("word2", 292.0),
    ):  # baselines; the prints are 10 mm high, the baseline 2.5 mm over their foot
        p.append(mark(m, arts, n, 10.0, (bx(13.2) + 5.0 * arts[n][1], YF - 0.05, z + 2.5)))
    p.append(plate(m, arts, "speaker", 165.6, 113, (BX0 + 85, YF + 9.0, 73.0)))
    p[-1].name = "fill_speaker"
    return p


def switches(m, arts):
    p = [geo.box("lamp", (9.0, 1.2, 3.4), (LAMP[0], YH + 1.5, LAMP[1] - 1.7), m["ledoff"], 0)]
    x, z = KEY
    y = YH + 1.4
    p.append(
        ports.turned(
            "lockring",
            [
                (ports.circle(10.7, 32), y),
                (ports.circle(10.5, 32), y - 0.9),
                (ports.circle(8.2, 32), y - 0.9),
                (ports.circle(7.6, 32), y - 0.2),
                (ports.circle(5.6, 32), y - 0.2),
            ],
            m["button"],
            x,
            z,
            False,
            True,
        )
    )
    p.append(geo.cylinder("lockcore", 4.4, y, y - 1.6, "y", m["steel"], (x, z), 20, 0.4))
    p.append(geo.box("lockslot", (1.5, 0.2, 6.6), (x, y - 1.62, z - 3.3), m["void"], 0))
    p.append(geo.box("keyblade", (1.1, 9, 5.4), (x, y - 5, z - 2.7), m["steel"], 0))
    head = [
        (y - 8, z - 4.2),
        (y - 11, z - 9.2),
        (y - 17, z - 11),
        (y - 23.5, z - 8),
        (y - 26.5, z),
        (y - 23.5, z + 8),
        (y - 17, z + 11),
        (y - 11, z + 9.2),
        (y - 8, z + 4.2),
    ]
    head = geo.prism("keyhead", ports.rounded(head, 3, 2), "x", x - 1.9, x + 1.9, m["keyhead"])
    geo.cut(head, [geo.cylinder("c", 2.1, x - 9, x + 9, "x", None, (y - 21.5, z), 14)], m["keyhead"])
    geo.bevel(head, 0.6, 1, 50)
    p.append(head)
    for (cx, cz), n in zip(BUTTONS, ("nmi", "reset"), strict=True):
        p.append(geo.cylinder("button" + n, 7.45, YH + 0.4, YH + 9, "y", m["case"], (cx, cz), 28, 0.5))
        p.append(mark(m, arts, "w_" + n, 8.4, (cx, YH + 0.34, cz)))
    for n, dx, s in (("off", -11.3, 5.4), ("on", 0, 5.4), ("lock", 10.6, 5.4)):
        p.append(mark(m, arts, "w_" + n, s, (x + dx, YH - 0.05, z + 15.6)))
    return p


def cover(m):
    """Side cover: a shallow tray with ten lines, hooks in front and two latches at the back."""
    k = m["case"]
    y0, y1 = -232.8, 235.6
    ob = geo.box(
        "cover",
        (XR - XH + 1.6, y1 - y0, FLOP[1] - SPK[0]),
        ((XH + XR + 1.6) / 2 - 0.8, (y0 + y1) / 2, SPK[0]),
        k,
        1.6,
        3,
    )
    geo.cut(
        ob,
        [
            geo.box(
                "c", (40, y1 - y0 - 5.2, FLOP[1] - SPK[0] - 5.2), (XR - 2.6 - 20, (y0 + y1) / 2, SPK[0] + 2.6), None, 0
            )
        ],
        m["inner"],
    )
    geo.cut(ob, [geo.box("c", (3, 600, 1.8), (XR + 0.1, 0, 23.3 + 11.12 * i), None, 0) for i in range(10)], k)
    lip = geo.box("coverlip", (8.4, 22.6, FLOP[1] - SPK[0] - 5), (XH + 5.0, 246.4, SPK[0] + 2.5), k, 1.0, 2)
    p = [ob, lip]
    for z in (376.0, 98.0):
        p.append(geo.box("latch", (4.4, 5.0, 11), (XH + 4.4, 258.6, z - 5.5), m["steel"], 0.6, 2))
        p.append(geo.box("latch", (7.0, 0.8, 15), (XH + 5.4, 257.9, z - 7.5), m["button"], 0))
    for z in (60.0, 210.0, 330.0):
        p.append(geo.box("hook", (7, 5, 14), (XH + 3.0, -230.4, z), k, 0.6, 1))
    return p + feet(m, 1)


def inside_fill(m):
    """What a narrow gap shows while the machine is closed."""
    return [geo.box("fill_core", (170, 420, 420), (-12, -14, 26), m["void"], 0)]


def front(m, arts):
    return [*floppy_bezel(m), *tape_bezel(m, arts), *speaker_bezel(m, arts), *switches(m, arts)]


def controls(parts, at):
    return {"lamp_power": lamp("system", named(parts, "lamp"), "#5fe02c")}


def far_box(m):
    k = m["case"]
    return [geo.box("f", (XH - XL, YR - YH, ZT - ZB), ((XL + XH) / 2, (YH + YR) / 2, ZB), k, 0),
            geo.box("f", (BW, 26, FLOP[1] - SPK[0]), (BX0 + BW / 2, YF + 13, SPK[0]), k, 0),
            geo.box("f", (XR - XH, 468, FLOP[1] - SPK[0]), ((XH + XR) / 2, 1.4, SPK[0]), k, 0),
            geo.box("f", (90, 0.6, 6), (bx(85.8), YF - 0.4, 417.4), m["black"], 0), geo.box("f", (78, 0.6, 12), (12, YF - 0.4, 371), m["gap"], 0),
            *(geo.box("f", (161, 0.6, 2.4), (BX0 + 85, YF - 0.4, z), m["gap"], 0) for z in LOUVRES[::2])]  # fmt: skip
