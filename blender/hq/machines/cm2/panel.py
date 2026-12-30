"""Control panel and STOP button in the front channel of the CM-2.

The panel has four blank tiles and four switches, each marked with the letter of a tower; a switch turns on the power of its tower and
has a small red lamp over its knob."""

import geo
from machines.cm2 import layout as lay
from machines.cm2.shape import quads

TILE = 24.0
# letter, x of the tile's left edge, top edge below the top of the plate: the upper four are blank, the lower four carry the switches
TILES = tuple(
    (n, x, y)
    for y0, y1 in ((15, 42), (81, 107.5))
    for n, x, y in (("alpha", 12, y0), ("delta", 38.5, y0), ("beta", 12, y1), ("gamma", 38.5, y1))
)


def control(m, rects):
    """(objects, {letter: lens}). The plate lies in the plane of the fins' front edges."""
    w, h, mid = lay.CONTROL
    y = -lay.FIN_Y
    left, top = -w / 2, mid + h / 2
    out = [geo.box("control", (w, 6, h), (0, y + 2, mid - h / 2), m["cm2_plate"], 0.8, 2)]
    lens = {}
    for i, (n, x, d) in enumerate(TILES):
        cx, cz = left + x + TILE / 2, top - d - TILE / 2
        out.append(geo.box("tile", (TILE, 3, TILE), (cx, y - 2, cz - TILE / 2), m["cm2_tile"], 0.7, 2))
        lx, lz = cx + 8.8, cz + 8.6
        q = [
            (lx - 2.5, y - 3.7, lz - 2.75),
            (lx + 2.5, y - 3.7, lz - 2.75),
            (lx + 2.5, y - 3.7, lz + 2.75),
            (lx - 2.5, y - 3.7, lz + 2.75),
        ]
        out.append(quads("letter", [(q, (0, -1, 0), rects[n])], m["print"]))
        if i < 4:
            continue
        kz = cz - 3.6
        out.append(geo.cylinder("knob", 8.2, y - 7, y - 3, "y", m["cm2_knob"], (cx, kz), 20, 0.6))
        out.append(geo.box("grip", (5.2, 11, 17.5), (cx, y - 12.5, kz - 8), m["cm2_knob"], 1.2, 2))
        out.append(geo.box("mark", (0.9, 0.4, 7), (cx, y - 18.1, kz + 1), m["cm2_steel"], 0))
        lens[n] = geo.cylinder(f"lens_{n}", 1.9, y - 5.0, y - 3.3, "y", m["cm2_lens"], (cx, cz + 9.2), 12, 0.5)
    return out, lens


def stop(m, rects):
    """Plate with a square well and the button in it."""
    w, h, mid = lay.STOP
    y, s = -lay.FIN_Y, 34.0
    side, low = (w - s) / 2, 17.0
    z = mid - h / 2
    p = m["cm2_plate"]
    out = [
        geo.box("stop_plate", (w, 6, low), (0, y + 2, z), p, 0.5, 2),
        geo.box("stop_plate", (w, 6, h - low - s), (0, y + 2, z + low + s), p, 0.5, 2),
        geo.box("stop_plate", (side, 6, s), (-(w - side) / 2, y + 2, z + low), p, 0),
        geo.box("stop_plate", (side, 6, s), ((w - side) / 2, y + 2, z + low), p, 0),
        geo.box("stop_well", (s, 2, s), (0, y + 5, z + low), m["cm2_void"], 0),
        geo.box("stop_button", (30, 6, 30), (0, y + 2.5, z + low + 2), m["cm2_button"], 1.0, 2),
    ]
    a, b, c = 14.0, y - 0.7, z + low + s / 2
    q = [(-a, b, c - a), (a, b, c - a), (a, b, c + a), (-a, b, c + a)]
    return [*out, quads("stop_face", [(q, (0, -1, 0), rects["stop"])], m["print"])]
