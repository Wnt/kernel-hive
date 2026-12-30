"""What stands in the two frames: the processor nodes, the switch, the power unit and their cables. `on(key)` gives the sheet a piece
goes on, `aim(rear)` the same aimed at its frame from the front or from behind: the closed machine has one for all, the version that comes apart one for each part."""

import math

from geo import Matrix

from machines.deepblue import layout as lay

F = lay.FACE


def stub(s, x, y, z, r, a, b, col, axis="y", n=8):
    """Short round piece along an axis from a to b, closed at a only: the far end sits in something."""
    old = s.m
    s.m = old @ Matrix.Translation({"y": (x, 0, z), "x": (0, y, z), "z": (x, y, 0)}[axis])
    put = {"y": lambda c, q, d: (q, d, c), "x": lambda c, q, d: (d, c, q), "z": lambda c, q, d: (c, q, d)}[axis]
    k = [
        s._add([put(r * math.cos(math.tau * i / n), r * math.sin(math.tau * i / n), d) for i in range(n)])
        for d in (a, b)
    ]
    up = a < b
    for i in range(n):
        j = (i + 1) % n
        q = [k[0] + i, k[0] + j, k[1] + j, k[1] + i]
        s.poly(q if up else q[::-1], col)
    cap = [k[0] + i for i in range(n)]
    s.poly(cap[::-1] if up else cap, col)
    s.m = old


def thin(aim, x, z, right, body=True):
    """Thin node, face in front and connectors behind; x is the middle of its face."""
    s = aim(False)
    w, h = lay.THIN
    s.front(x - w / 2, x + w / 2, z, z + h, -F, "thin_r" if right else "thin_l")
    s.sides(x - w / 2, x + w / 2, -F, -F + 2, z, z + h, "zinc2")
    s.handle(x, z + lay.HANDLE[1], z + lay.HANDLE[2], -F)
    q = x + (44 if right else 60)
    stub(s, q, 0, z + 135, 6.3, -F - 7, -F, "bright", "y", 10)  # knob at the breaker
    stub(s, q, 0, z + 135, 4.6, -F - 13, -F - 7, "bright", "y", 8)
    bx, by, _ = lay.BODY
    c = x + (-8 if right else 8)
    d1 = lay.DEEP - lay.BACK
    if body:
        s.sides(c - bx / 2, c + bx / 2, -F + 2, d1 - 1, z + 6, z + 6 + by, "zinc")
    aim(True).front(-c - bx / 2, -c + bx / 2, z + 6, z + 6 + by, lay.BACK, "thin_back")


def wide(aim, z, body=True):
    s = aim(False)
    w, h = lay.PANEL
    s.front(-w / 2, w / 2, z, z + h, -F, "wide")
    s.sides(-w / 2, w / 2, -F, -F + 2, z, z + h, "zinc2")
    for x in lay.WIDE_HANDLES:
        s.handle(x, z + lay.HANDLE[1], z + lay.HANDLE[2], -F)
    s.block(-249, -240, -F - 5, -F, z + 38, z + 46, "cord2")
    bx, by, _ = lay.WIDE_BODY
    if body:
        s.sides(-bx / 2, bx / 2, -F + 2, lay.DEEP - lay.BACK - 1, z + 3, z + 3 + by, "zinc")
    aim(True).front(-bx / 2, bx / 2, z + 3, z + 3 + by, lay.BACK, "wide_back")


def switch(aim, shell):
    s = aim(False)
    w, h = lay.SWITCH
    z = lay.SWITCH_Z
    s.front(-w / 2, w / 2, z, z + h, -F, "switch")
    s.sides(-w / 2, w / 2, -F, -F + 2, z, z + h, "zinc2")
    for x in (-w / 2 + 28, w / 2 - 18):
        s.handle(x, z + 18, z + h - 18, -F, 26, 4)
    shell(False).sides(-286, 286, -F + 2, lay.DEEP - 121, z + 2, z + h - 2, "zinc")
    shell(True).front(-w / 2, w / 2, z, z + h, 120, "switch_back")


