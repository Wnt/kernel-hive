"""The home-built PC in the NZXT H500 taken apart: which object of the closed model goes with which part, the parts built anew, and the
order they come off. Everything is in the case's own frame (h500_case.py). The set-up is the one the closed model shows through the
glass: Techtesters' white build. Sources, sizes and estimates: h500.sources.md, "Inside".
"""

import geo
import openable as op
import pipeline as pl

from machines import h500_gpu as gpu
from machines import h500_inart as inart
from machines import h500_layout as lay
from machines import h500_n7 as n7
from machines import h500_steel as steel
from machines import h500_units as un

STEPS = [
    "Take off the glass and the right panel",
    "Unplug and take out the graphics card",
    "Lift out the liquid cooler with its radiator",
    "Take off the cable bar and the SSD trays",
    "Unplug the leads and draw them behind the tray",
    "Take the leads, the power supply and the drive cage out at the right",
    "Take out the case fans",
    "Unscrew the motherboard and lift it out",
    "Take the white covers off the motherboard",
    "Take out the memory, the processor and the battery, and open the graphics card",
]


def open_art(a):
    return {"inside": inart.artwork(a)}


def limits(obs):
    v = [q.co for ob in obs for q in ob.data.vertices]
    return [(min(c[i] for c in v), max(c[i] for c in v)) for i in range(3)]


def owner(ob):
    """Part of an object of the closed `system` group; None for what is built anew here."""
    n = ob.name.split(".")[0]
    x, y, z = (sum(e) / 2 for e in limits([ob]))
    if n in ("barslot", "sh1", "sh2", "shd"):
        return None
    if n == "bar":
        return "bar_cable"
    if n in ("sled", "sledw"):
        return "tray_ssd"
    if n == "p_shroud":
        return "tray_ssd" if z > steel.SHROUD_Z else None
    if n == "p_emboss":
        return "tray_ssd" if z < 140 else "bar_cable"
    if y < -170 and z > 440 and n in ("usbs", "p_usbp", "jk", "jh", "led"):
        return "board_ports"
    if n in ("scr", "sx") and y > 212 and (abs(z - 108.5) < 5 or abs(z - 34.5) < 5) and -72 < x < 72:
        return "screws_psu"
    return "chassis"


# --- ways out ---------------------------------------------------------------------------------------------


class Pose:
    """Where a part has gone: turned about its middle, then moved. Lets a part that hangs on it be sent to a place in the room."""

    def __init__(self):
        self.r, self.at, self.d = geo.Matrix.Identity(3), geo.Vector(), geo.Vector()

    def __call__(self, p):
        return self.r @ (geo.Vector(p) - self.at) + self.at + self.d


POSES = {}


def way(pid, step, a, b, box, first, to, turns=(), high=470.0, floor=0.0, parent=None):
    """`first` = moves in the part's own frame that free it; then up over what lies there, across and down to `to`, the middle in x and y,
    standing at height `floor`. `turns` are about the room's axes. The pattern is c4000d_open.way, with parents added."""
    pose = POSES.get(parent) or Pose()
    back = pose.r.transposed()
    t = lambda q: a + (b - a) * q  # noqa: E731
    out, share = [], 0.42 / len(first)
    gone = geo.Vector()
    for i, m in enumerate(first):
        out.append(op.move(step, m, (t(share * i), t(share * (i + 1)))))
        gone += geo.Vector(m)
    mid = geo.Vector([(p + q) / 2 for p, q in box])
    pts = [pose.r @ (geo.Vector((x, y, z)) - mid) for x in box[0] for y in box[1] for z in box[2]]
    low0 = min(p.z for p in pts)
    turn = geo.Matrix.Identity(3)
    for axis, deg in turns:
        turn = geo.Matrix.Rotation(geo.math.radians(deg), 3, geo.Vector(axis)) @ turn
    low1 = min((turn @ p).z for p in pts)
    now = pose(mid + gone)
    big = max(p.length for p in pts) if turns else -low0
    lift = max(0.0, high + big - now.z)
    for v, s in (
        ((0, 0, lift), (0.42, 0.58)),
        ((to[0] - now.x, to[1] - now.y, 0), (0.57, 0.83)),
        ((0, 0, floor - low1 - now.z - lift), (0.82, 1)),
    ):
        out.append(op.move(step, tuple(back @ geo.Vector(v)), (t(s[0]), t(s[1]))))
    # later turns must come out about the room's axes: written in the part's frame
    for i, (axis, deg) in enumerate(turns):
        out.append(
            op.hinge(step, tuple(mid), tuple(back @ geo.Vector(axis)), deg, (t(0.58 + 0.02 * i), t(0.8 + 0.02 * i)))
        )
    new = Pose()
    new.r, new.at = pose.r @ (back @ turn @ pose.r), mid
    new.d = geo.Vector((to[0], to[1], floor - low1)) - mid
    POSES[pid] = new
    return out


