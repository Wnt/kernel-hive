"""BeBox, the production Dual603 tower of 1996, for the station beos. Be sold it without display, keyboard and
mouse: the last two are a set of the time (bebox_desk.py), the display is a model of its own, placed by "with" in bebox.json.
Origin at the middle of the tower, front -Y, millimetres.

How it opens, in this order:
  1 panel_screws   the two brass screws at the rear come out backwards, 40 mm
  2 panel_cover    blue steel cover and light front moulding, one assembly, slide forward 520 mm
The drives, the LED board and everything at the rear stay on the chassis; seen from the front its left side is open.
There is no `glass`: the display is a model of its own.
"""

import commodore as cbm
import geo
import pipeline as pl
import ultra_ports as up

from machines import bebox_art as print_art
from machines import bebox_desk as desk
from machines import bebox_front as front
from machines import bebox_live as live
from machines import bebox_rear as rear
from machines import paint, place

SPOT = (0, -front.D / 2, 0)


def art(a):
    return print_art.artwork(a)


def materials(a):
    g = {"grain": a}
    m = {
        "cream": pl.material("cream", "#c0baa7", 0.5, normal=0.05, **g),
        "drive": pl.material("drive", "#c6bda1", 0.5, normal=0.05, **g),
        "blue": pl.material("blue", "#283056", 0.55, normal=0.3, **g),
        "hammer": pl.material("hammer", "#283056", 0.42, normal=1.5, **g),
        "navy": pl.material("navy", "#18233c", 0.55, normal=0.03, **g),
        "inwall": pl.material("inwall", "#283056", 0.95, normal=0.3, **g),
        "copper": pl.material("copper", "#966c55", 0.38, 0.8),
        "bezel": pl.material("bezel", "#434a60", 0.6, normal=0.5, **g),
        "sheet": pl.material("sheet", "#a9aeb2", 0.45, 0.35),
        "steel": pl.material("steel", "#c9c8c3", 0.3, 0.9),
        "zinc": pl.material("zinc", "#d3d3c6", 0.45, 0.3, speck=f"{a}/be_zinc.png", grain=a, normal=0.1),
        "brassy": pl.material("brassy", "#c79d3e", 0.3, 0.85),
        "bracket": pl.material("bracket", "#c6bfad", 0.36, 0.75),
        "iec": pl.material("iec", "#1f2023", 0.55),
        "decal": pl.material("decal", "#ffffff", 0.6, tex=f"{a}/be_decals.png", blend=True),
        "print": pl.material("print", "#ffffff", 0.5, tex=f"{a}/be_plates.png"),
        "ivory": pl.material("ivory", "#cbc4b1", 0.55, normal=0.2, **g),
        "key": pl.material("key", "#d3cdbb", 0.55, tex=f"{a}/be_keys.png"),
        "keydark": pl.material("keydark", "#a19c8f", 0.55, tex=f"{a}/be_keys.png"),
    }
    for n in ("blue", "navy", "bezel", "hammer"):  # satin paint: less sheen at a low angle
        q = m[n].node_tree.nodes["Principled BSDF"].inputs
        (q.get("Specular IOR Level") or q["Specular"]).default_value = 0.3
    q = m["inwall"].node_tree.nodes["Principled BSDF"].inputs  # recess walls: no glare at a grazing angle
    (q.get("Specular IOR Level") or q["Specular"]).default_value = 0.03
    for n, c in print_art.SWATCH.items():  # all end up in `print`, see cbm.swatch
        m[n] = pl.material(n, c, 0.5)
    m["switch"] = m["iec"]
    return m


