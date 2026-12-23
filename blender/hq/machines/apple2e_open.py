"""Apple IIe taken apart: what is under the lid. The closed model gives the case, the keys, the rear panel and its
sockets; this file adds the rest, as in the machine the closed model follows: a beige Enhanced IIe for 115 V with
the main board of 1982 (820-0064), a Disk II interface card in slot 6, the mouse card in slot 4 and the extended
80-column card in the auxiliary connector. Sources, sizes and estimates: apple2e.sources.md, "Inside".
"""

import math

import commodore
import geo
import keyboard as kb
import openable as op
import pipeline as pl

from machines import apple2e, apple2e_inart
from machines import apple2e_boards as pcb
from machines import apple2e_case as case
from machines import apple2e_inside as inside
from machines import apple2e_layout as lay

try:
    from mathutils import Vector
except ImportError:
    Vector = None

FACE = -7.3  # middle of the block of keys
SLAB = 2.0  # middle of the black body under the keys and Reset
PSU = (-149.0, -71.0, 188.0, 419.0, 4.2, 65.6)  # left, right, front, rear, bottom, top
SHELL_SCREWS = [(s * x, y) for s in (-1, 1) for x, y in ((182.6, 125), (182.6, 259), (184.4, 412.7))]
PSU_SCREWS = [(-143.3, 211.6), (-75.3, 211.6), (-76.8, 407.2)]
STUDS = [(x, y) for x in (-167, 171) for y in (38, 107)]
SPEAKER = (-82.0, 99.0)


def open_art(a):
    return apple2e_inart.artwork(a)


# --- the closed machine's own objects ----------------------------------------------------------


def middle(o):
    """Middle of an object's box in the case frame."""
    c = [v.co for v in o.data.vertices]  # bound_box still has the place before the last move
    return [(min(p[i] for p in c) + max(p[i] for p in c)) / 2 - (case.Y0 if i == 1 else 0) for i in range(3)]


def sort(system):
    """Rear sockets, supply plate and screws go to the part that carries them."""
    s = {n: [] for n in ("base", "board", "psu", "mouse", "screws_case", "screws_psu")}
    for o in system:
        x, y, z = middle(o)
        name = o.name.split(".")[0]
        to = "base"
        if name in ("rear", "cover", "base", "bent"):
            pass
        elif name in ("screw", "cross") and z < 4:
            to = "screws_psu" if any(abs(x - a) + abs(y - b) < 3 for a, b in PSU_SCREWS) else "screws_case"
        elif y > 430 and z < 51 and -146 < x < -78:
            to = "psu"
        elif y > 430 and z < 30 and 78 < x < 150:
            to = "board"
        elif y > 430 and z < 47 and 30 < x < 49.5:
            to = "mouse"
        s[to].append(o)
    return s


def inner_skin(obs, by, mat):
    """The same sheet once more, a hair further in: bare metal inside, grained paint outside."""
    out = []
    for o in obs:
        q = o.copy()
        q.data = o.data.copy()
        q.name = "skin"
        geo.bpy.context.collection.objects.link(q)
        q.data.materials.clear()
        q.data.materials.append(mat)
        for f in q.data.polygons:
            f.material_index = 0
        out.append(geo.move(q, by))
    return out


# --- new parts, in the case frame -------------------------------------------------------------


def base_inside(m, arts):
    k = pcb.Kit(arts)
    for x, y in ((-32.1, 335.9), (34, 327.6), (94.1, 327.8), (-56.5, 160.4), (87.1, 200.9), (148.7, 159)):
        k.at(x, y, 0).tube([(4.6, 3.9), (4.6, 5.0), (3.0, 5.2), (3.0, lay.BZ - 1.65)], "nylon", "z", 10)
    for x in (-53.4, 8.9, 68.1, 150.4):
        k.at(x, 425, 0).tube([(3.4, 3.9), (3.4, lay.BZ - 1.65)], "plate", "z", 6)
    for x, y in SHELL_SCREWS:  # raised seats of the shell screws, a slot before and behind each
        k.at(x, y, 3.96).tube([(3.0, 0), (3.0, 0.05)], "holes", "z", 12)
        for s in (-1, 1):
            k.at(x, y + s * 10, 3.96).box(9, 2.2, 0.05, "holes")
    out = [k.make("bits_base", m["inside"]), *inside.clips(m), *inside.foot_squares(m)]
    out.append(
        geo.prism("toplip", [(442.0, 82.0), (442.0, 83.2), (433.0, 84.6), (433.0, 83.4)], "x", -176, 176, m["alu"])
    )
    return out


