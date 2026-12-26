"""The lamps of the CM-2: 512 red LEDs behind each of the eight doors, one for every processor chip (cm2.sources.md, "Lamps").

Sixteen nodes light them all: `lamp_leds_front_0` to `_7` and `lamp_leds_rear_0` to `_7`. Every eight neighbouring LEDs of a board belong to
the eight nodes of their side in a shuffled order, so each node holds 64 LEDs of every door, evenly but without a visible order, and any four
of the eight show the machine's own picture: half of the LEDs lit at random. Nodes that change every 100 to 250 ms at random make it play.

An LED is a flat cell on the door, as dark as the door while it is off; the smoked glass before it ("clear", drawn last) is clear in a round
spot and lets a halo through around it."""

import random

import geo
from machines import cm2_art as prints
from machines import cm2_layout as lay
from machines.cm2_shape import quads

NODES = 8
RED = "#ff2a20"
CELL_Y, GLASS_Y = 0.5, 2.6  # before the door, mm


def groups(seed):
    """Number of the node of each LED of a door, by (board, row)."""
    rnd = random.Random(seed)
    out = {}
    for c in range(lay.COLS):
        for r0 in range(0, lay.ROWS, NODES):
            order = list(range(NODES))
            rnd.shuffle(order)
            out |= {(c, r0 + i): n for i, n in enumerate(order)}
    return out


def cells(m, side):
    """The LEDs of the four doors of the front (side -1) or the rear, one mesh a node."""
    faces = [[] for _ in range(NODES)]
    y = side * (lay.FACE + CELL_Y)
    a, b = lay.SLOT / 2, lay.STEP / 2
    for sx in (-1, 1):
        for cube in (0, 1):
            node = groups(f"{side} {sx} {cube}")
            for (c, r), n in node.items():
                x, z = sx * lay.board_x(c), lay.lamp_z(cube, r)
                faces[n].append(
                    ([(x - a, y, z - b), (x + a, y, z - b), (x + a, y, z + b), (x - a, y, z + b)], (0, side, 0))
                )
    word = "front" if side < 0 else "rear"
    return {f"lamp_leds_{word}_{n}": quads(f"leds_{word}_{n}", f, m["door"]) for n, f in enumerate(faces)}


def glass(m):
    """The smoked glass before the sixteen blocks."""
    w, h = prints.block_size()
    out = []
    for side in (-1, 1):
        for sx in (-1, 1):
            for cube in (0, 1):
                for c in (0, 8):
                    x = sx * (lay.board_x(c) + 3.5 * lay.SLOT)
                    z = lay.lamp_z(cube, 0) - lay.STEP * (lay.ROWS - 1) / 2
                    at = (x, side * (lay.FACE + GLASS_Y), z)
                    out.append(geo.decal("smoke", w, h, at, (-side, 0, 0), (0, 0, 1), m["clear"], (0, 0, 1, 1)))
    return geo.join(out, "clear")


def controls(leds, lenses):
    """The kit's "controls"."""
    out = {}
    for n, ob in leds.items():
        out[n] = {"of": "panel", "parts": [ob], "at": (0, (-1 if "front" in n else 1) * lay.FACE, 860), "on": RED}
    for n, ob in lenses.items():
        co = [v.co for v in ob.data.vertices]
        at = tuple((min(c[k] for c in co) + max(c[k] for c in co)) / 2 for k in range(3))
        out[f"lamp_{n}_power"] = {"of": "panel", "parts": [ob], "at": at, "on": RED}
    return out
