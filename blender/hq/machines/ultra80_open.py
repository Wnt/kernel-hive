"""Sun Ultra 80 taken apart: which object belongs to which part, and the order they come off (service manual 805-6618, chapters 6 to 10).
Everything here is in the enclosure's own frame (ultra80_case); the closed objects are brought back into it first."""

import geo
import openable as op
import pipeline as pl

from machines import ultra80_boards as bd
from machines import ultra80_frame as fr
from machines import ultra80_inart as inart
from machines import ultra80_layout as lay

STEPS = [
    "Lift off the access panel",
    "Take off the front bezel, top and right cover",
    "Slide out the drive cage at the top front",
    "Lift out the hard disk and its bay",
    "Lift out the DC-to-DC converter and the memory riser",
    "Take off the air guide and the fans",
    "Pull the four processors and unscrew the shroud",
    "Unplug the disk cable and pull the cards",
    "Slide the power supply out at the rear",
    "Take out the main board",
]


def open_art(a):
    return inart.artwork(a)


def limits(obs):
    v = [q.co for ob in obs for q in ob.data.vertices]
    return [(min(c[i] for c in v), max(c[i] for c in v)) for i in range(3)]


def owner(ob):
    """Part that an object of the closed `system` group belongs to."""
    n = ob.name.split(".")[0]
    x, y, z = (sum(e) / 2 for e in limits([ob]))
    if n == "cfront" or (n == "flange" and x < -90):  # made again: perforated, and open beside the cards
        return None
    if n in ("bottom", "roof", "pan", "foot", "rear", "rib", "ribs", "lance", "tongue") or y < 262 or x < -99:
        return "chassis"
    if x > 13.5:
        return "psu"
    if n.startswith(("d_i_", "d_label", "vent")):
        return "chassis"
    if z > 226:
        return "mainboard" if x > -30 else "chassis"
    return "card_audio" if z > 145 else "card_graphics" if z > 124 else "chassis"


def unhook(ob):
    """Take away the folded-in back of a cover's stepped front edge and its two end faces: it reaches into the sheet metal."""
    me = ob.data
    inner = max(abs(v.co.x + 21) for v in me.vertices) - 29.6
    drop = [
        p
        for p in me.polygons
        if len(p.vertices) > 4 or all(abs(abs(me.vertices[i].co.x + 21) - inner) < 0.1 for i in p.vertices)
    ]
    bm = geo.bmesh.new()
    bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    geo.bmesh.ops.delete(bm, geom=[bm.faces[p.index] for p in drop], context="FACES")
    bm.to_mesh(me)
    bm.free()


def go(step, a, b, by):
    return op.move(step, by, (a, b))


def turn(step, a, b, at, axis, deg):
    return op.hinge(step, at, axis, deg, (a, b))


FRONT = ((0, 0, 1), -90)  # what looked to the front of the tower now looks to the viewer
# The tower turns its open side to the viewer and stands in the middle of the table, a little back: everything has room beside and before it.
AXIS, BACK = 22, 290
ROOT = [turn(1, 0, 0.32, (0, 0, 0), (0, 0, 1), 90), go(1, 0, 0.32, (AXIS + 330, BACK - 40, 0))]


def spot(x, z, up=0):
    """A place on the table (x to the right of its middle, z towards the viewer) in the turned enclosure's own axes."""
    return -BACK - z, AXIS - x, up


def fly(step, a, b, c, to, out, spin=None, high=345.0, along=False):
    """Out of the open side, up over what already lies there, across, and down to `to` (middle in x and y, underside in z).
    along: first sideways, then towards the viewer."""
    t = lambda q: a + (b - a) * q  # noqa: E731
    mid = [(p + q) / 2 for p, q in c]
    half = (c[2][1] - c[2][0]) / 2
    lift = max(0.0, high + half - mid[2])
    drop = to[2] + half - mid[2] - lift
    dx, dy = to[0] - mid[0] + out, to[1] - mid[1]
    across = (
        [go(step, t(0.44), t(0.66), (0, dy, 0)), go(step, t(0.64), t(0.82), (dx, 0, 0))]
        if along
        else [go(step, t(0.46), t(0.8), (dx, dy, 0))]
    )
    way = [
        go(step, t(0), t(0.32), (-out, 0, 0)),
        go(step, t(0.28), t(0.5), (0, 0, lift)),
        *across,
        go(step, t(0.78), t(1), (0, 0, drop)),
    ]
    if spin:
        way.append(turn(step, t(0.42), t(0.66), mid, *spin))
    return way


