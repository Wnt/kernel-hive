"""The inside of the ZX Spectrum 48K: main board Issue 4B, heat sink, keyboard membrane and the two halves of the case.
Places on the board: spectrum_layout.py. Pictures behind each part and what is estimated: spectrum.sources.md, "Inside".

Millimetres in the computer's own frame, as in spectrum_case.py.
"""

import math

import bits
import geo
import openable as op
import pipeline as pl
from machines import place
from machines import spectrum as machine
from machines import spectrum_case as case
from machines import spectrum_inart as inart
from machines import spectrum_layout as lay
from machines.spectrum_opencase import base_extra, case_screws, clips, lid_extra, under_plate

try:
    import bpy
    from mathutils import Matrix
except ImportError:
    bpy = Matrix = None

X, Y, ZB = lay.X, lay.Y, lay.ZB
TAIL_Y, TAIL_Z = 90.6, 19.5  # where the tails turn down through the bed
STEPS = ["Remove the five screws from the base", "Lift off the top half and pull out the two keyboard tails", "Take off the metal faceplate and the rubber keys",
         "Lift out the keyboard membrane", "Undo the bolt and slide out the heat sink", "Undo the board screw and lift out the main board", "Separate the chips, modulator and speaker"]  # fmt: skip


def open_art(a):
    return inart.artwork(a)


# --- keyboard -------------------------------------------------------------------------


