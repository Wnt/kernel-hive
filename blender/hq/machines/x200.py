"""Lenovo ThinkPad X200 (2008), open, on its charger: the first notebook of the set. Desk frame: origin on the desk
under the middle of the case, front -Y, millimetres. The display shows the station's own OpenBSD desktop (16:10).

How it is put together, and how it comes apart (the covers are nodes in --case, in the order of a service visit):
  1 panel_battery   both latches aside, the pack slides out to the rear
  2 panel_memory    two screws, the cover drops off the bottom
    panel_hdd       one screw, the cover pulls out of the right-hand side
  3 panel_keyboard  screws from below, the unit slides towards the screen and lifts out with its buttons
  4 panel_palmrest  lifts off the front of the case
The lid is its own group. It turns about the hinge axis kept in the custom properties of the node `lid`
(hinge_pivot, hinge_axis in the desk frame, model metres, y up; lid_close_deg closes it). The screen turns with it.
"""

import math

import geo
import pipeline as pl

from machines import paint
from machines import x200_art as print_art
from machines import x200_case as case
from machines import x200_charger as mains
from machines import x200_keys as keys
from machines import x200_lid as lid
from machines import x200_ports as port

TILT, LIFT = 2.09, 21.55  # the pack and the rear feet lift the back
BRICK = (-322, 268, 0)
BRICK_TURN = 0
SCHUKO = (-502, 96, 252)


def art(a):
    return print_art.artwork(a)


def lamp(a):
    """The lit symbols: the same print, with some light of its own."""
    mat = pl.material("lamp", "#042a02", 0.95, tex=f"{a}/x200_decals.png", blend=True)
    q = mat.node_tree.nodes["Principled BSDF"]
    q.inputs["Emission Color"].default_value = pl.srgb("#06ff02")
    q.inputs["Emission Strength"].default_value = 0.42  # more would bleach to a pale green on the screen
    return mat


def materials(a):
    g = {"grain": a}
    m = {
        "black": pl.material("black", "#2a2b2e", 0.62, normal=0.1, **g),
        "metal": pl.material("metal", "#b9bab8", 0.36, 0.85, normal=0.1, **g),
        "key": pl.material("key", "#ffffff", 0.55, tex=f"{a}/x200_keys.png"),
        "decal": pl.material("decal", "#ffffff", 0.45, tex=f"{a}/x200_decals.png", blend=True),
        "plate": pl.material("plate", "#ffffff", 0.45, tex=f"{a}/x200_plates.png"),
        "screen": pl.material("screen", "#15171a", 0.55),
        "panel": pl.material("panel", "#0d0e10", 0.55),
    }
    m["lamp"] = lamp(a)
    m["steel"], m["print"] = m["metal"], m["plate"]
    for n, c in {**print_art.SWATCH, "label": "#232326"}.items():
        m[n] = pl.material(n, c, 0.5)
    m["black"]["flat"] = [c * 1.0 for c in m["black"]["flat"]]
    return m


def stand(parts):
    """From the machine frame to the desk: tilted onto its feet."""
    for p in parts:
        geo.move(p, (0, 0, LIFT), (TILT, 0, 0))
    return parts


def desk(p):
    a = math.radians(TILT)
    return (p[0], p[1] * math.cos(a) - p[2] * math.sin(a), p[1] * math.sin(a) + p[2] * math.cos(a) + LIFT)


def far_solids(m):
    k = m["black"]
    side = [
        (-96.6, 0),
        (-102, -5),
        (-91, -13.6),
        (-68, -18.2),
        (66, -18.4),
        (74, -23.4),
        (98, -22.9),
        (105, -16),
        (105, 0),
        # a trench under the lid's bar: from higher up the bake would see the bar and print its lettering here
        (104, 0),
        (103.5, -12),
        (92.5, -12),
        (92, 0),
    ]
    base = [
        geo.loft(
            "base",
            [geo.yz([(y * f, z) for y, z in side], x) for x, f in ((-147.5, 0.97), (-144, 1), (144, 1), (147.5, 0.97))],
            k,
        )
    ]
    base.append(geo.box("keys", (287, 129, 0.9), (0.0, 61 - 34.5, -0.6), k, 0))
    base.append(geo.box("keys", (60, 22, 0.9), (-15.9, 61 - 107.6, -0.6), k, 0))
    base.append(geo.box("hump", (74, 69, 5), (-110, 70, -22.6), k, 0))
    for u, v in ((10, 185), (284.4, 184)):
        base.append(geo.box("foot", (9, 22, 5), (*case.UV(u, v), -18.6), k, 0))
    for x in (-128.5, 130.0):
        base.append(geo.box("hinge", (8.6, 7.4, 11.6), (x, 101.2, -1.0), k, 0))
    c = 81 - 81.6
    rings = [
        ((262.4, 164.5), 2.0, c),
        ((264.2, 166.3), 0.6, c),
        ((295, 210), 0.6, 0),
        ((295, 210), 7.5, 0),
        ((290, 205), 10.5, 0),
    ]
    top = [geo.loft("lid", [geo.xz(geo.rrect(w, h, 4.6 if w > 280 else 0.6, 3, 0, z), y) for (w, h), y, z in rings], k)]
    top.append(geo.box("bar", (246, 4, 12.4), (0, 1.1, -105), k, 0))
    top.append(geo.prism("lip", geo.rrect(294.6, 8, (0.1, 4.8, 4.8, 0.1), 3, 0, 101), "y", -1.9, 1.1, k))
    out = stand(base + lid.opened(top))
    b = geo.loft(
        "brick",
        [geo.xy(geo.rrect(mains.L - a, mains.W - a, 4, 1), z) for a, z in ((0, 0), (0, mains.H - 1), (2, mains.H))],
        k,
    )
    out.append(geo.move(b, BRICK, (0, 0, BRICK_TURN)))
    return out + mains.far_lead(m, *ends())


