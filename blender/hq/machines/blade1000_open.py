"""Sun Blade 1000 taken apart: which object belongs to which part, and the order they come off (service manual 816-3217, chapters 6 to 8).
Everything here is in the enclosure's own frame (ultra80_case); the closed objects are brought back into it first. The chassis, the
power supply, the fans and the disk bay are those of the Ultra 80 (ultra80_frame.py), and so are the helpers of the motions."""

import geo
import openable as op
import pipeline as pl

from machines import blade1000_bezel as front
from machines import blade1000_boards as bb
from machines import blade1000_inart as inart
from machines import ultra80_boards as bd
from machines import ultra80_case as uc
from machines import ultra80_frame as fr
from machines import ultra80_layout as u80
from machines.ultra80_open import card, fly, go, limits, over, turn, unhook

STEPS = [
    "Lift off the access panel",
    "Take off the front bezel, top and right cover",
    "Slide out the drive cage at the top front",
    "Lift out the hard disks and their bay",
    "Take out the fans and their bracket",
    "Squeeze the two tabs and lift off the shroud cover",
    "Loosen the green screws and pull both processors",
    "Pull the disk cable, the cards and the memory",
    "Unplug the power leads and slide out the power supply",
    "Take out the main board and unscrew the shroud",
]
PORTS = (
    "dshell",
    "dface",
    "jack",
    "flange",
    "hdshell",
    "hdface",
    "cheek",
    "can",
    "finger",
    "tongue",
    "rj",
    "rjc",
    "d_usb2",
    "d_fw",
    "d_fc",
)


def open_art(a):
    return inart.artwork(a)


def owner(ob):
    """Part that an object of the closed `system` group belongs to."""
    n = ob.name.split(".")[0]
    x, y, z = (sum(e) / 2 for e in limits([ob]))
    if n == "cfront" or (n == "flange" and x < -90):  # made again: perforated, and open beside the cards
        return None
    if n in PORTS and x > -30 and z > 165:
        return "mainboard"
    if n in ("bottom", "roof", "pan", "foot", "rear", "rib", "ribs", "lance", "tongue") or y < 262 or x < -99:
        return "chassis"
    if x > 13.5:
        return "psu"
    if n.startswith(("d_", "vent")) or z > 165:
        return "chassis"
    return "card_audio" if z > 145 else "card_graphics" if z > 124 else "chassis"


def drive_of(ob):
    """The fronts of the DVD drive and the card reader come with their drives, not with the bezel."""
    if ob.name.split(".")[0] in ("skin", "drivebezel", "filler"):
        return None
    lim = limits([ob])
    for part, bay in (("drive_optical", front.BAYS[0]), ("drive_reader", front.BAYS[2])):
        if all(
            bay[2 * i] + (uc.XC if i == 0 else 0) <= lim[2 * i][j] <= bay[2 * i + 1] + (uc.XC if i == 0 else 0)
            for i in (0, 1)
            for j in (0, 1)
        ):
            return part
    return None


def upright(c, x, y):
    """Place on the floor for something that turns its open side up: `fly` measures from the unturned height."""
    return x, y, ((c[0][1] - c[0][0]) - (c[2][1] - c[2][0])) / 2


def under(step, a, b, c, to, out):
    """Like `fly`, but down to the floor at once and along it, below the drives that hang out at the front."""
    t = lambda q: a + (b - a) * q  # noqa: E731
    mid = [(p + q) / 2 for p, q in c]
    return [go(step, t(0), t(0.25), (-out, 0, 0)), go(step, t(0.25), t(0.5), (0, 0, to[2] - c[2][0])), turn(step, t(0.3), t(0.5), mid, (0, 0, 1), 90), go(step, t(0.5), t(0.78), (0, to[1] - mid[1], 0)),
            go(step, t(0.76), t(1), (to[0] - mid[0] + out, 0, 0))]  # fmt: skip


