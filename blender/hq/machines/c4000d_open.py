"""The home-built PC in the Corsair 4000D taken apart: which object of the closed model belongs to which part, the parts that are
built anew, and the order they come off. Everything is in the case's own frame (c4000d_case.py)."""

import geo
import openable as op

from machines import c4000d_gpu as gpu
from machines import c4000d_mb as mb
from machines import c4000d_rear as rear
from machines import c4000d_units as units
from machines.c4000d_case import S, B
from machines.c4000d_shop import Shop

STEPS = [
    "Take off the glass and the right panel",
    "Pull off the front panel and lift out the dust filters",
    "Unplug and take out the graphics card",
    "Unclip the fan and lift off the processor cooler",
    "Open the socket and take out the processor and the memory",
    "Lift off the cable cover and pull out the cables",
    "Take out the case fans",
    "Lift out the motherboard and pull out the processor cable",
    "Slide the power supply out at the right",
    "Take out the drive cage and the SSD brackets",
]


def open_art(a):
    from machines import c4000d_inart

    return c4000d_inart.artwork(a)


def span(pts):
    return [(min(c[i] for c in pts), max(c[i] for c in pts)) for i in range(3)]


def limits(obs):
    return span([q.co for ob in obs for q in ob.data.vertices])


def owner(ob):
    """Part that an object of the closed `system` group belongs to; None for what is made again or stood for the gloom inside."""
    n = ob.name.split(".")[0]
    lim = limits([ob])
    x, y, z = (sum(e) / 2 for e in lim)
    if n in ("net", "veil"):
        if n == "net" and y < S and lim[2][1] - lim[2][0] > 50:
            return "filter_front"
        return "filter_bottom" if z < 40 else None
    if n == "fan":
        return "fan_front" if y < 0 else "fan_rear"
    if n in ("tray", "pull"):
        return "filter_bottom"
    if n in ("cover", "corsair", "mark") and lim[2][0] >= 126 and x < 90 and y < 0:
        return "cover_cable"
    if n == "rail" and x > 0 and z < 60:  # hidden behind the door: made again, lower, as the photo shows it
        return None
    if n == "ledge" and any(abs(z - (466 - 197 - 20.25 * i - 1)) < 3 for i in (1, 2)):
        return None
    if (
        n == "cover" and y > B - 14 and any(abs(z - (466 - 197 - 20.25 * i + 6)) < 2 for i in (1, 2))
    ):  # feet of the card's own bracket
        return None
    if n == "scr" and y > B - 14 and (is_at(x, z, 136.5, 216.75) or is_at(x, z, 136.5, 237)):
        return None
    if n == "x" and y > B - 14 and (is_at(x, z, 136.5, 216.75) or is_at(x, z, 136.5, 237)):
        return None
    return "chassis"


def is_at(x, z, rx, dz):
    a, b = rear.R(rx, dz)
    return abs(a - x) < 2 and abs(b - z) < 2


def open_slots(ob, name):
    """Free the two slots of the graphics card. The closed model walls the recess off towards the glass; in the photo of the built machine
    the feet of the slot covers are seen from that side, so the way out is open there."""
    if name == "pocket":
        bm = geo.bmesh.new()
        bm.from_mesh(ob.data)
        side = [f for f in bm.faces if f.calc_center_median().x < -23.5 and 134 < f.calc_center_median().z < 279]
        geo.bmesh.ops.delete(bm, geom=side, context="FACES")
        bm.to_mesh(ob.data)
        bm.free()
        return
    y = B - rear.POCKET
    geo.cut(ob, [rear.box_cut(31.3, 207.5, 134.0, 247.3, 0.4, y - 4, y + 3, 1)])
    for i in (1, 2):
        dz = 197 + 20.25 * i
        geo.cut(ob, [rear.box_cut(133, dz - 8, 145, dz - 4.7, 0.2, y - 4, y + 3, 1)])


# --- ways out ---------------------------------------------------------------------------------------------

Z90, ZM90 = ((0, 0, 1), 90), ((0, 0, 1), -90)  # the glass side, or the right side, comes to look to the front


def spin(axis, deg):
    return geo.Matrix.Rotation(geo.math.radians(deg), 3, geo.Vector(axis))


def lying(pts, turns):
    """Limits after turns (axis, degrees, point), added up the way the player does it."""
    r, c = geo.Matrix.Identity(3), geo.Vector()
    for axis, deg, at in turns:
        q = spin(axis, deg)
        r, c = q @ r, c + geo.Vector(at) - q @ geo.Vector(at)
    return span([r @ p + c for p in pts])


