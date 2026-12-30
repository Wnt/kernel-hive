"""Intergraph InterView 21, the 21-inch colour display of the TDZ 2000 workstations. Companion model ("part"). Origin on the desk at the middle
of the foot, front -Y, mm.

The front, the strip with the buttons and the front edge of the foot come from press pictures whose cameras were solved together. No picture shows
the back: the cabinet behind the front moulding is an ESTIMATE after 21-inch tubes of the day. Sources: sources.md."""

import math

import commodore as cbm
import geo
import pipeline as pl
import ports
from parts import mark, wide

from machines import paint
from machines.mon_interview21 import art as mon_interview21_art
from machines.dim8100.live import tag
from machines.shared.ibm_live import gather

W, H, LOW = 476.0, 379.0, 84.0  # front moulding and the height of its lower edge
FRONT, REAR = -249.0, 238.0
HOOD, JOIN = FRONT + 128.0, FRONT + 150.0  # how far the moulding runs back, and where the cabinet starts
MID = LOW + H / 2
CZ = MID + 2.0
OPEN = (442.0, 314.0)  # the recess in front of the glass, at the face
RASTER = (400.0, 300.0)
TUBE = (FRONT + 1.5, 1080.0, 1.0)  # apex, radius, as round upright as sideways
CHIN = (355.0, 19.5)
BACK = (330.0, 268.0, MID - 6.0)  # rear end of the cabinet: width, height, middle
FOOT = (364.0, 340.0)
STATION = (-1000.0, 170.0, 720.0)  # where it stands in the station of tdz2000: kumppanit.json
HOST = (46.0, 275.0, 344.5)  # HD15 socket of the graphics card: layout.json
PORT = (62.0, 176.0)  # sockets at the back
MAINS = (-70.0, 176.0)
BAY = (-118.0, 112.0, 152.0, 202.0)
FLOOR = REAR - 24.0


def art(a):
    return mon_interview21_art.artwork(a)


def materials(a):
    m = {
        "paint": pl.material("paint", "#d3d2ca", 0.55, grain=a, normal=0.3),
        "print": pl.material("print", "#ffffff", 0.5, tex=f"{a}/iv21_print.png"),
        "decal": pl.material("decal", "#ffffff", 0.45, tex=f"{a}/iv21_decals.png", blend=True),
        "steel": pl.material("steel", "#c3c4be", 0.32, 0.75),
        "screen": pl.material("screen", "#14181c", 0.1),
        "tube": pl.material("tube", "#1a1b1e", 0.1),
    }
    return m | {n: pl.material(n, c, 0.5) for n, c in mon_interview21_art.SWATCH.items()}


def mouth(grow, dy, n=6):
    """The inner edge of the frame, lying on the glass."""
    return [
        (x, geo.tube_y(x, z, CZ, *TUBE) + dy, z)
        for x, z in geo.rrect_n(RASTER[0] + 5 + grow, RASTER[1] + 5 + grow, 7, 4, n, 0, CZ)
    ]


def face(m, n):
    return geo.crt_face(
        RASTER[0] + 16, RASTER[1] + 16, TUBE[1], TUBE[0], CZ, RASTER, m["screen"], m["tube"], n, TUBE[2], 5.0
    )


