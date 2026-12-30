"""The PET 2001-8C taken apart: parts, steps and motions for openable.py. What was seen where: sources.md, "Inside".

Order of work: the cover turns up on its hinge and stands on the rod, as in every service photograph; then leads, monitor,
cassette unit and keyboard, power supply, main board; last the monitor itself and the socketed chips.
Things that hang on the cover are its children. A player turns a part about a point of its resting place and then adds the
moves in the frame of its parent, so `up` turns a wanted movement in the room into the frame of the open cover."""

import math

import bits
import geo
import openable as op
import pipeline as pl
from machines.pet2001 import case
from machines.pet2001 import inart as pet2001_inart, inboard as pet2001_inboard, inmon as pet2001_inmon
from machines.pet2001 import deck as dk
from machines.pet2001 import layout as lay

try:
    from mathutils import Matrix, Vector
except ImportError:
    Matrix = Vector = None

at = pet2001_inboard.at
STEPS = ["Swing the cover up and stand it on its rod", "Unplug the leads", "Lift the monitor off the cover",
         "Take out the cassette unit and the keyboard", "Lift out the transformer and the capacitor", "Slide the main board forward and lift it out",
         "Unscrew the rear sheet of the monitor", "Draw out the monitor board and the picture tube", "Pull the chips and the regulators"]  # fmt: skip
TILT = 46
X = (1, 0, 0)


def open_art(a):
    return pet2001_inart.artwork(a)


def up(x, y, z):
    """A movement in the room, for something that hangs on the open cover."""
    c, s = math.cos(math.radians(TILT)), math.sin(math.radians(TILT))
    return (x, y * c - z * s, y * s + z * c)


def slope(p, out=False):
    """Point (or direction) of the flat deck frame of deck.py on the desk."""
    a = math.atan2(case.K[1] - case.LT[1], case.K[0] - case.LT[0])
    v = Matrix.Rotation(a, 3, "X") @ Vector(p)
    return tuple(v) if out else at(v.x, v.y + case.K[0], v.z + case.K[1])


def materials(m, a):
    m["board"] = pl.material("board", "#ffffff", 0.5, tex=f"{a}/pet_board.png")
    m["solder"] = pl.material("solder", "#ffffff", 0.5, tex=f"{a}/pet_solder.png")
    m["bits"] = pl.material("bits", "#ffffff", 0.45, tex=f"{a}/pet_inside.png")
    for n in ("board", "solder"):  # seen flat through the rear slots: no white glare
        m[n].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.15
    m["clear"] = pl.material("clear", "#cfd8d6", 0.06)
    m["clear"].node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.28
    m["clear"].blend_method = "BLEND"
    return m


def below(k, rect, w, h, x, y, z):
    """Printed face looking down, its top towards the rear."""
    k.quad(
        [(x + w / 2, y - h / 2, z), (x - w / 2, y - h / 2, z), (x - w / 2, y + h / 2, z), (x + w / 2, y + h / 2, z)],
        rect,
    )


# --- power supply --------------------------------------------------------------------


