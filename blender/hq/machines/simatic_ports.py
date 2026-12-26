"""Port side of the SIMATIC IPC427C with PROFIBUS/CAN. Places from drawing 15-1, forms from the close-ups on pages 20, 22, 38, 39 and 79."""

import math

import bits
import geo
import ports

from machines import simatic_case as case
from machines import simatic_live as live

try:
    import bpy
except ImportError:
    bpy = None

DVI = (97.6, 30.1)
COM = (200.5, 10.2)
BUS = (232.5, 29.7)
USB = [(131.75, 37.5), (131.75, 29.0), (153.25, 37.5), (153.25, 29.0)]
LAN = (168.6, 189.35)


def rj_mouth(x, z, g=0.0):
    """Opening of a jack with its latch step on top."""
    p = [(-6.4, -4.7), (6.4, -4.7), (6.4, 2.5), (4.0, 2.5), (4.0, 3.9), (2.4, 3.9), (2.4, 5.0), (-2.4, 5.0), (-2.4, 3.9), (-4.0, 3.9), (-4.0, 2.5), (-6.4, 2.5)]
    return [(x + a, z + b) for a, b in p]


def openings():
    """Holes in the front sheet, as (x, z)."""
    out = [case.slot(18.85, 8, 9, 17, 0.5)]
    out.append([(42.4, 11.9), (64.4, 11.9), (64.4, 19.4), (59.1, 19.4), (59.1, 27.5), (47.7, 27.5), (47.7, 19.4), (42.4, 19.4)])
    out.append([(DVI[0] + a, DVI[1] + b) for a, b in geo.rrect(25.4, 8.8, 2.2, 2)])
    out += [case.slot(x - 6.5, z - 3.25, 13, 6.5, 0.4) for x, z in USB]
    out += [case.slot(x, 25.3, 17.65, 11.4, 0.3) for x in LAN]
    for x, z in (COM, BUS):
        out.append([(x + a, z + b) for a, b in ports.dshape(18.6, 10, 2)][::-1])
    out.append(case.ring(177, 14.5, 1.8))
    out.append(case.slot(218.5, 3, 2.9, 18, 0.4))
    out.append(case.slot(223.2, 3.1, 27, 17.9, 0.5))
    return out


def face(parts, x, z):
    """Turn parts made with ports.py, which look to +Y, round to the visitor."""
    for p in parts:
        geo.move(p, (x, 0, z), (0, 0, 180))
    return parts


def switch(m, arts):
    x0, x1 = 20.0, 27.3
    side = [(1.2, 9.4), (1.1, 16.8), (1.5, 24.2), (9, 24.2), (9, 9.4)]
    p = [geo.prism("rocker", side, "x", x0, x1, m["black"], 0.35, 2)]
    u0, v0, u1, v1 = arts["switch"][0]
    vm = v0 + (v1 - v0) * 0.5
    for (ya, za), (yb, zb), a, b in ((side[0], side[1], v0, vm), (side[1], side[2], vm, v1)):
        n = (-(zb - za), yb - ya)
        k = 0.05 / math.hypot(*n)
        q = 0.45
        ca, cb = (za + (q if a == v0 else 0)), (zb - (0 if a == v0 else q))
        ya, yb = ya + (yb - ya) * (ca - za) / (zb - za), ya + (yb - ya) * (cb - za) / (zb - za)
        ob = geo.face("rocker_print", [(x0 + q, ya + n[0] * k, ca), (x1 - q, ya + n[0] * k, ca), (x1 - q, yb + n[0] * k, cb), (x0 + q, yb + n[0] * k, cb)],
                      (0, -1, 0), m["print"])  # fmt: skip
        lay = ob.data.uv_layers.new(name="art").data
        for lp in ob.data.loops:
            c = ob.data.vertices[lp.vertex_index].co
            u, v = (c.x - x0) / (x1 - x0), (c.z - 9.4) / 14.8
            lay[lp.index].uv = (u0 + (u1 - u0) * u, v0 + (v1 - v0) * v)
        p.append(ob)
    frame = case.sheet("switch_frame", [(15.6, 7), (28.8, 7), (28.8, 26.5), (15.6, 26.5)], [case.slot(19.5, 9, 8.3, 15.7, 0.2)], 16, m["dark"],
                       lambda u, s, d: (u, 3.2 + d, s), (), 0.1)  # fmt: skip
    return [*p, frame, geo.box("switch_back", (13, 0.6, 19), (22.2, 19, 7.2), m["void"], 0), geo.box("rocker_pit", (12, 1, 16), (22.2, 9.5, 8.7), m["void"], 0)]