def card(step, a, b, c, to, forward):
    """A card leaves its slot, its bracket clears the rear sheet, and it flies like the other parts."""
    c = [tuple(q + d for q in lim) for lim, d in zip(c, (-14, -forward, 0), strict=True)]
    e = (b - a) * 0.08
    return [
        go(step, a, a + e, (-14, 0, 0)),
        go(step, a + e, a + 2 * e, (0, -forward, 0)),
        *fly(step, a + 2 * e, b, c, to, 170),
    ]


def tower(unhooked=0.0):
    """Motions of what the Ultra 80 and the Blade 1000 share. The covers stand behind, on both sides of the tower."""
    return {
        "chassis": [],
        "panel_access": [*([go(1, 0.32, 0.36, (0, unhooked, 0))] if unhooked else []), turn(1, 0.36, 0.5, (-127, 0, 6.5), (0, 1, 0), -12), go(1, 0.46, 0.64, (-470, 0, 60)), turn(1, 0.56, 0.66, (-127, 0, 6.5), (0, 1, 0), 12),
                         go(1, 0.62, 0.78, (0, 560, 134)), turn(1, 0.74, 0.9, (-108.5, 20, 229), (0, 0, 1), 180), go(1, 0.88, 1, (794, 0, 0))],
        "panel_bezel": [go(2, 0, 0.2, (0, -170, 0)), turn(2, 0.2, 0.4, (-21, -280, 220), (0, 0, 1), -90), go(2, 0.2, 0.3, (-280, 0, 0)), go(2, 0.28, 0.4, (0, 320, 0)), go(2, 0.78, 0.9, (0, -580, 0)), go(2, 0.86, 1, (426, 0, 0))],
        "panel_top": [go(2, 0.1, 0.35, (0, 0, 190))],
        # behind the tower and out beside it, then round to show its outer side
        "panel_right": [go(2, 0.1, 0.18, (76, 0, 0)), go(2, 0.18, 0.42, (0, -588.5, 0)), go(2, 0.42, 0.54, (-467, 0, 0)), turn(2, 0.52, 0.68, (91, 10.5, 229), (0, 0, 1), 180), go(2, 0.66, 0.78, (508, 0, 0)), go(2, 0.76, 0.86, (0, 38, 200))],
        "drive_bracket": [go(3, 0.35, 0.75, (0, -170, 0))],
        "drive_optical": [go(3, 0.6, 1, (0, -200, 0))],
                "psu": [go(9, 0.54, 0.7, (0, 420, 0)), go(9, 0.7, 0.76, (-67, 0, 0)), turn(9, 0.76, 0.88, (67, 178.5, 225), (0, 0, 1), -90), go(9, 0.76, 0.9, (0, 178, 0)), go(9, 0.9, 1, (10, 0, 0))],
    }  # fmt: skip


def motions(box):
    f = lambda n, *q, **k: fly(*q[:3], box[n], *q[3:], **k)  # noqa: E731
    way = tower() | {
        "cable_drives": f("cable_drives", 3, 0, 0.45, spot(575, 270), 200),
        "drive_floppy": [go(3, 0.6, 1, (0, -200, 0))],
        "drive_disk": f("drive_disk", 4, 0, 0.55, spot(396, 250), 190),
        "drive_bay": f("drive_bay", 4, 0.45, 1, spot(400, -95), 240),
        "cable_power": [go(5, 0.06, 0.16, (-34, 0, 0)), go(5, 0.26, 0.42, (0, -112, -3)), go(5, 0.42, 0.56, (86, 0, 0))],
        "cable_power_2": [go(5, 0, 0.1, (-34, 0, 0)), go(5, 0.1, 0.2, (0, -26, 34)), go(5, 0.2, 0.3, (80, 0, 0)), go(5, 0.3, 0.4, (0, 0, -90))],
        "converter": f("converter", 5, 0.08, 0.6, spot(690, 70), 180),
        "riser": f("riser", 5, 0.45, 0.88, spot(-80, 200), 170),
        "ram_1": [go(5, 0.86, 1, (0, 0, 66))],
        "air_guide": f("air_guide", 6, 0, 0.42, spot(805, 60), 150),
        "fan_1": f("fan_1", 6, 0.24, 0.66, spot(175, 110), 190, spin=FRONT),
        "fan_2": f("fan_2", 6, 0.4, 0.82, spot(320, 110), 190, spin=FRONT),
        "fan_bracket": [go(6, 0.54, 0.58, (0, -12, 0)), *f("fan_bracket", 6, 0.58, 1, spot(552, -100), 200, spin=FRONT)],
        "shroud": f("shroud", 7, 0.6, 1, spot(740, -100), 160),
        "cable_disk": [go(8, 0, 0.12, (0, -52, 0)), *f("cable_disk", 8, 0.12, 0.5, spot(95, 310), 240)],
        "card_graphics": card(8, 0.2, 0.76, box["card_graphics"], spot(-520, -40), 6),
        "card_audio": card(8, 0.4, 1, box["card_audio"], spot(-280, 60), 12),
        "mainboard": [go(10, 0, 0.14, (0, -40, 0)), go(10, 0.14, 0.4, (-260, 0, 0)), go(10, 0.36, 0.5, (0, 0, 130)), go(10, 0.5, 0.76, (0, 443, 0)), go(10, 0.74, 0.9, (260, 0, 0)), go(10, 0.88, 1, (0, 0, -148))],
    }  # fmt: skip
    way["psu"] = [m | {"span": [(q - 0.54) / 0.46 for q in m["span"]]} for m in way["psu"]]
    for i, (x, z) in enumerate(((-610, 105), (-440, 105), (-610, 255), (-440, 255))):
        way[f"ic_cpu_{4 - i}"] = f(f"ic_cpu_{4 - i}", 7, 0.13 * i, 0.13 * i + 0.4, spot(x, z), 150)
    return way


