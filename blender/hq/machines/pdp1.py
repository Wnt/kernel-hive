"""DEC PDP-1 (Digital Equipment Corporation, 1959), as the restored machine stands in the Computer History Museum: the main frame of four
bays with the console at its end, the console typewriter on its table, the Type 30 display with light pen on the table that holds its
electronics. Built in the frame of pdp1_layout and shifted at the end. Sizes: pdp1.sources.md. The tube is dark: the picture comes from the station.
The lamps, all dark, and the switches that can be thrown: pdp1_live.py.

How the closed model's panels open (how they are held is an ESTIMATE unless said). The opened versions with their insides:
pdp1_inside.py for the computer, pdp1_display_inside.py for the display table.
1. panel_door_left_1 .. _8, panel_door_right_1 .. _8: double doors of the four bays, hinged at the bay posts (manual F17, figures 2-3, 2-4).
2. panel_header, panel_punch_left, panel_punch_right, panel_low: sheets of the console end come straight out, 180 mm.
   The tape rack comes with the left punch sheet. Tape reader, operator panel and shelf stay.
3. panel_end: the sheet of the far end, 180 mm.
4. panel_table_left, _right, _rear: the sheets of the display's electronics under its table, 160 mm.
5. panel_hood: the upper half of the display's hood lifts off at right angles to its seam; panel_hood_rear: the sheet that closes the rear.
"""

import commodore as cbm
import pipeline as pl
from machines import paint, place
from machines import pdp1_art as print_art
from machines import pdp1_console as con
from machines import pdp1_desk as desk
from machines import pdp1_far as distant
from machines import pdp1_frame as frame
from machines import pdp1_layout as lay
from machines import pdp1_live as live
from machines import pdp1_typewriter as tw

try:
    import bpy
except ImportError:
    bpy = None


def art(a):
    return print_art.artwork(a)


def materials(a):
    m = {
        "blue": pl.material("pd_blue", "#4a6b88", 0.5, normal=0.35, grain=a),
        "cream": pl.material("pd_cream", "#c9bfa6", 0.6, normal=1.0, grain=a),
        "hood": pl.material("pd_hood", "#cfc8b3", 0.62, normal=1.0, grain=a),
        "face": pl.material("pd_face", "#42668a", 0.55, normal=1.0, grain=a),
        "tw": pl.material("pd_tw", "#5a7485", 0.36, normal=0.3, grain=a),
        "screen": pl.material("screen", "#747f60", 0.12),
        "tube": pl.material("pd_tube", "#747f60", 0.12),
        "print": pl.material("pd_print", "#ffffff", 0.45, tex=f"{a}/pdp1_print.png", shine=f"{a}/pdp1_shine.png"),
    }
    m["paper"] = pl.material("paper", "#e9e7de", 0.85)
    for n, (c, rough, _) in print_art.FLAT.items():  # stand-ins: swatch() turns them all into `print`
        m[n] = pl.material(n, c, rough)
    return m


def out(of, parts, pivot, move, order=1):
    return {"of": of, "parts": parts, "pivot": pivot, "move": move, "order": order}


def build(a, arts):
    m = materials(a)
    W = lay.W
    panels = frame.doors(m)
    end, end_fixed = frame.far_end(m)
    body = frame.shell(m) + end_fixed + frame.dark(m)
    panels["panel_end"] = out("frame", end, (0, lay.L, 900), (0, 180, 0))
    left, right, chute = con.punch(m)
    blue, foot = con.low_panels(m)
    front = chute + foot + con.reader(m, arts) + con.operator_panel(m, arts) + con.shelf(m)
    front.append(con.cream(m, "op_back", -W + lay.LIP + 0.8, W - lay.LIP - 0.8, lay.SHELF[3] + 7, lay.S3 - 3))
    for z in (lay.S1, lay.S2, lay.S3, lay.SHELF[3] + 0.5):
        front += con.seam(m, z)
    panels["panel_header"] = out("console", con.header(m, arts), (0, 0, 1680), (0, -180, 0))
    panels["panel_punch_left"] = out("console", left + con.rack(m, arts), (0, 0, 1450), (0, -180, 0))
    panels["panel_punch_right"] = out("console", right, (280, 0, 1450), (0, -180, 0))
    panels["panel_low"] = out("console", blue, (0, 0, 420), (0, -180, 0))
    tables, more = desk.display_table(m, arts)
    tables += desk.typewriter_table(m)
    panels |= more
    crt, glass, more = desk.display(m, arts)
    panels |= more
    lead, pen = desk.pen(m)
    typewriter = place(tw.build(m, arts), lay.TYPE["at"], lay.TYPE["rz"])
    page = typed(m)
    groups = {
        "frame": body,
        "console": front,
        "desk": tables,
        "typewriter": typewriter,
        "display": crt + pen,
        "cables": desk.cables(m) + lead,
    }
    for obs in (*groups.values(), *(p["parts"] for p in panels.values())):
        cbm.swatch(obs, arts["flat"], m["print"])
        place(obs, lay.SHIFT)
    place([glass], lay.SHIFT)
    s = lay.SHIFT
    for p in panels.values():
        p["pivot"] = tuple(a + b for a, b in zip(p["pivot"], s, strict=True))
    bays = {f"bay_{i}": ((-270, 80 + 504 * i, 110), (270, 510 + 504 * i, 1690)) for i in range(4)}
    x, y = lay.DTABLE["at"]
    bays["electronics"] = ((x + 100, y + 195, 270), (x + 1170, y + 780, 610))
    bays = {k: tuple(tuple(a + b for a, b in zip(c, s, strict=True)) for c in v) for k, v in bays.items()}
    slope = (0.0, lay.B[0] - lay.A[0], lay.B[1] - lay.A[1])
    parts = [o for p in panels.values() if p["of"] == "console" for o in p["parts"]]
    return {
        "controls": live.controls({"console": [*groups["console"], *parts]}, slope),
        "groups": groups, "glass": glass, "pages": [page], "panels": panels, "bays": bays, "ground": paint(m["blue"]), "far": lambda: far(m), "far_extra": lambda: far_paper(m), "far_size": 2048,
        "ao_size": {"frame": (2048, 2048), "console": (2048, 2048), "desk": (1024, 1024), "typewriter": (1024, 1024), "display": (1024, 1024)},
    }  # fmt: skip


def far(m):
    """The metal of the printed sheet would bake black, so its metalness goes first."""
    for mat in bpy.data.materials:
        if mat.use_nodes and mat.name.startswith("pd_print"):
            sock = mat.node_tree.nodes["Principled BSDF"].inputs["Metallic"]
            for ln in list(sock.links):
                mat.node_tree.links.remove(ln)
            sock.default_value = 0
    return place(distant.solids(m["blue"]), lay.SHIFT)


def typed(m):
    """The typed page in its place."""
    return place(place([tw.page(m)], lay.TYPE["at"], lay.TYPE["rz"]), lay.SHIFT)[0]


def far_paper(m):
    """The typed page is a surface of its own from afar too: the hall lays the station's paper on it by its name."""
    for name in (bpy.data.objects, bpy.data.meshes):
        if near := name.get("paper"):
            near.name = "paper_near"  # still there for the bake
    return [typed(m)]


def open_art(a):
    from machines import pdp1_inside_art

    return pdp1_inside_art.artwork(a)


def open_kit(a, arts):
    from machines import pdp1_inside

    return pdp1_inside.open_kit(a, arts)
