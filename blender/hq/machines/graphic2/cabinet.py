"""GRAPHIC-2 console, the bay: frame, end panels, doors, roof, casters and the panels of the front."""

import geo
from machines.graphic2 import layout as lay
from machines.pdp7.cabinet import caster, pan
from machines.pdp7.front import printed, screw, slab, turned

X, HX = lay.W / 2, lay.HX


def sides(s, a, b):
    """a..b from the middle outwards, on side s, as (low x, high x)."""
    return (a, b) if s > 0 else (-b, -a)


def doors(m):
    """Two leaves at the rear, hinged at the outer sides, and the end panels."""
    out = {}
    g, z0, z1 = 2.0, lay.DOOR0, lay.H - 14
    for a, b, side, hinge in ((-HX + g, -g, "l", -HX + g), (g, HX - g, "r", HX - g)):
        out[f"panel_rear_{side}"] = {
            "of": "cabinet",
            "parts": [pan(f"door_{side}", a, b, z0, z1, lay.D, -20, m["blue"])],
            "pivot": (hinge, lay.D, (z0 + z1) / 2),
            "axis": (0, 0, 1),
            "deg": 100 if side == "l" else -100,
            "order": 1,
        }
    for s, n in ((-1, "left"), (1, "right")):
        ob = slab("end", *sides(s, HX + 2, X), lay.MID + 10, lay.D - 9, lay.SKIRT + 6, lay.H - 9, m["blue"], 1.2, 2)
        out[f"panel_end_{n}"] = {
            "of": "cabinet",
            "parts": [ob],
            "pivot": (s * X, lay.D / 2, 900),
            "move": (s * 160, 0, 0),
            "order": 2,
        }
    return out


def louvres(m):
    """Roof with the slots through which the fan blows out."""
    out = [slab("roof", -X, X, lay.MID, lay.D, lay.H - 8, lay.H, m["p7_edge"], 1.5, 2)]
    for x in (-105, 105):
        for k in range(9):
            y = lay.D - 330 + k * 26
            prof = [(y - 9, lay.H - 0.4), (y + 5, lay.H + 5), (y + 9, lay.H + 5), (y + 9, lay.H - 0.4)]
            out.append(geo.prism("louvre", prof, "x", x - 82, x + 82, m["p7_edge"], 0))
            out.append(slab("slot", x - 80, x + 80, y + 9, y + 9.4, lay.H, lay.H + 4, m["p7_void"]))
    return out


def frame(m):
    """Everything that stays: posts, rails, side plates, floor, roof, casters, pads."""
    out = louvres(m)
    for s in (-1, 1):
        a, b = sides(s, HX - lay.SIDE + 1, HX - 1)
        out.append(slab("side_plate", a, b, lay.MID, 30, lay.KICK0 - 4, lay.H - 8, m["p7_alu"]))
        a, b = sides(s, HX - lay.SIDE, HX)
        out.append(slab("edge", a, b, lay.MID - 1, lay.MID + 14, lay.KICK0 - 4, lay.H - 8, m["p7_edge"], 2.0, 2))
        a, b = sides(s, HX, X)
        for y0, y1 in ((lay.MID, lay.MID + 10), (lay.D - 9, lay.D)):
            out.append(slab("end_edge", a, b, y0, y1, lay.SKIRT, lay.H - 8, m["p7_edge"], 2.0, 2))
        out.append(slab("end_rail", a, b, lay.MID + 10, lay.D - 9, lay.SKIRT, lay.SKIRT + 6, m["p7_edge"]))
        a, b = sides(s, HX - 26, HX - 0.5)
        for y in (24, lay.D - 62):
            out.append(slab("post", a, b, y, y + 38, lay.SKIRT + 14, lay.H - 8, m["blue"]))
        for y, turn in ((125, 24 * s), (563, 180 - 20 * s)):
            out += caster(m, s * 160, y, turn)
        # screw pad that keeps the bay from tipping over the table
        x, y = s * 190, lay.MID + 46
        out.append(geo.cylinder("pad", 24, 0, 9, "z", m["p7_rubber"], (x, y), 20, 1.5))
        out.append(geo.cylinder("pad_screw", 7, 8, 60, "z", m["p7_steel"], (x, y), 10))
        out.append(geo.cylinder("pad_nut", 13, 38, 47, "z", m["p7_steel"], (x, y), 6))
    for y in (24, lay.D - 62):
        out.append(slab("head_rail", -HX + 26, HX - 26, y, y + 38, lay.H - 46, lay.H - 8, m["p7_steel"]))
    out.append(slab("floor", -HX, HX, 4, lay.D - 4, lay.SKIRT + 6, lay.SKIRT + 14, m["p7_dark"]))
    out.append(slab("plinth", -HX + 4, HX - 4, lay.MID + 24, lay.D - 34, 58, lay.SKIRT + 6, m["p7_void"]))
    out.append(slab("sill_rear", -HX, HX, lay.D - 24, lay.D, lay.SKIRT, lay.DOOR0 - 4, m["p7_edge"], 1.2, 2))
    for z in (lay.SKIRT + 14, lay.H - 60):
        out.append(slab("catch", -24, 24, lay.D - 26, lay.D - 22, z, z + 16, m["p7_steel"], 0.6, 1))
    x = lay.IN / 2 - 0.5
    out.append(slab("apron", -x, x, lay.FACE, lay.FACE + 12, lay.LOW1 + 1, lay.TABLE - 2, m["p7_black"]))
    out.append(slab("fill_shelf", -x, x, lay.FACE + 12, 20, lay.TABLE - 8, lay.TABLE - 2, m["p7_black"]))
    # the closed bay is empty: dark sheets behind the tube plate
    out.append(slab("fill_back", -x, x, 60, 62, lay.TABLE - 8, lay.RECESS1 + 10, m["p7_void"]))
    out.append(slab("fill_floor", -x, x, 20, 60, lay.TABLE - 8, lay.TABLE - 6, m["p7_void"]))
    out.append(slab("fill_top", -x, x, lay.FACE + 12, 60, lay.RECESS1 + 8, lay.RECESS1 + 10, m["p7_void"]))
    return out