NAMES = {
    "chassis": ("Chassis", "Steel frame. A partition separates the boards from the drives.", (1024, 1024)),
    "panel_access": ("Access panel", "The whole left side. A label inside shows how to add processors and memory.", (512, 512)),
    "panel_bezel": ("Front bezel", "Air enters through the four curved openings.", (1024, 1024)),
    "panel_top": ("Top cover", "Covers the boards and the drives from above.", (256, 256)),
    "panel_right": ("Right cover", "Bulges out over the power supply.", (512, 512)),
    "drive_bracket": ("Drive cage", "Holds a CD-ROM and a diskette drive. The middle bay is free.", (512, 512)),
    "drive_optical": ("CD-ROM drive", "32-speed, on the SCSI bus.", (256, 256)),
    "drive_floppy": ("Diskette drive", "3.5-inch diskettes.", (256, 256)),
    "cable_drives": ("Drive cables", "SCSI cable in clear film, power and lamp leads.", None),
    "drive_disk": ("Hard disk", "18 GB at 10,000 rpm. Pulled out by its handle.", (256, 256)),
    "drive_bay": ("Disk bay", "Room for two disks. The green holder keeps the torque driver.", (512, 512)),
    "cable_power": ("Main power plug", "Leaves with the power supply.", None),
    "cable_power_2": ("Second board plug", "Feeds the front edge of the main board.", None),
    "converter": ("DC-to-DC converter", "Makes the low voltage for the processors. Two finger holes to lift it by.", (512, 512)),
    "riser": ("Memory riser", "Carries half of the sixteen memory modules.", (512, 512)),
    "ram_1": ("Riser memory", "Eight modules. Memory is fitted four modules at a time.", (512, 256)),
    "air_guide": ("Air guide", "Leads the upper fan's air into the processor shroud.", (256, 256)),
    "fan_1": ("Processor fan", "120 mm. Blows through the shroud.", (256, 256)),
    "fan_2": ("Card fan", "120 mm. Cools the cards.", (256, 256)),
    "fan_bracket": ("Fan bracket", "Its slots also hold the front edges of long cards.", (512, 512)),
    "ic_cpu_4": ("Processor 3", "UltraSPARC II at 450 MHz on its own board.", (256, 256)),
    "ic_cpu_3": ("Processor 2", "UltraSPARC II at 450 MHz on its own board.", (256, 256)),
    "ic_cpu_2": ("Processor 1", "UltraSPARC II at 450 MHz on its own board.", (256, 256)),
    "ic_cpu_1": ("Processor 0", "UltraSPARC II at 450 MHz on its own board.", (256, 256)),
    "shroud": ("Processor shroud", "Keeps the cooling air on the four processors.", (512, 512)),
    "card_graphics": ("Graphics card", "Elite3D: two boards that take up two card slots.", (512, 512)),
    "card_audio": ("Audio module", "Sockets for headphones, line in, line out and microphone.", None),
    "cable_disk": ("Disk cable", "Runs from the main board to the disk bay.", None),
    "psu": ("Power supply", "670 watts. Slides out at the rear by its handle.", (512, 512)),
    "mainboard": ("Main board", "Four processor slots, two graphics and four PCI slots, and eight more memory modules.", (768, 768)),
}  # fmt: skip
PARENT = {
    "drive_optical": "drive_bracket",
    "drive_floppy": "drive_bracket",
    "ram_1": "riser",
    "cable_power": "psu",
    "cable_power_2": "psu",
}


