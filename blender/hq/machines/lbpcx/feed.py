"""What holds or carries the paper in the Canon LBP-CX: print tray, manual feed tray, cassette, the printed sheet; the EP cartridge; cords."""

import math

import bits
import geo
import ports
from machines.lbpcx import layout as lay
from machines.gould5000.inside import bar


def on_tray(ob):
    """From a frame lying flat (y = 0 at the hinge, tray towards -Y) onto the tray's slope."""
    return geo.move(ob, (0, *lay.ROOT), (-lay.LEAN, 0, 0))


def print_tray(m, arts):
    """Dark tray that clips to the front, figure 100-18: wide at the root, four long ribs, ears at the hinge."""
    L = lay.TRAY
    pts = [
        (151, 4),
        (-75, 4),
        (-75, -52),
        (-64, -56),
        (-59, -L + 3),
        (-56, -L),
        (112, -L),
        (121, -L + 10),
        (141, -62),
        (151, -54),
    ]
    plate = geo.prism("tray", pts, "z", -2.6, 0, m["dark"], 0.8, 2)
    k = bits.Kit(arts["flat"])
    for x, lean in ((-42, -5), (0, -4), (46, -3), (92, -2)):
        k.at(x, 0, -0.1, lean * 0.35)
        k.box(2.6, L - 26, 1.9, "dark2", y=-L / 2 - 4, taper=0.6)
    for x, y in ((-26, -120), (68, -96)):
        k.at(x, y, -0.1).box(3.4, 52, 3.2, "dark2", taper=0.8)
    for x in (-73.6, 149.6):
        bar_pts = [(4, -2), (4, 12), (-14, 12), (-52, 1.5), (-52, -2)]
        k.at()
        bar(k, bar_pts, x - 1.3, x + 1.3, "dark")
    return [on_tray(plate), on_tray(k.make("tray_ribs", m["sheet"], 30))]


def sheet(m):
    """The printed sheet: US Letter, face up, its upper edge ahead (towards the visitor), so u runs to -X and v towards the front."""
    w, h = lay.LETTER

    def at(u, v):
        return (lay.MID - u * w, *lay.sheet_at(lay.TAIL + (v + 0.5) * h))

    return geo.wrap_decal("paper", at, m["paper"], (0, 0, 1, 1), 1, 14)


def front_bar(m, arts):
    """Dark front of the lower main body under the front panel, with its comb of short ribs."""
    x0, x1, y0, y1, z0, z1 = lay.BAR
    ob = geo.box("bar", (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), m["dark"], 0.8, 1)
    k = bits.Kit(arts["flat"])
    for i in range(15):
        k.at(155 + 4 * i, y0 - 0.5, z0 + 1.5).box(1.6, 1.2, z1 - z0 - 3, "dark2")
    return [ob, k.make("bar_comb", m["sheet"])]


def manual_tray(m, arts):
    x0, x1, y0, y1, z = lay.MANUAL
    pts = [(x0, y0), (x1, y0), (x1, y1 - 5), (x1 - 5, y1), (x0 + 5, y1), (x0, y1 - 5)]
    ob = geo.prism("manual", pts, "z", z - 3.2, z - 0.6, m["dark"], 0.8, 2)
    k = bits.Kit(arts["flat"])
    n = 19
    for i in range(n):
        k.at(lay.MID - 1, y0 + 14 + i * 6.1, z - 0.7).box(x1 - x0 - 10, 1.6, 0.9, "dark2", taper=0.3)
    for x in (x0 + 1.4, x1 - 1.4):
        k.at(x, y0 + 5, z - 7).box(2.8, 20, 10, "dark", floor=True)
    guide = geo.box(
        "guide", (x1 - x0 + 2, 9, 11), (lay.MID - 1, 171.5, z - 15), m["dark"], 1, 2
    )  # paper pickup guide, figure 1-4 no. 12
    return [ob, k.make("manual_ribs", m["sheet"], 30), guide]