Z90, ZM90 = ((0, 0, 1), 90), ((0, 0, 1), -90)
LIE, FLAT = ((0, 1, 0), 90), 4.0  # leads: down on their side, the floor left free for the plugs on them
LIE_ALONG = ((1, -1, -1), -120)  # LIE and then Z90, as one turn: two turns about a point do not add up in the player
UP = ((1, 0, 0), -90)  # what looks to the front comes to look up


def go(step, *moves):
    """Moves one after the other, each with the share of the step it ends at."""
    out, at = [], 0.0
    for v, end in moves:
        if any(v):
            out.append(op.move(step, v, (at, end)))
        at = end
    return out


def motions(box, hinges):
    def w(n, step, a, b, first, to, turns=(), **k):
        return way(n, step, a, b, box[n], first, to, turns, **k)

    out = {
        "chassis": [],
        "panel_glass": w("panel_glass", 1, 0, 0.8, [(0, 6, 0), (-120, 0, 0)], (-340, 330), [Z90], high=6),
        "panel_right": w("panel_right", 1, 0.2, 1, [(0, 6, 0), (120, 0, 0)], (400, 400), [ZM90], high=6),
        "card_graphics": w(
            "card_graphics", 2, 0.3, 1, [(-19, 0, 0), (0, -9, 0), (-260, 0, 0)], (-280, -330), [Z90, UP], high=480
        ),
        "cooler": w(
            "cooler", 3, 0, 1, [(-11, 0, 0), (0, 12.5, 0), (-330, 0, 0)], (-440, -20), [((0, 0, 1), 62)], high=480
        ),
        "bar_cable": w("bar_cable", 4, 0, 0.75, [(-200, 0, 0)], (1030, 330), [Z90], high=480),
        "tray_ssd": w("tray_ssd", 4, 0.25, 1, [(0, 0, 5), (-330, 0, 0)], (590, -480), [Z90], high=480),
        # the leads are laid down on what was their side towards the right panel
        "cable_power": w(
            "cable_power", 6, 0.46, 0.8, [(0, 0, 0.1), (270, 0, 0)], (300, 215), [LIE], high=0, floor=FLAT
        ),
        "plugs_supply": w(
            "plugs_supply", 6, 0.46, 0.8, [(0, -15, 0), (230, 0, 0)], (235, 8), [((0, 0, 1), 180)], high=0
        ),
        "cable_front": w(
            "cable_front", 6, 0, 0.4, [(120, 0, 0), (200, 0, 0)], (570, 90), [LIE_ALONG], high=440, floor=FLAT
        ),
        "screws_psu": w("screws_psu", 6, 0.3, 0.7, [(0, 40, 0)], (420, -480), [UP], high=490),
        "psu": w("psu", 6, 0.74, 1, [(0, -17, 0), (190, 0, 0)], (260, -330), [], high=90),
        "cage": w("cage", 6, 0.28, 0.6, [(190, 0, 0)], (430, -330), [ZM90], high=0),
        "fan_rear": w("fan_rear", 7, 0, 0.8, [(0, -9, 0), (-280, 0, 0)], (565, -330), high=480),
        "fan_top": w(
            "fan_top", 7, 0.2, 1, [(-17, 0, 0), (0, 0, -20), (-300, 0, 0)], (700, -330), [((1, 0, 0), -90)], high=480
        ),
        "screws_board": w(
            "screws_board", 8, 0, 0.45, [(-150, 0, 0), (-120, 0, 0)], (920, -240), [((0, 1, 0), 90)], high=480
        ),
        "mainboard": w("mainboard", 8, 0.2, 1, [(0, -9, 0), (-280, 0, 0)], (830, 330), [Z90], high=480),
    }
    f = 0.0
    out["cover_low"] = w("cover_low", 9, 0.3, 0.9, [(-60, 0, 0)], (960, 50), [UP], parent="mainboard", floor=f)
    out["cover_corner"] = w("cover_corner", 9, 0.45, 1, [(-60, 0, 0)], (60, -480), [UP], parent="mainboard", floor=f)
    out["covers_m2"] = w("covers_m2", 9, 0, 0.5, [(-60, 0, 0)], (220, -490), [UP], parent="mainboard", floor=f)
    for i in range(4):
        out[f"ram_{i + 1}"] = w(
            f"ram_{i + 1}",
            10,
            0.06 * i,
            0.5 + 0.06 * i,
            [(-60, 0, 0)],
            (735, 100 - 46 * (3 - i)),
            [Z90, ((1, 0, 0), 0)],
            parent="mainboard",
            high=330,
        )
    out["socket_lever"] = [op.hinge(10, hinges[1], (0, 1, 0), 118, (0, 0.14))]
    out["socket_clamp"] = [op.hinge(10, hinges[0], (0, 1, 0), 104, (0.14, 0.3))]
    out["ic_cpu"] = w(
        "ic_cpu", 10, 0.3, 0.8, [(-70, 0, 0)], (-150, -460), [((1, 0, 0), -90)], parent="mainboard", high=330
    )
    out["battery"] = w(
        "battery", 10, 0.35, 0.85, [(-70, 0, 0)], (-90, -460), [((1, 0, 0), -90)], parent="mainboard", high=330
    )
    out["backplate_cpu"] = w(
        "backplate_cpu", 10, 0.4, 0.95, [(60, 0, 0)], (-240, -460), [((1, 0, 0), 90)], parent="mainboard", high=330
    )
    out["cooler_gpu"] = w("cooler_gpu", 10, 0.3, 1, [(0, 0, -60)], (0, -430), parent="card_graphics", high=0)
    # plugs: free of their sockets, then through the openings of tray and shroud; from step 6 on they go with their lead
    ax = n7.spot(*lay.ATX, 18)
    out["plug_atx"] = go(5, ((-17, 0, 0), 0.15), ((0, -53.9 + (28.6 + ax[1]) * -1, 0), 0.5), ((58.5, 0, 0), 0.95))
    e = [sum(q) / 2 for q in box["plug_eps"]]
    out["plug_eps"] = [
        *go(
            5,
            ((-16, 0, 0), 0.12),
            ((0, 170 - e[1], 0), 0.24),
            ((0, 0, 443.5 - e[2]), 0.44),
            ((88.4 - e[0] + 16, 0, 0), 0.74),
            ((0, 0, 396 - 443.5), 0.98),
        ),
        op.hinge(5, tuple(e), (0, 1, 0), 90, (0.24, 0.44)),
    ]
    g = [sum(q) / 2 for q in box["plug_gpu"]]
    out["plug_gpu"] = [
        *go(2, ((-31, 0, 0), 0.1), ((0, 0, 150 - g[2]), 0.3)),
        op.move(2, (47 - g[0] + 31, 0, 0), (0.8, 1)),
        op.move(2, (0, -44.5 - g[1], 0), (0.62, 0.8)),
        op.move(5, (0, 0, -23.2), (0, 0.16)),
        op.move(5, (10, 5, 0), (0.16, 0.4)),
        op.move(5, (0, 0, -17), (0.4, 0.6)),
    ]
    for n, y, s in (("plug_audio", 38, 0.1), ("plug_usb", 12, 0.05), ("plug_panel", -14, 0.0)):
        c = [sum(q) / 2 for q in box[n]]
        out[n] = [
            op.move(5, (-10.5, 0, 0), (s, s + 0.15)),
            op.move(5, (0, y - c[1], 0), (s + 0.15, s + 0.5)),
            op.move(5, (0, 0, 93 - c[2]), (s + 0.52, s + 0.88)),
        ]
    # on the floor each plug lies as low as its lead, and the port board stands on its long edge
    low = box["cable_front"][0][1] + 2
    for n in ("plug_audio", "plug_usb", "plug_panel"):
        out[n].append(op.move(6, (low - box[n][0][1] + 10.5, 0, 0), (0.24, 0.34)))
    c = [sum(q) / 2 for q in box["board_ports"]]
    out["board_ports"] = [
        op.move(6, (0, 0, -23.5), (0, 0.03)),
        op.hinge(6, tuple(c), (1, -1, 1), 120, (0.24, 0.34)),
        op.move(6, (low - 11.5 - c[0], -196 - c[1], 474 - c[2] + 23.5), (0.24, 0.34)),
    ]
    out["plug_gpu"].append(op.move(6, (30, 40, -64), (0.66, 0.78)))
    # free of the case, the processor's plug turns so that its wires run straight on
    out["plug_eps"] += [op.hinge(6, tuple(e), (0, 1, 0), 180, (0.62, 0.76)), op.move(6, (0, 0, 62), (0.62, 0.76))]
    out["plug_atx"].append(op.move(6, (-6, 0, 0), (0.62, 0.74)))
    return out