def sheet(name, m, pts, rect, w, cx):
    """Thin film: a strip along y through (y, z) points, seen from both sides; `rect` of the atlas runs from its first point."""
    u0, v0, u1, v1 = rect
    ln = [0.0]
    for a, b in zip(pts, pts[1:], strict=False):
        ln.append(ln[-1] + math.dist(a, b))
    me = bpy.data.meshes.new(name)
    v = [(cx + s * w / 2, y, z) for y, z in pts for s in (-1, 1)]
    f = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(pts) - 1)]
    me.from_pydata(v, [], f)
    la = me.uv_layers.new(name="art").data
    for p in me.polygons:
        for li in p.loop_indices:
            q = me.loops[li].vertex_index
            la[li].uv = (u1 if q % 2 else u0, v1 - (v1 - v0) * ln[q // 2] / ln[-1])
    me.materials.append(m["bits"])
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    geo.shade(ob, math.radians(50))
    return ob


def tail_end(name):
    x, y, _, _ = lay.SOCKETS[name]
    return X(x), Y(y)


def membrane(m, rects):
    w, h = inart.SHEET
    z = case.BED + 0.01
    out = [sheet("bits_film", m, [(93.0, z), (93.0 - h, z)], rects["membrane"][0], w, 0)]
    for kb, n in (("KB1", 5), ("KB2", 8)):  # stubs that turn over the edge into the slot
        u0, v0, u1, v1 = rects[f"tail{n}"][0]
        cx, _ = tail_end(kb)
        pts = [(91.6, z + 0.003), (91.2, z - 0.05), (90.8, z - 0.25), (TAIL_Y, TAIL_Z)]
        out.append(sheet("bits_stub", m, pts, (u0, v1 - (v1 - v0) * 0.05, u1, v1), n * 2.54 + 2.2, cx))
    return out


def tail(m, rects, kb, n):
    cx, y = tail_end(kb)
    pts = [
        (TAIL_Y, TAIL_Z),
        (89.6, 18.9),
        (87.6, 18.5),
        (y + 3.2, 16.6),
        (y + 0.9, 16.1),
        (y + 0.2, 15.3),
        (y, 14.4),
        (y, 11.4),
    ]
    return [sheet("bits_tail", m, pts, rects[f"tail{n}"][0], n * 2.54 + 2.2, cx)]


def tail_turn(kb):
    """Degrees that let a tail hang straight down from the slot, so that it can be drawn up through it."""
    _, y = tail_end(kb)
    return 90 - math.degrees(math.atan2(TAIL_Z - 16.1, TAIL_Y - y - 0.9)) - 2


# --- main board -----------------------------------------------------------------------


def board(m):
    w, h = lay.W / 10, lay.H / 10
    ob = geo.prism(
        "bits_board",
        [(-w / 2, lay.REAR - h), (w / 2, lay.REAR - h), (w / 2, lay.REAR), (-w / 2, lay.REAR)],
        "z",
        ZB - lay.THICK,
        ZB,
        m["board"],
    )
    drill = [geo.cylinder("t", 2.2, 0, 10, "z", None, (X(x), Y(y)), 18) for x, y in lay.HOLES]
    drill += [
        geo.cylinder("t", r, 0, 10, "z", None, (X(x), Y(y)), 18)
        for r, (x, y) in ((1.8, lay.SCREW), (1.6, lay.SIDE_HOLE), (1.7, lay.REGULATOR), (6.9, lay.SPEAKER))
    ]
    drill.append(geo.box("t", (1.4, 10, 8), (X(lay.KEYWAY), lay.REAR - 2.4, 2), None, 0))
    geo.cut(ob, drill)
    la = pl.layer(ob.data, "art").data
    for f in ob.data.polygons:
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            u, v = (c.x + w / 2) / w, (lay.REAR - c.y) / h
            if abs(f.normal.z) < 0.5:
                u, v = lay.EDGE_PATCH[0] / lay.W, lay.EDGE_PATCH[1] / lay.H  # brown of the bare laminate
            la[li].uv = (u, 1 - v / 2 if f.normal.z > -0.5 else 0.5 - v / 2)
    return ob


def half_round(k, r, z0, z1, col):
    """Transistor body: round behind, flat in front."""
    pts = [(r * math.cos(a), r * math.sin(a)) for a in (math.radians(-35 + i * 25) for i in range(11))]
    n, c = k._add([(x, y, z0) for x, y in pts] + [(x, y, z1) for x, y in pts]), len(pts)
    for i in range(c):
        j = (i + 1) % c
        k.poly([n + i, n + j, n + c + j, n + c + i], col)
    k.poly([n + c + i for i in range(c)], col)
    k.poly([n + i for i in reversed(range(c))], col)


# dipped capacitors: (radius, place along the lead), height of the lead
BLOBS = {"cap": ([(0.5, -2.7), (1.3, -2.1), (1.5, -1.3), (1.2, 0), (1.5, 1.3), (1.3, 2.1), (0.5, 2.7)], 1.7),
         "drop": ([(0.5, -3.4), (1.6, -2.7), (2.4, -1.5), (2.6, -0.3), (2.1, 1.1), (1.1, 2.4), (0.5, 3.4)], 2.7)}  # fmt: skip


def blob(k, prof, z):
    keep = k.m
    k.m = keep @ Matrix.Translation((0, 0, z))
    k.tube(prof, "ycap", "x", 12)
    k.m = keep
    for s in (-1, 1):
        k.wire([(s * 2.6, 0, z), (s * 5.7, 0, z * 0.6), (s * 6.35, 0, -0.2)], 0.3)


def small_parts(k):
    """Everything soldered to the board that has no node of its own."""
    size = {"diode": (4.2, 0.95), "bluediode": (4.2, 0.95), "black": (6.4, 1.6)}
    for rows, turn in ((lay.ACROSS, 0), (lay.ALONG, 90)):
        for kind, x, y in rows:
            k.at(X(x), Y(y), ZB, turn)
            if kind in BLOBS:
                blob(k, *BLOBS[kind])
            else:
                k.axial(*size.get(kind, (6.4, 1.15)), 12.7, strip=f"st_{kind}")
    k.at(X(lay.POWER_R[0]), Y(lay.POWER_R[1]), ZB, 90).axial(13.5, 2.6, 20, strip="st_power", n=12)
    for i, (x, y, turned, dia, ln) in enumerate(lay.CANS):
        col, wrap = ("cap", "sleeve_black") if i in lay.BLACK_CANS else ("indigo", "sleeve")
        r, h = dia / 2, ln / 2
        k.at(X(x), Y(y), ZB + r + 0.25, 90 * turned)
        k.tube(
            [
                (r * 0.86, -h, "captop"),
                (r, -h + 0.5),
                (r, -h + 1.4),
                (r * 0.9, -h + 1.9),
                (r, -h + 2.4),
                (r, h - 0.5),
                (r * 0.86, h, "captop"),
            ],
            col,
            "x",
            16,
            wrap,
        )
        for s in (-1, 1):
            d = h + 3.3
            k.wire([(s * h, 0, 0), (s * (d - 0.6), 0, 0), (s * d, 0, -0.6), (s * d, 0, -r - 0.5)], 0.35)
    for _, x, y in lay.TRANSISTORS:
        k.at(X(x), Y(y), ZB)
        half_round(k, 2.4, 2.8, 7.4, "transistor")
        for q in (-1.27, 0, 1.27):
            k.wire([(q, 0, 2.9), (q, 0, -0.2)], 0.25)
    for x, y, n, ln in lay.SOCKETS.values():
        k.at(X(x), Y(y), ZB).box(ln, 5.0, 4.4, "black")
        for s in (-1, 1):  # open mouth between two walls
            k.box(ln, 1.1, 3.6, "black", y=s * 1.95, z=4.4)
            k.box(1.6, 2.8, 3.6, "black", x=s * (ln / 2 - 0.8), z=4.4)
        for i in range(n):  # springs that press on the tail
            k.box(1.5, 0.7, 2.6, "pin", x=(i - (n - 1) / 2) * 2.54, y=-1.05, z=4.5, taper=0.15)
            k.box(1.5, 0.35, 3.0, "pin", x=(i - (n - 1) / 2) * 2.54, y=1.2, z=4.5)
    x, y = lay.CRYSTALS["X2"]
    k.at(X(x), Y(y), ZB).box(13.6, 10.6, 4.5, "greycan", z=0.4, taper=0.4, top="x2")
    x, y = lay.COIL
    k.at(X(x), Y(y), ZB).box(14, 11.6, 2.2, "black", taper=0.4)
    k.tube(
        [(4.6, 2.2), (4.6, 3.4), (3.7, 3.4), (3.7, 10.0), (4.6, 10.0), (4.6, 11.4), (1.8, 11.4), (1.8, 11.0)],
        "cap",
        "z",
        18,
    )
    for i in range(9):  # turns of copper wire
        z = 3.6 + i * 0.72
        k.tube([(3.7, z), (4.05, z + 0.18), (4.05, z + 0.5), (3.7, z + 0.7)], "copper", "z", 18)
    for s in (-1, 1):
        k.wire([(s * 3.9, -1, 4), (s * 5.6, -3.6, 3), (s * 6.0, -4.6, -0.2)], 0.35, "copper")
    for x, y in lay.LINKS[:3:2] + lay.LINKS[3:4]:
        k.at(X(x), Y(y), ZB).wire([(-3.6, 0, -0.2), (-3.4, 0, 0.6), (3.4, 0, 0.6), (3.6, 0, -0.2)], 0.3)


def solder_bumps(uv):
    """The soldered ends of the leads on the underside."""
    k = bits.Kit(uv)
    for i, (x, y, r) in enumerate(lay.pads()):
        if any(math.dist((x, y), q) < 25 for q in (*lay.HOLES, lay.SCREW)):
            continue
        q = r / 10
        k.at(X(x), Y(y), ZB - lay.THICK, i * 40, 180)
        k.tube([(q * 0.85, 0.0), (q * 0.55, 0.45), (0.28, 0.75 + 0.25 * (i * 7 % 4) / 3)], "solder", "z", 6)
    return k


def ula_socket(k):
    for part, _, x, y, pins, _, lift, _ in lay.CHIPS:
        if not lift:
            continue
        ln = pins / 2 * 2.54
        k.at(X(x), Y(y), ZB)
        for s in (-1, 1):
            k.box(3.4, ln + 0.6, lift, "socket", x=s * 7.62)
            k.box(11.9, 2.4, lift - 0.8, "socket", y=s * (ln / 2 - 0.9))
            for i in range(pins // 2):
                k.box(1.1, 1.3, 0.05, "pin", x=s * 7.62, y=-ln / 2 + 1.27 + i * 2.54, z=lift)
        k.box(11.9, 2.4, lift - 0.8, "socket")


def chips(m, uv, rects):
    out = {}
    for part, ref, x, y, pins, wide, lift, _ in lay.CHIPS:
        k = out.setdefault(part, bits.Kit(uv, rects))
        k.at(X(x), Y(y), ZB)
        ground = len(k.v)
        k.dip(pins, 15.24 if wide else 7.62, ref, False, lift)
        if lift:  # its legs reach into the socket
            for i in range(ground, len(k.v)):
                if k.v[i].z < ZB + lift:
                    k.v[i].z -= 2.4
    return out


def jacks(m, uv, rear):
    """Inner ends of the sockets on the rear edge; the faces are those of the closed model."""
    k = bits.Kit(uv)
    for o in rear:
        if (
            o.name.startswith("jack") and min(v.co.x for v in o.data.vertices) > 90
        ):  # the power socket is a thin flange with a round barrel
            for v in o.data.vertices:
                if v.co.y < 134:
                    v.co.y += 9.0
    x, z = 97.6, 12.9
    k.at(x, 0, z).tube([(4.3, 127.4), (4.9, 128.0), (4.9, 136.8)], "black", "y", 20)
    k.tube([(1.0, 126.8), (1.0, 127.5)], "pin", "y", 10)
    k.at(x, 132, ZB).box(6.4, 8.6, 3.0, "black")
    k.at(x, 127.2, ZB).box(2.4, 0.4, 4.6, "pin")
    for x in (-32.8, -47.5):
        for y in (129.8, 133.8):  # contact springs across the top, folded over both sides
            k.at(x, y, 16.35).box(9.2, 2.7, 0.35, "pin", taper=0.1)
            k.box(3.0, 1.2, 0.05, "black", z=0.34, y=-0.5)
            for s in (-1, 1):
                k.at(x + s * 5.5, y, 12.6).box(0.3, 2.4, 3.4, "pin")
        k.at(x, 136.6, 16.3).box(10.0, 0.8, 0.2, "chip")
    return k


# --- parts of the board that come off ---------------------------------------------------


def modulator(m, uv, rects, rear):
    for o in rear:
        if o.name.startswith("modulator"):
            for v in o.data.vertices:
                v.co.x = max(v.co.x, -100.8)
    px0, px1, py0, py1 = lay.MODULATOR
    x0, x1, y1, y0 = X(px0), X(px1), Y(py0), Y(py1)
    cx, cy, w, d, z1 = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, ZB + lay.MOD_H
    can = geo.box("can", (w, d, lay.MOD_H - 0.9), (cx, cy, ZB + 0.3), m["tin"], 0.4, 2)
    lid = geo.loft(
        "canlid",
        [
            geo.xy(geo.rrect(w + 0.5 - 2 * i, d + 0.5 - 2 * i, 0.8, 2, cx, cy), z)
            for i, z in ((0, z1 - 4.6), (0, z1 - 0.5), (0.5, z1))
        ],
        m["tin"],
        False,
    )
    k = bits.Kit(uv, rects)
    k.at(cx, cy, z1).label("astec", 29.8, 17.0, 0, 0, 0.06)
    k.at(cx + 12.9, cy - 5.4, z1).tube(
        [(3.0, 0.05), (3.0, 0.12), (2.5, 0.12, "tuning"), (2.5, 0.08, "tuning")], "black", "z", 20
    )
    k.box(2.6, 0.5, 0.02, "black", z=0.09)
    for s in (-1, 1):  # slits and the lugs that lock the lid
        for q in (-0.36, -0.12, 0.12, 0.36):
            k.at(cx + q * w, cy + s * (d / 2 + 0.27), z1 - 3.4).box(5.4, 0.06, 0.8, "black")
        for q in (-0.36, -0.12, 0.12, 0.36):
            for z in (3.4, 8.0, 12.6):
                k.at(cx + s * (w / 2 + (0.27 if z < 4.6 else 0.02)), cy + q * d, z1 - z).box(0.06, 3.6, 0.8, "black")
        for q in (-0.36, 0.36):
            k.at(cx + q * w, cy + s * (d / 2 - 0.4), 3.6).box(2.4, 0.5, 4, "pin", floor=True)  # legs through the board
    for i in range(4):
        k.at(x1 - 1.6, cy - 6 + i * 4, ZB).wire([(0, 0, 0.4), (0, 0, -2.6)], 0.35)
    return [can, lid, k.make("bits_mod", m["bits"]), *rear]


def regulator(m, uv, rects):
    """7805 lying on the foot of the heat sink, legs to the right."""
    x, y = lay.REGULATOR
    z = ZB + lay.SHEET
    plate = geo.box("tab", (9.6, 10.2, 1.3), (X(x) - 0.1, Y(y), z), m["tin"], 0.2, 1)
    geo.cut(plate, [geo.cylinder("t", 1.8, z - 2, z + 4, "z", None, (X(x), Y(y)), 16)])
    k = bits.Kit(uv, rects)
    k.at(X(x) + 9.1, Y(y), z).box(8.9, 10.2, 4.4, "transistor", taper=0.3, top="reg", floor=True)
    for q in (-2.54, 0, 2.54):
        k.wire([(4.3, q, 2.4), (6.4, q, 2.4), (7.0, q, 1.8), (7.0, q, -lay.SHEET - 2.4)], 0.42)
    return [plate, k.make("bits_reg", m["bits"])]


def bolt(m, uv):
    x, y = lay.REGULATOR
    k = bits.Kit(uv)
    z = ZB + lay.SHEET + 1.35
    k.at(X(x), Y(y), z).tube([(2.7, 0), (2.7, 1.2), (2.2, 1.8)], "plate", "z", 16)
    k.box(4.4, 0.7, 0.04, "black", z=1.8)
    k.tube([(0.4, -7.2), (1.45, -6.6), (1.45, 0)], "plate", "z", 12)
    return [k.make("bits_bolt", m["bits"])]


def heat_sink(m, uv):
    z, t = lay.SINK_Z, lay.SHEET
    pts = [(X(x), Y(y)) for x, y in reversed(lay.SINK)]
    plate = geo.prism("sink", pts, "z", z, z + t, m["alu"], 0.15, 1)
    # web down to the foot: its front edge slants back
    x = X(1880)
    y1, y0 = Y(30), Y(240)
    web = geo.prism(
        "sinkweb",
        [(y0, z + t), (y1, z + t), (y1, 14.0), (Y(118), 9.6), (Y(127), ZB + 0.02), (Y(232), ZB + 0.02), (y0, 9.0)],
        "x",
        x,
        x + t,
        m["alu"],
    )
    foot = geo.box("sinkfoot", (X(1990) - x, 10.4, t), ((X(1990) + x) / 2, Y(179), ZB + 0.02), m["alu"], 0.1, 1)
    geo.cut(foot, [geo.cylinder("t", 1.8, ZB - 2, ZB + 4, "z", None, (X(lay.REGULATOR[0]), Y(lay.REGULATOR[1])), 16)])
    k = bits.Kit(uv)
    for px, py in lay.PADS_FOAM:
        k.at(X(px), Y(py), z + t).box(9.0, 5.0, 1.6, "foam", taper=0.2)
    return [plate, web, foot, k.make("bits_foam", m["bits"])]


def speaker(m, uv, rects):
    x, y = lay.SPEAKER
    k = bits.Kit(uv, rects)
    k.at(X(x), Y(y), ZB).tube([(10.6, 0.1), (11.2, 0.6), (11.2, 6.2), (10.5, 6.9), (7.0, 7.0)], "black", "z", 36)
    k.tube([(6.5, 6.9), (6.5, 8.8), (6.2, 9.1)], "goldcap", "z", 28)
    u0, v0, u1, v1 = rects["speaker"][0]
    rim = [(math.cos(math.tau * i / 28), math.sin(math.tau * i / 28)) for i in range(28)]
    n = k._add([(6.2 * c, 6.2 * s, 9.12) for c, s in rim])
    k.poly(
        [n + i for i in range(28)],
        [((u0 + u1) / 2 + (u1 - u0) * 0.47 * c, (v0 + v1) / 2 + (v1 - v0) * 0.47 * s) for c, s in rim],
    )
    k.at(X(x), Y(y), ZB).tube(
        [(4.0, -0.9), (4.4, -0.7, "copper"), (5.2, -0.7, "copper"), (5.2, -0.4), (6.5, -0.4), (6.5, 0.1)],
        "plate",
        "z",
        24,
    )
    for q in (-3.2, 3.2):
        k.at(X(x) + 11.2, Y(y) + q, ZB).box(3.6, 1.8, 0.5, "pin", x=1.0, z=2.2, floor=True)
        k.wire([(2.4, 0, 2.4), (2.4, 0, -1.8)], 0.4)
    return [k.make("bits_speaker", m["bits"])]


def board_screw(m, uv):
    k = bits.Kit(uv)
    k.at(X(lay.SCREW[0]), Y(lay.SCREW[1]), ZB).screw(3.0, 0, 1.9)
    k.tube([(0.4, -4.4), (1.3, -3.8), (1.3, 0)], "solder", "z", 10)
    return [k.make("bits_boardscrew", m["bits"])]


# --- kit ------------------------------------------------------------------------------


def open_kit(a, arts):
    c = op.closed(machine.build(a, arts), "system", "keys")
    m = {q.name: q for q in bpy.data.materials}
    m |= {
        "board": pl.material("mainboard", "#ffffff", 0.42, tex=f"{a}/spectrum_board.png"),
        "bits": pl.material("bits", "#ffffff", 0.46, tex=f"{a}/spectrum_inside.png"),
        "tin": pl.material("tin", "#c2beb6", 0.36, 0.85),
        "alu": pl.material("alu", "#b3b5b5", 0.55, 0.6),
    }
    m["inside"] = m[
        "case"
    ].copy()  # the floor of the base: a shiny one would glare through the sockets of the closed computer
    m["inside"].name = "inside"
    for n, gloss in (("inside", 0.16), ("board", 0.2)):
        m[n].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = gloss
    for obs in c.values():
        place(obs, [-q for q in machine.AT_PC])
    uv, rects = arts["in_uv"], arts["in"]

    def take(obs, *names):
        got = [o for o in obs if o.name.split(".")[0] in names]
        for o in got:
            obs.remove(o)
        return got

    base, top = c["system"], c["panel_top"]
    for o in take(base, "board", "way"):  # the whole board takes the place of its edge
        bpy.data.objects.remove(o)
    heads = take(base, "screw", "cross")
    aerial = take(base, "modulator", "sleeve", "insul", "bore")
    socket_faces = take(base, "jack", "collar", "pin", "spring")
    plate = take(top, "face")
    ic = chips(m, uv, rects)
    k = ic.pop("mainboard")
    small_parts(k)
    ula_socket(k)
    x, y = lay.CRYSTALS["X1"]
    can = geo.prism("crystal", geo.rrect(11, 4.4, 2.1, 5, X(x), Y(y)), "z", ZB + 0.8, ZB + 13.4, m["tin"], 0.6, 2)
    rim = geo.prism("crystal", geo.rrect(12, 5.2, 2.5, 5, X(x), Y(y)), "z", ZB + 0.2, ZB + 1.0, m["tin"])
    small = [can, rim, solder_bumps(uv).make("bits_solder", m["bits"]), k.make("bits_fixed", m["bits"])]
    main = [board(m), jacks(m, uv, socket_faces).make("bits_jacks", m["bits"]), *socket_faces]

    P, up = op.Part, op.move
    hang = lambda kb: [op.hinge(2, (0, TAIL_Y, TAIL_Z), (1, 0, 0), tail_turn(kb), (0.55, 1))]  # noqa: E731
    parts = [
        P("base", "Base", base_extra(m, base), ao=(1024, 1024), note="Ten slots on the right let cooling air in, eight round holes let the sound out."),
        P("screws_case", "Case screws", case_screws(m, uv, heads), [up(1, (0, 0, -34), (0.4, 1))], note="They come in from below and hold the two halves of the case together."),
        P("panel_top", "Top half", lid_extra(m, top), [up(2, (0, 0, 120), (0, 0.6)), up(2, (0, 60, 92), (0.6, 1))], ao=(2048, 1024),
          note="The keyboard stays in this half. Lift it slowly: two short ribbon tails still join it to the board."),
        P("faceplate", "Faceplate", [under_plate(m, plate[0])], [up(3, (0, 0, 172), (0.25, 0.9))], "panel_top", ao=(1024, 512),
          note="Printed sheet metal. It holds the rubber keys down."),
        P("clips", "Faceplate clips", clips(m, uv), [up(3, (0, 0, -20), (0, 0.3))], "panel_top", note="They hold the metal faceplate on the upper case."),
        P("keys", "Rubber keys", c["panel_keys"], [up(3, (0, 0, 112), (0.35, 1))], "panel_top", ao=(2048, 1024), planar=("key",),
          note="All forty keys are one piece of rubber."),
        P("membrane", "Keyboard membrane", membrane(m, rects), [up(4, (0, 0, 62))], "panel_top",
          note="Two printed films. A key press joins one of eight half rows to one of five columns."),
        P("cable_tail_left", "Keyboard tail, 5 lines", tail(m, rects, "KB1", 5), hang("KB1"), "membrane", note="Brings the five columns of the keyboard to the main board. It breaks easily."),
        P("cable_tail_right", "Keyboard tail, 8 lines", tail(m, rects, "KB2", 8), hang("KB2"), "membrane", note="Brings the eight half rows of the keyboard to the main board. It breaks easily."),
        P("mainboard", "Main board", main, [up(6, (0, 0, 62), (0.2, 1))], ao=(1024, 1024), mates=("components",),
          note="Issue 4B, from 1984. The edge at the back is the expansion port."),
        P("components", "Small parts", small, [], "mainboard", note="Resistors, capacitors, diodes and the two crystals that set the pace of the computer and of the colours."),
        P("screw_board", "Board screw", board_screw(m, uv), [up(6, (0, 0, 88), (0, 0.8))], note="Holds the main board to the lower case."),
        P("bolt_sink", "Heat sink bolt", bolt(m, uv), [up(5, (0, 0, 40), (0, 0.45))], "mainboard", note="Holds the voltage regulator and its heat sink together."),
        P("heat_sink", "Heat sink", heat_sink(m, uv), [up(5, (-8, 0, 0), (0.35, 0.55)), up(5, (0, 34, 58), (0.55, 1))], "mainboard",
          note="Bent aluminium that spreads the heat of the voltage regulator over the logic chips."),
        P("regulator", "7805 voltage regulator", regulator(m, uv, rects), [up(7, (0, 0, 22))], "mainboard",
          note="Makes 5 volts from the 9 volts of the power supply. The difference turns into heat."),
        P("rf_modulator", "UHF modulator", modulator(m, uv, rects, aerial), [up(7, (0, 0, 34))], "mainboard",
          note="Turns the picture into a television signal, on channel 36."),
        P("speaker", "Speaker", speaker(m, uv, rects), [up(7, (0, 0, 26))], "mainboard", note="All the sound comes from this one, switched on and off by the processor."),
    ]  # fmt: skip
    names = {
        "ic_ula": ("ULA", 26, "Sinclair's own chip: it makes the picture and reads the keyboard and the tape."),
        "ic_cpu": ("Z80A CPU", 24, "8-bit processor at 3.5 MHz."),
        "ic_rom": ("16 KB ROM", 24, "Sinclair BASIC and the character shapes."),
        "ram_lower": ("Lower RAM, 16 KB", 18, "Eight chips shared with the ULA, which fetches the picture from here."),
        "ram_upper": ("Upper RAM, 32 KB", 18, "The eight chips that make a 16K machine a 48K one."),
    }
    parts += [
        P(n, en, [ic[n].make("bits_" + n, m["bits"])], [up(7, (0, 0, dz))], "mainboard", note=note)
        for n, (en, dz, note) in names.items()
    ]
    return {
        "parts": parts,
        "steps": STEPS,
        "replaces": ["system", "keys"],
        "at": machine.AT_PC,
        "motions": [up(1, (0, 0, 55), (0, 0.5))],
    }
