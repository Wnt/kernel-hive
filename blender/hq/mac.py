"""Macintosh 128K desk set. Desk frame: origin at the desk-top centre, front -Y, millimetres."""

import apple
import apple_art
import geo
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
    kx, ky = KEYS[0] - 104, KEYS[1] + apple.KD / 2
    jx, jy, jz = 83.0, CPU[1] + 34, 25.5
    path = [(kx - 4, ky + 22, 9), (kx + 10, ky + 46, 9), (kx + 62, ky + 52, 9), (kx + 112, ky + 34, 9),
            (kx + 150, ky + 40, 9), (jx - 14, ky + 48, 10), (jx - 3, ky + 58, 15)]  # fmt: skip
    rear = apple.on_back(
        geo.box("mplug", (32, 26, 14), (apple.X(1422, 1104), apple.CH1[0] + 14, apple.Z(1104) - 7), m["cable"], 2.5, 2)
    )
    place([rear], CPU)
    px, py = apple.X(1422, 1104), CPU[1] + 277
    cables = [
        apple.coil("coil", path, 5.6, 2.1, 58, m["cable"]),
        geo.tube("kc0", [(kx, ky - 2, 14), (kx, ky + 8, 14), (kx - 6, ky + 16, 12), (kx - 9, ky + 21, 10)], 2.1, m["cable"], 8, 12),
        geo.tube("kc1", [(jx - 7, ky + 54, 14), (jx - 1, ky + 64, 18), (jx, jy - 14, 23), (jx, jy + 2, jz)], 2.1, m["cable"], 8, 12),
        geo.box("rj", (9, 13, 8), (jx, jy - 2, jz - 4), m["cable"], 0.8, 2),
        rear,
        geo.tube("mc", [(px, py - 8, 17), (px, py + 14, 16), (px + 14, py + 46, 6), (px + 80, py + 58, 2.6), (160, 170, 2.4), (182, 60, 2.4),
                        (170, -20, 2.4), (215, -70, 2.4), (226, -100, 7), (MOUSE[0] + 7.6, MOUSE[1] + 72, 13.5), (MOUSE[0] + 6.6, MOUSE[1] + 62, 14)],
                 2.0, m["cable"], 8, 14),
    ]  # fmt: skip

    def far():
        """Silhouette solids; the bake paints the rest on them."""
        c = m["case"]
        w = apple.W / 2
        prof = [(0, 57), (0, 332), (6, 345), (19, 345), apple.CH0, apple.CH1, (243, 5), (34, 5), (34, 45), (6, 45)]
        body = geo.prism("f", prof, "x", -w, w, c)
        rec = [
            [geo.Vector((x, y, apple.OZ + z)) for x, z in geo.rrect(a_, b_, 6, 1)]
            for a_, b_, y in ((212, 172, -4), (182, 143, 25))
        ]
        geo.cut(body, [geo.loft("s", rec, None)], c)
        well = geo.hull("s", [(-44, 162, 262), (44, 162, 262), (44, 300, 259), (-44, 300, 259)],
                        [(-53, 162, 360), (53, 162, 360), (53, 300, 360), (-53, 300, 360)], None)  # fmt: skip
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

    return {
        "groups": {"computer": parts, "keyboard": keys, "mouse": mouse, "cables": cables},
        "glass": glass, "ground": paint(m["case"]), "far": far, "noao": (),
        "ao_size": {"computer": (2048, 2048), "keyboard": (2048, 1024), "mouse": (512, 512), "cables": (512, 512)},
        "planar": {"keyboard": ("key",)},
    }  # fmt: skip
