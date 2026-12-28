"""Three RL02K-DC disk packs in their covers on the roof of the PDP-11/70: two stacked on the left rack and one on the right, as in the photo.
Each is a button of the station decos and slides out a little when it is taken: RT-11, RSX-11M and RSTS/E.

Origin: the middle between the two raised roof covers, on top of them. Diameter and height by the maker, shape of the top and the handle from a
photo whose view was solved, side from the photo of the machine: rl02k_packs.sources.md."""

import math

import commodore as cbm
import geo
import pipeline as pl

from machines import paint
from machines import rl02k_packs_art as prints

R, TOP = 383.5 / 2, 61.9
N = 96
# name -> (x, y, z) of the pack's foot, and its turn in degrees
PACKS = {
    "rt11": (-257.0, -112.0, TOP + 1.2, 4.0),
    "rsx11m": (-261.0, -116.0, 0.0, -2.0),
    "rstse": (262.0, -110.0, 0.0, 3.0),
}
WHAT = {"rt11": "RT-11 V5.3", "rsx11m": "RSX-11M V4.2", "rstse": "RSTS/E V9.6"}
# foot, hollow under the rim, rim with the joint near its top, groove in the top, raised middle
SIDE = [
    (170, 0), (173.5, 2), (175, 9), (177.5, 14), (183, 18), (190, 20), (R, 22), (R, 56.4), (R - 0.7, 56.7), (R - 0.7, 57.3), (R, 57.6),
    (R, 60), (R - 1, 61.4), (R - 2.6, TOP), (R - 4.6, TOP), (R - 5, TOP - 0.9), (R - 6, TOP - 0.9), (R - 6.4, TOP), (98.4, TOP), (97.5, TOP + 1.2),
]  # fmt: skip
FLOOR = TOP - 13


def art(a):
    return prints.artwork(a)


def materials(a):
    m = {
        "shell": pl.material("shell", "#cbc5b3", 0.34, grain=a, normal=0.12),
        "print": pl.material("print", "#ffffff", 0.45, tex=f"{a}/rl02k_print.png"),
    }
    return m | {n: pl.material(n, c, 0.45) for n, c in prints.SWATCH.items()}


def ring(r, z, n=N):
    return [geo.Vector((r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z)) for i in range(n)]


def arched(half, low, r, n=10):
    """Outline with a straight foot at `low` and a far end that is an arc round the pack's middle."""
    a = math.asin(half / r)
    return [
        (-half, low),
        (half, low),
        *((r * math.sin(a - 2 * a * i / n), r * math.cos(a - 2 * a * i / n)) for i in range(n + 1)),
    ]


def shell(m):
    ob = geo.loft("shell", [ring(r, z) for r, z in SIDE], m["shell"])
    geo.cut(ob, [geo.prism("s", arched(50.5, -8, 139), "z", FLOOR, TOP + 9, None)], m["pk_floor"])
    geo.cut(ob, [geo.box("s", (91, 40, 30), (0, -19.4, FLOOR + 0.02), None, 0)], m["pk_floor"])
    for deg in (-107, -73, 73, 107):  # catches of the cover, in the lower edge of the rim
        t = math.radians(deg)
        s = geo.box("s", (16, 11, 7), (0, 0, 0), None, 0)
        geo.move(s, (R * math.cos(t), R * math.sin(t), 21.0), (0, 0, deg))
        geo.cut(ob, [s], m["pk_dark"])
    return ob


def picture(name, pts, z, mat, rect, size, low):
    """Flat polygon that shows the picture `rect`, `size` mm, whose lower edge lies at y = low."""
    ob = geo.face(name, [(x, y, z) for x, y in pts], (0, 0, 1), mat)
    lay = ob.data.uv_layers.new(name="art").data
    u0, v0, u1, v1 = rect
    for lp in ob.data.loops:
        p = ob.data.vertices[lp.vertex_index].co
        lay[lp.index].uv = (u0 + (u1 - u0) * (p.x / size[0] + 0.5), v0 + (v1 - v0) * (p.y - low) / size[1])
    return ob


def slab(name, w, y0, y1, z0, z1, mat, r=0.6, corner=1.0):
    return geo.prism(name, geo.rrect(w, y1 - y0, corner, 3, 0, (y0 + y1) / 2), "z", z0, z1, mat, r, 2)