NAMES = {
    "chassis": ("Case", "NZXT H500. Front, top and lower left side are one piece of steel.", (2048, 2048)),
    "panel_glass": ("Glass panel", "Tempered glass, held by one thumbscrew at the back.", None),
    "panel_right": ("Right panel", "The leads run behind it.", (512, 512)),
    "card_graphics": ("Graphics card", "ASUS ROG Strix with the outputs of a GTX 1080. The grey pads touch the memory chips.", (512, 512)),
    "cooler_gpu": ("Graphics card cooler", "Heat pipes lie bare on the chip and carry the heat to two blocks of fins.", (512, 512)),
    "plug_gpu": ("Graphics power plugs", "Six and eight contacts.", None),
    "cooler": ("Liquid cooler", "NZXT Kraken X52. The pump sits on the processor. The loop is sealed: hoses and radiator stay together.", (1024, 512)),
    "fans_radiator": ("Radiator fans", "Two 120 mm fans blow through the radiator.", (512, 512)),
    "bar_cable": ("Cable bar", "Hides the opening the leads come through.", (512, 512)),
    "tray_ssd": ("SSD trays", "Two places for flat 2.5-inch drives, both empty.", (512, 512)),
    "cable_power": ("Power leads", "For the motherboard and the processor. They run behind the tray.", None),
    "plugs_supply": ("Plugs of the power supply", "The leads plug in here too, so only those in use are in the case.", None),
    "plug_atx": ("Motherboard power plug", "24 contacts.", None),
    "plug_eps": ("Processor power plug", "Eight contacts, at the top edge of the board.", None),
    "cable_front": ("Leads of the top ports", "From the sockets on top of the case to the motherboard.", None),
    "plug_usb": ("USB 3 plug", "Takes the two USB sockets on top to the motherboard.", None),
    "plug_audio": ("Audio plug", "For the headphone and microphone sockets.", None),
    "plug_panel": ("Power button plug", "For the power button and its lamp.", None),
    "board_ports": ("Board of the top ports", "Two USB sockets, headphones, microphone and the power switch.", None),
    "screws_psu": ("Power supply screws", "They hold the supply to the rear wall.", None),
    "psu": ("Power supply", "NZXT E850, 850 watts. Its fan draws air through a filter in the floor.", (512, 512)),
    "cage": ("Drive cage", "For two 3.5-inch disks. Empty here.", (512, 512)),
    "fan_rear": ("Rear fan", "NZXT Aer RGB, 120 mm. Blows warm air out.", (256, 256)),
    "fan_top": ("Top fan", "NZXT Aer RGB, 120 mm.", (256, 256)),
    "screws_board": ("Motherboard screws", "Nine, one in each hole of the ATX pattern.", None),
    "mainboard": ("Motherboard", "NZXT N7 Z370, with Intel's Z370 chipset.", (1024, 1024)),
    "cover_low": ("Lower motherboard cover", "Painted metal, with windows for the slots and the memory.", (512, 512)),
    "cover_corner": ("Upper motherboard cover", "Its holes let air to the heat sinks of the processor's supply.", (512, 512)),
    "covers_m2": ("Cover plates", "Behind them are the places of two M.2 drives and the battery.", (256, 256)),
    "ram_1": ("Memory 1", "DDR4 with lights along the edge.", None),
    "ram_2": ("Memory 2", "DDR4 with lights along the edge.", None),
    "ram_3": ("Memory 3", "DDR4 with lights along the edge.", None),
    "ram_4": ("Memory 4", "DDR4 with lights along the edge.", None),
    "socket_lever": ("Socket lever", "Holds the socket clamp down.", None),
    "socket_clamp": ("Socket clamp", "Presses the processor onto the springs of the socket.", None),
    "ic_cpu": ("Processor", "Intel, for the LGA1151 socket. It has flat gold pads; the springs are in the socket.", None),
    "battery": ("Battery", "Keeps the clock running.", None),
    "backplate_cpu": ("Cooler back plate", "Its four posts reach through the board and hold the pump.", None),
}  # fmt: skip
ON_BOARD = (
    "cover_low",
    "cover_corner",
    "covers_m2",
    "ram_1",
    "ram_2",
    "ram_3",
    "ram_4",
    "socket_lever",
    "socket_clamp",
    "ic_cpu",
    "battery",
    "backplate_cpu",
)
PARENT = dict.fromkeys(ON_BOARD, "mainboard") | {
    "cooler_gpu": "card_graphics",
    "fans_radiator": "cooler",
    "board_ports": "cable_front",
}
PARENT |= {"plug_atx": "cable_power", "plug_eps": "cable_power", "plug_gpu": "plugs_supply", "plug_usb": "cable_front", "plug_audio": "cable_front", "plug_panel": "cable_front"}  # fmt: skip


