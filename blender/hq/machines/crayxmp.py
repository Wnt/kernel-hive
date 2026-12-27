"""CRAY X-MP/48 (Cray Research, 1984), the mainframe that stands in the EPFL in Lausanne: twelve columns on an arc of 270 degrees, blue and
yellow, one column and one power wedge under clear covers. Origin on the floor on the axis of the C, front -Y (the clear wedge is left of
the middle), opening to the rear. Sizes: crayxmp.sources.md. There is no screen.

How it opens (no picture shows the way each part is held: directions are ESTIMATES):
1. panel_door_1 .. _12 (not 6, the clear one, which stays): each outer door comes straight out, 220 mm.
2. panel_inner_1 .. _12: the flat yellow sheets inside the C leave their black frames, 95 mm toward the axis.
3. panel_lid_1 .. _5: the seat of a bench wedge lifts a little and slides 420 mm out; panel_front_1 .. _5: its front cover then follows
   under it, 200 mm.
4. panel_end_left, _right: the folded cover of an end cabinet comes off into the opening, 140 mm.
The clear covers are not panels: they are one mesh of their own that both versions draw last. Columns and wedges are empty, but for the shown ones.
"""

import commodore as cbm
import geo
import pipeline as pl
from machines import crayxmp_art as print_art
from machines import crayxmp_bench as bench
from machines import crayxmp_far as distant
from machines import crayxmp_inside_art as inside_art
from machines import crayxmp_layout as lay
from machines import crayxmp_live as live
from machines import crayxmp_tower as tower
from machines import crayxmp_wedge as wedge
from machines import paint

try:
    import bpy
except ImportError:
    bpy = None


def art(a):
    return print_art.artwork(a)


def materials(a):
    m = {
        "blue": pl.material("cx_blue", "#4a86d2", 0.55, normal=0.5, grain=a),
        "yellow": pl.material("cx_yellow", "#edba08", 0.55, normal=0.5, grain=a),
        "vinyl": pl.material("cx_vinyl", "#427dc4", 0.4, normal=0.6, grain=a),
        "print": pl.material("cx_print", "#ffffff", 0.45, tex=f"{a}/crayxmp_print.png", shine=f"{a}/crayxmp_shine.png"),
    }
    for n, (c, rough, _) in print_art.FLAT.items():  # stand-ins: swatch() turns them all into `print`
        m[n] = pl.material(n, c, rough)
    clear = pl.material("cx_clear", "#8ea0a8", 0.05)
    clear.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.15
    clear.blend_method = "BLEND"
    m["clear"] = clear
    return m


def out_by(phi, d):
    x, y = lay.polar(d, phi)
    return (x, y, 0)


def build(a, arts):
    m = materials(a)
    fixed, panels = [], {}
    for i, c in enumerate(lay.COLS):
        phi = lay.phi(i)
        body = tower.turn(tower.door(m, {"B": "blue", "Y": "yellow"}.get(c)), phi)
        if c == "O":
            fixed += body + tower.turn(tower.open_column(m, arts), phi)
        else:
            panels[f"panel_door_{i + 1}"] = {"of": "tower", "parts": body, "pivot": (*lay.polar(lay.CHORD, phi), 1200), "move": out_by(phi, 220), "order": 1}
        frame, sheet = tower.inner_panel(m)
        fixed += tower.turn(frame, phi)
        body = tower.turn([sheet], phi)
        panels[f"panel_inner_{i + 1}"] = {"of": "tower", "parts": body, "pivot": (*lay.polar(lay.CHORD_IN, phi), 1200), "move": out_by(phi, -95), "order": 2}
        fixed += tower.turn(tower.roof(m), phi)
        fixed += tower.turn([geo.box("kick", (2 * lay.HALF_IN + 1.6, 4, lay.DOOR[0] - 2), (0, -lay.CHORD_IN - 3, 0), m["cx_black"], 0)], phi)
    for i in range(13):
        fixed += tower.turn([tower.web(m)], -135 + lay.STEP * i)
    for s, name in ((-1, "left"), (1, "right")):
        cover, rest = tower.end_cabinet(m, arts, s)
        fixed += rest
        n = tower.end_face(s)[2]
        o = tower.on_end(s, 230, 1200)
        panels[f"panel_end_{name}"] = {"of": "tower", "parts": cover, "pivot": o, "move": (n.x * 140, n.y * 140, 0), "order": 1}
    seats, k = [], 0
    for phi in (-112.5, -67.5, -22.5, 22.5, 67.5, 112.5):
        if phi == lay.WEDGE:
            continue
        k += 1
        seats += tower.turn(bench.case(m), phi)
        for name, ob, move, order in (("lid", bench.lid(m), (*out_by(phi, 420)[:2], 12), 2), ("front", bench.front(m), out_by(phi, 200), 3)):
            panels[f"panel_{name}_{k}"] = {"of": "bench", "parts": tower.turn([ob], phi), "pivot": (*lay.polar(1200, phi), 300), "move": move, "order": order}
    for s in (-1, 1):
        seats += bench.end_cover(m, s)
    power = wedge.shell(m) + wedge.supplies(m, arts) + wedge.plumbing(m) + wedge.manifold(m) + wedge.terminals(m) + wedge.rims(m)
    tower.turn(wedge.fit(power), lay.WEDGE)
    wires = [o for o in power if o.name.split(".")[0] in ("capillary", "w")]  # too thin for a shade map
    wires += [o for o in fixed if o.name.split(".")[0] in ("cords", "wires")]
    power, fixed = ([o for o in obs if o not in wires] for obs in (power, fixed))
    for obs in (fixed, seats, power, wires, *(p["parts"] for p in panels.values())):
        cbm.swatch(obs, arts["flat"], m["print"])
    panes = tower.turn(wedge.fit(wedge.clear(m["clear"])), lay.WEDGE) + tower.turn([tower.skin(m["clear"], 3, name="pane")], lay.phi(lay.OPEN))
    glass = geo.join(panes, "clear")
    glass.hide_render = True  # must neither shade nor hide what lies behind it in the bakes
    return {
        "groups": {"tower": fixed, "bench": seats, "wedge": power, "wires": wires}, "noao": ("wires",), "glass": glass, "panels": panels, "controls": live.controls(panels["panel_end_right"]["parts"]),
        "bays": {"column": ((470, 15, 500), (690, 150, 1900)), "bench": ((820, 20, 40), (1180, 300, 380))},
        "ground": paint(m["cx_frame"]), "far": lambda: far(m), "far_size": 2048,
        "ao_size": {"tower": (2048, 2048), "bench": (1024, 1024), "wedge": (1024, 1024)},
    }  # fmt: skip


def open_art(a):
    return inside_art.artwork(a)


def open_kit(a, arts):
    """The version that comes apart: crayxmp_open.py."""
    from machines import crayxmp_open

    return crayxmp_open.build(a, arts, materials(a))


def far(m):
    """The metal of the printed sheet would bake black, so its metalness goes first."""
    for mat in bpy.data.materials:
        if mat.use_nodes and mat.name.startswith("cx_print"):
            sock = mat.node_tree.nodes["Principled BSDF"].inputs["Metallic"]
            for ln in list(sock.links):
                mat.node_tree.links.remove(ln)
            sock.default_value = 0
    return distant.solids(m["cx_frame"])
