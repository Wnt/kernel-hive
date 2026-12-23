"""Main board MPU-16, memory, serial card and the kit of parts for the NWS-3260 that opens.

`open_kit` takes the closed machine apart into its own objects (openable.closed) and adds the insides: the boards here,
drives, supply and sheet metal from nws3260_units.py.  Sources and estimates: nws3260.sources.md, "Inside".
"""

import bits
import geo
import openable as op
import pipeline as pl
from inside import cable, crystal, header, legs, plate, plated, shroud, small, tant

from machines import nws3260_case as case
from machines import nws3260_cover as cover
from machines import nws3260_layout as lay
from machines import nws3260_lid as lids
from machines import nws3260_units as units

ZB = lay.ZB


def materials(a):
    return {
        "boards": pl.material("boards", "#ffffff", 0.44, tex=f"{a}/nws_boards.png"),
        "bits": pl.material("bits", "#ffffff", 0.5, tex=f"{a}/nws_inside.png"),
        "sheet": pl.material("sheet", "#c9c7c2", 0.32, 0.85, tex=f"{a}/nws_zinc.png"),
        "champ": pl.material("champ", "#c6c1b8", 0.3, 0.9, tex=f"{a}/nws_brushed.png"),
        "clear": pl.material("clear", "#ffffff", 0.12, tex=f"{a}/nws_clear.png", blend=True),
    }


# --- parts of the main board ------------------------------------------------------


def chip(k, ref, q, same):
    (_, _, w, h), kind, n, tall, _, _ = q
    nx, ny = n if isinstance(n, tuple) else (n, n)
    if kind == "qfp":
        for c, s in ((nx, (0, 2)), (ny, (1, 3))):
            legs(k, c, (h * 0.93, w * 0.93), (w / 2, h / 2), tall * 0.5, 0.7, 0.9, sides=s)
    elif kind == "plcc":
        legs(k, nx, (h * 0.86, w * 0.86), (w / 2, h / 2), tall * 0.62, 0.32, 0, 0.62)
    elif tall > 3:  # J leads
        legs(k, nx, (h * 0.9, w * 0.93), (w / 2, h / 2), tall * 0.5, 0.35, 0, 0.55, (1, 3))
    else:
        legs(k, nx, (h * 0.9, w * 0.9), (w / 2, h / 2), tall * 0.5, 0.5, 0.7, 0.42, (1, 3))
    k.box(w, h, tall * 0.5, "chip", z=0.25, taper=-0.12)
    k.box(w, h, tall * 0.5, "chip", z=0.25 + tall * 0.5, taper=0.18, top=same[ref])


