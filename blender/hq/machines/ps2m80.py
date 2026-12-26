"""IBM Personal System/2 Model 80, type 8580-071 (1987): the floor-standing tower alone, on its turned-out feet.
80386 at 16 MHz, 2 MB, 70 MB ESDI disk, two 1.44 MB diskette drives, red power switch.

Table, display, keyboard and mouse are units of their own (table_ps2m80, set_ps2m80), so there is no `screen` here.
Desk frame: origin on the floor under the middle, front -Y, millimetres. 597 x 165 x 483 mm MEASURED (Technical
Reference), front, sides and rear SCALED from photos of one real machine with solved cameras: ps2m80.sources.md.
"""

import commodore as cbm
import geo
import pipeline as pl

from machines import paint, place
from machines import ps2m80_art as print_art
from machines import ps2m80_case as case
from machines import ps2m80_front as front
from machines import ps2m80_live as live
from machines import ps2m80_rear as rear
from machines.ps2m80_layout import AT, FLOOR, INNER, RECESS, D, H, W


def art(a):
    return print_art.artwork(a)


def materials(a):
    g = {"grain": a}
    plates = f"{a}/ps2m80_plates.png"
    m = {
        "pearl": pl.material("pearl", "#c5c0af", 0.62, normal=0.55, **g),
        "shell": pl.material("shell", "#b9b4a4", 0.65),
        "rust": pl.material("rust", "#875d52", 0.6, normal=0.3, **g),
        "steel": pl.material("steel", "#c6c7c4", 0.3, 0.9),
        "plated": pl.material("plated", "#77747a", 0.34, 0.75),
        "gold": pl.material("gold", "#b7995a", 0.35, 0.8),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=f"{a}/ps2m80_decals.png", blend=True),
        "plate": pl.material("plate", "#ffffff", 0.45, tex=plates),
    }
    m["print"] = m["plate"]
    for n, c in print_art.SWATCH.items():  # all end up in `plate`, see cbm.swatch
        m[n] = pl.material(n, c, 0.45)
    return m


def pieces(m, arts):
    """The machine's parts by the piece they belong to, in the machine frame."""
    body = case.shell(m)
    out = {
        "case": body,
        "rear": rear.openings(m, body[0])
        + rear.inlet(m)
        + rear.connectors(m, arts)
        + rear.labels(m, arts)
        + rear.moulded(m, arts),
    }
    out["slots"] = rear.ribs(m) + [p for n in range(1, 9) if n != rear.CARD_SLOT for p in rear.slot_cover(m, n)]
    out["display_card"] = rear.card_bracket(m, arts)
    out["handle"] = case.handle(m)
    out["feet"] = case.foot(m, True) + case.foot(m, False)
    out["cover"] = case.cover(m, arts)
    out["panel"] = front.panel(m, arts) + front.plain_front(m, arts)
    out["label"] = front.type_window(m, arts)
    parts, lamps, paddle = front.switch_unit(m, arts)
    out["switch"] = parts + lamps + paddle
    out["fills"] = rear.darkness(m) + [case.block("fill_dark", (6, 159), (20, 21), (8, 156), m["void"])]
    # behind the joints round the clip-in fronts
    out["fills"] += [
        case.block("fill_dark", x, (16.2, 17), z, m["void"])
        for x, z in (
            ((19, 143.5), (200, 372)),
            ((134.5, 143.5), (372, 554)),
            ((19, 29.5), (372, 554)),
            ((29.5, 134.5), (493.5, 501.5)),
            ((79, 96), (501.5, 554)),
            ((29.5, 134.5), (549, 554)),
            ((29.5, 134.5), (430, 435)),
        )
    ]
    for i in (0, 1):
        parts, lamp = front.drive_front(m, arts, i)
        out[f"front{i}"] = parts
        out[f"drive{i}"] = lamp + front.eject(m, arts, i)
        out["fills"] += front.slot_room(m, i)
    return out


def far_solids(mat):
    """Case, recess of the front, feet: the far view of the shut machine."""
    (a, b, z0, z1), (c, d, z2, z3) = RECESS, INNER
    ob = geo.box("f", (W, D, H), (W / 2, D / 2, 0), mat, 0)
    geo.cut(
        ob,
        [
            geo.loft(
                "s",
                [
                    geo.xz([(a, z0), (b, z0), (b, z1), (a, z1)], -0.01),
                    geo.xz([(c, z2), (d, z2), (d, z3), (c, z3)], FLOOR),
                ],
                None,
            )
        ],
        mat,
    )
    out = [ob]
    for u, x0, x1 in (
        (front.SWITCH, front.LEFT, front.RIGHT),
        *((q, front.LEFT, front.RIGHT) for q in front.lay.DRIVES),
    ):
        out.append(geo.prism("f", [(FLOOR + 1, u[0]), (front.HOOD, u[1]), (FLOOR + 1, u[1])], "x", x0, x1, mat))
    return place(out + case.foot({"pearl": mat}, True, True) + case.foot({"pearl": mat}, False, True), AT)


def build(a, arts):
    m = materials(a)
    parts = [p for group in pieces(m, arts).values() for p in group]
    place(parts, AT)
    cbm.swatch(parts, arts["swatch8"], m["plate"])
    return {
        "groups": {"system": parts}, "controls": live.controls({"system": parts}, AT),
        "ground": paint(m["pearl"]), "far": lambda: far_solids(m["pearl"]), "noao": (), "far_size": 2048,
        "ao_size": {"system": (4096, 4096)},
    }  # fmt: skip


from machines.ps2m80_open import open_art, open_kit  # noqa: E402, F401
