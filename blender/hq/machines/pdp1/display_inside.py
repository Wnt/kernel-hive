"""PDP-1 display table opened: two racks hung under the top, as the photo of its rear shows them: to the left (seen from the rear) the
supplies, to the right three mounting panels with their wiring to the rear and the modules' edges to the front.
Racks are drawn in the frame of a bay of the main frame (front +X, across +Y) and turned with the wiring to the rear of the table."""

import math
import random

import bpy
import openable as op
import pipeline as pl
from inside import smooth
from machines.pdp1 import inside_racks as rk, model as pdp1
from machines.pdp1 import layout as lay
from machines.pdp1 import layout_in as li

try:
    from mathutils import Matrix
except ImportError:
    Matrix = None

STEPS = ["Take the two front panels off", "Take the rear sheet off"]
TOPS = {"1A": 627.0, "1B": 507.0, "1C": 387.0}  # upper edge of each mounting panel, from the photo
LOGIC_X, SUPPLY_X, FRONT_Y = 1950.0, 2440.0, 18.0  # x where a rack's bay frame begins (it runs to -X), y of its x = 0


def Y(n):
    return li.SLOT1 + li.PITCH * (n - 1)


def logic(k):
    rng = random.Random(30)
    for name, zt in TOPS.items():
        rk.shell(k, 0, zt, name=name)
        first = name == "1A"
        for n in range(1, 26):  # the edges towards the front of the table; how many are fitted is not known
            if not first or n in (1, 3, 5, 6, 17, 18, 20, 21, 23, 25):
                rk.module(k, Y(n), zt, "blank")
    zt = TOPS["1A"]
    z0, z1 = zt - li.BOX + li.RAIL, zt - li.RAIL
    for c, col in ((120, "strip"), (165, "green"), (326, "strip"), (372, "strip"), (417, "strip")):
        k.bar(281, 291, c - 5, c + 5, z0, z1, col, "z+ z- x+ x-")
        k.front("strip", 291.1, c - 5, c + 5, z0, z1)
    for c in (59, 178, 308, 446):  # upright bars between the openings, with their nuts
        k.bar(282, 286, c - 5, c + 5, z0, z1, "gold")
        for z in (zt - 24, zt - 88):
            k.screw_x(286, c, z, 3.4, 1, "steel")
    # plate with the round opening
    c, zc, r, n = 243.0, zt - li.BOX / 2, 43.0, 32
    ring = k._add([(287, c + r * math.cos(math.tau * i / n), zc + r * math.sin(math.tau * i / n)) for i in range(n)])
    back = k._add([(281, c + r * math.cos(math.tau * i / n), zc + r * math.sin(math.tau * i / n)) for i in range(n)])
    edge = []
    for i in range(n):
        a, b = math.cos(math.tau * i / n), math.sin(math.tau * i / n)
        t = min(60 / max(abs(a), 1e-6), (z1 - z0) / 2 / max(abs(b), 1e-6))
        edge.append((287, c + a * t, zc + b * t))
    o = k._add(edge)
    for i in range(n):
        j = (i + 1) % n
        k.poly([o + i, o + j, ring + j, ring + i], "gold")
        k.poly([ring + i, ring + j, back + j, back + i], "goldlow")
    for y in (118, 330):  # fans of white wires beside the green connector and on the other side
        for i in range(6):
            z = zt - 38 - 7 * i
            k.lead(
                [(292, y, z), (302, y + 14, z - 2), (302, y + 32, z - 3), (292, y + 46, z - rng.uniform(-3, 3))], 0.9
            )
    # the two wired panels, with brown connectors among the blue
    for name, kind, brown in (("1B", "mixed", (64, 118, 256, 322, 392, 420)), ("1C", "horiz", (305, 334, 392, 420))):
        zt = TOPS[name]
        rk.web(k, kind, Y, zt)
        for i, c in enumerate(brown):
            low = 34 if name == "1C" and i < 2 else 0
            k.bar(290, 301, c - 5, c + 5, zt - li.BOX + 14 - low, zt - 16 - low * 1.4, "stripbrown", "x+ x-")
            k.front("stripbrown", 301.2, c - 5, c + 5, zt - li.BOX + 14 - low, zt - 16 - low * 1.4)
        rk.wiring(k, Y, range(1, 26), zt, rng, 16, 60, ("white", "white", "wireyellow", "wireblue"))
        for n in rng.sample(range(2, 24), 13):
            rk.column(
                k, Y(n) + 7.6, zt - li.BOX + 6, zt - rng.uniform(8, 50), rng, rng.choice(("bu_w", "bu_mix", "tw_wy"))
            )
    zt = TOPS["1B"]
    for tag, y in (("S1", 74), ("S2", 366)):
        k.bar(302, 303, y, y + 48, zt - 25, zt - 3, "gold")
        k.front("t_" + tag, 303.2, y + 24, y + 41, zt - 18, zt - 9)
    for y, c, z in (
        (157, "wireblue", TOPS["1B"] - 36),
        (354, "wireblue", TOPS["1B"] - 38),
        (390, "wireblue", TOPS["1C"] - 42),
        (418, "wireblue", TOPS["1C"] - 24),
    ):
        k.bar(302, 309, y - 5, y + 5, z - 17, z + 17, c)  # trimming resistors
        k.screw_x(309, y, z + 12, 2.4, 1, "brass")
    top = TOPS["1A"]
    for y, r in ((172, 5.5), (300, 4.5), (182, 3.5)):
        k.rope(
            [
                (296, y, top - 62),
                (302, y + 3, top - 100),
                (305, y - 2, top - 125),
                (303, y + 6, top - 160),
                (298, y + 2, top - 200),
            ],
            r,
            "bu_w",
            n=6,
        )
    for y0, y1 in ((62, 156), (330, 398)):  # loops hanging from the upper rail
        k.lead(
            smooth(
                [
                    (290, y0, top - 4),
                    (304, y0 + 20, top - 15),
                    (307, (y0 + y1) / 2, top - 10),
                    (306, y1 - 10, top - 14),
                    (304, y1, top - 26),
                    (300, y1 - 18, top - 36),
                    (290, y1 - 36, top - 30),
                ],
                3,
            ),
            1.0,
        )
    uprights(k)


