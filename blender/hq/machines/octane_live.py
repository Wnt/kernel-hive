"""What works on the Silicon Graphics Octane (docs/lab/HQ-LIVE-PARTS.md): the light bar, the front door with the arm that carries
it, and the lock lamps of the keyboard. Sources: octane.sources.md, "Lamps and parts that open".

The drawing code marks the objects of a control with `tag`. The real door and its arm swing out together; the hall opens one
part at a click, so the arm is a part of its own behind the door.
"""

import geo

from machines import octane_front as front
from machines import octane_shape as s
from machines.ibm_live import gather, tag

LOCK = "#d9f23a"  # yellow-green, off a lit Num Lock of the same keyboard
GLOW = (-8.0, 62.0)  # middle of the light and how far it reaches along the bar
DOOR_PIVOT = (137.0, -250.0, 200.0)

LOCKS = {f"lamp_{n}": {"on": LOCK} for n in ("num", "caps", "scroll")}
PARTS = {
    "lamp_power": {"on": "#ffdca6", "red": "#ff2447"},
    **LOCKS,
    "door_front": {"name": "Front door", "open": {"move": (20, -6, 0), "axis": (0, 0, 1), "deg": 72, "time": 0.9}},
    "door_arm": {"name": "Arm of the door", "open": {"axis": (0, 0, 1), "deg": 155, "time": 0.7}, "behind": "door_front"},
}


def glow(m):
    """The part of the bar that one sees lit: it is brightest before the light module and runs out thin to both sides. Dark,
    each piece has the colour of what it lies on: the dark edge, the bright lines along it, the clear top."""
    mid, reach = GLOW
    b, n = s.BAR, 5
    xs = [mid + reach * i / n for i in range(-n, n + 1)]
    high = [1.13 * (1 - (abs(i) / n) ** 1.6) for i in range(-n, n + 1)]

    def strip(name, low, top, lift, mat):
        rows = [[(x, s.main(x, b) + lift, b + side * z) for x, z in zip(xs, row, strict=True)] for side, row in (low, top)]
        faces = [geo.face(name, [rows[0][i], rows[0][i + 1], rows[1][i + 1], rows[1][i]], (0, -1, 0), mat) for i in range(2 * n) if max(high[i], high[i + 1]) > 0.75 or name == "light_edge"]
        return geo.join(faces, name)

    edge = strip("light_edge", (-1, [min(h, 0.75) for h in high]), (1, [min(h, 0.75) for h in high]), 0.47, m["bar"])
    lines = [strip("light_line", (q, [0.75] * len(xs)), (q, [max(h, 0.75) for h in high]), 0.27, m["clear"]) for q in (-1, 1)]
    z = b + 1.105
    near = [(x, s.main(x, b) + 1.7, z) for x in (mid - 17, mid - 8, mid, mid + 8, mid + 17)]
    far = [(x, s.main(x, b) + 1.7 + front.ledge(x) * k, z) for x, k in ((mid + 11, 0.32), (mid + 4, 0.5), (mid - 4, 0.5), (mid - 11, 0.32))]
    top = geo.face("light_top", near + far, (0, 0, 1), m["clear"])
    return tag("lamp_power", edge, *lines, top)


def controls(at, machine, keyboard):
    """`at`: where the machine stands on the desk."""
    hinges = {"door_front": DOOR_PIVOT, "door_arm": (*front.ARM_PIVOT, 300.0)}
    hinges = {n: tuple(a + b for a, b in zip(p, at, strict=True)) for n, p in hinges.items()}
    return gather({"octane": machine, "keyboard": keyboard}, PARTS, hinges)
