"""Gould 5000 electrostatic printer/plotter (1973 on), the printer of the Cray X-MP's I/O Subsystem. It stands on the floor.

Origin on the floor under the middle of the footprint, front -Y, millimetres. Measures and what they rest on: layout.py and
sources.md. Over all 725 wide, 447 deep, 987 high.

The paper for a live printout is the node `paper`: one flat sheet, 279.4 x 420 mm, face up, 977.2 mm above the floor, of its own material.
Its first UV set is clean 0..1: u from left to right, v from the slot (0) to the rear edge (1), so a page drawn upright on it reads from the front.
The slot line, where the paper comes out from under the tear bar, runs along x at y = -198.3 (in the page's axes z = +0.1983 m).
The paper travels from there to the rear, +y (the page's -z): the first line of a job goes ahead and ends nearest the wall.
spec.json repeats this as `paper_out`.
"""

import math

import bits
import geo
import openable
import pipeline as pl
import ports
from machines import paint, place
from machines.gould5000 import art as gould5000_art
from machines.gould5000 import layout as lay
from machines.gould5000 import open as opened
from parts import wide


def art(a):
    return gould5000_art.artwork(a, lay)


def open_art(a):
    return opened.open_art(a)


def open_kit(a, arts):
    kit = build(a, arts)
    kit["groups"]["paper"] = [kit.pop("glass")]  # a part like any other here
    return opened.kit(a, arts, openable.closed(kit, "printer", "paper"))


def materials(a):
    g = {"grain": a}
    return {
        "case": pl.material("case", "#38393c", 0.55, normal=0.4, **g),
        "black": pl.material("black", "#1e1e20", 0.5, normal=0.6, **g),
        "front": pl.material("front", "#8b8d8c", 0.55, normal=0.4, **g),
        "bed": pl.material("bed", "#85868a", 0.42),
        "steel": pl.material("steel", "#b9bab8", 0.35, 0.9),
        "dark": pl.material("dark", "#101012", 0.7),
        "decal": pl.material("decal", "#ffffff", 0.45, tex=f"{a}/g5_decals.png", blend=True),
        "print": pl.material("print", "#ffffff", 0.45, tex=f"{a}/g5_print.png"),
        "paper": pl.material("paper", "#ffffff", 0.8, tex=f"{a}/g5_paper.png"),
    }


def strip(k, path, x0, x1, col, t=0.15):
    """Sheet of paper along a path of (y, z), seen from both sides."""
    rows = []
    for i, p in enumerate(path):
        a, b = path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)]
        n = math.hypot(b[0] - a[0], b[1] - a[1])
        ny, nz = -(b[1] - a[1]) / n * t, (b[0] - a[0]) / n * t
        rows.append([k._add([(x0, p[0] + s * ny, p[1] + s * nz), (x1, p[0] + s * ny, p[1] + s * nz)]) for s in (1, -1)])
    for (a, b), (c, d) in zip(rows, rows[1:], strict=False):
        k.poly([a, c, c + 1, a + 1], col)
        k.poly([b, b + 1, d + 1, d], col)


def sheet(m):
    y0, y1, z = lay.SHEET
    ob = geo.decal("paper", lay.PAPER, y1 - y0, (0, (y0 + y1) / 2, z), (1, 0, 0), (0, 1, 0), m["paper"], (0, 0, 1, 1))
    return ob


def cover(m):
    """Top cover: two black covers with the sunk bed between them, front lip, tear bar with its two fingers."""
    w, i = lay.WELL / 2, lay.IN - 1
    out = [
        geo.box(
            "lid",
            (i - w, lay.D - 2, lay.Z1 - lay.LID - 0.6),
            (s * (i + w) / 2, lay.D / 2 + 1, lay.LID + 0.6),
            m["black"],
            2.5,
        )
        for s in (-1, 1)
    ]
    a, b = lay.SLOT
    out.append(geo.box("lid_lip", (lay.WELL, a - 2, 4.6), (0, (a + 2) / 2, lay.LID + 0.6), m["black"], 0.8, 2))
    out.append(geo.box("lid_bed", (lay.WELL, lay.D - b, 8), (0, (lay.D + b) / 2, lay.BED - 8), m["bed"], 0.6, 1))
    c, d = lay.BAR
    out.append(geo.box("lid_bar", (lay.WELL, d - c, 4), (0, (c + d) / 2, 978), m["black"], 0.8, 2))
    out += [geo.box("lid_finger", (4, 15, 3), (s * lay.FINGERS, 13.5, 977.4), m["black"], 0.6, 1) for s in (-1, 1)]
    return out