def transformer(m, uv, rects):
    cx, cy, w, d, top = lay.TRANS
    k = bits.Kit(uv, rects)
    k.at(cx, cy, 0)
    k.box(w - 1, d - 1, top - 3, "core", z=1.6, floor=True)
    u0, v0, u1, v1 = rects["lamina"][0]
    for s in (-1, 1):  # edges of the laminations on all four sides
        for q in ([(-s * w / 2, s * d / 2), (s * w / 2, s * d / 2)], [(s * w / 2, s * d / 2), (s * w / 2, -s * d / 2)]):
            (ax, ay), (bx, by) = q
            k.quad([(bx, by, 1.6), (ax, ay, 1.6), (ax, ay, top - 1), (bx, by, top - 1)], (u0, v0, u1, v1))
    k.box(w, d, 1.4, "rust", z=top - 1.4, floor=True)
    for s in (-1, 1):  # bobbin: ribbed end plates to the front and the rear
        y = s * 27
        pts = geo.rrect(74, 31, [2, 9, 9, 2], 4, 0, 15.5)
        for y0, y1, grow in ((y - 1.2, y + 1.2, 0),):
            n = k._add([(a, y0, top + b + grow) for a, b in pts] + [(a, y1, top + b + grow) for a, b in pts])
            c = len(pts)
            k.poly([n + i for i in range(c)], "bobbin")
            k.poly([n + c + i for i in reversed(range(c))], "bobbin")
            for i in range(c):
                j = (i + 1) % c
                k.poly([n + j, n + i, n + c + i, n + c + j], "bobbin")
        k.box(76, 9, 2.4, "bobbin", 0, y + s * 3.4, top, floor=True)
        for i in range(6):
            x = -30 + i * 12
            k.box(2, 6, 25 if 0 < i < 5 else 21, "bobbin", x, y + s * 4, top + 2)
        if s < 0:  # ends of the windings in the slots between the ribs
            for i, col in enumerate(("lug", "tan", "copper", "gold", "lug")):
                k.wire(
                    [
                        (-24 + i * 12, y - 2, top + 5),
                        (-25 + i * 12, y - 3.4, top + 12),
                        (-23 + i * 12, y - 2, top + 21),
                    ],
                    0.9,
                    col,
                    5,
                )
    dome = [(31 * math.cos(t), 25 * math.sin(t) ** 0.7) for t in [math.pi * i / 16 for i in range(17)]]
    n = k._add(
        [
            (a, y, top + b)
            for y in (-26, -19, 19, 26)
            for a, b in [(q * (0.9 if abs(y) > 20 else 1), r * (0.88 if abs(y) > 20 else 1)) for q, r in dome]
        ]
    )
    for r in range(3):
        for i in range(16):
            j = n + r * 17 + i
            k.poly([j, j + 17, j + 18, j + 1], "bobbin")
    for i in range(5):  # solder tags along the front plate
        k.box(5, 1, 5, "pin", -26 + i * 12, -24.6, top + 27, floor=True)
    for x, y in lay.BOLTS:
        k.at(x, y, top).tube([(6.6, 0), (6.6, 0.8)], "plate", "z", 16)
        k.tube([(5, 0.8), (5, 3.4), (4.2, 4.4)], "bolt", "z", 16)
        k.box(8.4, 1.1, 0.08, "black", z=4.4)
    return k.make("bits_transformer", m["bits"])


def capacitor(m, uv, rects):
    x0, x1, y, z, r = lay.CAPACITOR
    k = bits.Kit(uv, rects)
    # the print is turned so that its lines stand on their head for someone at the front
    k.at(x1, y, z, 180, 0, -115)
    k.tube([(r * 0.94, 0), (r, 1.2)], "flyback", "x", 36)
    k.tube([(r, 1.2), (r, x1 - x0 - 1.5)], "flyback", "x", 36, "mallory")
    k.tube([(r, x1 - x0 - 1.5), (r * 0.93, x1 - x0)], "flyback", "x", 36)
    k.at(x1, y, z).tube([(r * 0.9, -0.5), (r * 0.9, 0.4)], "sleeve", "x", 30)
    for s in (-1, 1):
        k.at(x1, y + s * 7.5, z).tube([(4, 0), (4, 2.6), (2.4, 2.6), (2.4, 6.4)], "pin", "x", 12)
        for q in (-3, 3):  # crimped lugs of the leads
            k.wire([(5, 0, 0), (7, 0, q), (12, s * 1.5, q * 1.9 + 4)], 1.7, "lug", 8)
    for x in (x0 + 30, x1 - 20):  # nylon ties with their feet on the floor of the pan
        k.at(x, y, z).tube([(r + 0.1, -2.6), (r + 1.3, -2.6), (r + 1.3, 2.6), (r + 0.1, 2.6)], "nylon", "x", 36)
        k.at(x, y - r - 1, z + 4).box(7, 5, 7, "nylon", floor=True, taper=0.4)
        for s in (-1, 1):
            k.at(x, y + s * 11, 1.3).box(7, 4, z - r + 4.4, "nylon", floor=True, taper=0.4)
    return k.make("bits_capacitor", m["bits"])


