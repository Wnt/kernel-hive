"""Xerox 6085 processor that comes apart: which piece belongs to which part, the steps and the motions.

The closed machine's own functions (xdr6085_unit, xdr6085_rear) make what the visitor has already seen; the insides are
in xdr6085_cards and xdr6085_units. The order is that of the service manual, REP 4.1 to 4.16: xdr6085.sources.md."""

import math

import bpy
import commodore as cbm
import openable as op
import pipeline as pl

from machines import merge, place
from machines import xdr6085_cards as cards
from machines import xdr6085_rear as rear
from machines import xdr6085_unit as unit
from machines import xdr6085_units as units

STEPS = [
    "Swing down the rear cover",
    "Take off the cable clamp",
    "Pull out the fan tray",
    "Slide out the power supply",
    "Slide out the rigid disk",
    "Pull out the five cards",
    "Take off the front cover",
    "Take off the side covers",
    "Lift off the top cover",
    "Take off the backplane shield",
    "Lift out the backplane",
    "Pull the boot and ID chips",
]


def extra_materials(m, a):
    return m | {
        "boards": pl.material("boards", "#ffffff", 0.46, tex=f"{a}/xdr_boards.png"),
        "bits": pl.material("bits", "#ffffff", 0.5, tex=f"{a}/xdr_inside.png"),
        "galv": pl.material("galv", "#b4b9ba", 0.4, 0.7, tex=f"{a}/xdr_sheet.png"),
    }


def middle(ob):
    v = [ob.matrix_world @ q.co for q in ob.data.vertices]
    return [sum(q[i] for q in v) / len(v) for i in range(3)]