def dil(k, pins, rows, w, h, top, body="chip", up=0.6, tall=3.6):
    """Dual in-line package lying along x; its leads reach down to the frame's zero."""
    legs(k, pins // 2, (6, pins * 1.27), (0, h / 2), up + tall * 0.45, (rows - h) / 2 + 0.15, 0, 0.4, (1, 3))
    k.box(w, h, tall * 0.5, body, z=up, taper=-0.2, floor=True)
    k.box(w, h, tall * 0.5, body, z=up + tall * 0.5, taper=0.25, top=top)


def strip_socket(k, w, d, h, col, n, along=True, pins="gold"):
    """Plug connector: a body with two rows of contacts in its open face."""
    k.box(w, d, h, col, z=0.1)
    for i in range(n):
        t = (i - (n - 1) / 2) * ((w if along else d) - 6) / n
        for s in (-1, 1):
            x, y = (t, s * 1.27) if along else (s * 1.27, t)
            k.box(0.9, 0.9, 0.05, "socket" if col != "socket" else pins, x=x, y=y, z=h + 0.1)


def switches(k, w, d, n):
    k.box(w, d, 5.2, "switch", z=0.1, taper=0.2)
    for i in range(n):
        y = (i - (n - 1) / 2) * 2.54
        k.box(3.6, 1.3, 0.05, "socket", y=y, z=5.3)
        k.box(1.3, 1.1, 0.9, "white", x=1.0 if i % 3 else -1.0, y=y, z=5.3)


def connectors(k):
    def at(q, z=0.0, rz=0.0):
        return k.at(*lay.at(q[0], q[1]), ZB + z, rz)

    for y in lay.SIMMY:  # memory sockets: long body, latch towers with their sprung clips
        at((lay.SIMMX, y)).box(98, 6.0, 7.2, "cream", z=0.1, top="simm")
        for s in (-1, 1):
            k.box(4.4, 5.6, 5.4, "cream", x=s * 46.8, z=7.3, taper=0.3)
            k.box(1.0, 3.6, 9.4, "steel", x=s * 49.8, z=3.2, taper=0.2)
            k.box(4.4, 0.6, 3.6, "steel", x=s * 47.6, y=-2.9, z=8.8)
    x, y, w = lay.CN1
    at((x, y)).box(w, 9.6, 10.6, "pale", z=0.1)
    k.at(*lay.at(x, y + 4.85), ZB + 5.4, 180, 0, 90).label("din", w - 3, 5.6)
    for s in (-1, 1):
        at((x + s * (w / 2 + 3), y)).box(6, 8, 7, "pale", z=0.1)
        k.tube([(1.8, 7.1), (1.8, 7.16)], "socket", "z", 10)
    at(lay.CN6)
    shroud(k, lay.CN6[2], lay.CN6[3], 9.0, "capgrey", z=0.1)
    pins(k, 25, 2, 2.54, 2.54)
    at(lay.CN11)
    shroud(k, lay.CN11[2], lay.CN11[3], 9.0, "socket", z=0.1)
    pins(k, 2, 17, 2.54, 2.54)
    at(lay.CN9)
    shroud(k, lay.CN9[2], lay.CN9[3], 6.4, "socket", z=0.1)
    pins(k, 2, 25, 2.0, 2.0, 0.5)
    at(lay.CN12)
    strip_socket(k, lay.CN12[2], lay.CN12[3], 6.6, "socket", 20)
    at(lay.CN13)
    shroud(k, lay.CN13[2], lay.CN13[3], 6.0, "white", 0.8, 0.1)
    pins(k, 5, 1, 2.0, 2.0, 0.5)
    at(lay.CN10)
    k.box(lay.CN10[2], lay.CN10[3], 3.2, "white", z=0.1)
    k.box(lay.CN10[2], 1.2, 9.5, "white", y=-3.7, z=3.2)
    for i in range(8):
        k.box(1.1, 1.1, 10.6, "tin", x=(i - 3.5) * 3.96, z=3.2)
    for q, col, n in ((lay.CN8, "switch", 5), (lay.CN7, "white", 4)):
        at(q)
        shroud(k, q[2], q[3], 6.6, col, 0.7, 0.1)
        pins(k, 1, n, 2.0, 2.5, 0.5)
    at(lay.IC123).box(lay.IC123[2], 2.8, 7.4, "socket", z=1.6, taper=0.2)
    for i in range(20):
        k.box(0.5, 0.5, 1.8, "tin", x=(i - 9.5) * 1.9, z=0)
    at(lay.JP)
    header(k, 2, 1, 5.6)


def pins(k, nx, ny, px, py, w=0.64):
    for i in range(nx):
        for j in range(ny):
            k.box(w, w, 5.6, "gold", x=(i - (nx - 1) / 2) * px, y=(j - (ny - 1) / 2) * py, z=1.6)


def small_parts(k):
    def at(x, y, rz=0.0):
        return k.at(*lay.at(x, y), ZB, rz)

    for x, y in lay.SMDCANS:
        at(x, y, 90).box(6.6, 6.6, 1.0, "socket", z=0.1)
        k.tube([(2.7, 1.1), (3.1, 1.4), (3.1, 5.0), (2.8, 5.5)], "captop", "z", 14)
        k.box(1.6, 3.8, 0.05, "black", x=-1.7, z=5.5)
    for x, y, dia, h in lay.CANS:
        at(x, y).can(dia, h, "bluecan" if dia > 6 or y > 100 else "black")
    for x, y in lay.TANTS:
        at(x, y)
        tant(k, 6.8, 4.0, 2.8)
    for x, y in lay.FUSES:
        at(x, y).box(8.0, 3.0, 2.6, "white", z=0.1, taper=0.1)
        for s in (-1, 1):
            k.box(1.4, 3.1, 2.7, "tin", x=s * 3.6, z=0.08)
    for x, y, along in lay.CRYSTALS:
        at(x, y)
        crystal(k, along, 11.0, 3.5)
    for q in lay.OSC:
        x, y, w, h = lay.OSC[q][:4]
        dil(at(x, y), 14, 7.62, w, h, q, "chip", 0.5, 4.6)
    x, y, w, h = lay.DELAY
    dil(at(x, y), 14, 7.62, w, h, "delay", "chip", 0.5, 5.4)
    x, y, w, h = lay.IC71
    dil(at(x, y), 24, 7.62, w, h, "ic71", "brown", 0.8, 3.4)
    for x, y, w, _h in (lay.EPROM, lay.TIMER):  # their sockets stay when the chips are pulled
        n = round((w - 1.5) / 2.54)
        for s in (-1, 1):
            at(x, y + s * 7.62).box(n * 2.54 + 0.6, 3.0, 4.4, "socket", z=0.1)
            for i in range(n):
                k.box(1.2, 1.2, 0.05, "gold", x=(i - (n - 1) / 2) * 2.54, z=4.5)
        for s in (-1, 0, 1):
            at(x, y).box(3, 12.4, 2.4, "socket", x=s * w * 0.4, z=0.6)
    for q in (lay.SW2, lay.SW3):
        at(*q[:2])
        switches(k, *q[2:])
    x, y = lay.SW1
    at(x, y).box(6.4, 8, 6.6, "socket", z=0.1, taper=0.2)
    k.tube([(1.7, -3.0), (1.7, -9.6), (1.4, -10)], "red", "x", 12)
    for x, y in lay.LEDS:
        at(x, y).box(3.0, 1.8, 1.4, "led", z=0.1, taper=0.2)
    x, y = lay.IC65
    at(x, y, 90).box(20.8, 9.6, 3.8, "socket", z=0.1)
    k.box(19, 6.4, 3.4, "chip", z=4.0, taper=0.25)
    k.box(15, 5.6, 0.06, "white", z=7.4)
    # two wires added by the maker, along the front edge to the right
    for dy, c in ((0, "ribbon"), (2.2, "ribbon")):
        k.at()
        pts = [
            (-11.6, 4.4 - dy * 2.6),
            (-6, 8.2 - dy),
            (4, 10.8 - dy),
            (60, 10.6 - dy),
            (118, 8.8 - dy),
            (129, 7.8 - dy),
            (139.6, 3 - dy),
        ]
        cable(k, [(*lay.at(*p), ZB + (0.8 if i in (0, 6) else 4.2)) for i, p in enumerate(pts)], 0.95, c, 6, 4)
    at(-1.6, 9.6, 6).box(8.4, 2.5, 2.6, "white", z=3.0)
    at(-1.2, 7.2, 6).box(8.4, 2.5, 2.6, "red", z=3.0)
    at(129, 7.2).box(1.6, 4.6, 3.6, "black", z=1.6)


def port_bodies(k):
    """Connector bodies behind the rear panel; their faces belong to the closed model."""
    for n, w in (("aui", 37), ("scsi", 43), ("par", 42), ("ser", 30)):
        k.at(case.PORTX[n], case.PLATE - 9.6, ZB).box(w, 14, 5.4, "socket", z=0.2)
        k.box(w, 11, 8.6, "socket", z=5.6, y=-3, taper=0.6)
        k.box(w + 1, 6, 9.4, "tin", z=4.6, y=5.4, taper=0.2)
        for s in (-1, 1):
            k.box(4, 8, 13, "steel", x=s * (w / 2 + 1.2), y=3, z=0.1)


def board_plate(m, br):
    """The bare board with its real outline and holes; pictures of both sides."""
    pts = [lay.at(*p) for p in lay.OUTLINE]
    ob = geo.prism("bits_mpu", pts, "z", ZB - 1.6, ZB, m["boards"])
    cut = [
        geo.prism("o", geo.rrect(lay.OVALW, ln, lay.OVALW / 2 - 0.05, 6, *lay.at(x, y)), "z", ZB - 5, ZB + 5, None)
        for x, y, ln in lay.OVALS
    ]
    geo.cut(ob, cut)
    x0, x1, y0, y1 = min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)
    la = pl.layer(ob.data, "art").data
    for f in ob.data.polygons:
        r = br["main" if f.normal.z > 0 else "under"]
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            s, t = (c.x - x0) / (x1 - x0), (c.y - y0) / (y1 - y0)
            if f.normal.z < 0:
                t = 1 - t
            la[li].uv = (r[0] + (r[2] - r[0]) * s, r[1] + (r[3] - r[1]) * t) if abs(f.normal.z) > 0.5 else br["edge"]
    return ob