def leads(box):
    """Loose ends between the fixed bundles and their plugs, drawn by the player."""
    k, g = "#1d1d1f", "#2a2a2d"

    def lead(n, r, a, b, reach):
        return {
            "wires": [k if i % 3 else g for i in range(n)],
            "r": r,
            "a": op.end(*a),
            "b": op.end(*b),
            "reach": reach,
        }

    ax, e = [sum(q) / 2 for q in box["plug_atx"]], [sum(q) / 2 for q in box["plug_eps"]]
    q = [sum(v) / 2 for v in box["plug_gpu"]]
    xa, xe, xg = box["plug_atx"][0][0], box["plug_eps"][0][0], box["plug_gpu"][0][0]
    out = [
        lead(
            12,
            1.7,
            ("cable_power", un.ENDS["atx"], (-0.35, 0, 1), (0, 1.6, 0)),
            ("plug_atx", (xa, ax[1], ax[2]), (-1, -0.5, 0), (0, 0, 4.2)),
            [46, 26],
        ),
        lead(
            8,
            1.3,
            ("cable_power", un.ENDS["eps"], (0, 0, 1), (0, 2.2, 0)),
            ("plug_eps", (xe, e[1] + 2, e[2]), (-0.75, 0, 0.66), (0, 1.5, 0)),
            [90, 42],
        ),
        lead(
            14,
            1.3,
            ("plugs_supply", un.ENDS["gpu"], (0.2, -0.3, 1), (1.6, 0, 0)),
            ("plug_gpu", (xg, q[1], q[2]), (-1, -0.2, -0.5), (0, 2.6, 0)),
            [95, 34],
        ),
    ]
    for n, thick, count, x in (("atx_in", 1.7, 12, -17), ("eps_in", 1.3, 8, 33)):
        out.append(
            lead(
                count,
                thick,
                ("plugs_supply", (x, 46, 84.7), (0, -1, 0), (4.2 if count == 12 else 3, 0, 0)),
                ("cable_power", un.ENDS[n], (0, 0, -1), (0, 1.5, 0)),
                [34, 40],
            )
        )
    for n, r, d in (("plug_usb", 2.7, -4.0), ("plug_audio", 1.5, 5.2), ("plug_panel", 1.7, 1.4)):
        c = [sum(v) / 2 for v in box[n]]
        f, p = un.FRONT_END, un.PORT_END
        out.append(
            lead(
                1,
                r,
                ("cable_front", (f[0], f[1] + d, f[2] + d * 0.4), (-0.75, 0.6, 0.1), (0, 0, 0)),
                (n, (box[n][0][0], c[1], c[2]), (-0.7, -0.6, -0.5), (0, 0, 0)),
                [30, 14],
            )
        )
        x = {"plug_usb": 62, "plug_audio": 0, "plug_panel": 30}[n]
        out.append(
            lead(
                1,
                r,
                ("cable_front", (p[0], p[1] + d, p[2]), (-0.2, -0.3, 1), (0, 0, 0)),
                ("board_ports", (x, -186.5, 433), (0, 0.2, -1), (0, 0, 0)),
                [16, 14],
            )
        )
    return out