def pan_fittings(m, uv):
    """Backs of the fuse holder and the mains switch, and their leads to the transformer. ESTIMATE: hidden in every photograph."""
    k = bits.Kit(uv)
    k.at(-143.5, 469, 25).tube([(8.6, -3), (6.4, -3.2), (6.4, -26), (4.6, -27)], "black", "y", 18)
    k.at(-175.2, 0, 25.2).box(24, 18, 12, "black", 0, 459, -6, floor=True)
    for s in (-1, 1):
        k.at(-175.2 + s * 7, 450, 25).tube([(1.2, -6), (1.2, 0)], "brass", "y", 6)
    k.at(-116.3, 469, 24.8).tube([(7.4, -2), (7.4, -7), (3.4, -8), (3.4, -16)], "black", "y", 16)
    k.at(0, 0, 0)
    for col, pts in (("black", [(-116, 452, 25), (-128, 441, 30), (-140, 436, 27), (-143.5, 443, 25)]),
                     ("white", [(-117, 452, 25), (-140, 437, 40), (-164, 440, 34), (-168.2, 445, 25)]),
                     ("black", [(-143.5, 441, 26), (-156, 435, 16), (-176, 437, 18), (-182.2, 445, 25)])):  # fmt: skip
        k.wire(pts, 1.2, col, 6)
    return k.make("bits_mains", m["bits"])


# --- on the cover --------------------------------------------------------------------


def keyboard(m, uv, rects, obs):
    """The closed model's keys and frame with the brown board behind them, screwed to two black rails."""
    k = bits.Kit(uv, rects)
    x0, x1, y0, y1, z = -35.0, 193.0, -137.4, -61.4, -13.0
    k.box(x1 - x0, y1 - y0, 1.6, "phenol", (x0 + x1) / 2, (y0 + y1) / 2, z)
    below(k, "keyback", x1 - x0, y1 - y0, (x0 + x1) / 2, (y0 + y1) / 2, z)
    k.box(51, 7, 1.6, "phenol", 16.5, y1 + 3.4, z, floor=True)  # tongue with the twenty leads
    for i in range(20):
        k.at(16.5 + (i - 9.5) * 2.4, y1 + 4.6, z, 0, 180).tube([(0.9, -0.1), (0.4, 0.8)], "solder", "z", 6)
    for i in range(14):
        x, y = (
            x0 + (6, 60, 112, 166, 222, 6, 60, 105, 158, 210, 30, 92, 140, 222)[i],
            (y0 + 4, y0 + 24, y1 - 4)[(0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 2, 2, 2, 2)[i]],
        )
        k.at(x, y, z, 0, 180).screw(1.9, 0, 1.1)
    for y, xs in ((y0 - 6.5, (-5, 53, 111, 169)), (y1 + 14, (-20, 60, 120, 178))):
        k.at(0, 0, 0).box(x1 - x0, 13, 1.6, "sheet", (x0 + x1) / 2, y, -3.2, floor=True)
        k.box(x1 - x0, 1.6, 8, "sheet", (x0 + x1) / 2, y + (5.8 if y < -100 else -5.8), -11.2, floor=True)
        for x in xs:
            k.at(x, y, -3.2, 0, 180).tube([(4.6, 0), (4.6, 0.7)], "plate", "z", 12)
            k.screw(3.6, 0.7, 2.0)
    return [*obs, case.desk(case.deck(k.make("bits_keyboard", m["bits"])))]