def pane(m, x0, x1, y0, y1, z):
    """Yellowish clear sheet over the rear of the board, on its spacers."""
    a, b = lay.at(x0, y0), lay.at(x1, y1)
    return geo.box(
        "bits_pane", (b[0] - a[0], b[1] - a[1], 0.6), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z), m["clear"], 0
    )


def mainboard(m, uv, rects, br, same):
    k = bits.Kit(uv, rects)
    for ref, q in lay.CHIPS.items():
        chip(k.at(*lay.at(q[0][0], q[0][1]), ZB), ref, q, same)
    for ref, (x, y, side, n) in lay.PGA.items():
        k.at(*lay.at(x, y), ZB).box(side, side, 2.6, "cer", z=1.3, floor=True, top=ref)
        r = side * 0.215
        for i in range(n):
            for s in (-1, 1):
                t = (i - (n - 1) / 2) * 2.54
                k.box(0.5, 0.5, 1.3, "gold", x=t, y=s * (n - 1) * 1.27)
                k.box(0.5, 0.5, 1.3, "gold", x=s * (n - 1) * 1.27, y=t)
        u0, v0, u1, v1 = rects[ref][0]
        c = [
            (u0 + (u1 - u0) * p, v0 + (v1 - v0) * q)
            for p, q in ((0.285, 0.285), (0.715, 0.285), (0.715, 0.715), (0.285, 0.715))
        ]
        e = k._add(
            [
                (-r, -r, 3.9),
                (r, -r, 3.9),
                (r, r, 3.9),
                (-r, r, 3.9),
                (-r, -r, 4.4),
                (r, -r, 4.4),
                (r, r, 4.4),
                (-r, r, 4.4),
            ]
        )
        for i in range(4):
            j = (i + 1) % 4
            k.poly([e + i, e + j, e + 4 + j, e + 4 + i], "lid")
        k.poly([e + 4, e + 5, e + 6, e + 7], c)
    for ref, q in lay.UNDER.items():
        chip(k.at(*lay.at(q[0][0], q[0][1]), ZB - 1.6, 0, 0, 180), ref, q, same)
    for o in (-0.8, 0.8):
        k.at()
        cable(
            k,
            [(*lay.at(x + o * 1.4, y + o), ZB - (3.2 if i else 2.4)) for i, (x, y) in enumerate(lay.PATCH)],
            0.6,
            "ribbon",
            5,
            4,
        )
    connectors(k)
    small_parts(k)
    port_bodies(k)
    for x, y in lay.HOLES:
        k.at(*lay.at(x, y), ZB).screw(3.1, 0.05, 2.0)
    k.at(*lay.at(-28.3, 86.2), ZB + 0.1).label("mb16", 7.6, 19.6)
    for x, y in ((-7.4, 95), (-7.4, 62), (38, 120), (88, 118), (120, 84), (-3, 150), (62, 126)):
        k.at(*lay.at(x, y), ZB)
        small(k, True, 2.0, 1.3)
    return [board_plate(m, br), k.make("bits_mpu2", m["bits"])]