def motions(box):
    f = lambda n, *q, **k: fly(*q[:3], box[n], *q[3:], **k)  # noqa: E731
    ram = box["ram"]
    return {
        "chassis": [],
        "panel_access": [go(1, 0, 0.05, (0, 1.2, 0)), turn(1, 0.05, 0.3, (-127, 0, 6.5), (0, 1, 0), -12), go(1, 0.21, 0.5, (-470, 0, 60)), turn(1, 0.4, 0.6, (-127, 0, 6.5), (0, 1, 0), 12), turn(1, 0.55, 0.85, (-120, 20, 229), (0, 0, 1), -90),
                         go(1, 0.5, 1, (60, 430, 130))],
        "panel_bezel": [go(2, 0, 0.3, (0, -170, 0)), go(2, 0.25, 0.8, (345, -80, 0)), turn(2, 0.4, 0.8, (-21, -280, 220), (0, 0, 1), -14)],
        "panel_top": [go(2, 0.2, 0.6, (0, 0, 190))],
        "panel_right": [go(2, 0.2, 0.3, (8, 0, 0)), go(2, 0.3, 0.6, (0, 0, 480)), go(2, 0.55, 0.85, (392, 330, 0)), turn(2, 0.6, 0.85, (100, 20, 229), (0, 0, 1), -90), go(2, 0.82, 1, (0, 0, -480))],
        "drive_bracket": [go(3, 0, 0.45, (0, -200, 0))],
        "drive_optical": [go(3, 0.35, 0.7, (0, -230, 0))],
        "drive_reader": [go(3, 0.35, 0.7, (0, -230, 0))],
        "cable_drives": [go(3, 0.45, 0.5, (-22, 0, 0)), go(3, 0.5, 0.6, (0, -88, 0)), *under(3, 0.6, 1, box["cable_drives"], (110, -620, 0), 200)],
        "drive_disk_1": f("drive_disk_1", 4, 0, 0.42, (-212, -770, 0), 190),
        "drive_disk_2": f("drive_disk_2", 4, 0.2, 0.62, (-70, -770, 0), 190, high=170, along=True),
        "drive_bay": f("drive_bay", 4, 0.5, 1, (-212, -590, 0), 240),
        "fan_1": over(5, 0, 0.5, box["fan_1"], (600, -330, 0)),
        "fan_2": over(5, 0.2, 0.7, box["fan_2"], (727, -330, 0)),
        "fan_bracket": [go(5, 0.44, 0.5, (0, -12, 0)), *over(5, 0.5, 1, box["fan_bracket"], (690, -70, 0))],
        "shroud_cover": f("shroud_cover", 6, 0, 1, (-545, -150, 0), 160),
        "ic_cpu_1": f("ic_cpu_1", 7, 0, 0.7, (-600, -500, 0), 170),
        "ic_cpu_2": f("ic_cpu_2", 7, 0.3, 1, (-600, -660, 0), 170),
        "cable_disk": [go(8, 0, 0.06, (-22, 0, 0)), go(8, 0.06, 0.14, (0, -88, 0)), *f("cable_disk", 8, 0.14, 0.42, (120, -760, 0), 240, high=230, along=True)],
        "card_graphics": card(8, 0.15, 0.62, box["card_graphics"], (-598, -345, 0), 6),
        "card_audio": card(8, 0.3, 0.8, box["card_audio"], (-290, -170, 0), 12),
        "ram": f("ram", 8, 0.5, 1, upright(ram, -345, -340), 170, spin=((1, 1, -1), 120)),  # contacts down, chips to the front
        # the plug is longer than the opening behind the board is wide: it goes through end first
        "cable_power": [go(9, 0, 0.08, (-34, 0, 0)), go(9, 0.17, 0.22, (0, 0, 20)), go(9, 0.22, 0.34, (-26, -82, 0)), turn(9, 0.22, 0.34, (-14, 64, 397), (0, 0, 1), -65), go(9, 0.34, 0.46, (112, 0, 0)), turn(9, 0.44, 0.54, (-14, 64, 397), (0, 0, 1), 65)],
        "cable_power_2": [go(9, 0, 0.09, (-34, 0, 0)), go(9, 0.09, 0.15, (0, -116, 0)), go(9, 0.15, 0.24, (92, 0, 0)), go(9, 0.24, 0.32, (0, 0, -110))],
        "psu": [go(9, 0.54, 0.67, (0, 420, 0)), go(9, 0.65, 0.73, (0, 0, 470)), go(9, 0.72, 0.8, (185, 0, 0)), go(9, 0.79, 0.91, (0, -470, 0)), go(9, 0.9, 1, (0, 0, -470))],
        "mainboard": [go(10, 0, 0.1, (0, -28, 0)), go(10, 0.1, 0.35, (-280, 0, 0)), go(10, 0.32, 0.5, (0, 0, 300)), go(10, 0.48, 0.66, (-180, 150, 0)), turn(10, 0.5, 0.66, (-5, 124, 226), (0, 0, 1), 90),
                      go(10, 0.66, 0.76, (0, 0, -110))],
        "shroud": [go(10, 0.76, 0.9, (-150, 0, 0)), go(10, 0.9, 1, (0, 0, -330))],
    }  # fmt: skip


