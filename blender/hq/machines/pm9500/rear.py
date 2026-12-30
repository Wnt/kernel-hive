"""Rear panel of the Power Macintosh 9500 with every port, in the computer's own frame (case.py), seen from +y.
Places are given as in the squared-up photo of the rear: `v` mm from the viewer's left edge (x = 98 - v), `h` mm down from the top.
The connectors of the port column lie on their side: built upright round x = z = 0 and turned a quarter, their upper side then looks to
the viewer's right (-x). Depths are the Quadra 800's, whose panel this one continues. Sources and grades: sources.md."""

import math

import geo
import ports
from commodore import plate
from machines.pm9500.case import Z1
from machines.quadra800.case import BOW, HW, Y1, YB, Z0
from machines.quadra800.rear import COLUMN, coupler, FACE, SEAT
from parts import mark

BLOCK = 394.0  # face of the raised block with the lock slots: the rearmost plastic, 400 mm behind the front
BRACKET = 382.0  # outer side of the card brackets
#           v     h: centres of the openings in the port column
PORTS = {"scsi": (24.5, 83.4), "ether": (23.6, 129.0), "tp": (25.0, 154.2), "modem": (24.3, 181.0), "printer": (39.3, 181.0),
         "video": (24.0, 211.8), "adb": (24.3, 241.2), "speaker": (24.4, 256.4), "mic": (37.6, 256.4)}  # fmt: skip
INLET, OUTLET = (113.0, 87.6), (150.7, 87.6)
GR = (56.4, 186.4, 110.0, 217.2)  # grille: v0, v1, h0, h1
RIBS = (70.0, 100.0, 128.6, 157.8)
SLOT = (29.0, 123.0, 12.4)  # openings of the six card slots: v0, v1, height
SLOTS = tuple(281.8 + 20.2 * i for i in range(6))
CARD = (91.9, SLOTS[1])  # middle of the DA-15 on the video card
SCREWS = tuple((v, h) for h in (18.0, 202.0, 398.0) for v in (4.3, 191.7))


def at(v, h):
    return HW - v, Z1 - h


def turned(parts, name, y=0.0):
    x, z = at(*PORTS[name])
    return [geo.move(o, (x, y, z), (0, -90, 0)) for o in parts]


def rect(v0, v1, h0, h1, y0, y1, r=0.0):
    x, z = at((v0 + v1) / 2, (h0 + h1) / 2)
    return geo.prism("c", geo.rrect(v1 - v0, h1 - h0, max(r, 0.05), 3 if r else 1, x, z), "y", y0, y1, None)