def uprights(k):
    """Angles that the racks' flanges are screwed to, from the floor of the cabinet to the table."""
    for a, b in ((3, 24), (480, 501)):
        k.bar(278, 283.8, a, b, 252.5, 634, "post")
    for a, b in ((3, 24), (480, 501)):
        k.bar(100, 106, a, b, 252.5, 634, "post")


def controls(k, x, y, z):
    """Control plate of the lowest supply with its lamp, screw, window, overload dial, push button and switch; (y, z) is its upper left corner."""
    k.front("controls", x, y, y + 388, z - 70, z)

    def stand(u, v, prof, col, n=14):
        k.m = Matrix.Translation((x, y + u, z - v)) @ Matrix.Rotation(math.pi / 2, 4, "Y")
        k.tube(prof, col, "z", n)
        k.m = Matrix.Identity(4)

    stand(229, 22, [(5, 0), (5, 2)], "steel", 10)
    stand(229, 22, [(3.8, 2), (3.8, 5), (2, 7)], "red", 10)
    stand(235, 49, [(4.4, 0), (4, 2)], "steel", 10)
    stand(346, 34, [(9.5, 0), (9.5, 17), (8.5, 19)], "aludark", 18)
    stand(346, 34, [(7.6, 19), (7.6, 19.4)], "black", 14)
    stand(325, 49, [(7, 0), (7, 4)], "alu")
    stand(325, 49, [(8.5, 4), (8.5, 13), (6.5, 16)], "red")
    stand(369, 50, [(6.5, 0), (6.5, 2), (4, 2.2), (4, 5)], "alu", 10)
    k.wire([(x + 4, y + 369, z - 50), (x + 18, y + 365, z - 60)], 2.0, "white", 6)