def cassette(m, arts):
    """Cassette with a hundred sheets of Letter: hollow tray, lifting plate, springs at the rear, cross ribs in front."""
    x0, x1, y0, y1, z0, h = lay.CASS
    w, ln, cx = x1 - x0, y1 - y0, (x0 + x1) / 2

    def loop(z, g, r):
        return geo.xy(geo.rrect(w - 2 * g, ln - 2 * g, r, 3, cx, ln / 2), z)

    tub = geo.loft(
        "cass",
        [
            loop(2.6, 2.6, 2),
            loop(h - 1, 2.6, 2),
            loop(h, 3.4, 2),
            loop(h, 0.6, 4),
            loop(h - 0.8, 0, 4),
            loop(1, 0.4, 4),
            loop(0, 1.4, 4),
        ],
        m["dark"],
    )
    geo.cut(tub, [geo.box("c", (150, 12, 9), (cx, ln, h - 9), None, 0)])
    k = bits.Kit(arts["flat"])
    k.at(cx, 0, 2.6)
    for y in (16, 32, 46):
        k.box(w - 6, 1.8, h - 9 if y > 40 else 14, "dark2", y=y)
    for x in (-86, -30, 30, 86):
        k.box(1.8, 44, 12, "dark2", x=x, y=25)
    lw, ll = lay.LETTER
    y = ln - 6 - ll / 2
    k.at(lay.MID, y, 13).box(lw + 3, ll, 1.4, "zinc", floor=True)
    k.at(lay.MID, y, 15.4).box(lw, ll - 1, 10, "paper")
    for s in (-1, 1):
        k.at(lay.MID + s * (lw / 2 + 3), y + 40, 2.6).box(2, 180, 24, "dark2")
        k.at(lay.MID + s * (lw / 2 - 6), ln - 12, 24.6).box(16, 14, 0.9, "zinc", floor=True)  # corner separators
        for i in range(5):
            k.at(lay.MID + s * 62, ln - 40, 3 + 2 * i).tube([(13, 0), (13, 1)], "spring", "z", 14)
    r = arts["ltr"][0]
    k.at()
    x = x1 + 0.15
    k.quad([(x, 3, 5), (x, 37, 5), (x, 37, 29), (x, 3, 29)], r)
    out = [tub, k.make("cass_in", m["sheet"], 30)]
    return [geo.move(o, (0, y0, z0), (-lay.CLEAN, 0, 0)) for o in out]


def cartridge(m, arts):
    """EP cartridge, lying across: cleaner in front, drum in its shield, toner hopper behind, handle end at the right door."""
    k = bits.Kit(arts["flat"])
    a, b = lay.EPX
    bar(k, lay.EP[::-1], a, b, "cart")
    y, z, r = lay.DRUM
    k.at(0, y, z).tube([(r, a + 14), (r, b - 14)], "cartgrey", "x", 28)  # protective shield round the drum
    k.at(0, y, z).tube([(9, a - 5), (9, a), (7, a + 0.5)], "cartgrey", "x", 16)
    for i in range(24):  # ribs of the cleaner housing
        x = a + 16 + i * 8.6
        k.at(x, -47, 161.7, 0, 0, 29.7).box(2.4, 62, 1.6, "cartgrey", taper=0.3)
    k.at((a + b) / 2, 72, 190).box(b - a - 40, 40, 1.2, "cartgrey", taper=0.6)
    end = [(-58, 128), (-58, 160), (-20, 186), (90, 190), (100, 186), (100, 138), (84, 130), (30, 124)]
    bar(k.at(), end[::-1], b, b + 11, "cart")
    k.at(b + 11, 30, 156).box(1.4, 96, 34, "cartgrey", z=-17, floor=True)
    k.at(b + 12.4, 30, 156).box(1.0, 70, 9, "cart", z=-4, floor=True)  # grip
    k.at(b + 11, 88, 174).tube([(7, 0), (7, 3), (5.6, 3.6)], "cartgrey", "x", 16)
    return [k.make("cart", m["sheet"], 30)]