def module(m, uv, rects, br, y):
    """HB56A49A: plain side to the front, nine chips on the rear side."""
    x, y = lay.at(lay.SIMMX, y)
    z0, z1, t = ZB + 3.4, ZB + 25.4, 1.3
    ob = geo.box("bits_ram", (88.9, t, z1 - z0), (x, y, z0), m["boards"], 0)
    la = pl.layer(ob.data, "art").data
    for f in ob.data.polygons:
        r = br["ram" if f.normal.y < 0 else "ramr"]
        for li in f.loop_indices:
            c = ob.matrix_world @ ob.data.vertices[ob.data.loops[li].vertex_index].co
            s, v = (c.x - x) / 88.9 + 0.5, (c.z - z0) / (z1 - z0)
            if f.normal.y > 0:
                s = 1 - s
            la[li].uv = (r[0] + (r[2] - r[0]) * s, r[1] + (r[3] - r[1]) * v) if abs(f.normal.y) > 0.5 else br["edge"]
    k = bits.Kit(uv, rects)
    for i in range(9):
        a, b = (i, 0) if i < 5 else (i - 4.5, 1)
        k.at(x + (a - 2) * 17.5, y + t / 2, z0 + 9.4 + b * 8.4, 180, 0, 90)
        k.box(17.1, 6.9, 3.2, "chip", z=0.3, taper=0.15, top="soj")
        for s in (-1, 1):
            for j in range(5):
                for q in (-1, 1):
                    k.box(0.7, 0.35, 1.7, "tin", x=q * (2.6 + j * 1.27), y=s * 3.6, z=0.05)
    return [ob, k.make("bits_ram2", m["bits"])]