def supplies(k):
    """Two supplies with plain plates and one lower unit in dark grey; their bodies are in no picture."""
    for i, (zt, zb) in enumerate(((627.0, 511.0), (507.0, 393.0), (388.0, 274.0))):
        dark = i == 2
        k.bar(284, 288, 32, 470, zb, zt, "frame" if dark else "plate")
        for (a, b), left in (((11, 34), True), ((468, 493), False)):  # gold brackets at both sides
            k.bar(284, 287, a, b, zb, zt, "gold")
            for z in (zt - 24, zb + 24):
                k.screw_x(287, (a + b) / 2, z, 5, 1, "steel")
            for z in (zt - 40, zb + 40):
                k.screw_x(287, a + 6 if left else b - 6, z, 3, 1, "black")
        k.bar(92, 283, 40, 462, zb + 6, zt - 6, "plateback" if not dark else "frame")
        if dark:  # drawn handle at the right side
            for z in (zt - 12, zb + 12):
                k.bar(288, 316, 447, 466, z - 5, z + 5, "alu")
            k.bar(308, 316, 447, 466, zb + 7, zt - 7, "alu")
            controls(k, 288.4, 57, zt - 24)
        else:
            u0, v0, u1, v1 = k.rects["supply"][0]
            e = 0.0015  # clear of the picture's edge
            k.front((u0 + e, v0 + e, u1 - e, v1 - e), 288.3, 316, 466, zb + 1, zb + 31)
    uprights(k)


def open_kit(a, arts):
    kit = pdp1.build(a, arts)
    kit["groups"]["typewriter"] += kit["pages"]  # nothing is typed on it here
    c = op.closed(kit, "desk", "display", "typewriter", "cables")
    for o in c.pop("cables"):  # the leads over the floor belong to the computer; the light pen's own stays
        if o.name.split(".")[0] == "penlead":
            c["display"].append(o)
        else:
            bpy.data.objects.remove(o)
    for o in c["panel_table_rear"]:  # it passes over the rail of the table, which hides this edge while closed
        for v in o.data.vertices:
            if (o.matrix_world @ v.co).z < 273.5:
                v.co.z += 273.5 - (o.matrix_world @ v.co).z
    sheet = pl.material("pddis", "#ffffff", 0.5, tex=f"{a}/pdp1_display_in.png")

    def mk(name, x, *draw):
        k = rk.Kit(arts["dis_uv"], dict(arts["dis"]))
        for d in draw:
            d(k)
        ob = k.make("bits_" + name, sheet)
        ob.data.transform(
            Matrix.Translation((x + lay.SHIFT[0], FRONT_Y + lay.SHIFT[1], 0))
            @ Matrix.Rotation(1.5707963267948966, 4, "Z")
        )
        return [ob]

    P, mv = op.Part, op.move
    parts = [
        P("table", "Tables", c["desk"], ao=(2048, 2048), note="The display's electronics hang in a sheet-metal cabinet under the larger one."),
        P("display", "Display Type 30", [*c["display"], *c["panel_hood"], *c["panel_hood_rear"]], ao=(1024, 1024), note="A round tube of 16 inches with 1024 by 1024 points, and a light pen."),
        P("tube", "Picture tube", c["screen"], note="Shown dark, without a picture."),
        P("typewriter", "Console typewriter", c["typewriter"], ao=(1024, 1024), note="An IBM electric typewriter adapted by Soroban Engineering. The computer types on it and reads its keys."),
        P("panel_front_left", "Front panel with window", c["panel_table_left"], [mv(1, (0, -700, 0), (0, 0.6)), mv(1, (-120, 0, -249), (0.6, 0.9))], note="Behind the window: the lamps of the X and Y coordinates."),
        P("panel_front_right", "Front panel", c["panel_table_right"], [mv(1, (0, -700, 0), (0.1, 0.7)), mv(1, (120, 0, -249), (0.7, 1))], note="Closes the right half of the cabinet under the display."),
        P("panel_rear", "Rear sheet", c["panel_table_rear"], [mv(2, (0, 750, 0), (0, 0.7)), mv(2, (0, 0, -249), (0.7, 1))], note="Behind it are the display control and the power supplies."),
        P("logic", "Display control", mk("logic", LOGIC_X, logic), note="Three mounting panels with plug-in modules: two ten-bit coordinates become the currents that deflect the beam."),
        P("supplies", "Power supplies", mk("supplies", SUPPLY_X, supplies), note="They feed the display. Only their front plates are known from a photo."),
    ]  # fmt: skip
    return {
        "parts": parts,
        "steps": STEPS,
        "replaces": ["desk", "display", "typewriter", "paper"],
        "cables": [],
        "at": (0, 0, 0),
    }