def power(m):
    """Green two-pole header with its screw flanges."""
    g = m["green"]
    body = [(43.6, 12.2), (64.0, 12.2), (64.0, 18.9), (58.7, 18.9), (58.7, 20.2), (48.3, 20.2), (48.3, 18.9), (43.6, 18.9)]
    mouth = [(48.5, 13.0), (58.5, 13.0), (58.5, 18.6), (48.5, 18.6)]
    b = 1.9
    low = [(48.5, 15.4)] + [(51.2 + b * math.cos(a), 15.6 + b * math.sin(a)) for a in (math.pi * k / 4 for k in range(4, 9))]
    low += [(55.9 + b * math.cos(a), 15.6 + b * math.sin(a)) for a in (math.pi * k / 4 for k in range(4, 9))] + [(58.5, 15.4)]
    mouth = [*low, (58.5, 18.6), (48.5, 18.6)]
    brass = (45.95, 61.4)
    holes = [mouth, *(case.ring(x, 15.6, 1.75, 16) for x in brass)]
    p = [case.sheet("header", body, holes, 9, g, lambda u, s, d: (u, -0.1 + d, s), (), 0.2)]
    p.append(geo.face("header_floor", [(48, 8.4, 13), (59, 8.4, 13), (59, 8.4, 19), (48, 8.4, 19)], (0, -1, 0), m["greendark"]))
    p.append(geo.box("header_key", (5.0, 5, 0.7), (53.5, 2.6, 19.2), g, 0.15, 1))
    for x in (51.2, 55.9):
        f = case.on_front(x, 15.6, 8)
        p.append(case.turned("cup", [(case.ring(0, 0, 1.5), 0), (case.ring(0, 0, 1.5), 3), (case.ring(0, 0, 1.05), 3), (case.ring(0, 0, 1.05), 0)], m["greendark"], f, False, False))
        p.append(case.turned("pole", [(case.ring(0, 0, 0.55, 8), 0), (case.ring(0, 0, 0.55, 8), 6.6), (case.ring(0, 0, 0.25, 8), 7.2)], m["steel"], f))
    for x in brass:
        f = case.on_front(x, 15.6, 0)
        knurl = [(q * math.cos(math.pi * i / 16), q * math.sin(math.pi * i / 16)) for i in range(32) for q in [1.75 - 0.14 * (i % 2)]]
        c = [(knurl, -3), (knurl, 0.05), (case.ring(0, 0, 1.45, 32), 0.15), (case.ring(0, 0, 0.98, 32), 0.1), (case.ring(0, 0, 0.9, 32), -4)]
        p.append(case.turned("insert", c, m["brass"], f, False, False))
        p.append(case.turned("insert_in", [(case.ring(0, 0, 1.6, 8), -4)] * 2, m["void"], f))
    return p


