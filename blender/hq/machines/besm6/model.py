"""BESM-6 (Lebedev Institute of Precision Mechanics and Computer Engineering; SAM works, Moscow, 1967): the main part as the Science Museum
in London shows it. Four cabinets on an arc, from the left BRUS (buffer registers), UU (control), AU (arithmetic), UVU (external units), each
with a desk of its own. Origin on the floor, front -Y. Sizes and sources: sources.md. There is no screen.

How it opens (no photo shows how the sheets are held: directions are ESTIMATES):
1. panel_side_<n>l / r: a dark side sheet lifts 20 mm out of its frame. 2. panel_low_<n>l / r: the sheets under a desk come 90 mm forward.
3. panel_door_<n>l / r: rear doors on hinges at the outer posts, 100 degrees. The cabinets are empty below and behind the cards.
"""

import math

import commodore as cbm
import geo
import pipeline as pl
from machines.besm6 import art as print_art
from machines.besm6 import cabinet
from machines.besm6 import desk
from machines.besm6 import far as distant
from machines.besm6 import layout as lay
from machines.besm6 import live
from machines import paint, place

try:
    import bpy
except ImportError:
    bpy = None


def art(a):
    return print_art.artwork(a)


def open_art(a):
    from machines.besm6 import inside_art as besm6_inside_art

    return besm6_inside_art.artwork(a)


def open_kit(a, arts):
    from machines.besm6 import open as besm6_open

    return besm6_open.open_kit(a, arts, materials(a), at, turned)


def materials(a):
    m = {
        "pale": pl.material("bm_paint", print_art.FLAT["bm_pale"][0], 0.5, normal=0.35, grain=a),
        "grey": pl.material("bm_sheet", print_art.FLAT["bm_grey"][0], 0.55, normal=0.35, grain=a),
        "print": pl.material("bm_print", "#ffffff", 0.5, tex=f"{a}/besm6_print.png", shine=f"{a}/besm6_shine.png"),
        "decal": pl.material("bm_decal", "#ffffff", 0.5, tex=f"{a}/besm6_decal.png", blend=True),
    }
    for n, (c, rough, _) in print_art.FLAT.items():  # stand-ins: swatch() turns them all into `print`
        m[n] = pl.material(n, c, rough)
    clear = pl.material("bm_clear", "#93a09c", 0.04)
    clear.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.1
    clear.blend_method = "BLEND"
    m["clear"] = clear
    return m


def turned(i, v):
    """A direction in the frame of cabinet i, on the floor plan."""
    a = math.radians(lay.PLACES[i][2])
    return (v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a), v[2])


def at(i, p):
    x, y, _ = lay.PLACES[i]
    q = turned(i, p)
    return (x + q[0], y + q[1], p[2])


def build(a, arts):
    m = materials(a)
    flat = arts["flat"]
    body, room, cards, desks, small, words, panes, panels, bays = [], [], [], [], [], [], [], {}, {}
    loose = {}
    caps = desk.caps(m, arts, loose)
    marks = desk.decals(m, arts)
    for i, (x, y, turn) in enumerate(lay.PLACES):

        def put(parts, x=x, y=y, turn=turn):
            return place(parts, (x, y, 0), turn)

        body += put(cabinet.frame(m) + cabinet.backing(m) + cabinet.roof(m, flat))
        inside, ends = cabinet.window(m, arts, i)
        room += put(inside)
        cards += put(ends)
        panes += put(cabinet.panes(m["clear"]))
        desks += put([*desk.shell(m, i), *desk.board(m, i, arts["wood"], flat), *desk.handles(m, i)])
        more = [caps[i], desk.screws(m, i, flat)]
        if i == 1:
            more.append(desk.control_knobs(m, flat))
        if i == 3:
            desks += put(desk.meters(m, flat))
        small += put(more)
        words += put([o for d, o in marks if d == i])
        for s, name, side, low, door in zip((-1, 1), "lr", cabinet.sides(m), cabinet.fronts(m), cabinet.doors(m), strict=True):
            n = f"{i + 1}{name}"
            panels[f"panel_side_{n}"] = {"of": "body", "parts": put([side]), "pivot": at(i, (s * 625, 240, 950)), "move": turned(i, (s * 20, 0, 0)), "order": 1}
            panels[f"panel_low_{n}"] = {"of": "body", "parts": put([low]), "pivot": at(i, (s * 290, 9, 350)), "move": turned(i, (0, -90, 0)), "order": 1}
            panels[f"panel_door_{n}"] = {"of": "body", "parts": put(door), "pivot": at(i, (s * 582, lay.D - 6, 950)), "axis": (0, 0, 1), "deg": s * -100, "order": 1}

    def stand(i, parts):
        x, y, turn = lay.PLACES[i]
        return place(parts, (x, y, 0), turn)

    controls = live.lamps(m, arts, stand, at)
    out = desk.AXIS[2]  # out of the panel of a desk
    names = dict(live.KEYS.values())
    for n, (i, ob, p) in loose.items():
        about = {"on": live.CLEAR} if n == "lamp_power" else {"press": turned(i, tuple(-live.PRESS * c for c in out)), "name": names[n]}
        controls[n] = {"of": "small", "parts": stand(i, [ob]), "at": at(i, p), **about}
    for d in controls.values():
        (cards if d["of"] == "cards" else small).extend(d["parts"])
    for i in (1, 2):  # boxes along the axes of the room, so they are smaller than the cabinets
        c = at(i, (0, 240, 0))
        bays[f"cabinet_{i + 1}"] = ((c[0] - 330, c[1] - 60, 100), (c[0] + 330, c[1] + 60, 900))
    for i in (0, 3):
        c = at(i, (0, 240, 0))
        bays[f"cabinet_{i + 1}"] = ((c[0] - 60, c[1] - 330, 100), (c[0] + 60, c[1] + 330, 900))
    for obs in (body, room, cards, desks, small, *(p["parts"] for p in panels.values())):
        cbm.swatch(obs, flat, m["print"])
    glass = geo.join(panes, "clear")
    glass.hide_render = True  # must neither shade nor hide what lies behind it in the bakes
    return {
        "groups": {"body": body, "room": room, "cards": cards, "desk": desks, "small": small, "words": words}, "noao": ("cards", "small", "words"),
        "glass": glass, "panels": panels, "controls": controls, "bays": bays, "ground": paint(m["pale"]), "far": lambda: far(m, flat), "far_size": 3072,
        "ao_size": {"body": (2048, 2048), "room": (1024, 1024), "desk": (2048, 2048)},
    }  # fmt: skip


def far(m, flat):
    """Metal would bake black, so the metalness of the printed sheet goes first."""
    sock = m["print"].node_tree.nodes["Principled BSDF"].inputs["Metallic"]
    for ln in list(sock.links):
        m["print"].node_tree.links.remove(ln)
    sock.default_value = 0
    for ob in bpy.data.objects:  # Blender crashes when it bakes from 540 single faces; the same dark lens is drawn on the card behind each
        if ob.name.startswith("lamp_") and ob.name != "lamp_power":
            ob.data.clear_geometry()
    distant.close_gaps(bpy.data.objects["room"], flat["bm_void"])
    return distant.solids(m["bm_pale"])