def power_cord(m):
    """Fixed cord from the left side, ending beside the machine in a 115 V plug."""
    y, z = lay.CORD
    x = -lay.PX
    s = [(22, 15, 1.2, -6), (22, 15, 1.2, 4), (15, 13, 3, 5.5)] + ports.relief(12, 5.8, 22, 4, 9)
    bush = geo.move(ports.grip("cord_bush", s, m["dark"]), (x, y, z), (0, 0, 90))
    pts = [(x - 20, y, z), (x - 27, y + 3, z - 6), (x - 32, y + 14, 48), (x - 31, y + 40, 12), (x - 30, y + 80, 5.4), (x - 29, 90, 5.4), (x - 27, 160, 5.4), (x - 14, 192, 5.6),
           (x + 14, 206, 7), (x + 26, 207, 9)]  # fmt: skip
    cord = geo.tube("cord", pts, 4.0, m["dark"], 10, 6)
    q = ports.relief(9, 0, 16, 3, 12) + [(22, 13, 3, 17), (26, 17, 4, 22), (27, 18, 4, 44), (25, 16, 3, 46)]
    plug = [ports.grip("cord_plug", q, m["dark"])]
    plug += [geo.box("cord_pin", (1.5, 16, 6.3), (s * 6.3, 53, -0.4), m["steel"], 0.3, 1) for s in (-1, 1)]
    plug.append(geo.cylinder("cord_pin", 2.4, 45, 64, "y", m["steel"], (0, -5.4), 12, 0.6))
    return [bush, cord, *(geo.move(o, (x + 24, 207, 9.2), (0, 0, -90)) for o in plug)]


def video_cable(m):
    """Cable of the video interface: 37-way plug in the socket on the left side, 25-way plug for the PERQ lying beside the machine."""
    y, z = lay.DSUB
    x = -lay.PX + 20
    size = {"screws": 63.5, "cord": 9.5, "thumb": 2.6, "out": 12}
    near = ports.dsub_plug(m, 0, 0, 1.4, 69, 15, 34, "dark", **size)
    out = [geo.move(o, (x, y, z), (0, 0, 90)) for o in near]
    a = x - 50
    pts = [
        (a, y, z),
        (a - 10, y + 5, z - 5),
        (a - 22, y + 30, 56),
        (a - 26, y + 62, 18),
        (a - 26, y + 96, 6.8),
        (a - 26, y + 140, 6.8),
        (a - 26, 206, 7.5),
    ]
    out.append(geo.tube("video", pts, 5.2, m["dark"], 10, 6))
    # the computer's end is 25-way, with pins: its shell goes over that of the joint in `perq/model.py`, whose face is at y = 0 here
    far = [o for o in ports.dsub_plug(m, 0, 0, 0, 53, 15, 34, "dark", **(size | {"screws": 47.04})) if not o.name.startswith("dnose")]
    far.append(geo.box("dplug", (53, 3.8, 14.6), (0, 3.9, -7.3), m["dark"], 0.8, 1))
    far.append(geo.box("dflange", (53.04, 1, 12.5), (0, 1.6, -6.25), m["steel"], 0.4, 1))
    pins = ports.dsub(m | {"gold": m["pins"]}, None, 25, 0, 0, -1.5, male=True, posts=False)
    far += [geo.move(o, (0, 0, 0), (0, 0, 180)) for o in pins]
    return out + [geo.move(o, (a - 26, 206 + 50, 7.8), (0, 0, 180)) for o in far]


def paper_out():
    """The JSON's `paper_out`: where the sheet leaves the lip of the front panel, in the page's axes (metres)."""
    s = min((abs(lay.sheet_at(q)[0] + 197.5), q) for q in [i / 4 for i in range(120)])[1]
    y, z = lay.sheet_at(s)
    t = math.radians(lay.LEAN)
    return {
        "pos": [round(lay.MID / 1000, 4), round(z / 1000, 4), round(-y / 1000, 4)],
        "width": lay.LETTER[0] / 1000,
        "dir": [0, round(math.sin(t), 4), round(math.cos(t), 4)],
    }