def dvi(m, arts):
    def r(w, h, q):
        return geo.rrect(w, h, q, 3)

    f = case.on_front(*DVI)
    s = [(r(27.6, 10.2, 2.8), 0), (r(27.6, 10.2, 2.8), 0.5), (r(26.6, 9.2, 2.4), 1.0), (r(25.9, 8.9, 2.2), 1.3), (r(25.5, 8.7, 2.1), 5.4),
         (r(25.1, 8.3, 1.9), 5.6), (r(24.5, 7.8, 1.7), 5.5), (r(24.4, 7.7, 1.7), 3.6)]  # fmt: skip
    p = [case.turned("dvi_shell", s, m["nickel"], f, False, False)]
    pad = [(r(24.3, 7.6, 1.6), 3.5), (r(24.3, 7.6, 1.6), 4.7)]
    p.append(case.turned("dvi_block", pad, m["peach"], f, False, True))
    p.append(geo.decal("dvi_face", 24.1, 7.45, (DVI[0], -4.76, DVI[1]), (1, 0, 0), (0, 0, 1), m["print"], arts["dvi"][0]))
    p += face([q for sx in (-1, 1) for q in post(m, sx * 16.2)], *DVI)
    return p


def post(m, x):
    def hexa(r):  # corners and the middles of the flats, as many points as the round bore has
        c = ports.circle(r, 6)
        return [q for (ax, az), (bx, bz) in zip(c, c[1:] + c[:1], strict=True) for q in ((ax, az), ((ax + bx) / 2, (az + bz) / 2))]

    b = ports.circle(1.4, 12)
    st = [(hexa(2.7), -0.5), (hexa(2.7), 7.1), (hexa(2.4), 7.5), (b, 7.5)]
    return [ports.turned("jack", [*st, (b, 3.8)], m["steel"], x, 0, False, False), ports.turned("jack_in", [(b, 4.0)] * 2, m["void"], x, 0, False, True)]


def serial(m, arts):
    p = []
    for (x, z), male in ((COM, True), (BUS, False)):
        q = []
        for ob in ports.dsub(m, arts, 9, 0, 0, 0, "switch", male, False):  # the shell and the printed face are made anew below
            if ob.name.startswith("dshell" if male else ("dshell", "dface")):
                bpy.data.objects.remove(ob)
            else:
                q.append(ob)
        if not male:  # real holes: a printed face shines in the light and loses them
            holes = [case.ring((i - (n - 1) / 2) * 2.77, h, 0.72, 8) for n, h in ((5, 1.42), (4, -1.42)) for i in range(n)]
            q.append(case.sheet("dface", ports.dshape(16.95, 8.35), holes, 2.4, m["insert"], lambda u, s, d: (u, 5.1 - d, s), (), 0))
            q.append(geo.face("dface_in", [(-8, 2.65, -3.8), (8, 2.65, -3.8), (8, 2.65, 3.8), (-8, 2.65, 3.8)], (0, 1, 0), m["void"]))
        st = [(20.6, 11.8, 3.6, 0), (20.6, 11.8, 3.6, 0.5), (20.0, 11.2, 3.3, 0.9), (18.4, 9.6, 2.7, 1.1), (18.1, 9.3, 2.6, 1.6), (18.1, 9.3, 2.6, 5.6),
              (17.8, 9.0, 2.4, 5.8), (16.9, 8.3, 2.1, 5.7), (16.9, 8.3, 2.1, -0.5)]  # fmt: skip
        q.append(ports.turned("dshell", [(ports.dshape(w, h, r, 4), y) for w, h, r, y in st], m["steel"]))
        q += [k for s in (-1, 1) for k in post(m, s * 12.5)]
        p += face(q, x, z)
    return p


def usb(m):
    p = []
    for x, z in USB:
        f = case.on_front(x, z)
        o, i = geo.rrect(12.9, 6.4, 0.6, 1), geo.rrect(12.3, 5.3, 0.4, 1)
        p.append(case.turned("usb_shell", [(o, -13), (o, 0.1), (geo.rrect(12.5, 5.8, 0.5, 1), 0.25), (i, 0.0), (i, -11)], m["steel"], f, True, False))
        p.append(case.turned("usb_pit", [(i, -9)] * 2, m["void"], f))
        p.append(geo.box("usb_tongue", (11.0, 8.4, 2.0), (x, 5.2, z + 0.35), m["black"], 0.2, 1))
        p += [geo.box("usb_pin", (1.1, 7.2, 0.25), (x + k, 5.6, z + 0.12), m["gold"], 0) for k in (-3.5, -1, 1, 3.5)]
        for k in (-3.2, 3.2):  # spring fingers above and below
            for s in (-1, 1):
                p.append(geo.box("usb_spring", (2.0, 5, 0.3), (x + k, 4.0, z + s * 2.35 - 0.15), m["steel"], 0))
    return p