NAMES = {
    "chassis": ("Chassis", "The same steel frame as in the Ultra 80. A partition separates the boards from the drives.", (1024, 1024)),
    "panel_access": ("Access panel", "The whole left side.", (512, 512)),
    "panel_bezel": ("Front bezel", "Air enters through the four waves.", (1024, 1024)),
    "panel_top": ("Top cover", "Covers the boards and the drives from above.", (256, 256)),
    "panel_right": ("Right cover", "Bulges out over the power supply.", (512, 512)),
    "drive_bracket": ("Drive cage", "Holds the DVD drive and the card reader. The middle bay is free.", (512, 512)),
    "drive_optical": ("DVD drive", "Reads DVDs and CDs, on the SCSI bus.", (256, 256)),
    "drive_reader": ("Smart card reader", "Reads a chip card pushed in at the front.", (256, 256)),
    "cable_drives": ("Drive cables", "Ribbons and power leads of the two drives.", None),
    "drive_disk_1": ("Hard disk 0", "Fibre Channel disk. Pulled out by its handle.", (256, 256)),
    "drive_disk_2": ("Hard disk 1", "The second of the two disks that fit.", (256, 256)),
    "drive_bay": ("Disk bay", "Room for two disks. The green holder keeps a torque driver.", (512, 512)),
    "fan_1": ("Processor fan", "120 mm. Blows straight into the shroud.", (256, 256)),
    "fan_2": ("Card fan", "120 mm. Cools the cards.", (256, 256)),
    "fan_bracket": ("Fan bracket", "Its slots also hold the front edges of long cards.", (512, 512)),
    "shroud_cover": ("Shroud cover", "Held by two tabs. Its pockets leave room for the green screws.", (512, 512)),
    "ic_cpu_1": ("Processor 0", "UltraSPARC III with its cache memory, under a large heat sink.", (512, 512)),
    "ic_cpu_2": ("Processor 1", "A second UltraSPARC III. The machine also runs with one.", (512, 512)),
    "shroud": ("Processor shroud", "Keeps the cooling air on the processors. Six screws hold it to the main board.", (512, 512)),
    "card_graphics": ("Graphics card", "Elite3D: two boards that take up two card slots.", (512, 512)),
    "card_audio": ("Audio module", "Sockets for headphones, line in, line out and microphone.", None),
    "ram": ("Memory", "Four modules. Memory is fitted four modules at a time.", (512, 256)),
    "cable_disk": ("Disk cable", "Fibre Channel, from the main board to the disk bay.", None),
    "cable_power": ("Main power plug", "Leaves with the power supply.", None),
    "cable_power_2": ("Second board plug", "Feeds the upper edge of the main board.", None),
    "psu": ("Power supply", "670 watts. Slides out at the rear by its handle.", (512, 512)),
    "mainboard": ("Main board", "Two processor connectors, eight memory sockets, two graphics and four PCI slots.", (768, 768)),
}  # fmt: skip
PARENT = {
    "drive_optical": "drive_bracket",
    "drive_reader": "drive_bracket",
    "cable_power": "psu",
    "cable_power_2": "psu",
    "shroud": "mainboard",
}