def front(m, arts):
    f, g = FRONT, m["paint"]

    def ring(w, h, r, y, cz, n=6):
        return geo.xz(geo.rrect_n(w, h, r, 4, n, 0, cz), y)

    loops = [mouth(0, 1.2), mouth(0, -0.6), ring(OPEN[0] - 3, OPEN[1] - 3, 7, f + 1.4, CZ), ring(*OPEN, 8, f, CZ)]
    loops += [ring(W - 2 * i, H - 2 * i, 9 - i * 0.6, f + y, MID) for i, y in geo.edge_arc(5, 4)]
    loops += [
        ring(W, H, 9, HOOD - 3, MID),
        ring(W - 1.6, H - 1.6, 9, HOOD, MID),
        ring(W - 14, H - 14, 9, HOOD, MID),
        ring(W - 14, H - 14, 9, HOOD + 6, MID),
    ]
    b = geo.loft("bezel", loops, g, False, False)
    geo.shade(b, math.radians(30))
    glass, edge = face(m, 12)
    edge.name = "caps_tube_border"  # not "tube_edge": the far tube is made in build() below, in one piece; "caps" keeps its normals
    gasket = geo.loft("gasket", [mouth(1, -0.4), mouth(-2.4, -0.4), mouth(-2.8, 0.4)], m["dark"], False, False)
    out = [b, edge, gasket, wide(m, arts, "name", 45.0, (-RASTER[0] / 2 + 22.5, f - 0.12, LOW + 22.0))]
    return out + chin(m, arts), glass


def chin(m, arts):
    """Strip with the buttons under the front."""
    w, h = CHIN
    f, z0 = FRONT + 5.0, LOW - h
    body = geo.box("chin", (w, 96, h + 6), (0, f + 48, z0), m["paint"], 3.0, 2)
    out = [body]

    def at(share):
        return -w / 2 + w * share

    def key(share, kw, kh, name="button"):
        x, z = at(share), z0 + 4.2
        gap = geo.box("keygap", (kw + 0.8, 0.6, kh + 0.8), (x, f + 0.2, z - 0.4), m["slot"], 0)
        return [gap, geo.box(name, (kw, 4.0, kh), (x, f + 1.0, z), m["paint"], 0.8, 1)]

    signs = (
        (0.165, "menu", 20.0),
        (0.25, "minus", 11.0),
        (0.29, "plus", 11.0),
        (0.335, "sun", 11.0),
        (0.385, "contrast", 11.0),
    )
    for s, n, kw in signs:
        out += key(s, kw, 4.6)
        out.append(mark(m, arts, n, 4.2, (at(s), f - 0.12, z0 + 13.6)))
    knob = key(0.76, 14.0, 11.0, "power")
    out += [knob[0], *tag("button_power", knob[1])]
    out.append(mark(m, arts, "power", 4.6, (at(0.76), f - 1.12, z0 + 9.7)))
    x = at(0.81)
    out.append(geo.cylinder("lampring", 2.5, f - 0.1, f + 1, "y", m["slot"], (x, z0 + 9.7), 18))
    out += tag("lamp_monitor", geo.cylinder("lamp", 1.9, f - 0.7, f + 1, "y", m["lampoff"], (x, z0 + 9.7), 18, 0.5))
    return out


def cabinet(m):
    """Drum behind the front: straight for a while, then narrower to the rear end."""
    g = m["paint"]
    rings = [
        (W - 16, H - 16, 12, JOIN - 26, MID),
        (W - 18, H - 18, 14, JOIN + 60, MID),
        (W - 46, H - 40, 24, JOIN + 130, MID - 1),
        (BACK[0] + 26, BACK[1] + 22, 26, REAR - 50, MID - 4),
    ]
    rings += [
        (BACK[0], BACK[1], 22, REAR - 7, BACK[2]),
        (BACK[0] - 5, BACK[1] - 5, 20, REAR - 2, BACK[2]),
        (BACK[0] - 14, BACK[1] - 14, 16, REAR, BACK[2]),
    ]
    body = geo.loft("cabinet", [geo.xz(geo.rrect(w, h, r, 5, 0, cz), y) for w, h, r, y, cz in rings], g)
    x0, x1, z0, z1 = BAY
    geo.cut(body, [geo.box("s", (x1 - x0, 60, z1 - z0), ((x0 + x1) / 2, FLOOR + 30, z0), None, 0)], g)
    top = [
        geo.box("s", (3.2, 86, 9), (x, JOIN + 14, LOW + H - 15.5), None, 0) for x in [-171 + 9 * i for i in range(39)]
    ]
    geo.cut(body, top, m["slot"])
    back = [geo.box("s", (270, 9, 4.2), (0, REAR - 1.5, z), None, 0) for z in [232 + 10 * i for i in range(12)]]
    geo.cut(body, back, m["slot"])
    for s in (-1, 1):  # low on both sides
        geo.cut(
            body,
            [
                geo.box("s", (12, 3.4, 62), (s * (W / 2 - 9), FRONT + 146 + 7.2 * i, LOW + 26), None, 0)
                for i in range(9)
            ],
            m["slot"],
        )
    geo.shade(body, math.radians(32))
    out = [body]
    for x in (-90, 0, 90):  # posts that break up the slots
        out.append(geo.box("post", (5, 5, 118), (x, REAR - 2.7, 230), g, 0))
    return out


