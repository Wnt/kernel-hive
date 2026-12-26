"""Silicon Graphics Onyx in its rack, introduced 1993; here the later "ONYX 10000" with InfiniteReality graphics, one photographed rack.

Modelled alone: the 21 inch monitor, keyboard and mouse that SGI sold with it are named in onyx.sources.md but not
made, so there is no `screen` and no `glass`. Desk frame: origin on the floor under the middle, front -Y, millimetres.

Size 690 x 1580 x 1220 mm MEASURED (SGI's owner's guide). Front SCALED from one photo of a real rack with its camera solved
on that size; behind the doors SCALED from photos of the same rack; outside of the rear door from SGI's drawings only.

How it comes apart, in this order:
  1 panel_door_upper      turns 110 degrees on its left edge
  2 panel_door_lower      likewise; the purple band and the system controller behind it go with it
  3 panel_rear_door       turns 110 degrees on its edge at the viewer's left, seen from the rear
  4 panel_side_*          eight side covers, each straight out 250 mm
  5 panel_top             lifts 200 mm
  6 panel_cage1_cover     folds down 88 degrees at the front
  7 panel_cage2_io, panel_cage3_cover   fold down 88 degrees at the rear, each on its own hinge
  8 panel_scsi_1, _2      slide 500 mm forward out of the rack
  9 panel_power           slides 500 mm forward
  10 panel_graphics_io, panel_main_io, panel_remote_control   slide 120 mm out at the rear
"""

import commodore as cbm
import geo
import pipeline as pl

from machines import onyx_art as print_art
from machines import onyx_case as case
from machines import onyx_door as door
from machines import onyx_front as front
from machines import onyx_live as live
from machines import onyx_rear as rear
from machines import paint, place

AT = (0, -610, 0)


def art(a):
    return print_art.artwork(a)


def materials(a):
    dec = {"tex": f"{a}/onyx_decals.png", "blend": True}
    m = {
        "plastic": pl.material("plastic", "#a8a4a2", 0.5, speck=f"{a}/onyx_paint.png", grain=a, normal=0.7),
        "zinc": pl.material("zinc", "#d6dadd", 0.3, 0.58, speck=f"{a}/onyx_zinc.png"),
        # the same sheet at the rear, which always lies in the shade of its door: lighter, or it would look like grey paint
        "zinc_rear": pl.material("zinc_rear", "#fcfdfe", 0.34, 0.34, speck=f"{a}/onyx_zinc.png"),
        "plate": pl.material("plate", "#f8f6f0", 0.36, 0.3, speck=f"{a}/onyx_zinc.png"),
        "chromate": pl.material("chromate", "#c4bb98", 0.4, 0.34, speck=f"{a}/onyx_zinc.png"),
        "grey": pl.material("grey", "#a3a7a1", 0.55),
        "meshz": pl.material("meshz", "#c8cac8", 0.45, 0.3, speck=f"{a}/onyx_mesh.png"),
        "meshk": pl.material("meshk", "#3a3a3b", 0.6, speck=f"{a}/onyx_mesh.png"),
        "steel": pl.material("steel", "#c6c6c2", 0.3, 0.85),
        "alu": pl.material("alu", "#c2c1bf", 0.5, 0.4),
        "gold": pl.material("gold", "#b98f4c", 0.35, 0.8),
        "white": pl.material("white", "#dcdad2", 0.5),
        "foam": pl.material("foam", "#3a3a39", 0.95),
        "black": pl.material("black", "#101011", 0.6),
        "edge": pl.material("edge", "#5c5e60", 0.6),
        "box": pl.material("box", "#a9aaa8", 0.42, 0.2),
        "red": pl.material("red", "#9c2a26", 0.45),
        "lcd": pl.material("lcd", "#36271f", 0.12),
        "print": pl.material("print", "#ffffff", 0.5, tex=f"{a}/onyx_prints.png"),
        "decal": pl.material("decal", "#ffffff", 0.45, **dec),
    }
    # what a print lies on in the far version: pipeline.material takes the mean of a speck tile with its alpha, far too light for a dark one
    for k, flat in (("plastic", (0.0135, 0.0128, 0.0125)), ("meshk", (0.012, 0.012, 0.012))):
        m[k]["flat"] = flat
    for k in ("lcd", "box", "foam"):  # the shade baked behind the rear door, or in the window, would leave them black
        m[k]["noao"] = 1
    for old, new in (("paint", "plastic"), ("dark", "black"), ("copper", "gold"), ("ivory", "white")):
        m[old] = m[new]
    return m


def case_outline():
    """Plan of a door for the far version: corners cut in two steps."""
    from machines.onyx_shape import outline

    return outline(0, 140, 2)


def far_solids(m):
    for q in geo.bpy.data.materials:  # polished metal bakes dark and spotted in the far version
        if q.name.startswith(("steel", "zinc", "chromate")):
            q.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.0
    p = m["plastic"]
    w = 2 * case.W
    solid = [(945, 994.5), (1178, 1408.5), (1494, 1575), (25, 94), (581, 797)]
    for tops, h in ((door.UP_TOPS[0], 0), (door.UP_TOPS[1], 0), (door.LOW, 16)):
        edges = sorted((t + h - 16.5, t + h) for t in tops)
        solid += [(a[1], b[0]) for a, b in zip(edges, edges[1:])]
    out = [geo.prism("f", case_outline(), "z", a, b, p) for a, b in solid]
    out += [geo.box("f", (w - 26, 126, b - a), (0, 77, a), p, 0) for a, b in ((990, 1182), (1405, 1498), (90, 585))]
    out.append(geo.box("f", (684, 107, 150), (0, 86.6, 796), p, 0))
    out += [geo.box("f", (w, 1028, 1375), (0, 664, 205), p, 0), geo.box("f", (w, 946, 187), (0, 623, 18), p, 0), geo.box("f", (486, 82, 44), (0, 1137, 18), p, 0),
            geo.box("f", (120, 23, 114), (120, 1107.5, 74), p, 0), *(geo.box("f", (102, 82, 187), (s * 294, 1137, 18), p, 0) for s in (-1, 1)), geo.box("f", (w, 42, 1367), (0, 1199, 205), p, 0)]
    return place(out, AT)


