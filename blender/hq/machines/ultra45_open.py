"""Sun Ultra 45 taken apart, in the order of the service manual (819-1892-12, chapters 3 to 7). The closed model gives the skins,
the rear with its sockets and slot covers, and the front of the drive and audio module; this file adds the inside: two UltraSPARC
IIIi processors, eight memory modules, one XVR-100, four disks. Sources, sizes and estimates: ultra45.sources.md, "Inside".

Everything is drawn in the upright case and tilted with it; motions are given along the upright case's axes too.
"""

import math

import geo
import openable as op
import pipeline as pl

from machines import ultra45_board as board
from machines import ultra45_case as case
from machines import ultra45_inart as inart
from machines import ultra45_units as unit
from machines.dc5800_units import bx, slab
from machines.ultra45_case import B, XO, pierced, rect


def open_art(a):
    return {"inside": inart.artwork(a)}


# --- what stays in the case -----------------------------------------------------------------------------


def wall(m):
    """Far wall with its pressings: round pads joined by ribs, as in the manual's drawing."""
    g, x, out = m["galv"], XO - 1.1, []

    def raised(pts, by):
        c = [sum(p[i] for p in pts) / len(pts) for i in (0, 1)]
        small = [(c[0] + (y - c[0]) * 0.93, c[1] + (z - c[1]) * 0.93) for y, z in pts]
        return geo.loft("press", [geo.yz(pts, x), geo.yz(small, x - by)], g, cap0=False)

    ys, zs = (-20, 90, 200), (112, 200, 288, 376)
    for y in ys:
        for z in zs:
            out.append(raised(case.circle(y, z, 19, 24), 2.4))
    for z in zs:
        for y in (35, 145):
            out.append(raised(geo.rrect(66, 12, 4, 3, y, z), 1.8))
    for y in ys:
        for z in (156, 244, 332):
            out.append(raised(geo.rrect(12, 46, 4, 3, y, z), 1.8))
    return out


def bays(m, arts):
    """Partition between the fans and the disks, rails of the disks, shelf of the module, blank plate above the disks."""
    g, out = m["galv"], []
    slots = [geo.rrect(112, 19, 9, 5, -10, z + 14) for z in unit.DISK_Z] + [
        geo.rrect(112, 26, 9, 5, -10, z) for z in (245, 285, 325)
    ]
    out.append(pierced("divider", rect(-81, 60, 63.2, 378), slots, "y", -142.6, 1, g, 0.9))
    out.append(slab("divlip", *getattr(unit, "LIP", (-81.9, -81, -152, -142.6, 219)), 378, g))
    for z in unit.DISK_Z:
        for y0, y1 in ((-145.0, -143.5), (-254.8, -253.4)):
            out.append(slab("rail", -78, 60, y0, y1, z - 1.4, z - 0.4, g))
    out.append(slab("rail", -78, 60, -145.0, -143.5, 224, 225, g))
    out.append(slab("shelf", -86, XO - 1.2, -262, -143, 378.6, 379.6, g))
    for y, z in ((-150, 214), (-150, 80)):
        out.append(geo.cylinder("post", 3.0, 72.8, 79.0, "x", g, (y, z), 10))
    # frame behind the front grille, on the disks' other side
    out.append(
        pierced(
            "frame",
            rect(-81, 62, 63.2, 378),
            [geo.rrect(118, 21, 9, 5, -10, z + 14) for z in unit.DISK_Z],
            "y",
            -255.0,
            1,
            g,
            0.9,
        )
    )
    # plate over the empty upper bay, with the release button of the module
    y0, y1, z0, z1 = -258.0, -143.0, 219.4, 378
    button = geo.rrect(72, 7, 3, 3, -195, 375.4 - 6)
    plate = pierced(
        "cover",
        [(y0, z0), (y1, z0), (y1, z1), (y0, z1)],
        [case.circle(-147.5, 342, 2.4, 10), case.circle(-147.5, 236, 2.4, 10)],
        "x",
        -81.8,
        -1,
        g,
        1.0,
    )
    out.append(plate)
    k = unit.Kit(arts)
    bx(k, -83.6, -81.8, -195 - 36, -195 + 36, button[0][1] - 3.5, button[0][1] + 3.5, "pale")
    # mount of the fans' backplane, sheet pressed out of the far wall
    out.append(slab("mount", 68.2, 69.2, -133, -89, 342, 374, g))
    for z in (342, 373):
        out.append(slab("mount", 69.2, XO - 1.2, -133, -89, z, z + 1, g))
    out.append(slab("mount", 79.0, 80.0, -237, -146, 74, 220, g))
    for z in (74, 219):
        out.append(slab("mount", 80.0, XO - 1.2, -237, -146, z, z + 1, g))
    out.append(k.make("bits_case", m["inside"]))
    return out