def shell(m):
    k = m["case"]
    cz, high = (Z0 + Z1) / 2, Z1 - Z0
    ring = [
        (196, high, 2.0, Y1),
        (196, high, 2.0, YB - 1.4),
        (195.2, high - 0.8, 2.0, YB - 0.4),
        (193.4, high - 2.6, 1.6, YB),
    ]
    body = geo.loft("rear", [geo.xz(geo.rrect(w, h, r, 3, 0, cz), y) for w, h, r, y in ring], k)
    geo.cut(body, [rect(10.6, 185.6, 10.2, 412.6, FACE, YB + 9, 1.5)], k)
    geo.cut(body, [rect(10.6, 48.4, 10.2, 264.2, COLUMN, YB + 9, 1.0)], k)
    geo.cut(body, [rect(3, 193, 3, 416, Y1 - 9, 378.4)], k)
    geo.cut(body, [rect(52, 183, 14, 262, 378.0, FACE - 3), rect(14, 183, 266, 406, 378.0, FACE - 3)], k)
    tools = []
    shapes = {"scsi": geo.rrect(53.8, 13.4, 1.4, 2), "ether": geo.rrect(29.4, 15.2, 1.4, 2), "tp": geo.rrect(18.2, 16.0, 0.8, 2), "video": geo.rrect(40.0, 11.6, 1.2, 2),
              "speaker": ports.circle(5.6, 18), "mic": ports.circle(5.2, 18)}  # fmt: skip
    for n in PORTS:
        tools += turned([geo.prism("c", shapes.get(n) or ports.circle(6.7, 20), "y", 370, 386, None)], n)
    geo.cut(body, tools, k)
    v0, v1, h0, h1 = GR
    geo.cut(body, [rect(v0, v1, h0, h1, 370, 400)], k)
    tools = [
        rect(v - w / 2, v + w / 2, h - e / 2, h + e / 2, 370, 400, 0.8)
        for (v, h), w, e in ((INLET, 20.8, 27.8), (OUTLET, 25.6, 33.2))
    ]
    tools += [rect(SLOT[0], SLOT[1], h - SLOT[2] / 2, h + SLOT[2] / 2, 370, 400, 0.4) for h in SLOTS]
    tools.append(rect(134, 158, 344, 408, 380, FACE - 2.5))  # room behind the label's recess
    tools.append(rect(162.5, 172.5, 360, 404, 370, 400))  # behind the lock slots
    geo.cut(body, tools, k)
    # shallow square recesses round the round sockets, one of them shared by both jacks, and the one of the rating label
    wells = [(v - 7.2, v + 7.2, h - 7.4, h + 7.4) for v, h in (PORTS["modem"], PORTS["printer"], PORTS["adb"])] + [
        (17.2, 45.4, 249.3, 263.4)
    ]
    geo.cut(body, [rect(*q, COLUMN - 0.7, COLUMN + 3, 1.2) for q in wells], k)
    geo.cut(body, [rect(58.6, 177.8, 14.3, 62.3, FACE - 0.5, FACE + 3, 2.0)], k)
    for h in SLOTS[1:]:  # each bar between two slots has a groove along it
        geo.cut(body, [rect(SLOT[0] - 1, SLOT[1] - 0.4, h - 10.0, h - 9.1, FACE - 0.8, FACE + 3)], k)
    # the joint of the blank panel under the grille
    geo.cut(body, [rect(57.8, 145.6, 219.9, 259.7, FACE - 0.9, FACE + 9, 1.6)], m["gap"])
    return [body, geo.box("blankpanel", (86.4, 1.6, 38.4), (HW - 101.7, FACE - 0.8, Z1 - 259.0), k, 0.35, 1), *block(m)]


def block(m):
    """Raised block at the lower right: recess for a label, two lock slots, a corner taken by the thumbscrew's boss."""
    k = m["case"]
    x, z = at(154.2, 337.6)
    ob = geo.prism("lockblock", geo.rrect(62.8, 150.0, 1.4, 3, x, z), "y", FACE - 0.6, BLOCK, k)
    geo.bevel(ob, 0.8, 2, 60)
    x, z = at(*SCREWS[-1])
    tools = [
        geo.cylinder("c", 7.6, 380, 400, "y", None, (x, z), 20),
        rect(135.4, 157, 346.6, 407, BLOCK - 0.7, 400, 1.0),
    ]
    tools += [rect(164.0, 171.0, 361.6, 364.6, 380, 400, 1.0), rect(164.2, 170.6, 381.8, 402.2, 380, 400, 0.3)]
    geo.cut(ob, tools, k)
    return [ob, geo.box("fill_lock", (10, 0.6, 46), (HW - 167.5, 383, Z1 - 404), m["void"], 0)]