def handle(m, arts):
    """The folded handle in its recess: blue plate with the name, blue frame with the maker's bar, grip and slide, hinge."""
    blue, top = m["pk_blue"], TOP + 2.6
    frame = slab("frame", 104.5, -18, 82, TOP - 3, top, blue, 0.9, 1.5)
    geo.cut(
        frame, [geo.box("s", (89.5, 59.5, 30), (0, 47.75, TOP - 12), None, 0)], m["pk_deep"]
    )  # bar, grip and opening
    geo.cut(frame, [slab("s", 90, -12, 14, top - 2.2, top + 5, None, 0)], blue)
    beam = slab("frame", 89.6, 48, 59.5, TOP - 6, TOP - 1, blue, 0)
    out = [frame, beam]
    out.append(slab("bar", prints.BAR[0], 51.5, 51.5 + prints.BAR[1], TOP - 3, top - 0.5, m["pk_beige"], 0.7, 1.4))
    out.append(
        geo.decal(
            "bar_print",
            prints.BAR[0] - 2.4,
            prints.BAR[1] - 2.4,
            (0, 51.5 + prints.BAR[1] / 2, top - 0.42),
            (1, 0, 0),
            (0, 1, 0),
            m["print"],
            arts["bar"],
        )
    )
    out.append(geo.cylinder("grip", 6.2, -44.9, 44.9, "x", blue, (43.5, TOP - 4.6), 20))
    tab = [(24 + (3.5 if abs(y - 1) < 6 else 5.5), y) for y in (-9, -5, 1, 7, 11)]  # its two ends are hollow
    out.append(
        geo.prism(
            "slide", [*tab, *((-x, y) for x, y in reversed(tab))], "z", top - 2.6, top - 0.5, m["pk_beige"], 0.5, 2
        )
    )
    # plate under the frame
    pts = arched(49.0, 79, 131)
    out.append(geo.prism("plate", pts, "z", FLOOR - 1, TOP - 4.1, blue))
    out.append(picture("plate_print", pts, TOP - 4.0, m["print"], arts["plate"], prints.PLATE, 79))
    # hinge, in front of the frame
    hinge = slab("hinge", 88, -31, -17, FLOOR - 1, TOP - 6, blue, 0.6, 1)
    geo.cut(hinge, [geo.box("s", (6, 9, 20), (x, -29, TOP - 10), None, 0) for x in (-21, 21)], m["pk_dark"])
    out.append(hinge)
    return out


def rim_label(m, rect):
    w, h, r = *prints.LABEL, R + 0.35

    def at(u, v):
        t = -math.pi / 2 + u * w / r
        return (r * math.cos(t), r * math.sin(t), 41.8 + v * h)

    return geo.wrap_decal("label", at, m["print"], rect, 24, 1)


def pack(m, arts, name):
    x, y, z, deg = PACKS[name]
    out = [shell(m), *handle(m, arts), rim_label(m, arts[name])]
    for ob in out:
        geo.move(ob, (x, y, z), (0, 0, deg))
    return out


def far(m):
    out = []
    for x, y, z, _deg in PACKS.values():
        ob = geo.loft("far", [ring(r, h, 24) for r, h in ((174, 0), (176, 14), (R, 21), (R, TOP))], m["shell"])
        geo.move(ob, (x, y, z))
        out.append(ob)
    return out


def build(a, arts):
    m = materials(a)
    packs = {n: pack(m, arts, n) for n in PACKS}
    group = [ob for obs in packs.values() for ob in obs]
    cbm.swatch(group, arts["swatch"], m["print"])
    controls = {}
    for n, obs in packs.items():
        x, y, z, _deg = PACKS[n]
        controls[f"button_pack_{n}"] = {
            "of": "packs", "parts": obs, "at": (x, y, z + TOP / 2), "press": (0, -34, 0), "name": f"Disk pack: {WHAT[n]}",
        }  # fmt: skip
    return {
        "controls": controls, "groups": {"packs": group}, "ground": paint(m["shell"]), "far": lambda: far(m), "far_size": 1024,
        "ao_size": {"packs": (1024, 1024)}, "under": 0,
    }  # fmt: skip