def open_kit(m, a, arts, at, rz):
    m = extra_materials(m, a)
    uv, rects, br = arts["in_uv"], arts["in"], arts["boards"]
    q = (m, uv, rects)
    covers = {
        "front": unit.front_cover(m),
        "left": unit.side_cover(m, -1),
        "right": unit.side_cover(m, 1),
        "top": unit.top_cover(m),
        "rear": rear.rear_cover(m, arts),
    }
    plates = [rear.card(m, arts, i) for i in range(1, 6)]
    clamp = rear.clamp(m, arts)
    face = rear.supply(m, arts)
    fixed = [o for o in face if o.name.startswith(("typeplate", "typerail", "p_type"))]
    face = [o for o in face if o not in fixed]
    low = [o for o in face if middle(o)[2] < 200 and not o.name.startswith("fill_")]
    high = [o for o in face if o not in low and not o.name.startswith("fill_")]
    frame, k = units.cage(*q)
    base = [*unit.base(m), *unit.switch_module(m, arts), *rear.frame(m), *fixed]
    boards, chips = cards.iop(m, uv, rects, br)
    inner = [
        cards.dcm(m, uv, rects, br),
        cards.meb(m, uv, rects, br),
        cards.mpb(m, uv, rects, br),
        boards,
        cards.option(*q),
    ]
    sw = arts["swatch"]
    base = [
        *[o for o in base if not o.name.startswith("fill_")],
        *units.sheets(m, frame),
        k.make("bits_base", m["bits"]),
    ]
    tray = units.fan_tray(*q)
    for group in (base, clamp, low, high, *plates, *covers.values()):
        cbm.swatch(group, sw, m["plate"])
    cbm.swatch(tray, {n: uv["fanblack"] for n in ("black",)}, m["bits"])
    merge([*base], [(m["steel"], m["galv"])])
    # directions of the turned processor, on the desk
    t = math.radians(rz)
    ax, ay = (math.cos(t), math.sin(t)), (-math.sin(t), math.cos(t))

    def turn(p):
        return (p[0] * ax[0] + p[1] * ay[0], p[0] * ax[1] + p[1] * ay[1], p[2])

    def mv(step, x=0.0, y=0.0, z=0.0, a=0.0, b=1.0):
        return op.move(step, turn((x, y, z)), (a, b))

    def hinge(step, p, axis, deg, a=0.0, b=1.0):
        return op.hinge(step, turn(p), turn(axis), deg, (a, b))

    P = op.Part  # noqa: N806
    parts = [
        P("base", "Chassis", base, ao=(1024, 1536), note="Zinc-plated steel. The power switch and the reset button stay on it."),
        P("panel_rear", "Rear cover", covers["rear"],
          [hinge(1, ((rear.XC + rear.XE) / 2, rear.COVER - 4, 62), (1, 0, 0), -94, 0, 0.6), mv(1, y=40, a=0.55, b=0.7), mv(1, x=-190, a=0.68, b=0.92), mv(1, z=-25, a=0.88)], ao=(512, 1024),
          note="Squeeze the two arrows together and it swings down. Hides the power supply and the disk."),
        P("retainer", "Air intake retainer", [o for o in clamp if o.name.startswith(("intake", "ifins", "iscrew", "islit"))], [mv(2, y=45, a=0.4, b=0.6), mv(2, x=270, y=40, a=0.55)], ao=(512, 128),
          note="Two screws hold it over the edge of the fan tray."),
        P("clamp", "Cable clamp", [o for o in clamp if not o.name.startswith(("intake", "ifins", "iscrew", "islit"))],
          [hinge(2, (-unit.W / 2 + 6, rear.COVER - 8, 40), (0, 0, 1), 38, 0, 0.35), hinge(2, (-unit.W / 2 + 6, rear.COVER - 8, 40), (0, 0, 1), -38, 0.6)], "retainer", ao=(512, 128),
          note="Keeps all the cables together at the foot. One thumbscrew."),
        P("fan", "Fan tray", tray, [mv(3, y=330, a=0, b=0.85), mv(3, z=-15, a=0.85)], ao=(768, 768), note="Three fans. They draw air in at the foot and blow it up past the cards."),
        P("psu", "Power supply", units.supply(*q, high), [mv(4, y=315, a=0, b=0.7), mv(4, x=-125, y=20, a=0.65)], ao=(1024, 1024), note="Slot C6. Its circuit board plugs straight into the backplane. The display takes its mains from here."),
        P("hdd", "Rigid disk", units.disk(*q, low), [mv(5, y=325)], ao=(1024, 1024), note="Slot C7. 5¼-inch drive of 10 to 80 MB; a small board joins it to the backplane."),
    ]  # fmt: skip
    names = [
        ("dcm", "Display and memory card", "Slot C1. Draws the picture and holds the first 1 MB of memory."),
        ("meb", "Memory expansion card", "Slot C2. 90 memory chips in five rows, all in sockets."),
        (
            "mpb",
            "Mesa processor card",
            "Slot C3. The processor itself: about 160 standard chips round four 2901 arithmetic chips.",
        ),
        (
            "iop",
            "Input and output card",
            "Slot C4. An Intel 80186 looks after network, diskettes, keyboard, disk and printer.",
        ),
        (
            "option",
            "Option stiffener",
            "Slot C5. A PC emulator or a laser printer board can be screwed to it; none is fitted here.",
        ),
    ]
    for i, ((pid, name, note), rearplate, body) in enumerate(zip(names, plates, inner, strict=True)):
        go = [
            mv(6, y=310, a=0.06 * i, b=0.5 + 0.06 * i),
            mv(6, x=(330, 235, 145, 60, 0)[i], y=(0, 30, 60, 90, 0)[i], a=0.5 + 0.03 * i),
        ]
        parts.append(P(f"card_{pid}", name, [*rearplate, *body], go, ao=(512, 768), note=note))
    parts += [
        P("panel_front", "Front cover", covers["front"], [mv(7, y=-265, a=0, b=0.7), mv(7, x=-300, a=0.6)], ao=(1024, 1024), note="Two screws at the foot, then straight forward."),
        P("panel_left", "Left side cover", covers["left"], [hinge(8, (-unit.W / 2, 0, 472), (0, 1, 0), 12, 0, 0.3), mv(8, x=-2.4, a=0, b=0.3), mv(8, z=-9, a=0.3, b=0.42), mv(8, x=-170, a=0.4), mv(8, z=9, a=0.7), hinge(8, (-unit.W / 2, 0, 472), (0, 1, 0), -12, 0.7)], ao=(1024, 1024), note="Two screws at the foot. Its lugs hook under the top cover."),
        P("panel_right", "Right side cover", covers["right"], [hinge(8, (unit.W / 2, 0, 472), (0, 1, 0), -12, 0, 0.3), mv(8, x=2.4, a=0, b=0.3), mv(8, z=-9, a=0.3, b=0.42), mv(8, x=170, a=0.4), mv(8, z=9, a=0.7), hinge(8, (unit.W / 2, 0, 472), (0, 1, 0), 12, 0.7)], ao=(1024, 1024), note="Two screws at the foot, like the left one."),
        P("panel_top", "Top cover", covers["top"], [mv(9, z=170)], ao=(1024, 1024), note="Diskette and tape units can clip onto it."),
        P("shield", "Backplane shield", cards.shield_plate(m), [mv(10, y=-280, a=0, b=0.8), mv(10, x=130, a=0.5)], ao=(512, 512), note="Plain steel sheet with seven holes."),
        P("screws_backplane", "Backplane screws", cards.screws(*q), [mv(11, y=-40, a=0, b=0.25), mv(11, y=-150, a=0.25)], note="Eight come out. The ninth, in the middle, stays."),
        P("backplane", "Backplane", cards.backplane(m, uv, rects, br), [mv(11, y=-150, a=0.25)], ao=(1024, 1536), note="Everything plugs into this board. There is hardly a cable inside the machine."),
        P("chips", "Boot, ID and settings chips", chips, [mv(12, x=-34)], "card_iop", note="The ID chip holds the machine's own network number, so it must move along to a new card."),
    ]  # fmt: skip
    kept = {o for p in parts for o in p.objs}
    for o in list(bpy.data.objects):
        if o not in kept:
            bpy.data.objects.remove(o)
    place(list(kept), (0, 0, 0), rz)
    return {
        "parts": parts,
        "steps": STEPS,
        "replaces": ["system"],
        "cables": [],
        "at": at,
        "motions": [op.move(1, (0, -212, 0), (0, 0.4))],
    }  # drawn forward on the table: most of it comes out at the rear