def rear(m, arts):
    y = FLOOR
    out = [geo.box("hdplate", (47, 1.2, 19), (PORT[0], y + 0.5, PORT[1] - 9.5), m["steel"], 0.4, 1)]
    out += ports.dsub(m, arts, 15, *PORT, y + 1.0, "hd15", size=(17.9, 8.9, 24.99))
    x, z = MAINS
    shape = ports.iec_outline
    loops = [
        (shape(34, 27, 5), y - 0.4),
        (shape(34, 27, 5), y + 1.8),
        (shape(29, 22, 4), y + 2.2),
        (shape(26, 18.6, 4), y + 2.2),
        (shape(26, 18.6, 4), y + 0.2),
    ]
    out.append(ports.turned("inlet", loops, m["black"], x, z, False, True))
    return out + ports.blades(m, x, z, y - 9.0)


def foot(m):
    """Flat square plate with the round swivel under the middle of the head."""
    g = m["paint"]
    w, d = FOOT
    rings = [
        (w - 4, d - 4, 14, 0.6),
        (w, d, 16, 2.6),
        (w, d, 16, 11.0),
        (w - 3, d - 3, 15, 13.4),
        (w - 16, d - 16, 12, 15.4),
    ]
    plate = geo.loft("foot", [geo.xy(geo.rrect(a, b, r, 4), z) for a, b, r, z in rings], g)
    c = [
        [(r * math.cos(math.tau * i / 40), r * math.sin(math.tau * i / 40), z) for i in range(40)]
        for r, z in ((126, 15), (126, 20), (124.5, 22), (121, 23), (121, 104))
    ]
    neck = geo.loft("neck", c, g)
    for o in (plate, neck):
        geo.shade(o, math.radians(34))
    return [plate, neck] + [
        geo.box("pad", (24, 14, 1.4), (x, y, -0.1), m["rubber"], 0) for x in (-150, 150) for y in (-140, 140)
    ]


def leads(m):
    """Video lead to the graphics card and the mains lead, which goes to the floor behind the desk."""
    x, z = PORT
    y = FLOOR + 1.0
    hx, hy, hz = (a - b for a, b in zip(HOST, STATION, strict=True))
    out = ports.dsub_plug(m, x, z, y, 31, 15, 36, "cable", 25.0, 8.0) + ports.dsub_plug(
        m, hx, hz, hy, 31, 15, 36, "cable", 25.0, 8.0
    )
    a, b = y + 52, hy + 52
    pts = [
        (x, a - 4, z),
        (x + 2, a + 14, z - 3),
        (x + 8, a + 30, z - 60),
        (x + 20, a + 26, z - 170),
        (x + 60, a + 24, -40),
        (x + 160, a + 10, -260),
        (x + 420, a - 24, -500),
    ]
    pts += [
        (hx - 220, b + 40, hz - 170),
        (hx - 70, b + 34, hz - 70),
        (hx - 8, b + 26, hz - 10),
        (hx, b + 12, hz - 1),
        (hx, b - 4, hz),
    ]
    out.append(geo.tube("video", pts, 3.9, m["cable"], 9, 11))
    out.append(ports.iec_plug(m, *MAINS, FLOOR + 0.2, mat="cable"))
    q = FLOOR + 0.2 + 58
    mx, mz = MAINS
    pts = [
        (mx, q - 3, mz),
        (mx, q + 12, mz - 3),
        (mx - 4, q + 26, mz - 60),
        (mx - 8, q + 24, mz - 170),
        (mx - 10, q + 22, -60),
        (mx - 12, q + 22, -600),
        (mx - 20, q + 28, 12 - STATION[2]),
        (mx - 60, q + 50, 4 - STATION[2]),
        (mx - 160, q + 66, 4 - STATION[2]),
    ]
    out.append(geo.tube("mains", pts, 3.6, m["cable"], 8, 9))
    return out