def shell_inside(m, arts, shell):
    """Posts for the case screws and the four studs of the keyboard; the skin inside is painted dark."""

    def within(f):
        c, n = f.center, f.normal
        y = c.y - case.Y0
        if abs(c.x) < 141 and 20 < y < 119 and abs(n.z) < 0.6 and c.z > 50:
            return False  # rim of the keyboard opening
        if n.z < -0.5:
            return c.z > 20
        return (n.x * c.x < 0 and abs(n.x) > 0.5 and abs(c.x) > 168) or (n.y > 0.5 and y < 12)

    def channel(f):
        c, n, y = f.center, f.normal, f.center.y - case.Y0
        return (n.z < -0.5 and c.z > 90) or (n.y > 0.5 and y < 431) or (n.y < -0.5 and y > 443)

    for o in shell:
        if o.name.startswith("shell"):
            commodore.paint(o, m["inpaint"], within)
        elif o.name.startswith("crossbar"):
            commodore.paint(o, m["inpaint"], channel)
        elif o.name.startswith("lid"):
            commodore.paint(o, m["inpaint"], lambda f: f.normal.z < -0.5 and f.center.z > 60)
    k = pcb.Kit(arts)
    for x, y in SHELL_SCREWS:
        s = 1 if x > 0 else -1
        k.at(x, y, 0).box(12.5, 15, 40, "kbblack", z=5.4, x=s * 1.5, floor=True)
        k.box(9, 16, 1.0, "plate", z=4.4, floor=True)
    for x, y in STUDS:
        z = case.deck(y)
        k.at(x, y, z - 6.9, 0, 0, case.DECK_DEG).tube([(3.2, 0), (3.2, 4.4)], "brass", "z", 10)
    return [k.make("bits_shell", m["inside"])]


def lay_on(obs):
    """From the flat frame of the keys to the slope of the deck, as apple2e_keys.py does it."""
    y1 = case.CUT[3] - 0.2
    for o in obs:
        kb.tilt_onto(o, case.DECK_DEG, y1, case.deck(y1) - 6.6)
    return obs


def keyboard_inside(m, arts):
    k = pcb.Kit(arts)
    y = -47.6
    k.at(SLAB, y, 0).box(316, 98, 7.6, "kbblack", z=-9.2)  # key switches side by side, seen as one dark block
    k.box(318, 100, 1.6, "phenol2", z=-11.0)
    w, d = 159.0, 50.0
    k.quad([(w, -d, -11.05), (-w, -d, -11.05), (-w, d, -11.05), (w, d, -11.05)], "kb_b")
    for s in (-1, 1):  # folded edges of the steel plate
        k.box(322, 1.2, 6.0, "kbblack", y=s * 51.4, z=-7.4, floor=True)
    k.at(FACE + 118, y + 44, -17.0).box(36, 6, 6.0, "chip", floor=True)
    y1 = case.CUT[3] - 0.2
    ends = []
    for x_in, x_out in ((SLAB - 158, -177), (SLAB + 158, 181)):
        studs = [(x, (y - y1) / math.cos(math.radians(case.DECK_DEG))) for x, y in STUDS if x * x_in > 0]
        ends.append(inside.ear(m, x_in, x_out, studs, -1.4))
    return lay_on([k.make("bits_kb", m["inside"]), *ends])


def keyboard_screws(m, arts):
    k = pcb.Kit(arts)
    for x, y in STUDS:
        z = case.deck(y) - 8.1
        k.at(x, y, z, 0, 0, case.DECK_DEG).tube([(1.4, -2.2), (3.0, -1.4), (3.2, 0), (1.6, 0.2)], "solder", "z", 10)
    return [k.make("bits_kbscrews", m["inside"])]


def keyboard_plug(m, arts):
    a, h = next(b[1:3] for b in lay.main_board().bits if b[0] == "keys")
    k = pcb.Kit(arts, (lay.BX + a, lay.BY + h, lay.BZ))
    k.at(rz=90).box(37, 6.2, 9.0, "conngrey", z=3.0, floor=True)
    k.box(35, 8.0, 2.6, "conngrey", z=12.0)
    return [k.make("bits_kbplug", m["inside"])], (lay.BX + a, lay.BY + h, lay.BZ + 14.6)