def way(step, a, b, pts, first, to, turns=(), high=470.0, floor=0.0, pre=(0, 0, 0), swings=()):
    """`first` = moves (dx, dy, dz) that free the part, then up over what already lies there, across, and down to `to` (middle in x and y).
    `pre` and `swings` = moves and turns the part has made before."""
    t = lambda q: a + (b - a) * q  # noqa: E731
    out, share = [], 0.42 / len(first)
    for i, m in enumerate(first):
        out.append(op.move(step, m, (t(share * i), t(min(share * (i + 1), 1)))))
    rest = span(pts)
    mid = tuple((p + q) / 2 for p, q in rest)
    end = lying(pts, [*swings, *((axis, deg, mid) for axis, deg in turns)])
    gone = [pre[i] + sum(m[i] for m in first) for i in range(3)]
    lift = max(0.0, high - min(rest[2][0], end[2][0]) - gone[2])
    out.append(op.move(step, (0, 0, lift), (t(0.42), t(0.58))))
    out.append(op.move(step, (to[0] - sum(end[0]) / 2 - gone[0], 0, 0), (t(0.58), t(0.74))))
    out.append(op.move(step, (0, to[1] - sum(end[1]) / 2 - gone[1], 0), (t(0.72), t(0.84))))
    out.append(op.move(step, (0, 0, floor - end[2][0] - gone[2] - lift), (t(0.84), t(1))))
    for i, (axis, deg) in enumerate(turns):
        out.append(op.hinge(step, mid, axis, deg, (t(0.58 + 0.02 * i), t(0.8 + 0.02 * i))))
    return out


def motions(objs):
    pts = {n: [q.co for ob in obs for q in ob.data.vertices] for n, obs in objs.items()}
    box = {n: span(v) for n, v in pts.items()}

    def w(n, step, a, b, first, to, turns=(), **k):
        return way(step, a, b, pts[n], first, to, turns, **k)

    def edge(n, side):
        """Outer corner at the panel's front end, about which it swings."""
        return (box[n][0][side], box[n][1][0], 0)

    lie = ((0, 1, 0), 90)
    pin, nook = (0, 0, 1), (97, B - 118, 0)
    socket = mb.hinge()
    out = {
        "chassis": [],
        "panel_glass": [op.move(1, (-5, 0, 0), (0, 0.08)), op.hinge(1, edge("panel_glass", 0), pin, 7, (0.08, 0.25)), op.hinge(1, edge("panel_glass", 0), pin, -7, (0.4, 0.55)), *w("panel_glass", 1, 0.24, 0.9, [(-60, 0, 0), (-140, 0, 0)], (-480, 260), [Z90], high=6)],
        "panel_right": [op.hinge(1, edge("panel_right", 1), pin, -7, (0.1, 0.3)), op.hinge(1, edge("panel_right", 1), pin, 7, (0.5, 0.65)), *w("panel_right", 1, 0.3, 1, [(60, 0, 0), (140, 0, 0)], (560, 330), [ZM90], high=6)],
        "panel_front": w("panel_front", 2, 0, 0.6, [(0, -90, 0)], (270, 280), high=30),
        "filter_front": w("filter_front", 2, 0.25, 0.85, [(0, -120, 0)], (500, 280), high=30),
        "panel_filter": [op.move(2, (0, 0, 120), (0.3, 0.7))],
        "filter_bottom": w("filter_bottom", 2, 0.4, 1, [(0, 290, 0)], (690, 60), high=490),
        "screws_rear": [op.move(3, (0, 34, 0), (0, 0.12)), *w("screws_rear", 3, 0.1, 0.5, [(0, 40, 0)], (20, -330), [((1, 0, 0), 90)], high=520)],
        "cable_gpu": w("cable_gpu", 3, 0.05, 0.5, [(-17, 0, 0), (-90, 0, 0), (0, 0, 100), (-130, 0, 0)], (-590, -430), [((0, 1, 0), 90)]),
        "card_graphics": w("card_graphics", 3, 0.42, 1, [(-9, 0, 0), (-1, -4, 0), (-3.4, -4, 0), (0, -10, 0), (-190, 0, 0)], (-385, -170), [Z90, ((1, 0, 0), -90)]),
        "fan_cpu": w("fan_cpu", 4, 0, 0.55, [(-14, 0, 0), (-180, 0, 0)], (-620, -190)),
        "heatsink_cpu": w("heatsink_cpu", 4, 0.4, 1, [(-190, 0, 0)], (-620, 40), [Z90]),
        "latch_cpu": [op.hinge(5, socket, (0, 1, 0), 118, (0, 0.3))],
        "ic_cpu": w("ic_cpu", 5, 0.28, 0.85, [(-230, 0, 0)], (-190, -350), [Z90]),
        "ram_1": w("ram_1", 5, 0.42, 1, [(-230, 0, 0)], (-330, -350), [((0, 1, 0), 90)]),
        "cover_cable": w("cover_cable", 6, 0, 0.5, [(-240, 0, 0)], (-700, -60)),
        "cable_atx": [op.hinge(6, (99, B - 318, 0), pin, 34, (0.14, 0.26)), op.hinge(6, (99, B - 318, 0), pin, 30, (0.26, 0.4)), op.move(6, (28, 17, 0), (0.26, 0.4)), op.move(6, (25, -12, 0), (0.4, 0.46)), op.move(6, (137, -5, 0), (0.46, 0.58)), *w("cable_atx", 6, 0.38, 0.95, [(0, 0, 0)], (545, -505), [lie], pre=(190, 0, 0), swings=[(pin, 64, (99, B - 318, 0))])],
        "cable_cpu": [op.move(6, (-9, 0, 10.2), (0.3, 0.6)), op.move(8, (9, 0, -9.4), (0.46, 0.54)), op.hinge(8, nook, pin, 32, (0.54, 0.64)), op.move(8, (190, 0, 0), (0.64, 0.78)),
                      *w("cable_cpu", 8, 0.62, 1, [(0, 0, 0)], (215, -520), [lie], pre=(190, 0, 0.8), swings=[(pin, 32, nook)])],
        "fan_front": w("fan_front", 7, 0, 0.7, [(0, 12, 0), (-240, 0, 0)], (570, -320), high=610),
        "fan_rear": w("fan_rear", 7, 0.3, 1, [(-12, 0, 0), (0, -30, 0), (-220, 0, 0)], (715, -320), high=610),
        "mainboard": [op.hinge(8, (80, B - 13, 0), pin, -4, (0, 0.14)), op.hinge(8, (80, B - 13, 0), pin, 4, (0.32, 0.45)), *w("mainboard", 8, 0.05, 0.75, [(0, -22, 0), (-120, 0, 0), (-150, 0, 0)], (-385, 60), [Z90])],
        "psu": w("psu", 9, 0, 1, [(0, -23, 0), (0, 0, 7), (230, 0, 0)], (255, -255), [ZM90]),
        "drive_cage": w("drive_cage", 10, 0, 0.7, [(0, 0, 4.5), (230, 0, 0)], (440, -140), [ZM90]),
        "tray_1": [op.move(10, (95, 0, 0), (0.72, 0.95))],
        "tray_2": [op.move(10, (45, 0, 0), (0.72, 0.95))],
        "bracket_ssd_1": w("bracket_ssd_1", 10, 0.2, 0.85, [(200, 0, 0)], (570, -120), [ZM90]),
        "bracket_ssd_2": w("bracket_ssd_2", 10, 0.35, 1, [(200, 0, 0)], (665, -120), [ZM90]),
    }  # fmt: skip
    return out