def ends():
    """Where the two leads begin and stop on the desk."""
    p = desk((-147.5 - 34.4, 96.5, -10.5))
    x, y, _ = BRICK
    return p, (x + mains.L / 2 + 3.4, y - 27, mains.H / 2), (x - mains.L / 2 + 3, y, mains.H / 2), SCHUKO


def build(a, arts):
    import commodore as cbm

    m = materials(a)
    body, palm, hump = case.shells(m)
    case.openings(body, palm, hump, m)
    base = [
        body,
        hump,
        *case.bottom(m, arts),
        *case.bay_roof(m, arts),
        *case.hinges(m),
        *port.left_side(m, arts),
        *port.right_side(m, arts),
        *port.front_edge(m),
        *port.hump_slots(m),
    ]
    rest = [palm, *case.deck(m, arts)]
    memory, disk = case.memory_cover(m, arts), case.hdd_cover(m)
    pack = case.battery(m, arts)
    board = keys.unit(m, arts)
    top, glass = lid.display(m, arts)
    lid.opened([*top, glass])
    for group in (base, rest, memory, disk, pack, board, top):
        cbm.swatch(group, arts["swatch"] | {"label": arts["swatch"]["trayc"]}, m["plate"])
        stand(group)
    stand([glass])
    pivot = desk(lid.HINGE)
    top[0]["hinge_pivot"] = [0.0, round(pivot[2] / 1000, 5), round(-pivot[1] / 1000, 5)]
    top[0]["hinge_axis"] = [1.0, 0.0, 0.0]
    top[0]["lid_close_deg"] = lid.OPEN
    # charger: brick on the desk, leads in their own group so that they never darken the sockets
    brick = mains.brick(m, arts)
    for p in brick:
        geo.move(p, BRICK, (0, 0, BRICK_TURN))
    seat = mains.plug(m, (-147.5, 96.5, -10.5), (-1, 0, 0))[0]
    stand(seat)
    cords = [*seat, *mains.leads(m, *ends())[0]]
    for group in (brick, cords):
        cbm.swatch(group, arts["swatch"] | {"label": arts["swatch"]["trayc"]}, m["plate"])
    return {
        "groups": {"base": [*base], "lid": top, "keyboard": [], "battery": [], "charger": brick, "cables": cords},
        "glass": glass, "ground": paint(m["black"]), "far": lambda: far_solids(m), "far_extra": lambda: stand(lid.opened([geo.join(lid.lamps(m, arts, -1.0, lid.BACK + 0.25), "lamps")])), "noao": (), "far_cables": True, "far_size": 1536,
        "ao_size": {"base": (2048, 2048), "lid": (2048, 1024), "keyboard": (2048, 1024), "battery": (1024, 512), "charger": (512, 512), "cables": (512, 512)},
        "planar": {"keyboard": ("key",)},
        "panels": {
            "panel_battery": {"of": "battery", "parts": pack, "pivot": desk((32, 86, -13)), "move": (0, 130, 4), "order": 1},
            "panel_memory": {"of": "base", "parts": memory, "pivot": desk((-18, -23, -18)), "move": (0, -40, -70), "order": 2},
            "panel_hdd": {"of": "base", "parts": disk, "pivot": desk((146, 22, -11)), "move": (70, 0, 0), "order": 2},
            "panel_keyboard": {"of": "keyboard", "parts": board, "pivot": desk((0, 20, -3)), "move": (0, -70, 120), "order": 3},
            "panel_palmrest": {"of": "base", "parts": rest, "pivot": desk((0, -65, -2)), "move": (0, -160, 40), "order": 4},
        },
        "bays": {"base": ((-125, -78, 8.0), (125, 56, 12.2))},
    }  # fmt: skip


from machines.x200_open import open_art, open_kit  # noqa: E402,F401
