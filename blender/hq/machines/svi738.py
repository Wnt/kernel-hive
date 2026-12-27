"""Spectravideo SVI-738 X'press (1985) for the station svi738, with the international keyboard, standing on its carrying handle, its mains
adaptor and leads, and as a stand-in screen the Fidelity 14 inch television of tv_fidelity14.py. No photo identifies the
screen that was sold or used with it. All sizes and their sources, part by part: svi738.sources.md.

SECONDARY  computer 375 W x 60 H x 295 D mm (rigpix.com). SCALED: six photos through one camera fit give 368 x 59 x 302 with the
           keys at 19.05 mm; modelled 375 x 60 x 300.

How the case comes apart (service manual, chapter 5): six self-tapping screws underneath, then
  panel_top   the top housing, straight off the parting line, 150 mm along its own normal. In the real machine the keyboard is
              screwed to it from inside, and it is turned over toward the typist.
  panel_keys  the keys, the cursor pads and their plate (group "keys"): they rise with it.
Drive, connector boards and handle stay with the bottom housing. The machine leans on its handle, so the empty room is given as
steps: bays "front", "keys", "middle", "rear".
"""

import math

import geo
import pipeline as pl
from commodore import swatch
from machines import paint, place
from machines import svi738_art as prints
from machines import svi738_case as case
from machines import svi738_live as live
from machines import svi738_ports as ports
from machines import tv_fidelity14 as tv
from machines import tv_fidelity14_art as tvprints

AT_PC, AT_TV, AT_PSU = (0, -430, 0), (0, -62, 0), (-288, -12, 0)


class Pose:
    """The machine turned on the line under y = FOLD until its handle meets the desk, then put in place."""

    def __init__(self, deg, at):
        self.deg, self.at = deg, at
        a = math.radians(deg)
        self.c, self.s = math.cos(a), math.sin(a)
        y, z = case.FOLD, case.FLAT
        self.off = (at[0], at[1] + y - (y * self.c - z * self.s), at[2] - (y * self.s + z * self.c))

    def turn(self, v):
        x, y, z = v
        return (x, y * self.c - z * self.s, y * self.s + z * self.c)

    def __call__(self, v):
        return tuple(a + b for a, b in zip(self.turn(v), self.off, strict=True))

    def parts(self, obs):
        for o in obs:
            geo.move(o, self.off, (self.deg, 0, 0))
        return obs


POSE = Pose(case.TILT, AT_PC)


def art(a):
    return prints.artwork(a, tvprints.pictures(), tvprints.SWATCH)


def materials(a):
    g = {"grain": a}
    decals = f"{a}/svi738_decals.png"
    return {n: pl.material(n, c, 0.5) for n, c in prints.SWATCH.items()} | tv.materials(a, decals) | {
        "case": pl.material("case", "#cfcfca", 0.58, normal=0.3, **g),
        "bed": pl.material("bed", "#3a3a3a", 0.6),
        "key": pl.material("key", "#ffffff", 0.45, tex=f"{a}/svi738_keys.png", grain=a, normal=0.06),
        "step": pl.material("step", "#ffffff", 0.45, tex=f"{a}/svi738_keys.png", grain=a, normal=0.06),  # partly under the caps: not in their planar AO map
        "steel": pl.material("steel", "#c4c5c4", 0.34, 0.9),
        "under": pl.material("under", "#ffffff", 0.55, tex=f"{a}/svi738_under.png", blend=True),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=decals, blend=True),
        "plate": pl.material("plate", "#ffffff", 0.45, tex=decals),
        "screen": pl.material("screen", "#1a2420", 0.12),
        "tube": pl.material("tube", "#2b3030", 0.12),
    }