def datasette(m, uv, rects, obs):
    """The cassette unit with its body under the deck, the strap across it and the bracket at the front."""
    cx, zb = -122.0, -29.0
    rear = [(65 * math.cos(t), -22 + 9 * math.sin(t) ** 0.8) for t in [math.pi * i / 12 for i in range(13)]]
    plan = [(cx + x, y) for x, y in [(-65, -166), (65, -166), *rear]]
    body = geo.prism("cassunder", plan, "z", zb, -4.0, m["black"], 2.0, 2)
    geo.cut(body, [geo.move(dk.well(), (cx, 0, 0))], m["black"])
    k = bits.Kit(uv, rects)
    below(k, "tapelabel", 54, 26, cx - 2, -63, zb - 0.06)
    for x, y, r in (
        (cx + 47, -112, 2.6),
        (cx - 47, -112, 2.6),
        (cx + 40, -30, 2.2),
        (cx - 40, -30, 2.2),
        (cx - 12, -88, 2.0),
    ):
        k.at(x, y, zb, 0, 180).tube([(r, -0.2), (r, 0.05)], "black", "z", 14)
    # bracket: cream flange screwed under the front of the deck, bare zinc strip under the unit
    k.at(cx, 0, 0).box(112, 17, 1.6, "cream", 0, -178.5, -3.2, floor=True)
    k.box(112, 1.6, 29.5, "cream", 0, -169.2, zb - 1.7, floor=True)
    k.box(112, 26, 1.6, "clip", 0, -157, zb - 1.7, floor=True)
    for x in (-36, 36):
        k.at(cx + x, -179, -3.2, 0, 180).tube([(5, 0), (5, 0.8)], "plate", "z", 14)
        k.screw(4, 0.8, 2.2)
        k.at(cx + x, -152, zb - 1.7, 0, 180).tube([(4.6, 0), (4.6, 0.8)], "plate", "z", 14)
        k.screw(3.6, 0.8, 2.0)
    # strap round the rear, its ears screwed to the deck
    k.at(cx, -33, 0).box(134, 9, 1.4, "cream", 0, 0, zb - 1.5, floor=True)
    for s in (-1, 1):
        k.box(1.4, 9, 27, "cream", s * 66.3, 0, zb - 1.5, floor=True)
    k.box(16, 9, 1.4, "cream", 74, 0, -3.9, floor=True)
    k.at(cx + 75, -33, -3.9, 0, 180).screw(3.8, 0, 2.2)
    k.at(cx, 0, -17).tube([(4.6, -16), (5.6, -13), (5.6, -9), (4.2, -8), (4.2, -4)], "sleeve", "y", 16)
    k.at(cx + 22, -12.9, -17).tube([(2.4, -0.4), (2.4, 0.2), (1, 0.2), (1, -0.2)], "brass", "y", 12)
    return [
        *[o for o in obs if not o.name.startswith("under")],
        *(case.desk(case.deck(o)) for o in (body, k.make("bits_cassette", m["bits"]))),
    ]


# --- all together ----------------------------------------------------------------------


def sort(c):
    """Objects of the closed machine by the part they belong to."""
    base = [o for o in c["system"] if not o.name.startswith(("prop", "bolt"))]
    named = lambda obs, *n: [o for o in obs if o.name.startswith(n)]  # noqa: E731
    keys = [o for o in named(c["panel_deck"], "key", "caps") if not o.name.startswith("keypcb")]
    return {
        "base": [*base, *named(c["system"], "bolt")],
        "cord": c["cables"],
        "cover": c["panel_cover"],
        "keys": keys,
        "cass": [o for o in c["panel_deck"] if not o.name.startswith(("key", "caps", "p.", "p_"))]
        + [o for o in c["panel_deck"] if o.name.startswith("p_controls")],
        "cabinet": [o for o in c["panel_monitor"] if not o.name.startswith("tube_edge")],
        "edge": named(c["panel_monitor"], "tube_edge"),
        "back": c["panel_monback"],
        "screen": c["screen"],
    }


def middle(obs):
    box = [ob.matrix_world @ Vector(q) for ob in obs for q in ob.bound_box]
    return Vector([(min(p[i] for p in box) + max(p[i] for p in box)) / 2 for i in range(3)])


def off_cover(obs, aside, turn, lift=0, step=4):
    """Straight out of its opening, forward past the rod while the underside turns to the viewer, then to the side."""
    out = Vector(slope((0, 0, -85), True))
    return [op.move(step, out, (0, 0.35)), op.move(step, up(0, -140, -20), (0.32, 0.65)), op.move(step, up(aside, 20, lift), (0.65, 1)),
            op.hinge(step, middle(obs), X, turn, (0.35, 0.65))]  # fmt: skip


def prop(m):
    """White rod, carried by the left side of the cover near its front; its other end drops on the lug of the base."""
    k = [(-199, 70, 53), (-199, 380, 56), (-199, 390.5, 56)]
    eye = geo.cylinder("prop_eye", 4.2, -202.4, -195.6, "x", m["ivory"], (70, 53), 16, 0.6)
    return case.desk([geo.tube("prop", k, 2.4, m["ivory"], 10, 3), eye])