def supply(m, arts):
    x0, x1, y0, y1, z0, z1 = PSU
    xm = (x0 + x1) / 2
    body = geo.box("psu", (x1 - x0, y1 - y0, z1 - z0), (xm, (y0 + y1) / 2, z0), m["anod"], 1.3, 2)
    sx, sz = apple2e.rear.SUPPLY
    w, h, t = 65.4, 39.9, 1.2
    neck = [((w, 23.4, t), (sx, 430.6, sz + h / 2 - t)), ((w, 23.4, t), (sx, 430.6, sz - h / 2)),
            ((t, 23.4, h), (sx - w / 2 + t / 2, 430.6, sz - h / 2)), ((t, 23.4, h), (sx + w / 2 - t / 2, 430.6, sz - h / 2))]  # fmt: skip
    out = [body, *(geo.box("neck", s, at, m["anod"], 0) for s, at in neck)]
    k = pcb.Kit(arts)
    k.at(-109.5, 354, z1 + 0.06).label("supply", 57, 102)
    for x in (x0 + 7, x1 - 7):  # rivet holes in the top
        for y in (y0 + 14, (y0 + y1) / 2 + 6, y1 - 7):
            k.at(x, y, z1).tube([(2.2, 0), (2.2, 0.1), (1.3, 0.12, "holes"), (1.3, 0.13)], "goldlit", "z", 10)
    for x, turn in ((x0, 180), (x1, 0)):  # three screws a side, low down
        for y in (y0 + 12, (y0 + y1) / 2, y1 - 14):
            k.at(x, y, 16, turn).tube([(2.4, 0), (1.8, 1.2)], "brass", "x", 8)
    k.at(-84, y0 - 1.4, 12).box(13, 3, 12, "nylon", floor=True)  # grommet of the leads
    return [*out, k.make("bits_psu", m["inside"])]


LOOM = [
    (-84, 187, 18),
    (-85, 176, 18),
    (-91, 160, 26),
    (-108, 155, 48),
    (-120, 170, 69),
    (-121, 214, 73),
    (-120, 270, 73),
    (-107, 320, 74),
    (-86, 358, 74),
    (-66, 376, 71),
]


