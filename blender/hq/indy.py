"""SGI Indy desk set. Desk frame: origin at the desk-top centre, front -Y, millimetres."""

import geo
import sgi
import sgi_art
import sgi_input
from machines import place

UNIT, MON = (-60, 95, 0), (-60, -98, sgi.H)
KEYS, MOUSE = (-70, -225, 0), (262, -215, 0)


def indy_art(a):
    return sgi_art.artwork(a)


def cam_top():
    """Where the camera stands on the tilted monitor."""
    t = geo.math.radians(sgi.TILT)
    y, z = 52 - 190, sgi.MH
    return (190 + y * geo.math.cos(t) - z * geo.math.sin(t), sgi.MZ + y * geo.math.sin(t) + z * geo.math.cos(t))


def indy(a, arts):
    m = sgi.materials(a)
    unit = place(sgi.system(m, arts), UNIT)
    mon, glass = sgi.monitor(m, arts)
    place([*mon, glass], MON)
    cam = sgi_input.indycam(m, arts)
    cy, cz = cam_top()
    for o in cam:
        geo.move(o, (MON[0], MON[1] + cy, MON[2] + cz), (sgi.TILT, 0, 0))
    keys = place(sgi_input.keyboard(m, arts), KEYS, 1.0)
    mouse = place(sgi_input.mouse(m, arts), MOUSE, -5)
    port = (-66, 276)  # keyboard below mouse on the rear panel
    cables = [
        geo.tube("kcable", [(-140, -122, 24), (-150, -108, 20), (-200, -92, 6), (-290, -60, 3), (-312, 60, 3),
                            (-306, 220, 3), (-240, 330, 3), (-140, 352, 3), (-78, 330, 8), (-66, 300, 19), (*port, 19.5)],
                 2.5, m["cable"], 6),
        geo.tube("mcable", [(267, -150, 11), (270, -132, 8), (282, -70, 2.6), (256, 40, 2.4), (262, 180, 2.4),
                            (190, 330, 2.4), (60, 372, 2.4), (-40, 350, 10), (-66, 304, 31), (*port, 32)],
                 1.9, m["cable"], 6),
        geo.tube("vcable", [(-50, 322, 148), (-49, 352, 144), (-30, 380, 100), (10, 384, 50), (56, 356, 34),
                            (77, 318, 35.5), (78, 276, 35.5)], 4.0, m["cable"], 8),
        geo.box("vplug", (40, 26, 13), (78, 292, 29), m["cable"], 2.5, 2),
        geo.box("vplug", (40, 24, 13), (-50, 338, 141.5), m["cable"], 2.5, 2),
        geo.cylinder("kplug", 5, 276, 296, "y", m["cable"], (port[0], 19.5), 12, 1),
        geo.cylinder("mplug", 5, 276, 296, "y", m["cable"], (port[0], 32), 12, 1),
    ]  # fmt: skip

    def far():
        """Silhouette boxes; the bake paints the rest on them."""
        mat = m["gran"]
        x, y, _ = UNIT
        sx, sy = x + MON[0] - x, MON[1]
        f, b = y - 178, y + 178
        out = [
            geo.hull("f", [(x + a, c, 2) for a, c in ((-197, f), (203, f - 6), (199, b), (-197, b))],
                     [(x + a, c, sgi.seam(a, c - y)) for a, c in ((-197, f), (203, f - 6), (199, b), (-197, b))], mat),
            geo.hull("f", [(x + a, c, sgi.seam(a, c - y)) for a, c in ((-203, f), (196.5, f), (196.5, b + 5), (-203, b + 5))],
                     [(x + a, c, 76) for a, c in ((-203, f), (196.5, f), (196.5, b + 5), (-203, b + 5))], mat, 1.2, 1),
        ]  # fmt: skip
        foot = geo.hull("f", [(-150, 18, 0), (150, 18, 0), (146, 318, 0), (-146, 318, 0)],
                        [(-148, 20, 17), (148, 20, 17), (136, 316, 34), (-136, 316, 34)], mat)  # fmt: skip
        neck = [(66 * geo.math.cos(q * 0.5236), 66 * geo.math.sin(q * 0.5236) + 175) for q in range(12)]
        neck = geo.loft("f", [geo.xy(neck, 24), geo.xy(neck, 74)], mat, False, False)
        lo = -sgi.MH / 2
        w, h = sgi.MW, sgi.MH
        rr = geo.rrect

        def lp(a, c, r, d, cz=0.0):
            return geo.xz(rr(a, c, r, 1, 0, cz), d)

        z0, z1 = lo + 2, lo + 204
        head = geo.loft("f", [lp(w - 8, h - 8, 5, -1), lp(w, h, 8, 4), lp(w, h, 8, 121), lp(384, 326, 8, 123),
                              lp(248, z1 - z0, 6, 449, (z0 + z1) / 2)], mat)  # fmt: skip
        # the picture area is its own mesh: open the front cap over it
        geo.cut(head, [geo.box("s", (sgi.OW - 6, 60, sgi.OH - 6), (0, 0, sgi.OZ - (sgi.OH - 6) / 2), None, 0)], mat)
        strip = geo.box("f", (314, 50, 16), (0, 28, lo - 16), mat, 0)
        for o in (head, strip):
            geo.move(o, (0, 0, sgi.MZ + h / 2), (sgi.TILT, 0, 0), (0, 190, lo))
        out += place([foot, neck, head, strip], (sx, sy, sgi.H))
        cy, cz = cam_top()
        ring = [(29 * geo.math.cos(q * 0.6283), 40 + 25 * geo.math.sin(q * 0.6283)) for q in range(10)]
        cam_f = [geo.prism("f", ring, "x", -74, 74, mat), geo.box("f", (165, 62, 7), (0, -4, 0), mat, 0)]
        cam_f += [geo.box("f", (6.4, 40, 56), (s * 79, 4, 1), mat, 0) for s in (-1, 1)]
        for o in cam_f:
            geo.move(o, (MON[0], MON[1] + cy, MON[2] + cz), (sgi.TILT, 0, 0))
        kb_f = geo.prism(
            "f", [(-103, 2), (-103, 21), (-95, 24), (68, 47), (98, 47), (103, 41), (103, 2)], "x", -233, 233, mat
        )
        out += [*cam_f, *place([kb_f], KEYS, 1.0)]
        mo = [geo.xy(sgi_input.outline(63, 112)[::3], 1), geo.xy(sgi_input.outline(63, 112)[::3], 18),
              geo.xy(sgi_input.outline(52, 98)[::3], 28), geo.xy(sgi_input.outline(26, 60)[::3], 34)]  # fmt: skip
        return out + place([geo.loft("f", mo, mat)], MOUSE, -5)

    ground = m["blue"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value[:]
    return {
        "groups": {"system": unit, "monitor": mon + cam, "keyboard": keys, "mouse": mouse, "cables": cables},
        "glass": glass, "ground": ground, "far": far, "noao": ("cables",),
        "ao_size": {"system": (2048, 2048), "mouse": (512, 512), "keyboard": (2048, 1024)},
        "planar": {"keyboard": ("key", "keymod")},
    }  # fmt: skip