def build(a, arts, fold=True):
    """`fold`: small plain parts sample a patch of the printed sheet; the opened machine has a sheet of its own for them."""
    m = materials(a)
    up, low, back = live.tag("door_upper", *door.upper(m, arts)), live.tag("door_lower", *door.lower(m, arts)), live.tag("door_rear", *case.rear_door(m))
    low = [*low, *live.controller(m, arts)]
    left, right, top = case.skins(m, -1), case.skins(m, 1), case.top(m)
    c1 = front.cage1(m, arts)
    s1, s2, power = front.scsi(m, arts, 1, 550, 730), front.scsi(m, arts, 2, 360, 540), front.power(m, arts)
    c2 = rear.cover(m, arts, "cage2_io", 749, 1155) + rear.inserts(m, arts) + rear.cage2_ports(m, arts)
    c3 = rear.cover(m, arts, "cage3_cover", 201, 604)
    sheet, gfx, main, remote = rear.main_panels(m, arts)
    fixed = case.frame(m) + case.fills(m) + front.blower(m, arts)
    fixed += rear.upper(m, arts) + rear.inlet(m, arts) + sheet
    hung = front.hinges(m) + rear.hinges(m)  # the frame halves: they stay, and keep the group alive when every door is a control
    for parts in (up, low, back, hung, *left, *right, top, c1, s1, s2, power, c2, c3, gfx, main, remote, fixed):
        place(parts, AT)
        if fold:  # a lamp keeps its own material: the hall lights it
            cbm.swatch([o for o in parts if not str(o.get("control", "")).startswith("lamp_")], arts["patch"], m["print"])
    y = AT[1]
    up_axis, x_axis = {"axis": (0, 0, 1)}, {"axis": (1, 0, 0)}
    panels = {
        "panel_door_upper": {"of": "doors", "parts": up, "pivot": (-342, y + 144.5, 1260), **up_axis, "deg": -110, "order": 1},
        "panel_door_lower": {"of": "doors", "parts": low, "pivot": (-342, y + 144.5, 480), **up_axis, "deg": -110, "order": 2},
        "panel_rear_door": {"of": "doors", "parts": back, "pivot": (343, y + 1182, 880), **up_axis, "deg": -110, "order": 3},
        "panel_top": {"of": "system", "parts": top, "pivot": (0, 0, 1577), "move": (0, 0, 200), "order": 5},
        "panel_cage1_cover": {"of": "system", "parts": c1, "pivot": (0, y + 147, 747), **x_axis, "deg": 88, "order": 6},
        "panel_cage2_io": {"of": "system", "parts": c2, "pivot": (0, y + rear.Y - 1, 747), **x_axis, "deg": -88, "order": 7},
        "panel_cage3_cover": {"of": "system", "parts": c3, "pivot": (0, y + rear.Y - 1, 199), **x_axis, "deg": -88, "order": 7},
        "panel_graphics_io": {"of": "system", "parts": gfx, "pivot": (60, y + rear.Y, 708), "move": (0, 120, 0), "order": 7},
        "panel_main_io": {"of": "system", "parts": main, "pivot": (60, y + rear.Y, 645), "move": (0, 120, 0), "order": 7},
        "panel_remote_control": {"of": "system", "parts": remote, "pivot": (-154, y + rear.Y, 668), "move": (0, 120, 0), "order": 7},
        "panel_scsi_1": {"of": "system", "parts": s1, "pivot": (0, y + 150, 640), "move": (0, -500, 0), "order": 8},
        "panel_scsi_2": {"of": "system", "parts": s2, "pivot": (0, y + 150, 450), "move": (0, -500, 0), "order": 8},
        "panel_power": {"of": "system", "parts": power, "pivot": (0, y + 150, 170), "move": (0, -500, 0), "order": 9},
    }
    for name, side, s in (("left", left, -1), ("right", right, 1)):
        for i, parts in enumerate(side, 1):
            panels[f"panel_side_{name}_{i}"] = {"of": "system", "parts": parts, "pivot": (s * 335, 0, sum(case.SEAMS[i - 1 : i + 1]) / 2), "move": (s * 250, 0, 0), "order": 4}
    return {
        "groups": {"doors": hung, "system": fixed},
        "ground": paint(m["black"]), "far": lambda: far_solids(m), "noao": (), "far_size": 2048,
        "ao_size": {"doors": (2048, 2048), "system": (2048, 2048)},
        "panels": panels,
        "controls": live.controls(AT, [*up, *low, *back], power),
        "bays": {"cage1": ((-215, y + 190, 755), (215, y + 640, 1150)), "cage2": ((-215, y + 660, 755), (215, y + 1095, 1150)), "cage3": ((-215, y + 660, 210), (215, y + 1095, 595))},
    }  # fmt: skip


from machines.onyx_open import open_art, open_kit  # noqa: E402, F401