def leads(ends):
    """Live leads of the power supply. The thick bundle comes through the sheet behind the main board, swings out over the memory
    and back to its plug, as in Sun's photo; the thin red and white one hangs in a loop above its plug. Behind the sheet: ESTIMATE."""
    red, orange, brown, black, white = "#c8202c", "#e8661c", "#6e3a22", "#1a1a1c", "#e6e2d8"
    big = [orange] * 3 + [red] * 5 + [brown] * 2 + [black] * 4
    small = [red, white, white, red, white, white, red, white, black, white]
    return [
        {
            "wires": big,
            "r": 2.5,
            "a": op.end("psu", (40, 31, 416), (-0.12, -1, -0.03), (0.7, 0, 2.3)),
            "b": op.end("cable_power", ends[0], (-1, -0.7, 0), (0, -5.0, 0)),
            "reach": [150, 135],
        },
        {
            "wires": small,
            "r": 1.05,
            "a": op.end("psu", (40, 31, 404), (-0.2, -1, 0), (0.7, 0, 1.5)),
            "b": op.end("cable_power_2", ends[1], (-1, -0.5, 0.5), (0, 2.6, 0)),
            "reach": [120, 80],
        },
    ]


def open_kit(a, arts):
    from machines import ultra80 as mac

    shut = op.closed(mac.build(a, arts), "system")
    s = fr.Shop(pl.material("inside", "#ffffff", 0.52, tex=f"{a}/u80_inside.png"), arts["u80"])
    objs = {n: [] for n in NAMES}
    for n, obs in shut.items():
        for ob in obs:
            geo.move(ob, [-c for c in mac.AT_UNIT])
            part = owner(ob) if n == "system" else n
            if ob.name.startswith("ribs") and n in ("panel_access", "panel_right"):
                unhook(ob)
            if part:
                objs[part].append(ob)
    plugs = [bd.power_plug(s, i) for i in (0, 1)]
    for n, obs in {
        "chassis": [*fr.chassis(s), *fr.speaker(s), fr.slot_tabs(s, range(2, 7))], "psu": fr.power_supply(s), "drive_bracket": fr.peripheral_cage(s), "drive_optical": fr.optical_drive(s),
        "drive_floppy": fr.floppy_drive(s), "drive_disk": fr.disk(s), "drive_bay": [*fr.drive_cage(s), *fr.torque_tool(s)], "fan_bracket": fr.fan_bracket(s, lay.CARD_Z[1:]),
        "fan_1": fr.fan(s, 0, [(-107, -66, 172), (-113.6, -70, 163), (-113.8, -84, 157), (-113, -96, 157)]), "fan_2": fr.fan(s, 1, [(-107, -66, 141), (-113.6, -68, 150), (-113.8, -72, 156), (-113, -74, 157)]),
        "cable_power": plugs[0][0], "cable_power_2": plugs[1][0], "cable_disk": bd.disk_cable(s), "cable_drives": bd.drive_cables(s), "converter": bd.converter(s), "riser": bd.riser(s), "ram_1": bd.riser_memory(s),
        "air_guide": bd.air_guide(s), "shroud": bd.shroud(s), "card_graphics": [*bd.graphics(s), fr.slot_tabs(s, [1])], "card_audio": [*bd.audio(s), fr.slot_tabs(s, [0])], "mainboard": [*bd.mainboard(s), *bd.board_memory(s)],
        **{f"ic_cpu_{i + 1}": bd.processor(s, i) for i in range(4)},
    }.items():  # fmt: skip
        objs[n] += obs
    # behind the louvres' blades of the closed panel, wherever they end
    deep = max(b[0][1] for b in (limits([ob]) for ob in objs["panel_access"]) if b[0][1] < -118)
    objs["panel_access"] += bd.panel_lining(s, min(deep + 0.5, -119.0))
    floor = max(limits([ob])[2][1] for ob in objs["chassis"] if ob.name.startswith("bottom"))
    objs["chassis"] += bd.floor_label(s, floor + 0.3)
    fr.galvanise(s, objs["chassis"])
    way = motions({n: limits(obs) for n, obs in objs.items()})
    parts = [
        op.Part(n, title, objs[n], way[n], parent=PARENT.get(n), ao=ao, note=note)
        for n, (title, note, ao) in NAMES.items()
    ]
    return {
        "parts": parts,
        "steps": STEPS,
        "replaces": ["system"],
        "at": mac.AT_UNIT,
        "motions": ROOT,
        "cables": leads([p[1] for p in plugs]),
    }