def leads(ends):
    """Live leads of the power supply: the thick bundle comes through the sheet behind the main board, bows out past the memory and back
    to its plug, as in both photos; the thin red and white one runs above it. Behind the sheet: ESTIMATE."""
    red, orange, brown, black, white = "#c8242a", "#d9702c", "#7a5230", "#1c1c1e", "#e6e2d8"
    big = [black] * 3 + [red] * 4 + [brown] * 4 + [orange] * 4
    small = [red, white, white, red, white, black, white, red]
    return [
        {
            "wires": big,
            "r": 2.6,
            "a": op.end("psu", (40, 31, 416), (-0.25, -1, -0.03), (0.7, 0, 2.3)),
            "b": op.end("cable_power", ends[0], (-1, -0.75, 0), (0, -5.0, 0)),
            "reach": [150, 145],
        },
        {
            "wires": small,
            "r": 1.05,
            "a": op.end("psu", (40, 31, 404), (-0.2, -1, 0), (0.7, 0, 1.5)),
            "b": op.end("cable_power_2", ends[1], (-1, -0.8, 0.1), (0, -3.4, 0)),
            "reach": [130, 80],
        },
    ]


def open_kit(a, arts):
    from machines import blade1000 as mac

    shut = op.closed(mac.build(a, arts), "system")
    s = fr.Shop(pl.material("inside", "#ffffff", 0.52, tex=f"{a}/b1k_inside.png"), arts["b1k"])
    objs = {n: [] for n in NAMES}
    for n, obs in shut.items():
        for ob in obs:
            geo.move(ob, [-c for c in mac.AT_UNIT])
            part = owner(ob) if n == "system" else n
            if n == "panel_bezel":
                part = drive_of(ob) or n
            if ob.name.startswith("ribs") and n in ("panel_access", "panel_right"):
                unhook(ob)
            if part:
                objs[part].append(ob)
    plugs = [bb.power_plug(s, n) for n in ("J3601", "J3603")]
    face = {n: max(limits([ob])[1][1] for ob in objs[n]) for n in ("drive_optical", "drive_reader")}
    for n, obs in {
        "chassis": [*fr.chassis(s), *fr.speaker(s), fr.slot_tabs(s, range(2, 7))], "psu": fr.power_supply(s), "drive_bracket": fr.peripheral_cage(s),
        "drive_optical": bb.optical_drive(s, face["drive_optical"]), "drive_reader": bb.card_reader(s, face["drive_reader"]), "drive_disk_1": fr.disk(s), "drive_disk_2": fr.disk(s, (136.7, 165.2)),
        "drive_bay": [*fr.drive_cage(s), *fr.torque_tool(s)], "fan_bracket": fr.fan_bracket(s, u80.CARD_Z[1:]),
        "fan_1": fr.fan(s, 0, [(-107, -66, 172), (-113.6, -70, 163), (-113.8, -84, 157), (-113, -96, 157)]), "fan_2": fr.fan(s, 1, [(-107, -66, 141), (-113.6, -68, 150), (-113.8, -72, 156), (-113, -74, 157)]),
        "cable_power": plugs[0][0], "cable_power_2": plugs[1][0], "cable_disk": bb.disk_cable(s), "cable_drives": bb.drive_cables(s), "shroud": bb.shroud(s), "shroud_cover": bb.shroud_cover(s),
        "ic_cpu_1": bb.processor(s, 0), "ic_cpu_2": bb.processor(s, 1), "ram": bb.memory(s), "card_graphics": [*bd.graphics(s), fr.slot_tabs(s, [1])], "card_audio": [*bb.audio(s), fr.slot_tabs(s, [0])],
        "mainboard": bb.mainboard(s),
    }.items():  # fmt: skip
        objs[n] += obs
    # behind the louvres' blades of the closed panel, wherever they end
    deep = max(b[0][1] for b in (limits([ob]) for ob in objs["panel_access"]) if b[0][1] < -118)
    inner = min(deep + 0.5, -119.0)
    objs["panel_access"] += bb.panel_lining(s, inner)
    floor = max(limits([ob])[2][1] for ob in objs["chassis"] if ob.name.startswith("bottom"))
    objs["chassis"] += bd.floor_label(s, floor + 0.3) + bb.hook_slots(s, inner + 5.2, floor + 0.2)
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
        "cables": leads([p[1] for p in plugs]),
    }