def socketed(m, uv, rects, q, name, body):
    x, y, w, h = q
    k = bits.Kit(uv, rects)
    k.at(*lay.at(x, y), ZB + 1.4)
    dil(k, 32 if name == "eprom" else 24, 15.24, w, h, name, body, 3.6, 4.0)
    if name == "timer":  # the battery and crystal sit in the thick cap
        k.box(w - 1, h - 0.6, 1.2, "chip", z=7.6, taper=0.3, top="timer")
    return [k.make("bits_" + name, m["bits"])]


# --- serial card ------------------------------------------------------------------


def serial_card(m, uv, rects, br, rear):
    w, d = lay.CARD
    x, y = lay.CARDX, lay.CARDY
    ob = plate(m, br, "card", "card", x - w / 2, x + w / 2, y - d, y, ZB)
    k = bits.Kit(uv, rects)

    def at(u, v, z=0.0, rz=0.0):
        return k.at(x + u, y - v, ZB + z, rz)

    for u, v in lay.RSL["filters"]:
        at(u, v).box(2.2, 7.6, 6.4, "blue", z=0.8, taper=0.5)
        for s in (-1, 1):
            k.box(0.5, 0.5, 1, "tin", y=s * 2.5)
    for ref, (u, v, n, _r) in lay.RSL["dips"].items():
        dil(at(u, v), n, 7.62, n * 1.27, 6.3, ref)
    for i, (u, v) in enumerate(lay.RSL["cans"]):
        at(u, v).can(6.4 if i else 7.8, 11.5, "black")
    for u, v in lay.RSL["discs"]:
        at(u, v).box(5.6, 2.4, 5.4, "blue", z=1.0, taper=0.6)
    for u, v in lay.RSL["diodes"]:
        at(u, v).axial(4.2, 1.0, 9, "orange")
    for u, v in lay.RSL["screws"]:
        units.gold_screw(k, x + u, y - v, ZB, 2.7)
    at(0, 11).box(54, 12, 11.6, "socket", z=0.4, taper=0.2)
    at(0, 4.6).box(53, 6, 12.4, "zinc", z=0.6)
    at(0, 106).box(77, 11, 10.6, "pale", z=0.1)
    k.at(x, y - 111.55, ZB + 5.4, 0, 0, 90).label("din", 74, 5.6)
    return [ob, k.make("bits_card", m["bits"]), *rear]