def lan(m):
    p = []
    for x0 in LAN:
        x, z = x0 + 8.82, 30.7
        shell = geo.rrect(17.4, 11.2, 0.4, 1, x, z + 0.3)
        mouth = rj_mouth(x, z)
        windows = [case.slot(x + s * 7.35 - 0.95, z + 2.2, 1.9, 2.9, 0.15) for s in (-1, 1)]
        p.append(case.sheet("jack_front", shell, [mouth, *windows], 0.5, m["langrey"], lambda u, s, d: (u, 0.15 + d, s), (), 0.12))
        p.append(geo.loft("jack_mouth", [geo.xz(mouth, y) for y in (0.6, 11)], m["dark"], False, True))
        p.append(case.turned("jack_can", [(geo.rrect(17.3, 11.1, 0.4, 1), 0), (geo.rrect(17.3, 11.1, 0.4, 1), -16)], m["cangrey"], case.on_front(x, z + 0.3, 0.6), False, True))
        for s in (-1, 1):
            lens = geo.box("jack_led", (1.8, 1, 2.8), (x + s * 7.35, 0.9, z + 2.25), m["pipe"], 0.1, 1)
            p += live.tag(f"lamp_lan_{'speed' if s < 0 else 'active'}_{LAN.index(x0)}", lens)
            p.append(geo.box("jack_tab", (1.5, 5, 0.3), (x + s * 5.2, 3.0, z + 2.1), m["nickel"], 0))
        for i in range(8):
            p.append(geo.hull("jack_pin", [(x + (i - 3.5) * 1.02 + a, y, zz) for a, y, zz in ((-0.2, 1.4, z - 4.5), (0.2, 1.4, z - 4.5), (0.2, 9, z - 1.8), (-0.2, 9, z - 1.8))],
                              [(x + (i - 3.5) * 1.02 + a, y, zz + 0.25) for a, y, zz in ((-0.2, 1.4, z - 4.5), (0.2, 1.4, z - 4.5), (0.2, 9, z - 1.8), (-0.2, 9, z - 1.8))], m["pindull"]))  # fmt: skip
    return p