def open_kit(a, arts):
    import bpy
    from machines.pet2001 import model as pet

    held = {}
    plain = pet.materials
    pet.materials = lambda q: held.setdefault("m", plain(q))  # build() makes the materials: keep hold of them
    try:
        kit = pet.build(a, arts)
    finally:
        pet.materials = plain
    s = sort(op.closed(kit, "system", "deck", "monitor", "cables"))
    m, uv, rects = materials(held["m"], a), arts["in_uv"], arts["in"]
    for o in [o for o in bpy.data.objects if o.name.startswith("prop")]:
        bpy.data.objects.remove(
            o
        )  # the closed model has its rod in the pan; prop() draws it where the cover carries it
    b = pet2001_inboard.build(m, uv, rects)
    mon = pet2001_inmon
    studs, nuts = case.desk(list(mon.nuts(m, uv)))
    cab = next(o for o in s["cabinet"] if o.name.startswith("cabinet"))
    geo.cut(
        cab, [geo.box("c", (190, 100, 16), at(0, 300, 172), None, 0)]
    )  # the floor is open over the hole of the cover
    keys, cass = keyboard(m, uv, rects, s["keys"]), datasette(m, uv, rects, s["cass"])
    tube = [*s["edge"], *case.desk(mon.tube(m, uv, rects))]
    power = case.desk([transformer(m, uv, rects), capacitor(m, uv, rects), pan_fittings(m, uv)])
    inside = case.desk([geo.decal("p", h if t else w, w if t else h, (-68, v, 1.74), (0, 1, 0) if t else (1, 0, 0), (-1, 0, 0) if t else (0, 1, 0), m["plate"], arts[n][0])
                        for w, h, n, v, t in ((50, 53, "perf1", 379, 0), (50, 200, "perf2", 216, 1))])  # fmt: skip
    lid = op.hinge(1, pet.HINGE, X, -TILT, (0, 0.6))
    # the monitor turns back upright while it goes up
    away = [
        op.move(3, (0, 0, 90), (0, 0.3)),
        op.move(3, Vector(up(0, -20, 285)) - Vector((0, 0, 90)), (0.25, 1)),
        op.hinge(3, pet.HINGE, X, TILT, (0.35, 1)),
    ]
    back = middle(s["back"])
    sheet = back + Vector((-345, 40, 0))
    tube_to, board_to = Vector((345, -40, 40)), Vector((345, -40, -95))
    P = op.Part
    parts = [
        P("base", "Base", [*s["base"], *inside, b["supports"][0], power[2]], ao=(1024, 1024),
          note="The perforated floor lets cool air in under the regulators."),
        P("cable_mains", "Mains lead", s["cord"], parent="base", note="It is fixed to the machine."),
        P("prop", "Rod that holds the cover up", prop(m), [op.hinge(1, at(-199, 70, 53), X, -49.2, (0.62, 1))], "panel_cover", rests=("base",),
          note="Its lower end stands in a hole of the lug on the left side of the base."),
        P("panel_cover", "Cover", s["cover"], [lid], ao=(1024, 1024), note="It opens like the bonnet of a car, with everything still mounted on it."),
        P("keyboard", "Keyboard", keys, off_cover(keys, 290, -57), "panel_cover", (1024, 1024), planar=("key",),
          note="73 small keys. Twenty wires run from the brown board to the main board."),
        P("datasette", "Cassette unit", cass, off_cover(cass, -235, -57, 85), "panel_cover", (1024, 1024),
          note="Programs were saved on ordinary compact cassettes."),
        P("screws_monitor", "Nuts of the monitor", [nuts], [op.move(3, (0, 0, -35), (0, 0.25))], "panel_cover", note="They hold the monitor on the lid of the computer."),
        P("panel_monitor", "Monitor cabinet", [*s["cabinet"], *case.desk(mon.fittings(m)), studs], away, "panel_cover", (1024, 1024), note="Holds the picture tube and the monitor board."),
        P("panel_monback", "Rear sheet of the monitor with its screws", s["back"],
          [op.move(7, (0, 130, 0), (0, 0.4)), op.move(7, sheet - back - Vector((0, 130, 0)), (0.4, 1)), op.hinge(7, back, (0, 0, 1), 180, (0.45, 1))],
          "panel_monitor", (512, 512), note="Closes the monitor from behind and lets the heat out."),
        P("crt", "Picture tube with its deflection coils", tube,
          # lowered on the way out: its band is as high as the rear opening under the tab of the top screw
          [op.move(8, (0, 275, 0), (0.35, 0.6)), op.move(8, (0, 0, -26), (0.385, 0.46)), op.move(8, (0, 0, 26), (0.6, 0.8)), op.move(8, (tube_to.x, 0, tube_to.z), (0.6, 0.82)), op.move(8, (0, tube_to.y - 275, 0), (0.8, 1)),
           op.hinge(8, middle(tube), (0, 0, 1), 52, (0.62, 1))],
          "panel_monitor", (1024, 1024), note="A 9-inch black and white tube, type 9VATP4."),
        P("screen", "Picture", s["screen"], parent="crt", note="What the machine shows, on the glass of the tube."),
        P("monitor_board", "Monitor board", case.desk([mon.board(m, uv, rects)]),
          [op.move(8, (0, 230, 0), (0, 0.25)), op.move(8, (board_to.x, 0, board_to.z), (0.25, 0.5)), op.move(8, (0, board_to.y - 230, 0), (0.48, 0.7))], "panel_monitor", (512, 512),
          note="The blue ring on it is the transformer that makes the high voltage for the tube."),
        P("plug_supply", "Plug of the monitor lead", [case.desk(mon.supply_plug(m, uv))],
          [op.hinge(1, pet.HINGE, X, -TILT, (0, 0.6)), op.move(2, (-70, -60, -110)), op.move(5, (-250, -120, 10), (0.3, 1))], note="Feeds the monitor."),
        P("transformer", "Mains transformer", [power[0]],
          [op.move(5, (0, 0, 62), (0, 0.25)), op.move(5, (0, -112, 0), (0.2, 0.5)), op.move(5, (-225, 0, 0), (0.5, 0.8)), op.move(5, (0, -20, -73), (0.78, 1))], ao=(512, 512),
          note="It feeds the main board and, through the twisted pair, the monitor."),
        P("capacitor", "Smoothing capacitor", [power[1]],
          [op.move(5, (0, 0, 62), (0, 0.25)), op.move(5, (0, -118, 0), (0.2, 0.5)), op.move(5, (-225, 0, 0), (0.5, 0.8)), op.move(5, (0, -62, -70), (0.78, 1))], ao=(512, 512),
          note="23 000 microfarads: it evens out the supply before the regulators."),
        P("mainboard", "Main board", b["mainboard"],
          [op.move(6, (0, 0, 6), (0, 0.08)), op.move(6, (0, -16, 0), (0.08, 0.2)), op.move(6, (0, 0, 66), (0.2, 0.45)), op.move(6, (0, -384, 0), (0.42, 0.9)), op.move(6, (0, 0, -20), (0.9, 1))],
          ao=(1024, 1024), note="ASSY 320008. All the edge connectors are simply tongues of this board."),
        P("regulators", "Voltage regulators on their heat sinks", b["regulators"], [op.move(9, (0, 0, 25), (0, 0.35)), op.move(9, (-115, -25, 0), (0.3, 1))], "mainboard", (512, 512),
          note="Four regulators share the load, each on its own black sheet."),
        *(P(i, n, b[i], [op.move(9, (0, 0, h), (t, t + 0.6))], "mainboard", note=note) for i, n, h, t, note in (
            ("ic_cpu", "Processor MOS 6502", 75, 0.4, "It runs at 1 MHz."),
            ("ic_io", "Interface chips 6520 and 6522", 60, 0.3, "Two 6520 and one 6522 serve the keyboard, the cassettes and the ports."),
            ("ic_video", "Video memory and character ROM", 45, 0.2, "They hold what is on the screen and the shapes of the characters."),
            ("ic_rom", "ROM chips", 60, 0.1, "BASIC and the operating system, in seven 6540 chips."),
            ("ic_ram", "RAM chips", 45, 0.0, "Sixteen 6550 chips make 8 KB."))),
        P("plug_keyboard", "Plug of the keyboard", b["plug_keyboard"], [op.move(2, (0, 0, 70)), op.move(4, (285, -150, 90), (0.2, 1))], note="Joins the keyboard to the main board."),
        P("plug_video", "Plug of the video lead", b["plug_video"], [op.move(2, (0, 0, 90)), op.move(5, (-250, -70, -30), (0.7, 1))], note="Carries the picture from the main board to the monitor."),
        P("plug_power", "Plug of the power lead", b["plug_power"], [op.move(2, (0, 0, 60)), op.move(5, (-215, -60, -20), (0.7, 1))], note="Brings the voltage of the transformer to the main board."),
        P("plug_tape", "Plug of the cassette unit", b["plug_tape"], [op.move(2, (-32, 0, 30)), op.move(4, (-160, -130, 150), (0.3, 1))], note="Joins the built-in cassette recorder to the main board."),
    ]  # fmt: skip
    return {
        "parts": parts,
        "steps": STEPS,
        "replaces": ["system", "deck", "monitor", "cables"],
        "at": (0, 0, 0),
        "cables": cables(),
    }