def standing(m, arts):
    """Prints and small parts that never leave: label on the lower rail, hole for the leads."""
    k = unit.Kit(arts)
    unit.side(k, "screwtag", -92.08, 98.4, 34.4, 145, 53)
    bx(k, 33, 76, -83, -50, 62.96, 63.3, "ink")
    for y in (-40, 60, 160, 240):  # rivets of the shelf over the supply
        for x in (-78, 88):
            k.at(x, y, 63).tube([(2.4, 0), (2.0, 0.8), (0.8, 1.0)], "tin", "z", 10)
    return [k.make("bits_floor", m["inside"])]


# --- the whole ------------------------------------------------------------------------------------------

STEPS = ["Press the two latches and swing the side cover off", "Slide the locks and take off the clear access panel", "Remove the screw and pull out the graphics card", "Pull out the fan tray by its handle",
         "Pull out the hard disks and unscrew their backplane", "Press the release button and slide out the DVD and audio module", "Unplug the cables from the system board", "Turn the latch and lift out the system board",
         "Loosen the captive screw and slide out the power supply", "Take the coolers, memory and other parts off the board"]  # fmt: skip


# The tower turns its open side to the viewer and stands in the middle of the table, a little back: the parts lie beside and before it.
AXIS, BACK = 57, 598
ROOT = [op.hinge(1, (0, 0, 0), (0, 0, 1), 90, span=(0, 0.32)), op.move(1, (AXIS, BACK, 0), span=(0, 0.32))]


def lay(step, p0, p1, obs, x, z, up=0.0, before=(0, 0, 0)):
    """Towards the viewer, sideways and down to a place on the table: x to the right of its middle, z to the viewer, underside at `up`.
    `before` is what the part has moved already, its own first motions and those of its parent."""
    v = [q.co for o in obs for q in o.data.vertices]
    lo, hi = ([f(c[i] for c in v) for i in range(3)] for f in (min, max))
    dx = -BACK - z - (lo[0] + hi[0]) / 2 - before[0]
    dy = AXIS - x - (lo[1] + hi[1]) / 2 - before[1]
    t = [p0 + (p1 - p0) * q for q in (0, 0.4, 0.75, 1)]
    return [
        op.move(step, (dx, 0, 0), span=(t[0], t[1])),
        op.move(step, (0, dy, 0), span=(t[1], t[2])),
        op.move(step, (0, 0, up - lo[2] - before[2]), span=(t[2], t[3])),
    ]


def base(o):
    return o.name.split(".")[0]


def sort(objs, upright, card_z=80.0):
    """Closed objects of the case by the part they leave with; `card_z` is the height of the graphics card's bracket."""
    out = {n: [] for n in ("chassis", "board", "card", "screw_psu")}
    for o in objs:
        n, (x, y, z) = base(o), upright(o)
        key = "chassis"
        if n in ("ioplate", "hole", "jack", "flange", "db9", "usbk", "lip", "rj", "rj2", "io") or (
            y > 250
            and x > 25
            and z > 205
            and y < 268
            and n not in ("floor", "recess", "rv", "rh", "ring", "panel", "finger")
        ):
            key = "board"
        elif (
            abs(z - card_z) < 20
            and 254 < y < 268
            and -40 < x < 68
            and n not in ("blank", "rib", "notch", "bar", "finger", "floor", "recess")
        ):
            key = "card"
        elif n == "captive":
            key = "screw_psu"
        out[key].append(o)
    return out


def materials(m, a):
    m["inside"] = pl.material("u45inside", "#ffffff", 0.52, tex=f"{a}/u45_inside.png")
    m["inmetal"] = pl.material("u45inmetal", "#ffffff", 0.34, 0.6, tex=f"{a}/u45_inside.png")
    return m


def open_kit(a, arts):
    from machines import ultra45 as u

    return kit(a, arts, u, board, unit)