def loom(m, arts):
    a, h = next(b[1:3] for b in lay.main_board().bits if b[0] == "plug")
    x, y, z = lay.BX + a, lay.BY + h, lay.BZ
    k = pcb.Kit(arts)
    k.at(x, y, z, 90).box(25, 8.4, 17.0, "nylon", z=3.2, floor=True)
    for i, c in enumerate(("wire_o", "wire_b", "wire_y", "wire_g", "wire_k", "wire_k")):
        u, v = (i % 3 - 1) * 2.1, (i // 3 - 0.5) * 2.1
        pts = [(q[0] + u, q[1] + (v if j < 4 else 0), q[2] + (v if j >= 3 else u * 0.4)) for j, q in enumerate(LOOM)]
        end = (x + v * 0.8, y + (i - 2.5) * 3.9, z + 20)
        k.at().lead([*pts, (end[0] - 5, end[1], end[2] + 23), (end[0], end[1], end[2] + 10), end], 1.0, c, 5, 4)
    for j in (5, 8):
        q = LOOM[j]
        k.at(q[0], q[1], q[2], 0 if j == 5 else -30).tube([(4.0, -1.6), (4.0, 1.6)], "tie", "y", 10)
    return [k.make("bits_loom", m["inside"])]


def speaker(m, arts):
    k = pcb.Kit(arts)
    x, y = SPEAKER
    k.at(x, y, 0).tube([(28.5, 5.2), (29.0, 6.0), (28.6, 8.4), (25.2, 8.8), (24.6, 7.4)], "frame", "z", 28)
    k.tube([(24.6, 7.0), (13.0, 13.0)], "cone", "z", 28)  # back of the paper cone, seen between the arms
    k.tube([(14.6, 15.0), (14.6, 16.4), (13.0, 16.6, "magnet"), (13.0, 27.4), (12.2, 28.4)], "frame", "z", 24)
    for i in range(4):
        c, t = math.cos(math.radians(90 * i)), math.sin(math.radians(90 * i))
        k.at().poly_bar((x + 26 * c, y + 26 * t, 8.4), (x + 12 * c, y + 12 * t, 15.2), 9.0, 1.2, "frame")
        k.at(x, y, 0, 90 * i + 45).box(3.0, 5.0, 9.6, "plate", x=33.0, z=3.9)  # bent post of the base
        k.box(9.0, 3.0, 1.2, "plate", x=30.0, z=8.6)
        k.box(4.0, 5.6, 1.0, "nylon", x=33.0, z=13.5)
    a, h = next(b[1:3] for b in lay.main_board().bits if b[0] == "speaker")
    ex, ey, ez = lay.BX + a, lay.BY + h, lay.BZ + 3.2
    k.at(ex, ey, ez).box(6.4, 4.6, 8.4, "chip", floor=True)
    for s in (-1, 1):
        mid = [
            (x + 24 + 19 * j, y + 18 + min(j, 3) * 5 + (s if j % 2 else -s) * 0.8, 6.2 + (s if j % 2 else -s) * 0.7)
            for j in range(12)
        ]
        k.at().lead(
            [
                (x + s * 6, y + 20, 13),
                (x + 14, y + 24, 9),
                *mid,
                (ex - 4, ey - 14, ez + 6),
                (ex + s, ey - 3, ez + 17),
                (ex + s, ey, ez + 8),
            ],
            0.75,
            "wire_k",
            5,
            3,
        )
    return [k.make("bits_speaker", m["inside"])]


def screw_shafts(m, arts, places, z, name, length=9.0, head=False):
    k = pcb.Kit(arts)
    for x, y in places:
        k.at(x, y, z).tube([(1.7, 0), (1.7, length - 1), (0.8, length)], "solder", "z", 8)
        if head:
            k.at(x, y, z + length).screw(3.4, 0, 1.8)
    return [k.make(name, m["inside"])]


# --- the whole --------------------------------------------------------------------------------

STEPS = ["Lift off the lid", "Unplug the cards and pull them out", "Lift out the cables", "Undo the screws under the base", "Lift off the shell with the keyboard", "Take the keyboard out of the shell",
         "Take out the power supply and the speaker", "Lift out the main board", "Pull the chips"]  # fmt: skip
LIFT = 60.0


def away(step, start, end, up=125.0, turn=0.0, span=(0.0, 1.0)):
    """Up out of the machine, across, down again beside it; the lift of step 4 is taken back, so it stays on the desk."""
    t0, t1 = span
    at = lambda a, b: (t0 + (t1 - t0) * a, t0 + (t1 - t0) * b)  # noqa: E731
    dx, dy, dz = (b - a for a, b in zip(start, end, strict=True))
    out = [
        op.move(step, (0, 0, up), at(0, 0.45)),
        op.move(step, (dx, dy, 0), at(0.42, 0.85)),
        op.move(step, (0, 0, dz - up), at(0.8, 1)),
        op.move(4, (0, 0, -LIFT), (0, 0.4)),
    ]
    if turn:
        out.insert(0, op.hinge(step, start, (0, 0, 1), turn, at(0.45, 0.85)))
    return out


def open_kit(a, arts):
    m = apple2e.materials(a)
    m["inside"] = pl.material("inside", "#ffffff", 0.5, tex=f"{a}/a2_inside.png")
    m["anod"] = pl.material("anod", "#c2a071", 0.42, 0.5)
    m["alu"] = pl.material("alu", "#b7b4ac", 0.36, 0.8)
    m["inpaint"] = pl.material("inpaint", "#3b3936", 0.7)
    keep = apple2e.materials
    apple2e.materials = lambda _: m  # the closed machine's own objects share these materials
    try:
        c = op.closed(apple2e.build(a, arts), "system")
    finally:
        apple2e.materials = keep
    s = sort(c["system"])
    lamp = [o for o in c["panel_keys"] if o.name.startswith("lamp")]
    keys = [o for o in c["panel_keys"] if o not in lamp]
    skin = inner_skin([o for o in s["base"] if o.name.split(".")[0] in ("base", "bent")], (0, 0, 0.16), m["alu"])
    skin += inner_skin([o for o in s["base"] if o.name.split(".")[0] == "rear"], (0, -0.2, 0), m["alu"])
    plug, tip = keyboard_plug(m, arts)
    socketed = ("cpu", "mmu", "iou", "rom", "video", "keyboard", "ram")
    new = {
        "base": base_inside(m, arts), "shell": shell_inside(m, arts, [*c["panel_shell"], *c["panel_lid"]]), "keyboard": keyboard_inside(m, arts), "kbscrews": keyboard_screws(m, arts), "plug": plug,
        "psu": supply(m, arts), "loom": loom(m, arts), "speaker": speaker(m, arts), "board": [pcb.main_board(m, arts)], "drives": inside.drive_leads(m, arts), "mouse": inside.mouse_lead(m, arts),
        "case_shafts": screw_shafts(m, arts, SHELL_SCREWS, 1.6, "bits_case"), "psu_shafts": screw_shafts(m, arts, PSU_SCREWS, 1.6, "bits_psus", 6.0),
        "board_screws": screw_shafts(m, arts, [(x, 425) for x in (-53.4, 8.9, 68.1, 150.4)], lay.BZ - 7.9, "bits_bs", 8.0, True),
        "disk": [pcb.card(m, arts, "disk")], "mouse_card": [pcb.card(m, arts, "mouse")], "memory": [pcb.card(m, arts, "memory")],
        **{"ic_" + n: [pcb.main_board(m, arts, n)] for n in socketed},
    }  # fmt: skip
    for obs in new.values():
        case.desk(obs)
    P, up = op.Part, op.move
    Y0 = case.Y0
    mid = {}
    for n in ("disk", "mouse", "memory"):
        x, y = lay.CARD_AT[n]
        mid[n] = (x, y + lay.boards()[n].w / 2 + Y0, 0)
    shell_out = [up(5, (0, 0, 190), (0, 0.5)), up(5, (0, 470, 0), (0.45, 1)), up(6, (0, 0, -170), (0.8, 1))]
    disk_to, mouse_to, memory_to = (275, -320, -10), (440, -320, -10), (-290, -320, -10)
    parts = [
        P("base", "Base plate with rear panel", [*s["base"], *skin, *new["base"]], ao=(1024, 1024), note="Carries the power supply, the main board and all the sockets."),
        P("panel_lid", "Lid", c["panel_lid"], [up(1, (0, 0, 170), (0, 0.5)), up(1, (0, 470, 90), (0.45, 1)), up(6, (0, 0, -205), (0.8, 1))], ao=(1024, 1024), note="No screws: pull up the two tabs at the rear."),
        P("panel_shell", "Upper shell", [*c["panel_shell"], *lamp, *new["shell"]], shell_out, ao=(1024, 1024), note="The plate with the power lamp is part of it."),
        P("screws_case", "Case screws", [*s["screws_case"], *new["case_shafts"]], [up(4, (0, 0, -44), (0.45, 1))], note="Six screws, three along each side, hold the shell to the base plate."),
        P("screws_psu", "Power supply screws", [*s["screws_psu"], *new["psu_shafts"]], [up(4, (0, 0, -44), (0.45, 1))], note="Three screws from below hold the power supply."),
        P("keyboard", "Keyboard", [*keys, *new["keyboard"]], [up(6, (0, 0, -60), (0.3, 0.45)), up(6, (0, -642, 0), (0.42, 0.8)), up(6, (0, 0, -30), (0.8, 1))], "panel_shell", ao=(1024, 512), planar=("key",),
          note="63 keys and Reset. It hangs in the shell, not on the base."),
        P("screws_keyboard", "Keyboard screws", new["kbscrews"], [up(6, (0, 0, -40), (0, 0.25)), up(6, (0, 40, 0), (0.2, 0.3))], "panel_shell", note="They hold the keyboard to studs inside the upper shell."),
        P("cable_keyboard", "Keyboard plug", new["plug"], [up(3, (0, -6, 22), (0, 0.3)), up(6, (0, -130, 0), (0.5, 0.8))], "keyboard", note="26 wires to the main board."),
        P("card_disk", "Disk II interface card", new["disk"], away(2, mid["disk"], disk_to, turn=-90, span=(0.14, 0.6)), note="Steve Wozniak's drive controller of 1978: eight chips for two drives."),
        P("cable_drives", "Drive cables", new["drives"], [up(2, (12, 0, 0), (0.06, 0.13)), up(3, (0, -17, 0), (0, 0.1)), *away(3, (72, 183, 0), (275, -215, -30), span=(0.1, 0.6))], note="They leave through opening 7 in the rear panel."),
        P("card_mouse", "Mouse interface card", new["mouse_card"], away(2, mid["mouse"], mouse_to, turn=-90, span=(0.5, 1)), note="A small 6805 computer of its own follows the mouse."),
        P("cable_mouse", "Mouse socket and lead", [*s["mouse"], *new["mouse"]], [up(2, (0, -11.2, 1), (0, 0.06)), up(2, (8, 0, 0), (0.07, 0.13)), up(3, (0, 0, 12.6), (0.3, 0.38)), up(3, (0, -14, 0), (0.38, 0.46)),
          *away(3, (58, 114.8, 13.6), (440, -200, -8), span=(0.46, 1))], note="The socket sits in opening 6 of the rear panel."),
        P("card_memory", "Extended 80-column card", new["memory"], away(2, mid["memory"], memory_to, turn=-90, span=(0.2, 0.75)), note="Adds 64 KB of memory and the 80-column screen."),
        P("psu", "Power supply", [*s["psu"], *new["psu"]], [up(7, (0, -18, 0), (0.12, 0.25)), up(7, (0, 0, 120), (0.22, 0.55)), up(7, (-165, 0, 0), (0.5, 0.85)), up(7, (0, 0, -150), (0.8, 1))], ao=(1024, 512),
          note="Riveted shut. It gives +5, +12, -5 and -12 volts."),
        P("cable_power", "Power leads", new["loom"], [op.hinge(7, (-84, 187 + Y0, 18), (1, 0, 0), 6.6, (0, 0.12))], "psu", note="They run from the power supply over the main board to its power socket."),
        P("speaker", "Loudspeaker", new["speaker"], [up(7, (0, 0, 90), (0.2, 0.55)), up(7, (-190, -162, 0), (0.5, 0.83)), up(7, (0, 0, -140), (0.8, 1))], note="One bit of the memory map clicks it; there is no sound chip."),
        P("screws_board", "Main board screws", new["board_screws"], [up(8, (0, 0, 150), (0, 0.14)), up(8, (335, 28, 0), (0.14, 0.5)), up(8, (0, 0, -145), (0.88, 1))], note="They hold the main board to the base plate."),
        P("mainboard", "Main board", [*s["board"], *new["board"]], [up(8, (0, 0, 1.6), (0.12, 0.18)), up(8, (0, -18, 0), (0.18, 0.3)), up(8, (0, 0, 118), (0.3, 0.6)), up(8, (335, 0, 0), (0.55, 0.9)), up(8, (0, 0, -100), (0.85, 1))],
          ao=(1024, 1024), note="Seven slots for cards and a longer one for memory; layout of 1982."),
    ]  # fmt: skip
    names = {
        "cpu": ("ic_cpu", "65C02 processor", 48, "Runs at 1 MHz. The first IIe had a 6502 here."),
        "mmu": ("ic_mmu", "MMU chip", 34, "Apple's own chip: decides which memory answers."),
        "iou": ("ic_iou", "IOU chip", 34, "Apple's own chip for the picture, the keys and the sound."),
        "rom": ("rom", "CD and EF ROMs", 48, "Applesoft BASIC and the monitor program, 16 KB in all."),
        "video": ("ic_video", "Video ROM", 40, "Holds the shapes of the letters."),
        "keyboard": (
            "ic_keyboard",
            "Keyboard chips",
            34,
            "The encoder scans the keys; the ROM beside it knows the layout.",
        ),
        "ram": ("ram", "64 KB RAM", 28, "Eight chips of 64 kilobits."),
    }
    for n, (pid, name, dz, note) in names.items():
        parts.append(
            P(pid, name, new["ic_" + n], [up(9, (0, 0, dz), (0, 0.8) if dz > 40 else (0.2, 1))], "mainboard", note=note)
        )
    for p in parts:
        apple2e.swatches(m, arts, p.objs)
    hx, hy = FACE + 118, 113.0
    wires = ["#b02c30", *["#989a9a"] * 25]
    cables = [{"wires": wires, "r": 0.62, "a": op.end("keyboard", (hx, hy + Y0 + 2, case.deck(hy) - 21.5), (0, 0.6, -0.5), (1.27, 0, 0)),
               "b": op.end("cable_keyboard", (tip[0], tip[1] + Y0, tip[2]), (-0.2, -0.5, 1), (0, -1.27, 0))}]  # fmt: skip
    return {
        "parts": parts,
        "steps": STEPS,
        "replaces": ["system"],
        "at": (0, 0, 0),
        "cables": cables,
        "motions": [up(1, (0, -157, 0), (0, 0.45)), up(4, (0, 0, LIFT), (0, 0.4))],
    }