def far_solids(m):
    f, t = front, rear
    c, b, w = m["cream"], m["blue"], m["navy"]
    u, box = (
        t.U,
        lambda x, y, z, mat=b: geo.box(
            "f", (x[1] - x[0], y[1] - y[0], z[1] - z[0]), ((x[0] + x[1]) / 2, (y[0] + y[1]) / 2, z[0]), mat, 0
        ),
    )  # noqa: E731
    body = box((-99.5, 99.5), (34, f.D), (9, f.TOP))
    geo.bevel(body, 1.2, 1)
    geo.cut(body, [box((u(197.4), u(t.STRIP - 1)), (t.YR, f.D + 9), (t.SHELF - 1, 386.0))])
    geo.cut(body, [box((u(t.BOX + 1.2), u(t.NARROW - 1)), (t.YR, f.D + 9), (23.0, 204.4))])
    # one flat port field, set into the wall beside it: a step there would catch the sockets in the bake
    out = [body, box((u(198.4), u(40.7 + t.IN)), (t.YR - 1, t.YM), (t.SHELF - 1, 299.8))]
    out += [
        box((u(107.6), u(27.2)), (t.YR - 1, t.YR + 2.2), (z - 5.2, z + 5.2))
        for z in (t.SLOT0 - 6.3 - 20.32 * i for i in range(t.SLOTS))
    ]
    out += [box((-f.BX, f.BX), (f.BY + 2, 36), (f.BZ0, f.BZ1), w)]
    out += [
        box((-73.9, 73.9), (y, f.BY + 3), z, w)
        for y, z in (
            (f.BY, (324.1, 367.5)),
            (f.BY, (280.6, 323.4)),
            (f.BY - 0.2, (238.2, 279.8)),
            (f.BY, (191.0, 236.6)),
        )
    ]
    end, nose = f.CAP_END, f.NOSE
    for s in (-1, 1):
        plan = [(s * x, y) for x, y in (*nose[:3], *nose[3:13:2], *nose[13:], (62, 44), (99.8, 44))]
        out.append(geo.prism("f", plan, "z", 2, f.TOP + 0.4, c))
        cap = [(s * x, y) for x, y in (*reversed(end), *reversed(nose[4:-1]))]
        cap = cap if s > 0 else cap[::-1]
        out.append(
            geo.loft(
                "f",
                [
                    geo.xy(up.grow(cap, -q), z)
                    for q, z in ((0, f.TOP + 0.4), (0, f.H - 2.5), (1.4, f.H - 0.4), (3.2, f.H))
                ],
                c,
                False,
                True,
            )
        )
        out += [geo.cylinder("f", 9.4, 0, 9.2, "z", m["rubber"], (s * 80, y), 14) for y in (92, f.D - 26)]
    o = [(x, f.arc_y(x) + 0.9) for x in range(-62, 63, 4)]
    out.append(geo.prism("f", [*o, (62, 40), (-62, 40)], "z", f.RIB0, f.TOP - 0.5, c))
    for o in out[:2]:
        level(o, t.YR - 2, f.D)
    return place(out, SPOT) + desk.far_solids(m)


def level(ob, y0, y1):
    """Walls of the far recess face straight back: no pale glint at a grazing angle, and the bake reads the rim they lie under."""
    me = ob.data
    n = []
    for p in me.polygons:
        c = p.center
        inside = abs(p.normal.y) < 0.2 and y0 < c.y < y1 and abs(c.x) < 98.95 and 20 < c.z < 386.5
        n += [(0, 1, 0) if inside else tuple(p.normal)] * len(p.vertices)
    me.normals_split_custom_set(n)


def build(a, arts):
    m = materials(a)
    cover = front.bezel(m, arts) + front.cover(m) + front.led_strips(m)
    screws = rear.cover_screws(m, arts)
    body = (
        rear.chassis(m, arts)
        + front.drives(m, arts)
        + rear.panel(m, arts)
        + rear.supply(m, arts)
        + rear.strip_parts(m, arts)
        + rear.bezel(m, arts)
    )
    core = geo.box("fill_core", (188, 376, 366), (0, 245, 14), m["void"], 0)
    lo, hi = zip(*live.WELL, strict=True)
    geo.cut(
        core,
        [geo.box("s", tuple(b - a for a, b in live.WELL), ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]), None, 0)],
    )
    body.append(core)
    o = [(x, front.arc_y(x) + 4) for x in (-60, -40, -20, 0, 20, 40, 60)]
    body.append(
        geo.prism("fill_foot", [*o, (76, 42), (76, 47), (-76, 47), (-76, 42)], "z", 10.5, 11.5, m["void"])
    )  # dark gap behind the ribs, seen from below
    keys, mice, cords = desk.build(m, arts)
    for group in (cover, screws, body, keys, mice, cords):
        cbm.swatch(group, arts["swatch"], m["print"])
    place([*cover, *screws, *body], SPOT)
    y0 = SPOT[1]
    fd = tuple(a + b for a, b in zip(SPOT, front.FD_AT, strict=True))
    return {
        "controls": live.controls({"system": [*body, *cover], "keyboard": keys}, fd),
        "groups": {"system": body, "keyboard": keys, "mouse": mice, "cables": cords}, "ground": paint(m["blue"]), "far": lambda: far_solids(m), "noao": ("cables",), "far_size": 2048,
        "ao_size": {"system": (2048, 2048), "keyboard": (2048, 1024), "mouse": (512, 512)}, "planar": {"keyboard": ("key", "keydark")},
        "panels": {
            "panel_screws": {"of": "system", "parts": screws, "pivot": (0, y0 + front.D, 190), "move": (0, 40, 0), "order": 1},
            "panel_cover": {"of": "system", "parts": cover, "pivot": (0, y0, 200), "move": (0, -520, 0), "order": 2},
        },
        "bays": {"system": ((-94, y0 + 60, 14), (94, y0 + 420, 300))},
    }  # fmt: skip


from machines.bebox_open import open_art, open_kit  # noqa: E402, F401
