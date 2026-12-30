"""Sun SPARCstation 5 desk set."""

import geo
import ports as pt
import sun
from commodore import swatch
from machines import paint, place
from machines.ss5 import live as ss5_live
from machines.ultra20 import live as ultra20_live
from machines.ss5.inside import open_art, open_kit

__all__ = ["art", "build", "open_art", "open_kit"]


def art(a):
    return sun.artwork(a, "5")


def cords(m):
    """Every cord ends in a seated plug. Rear face of the unit y = 333.9, of the monitor y = 441 at
    its tilt; the mains cord leaves over the back edge of the desk."""
    put = geo.move
    out = [
        # keyboard: mini-DIN at the board's back edge and at the unit's keyboard port
        *pt.minidin_plug(m, -300, 14, -135.5), *pt.minidin_plug(m, -192.6, 18.8, 332.6),
        geo.tube("kcable", [(-300, -104, 14), (-301, -92, 10), (-316, -66, 3.2), (-332, 20, 3.2), (-330, 160, 3.2),
                            (-306, 330, 3.2), (-246, 404, 3.2), (-200, 396, 12), (-192.6, 374, 18.6), (-192.6, 364, 18.8)],
                 2.9, m["cable"], 8, 5),
        # mouse: relief at the mouse, mini-DIN in the board's other end
        *pt.minidin_plug(m, 164, 14, -135.5),
        put(pt.grip("mrelief", pt.relief(6.4, 0, 13, 3, 5), m["cable"]), (335, -171.5, 12.5), (0, 0, -6)),
        geo.tube("mcable", [(336.4, -159, 12.5), (338, -148, 9), (346, -118, 4), (330, -84, 2.4), (276, -70, 2.4),
                            (214, -82, 2.4), (176, -84, 8), (164, -95, 13.6), (164, -104, 14)], 2.1, m["cable"], 8, 5),
    ]  # fmt: skip
    # picture: 13W3 at both ends
    out += pt.dsub_plug(m, -203.2, 39, 331.5, 68, 16, 42, "putty", 47.04, 9)
    out += [
        put(o, rot=(-3, 0, 0), about=(-94, 441, 276.5))
        for o in pt.dsub_plug(m, -94, 276.5, 441, 68, 16, 42, "putty", 47.04, 9)
    ]
    out.append(
        geo.tube(
            "vcable",
            [
                (-94, 497, 273.4),
                (-94, 512, 272),
                (-98, 540, 246),
                (-120, 548, 170),
                (-160, 512, 90),
                (-194, 446, 50),
                (-203.2, 402, 39.6),
                (-203.2, 387, 39),
            ],
            4.4,
            m["putty"],
            10,
            5,
        )
    )
    # mains: the monitor is fed from the unit's outlet
    out.append(pt.iec_plug(m, 97.1, 50.2, 333.9, True))
    out.append(put(pt.iec_plug(m, -12, 273.5, 441), rot=(-3, 0, 0), about=(-12, 441, 273.5)))
    out.append(geo.tube("pcable", [(97.1, 390, 50.2), (97, 408, 51), (84, 470, 84), (42, 532, 160), (2, 548, 236),
                                   (-12, 524, 266), (-12, 497, 270.6)], 3.8, m["black"], 8, 5))  # fmt: skip
    out.append(pt.iec_plug(m, 95.2, 24.9, 333.9))
    out.append(geo.tube("pcable", [(95.2, 390, 24.9), (95.4, 408, 22), (104, 440, 7), (130, 470, 3.8), (176, 500, 3.8),
                                   (200, 560, 3.8)], 3.8, m["black"], 8, 5))  # fmt: skip
    return out


def build(a, arts):
    m = sun.materials(a)
    unit = place(sun.sparcstation(m, arts), (-60, 130, 0))
    mon, glass = sun.monitor(m, arts)
    place([*mon, glass], (-60, -58, sun.H))
    keys = place(sun.type5(m, arts), (-70, -225, 0), 1.0)
    mouse = place(sun.mouse(m, arts), (330, -222, 2.4), -6)
    pad = place(sun.pad(m), (335, -220, 0), -2)
    cables = cords(m)

    def far():
        mat = m["cream"]
        out = [
            geo.box("f", (418, 411, 15), (-60, 130, 63), mat, 1.5, 1),
            geo.prism("f", [(-268, 2), (148, 2), (148, 63), (-268, 63)], "y", -74, 333, mat),
            geo.move(geo.prism("f", [(-245, -91), (255, -91), (255, 91), (-255, 91)], "z",
                               2, 34, mat), (-70, -225, 0), (0, 0, 1)),
            geo.box("f", (232, 200, 2.4), (335, -220, 0), mat, 0),
            geo.move(geo.loft("f", [geo.xy(sun.mouse_outline(66, 102, 6), 3),
                                    geo.xy(sun.mouse_outline(66, 102, 6), 16),
                                    geo.xy(sun.mouse_outline(54, 90, 6), 26)], mat),
                     (330, -222, 2), (0, 0, -6)),
        ]  # fmt: skip
        kbd = out[2]
        for v in kbd.data.vertices:  # slope the keyboard slab
            if v.co.z > 10:
                v.co.z = 20 + (v.co.y + 225 + 91) * 0.112
        loops, lp = sun.frame_loops(2, 1, 414, 326, 9.5)
        loops = loops + [lp(475, 425, 11, 73), lp(460, 412, 11, 165), lp(278, 253, 30, 330, -6),
                             lp(210, 194, 30, 495, -10)]  # fmt: skip
        mon = [geo.loft("f", loops, mat, True, True)]
        mon.append(geo.box("f", (236, 110, 24), (0, 64, -231), mat, 0))
        for o in mon:
            geo.move(o, (0, 0, sun.MZ + sun.MH / 2), (sun.TILT, 0, 0), (0, 150, -sun.MH / 2))
        mon.append(geo.box("f", (262, 282, 24), (0, 158, 0), mat, 0))
        mon.append(geo.box("f", (230, 220, 34), (0, 170, 24), mat, 0))
        return out + place(mon, (-60, -58, sun.H))

    for g in (unit, mon, keys, mouse, pad, cables):
        swatch(g, arts["swatch"], m["print"])
    groups = {"system": unit, "monitor": mon, "keyboard": keys, "mouse": mouse + pad, "cables": cables}
    hinge = tuple(a + b for a, b in zip(ss5_live.FLAP, (-60, 130, 0), strict=True))
    return {
        "groups": groups,
        "controls": ultra20_live.gather(groups, ss5_live.LAMPS | ss5_live.PARTS, {"flap_fd0": hinge}),
        "glass": glass, "ground": paint(m["cream"]), "far": far, "noao": ("cables",), "ao_size": {"mouse": (512, 512), "keyboard": (2048, 1024)},
        "planar": {"keyboard": ("key", "keymod")},
    }  # fmt: skip