def power(aim, body=True, without=()):
    s = aim(False)
    w, h = lay.POWER
    z = lay.POWER_Z
    if body:
        s.sides(-w / 2, w / 2, 24, lay.DEEP - 61, z, z + h, "zinc")
    x = -w / 2
    for i in (*without, None):  # the picture in strips, round the modules that are drawn elsewhere
        e = w / 2 if i is None else -w / 2 + 12 + 142 * i
        s.front(x, e, z, z + h, 24, s.bit("power", (x / w + 0.5, 0, e / w + 0.5, 1)))
        if i is not None:
            for a, b in ((0, 8), (h - 8, h)):
                s.front(e, e + 138, z + a, z + b, 24, s.bit("power", (e / w + 0.5, a / h, (e + 138) / w + 0.5, b / h)))
            x = e + 138
    aim(True).front(-w / 2, w / 2, z, z + h, 60, "power_back")


def cables(sheet, frame, apart=None):
    """Behind: the grey lead of each node to the switch, its 48 volt lead and supervisor lead to the power unit, the coaxial Ethernet that
    runs from node to node, and the mains cord. Their ends follow IBM's drawings, their ways are ESTIMATE. The cords of the slot `apart` lie outside all
    others, so that they come off."""
    d = lay.BACK
    top = lay.SWITCH_Z + 60
    for k, (slot, kind, x, z) in enumerate(lay.nodes(frame)):
        s = sheet(f"cord_{slot}").face(frame, True)
        left = -x < 0 or kind == "wide" and k % 2
        side = -1 if left else 1
        if kind == "thin":
            c = -x + (8 if x > 0 else -8)
            sw, pw, e = c - 45, c - 107, c + 112
        else:
            sw, pw, e = -20, 40, 218
        n = k % 8
        run = side * (276 + 5 * (n % 4))
        out = 40 if slot == apart else d - 62 - 7 * (n // 4) - 4 * (n % 4)
        low = 40 if slot == apart else d - 40
        edge = 288 if slot == apart else 299
        q = 18 if slot == apart else 36
        s.cord([(sw, d, z + 62), (sw, d - 42, z + 60), (sw + side * 30, d - 62, z + 26), (run, out - 8, z - 26), (run, out, max(z - 130, 560)), (run, out, 556),
                (side * (30 + 15 * k), out + 4, top - 14), (side * (18 + 14 * k), 100, top - 18), (side * (18 + 14 * k), 118, top - 18)], 5, "cord2", 6, 3)  # fmt: skip
        s.cord([(pw, d, z + 22), (pw, d - 30, z + 18), (pw - 10, d - 44, z - 2), (-edge, low - 6 * (k // 8), z - 40), (5 * (k % 4) - edge, low - 6 * (k // 4), 440),
                (-290, q, 320), (-240 + 19 * (k % 11), q - 2, lay.POWER_Z + 70), (-240 + 19 * (k % 11), 58, lay.POWER_Z + 60)], 4, "cord", 6, 3)  # fmt: skip
        sheet("cables").face(frame, True).block(e - 9, e + 9, d - 34, d, z + 16, z + 34, "white")
    s = sheet("cables").face(frame, True)
    pts = []
    for i, z in enumerate(lay.ROWS):
        a = -190 if i % 2 else 250
        b = 250 if i % 2 else -190
        pts += [(a, d - 18, z + 42), ((a + b) / 2, d - 14, z + 42), (b, d - 18, z + 38)]
    s.cord(pts, 2.6, "coax", 6, 4)
    s.cord(
        [
            (129, 58, lay.POWER_Z + 100),
            (129, 20, lay.POWER_Z + 96),
            (131, 6, lay.POWER_Z + 40),
            (136, 12, 90),
            (140, 60, 20),
            (150, 260, 11),
            (150, 420, 11),
        ],
        10,
        "cord",
        10,
        5,
    )
    s.block(104, 154, 24, 60, lay.POWER_Z + 74, lay.POWER_Z + 126, "dark")


def stock(on, frame, apart=None):
    """All of one frame. `on(key, rear)` as above. `apart` is the slot of a node that comes apart: its box, the inside of the switch
    and one power module are then made elsewhere."""
    for slot, kind, x, z in lay.nodes(frame):
        aim = lambda rear, key=f"node_{frame}_{slot}": on(key, rear)  # noqa: E731
        if kind == "thin":
            thin(aim, x, z, x > 0, slot != apart)
        else:
            wide(aim, z)
    switch(lambda rear: on("switch", rear), lambda rear: on("shell", rear))
    power(lambda rear: on("power", rear), without=(0,) if apart else ())