def cables():
    e = op.end
    kx, ky, _ = lay.KEYS
    sx, sy, _ = lay.SUPPLY
    vx, vy, _ = lay.VIDEO
    top = lay.ZT + 15
    cx, cy, _, _, th = lay.TRANS
    x1, y, z = lay.CAPACITOR[1:4]
    r = pet2001_inboard.unit
    plug = at(84, 341, pet2001_inmon.BOARD[4] - 19)
    cz = case.GLASS["cz"]
    return [
        {"wires": list(pet2001_inboard.KEY_WIRES), "r": 0.62, "a": e("keyboard", slope((16.5, -56.6, -13.6)), slope((0, 0.35, -0.94), True), (2.4, 0, 0)),
         "b": e("plug_keyboard", at(kx, ky, top), r(0, 0.6, 0.8), (2.54, 0, 0))},
        {"wires": ["#e8c83a", "#4f8a4a", "#d08040", "#e8e4d6"], "r": 0.75, "a": e("plug_video", at(vx, vy, top), r(0.1, 0.2, 1), (0, 2.54, 0)),
         "b": e("plug_supply", plug, (0, 0, -1), (2.6, 0, 0))},
        {"wires": ["#b87440", "#b87440"], "r": 0.8, "a": e("transformer", at(cx + 24, cy - 24.6, th + 31), r(0.4, 0.2, 0.9), (2.4, 0, 0)),
         "b": e("plug_supply", (plug[0] - 8, plug[1], plug[2]), (0, 0, -1), (1.8, 0, 0))},
        {"wires": ["#8a6a48", "#8a6a48", "#3a2a2e"], "r": 1.0, "a": e("transformer", at(cx + 6, cy - 24.6, th + 31), r(0.5, -0.7, 0.5), (12, 0, 0)),
         "b": e("plug_power", at(sx - 4, sy, top + 3), r(-0.5, 0.2, 0.84), (3.6, 0, 0))},
        {"wires": ["#c8284a", "#c8284a", "#2a2628"], "r": 1.0, "a": e("capacitor", at(x1 + 13, y, z + 6), r(0.1, -0.5, 0.85), (0, 5, 0)),
         "b": e("plug_power", at(sx + 5, sy, top + 3), r(-0.4, 0.2, 0.9), (3.2, 0, 0))},
        {"wires": ["#1c1c1f"], "r": 4.0, "a": e("datasette", slope((-122, 4, -17)), slope((0, 0.5, -0.86), True), (0, 1, 0)),
         "b": e("plug_tape", at(lay.X0 - 58, lay.TAPE[0], lay.ZT), (-1, 0, 0), (0, 1, 0))},
        {"wires": list(pet2001_inmon.SOCKET), "r": 1.3, "a": e("crt", at(16, 430, cz), r(0.9, 0.2, 0.3), (0, 0, 4)),
         "b": e("monitor_board", at(40, 396, 190), r(0.4, 0.3, 0.9), (4, 0, 0))},
        {"wires": list(pet2001_inmon.YOKE), "r": 0.8, "a": e("crt", at(43, 369, cz + 3), r(0.9, 0.3, -0.2), (0, 0, 9)),
         "b": e("monitor_board", at(34, 382, 190), r(0.3, 0.2, 0.9), (3, 0, 0))},
        {"wires": ["#d0ac86"], "r": 1.8, "a": e("crt", at(-75, 315, cz + 29), r(-0.55, 0.8, 0.2), (0, 0, 1)),
         "b": e("monitor_board", at(-66, 394, 248), r(0, 0.1, 1), (1, 0, 0))},
    ]  # fmt: skip