def far(m):
    g, f = m["paint"], FRONT

    def ring(w, h, r, y, cz):
        return geo.xz(geo.rrect_n(w, h, r, 1, 3, 0, cz), y)

    inner = [
        (x, geo.tube_y(x, z, CZ, *TUBE) + 1.0, z) for x, z in geo.rrect_n(RASTER[0] + 5, RASTER[1] + 5, 6, 1, 3, 0, CZ)
    ]
    loops = [
        inner,
        ring(*OPEN, 8, f, CZ),
        ring(W - 4, H - 4, 8, f, MID),
        ring(W, H, 9, f + 4, MID),
        ring(W, H, 9, HOOD, MID),
        ring(W - 18, H - 18, 12, HOOD + 1, MID),
    ]
    loops += [
        ring(W - 18, H - 18, 14, JOIN + 60, MID),
        ring(BACK[0] + 26, BACK[1] + 22, 26, REAR - 50, MID - 4),
        ring(BACK[0], BACK[1], 20, REAR - 1, BACK[2]),
    ]
    out = [geo.loft("far_body", loops, g, False, True)]
    x0, x1, z0, z1 = BAY
    geo.cut(out[0], [geo.box("s", (x1 - x0, 60, z1 - z0), ((x0 + x1) / 2, FLOOR + 30, z0), None, 0)], g)
    out.append(geo.box("far_chin", (CHIN[0], 96, CHIN[1] + 4), (0, f + 53, LOW - CHIN[1]), g, 0))
    out.append(
        geo.loft(
            "far_foot",
            [
                geo.xy(geo.rrect(w, d, 14, 1), z)
                for w, d, z in ((*FOOT, 0.6), (*FOOT, 12), (FOOT[0] - 16, FOOT[1] - 16, 15.4))
            ],
            g,
        )
    )
    out.append(
        geo.loft(
            "far_neck",
            [
                [(r * math.cos(math.tau * i / 14), r * math.sin(math.tau * i / 14), z) for i in range(14)]
                for r, z in ((125, 15), (121, 23), (121, 100))
            ],
            g,
        )
    )
    return out


def build(a, arts):
    m = materials(a)
    parts, glass = front(m, arts)
    parts += cabinet(m) + rear(m, arts) + foot(m)
    tube = geo.join(face(m, 6), "far_tube")  # picture and border in one mesh: one draw
    geo.one_surface([glass, next(p for p in parts if p.name.startswith("caps_tube_border")), tube])
    pl.order_layers(tube, ("art",))
    light = tube.data
    geo.bpy.data.objects.remove(tube)

    def shell():
        glass.data = light  # build.py calls this after the near file is written
        return far(m)

    cables = leads(m)
    for g in (parts, cables):
        cbm.swatch(g, arts["swatch"], m["print"])
    groups = {"monitor": parts, "cables": cables}
    about = {"lamp_monitor": {"on": "#58e04a"}, "button_power": {"press": (0, 1.6, 0)}}
    return {
        "groups": groups, "controls": gather(groups, about, {}), "glass": glass, "ground": paint(m["paint"]), "noao": (),
        "far": shell, "far_size": 2048, "ao_size": {"monitor": (2048, 2048), "cables": (512, 512)}, "under": 60,
    }  # fmt: skip
