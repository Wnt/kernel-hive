"""Desk layouts: which parts make a machine and where they stand.
Desk frame: origin at the desk-top centre, front -Y, millimetres.
"""

import geo
import hp
import hp_art
import sun


def place(parts, loc, rz=0.0):
    for p in parts:
        geo.move(p, loc, (0, 0, rz))
    return parts


def paint(mat):
    return mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value[:]


def ss5_art(a):
    return sun.artwork(a, "5")


def ss5(a, arts):
    m = sun.materials(a)
    unit = place(sun.sparcstation(m, arts), (-60, 130, 0))
    mon, glass = sun.monitor(m, arts)
    place([*mon, glass], (-60, -58, sun.H))
    keys = place(sun.type5(m, arts), (-70, -225, 0), 1.0)
    mouse = place(sun.mouse(m, arts), (330, -222, 2.4), -6)
    pad = place(sun.pad(m), (335, -220, 0), -2)
    kb_l, kb_r = (-318, -140, 14), (180, -138, 14)
    cables = [
        geo.tube("kcable", [kb_l, (-332, -112, 6), (-338, -30, 3.2), (-330, 120, 3.2),
                            (-300, 300, 3.2), (-236, 372, 6), (-192, 340, 17)], 2.9, m["cable"]),
        geo.tube("mcable", [(334, -172, 14), (338, -152, 8), (346, -118, 4), (330, -76, 3),
                            (276, -62, 3), (222, -84, 3), (192, -120, 6), kb_r], 2.1, m["cable"]),
    ]  # fmt: skip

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

    return {
        "groups": {"system": unit, "monitor": mon, "keyboard": keys, "mouse": mouse + pad,
                   "cables": cables},
        "glass": glass, "ground": paint(m["cream"]), "far": far, "noao": ("cables",), "ao_size": {"mouse": (512, 512), "keyboard": (2048, 1024)},
        "planar": {"keyboard": ("key", "keymod")},
    }  # fmt: skip


def b160l_art(a):
    return hp_art.artwork(a, "B160L")


def b160l(a, arts):
    m = hp.materials(a)
    at_unit, at_mon = (-40, 120, 0), (-52, -68, hp.H)
    at_keys, at_mouse = (-60, -232, 0), (292, -205, 0)
    unit = place(hp.unit(m, arts), at_unit)
    mon, glass = hp.monitor(m, arts)
    place([*mon, glass], at_mon)
    keys = place(hp.keyboard(m, arts), at_keys, 1.2)
    mouse = place(hp.mouse(m, arts), at_mouse, -8)
    cables = [
        geo.tube("kcable", [(120, -141, 14), (128, -128, 8), (206, -116, 3.2), (262, -40, 3.2), (268, 160, 3.2),
                            (240, 372, 3.2), (120, 420, 5), (30, 392, 24), (19.6, 350, 43)], 2.9, m["cable"]),
        geo.tube("mcable", [(301, -144, 11), (304, -128, 6), (318, -84, 2.4), (300, 0, 2.4), (292, 160, 2.4),
                            (262, 392, 2.4), (120, 440, 5), (30, 410, 40), (19.6, 350, 55)], 2.0, m["cable"]),
    ]  # fmt: skip

    def far():
        return [
            *place(hp.far_unit(m), at_unit),
            *place(hp.far_monitor(m), at_mon),
            *place(hp.far_keyboard(m), at_keys, 1.2),
            *place(hp.far_mouse(m), at_mouse, -8),
        ]

    return {
        "groups": {"system": unit, "monitor": mon, "keyboard": keys, "mouse": mouse, "cables": cables},
        "glass": glass,
        "ground": paint(m["case"]),
        "far": far,
        "noao": ("cables",),
        "ao_size": {"mouse": (512, 512), "keyboard": (2048, 1024)},
        "planar": {"keyboard": ("key",)},
    }