def grille(m, arts):
    """Bars that bow outwards round 14 openings, with four upright ribs behind them; the slotted supply lies in the dark behind."""
    v0, v1, h0, h1 = GR
    x0, x1, z0, z1 = HW - v1, HW - v0, Z1 - h1, Z1 - h0
    k, n, bar = m["case"], 8, 2.5
    cx, hw = (x0 + x1) / 2, (x1 - x0) / 2
    xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]

    def y(x):
        return FACE + BOW * 0.5 * (1 + math.cos(math.pi * (x - cx) / hw))

    pitch = (z1 - z0 + bar) / 14.0
    vs, fs = [], []
    for i in range(15):
        z, a = z0 - bar + i * pitch, len(vs)
        for x in xs:
            f = y(x)
            vs += [
                (x, 379.6, z + bar),
                (x, f - 0.5, z + bar),
                (x, f, z + bar - 0.5),
                (x, f, z + 0.5),
                (x, f - 0.5, z),
                (x, 379.6, z),
            ]
        for j in range(n):
            for e in range(6):
                q, f = a + 6 * j + e, a + 6 * j + (e + 1) % 6
                fs.append((q, q + 6, f + 6, f))
    me = geo.bpy.data.meshes.new("bar")
    me.from_pydata(vs, [], fs)
    me.materials.append(k)
    me.update()
    ob = geo.bpy.data.objects.new("bar", me)
    geo.bpy.context.collection.objects.link(ob)
    geo.shade(ob, math.radians(38))
    p = [ob]
    for v in RIBS:
        x = HW - v
        p.append(geo.box("rib", (2.2, y(x) - 2.0 - 379.4, z1 - z0), (x, (y(x) - 2.0 + 379.4) / 2, z0), k, 0))
    p.append(
        plate({**m, "plate": m["behind"]}, arts, "grilleback", 132, 110, (cx, 372.0, (z0 + z1) / 2 + 0.4), (-1, 0, 0))
    )
    p[-1].name = "fill_grille"
    return p


def slots(m, arts):
    """Six brackets behind their openings: five blanks and the video card's, with its DA-15 lying on its long side, wide side down."""
    p = []
    vm = (SLOT[0] + SLOT[1]) / 2
    for h in SLOTS:
        x, z = at(vm, h)
        p.append(geo.box("bracket", (SLOT[1] - SLOT[0] + 6, 1.0, 17.6), (x, BRACKET - 0.5, z - 8.8), m["zinc"], 0))
    x, z = at(*CARD)
    q = ports.dsub(
        {**m, "print": m["plate"], "dark": m["black"], "steel": m["chrome"]}, arts, 15, 0, 0, BRACKET, "db15"
    )
    return p + [geo.move(o, (x, 0, z), (0, 180, 0)) for o in q]


def ethernet(m, arts):
    """AAUI-15: the tongue in its D shell between two latches, in a slotted sheet-metal surround."""
    y = SEAT - 2.0
    c = m["chrome"]
    q = [
        geo.box("shield", (31, 0.8, 17), (0, y - 5.0, -8.5), c, 0),
        geo.box("ebody", (16, 6.4, 9.4), (0, y - 4.6, -4.7), m["black"], 0.4, 1),
    ]
    for x in (-10, -3.5, 3.5, 10):  # the fingers of the surround, dark slots between them
        q += [geo.box("eside", (5.4, 5, 2.4), (x, y - 3, s), c, 0.2, 1) for s in (4.7, -7.1)]
    d = ports.dshape
    q.append(
        ports.turned(
            "eshell",
            [
                (d(12.4, 6.4, 1.2), y),
                (d(12.4, 6.4, 1.2), y + 3.4),
                (d(11.4, 5.4, 1.0), y + 3.4),
                (d(11.4, 5.4, 1.0), y),
            ],
            c,
        )
    )
    q.append(ports.plate("eface", d(11.4, 5.4, 1.0), 0, 0, y + 2.4, m["plate"], arts["aaui"][0], (11.6, 5.6)))
    for s in (-1, 1):
        q += [geo.box("elatch", (1.5, 6, 2.0), (s * 9.2, y - 2.4, dz), c, 0.2, 1) for dz in (-3.0, 1.0)]
        q.append(geo.cylinder("epost", 1.3, y - 4, y + 1.2, "y", m["black"], (s * 11.7, 0), 10))
    return q


