"""General Magic DataRover 840 (1998) for the station datarover: propped up on its own cover, the stylus on the desk before it.
All sizes and their sources, part by part: datarover.sources.md.

The picture is 480 x 320 dots in four greys on a flat LCD; `screen` covers exactly those dots (0..1 UVs, so a pen position is a UV).
The two OPTION buttons are nodes of their own, key_option_l and key_option_r: the station maps the Alt key to them.
The unit is written lying on its back with its cover shut (datarover_layout.py); the stand is swung out and the whole leaned here."""

import geo
import pipeline as pl
from commodore import swatch
from machines import datarover_art as prints
from machines import datarover_layout as lay
from machines import datarover_live as live
from machines import datarover_stand as stand
from machines import datarover_unit as unit
from machines import paint
from machines.palm import finer

try:
    from mathutils import Matrix, Vector
except ImportError:
    Matrix = Vector = None

AT = (0.0, 26.0)  # the unit's front edge on the desk: its middle, how far in front of the origin
PEN = ((36.0, -72.0), 24.0)  # the point of the stylus on the desk and the way it lies, degrees


def art(a):
    return prints.artwork(a)


def pose():
    """From the frame of datarover_layout.py to the desk: leaned back on the stand."""
    lean, up = lay.stance()
    return Matrix.Translation((AT[0], AT[1], up)) @ Matrix.Rotation(geo.math.radians(lean), 4, "X") @ Matrix.Translation((-lay.W / 2, 0, 0))


def pen_pose():
    (x, y), deg = PEN
    return Matrix.Translation((x, y, 0)) @ Matrix.Rotation(geo.math.radians(deg), 4, "Z")


def materials(a):
    decals = f"{a}/datarover_decals.png"
    return {n: pl.material(n, c, 0.5) for n, c in prints.SWATCH.items()} | {
        "case": finer(pl.material("case", "#484946", 0.56, normal=0.34, grain=a), 2.6),
        "button": pl.material("button", "#7f8180", 0.5),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=decals, blend=True),
        "plate": pl.material("plate", "#ffffff", 0.5, tex=decals),
        "screen": pl.material("screen", "#3a3d38", 0.24),
        "tube": pl.material("tube", "#8f958c", 0.24),
    }


def shapes(a, arts):
    """Everything in the lying frame, the stand folded out: {name: objects}, the picture and its border."""
    m = materials(a)
    kit = unit.case(m, arts)
    kit |= {"block": stand.hinge_block(m, arts), "cover": stand.cover(m, arts), "strut": stand.strut(m), "stylus": stand.stylus(m)}
    screen, edge = unit.glass(m)
    kit["front"].append(edge)
    stand.unfold(kit["block"], kit["cover"], kit["strut"])
    return m, kit, screen


def far(m):
    lean = pose()
    blocks, lid, foot, pen = stand.far(m)
    stand.unfold(blocks, lid, foot)
    body = [*unit.far(m), *blocks, *lid, *foot]
    for o in body:
        o.data.transform(lean)
    for o in pen:
        o.data.transform(pen_pose())
    return [*body, *pen]


def build(a, arts):
    m, kit, screen = shapes(a, arts)
    lean = pose()
    for name, obs in kit.items():
        for o in obs:
            o.data.transform(pen_pose() if name == "stylus" else lean)
            o["of"] = name
    screen.data.transform(lean)
    body = [o for obs in kit.values() for o in obs]
    swatch(body, arts["swatch"], m["plate"])
    way = lean.to_3x3() @ Vector((0, 0, -0.5))
    return {
        "groups": {"system": body},
        "glass": screen,
        "controls": {
            "key_" + n: {"of": "system", "parts": kit[n], "at": tuple(lean @ Vector((x, y, 0.9))), "under": "keys", "press": tuple(way)}
            for n, (x, y) in lay.OPTIONS.items()
        }
        | live.controls(body, lean),
        "ground": paint(m["case"]),
        "far": lambda: far(m),
        "far_size": 2048,
        "under": 160,
        "ao_size": {"system": (2048, 2048)},
    }


from machines.datarover_open import open_art, open_kit  # noqa: E402,F401