def battery(m, arts):
    """Cover plate of the battery compartment: hooks in at the left, one screw at the right; the cell sits behind it."""
    out = [(221.6, 1.6), (250.4, 1.6), (251.7, 2.9), (251.7, 7.4), (252.4, 8.1), (257, 8.1), (258.2, 9.3), (258.2, 14.8), (257, 16), (252.4, 16),
           (251.7, 16.7), (251.7, 21.5), (250.6, 22.6), (222.6, 22.6), (221.6, 21.6)]  # fmt: skip
    holes = [case.slot(x, z, 4, 5, 0.3) for x in (223.7, 229.7, 235.7, 241.7) for z in (3.54, 15.53)]
    holes += [case.ring(x, 12, 1.1) for x in (226.2, 237.3)]
    p = [case.sheet("batt_cover", out, holes, 1.0, m["bluezinc"], lambda u, s, d: (u, -1.05 + d, s), (), 0.2)]
    p.append(geo.prism("batt_hook", [(221.9, -1.0), (221.9, 0), (220.6, 0.4), (220.2, 3.5), (219.3, 3.5), (219.7, 0), (220.8, -0.9)], "z", 3.4, 20.6, m["bluezinc"]))
    for x in (226.2, 237.3):
        c = [(case.ring(0, 0, 1.75), 0), (case.ring(0, 0, 1.7), 0.35), (case.ring(0, 0, 1.15), 0.35), (case.ring(0, 0, 1.1), -1)]
        p.append(case.turned("batt_nut", c, m["steel"], case.on_front(x, 12, -1.05), False, False))
    p.append(geo.decal("d_batt", 6.8, 1.75, (231.8, -1.12, 12), (1, 0, 0), (0, 0, 1), m["decal"], arts["batt"][0]))
    p += case.torx(m, case.on_front(254.3, 12.0, -1.05), 2.3, 1.5, "chromate")
    p.append(geo.box("batt_holder", (25.6, 17, 0.9), (236.5, 9.5, 3.4), m["bluezinc"], 0.2, 1))
    p.append(geo.box("batt_pad", (18.9, 0.5, 16.4), (232.0, 2.95, 4.5), m["void"], 0))
    p.append(geo.box("batt_clip", (18.4, 1, 2.6), (232.6, 2.2, 15.2), m["bluezinc"], 0.2, 1))
    p.append(geo.cylinder("batt_cell", 7.1, 2.0, 22, "x", m["teal"], (0, 0), 20, 0.5))
    geo.move(p[-1], (222.6 + 1, 10.2, 12))
    u0, v0, u1, v1 = arts["cell"][0]
    k = bits.Kit(arts["swatch"], arts)
    k.box(4.6, 13.4, 15, "teal", 243.5, 10.4, 5.2, floor=True)  # the wrap is square at the lead end
    ring = [(10.2 + 7.14 * math.cos(a), 12 + 7.14 * math.sin(a)) for a in (math.radians(30 + 13.5 * i) for i in range(11))]
    for i, ((ya, za), (yb, zb)) in enumerate(zip(ring, ring[1:], strict=False)):  # warning text round the cell
        a, b = u0 + (u1 - u0) * i / 10, u0 + (u1 - u0) * (i + 1) / 10
        k.quad([(224.4, ya, za), (224.4, yb, zb), (241, yb, zb), (241, ya, za)], (a, v0, b, v1))
    for col, y, z in (("wire_red", 9.0, 14.5), ("black", 11.4, 12.5)):
        k.wire([(245.2, y, z), (247.6, y, z + 0.3), (249.1, y + 3, z - 0.5), (248.6, y + 7.6, z - 2), (246, 20.6 + (y - 10) * 0.5, 9.5), (242.6, 20.6 + (y - 10) * 0.7, 9.5)], 0.8, col, 6)
    k.box(8, 4.4, 6, "label", 239, 20.6, 6.5, floor=True)
    k.box(2, 5.0, 4, "nylon", 236, 20.6, 7.5, floor=True)
    p.append(k.make("batt_lead", m["print"]))
    return p


def pe(m):
    f = case.on_front(85.0, 14.5)
    p = case.torx(m, f, 3.9, 3.2, "chromate")
    hole = case.ring(0, 0, 2.2)
    p.append(case.turned("bore", [(hole, -1.53)] * 2, m["void"], case.on_front(177, 14.5)))
    return p


def lamps(m):
    """Four unlit light pipes, flat ended and slightly proud; the end is what lights."""
    p = []
    for name, (x, y) in zip(live.STATUS, case.LEDS, strict=True):
        at, wide = case.on_top(x, y, case.H), case.ring(0, 0, 1.55, 20)
        p.append(case.turned("lamp", [(wide, -4), (wide, 0.45)], m["lamp"], at, False, False))
        p += live.tag(name, case.turned("lamp", [(wide, 0.45), (case.ring(0, 0, 1.4, 20), 0.6)], m["lamp"], at, False, True))
    return p


def build(m, arts):
    return switch(m, arts) + power(m) + dvi(m, arts) + usb(m) + lan(m) + serial(m, arts) + pe(m) + lamps(m)
