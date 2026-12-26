"""The lamp panels of the CM-5: 2048 red lamps on each cabinet, in rows of 16 on four boards (cm5.sources.md, "Lamps").

Sixteen nodes light them all, `lamp_led_0` to `lamp_led_15`. A row belongs to a band of four rows; even bands run one way and odd bands
the other. The lamp in column c of row r belongs to node (s * c + PHASE[r]) mod 16, where s is the way of its band. So each node lights one
lamp in every row, a set S of nodes shows S in every row at a place of its own, and S + 1 is the same picture moved one lamp on: to the
right in one band, to the left in the next. That is the machine's interleaved pattern, on every board alike.

A lamp is one flat square behind a sheet with a hole for each lamp ("clear", drawn last): the hole gives it its round shape, and the sheet
thins out round the hole, so that a lit lamp has a glow."""

import geo
from machines import cm5_layout as lay
from machines.cm5_shape import mesh

NODES = 16
LIT = "#ff2418"
PHASE = (
    0,
    5,
    11,
    3,
    9,
    14,
    6,
    1,
    12,
    7,
    2,
    10,
    4,
    15,
    8,
    13,
    6,
    11,
    0,
    9,
    3,
    13,
    5,
    15,
    10,
    1,
    7,
    12,
    2,
    8,
    14,
    4,
)  # ESTIMATE: any order


def node(row, col):
    way = 1 if (row // 4) % 2 else -1
    return (way * col + PHASE[row]) % NODES


def cell(y, z, x):
    """Fills the room of one lamp, seen from the right end."""
    a, b = lay.PITCH_Y / 2 - 0.1, lay.PITCH_Z / 2 - 0.1
    return [(x, y - a, z - b), (x, y + a, z - b), (x, y + a, z + b), (x, y - a, z + b)]


def build(m, cabinets):
    """(objects of the group, controls). `cabinets`: numbers of the cabinets that have a panel."""
    cells = [[] for _ in range(NODES)]
    x = lay.BOARD_X + 2.0
    boards = []
    for i in cabinets:
        ox, oy, _ = lay.origin(i)
        for b in range(lay.BOARDS):
            for r in range(lay.ROWS):
                for c in range(lay.COLS):
                    y, z = lay.lamp_at(b, r, c)
                    cells[node(r, c)].append([(px + ox, py + oy, pz) for px, py, pz in cell(y, z, x)])
        q = [(lay.BOARD_X + 1, y, z) for y, z in ((277, 520), (492, 520), (492, 1830), (277, 1830))]
        boards.append(mesh("board", [[(px + ox, py + oy, pz) for px, py, pz in q]], m["void"]))
    lamps = [mesh(f"led_{k}", t, m["lens"]) for k, t in enumerate(cells)]
    at = (0, 0, 1174)
    controls = {f"lamp_led_{k}": {"of": "leds", "parts": [ob], "at": at, "on": LIT} for k, ob in enumerate(lamps)}
    return [*boards, *lamps], controls


def sheets(mat, rects, i):
    """The printed boards with their holes, and the pane of the window in front of them."""
    ox, oy, _ = lay.origin(i)
    y0, y1 = lay.BOARD_Y
    right, up = (0, 1, 0), (0, 0, 1)
    out = []
    for b in range(lay.BOARDS):
        z = lay.GRID_Z + lay.BOARD_H * (b + 0.5)
        out.append(
            geo.decal(
                "mask",
                y1 - y0,
                lay.BOARD_H,
                (lay.BOARD_X + 3 + ox, (y0 + y1) / 2 + oy, z),
                right,
                up,
                mat,
                rects["board"],
            )
        )
    a, b, c, d = lay.WINDOW
    out.append(
        geo.decal(
            "pane",
            b - a - 1,
            d - c - 1,
            (lay.WINDOW_X - 5 + ox, (a + b) / 2 + oy, (c + d) / 2),
            right,
            up,
            mat,
            rects["pane"],
        )
    )
    return out
