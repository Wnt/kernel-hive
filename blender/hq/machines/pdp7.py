"""DEC PDP-7 (Digital Equipment Corporation, 1964): the basic machine of three bays with its operator console, photoelectric tape reader, tape
punch, table and Teletype Model 33 KSR, as on DEC's own photograph, which also shows two DECtape Transport Type 555 units. Colours after the machine
at the University of Oslo. Origin on the floor in the middle of the middle bay, on the front plane of the outer bays; front -Y. Sizes and
what is left out: pdp7.sources.md. The node `paper` is what the Teletype types: the hall lays the paper of the station's picture on it.

How it opens:
1. panel_front_*, panel_rear_*: the leaves of the doors swing out on their outer edges.
2. panel_end_left, _right: the end panels move 160 mm sideways (ESTIMATE).
3. panel_punch: the ribbed cover of the punch swings to the left; panel_lower and panel_kick come forward (ESTIMATE).
4. panel_tty: the lid of the teleprinter lifts off.
The lamps and the switches that can be thrown: pdp7_live.py. In the closed model the bays are empty. The version that comes apart (pdp7_open.py) shows the left bay with its logic, core memory and
power supplies.
"""

import commodore as cbm
import geo
import pipeline as pl
from machines import paint
from machines import pdp7_art as print_art
from machines import pdp7_cabinet as cabinet
from machines import pdp7_far as distant
from machines import pdp7_front as front
from machines import pdp7_inside_art as inside_print
from machines import pdp7_layout as lay
from machines import pdp7_live as live
from machines import pdp7_open as opened
from machines import pdp7_teletype as teletype

try:
    import bpy
except ImportError:
    bpy = None


def art(a):
    return print_art.artwork(a)


def open_art(a):
    return {"inside": inside_print.draw(a)}


def open_kit(a, arts):
    return opened.open_kit(a, arts, build)


def materials(a):
    m = {
        "blue": pl.material("p7_blue", "#4e6f83", 0.5, normal=0.5, grain=a),
        "print": pl.material("p7_print", "#ffffff", 0.45, tex=f"{a}/pdp7_print.png", shine=f"{a}/pdp7_shine.png"),
    }
    m["paper"] = pl.material("paper", "#f0e8d0", 0.85)
    for n, (c, rough, _) in print_art.FLAT.items():  # stand-ins: swatch() turns them all into `print`
        m[n] = pl.material(n, c, rough)
    return m


def build(a, arts):
    m = materials(a)
    fixed = cabinet.frame(m) + cabinet.blank(m)
    panels = cabinet.doors(m)

    desk = [geo.move(ob, lay.CON_TOP, (-lay.SLOPE, 0, 0)) for ob in front.console(m, arts)]
    desk += front.reader(m, arts)
    cover, name = front.punch(m, arts)
    desk += name
    desk += front.dectape(m, arts, (0.7, 0.35, 0.8, 0.2), lay.STRIP0, lay.FACE)
    desk += [geo.move(ob, (lay.BAY, 0, 0)) for ob in front.dectape(m, arts, (None, 0.8, None, 0.8), lay.RTAPE1, 0)]
    desk += [geo.move(ob, (-lay.BAY, -5, lay.HEAD)) for ob in front.indicator(m, arts)]
    x = lay.IN / 2
    panels["panel_punch"] = {
        "of": "front",
        "parts": cover,
        "pivot": (-x, lay.FACE, lay.STRIP1 + 160),
        "axis": (0, 0, 1),
        "deg": -100,
        "order": 1,
    }
    blue, kick = cabinet.lower(m)
    panels["panel_lower"] = {
        "of": "cabinet",
        "parts": [blue],
        "pivot": (0, lay.FACE, 450),
        "move": (0, -260, -60),
        "order": 3,
    }
    panels["panel_kick"] = {
        "of": "cabinet",
        "parts": kick,
        "pivot": (0, lay.FACE, 125),
        "move": (0, -120, 0),
        "order": 2,
    }

    typer, lid = teletype.machine(m, arts)
    typer.append(teletype.cord(m))
    panels["panel_tty"] = {
        "of": "teletype",
        "parts": lid,
        "pivot": teletype.pose((-60, 60, lay.STAND + 160)),
        "move": (0, 0, 180),
        "order": 1,
    }
    top = cabinet.table(m)
    for obs in (fixed, desk, typer, top, *(p["parts"] for p in panels.values())):
        cbm.swatch(obs, arts["flat"], m["print"])
    hx, end = lay.BAY / 2, lay.W / 2 - lay.END
    return {
        "controls": live.controls({"front": desk}),
        "groups": {"cabinet": fixed, "front": desk, "table": top, "teletype": typer}, "panels": panels, "glass": teletype.page(m),
        "bays": {"left": ((-end + 30, 70, 90), (-hx - 30, 620, 1690)), "middle": ((-hx + 30, 70, 90), (hx - 30, 620, 1690)), "right": ((hx + 30, 70, 90), (end - 30, 620, 1690))},
        "ground": paint(m["blue"]), "far": lambda: far(m), "far_size": 2048,
        "ao_size": {"cabinet": (2048, 2048), "front": (2048, 2048), "table": (1024, 1024), "teletype": (1024, 1024)},
    }  # fmt: skip


def far(m):
    """The metal of the printed sheet would bake black, so its metalness goes first."""
    for mat in bpy.data.materials:
        if mat.use_nodes and mat.name.startswith("p7_print"):
            sock = mat.node_tree.nodes["Principled BSDF"].inputs["Metallic"]
            for ln in list(sock.links):
                mat.node_tree.links.remove(ln)
            sock.default_value = 0
    return distant.solids(m["blue"])