# --- the kit ----------------------------------------------------------------------

STEPS = ["Unplug the mouse and take the keyboard off", "Lift out the memory door", "Fold the display down", "Turn the top cover over to the left",
         "Unplug the display and lift out the floppy drive", "Lift out the hard disk", "Take out the power supply and the fan", "Lift the metal frame off",
         "Pull the serial card", "Lift out the main board", "Pull the memory and the socketed chips"]  # fmt: skip


def span_of(o):
    c = [o.matrix_world @ geo.Vector(p) for p in o.bound_box]
    return [(min(v[i] for v in c), max(v[i] for v in c)) for i in range(3)]


def sort_base(obs):
    """The closed base by what each piece belongs to once the machine is open."""
    out = {"tray": [], "board": [], "card": [], "floppy": [], "inlet": [], "lip": []}
    a, b = case.SLOT[:2]
    for o in obs:
        (x0, x1), (y0, y1), (z0, z1) = span_of(o)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        if o.name.startswith("inlet"):
            key = "inlet"
        elif o.name.startswith("traytop"):
            key = "lip"
        elif x0 > 145 and abs(cy - 19.4) < 55 and x1 - x0 < 40 and z1 < 48 and z0 > 2:
            key = "floppy"
        elif cy > 198 and x1 - x0 < 260 and z0 > 5.5 and z1 < 42 and y0 > 185:
            key = "card" if a - 2 < cx < b + 2 else "board" if case.REAR[0] - 4 < cx < case.REAR[1] + 6 else "tray"
        else:
            key = "tray"
        out[key].append(o)
    return out