NAMES = {
    "chassis": ("Case", "Corsair 4000D. The channel behind the motherboard holds the front panel's cables.", (2048, 2048)),
    "panel_glass": ("Glass panel", "Tempered glass. Two screws at the rear hold it.", None),
    "panel_right": ("Right panel", "Behind it run the cables.", (256, 256)),
    "panel_front": ("Front panel", "Pierced steel that lets the air through.", (512, 1024)),
    "filter_front": ("Front dust filter", "", None),
    "panel_filter": ("Top dust filter", "Held by magnets.", None),
    "filter_bottom": ("Bottom dust filter", "Slides out at the rear, under the power supply.", (256, 256)),
    "screws_rear": ("Screws", "Two for the graphics card, four for the power supply.", None),
    "cable_gpu": ("Graphics power cable", "Two 6-pin plugs feed the card.", None),
    "card_graphics": ("Graphics card", "Nvidia GeForce GTX 980. Its fan blows the warm air out at the rear.", (1024, 512)),
    "fan_cpu": ("Cooler fan", "120 mm, held to the fins by two wire clips.", (256, 256)),
    "heatsink_cpu": ("Processor cooler", "Gelid Tranquillo Rev.3: 45 fins on four heat pipes.", (512, 512)),
    "latch_cpu": ("Socket latch", "Presses the processor onto the socket's contacts.", None),
    "ic_cpu": ("Processor", "Intel Core for the LGA1150 socket. The contacts are flat, the springs are in the socket.", None),
    "ram_1": ("Memory", "One DDR3 module in one of four sockets.", (256, 256)),
    "cover_cable": ("Cable cover", "Hides the slot the cables come through.", (256, 512)),
    "cable_atx": ("Motherboard cable", "24 pins. With it the front fan's lead.", None),
    "cable_cpu": ("Processor power cable", "8 pins, along the top edge.", None),
    "fan_front": ("Front fan", "120 mm. Draws cool air in.", (256, 256)),
    "fan_rear": ("Rear fan", "120 mm. Blows warm air out.", (256, 256)),
    "mainboard": ("Motherboard", "ASUS Maximus VI Formula, with Intel's Z87 chipset under the grooved sink.", (1024, 1024)),
    "psu": ("Power supply", "Corsair RM850, 850 watts. Only the cables in use are plugged in.", (512, 512)),
    "drive_cage": ("Drive cage", "For two 3.5-inch disks. Two screws in the floor hold it.", (512, 512)),
    "tray_1": ("Lower drive tray", "Empty.", None),
    "tray_2": ("Upper drive tray", "Empty.", None),
    "bracket_ssd_1": ("Rear SSD bracket", "For a 2.5-inch drive. One screw holds it.", None),
    "bracket_ssd_2": ("Front SSD bracket", "For a 2.5-inch drive. One screw holds it.", None),
}  # fmt: skip
PARENT = {"tray_1": "drive_cage", "tray_2": "drive_cage", "latch_cpu": "mainboard"}