def panels(m, arts):
    """Dark panels over and under the desk, and the bright kick plate."""
    x, y = lay.IN / 2 - 1, lay.FACE
    up = [pan("upper", -x, x, lay.STRIP1 + 2, lay.UP1, y, 18, m["g2_charcoal"])]
    printed(up[0], m["print"], arts["ribs"], -x, x, lay.STRIP1 + 2, lay.UP1)
    low = [pan("lower", -x, x, lay.KICK1 + 3, lay.LOW1, y, 18, m["g2_charcoal"])]
    for i in (-1, 0, 1):
        for z in (lay.LOW1 - 34, lay.LOW1 - 62):
            low.append(slab("slot", i * 118 - 45, i * 118 + 45, y - 0.4, y, z, z + 7, m["p7_void"]))
            low.append(
                geo.prism(
                    "lip",
                    [(y, z + 7), (y, z + 14), (y - 5, z + 8), (y - 5, z + 7)],
                    "x",
                    i * 118 - 46,
                    i * 118 + 46,
                    m["g2_charcoal"],
                )
            )
    kick = [pan("kick", -x, x, lay.KICK0, lay.KICK1, y, 18, m["p7_kick"])]
    kick += [screw(m, s * (x - 14), z, y, 3.4) for s in (-1, 1) for z in (lay.KICK0 + 16, lay.KICK1 - 16)]
    made = {}
    for n, parts, z, by, order in (
        ("upper", up, 1480, (0, -160, 0), 1),
        ("lower", low, 410, (0, -300, -60), 2),
        ("kick", kick, 125, (0, -120, 0), 1),
    ):
        made[f"panel_{n}"] = {"of": "cabinet", "parts": parts, "pivot": (0, y, z), "move": by, "order": order}
    return made


def table(m):
    """The table and the bars on which it slides out of the bay."""
    y0, z = lay.T0, lay.TABLE
    w = lay.TW / 2
    out = [
        slab("table_top", -w, w, y0, y0 + lay.TD, z - lay.THICK, z, m["p7_white"], 1.6, 2),
        slab("table_seam", -w - 0.3, w + 0.3, y0 - 0.3, y0 + lay.TD - 2, z - 4.2, z - 3.4, m["g2_charcoal"]),
    ]
    for s in (-1, 1):
        x = s * 205
        out.append(
            slab(
                "table_bar",
                x - 13,
                x + 13,
                y0 + 60,
                lay.FACE - 0.5,
                z - lay.THICK - 20,
                z - lay.THICK,
                m["p7_black"],
                1.0,
                1,
            )
        )
        for y in (y0 + 90, y0 + 300):
            ob = turned("table_screw", [(4.6, 0), (4.6, -1.2), (2.4, -2.2)], m["p7_steel"], 0, 0, 10)
            out.append(geo.move(ob, (x, y, z - lay.THICK - 20), (90, 0, 0)))
    return out