def open_kit(a, arts, built):
    """built: what `build(a, arts)` of the closed machine returned."""
    for o in built["groups"]["system"]:
        if o.name.startswith(("fill_inlet", "fill_pin")):
            o.name = "inlet_" + o.name[5:]
    for o in built["panels"]["panel_lid"]["parts"]:
        if o.name.startswith("panel_edge"):  # openable.closed keeps a picture only when it finds its edge by this name
            o.name = "tube_edge"
    shell = op.closed(built, "system", "lid", "keyboard", "mouse", "cables")
    base = sort_base(shell["system"])
    m = materials(a)
    m["shell"] = next(q for o in shell["system"] for q in o.data.materials if q and q.name == "shell")
    m["steel"] = pl.material("nickel", "#c9c6bd", 0.3, 0.9)
    for o in base["lip"]:
        geo.bpy.data.objects.remove(o)
    for o in base[
        "inlet"
    ]:  # the cover has to pass it on its way up, so its face ends level with the outside of that wall
        geo.move(o, (0, -3.8, 0))
    uv, rects, same = arts["in_uv"], arts["in"], arts["same"]
    br = arts["boards"]
    flat = br | {"under": br["edge"]}
    P, up, UP = op.Part, op.move, lambda s, z, span=(0, 1): op.move(s, (0, 0, z), span)
    rims = [o for o in base["tray"] if o.name.startswith("rim")]
    _, bar = cover.split_rim(rims[0])
    # hidden pockets: behind the bezel of the floppy drive, and in the cover's bar where the drive's front end stands
    geo.cut(rims[0], [geo.box("pocket", (13, 107.8, 14.4), (174.5, 19.4, 20.8), None, 0)])
    geo.cut(
        bar,
        [
            geo.box("pocket", (161, 13, 20), (77.5, -26.5, 18), None, 0),
            geo.box("pocket", (8, 13, 20), (-154, -26.5, 18), None, 0),
        ],
    )
    for o in base[
        "tray"
    ]:  # the rear wall is recessed where the connector panel stands; closed, nobody sees the two meet
        if o.name.startswith(("tray", "rim", "rearwall")):
            geo.cut(o, [geo.box("pocket", (210.2, 12, 40), (-47.35, case.PLATE - 5.88, 7.0), None, 0)])
    top = [*shell["panel_top"], bar, *cover.cover_inside(m, uv, rects)]
    board = [*mainboard(m, uv, rects, br, same), *base["board"], pane(m, -92, 30, 188, 240, ZB + 14)]
    sheets = {
        "frame": units.frame(m, uv, rects) + units.scsi_ribbon(m, uv, rects),
        "psu": units.psu(m, uv, rects, flat, base["inlet"]),
        "fan": units.fan(m, uv, rects),
    }
    tray = units.tray(m, uv, rects)
    for g in (*sheets.values(), tray):
        plated(g, {"zinc": m["sheet"]})
    turn = [UP(4, 106, (0, 0.4)), op.hinge(4, (-192, 0, -2), (0, 1, 0), -180, (0.25, 1))]
    out = [UP(7, 130, (0.14, 0.66)), up(7, (0, 235, 0), (0.6, 1))]  # supply, fan and leads together
    # main board: front edge up over the wall and the front posts, forward by the length of its slots until the connectors
    # leave their openings, then up off the tall posts and level again
    foot = (0, lay.Y0 + 268, ZB)
    pull = [op.hinge(10, foot, (1, 0, 0), 13, (0.6, 1)), up(10, (0, -6.8, 0), (0.025, 0.26)), up(10, (0, -1.2, 0), (0.29, 0.37)), UP(10, 105, (0.27, 1)),
            up(10, (0, -8, 0), (0.6, 1)), op.hinge(10, foot, (1, 0, 0), -13, (0, 0.27))]  # fmt: skip
    parts = [
        P("base", "Lower case", [*base["tray"], *tray], ao=(1536, 1024), note="Posts pass through the main board and carry the metal frame."),
        P("mouse", "Mouse", shell["mouse"] + shell["cables"], [up(1, (90, 0, 0), (0, 0.4))], ao=(512, 512), note="Three buttons."),
        P("keyboard", "Keyboard", [*shell["keyboard"], *cover.keyboard_plug(m, uv, rects)], [up(1, (0, -40, 34), (0.3, 0.65)), up(1, (0, -130, -34), (0.65, 1))], ao=(2048, 1024),
          note="Held by two nickel brackets; its flat cable plugs into the main board."),
        P("panel_memdoor", "Memory door", shell["panel_memdoor"], [UP(2, 90, (0, 0.45)), up(2, (560, 0, -30), (0.35, 1))], ao=(256, 256), note="Memory can be added without opening the case."),
        P("panel_top", "Top cover", top, turn, ao=(1536, 1024), note="The display stays on it."),
        P("panel_lid", "Display", shell["panel_lid"], [op.hinge(3, lids.HINGE, (1, 0, 0), lids.CLOSED - lids.OPEN)], "panel_top", ao=(1536, 1024), note="11-inch monochrome LCD, 1120 by 780 dots."),
        P("screen", "Picture", shell["screen"], [op.hinge(3, lids.HINGE, (1, 0, 0), lids.CLOSED - lids.OPEN)], "panel_top", note="The desktop of NEWS-OS."),
        P("connector_display", "Display cable", units.display_cable(m, uv, rects), [UP(5, 60, (0, 0.2)), up(5, (-165, 60, 30), (0.15, 0.45))], note="Passes through a ferrite clamp to the middle of the main board."),
        P("floppy", "Floppy drive", units.floppy(m, uv, rects, base["floppy"]), [UP(5, 80, (0.3, 0.6)), up(5, (215, -40, 0), (0.55, 1))], ao=(1024, 512), note="3.5-inch, under the palm rest."),
        P("hdd", "Hard disk", units.hard_disk(m, uv, rects), [UP(6, 90, (0.15, 0.55)), up(6, (235, 40, 0), (0.45, 1))], ao=(1024, 512), note="Seagate ST1480N, 426 MB, SCSI."),
        P("psu", "Power supply", sheets["psu"], out, ao=(1024, 512), note="Sony APS-09, 100 to 240 V."),
        P("fan", "Fan", sheets["fan"], [*out, up(7, (-40, 0, 0), (0.6, 1))], ao=(512, 512), note="Blows out through the grille at the left rear corner."),
        P("connector_power", "Main board power lead", units.power_leads(m, uv, rects), [UP(7, 4.5, (0, 0.06)), up(7, (0, -3.4, 0), (0.05, 0.14)), *out], note="Feeds the main board from the power supply."),
        P("connector_disk", "Disk power lead", units.disk_leads(m, uv, rects), [up(6, (-9, 0, 24), (0, 0.15)), *out], note="Feeds the hard disk from the power supply."),
        P("frame", "Metal frame", sheets["frame"], [UP(8, 215, (0, 0.7)), up(8, (110, 260, 0), (0.6, 1))], ao=(1024, 1024), note="Carries the drives and the supply above the main board."),
        P("card_serial", "Serial card RSL-01", serial_card(m, uv, rects, flat, base["card"]), [up(9, (0, 150, 0))], ao=(512, 512), note="One more RS-232C port, in the expansion slot."),
        P("mainboard", "Main board MPU-16", board, [*pull],
          ao=(1536, 1152), note="R3000A processor at 20 MHz with memory, SCSI, Ethernet, sound and video on one board."),
    ]  # fmt: skip
    for i, y in enumerate(lay.SIMMY[-lay.FITTED :]):
        parts.append(
            P(
                f"ram_{i + 1}",
                f"Memory module {i + 1}",
                module(m, uv, rects, br, y),
                [UP(11, 34 + i * 15, (0.12 * (3 - i), 0.64 + 0.12 * (3 - i)))],
                "mainboard",
                note="HB56A49A-8, 4 MB. Four fill one bank.",
            )
        )
    parts += [
        P(
            "ic_boot",
            "Boot PROM",
            socketed(m, uv, rects, lay.EPROM, "eprom", "brown"),
            [UP(11, 40)],
            "mainboard",
            note="Am27C010, monitor version 2.0B.",
        ),
        P(
            "ic_clock",
            "Clock chip",
            socketed(m, uv, rects, lay.TIMER, "timer", "chip"),
            [UP(11, 28, (0.2, 1))],
            "mainboard",
            note="MK48T02, clock and settings on a built-in battery.",
        ),
    ]
    leads = ["#e4e2da", "#3b5fae", "#e4e2da"] * 6
    cx, cy, cz = lay.CLAMP
    ends = {
        "a": op.end("panel_top", (-120, 60, 74), (0, 0, -1), (1.3, 0, 0)),
        "b": op.end("connector_display", (cx - 10, cy, cz + 11), (-1, 0, 0), (0, 1.2, 0)),
    }
    return {
        "parts": parts,
        "steps": STEPS,
        "replaces": ["system", "lid", "keyboard", "mouse", "cables", "screen"],
        "cables": [{"wires": leads, "r": 0.95, **ends}],
        "at": (0, 0, 0),
    }