def sockets(m, arts):
    m = {**m, "print": m["plate"], "dark": m["black"]}
    chrome = {**m, "steel": m["chrome"]}
    q = [
        *ports.dsub(chrome, arts, 25, 0, 0, SEAT - 0.6, "db25", posts=False),
        geo.box("shield", (58, 0.6, 14.4), (0, SEAT - 1.2, -7.2), m["chrome"], 0),
    ]
    q += [geo.cylinder("hole", 1.7, SEAT - 1.4, SEAT - 0.75, "y", m["black"], (s * 23.5, 0), 14) for s in (-1, 1)]
    p = turned(q, "scsi") + turned(ethernet(m, arts), "ether")
    p += turned(
        [*ports.rj45(chrome, 0, 0, SEAT + 1.0), geo.box("shield", (20, 0.6, 18), (0, SEAT - 3, -9), m["void"], 0)], "tp"
    )
    for n, a in (("printer", "din8"), ("modem", "din8"), ("adb", "din4")):
        p += turned(
            [
                *ports.minidin(chrome, arts, 0, 0, SEAT + 1.0, a),
                geo.box("shield", (14.8, 0.6, 14.8), (0, SEAT - 1.6, -7.4), m["black"], 0),
            ],
            n,
        )
    for n in ("speaker", "mic"):
        p += turned(
            [
                *ports.jack(m, 0, 0, SEAT - 0.6, 4.2, 2.1, 2.6, "black"),
                geo.box("shield", (12.8, 0.6, 12.8), (0, SEAT - 1.4, -6.4), m["black"], 0),
            ],
            n,
        )
    # no video on the board: its opening is closed by a plate in the colour of the case, with a dark joint all round
    p += turned(
        [
            geo.box("blankport", (38.0, 2.6, 9.6), (0, COLUMN - 1.6, -4.8), m["case"], 0.4, 1),
            geo.box("shield", (43, 0.6, 14), (0, SEAT - 1.2, -7), m["void"], 0),
        ],
        "video",
    )
    return p


def screws(m):
    """Six captive thumbscrews in their round bosses."""
    p = []
    c = ports.circle
    for v, h in SCREWS:
        x, z = at(v, h)
        p.append(
            ports.turned(
                "boss",
                [
                    (c(7.0, 20), COLUMN - 2),
                    (c(7.0, 20), YB + 0.6),
                    (c(6.4, 20), YB + 1.2),
                    (c(5.2, 20), YB + 1.2),
                    (c(5.2, 20), YB - 3),
                ],
                m["case"],
                x,
                z,
            )
        )
        ob = ports.turned(
            "thumb",
            [
                (c(2.6, 14), YB - 4),
                (c(2.6, 14), YB + 2.4),
                (c(4.7, 14), YB + 2.6),
                (c(4.7, 14), YB + 7.6),
                (c(4.2, 14), YB + 8.2),
            ],
            m["steel"],
            x,
            z,
            True,
            True,
        )
        geo.cut(ob, [geo.box("c", (12, 5, 1.4), (x, YB + 8.4, z - 0.7), None, 0)], m["gap"])
        p.append(ob)
    return p


def marks(m, arts):
    side, left = ((0, 0, -1), (-1, 0, 0)), ((-1, 0, 0), (0, 0, 1))
    p = []

    def put(name, size, v, h, way, y=FACE):
        x, z = at(v, h)
        p.append(mark(m, arts, name, size, (x, y + 0.06, z), *way))

    for n, v, h in (
        ("scsi", 39.4, 83.4),
        ("ether", 39.4, 129),
        ("ether", 39.4, 154.2),
        ("modem", 24.6, 169.4),
        ("printer", 39.4, 169.4),
        ("video", 39.4, 211.8),
    ):
        put("q_" + n, 6.0, v, h, side, COLUMN)
    put("adbmark", 6.0, 39.6, 241.2, left, COLUMN)
    put("q_speaker", 5.6, 24.0, 271, left)
    put("q_mic", 5.6, 36.6, 271, ((1, 0, 0), (0, 0, -1)))
    put("q_wave", 8.2, 130.6, 87.6, left)
    put("q_mains", 6.4, 174.6, 88.1, left)
    put("lockmark", 6.6, 167.4, 372.6, left, BLOCK)
    x, z = at(118.2, 38.3)
    p.append(plate(m, arts, "rating", 116, 46, (x, FACE - 0.38, z), left[0]))
    return p


def panel(m, arts):
    p = [*shell(m), *grille(m, arts), *slots(m, arts), *sockets(m, arts), *screws(m), *marks(m, arts)]
    dark = {**m, "iec": m["coupler"], "iecfloor": m["void"]}  # both connectors are black here
    return p + coupler(dark, at(*INLET), 20.8, 27.8, False) + coupler(dark, at(*OUTLET), 25.6, 33.2, True)