def open_kit(a, arts):
    from machines import h500 as mac
    from machines import h500_inside as inside

    shut = op.closed(mac.build(a, arts), "system")
    shut.pop("screen", None)
    m = {q.name: q for q in geo.bpy.data.materials if "." not in q.name}
    m["decal"] = m["clear"]
    m["dark"], m["galv"] = m["black"], m["steel"]
    m["inside"] = pl.material("inside", "#ffffff", 0.52, tex=f"{a}/h5_inside.png")
    m["inmetal"] = pl.material("inmetal", "#ffffff", 0.34, 0.6, tex=f"{a}/h5_inside.png")
    arts = arts | {"xt": arts["inside"]["xt"]}
    objs = {n: [] for n in NAMES}
    for n, obs in shut.items():
        for ob in obs:
            geo.move(ob, [-c for c in mac.AT])
            part = owner(ob) if n == "system" else n
            if part is None:
                geo.bpy.data.objects.remove(ob)
                continue
            if ob.name.split(".")[0] == "tray":
                steel.cut_tray(ob)
            if ob.name.split(".")[0] == "bar":
                steel.cut_bar(ob)
            objs[part].append(ob)

    def of(made, *names):
        """The named objects of what a closed builder makes; the rest goes."""
        keep = [o for o in made if o.name.split(".")[0] in names or (o.name.startswith("p_") and "p_" in names)]
        for o in made:
            if o not in keep:
                geo.bpy.data.objects.remove(o)
        return keep

    io = inside.io(m, arts)
    plate = [o for o in io if o.name.split(".")[0] == "ioplate"]
    made = inside.card(m, arts)
    drop = {"gpu", "gpucore", "gf", "gfh", "pcie", "p_gpuside", "p_gpuback"}
    bracket = of(made, *{o.name.split(".")[0] for o in made} - drop)
    made = inside.psu(m, arts)
    rear = of(made, *{o.name.split(".")[0] for o in made} - {"psu", "lead"})
    clamp, lever = n7.clamp(m, arts), n7.lever(m, arts)
    for n, obs in {
        "chassis": [*steel.roof(m, arts), *steel.front_frame(m), *plate],
        "card_graphics": gpu.card(m, arts, bracket),
        "cooler_gpu": gpu.cooler(m, arts),
        "plug_gpu": un.plug_gpu(m, arts),
        "cooler": un.cooler(m, arts),
        "fans_radiator": [o for p in un.RAD_FANS for o in un.aer(m, arts, p, un.INTO)],
        "cable_power": un.loom(m, arts),
        "plugs_supply": un.plugs_supply(m, arts),
        "plug_atx": un.plug_atx(m, arts),
        "plug_eps": un.plug_eps(m, arts),
        "cable_front": un.front_loom(m, arts),
        "plug_audio": un.plug_front(m, arts, 0),
        "plug_usb": un.plug_front(m, arts, 1),
        "plug_panel": un.plug_front(m, arts, 2),
        "board_ports": un.ports(m, arts, []),
        "psu": un.supply(m, arts, rear),
        "cage": steel.cage(m, arts),
        "fan_rear": un.aer(m, arts, un.REAR_FAN, un.INTO, "ring_rear"),
        "fan_top": un.aer(m, arts, un.TOP_FAN, un.DOWN, "ring_top"),
        "screws_board": [n7.screws(m, arts)],
        "mainboard": [*n7.board(m, arts), n7.back_frame(m, arts), *(o for o in io if o not in plate)],
        "cover_low": n7.cover_low(m, arts),
        "cover_corner": n7.cover_corner(m, arts),
        "covers_m2": n7.covers_m2(m, arts),
        "socket_clamp": [clamp[0]],
        "socket_lever": [lever[0]],
        "ic_cpu": [n7.processor(m, arts)],
        "battery": [n7.cell(m, arts)],
        "backplate_cpu": [n7.back_plate(m, arts)],
        **{f"ram_{i + 1}": n7.memory(m, arts, i) for i in range(4)},
    }.items():
        objs[n] += obs
    objs["mainboard"] = [n7.mixed(objs["mainboard"])]
    box = {n: limits(obs) for n, obs in objs.items()}
    ways = motions(box, (clamp[1], lever[1]))
    ways["fans_radiator"] = way(
        "fans_radiator",
        3,
        0.7,
        1,
        box["fans_radiator"],
        [(0, -120, 0)],
        (-510, -215),
        [((0, 0, 1), -62)],
        parent="cooler",
        high=0,
    )
    parts = [
        op.Part(n, title, objs[n], ways[n], parent=PARENT.get(n), ao=ao, note=note)
        for n, (title, note, ao) in NAMES.items()
    ]
    return {"parts": parts, "steps": STEPS, "replaces": ["system"], "at": mac.AT, "cables": leads(box)}