def controls(m, arts):
    """Three rocker switches on a thin plate. Which halves are light follows both pictures; their print cannot be read."""
    x0, x1, y0, y1 = lay.PLATE
    top = lay.Z1 + 0.7
    out = [
        geo.box("ctl_plate", (x1 - x0, y1 - y0, 1.7), ((x0 + x1) / 2, (y0 + y1) / 2, lay.Z1 - 1), m["black"], 0.4, 1)
    ]
    k = bits.Kit(arts["flat"])
    w, a, r, b = lay.ROCKER
    for x, (rear, front) in zip(lay.ROCKERS, (("key", "keylow"), ("key", "lit"), ("half", "lit")), strict=True):
        k.at(x)
        k.box(w + 1.6, b - a + 1.6, 0.3, "slit", y=(a + b) / 2, z=top - 0.1)
        side = [
            (a, top),
            (a, top + 2.2),
            (a + 1, top + 3.2),
            (r - 2.2, top + 7.2),
            (r + 2.2, top + 7.4),
            (b - 1, top + 4.0),
            (b, top + 3.0),
            (b, top),
        ]
        cols = (front, front, front, "ridge", rear, rear, rear)
        n = [k._add([(s * w / 2, y, z) for y, z in side]) for s in (-1, 1)]
        for i, c in enumerate(cols):
            k.poly([n[0] + i, n[1] + i, n[1] + i + 1, n[0] + i + 1], c)
        k.poly([n[0] + i for i in reversed(range(8))], "key")
        k.poly([n[1] + i for i in range(8)], "key")
    x, y = lay.ROCKERS[1], 74
    k.at(x, y, top + 5.35, 0, 0, -4.9).box(12, 1.1, 0.12, "half")  # a word too small to read
    out.append(k.make("ctl_keys", m["print"]))
    a, b, c, d = lay.STRIP
    out.append(wide(m, arts, "strip", b - a, ((a + b) / 2, (c + d) / 2, top + 0.08), (1, 0, 0), (0, 1, 0)))
    return out


def fascia(m):
    x0, x1, z0, z1 = lay.PULL
    w, h = 2 * lay.IN - 2, lay.LID - lay.SEAM - 1.5
    xm = (x0 + x1) / 2
    ob = geo.box("fascia", (w, 11, h), (0, lay.FACE + 5.5, lay.SEAM + 0.9), m["black"], 1.5)
    geo.cut(ob, [geo.box("c", (x1 - x0, 26, z1 - z0), (xm, 7, z0), None, 3)])
    cup = geo.box(
        "fascia_cup", (x1 - x0 + 8, 8, z1 - z0 + 8), (xm, 14.8, z0 - 4), m["black"], 0.5, 1
    )  # the recess behind the front sheet
    geo.cut(cup, [geo.box("c", (x1 - x0, 20, z1 - z0), (xm, 7.6, z0), None, 3)])
    return [ob, cup]


def front(m, arts):
    w = 2 * lay.IN - 4
    out = [geo.box("front", (w, 20, lay.SEAM - lay.Z0 - 2.3), (0, lay.FACE + 10, lay.Z0 + 1.5), m["front"], 1.5)]
    for n, (x, z, ww) in (("logo", lay.LOGO), ("number", lay.NUMBER)):
        out.append(wide(m, arts, n, ww, (x, lay.FACE - 0.08, z)))
    return out


def sides(m):
    x = lay.W / 2 - lay.SIDE / 2
    return [
        geo.box(n, (lay.SIDE, lay.D, lay.Z1 - lay.Z0), (s * x, lay.D / 2, lay.Z0), m["case"], 2.5)
        for n, s in (("side_l", -1), ("side_r", 1))
    ]


def base(m, arts):
    hw, y0, z0 = lay.PLINTH
    out = [geo.box("plinth", (2 * hw, lay.D - 2 * y0, lay.Z0 - z0), (0, lay.D / 2, z0), m["black"], 2, 2)]
    k = bits.Kit(arts["flat"])
    for x, y in lay.CASTERS:
        k.at(x, y, 25)
        k.tube([(21, -11), (24, -10), (25, -7), (25, 7), (24, 10), (21, 11)], "tyre", "x", 28)
        k.tube([(6, -16.4), (6, 16.4)], "zinc", "x", 10)
        k.at(x, y, 14)
        for s in (-1, 1):
            k.box(2.2, 22, 26, "zinc", x=s * 13.6, floor=True)
    out.append(k.make("casters", m["print"]))
    return out