def kit(a, arts, u, board, unit, words=None, steps=STEPS, card_z=80.0):
    """The tower of `u` taken apart. `board` and `unit` are the modules that draw its inside, `words` gives (name, note) for the parts
    a sister machine calls otherwise. A unit module with a `card_lead` has a power lead on its graphics card, which comes off first."""
    words = words or {}
    old = op.closed(u.build(a, arts), "system")
    m = {q.name.split(".")[0]: q for q in geo.bpy.data.materials}
    m |= {n[1:]: q for n, q in m.items() if n[1:] in ("silver", "galv", "decal", "print")}  # the tower's own set
    m = materials(m, a)
    arts = arts | {"xt": arts["inside"]}
    s, c = math.sin(math.radians(u.LEAN)), math.cos(math.radians(u.LEAN))

    def upright(o):
        v = [p.co for p in o.data.vertices]
        x, y, z = ((min(p[i] for p in v) + max(p[i] for p in v)) / 2 - u.AT[i] for i in range(3))
        return x, B + (y - B) * c - z * s, (y - B) * s + z * c

    was = sort(old["system"], upright, card_z)
    for o in was["chassis"]:
        if base(o) == "tray":  # opening for the supply's leads
            geo.cut(o, u.tilt([slab("c", 34, 75, -82, -51, 50, 80, None)]))
    parts = []

    def turn(v):
        """Direction in the upright case, as it lies in the tilted one."""
        return (v[0], v[1] * c + v[2] * s, -v[1] * s + v[2] * c)

    def go(step, p0, p1, *v):
        return op.move(step, turn(v), span=(p0, p1))

    def swing(step, p0, p1, at, axis, deg):
        return op.hinge(step, u.spot(*at), turn(axis), deg, span=(p0, p1))

    def add(pid, name, new, motions, note="", have=(), **kw):
        obs = [*have, *u.tilt(list(new))]
        name, note = words.get(pid, (name, note))
        parts.append(op.Part(pid, name, obs, motions(obs) if callable(motions) else motions, note=note, **kw))

    add(
        "chassis",
        "Chassis",
        wall(m) + bays(m, arts) + standing(m, arts) + unit.fan_backplane(m, arts),
        [],
        "Steel case with separate rooms for the board, the disks and the power supply.",
        was["chassis"],
        ao=(1024, 1024),
    )
    slide = lambda step, p0, p1, *v: op.move(step, v, span=(p0, p1))  # level, not along the leaning case  # noqa: E731
    add("panel_cover", "Side cover", [], [swing(1, 0.32, 0.5, (-XO, 0, case.LIP + 0.6), (0, 1, 0), -40), go(1, 0.45, 0.62, -300, 0, 60), swing(1, 0.56, 0.68, (-XO, 0, case.LIP + 0.6), (0, 1, 0), 40), slide(1, 0.6, 0.78, 0, 558, 134),
         swing(1, 0.74, 0.9, (-96, 17, 230), (0, 0, 1), 180), slide(1, 0.88, 1, 628, 0, 0)],
        "Opens without tools. The service label is on its inner side.", old["panel_cover"], ao=(512, 512))  # fmt: skip
    add(
        "panel_access",
        "Access panel",
        [],
        [
            go(2, 0, 0.3, -160, 0, 0),
            slide(2, 0.3, 0.6, 0, -569, 40),
            slide(2, 0.6, 0.85, 477, 0, 0),
            slide(2, 0.85, 1, 0, 24, 94),
        ],
        "Clear plastic that keeps the air on its way through the case.",
        old["panel_access"],
        ao=(512, 512),
    )
    late = 0.0
    if hasattr(unit, "card_lead"):
        late = 0.35
        add(
            "cable_graphics",
            "Graphics power lead",
            unit.card_lead(m, arts),
            lambda obs: lay(3, 0, 0.4, obs, *unit.LEAD_AT),
            "",
        )
    add(
        "card_graphics",
        "Graphics card",
        unit.card(m, arts) + unit.slot_screw(m, arts),
        lambda obs: [
            go(3, late + 0.05, late + 0.2, -9, 0, 0),
            go(3, late + 0.2, late + 0.3, 0, -15, 0),
            *lay(3, late + 0.3, 1, obs, -40, 60, before=(-9, -15, 0)),
        ],
        "Sun XVR-100 with a VGA and a DVI socket.",
        was["card"],
        ao=(512, 512),
    )
    add(
        "fan_tray",
        "Fan tray",
        unit.fan_tray(m, arts),
        lambda obs: lay(4, 0, 1, obs, 518, -70),
        "Three 120 mm fans behind a sheet of six-sided holes. Its hoods lead the air to the processors and the memory.",
        ao=(768, 768),
    )
    for i in range(4):
        add(
            f"drive_{i}",
            f"Hard disk {i}",
            unit.disk(m, arts, i),
            lambda obs, i=i: lay(5, 0.06 * i, 0.6 + 0.06 * i, obs, 204 + 125 * i, 250),
            "3.5-inch disk on a sled.",
            ao=(256, 256),
        )
    add(
        "disk_backplane",
        "Disk backplane",
        unit.backplane(m, arts),
        lambda obs: [go(5, 0.5, 0.58, 0, -14.4, 0), *lay(5, 0.58, 1, obs, 700, 130, before=(0, -14.4, 0))],
        "The disks plug straight into it.",
        ao=(256, 256),
    )
    add(
        "io_module",
        "DVD and audio module",
        unit.io_module(m, arts),
        [go(6, 0, 0.6, 0, -190, 0)],
        "Slides out through the front. It carries the USB and sound sockets.",
        old["panel_media"],
        ao=(512, 512),
    )
    add(
        "drive_optical",
        "DVD drive",
        unit.dvd(m, arts),
        [go(6, 0, 0.6, 0, -190, 0), go(6, 0.6, 1, 0, 0, 75)],
        "A slim drive that sits in the module with the sound sockets.",
        ao=(256, 256),
    )
    add(
        "cable_signal",
        "Signal cables",
        unit.signal_cables(m, arts),
        lambda obs: [
            go(7, 0, 0.1, 0, -13, 0),
            slide(7, 0.4, 0.6, -390, 0, 0),
            slide(7, 0.6, 0.85, 0, -690, 0),
            *lay(7, 0.85, 1, obs, 745, 45, before=(-390, -703, 0)),
        ],
        "For the disks, the DVD drive, sound, USB and the fans.",
    )
    add(
        "cable_power",
        "Power leads",
        unit.power_leads(m, arts),
        lambda obs: [
            go(7, 0, 0.1, 0, -13, 0),
            slide(7, 0.1, 0.25, -385, 0, 0),
            slide(7, 0.25, 0.42, 0, -600, 0),
            *lay(7, 0.42, 0.6, obs, 672, -90, before=(-385, -613, 0)),
        ],
        "Plug P1 and plug P2 feed the system board.",
    )
    add(
        "psu",
        "Power supply",
        unit.supply(m, arts),
        lambda obs: [go(9, 0.15, 0.55, 0, 390, 0), *lay(9, 0.55, 1, obs, -575, 45, before=turn((0, 390, 0)))],
        "1000 watts, with two fans of its own.",
        old["panel_supply"],
        ao=(768, 512),
    )
    add("screw_psu", "Captive screw", [], [go(9, 0, 0.15, -9, 0, 0)], "Holds the power supply.", was["screw_psu"])
    add(
        "mainboard",
        "System board",
        board.board(m, arts),
        [
            go(8, 0.12, 0.25, 0, -11, 0),
            go(8, 0.25, 0.5, -230, 0, 0),
            slide(8, 0.5, 0.82, 0, 458, 33),
            slide(8, 0.82, 1, 150, 0, 0),
        ],
        "Sun board for two UltraSPARC IIIi processors, on a steel tray.",
        was["board"],
        ao=(1024, 1024),
    )
    ob, at = board.latch(m, arts)
    add(
        "latch_board",
        "Board latch",
        [ob],
        [swing(8, 0, 0.12, at, (1, 0, 0), -90)],
        "A quarter turn to the left frees the board.",
        parent="mainboard",
    )
    gone = [
        p + q + d for p, q, d in zip(turn((0, -11, 0)), turn((-230, 0, 0)), (150, 458, 33), strict=True)
    ]  # the board itself

    def off(p0, p1, x, z):
        return lambda obs: lay(10, p0, p1, obs, x, z, before=gone)

    for i in range(2):
        add(
            f"heatsink_cpu_{i}",
            f"Processor cooler {i}",
            board.cooler(m, arts, i),
            off(0.1 * i, 0.5 + 0.1 * i, (-640, -445)[i], 235),
            "Fins under a steel cover, with a 70 mm fan.",
            parent="mainboard",
            ao=(256, 256),
        )
        add(
            f"ic_cpu_{i}",
            f"UltraSPARC IIIi processor {i}",
            board.processor(m, arts, i),
            off(0.45 + 0.1 * i, 0.9 + 0.1 * i, (-225, -300)[i], 60),
            "64-bit processor with its own memory controller.",
            parent="mainboard",
        )
    for i, row in enumerate(board.BANKS):
        add(
            f"ram_{i + 1}",
            f"Memory of processor {i}",
            board.memory(m, arts, row),
            off(0.2 + 0.2 * i, 0.6 + 0.2 * i, (-290, -130)[i], 230),
            "Four DDR modules. Each processor has memory of its own.",
            parent="mainboard",
        )
    if hasattr(board, "nvram"):
        add(
            "ic_nvram",
            "NVRAM module",
            board.nvram(m, arts),
            off(0.45, 0.9, -20, 230),
            "Keeps the network address and the host number.",
            parent="mainboard",
        )
    add(
        "battery",
        "Battery",
        board.battery(m, arts),
        off(0.5, 1, 45, 230),
        "Keeps the clock running.",
        parent="mainboard",
    )
    return {"parts": parts, "steps": steps, "replaces": ["system"], "at": (0, 0, 0), "motions": ROOT}