def fan_extras(s, m, x, z, y, face, lead):
    """What the closed fans lack: the motor plate on its arms, and the lead."""
    k = s.kit()
    units.struts(k, s, x, z, y, face)
    out = [s.done(k, "struts")]
    return [*out, geo.tube("lead", lead, 1.3, m["black"], 6, 4)]


def open_kit(a, arts):
    from machines import c4000d as mac

    built = mac.build(a, arts)
    shut = op.closed(built, "system")
    m = {q.name: q for q in geo.bpy.data.materials if "." not in q.name}
    m["dark"], m["galv"] = m["black"], m["steel"]
    s = Shop(a, arts | {"usbw": arts["usb3"], "usbk": arts["usb2"]}, m)
    objs = {n: [] for n in NAMES}
    shut.pop("screen", None)
    for n, obs in shut.items():
        for ob in obs:
            geo.move(ob, [-c for c in mac.AT])
            part = owner(ob) if n == "system" else n
            base = ob.name.split(".")[0]
            if part is None:
                geo.bpy.data.objects.remove(ob)
                continue
            if base in ("pocket", "pfloor"):
                open_slots(ob, base)
            objs[part].append(ob)
    x, z = rear.R(149.3, 94)
    for n, obs in {
        "chassis": [*units.shield(s, m), *units.lip(m), *units.far_wall(m), *units.guide(s, m), *(geo.box("ledge", (7.0, 1.4, h), (-23, B - 11.3, 466 - 197 - 20.25 * i + 5 - h), m["black"], 0.3, 1) for i, h in ((1, 12), (2, 2.4)))],
        "filter_front": units.filter_frame(m),
        "screws_rear": gpu.screws(m, s),
        "cable_gpu": gpu.leads(s, m),
        "card_graphics": gpu.card(s, m),
        "fan_cpu": units.fan_cpu(s, m),
        "heatsink_cpu": units.cooler(s, m),
        "latch_cpu": mb.latch(s),
        "ic_cpu": mb.cpu(s),
        "ram_1": mb.memory(s),
        "cable_atx": units.cable_atx(s, m),
        "cable_cpu": units.cable_cpu(s, m),
        "fan_front": fan_extras(s, m, 0, 232, S + 29.8, 1, [(52, S + 30, 286), (56, S + 32, 292), (58, S + 36, 282), (57, S + 36, 250), (54, S + 36, 262), (55, S + 38, 290), (52, S + 38, 268), (52, S + 37, 236)]),
        "fan_rear": fan_extras(s, m, x, z, B - 28.2, -1, [(16, B - 29, 424), (24, B - 36, 434), (44, B - 44, 440), (60, B - 48, 438), (68, B - 48.5, 430)]),
        "mainboard": mb.mainboard(s, m),
        "psu": units.supply(s, m),
        "drive_cage": units.cage(m),
        "tray_1": units.tray(m, 0),
        "tray_2": units.tray(m, 1),
        "bracket_ssd_1": units.ssd(s, m, 0),
        "bracket_ssd_2": units.ssd(s, m, 1),
    }.items():  # fmt: skip
        objs[n] += obs
    go = motions(objs)
    parts = [
        op.Part(n, title, objs[n], go[n], parent=PARENT.get(n), ao=ao, note=note)
        for n, (title, note, ao) in NAMES.items()
    ]
    return {"parts": parts, "steps": STEPS, "replaces": ["system"], "at": mac.AT}
