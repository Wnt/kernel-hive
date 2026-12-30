"""Macintosh 128K desk set. Desk frame: origin at the desk-top centre, front -Y, millimetres."""

import apple
import apple_art
import geo
from machines.mac128k import rear as mr
from commodore import swatch
from machines import paint, place

CPU, KEYS, MOUSE = (0, -60, 0), (-10, -205, 0), (218, -190, 0)


def mac128k_art(a):
    return apple_art.artwork(a)


def mac128k(a, arts):
    m = apple.materials(a)
    parts, glass = apple.macintosh(m, arts)
    place([*parts, glass], CPU)
    keys = place(apple.keyboard(m, arts), KEYS)
    mouse = place(apple.mouse(m, arts), MOUSE, -6)
    kx, ky = KEYS[0] + apple.SOCKET, KEYS[1] + apple.KD / 2 - 1.2
    (jx, jz), jy = apple.JACK, CPU[1] + 39.5
    path = [(kx - 4, ky + 25, 9), (kx + 10, ky + 46, 9), (kx + 62, ky + 52, 9), (kx + 112, ky + 34, 9),
            (kx + 150, ky + 40, 9), (jx - 14, ky + 48, 10), (jx - 3, ky + 58, 15)]  # fmt: skip

    f = mr.BACK - 6.2
    px, py, pz = mr.MOUSE, CPU[1] + f + 43, mr.ROW
    qx, qy, qz = mr.INLET[0], CPU[1] + mr.BACK - 1.6 + 57, mr.INLET[1]
    coil = apple.helix(path, 5.6, 58, 17)
    lead0 = [coil[0] + (coil[0] - coil[1]) * 2, coil[0]]  # the straight ends run on from the winding
    lead1 = [coil[-1], coil[-1] + (coil[-1] - coil[-2]) * 2]
    cables = [
        geo.tube("coil", coil, 2.1, m["cable"], 7, 1),
        *mr.flat_cord("kc0", [(kx, ky + 3, 15), (kx, ky + 9, 15), (kx, ky + 15, 14), *lead0], m["cable"]),
        *mr.flat_cord("kc1", [*lead1, (jx, jy - 16, jz + 0.7), (jx, jy - 9, jz + 2.4), (jx, jy - 3, jz + 2.4)], m["cable"]),
        *mr.phone_plug(m, arts, kx, 12.6, ky), *mr.phone_plug(m, arts, jx, jz, jy, -1),
        *place(mr.mouse_plug(m, arts, mr.MOUSE, mr.ROW, f), CPU),
        geo.tube("mc", [(px, py, pz), (px, py + 14, pz - 3), (px + 14, py + 40, 6), (px + 80, py + 48, 2.6), (166, 190, 2.4), (184, 60, 2.4),
                        (172, -20, 2.4), (215, -70, 2.4), (226, -100, 7), (MOUSE[0] + 7.6, MOUSE[1] + 72, 13.5), (MOUSE[0] + 6.6, MOUSE[1] + 62, 14)],
                 2.0, m["cable"], 8, 8),
        *place(mr.mains_plug(m, *mr.INLET, mr.BACK - 1.6), CPU),
        geo.tube("pc", [(qx, qy, qz), (qx, qy + 12, qz - 5), (qx - 2, qy + 26, qz - 32), (qx - 6, qy + 30, 24), (qx - 14, qy + 44, 3.8),
                        (qx - 30, qy + 90, 3.8)], 3.8, m["black"], 10, 7),
    ]  # fmt: skip

    def far():
        """Silhouette solids; the bake paints the rest on them."""
        c = m["case"]
        w = apple.W / 2
        lip = [apple.leaned(*q) for q in ((6, 56), (0, 68.5), (0, 334.5), (6, 347), (17, 347))]
        prof = [*lip, apple.CH0, apple.CH1, (apple.D, 5), (33, 5), (33, 43), (24, 52.5)]
        body = geo.prism("f", prof, "x", -w, w, c)
        rec = [
            [geo.Vector((x, y, apple.OZ + z)) for x, z in geo.rrect(a_, b_, 6, 1)]
            for a_, b_, y in ((208, 160, -4), (182, 139, 25))
        ]
        geo.cut(body, [apple.tilt(geo.loft("s", rec, None))], c)
        well = geo.hull("s", [(-44, 173, 278), (44, 173, 278), (44, 300, 275), (-44, 300, 275)],
                        [(-53, 173, 360), (53, 173, 360), (53, 300, 360), (-53, 300, 360)], None)  # fmt: skip
        geo.cut(body, [well], c)
        k, r = apple.KW, apple.KD

        def lp(dx, dy, z):
            return geo.xy(geo.rrect(k - 2 * dx, r - 2 * dy, 10, 1), z)

        kbd = geo.loft(
            "f", [lp(3, 3, 0), lp(0, 0, 4), lp(0, 0, 24), lp(5.5, 13.5, 33.5), lp(26, 20, 34.5), lp(29, 24, 41)], c
        )
        geo.move(kbd, (0, 0, 9), (apple.KANG, 0, 0), (0, -r / 2, 0))
        base = geo.box("f", (k - 28, r - 24, 20), (0, 0, 0.5), c, 0)
        mo = [
            geo.xy(geo.rrect(62 - 2 * i, 97 - 2 * j, 6, 1, 0, (j - 6) / 2 if j > 1 else 0), z)
            for i, j, z in ((1, 1, 0.5), (0, 0, 20), (5, 10, 32.5))
        ]
        return [*place([body], CPU), *place([kbd, base], KEYS), *place([geo.loft("f", mo, c)], MOUSE, -6)]

    for g in (parts, keys, mouse, cables):
        swatch(g, arts["swatch"], m["print"])
    return {
        "groups": {"computer": parts, "keyboard": keys, "mouse": mouse, "cables": cables},
        "glass": glass, "ground": paint(m["case"]), "far": far, "noao": ("cables",),
        "ao_size": {"computer": (2048, 2048), "keyboard": (2048, 1024), "mouse": (512, 512), "cables": (512, 512)},
        "planar": {"keyboard": ("key",)},
    }  # fmt: skip