def rear(m, arts):
    """Rear panel with air slots, mains inlet and one data socket: no picture shows it (ESTIMATE)."""
    y = lay.REAR
    ob = geo.box("rear", (2 * lay.IN - 3, 3, 870), (0, y - 1.5, 91.5), m["bed"], 0.4, 1)
    slots = [geo.box("s", (160, 12, 5), (x, y - 1.5, 640 + 12 * i), None, 0) for x in (-190, 190) for i in range(12)]
    geo.cut(ob, slots, m["dark"])
    out = [ob, geo.box("rear_plate", (190, 2, 56), (200, y + 0.6, 122), m["steel"], 0.5, 1)]
    for q in out:
        geo.cut(q, [geo.box("c", (29, 14, 21), (250, y - 1, 139.5), None, 0)])
    out += ports.dsub(m, arts, 25, 160, 150, y + 1.6, "db25")
    o, i = ports.iec_outline(27.5, 20, 5), ports.iec_outline(24.5, 17, 4.4)
    out.append(
        ports.turned(
            "iec",
            [
                (ports.iec_outline(33, 25, 6), y + 1.6),
                (ports.iec_outline(33, 25, 6), y + 3.4),
                (o, y + 3.6),
                (i, y + 3.6),
                (i, y - 6.4),
            ],
            m["dark"],
            250,
            150,
            False,
            True,
        )
    )
    out += ports.blades(m, 250, 150, y + 3)
    for b in out[1:]:
        if b.name.startswith("blade"):
            b.name = "rear_blade"
    return out


def build(a, arts):
    m = materials(a)
    k = bits.Kit(arts["flat"])
    q = lay.PAPER / 2
    slip = pl.material("slip", "#ffffff", 0.7, tex=f"{a}/g5_print.png")
    p = slip.node_tree.nodes["Principled BSDF"].inputs
    p["Emission Color"].default_value, p["Emission Strength"].default_value = (
        pl.srgb("#d8d6cc"),
        0.4,
    )  # light falls through the paper: both pictures show it bright in the slot
    strip(k, lay.LEADER, -q, q, "paper")
    parts = [
        *sides(m), *front(m, arts), *fascia(m), *cover(m), *controls(m, arts), *base(m, arts), *rear(m, arts), k.make("leader", slip, 60),
        geo.box("fill_core", (2 * lay.IN - 6, 405, 868), (0, 229.5, 91), m["dark"], 0),
    ]  # fmt: skip
    paper = sheet(m)
    place([*parts, paper], lay.SHIFT)

    def far():
        w, i = lay.WELL / 2, lay.IN
        x = lay.W / 2 - lay.SIDE / 2
        out = [
            geo.box("f", (lay.SIDE, lay.D, lay.Z1 - lay.Z0), (s * x, lay.D / 2, lay.Z0), m["case"], 0) for s in (-1, 1)
        ]
        out.append(
            geo.box(
                "f",
                (2 * i, lay.REAR - lay.FACE, lay.LID - lay.Z0 - 1),
                (0, (lay.REAR + lay.FACE) / 2, lay.Z0 + 1),
                m["front"],
                0,
            )
        )
        out += [
            geo.box("f", (i - w, lay.D - 2, lay.Z1 - lay.LID), (s * (i + w) / 2, lay.D / 2 + 1, lay.LID), m["black"], 0)
            for s in (-1, 1)
        ]
        out.append(geo.box("f", (2 * w, lay.D - 2, lay.BED - lay.LID), (0, lay.D / 2 + 1, lay.LID), m["bed"], 0))
        x0, x1, y0, y1 = lay.PLATE
        out.append(
            geo.box(
                "f",
                (x1 - x0 - 6, lay.ROCKER[3] - lay.ROCKER[1], 3),
                ((x0 + x1) / 2, (lay.ROCKER[1] + lay.ROCKER[3]) / 2, lay.Z1),
                m["black"],
                0,
            )
        )
        hw, y0, z0 = lay.PLINTH
        out.append(geo.box("f", (2 * hw, lay.D - 2 * y0, lay.Z0 - z0), (0, lay.D / 2, z0), m["black"], 0))
        out += [geo.cylinder("f", 25, cx - 11, cx + 11, "x", m["dark"], (cy, 25), 10) for cx, cy in lay.CASTERS]
        return place(out, lay.SHIFT)

    return {
        "groups": {"printer": parts}, "glass": paper, "ground": paint(m["black"]), "far": far,
        "ao_size": {"printer": (2048, 2048)}, "under": 100, "far_size": 2048,
    }  # fmt: skip