def far_machine(m):
    k, hw = m["case"], case.HW
    top = case.deck
    out = []
    prof = [(0, 26), (0, top(0) - 2.5), (3, top(3)), (case.YF - 0.5, top(case.YF)), (case.YF - 0.5, case.LEDGE), (case.YR, case.LEDGE), (case.YR, case.REAR_TOP), (296, case.REAR_TOP), (300, 52), (300, 28.4),
            (case.PANEL, 28.4), (case.PANEL, 0), (case.SKIRT, 0), (case.FOLD, case.FLAT)]  # fmt: skip
    out.append(geo.prism("f", prof, "x", -hw, hw, k))
    for s in (-1, 1):
        out.append(geo.box("f", (3.5, 19.6, 28.6), (s * (hw - 1.75), 285.8, 0), k, 0))
        out.append(geo.box("f", (7.6, 22, 45), (s * 177.8, 265, -26), k, 0))
        out.append(geo.box("f", (1.4, case.YR - case.YF, 41), (s * 186.9, 202, 18.5), k, 0))
    out.append(geo.box("f", (363, 28, 13), (0, 267, -39.5), k, 0))
    U = prints.U
    for r, y in enumerate(prints.ROWS):
        x0, x1 = (2.5, 13.5) if r == 5 else (0, 14.75)
        w, cx = (x1 - x0) * U, prints.X0 + (x0 + x1) / 2 * U
        out.append(geo.loft("f", [geo.xy(geo.rrect(w - i, 18.4 - i, 0.1, 1, cx, y), lambda x, yy, z=z: top(yy) + z) for i, z in ((0, -1), (6, 5.4))], k, False))
    out.append(geo.loft("f", [geo.xy(geo.rrect(37.8 - i, 78.6 - i, 0.1, 1, 144.2, 76.8), lambda x, yy, z=z: top(yy) + z) for i, z in ((0, -1), (1, 4.3))], k, False))
    return out


def far_adaptor(m):
    w, d, h = ports.ADAPTOR
    return [geo.loft("f", [geo.xy(geo.rrect(w - i, d - i, 4, 1), z) for i, z in ((0, 1), (0, h - 3), (6, h))], m["psu"])]


def bay(y0, y1, z0, z1, x=170.0):
    """Largest upright box inside a slab of the leaning machine."""
    c = {(y, z): POSE((0, y, z)) for y in (y0, y1) for z in (z0, z1)}
    ya, yb = max(c[y0, z0][1], c[y0, z1][1]), min(c[y1, z0][1], c[y1, z1][1])
    return ((AT_PC[0] - x, ya, c[y1, z0][2]), (AT_PC[0] + x, yb, c[y0, z1][2]))


def build(a, arts):
    m = materials(a)
    top = case.upper(m, arts)
    base = case.lower(m, arts)
    keys = [*case.bed(m), *case.cursor(m, arts), *case.keycaps(m, arts)]
    for g in (top, base, keys):
        POSE.parts(g)
    screen, glass, _ = tv.television(m, arts)
    place([*screen, glass], AT_TV)
    psu = place(ports.adaptor(m, arts), AT_PSU)
    wires = ports.leads(m, POSE, AT_TV, AT_PSU)
    for g in (top, base, keys, screen, psu, wires):
        swatch(g, arts["swatch"], m["plate"])

    def far():
        return [*POSE.parts(far_machine(m)), *place(tv.far(m), AT_TV), *place(far_adaptor(m), AT_PSU)]

    lift = tuple(150 * v for v in (0, -POSE.s, POSE.c))
    pivot = POSE((0, 150, 38))
    return {
        "controls": live.controls(top, base, keys, POSE) | tv.programme_lamp(screen, AT_TV),
        "groups": {"system": base, "keys": [], "monitor": screen, "psu": psu, "cables": wires},
        "glass": glass,
        "ground": paint(m["case"]),
        "far": far,
        "noao": ("cables",),
        "far_size": 2048,  # else the parting line breaks into dashes
        "ao_size": {"system": (2048, 2048), "keys": (2048, 1024), "monitor": (1024, 1024), "psu": (512, 512)},
        "planar": {"keys": ("key",)},
        "panels": {
            "panel_top": {"of": "system", "parts": top, "pivot": pivot, "move": lift, "order": 1},
            "panel_keys": {"of": "keys", "parts": keys, "pivot": pivot, "move": lift, "order": 1},
        },
        "bays": {"front": bay(50, 98, 6, 31), "keys": bay(98, 144, 6, 34), "middle": bay(152, 204, 6, 54), "rear": bay(204, 250, 6, 54)},
    }


from machines.svi738_open import open_art, open_kit  # noqa: E402,F401
