"""The SAM Coupé as separate parts, for openable.py: case, keyboard, main board, memory card and the two disk drives.

SOURCES    order of the work and screws: worldofsam.org, "Disassembly" and "Keyboard"; photos of an opened machine:
           retrohax.net; photos of the lid from below and of the board: E 178562050890/07 to /09.  All in sources.md.
ESTIMATE   depth of the keyboard well and thickness of its layers, stand-offs, posts and ribs of the lid.
The closed machine's own objects are used for the case, the keys, the sockets and the drive fronts.
"""

import math

import bits
import geo
import openable as op
import pipeline as pl
from commodore import swatch
from machines import place
from machines.sam import case
from machines.sam import layout as lay
from machines.sam import open_board as board
from machines.sam import open_drive as drive
from machines.sam.case import cutbox, KX, on_slope, S0, S1, slope_point

STEPS = ["Remove the drive screws", "Slide the disk drives out", "Remove the case screws", "Lift the top case off", "Take the keyboard out", "Take the keyboard apart",
         "Take off the label plate and pull the memory card", "Lift the main board out", "Open a disk drive", "Lift the chips off"]  # fmt: skip
DOOR = (-48.0, 13.6, 48.6, 126.0)  # opening in the tray behind the label plate
WELL_TOP, WELL = -15.4, -17.4  # floor of the keyboard well, distance from the slope
SLOT = (22.0, 108.0, 170.6, 179.0)  # for the tails of the keyboard: x, distance up the slope
KEY_SCREWS = [(-146, 96), (142, 96), (-146, 152), (142, 152)]
BOARD_BITS = (
    "dincollar",
    "dinface",
    "dinpins",
    "joystick",
    "pin",
    "flange",
    "body",
    "contacts",
    "margin",
    "latch",
    "scart",
    "button",
    "jack",
    "switch",
)


def open_art(a):
    from machines.sam import inart as sam_inart

    return sam_inart.artwork(a)


def materials(a):
    from machines.sam import model as sam

    m = sam.materials(a)
    m["skirt"]["noao"] = True
    return m | {
        "boards": pl.material("boards", "#ffffff", 0.42, tex=f"{a}/sam_boards.png"),
        "bits": pl.material("bits", "#ffffff", 0.46, tex=f"{a}/sam_inside.png"),
        "tinplate": pl.material("tinplate", "#d4d6d3", 0.2, 0.85),
        "steel": pl.material("steel", "#b9bbb8", 0.36, 0.7),
        "backplate": pl.material("backplate", "#9a9d9b", 0.4, 0.7),
        "plate2": pl.material("plate2", "#a9aca9", 0.5, 0.45),
        "lever": pl.material("lever", "#84888a", 0.42, 0.6),
        "mat": pl.material("mat", "#4a4e54", 0.8),
        "black": pl.material("black", "#1c1c1e", 0.5),
        "zincpost": pl.material("zincpost", "#8d8f8e", 0.45, 0.6),
    }


# --- lid -------------------------------------------------------------------------------------


def well(m):
    """Walls and floor of the recess the keyboard lies in: on the inside of the lid a shallow box."""
    x, a, b = KX + 1.0, S0 - 1.2, S1 + 0.9
    ob = geo.box("well", (2 * x, b - a, -8.9 - WELL), (0, (a + b) / 2, WELL), m["case"], 0.7, 2)
    geo.cut(ob, [cutbox(-KX, KX, S0, S1, WELL_TOP, 0)], m["case"])
    geo.cut(
        ob,
        [
            cutbox(*SLOT, WELL - 2, WELL_TOP + 2),
            *(geo.cylinder("t", 2.0, WELL - 2, WELL_TOP + 2, "z", None, q, 12) for q in KEY_SCREWS),
        ],
        m["case"],
    )
    return on_slope(ob)


def posts(m):
    """Screw posts of the lid with their gussets."""
    out = []
    top = case.TOP - case.WALL + 0.2
    for x, y in case.SCREWS:
        low = 9.6 if y > 19 else 11.0
        r = [
            geo.xy([(x + q * math.cos(math.tau * i / 14), y + q * math.sin(math.tau * i / 14)) for i in range(14)], z)
            for q, z in ((3.7, top), (3.7, low), (1.4, low), (1.4, low + 12))
        ]
        out.append(geo.loft("post", r, m["case"], False, True))
        for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (abs(x) > 200 and u * x > 0) or (y < 19 and v) or (v > 0 and y > 230):
                continue
            ln = 7.0
            p = [(3.4, low + 7), (3.4, top), (3.4 + ln, top)]
            if v:
                out.append(geo.prism("gusset", [(y + v * d, z) for d, z in p], "x", x - 0.8, x + 0.8, m["case"]))
            elif abs(x) < 200 or u * x < 0 and abs(x) - 3.4 - ln > 201:
                out.append(geo.prism("gusset", [(x + u * d, z) for d, z in p], "y", y - 0.8, y + 0.8, m["case"]))
    for x in (-52, -26, 26, 52):  # stiffening ribs behind the blank cover
        out.append(geo.box("rib", (1.2, 14.5, 18.0), (x, 10.0, case.TOP - case.WALL - 17.9), m["case"], 0))
    return out


# --- keyboard --------------------------------------------------------------------------------------


def frame(m, arts):
    """Black frame under the keys: rim, guides and the white plungers that come out below."""
    from machines.sam.inart import key_places, MEMBRANE_HOLES

    a, b = S0 + 0.6, S1 - 0.6
    out = []
    for s in (-1, 1):
        out.append(geo.box("rim", (1.6, b - a, 4.0), (s * (KX - 1.4), (a + b) / 2, -11.4), m["black"], 0))
        out.append(
            geo.box("rim", (2 * KX - 4.4, 1.6, 4.0), (0, (a + b) / 2 + s * ((b - a) / 2 - 0.8), -11.4), m["black"], 0)
        )
    k = bits.Kit(arts["in_uv"], arts["in"])
    for x, u, _ in key_places():
        k.at(x, u, 0).tube([(5.6, -10.2), (5.6, -7.3)], "black", "z", 8)
        k.box(4.6, 4.8, 1.4, "plunger", z=-11.2, floor=True)
        k.box(1.2, 5.6, 0.5, "plunger", z=-11.4, floor=True)
    for r in range(4):
        u = case.prints.ROW_TOP - (r + 1) * case.prints.ROW_H
        k.at(0, u, 0).box(2 * KX - 8, 1.0, 1.6, "black", z=-9.0, floor=True)
    for x, u, q in MEMBRANE_HOLES:
        k.at(x, u, 0).tube(
            [(1.2, -13.6), (2.1, -13.0), (2.1, -7.4)] if q > 3 else [(1.0, -13.6), (1.4, -13.0), (1.4, -7.4)],
            "black",
            "z",
            8,
        )
    return [on_slope(o) for o in [*out, k.make("bits_frame", m["bits"])]]


def mat(m):
    """Rubber mat with a dome under every key."""
    from machines.sam.inart import key_places, MEMBRANE_HOLES

    ob = geo.box("mat", (2 * KX - 5, S1 - S0 - 3.4, 0.9), (0, (S0 + S1) / 2, -12.7), m["mat"], 0)
    geo.cut(ob, [geo.cylinder("t", q + 0.3, -20, 0, "z", None, (x, u), 10) for x, u, q in MEMBRANE_HOLES], m["mat"])
    v, f = [], []
    prof = ((5.0, -11.9), (2.6, -9.9), (2.4, -9.0), (1.5, -9.0), (1.5, -9.7))
    n = 8
    for x, u, _ in key_places():
        i0 = len(v)
        v += [
            (x + r * math.cos(math.tau * i / n), u + r * math.sin(math.tau * i / n), z)
            for r, z in prof
            for i in range(n)
        ]
        for q in range(len(prof) - 1):
            f += [
                (i0 + q * n + i, i0 + q * n + (i + 1) % n, i0 + q * n + n + (i + 1) % n, i0 + q * n + n + i)
                for i in range(n)
            ]
        f.append(tuple(i0 + (len(prof) - 1) * n + i for i in range(n)))
    me = geo.bpy.data.meshes.new("domes")
    me.from_pydata(v, [], f)
    me.materials.append(m["mat"])
    domes = geo.bpy.data.objects.new("domes", me)
    geo.bpy.context.collection.objects.link(domes)
    geo.shade(domes)
    return [on_slope(ob), on_slope(domes)]


def membrane(m, arts):
    from machines.sam.inart import MEMBRANE_HOLES

    x0, x1, s0, s1 = -177.0, 177.0, 77.0, 181.5
    ob = board.sheet(
        "membrane",
        [(x0, s0), (x1, s0), (x1, s1), (x0, s1)],
        -12.8,
        0.4,
        m["boards"],
        arts["boards"],
        "membrane",
        "membrane",
        (x0, x1, s0, s1),
        [(x, u, q) for x, u, q in MEMBRANE_HOLES],
    )
    return [on_slope(ob)]


def backing(m, arts):
    """Metal plate that closes the keyboard from below; its rear edge leaves room for the tails."""
    x, a, b = KX - 2.6, S0 + 1.8, SLOT[2] - 0.8
    ob = geo.box("back", (2 * x, S1 - 2.0 - a, 1.0), (0, (a + S1 - 2.0) / 2, -14.4), m["backplate"], 0.2, 1)
    geo.cut(ob, [cutbox(SLOT[0] - 2, SLOT[1] + 2, b, S1 + 5, -20, 0)], m["backplate"])
    k = bits.Kit(arts["in_uv"], arts["in"])
    for x, u in [
        (-168, 86),
        (-60, 82),
        (60, 82),
        (168, 86),
        (-168, 128),
        (-56, 124),
        (56, 124),
        (168, 128),
        (-168, 170),
        (-90, 176),
        (-10, 176),
        (150, 176),
    ]:
        k.at(x, u, -14.4, 0, 180).screw(2.0, 0, 0.7)
    return [on_slope(ob), on_slope(k.make("bits_back", m["bits"]))]


def tail(m, arts, x, y, n):
    """Free end of a keyboard tail in its socket on the main board."""
    k = bits.Kit(arts["in_uv"], arts["in"])
    w = n * 2.54 * lay.S
    k.at(x, y, lay.ZB + 6.2).box(w, 0.4, 7.0, "mint", floor=True)
    for i in range(n):
        k.box(1.5, 0.56, 7.0, "steeldark", x=(i - (n - 1) / 2) * 2.54 * lay.S)
    return [k.make("bits_tail", m["bits"])]


# --- base ----------------------------------------------------------------------------------------------


def dimple(m, x, y, n=24):
    """Round boss pressed into the floor, running smoothly out into the sheet."""
    f = case.FLOOR
    below = [(13.4, f + 0.02), (12.2, f + 0.3), (8.2, f + 2.9), (7.0, f + 3.24), (0.05, f + 3.24)]
    above = [(0.05, f + 4.26), (5.2, f + 4.24), (6.8, f + 4.05), (8.2, f + 3.45), (9.8, f + 2.4), (11.4, f + 1.5), (12.6, f + 1.1), (13.6, f + 1.02)]  # fmt: skip
    rings = [
        geo.xy([(x + r * math.cos(math.tau * i / n), y + r * math.sin(math.tau * i / n)) for i in range(n)], z)
        for r, z in below + above
    ]
    ob = geo.loft("boss", rings, m["tray"], closed=True)
    geo.shade(ob, math.radians(50))
    return ob


def base_extra(m, arts, tray):
    x0, x1, y0, y1 = DOOR
    geo.cut(tray, [cutbox(x0, x1, y0, y1, 2, 9.4)], m["tray"])
    geo.cut(tray, [geo.cylinder("t", 2.1, 2, 12, "z", None, q, 14) for q in case.SCREWS], m["tray"])
    out = [dimple(m, *q) for q in case.DIMPLES]
    for px, py in lay.SCREWS:
        x, y = lay.X(px), lay.Y(py)
        r = [
            geo.xy([(x + q * math.cos(math.tau * i / 12), y + q * math.sin(math.tau * i / 12)) for i in range(12)], z)
            for q, z in (
                (3.4, case.FLOOR + 0.9),
                (3.4, lay.ZB - lay.THICK),
                (1.6, lay.ZB - lay.THICK),
                (1.6, case.FLOOR + 1.0),
            )
        ]
        out.append(geo.loft("standoff", r, m["zincpost"], False, True))
    k = bits.Kit(arts["in_uv"], arts["in"])
    for x, y in case.DIMPLES:
        if y > 60:  # slots for the drive screws
            k.at(x, y, case.FLOOR + 3.24).box(3.4, 6.4, 1.12, "black", floor=True)
    return [*out, k.make("bits_slots", m["bits"])]


def label_back(m, arts):
    """Bare back of the label plate, seen through the opening of the tray."""
    k = bits.Kit(arts["in_uv"], arts["in"])
    k.at(-17.2, 85.2, case.FLOOR).box(67.2, 88.6, 0.05, "cardback", z=-0.02)
    for a in (-1, 1):
        for b in (-1, 1):
            k.at(-17.2 + a * 29.6, 85.2 + b * 40.6, case.FLOOR).tube(
                [(1.3, 0), (1.3, 2.0), (0.8, 2.6)], "black", "z", 8
            )
    return k.make("bits_labelback", m["bits"])


def sort(c, k):
    """Objects of the near group "system": (base, drive screws, case screws, label plate, sockets)."""
    y0 = -330
    out = {n: [] for n in ("base", "drive", "case", "label", "rear")}
    for o in c["system"]:
        n = o.name.split(".")[0]
        p = [o.matrix_world @ v.co for v in o.data.vertices]
        x, y, z = (sum(q[i] for q in p) / len(p) for i in range(3))
        y -= y0
        if n.startswith("plate") or n == "p_plate" or n in ("p_plate", "platebody", "platescrew"):
            out["label"].append(o)
        elif n in ("cross", "screw"):
            near = any(abs(x + 17.2) < 36 and abs(y - 85.2) < 46 for _ in (0,)) and n == "cross"
            out["label" if near else "drive" if any(math.dist((x, y), q) < 4 for q in case.DIMPLES) else "case"].append(
                o
            )
        elif n.startswith(BOARD_BITS):
            out["rear"].append(o)
        else:
            out["base"].append(o)
    return out


def shafts(m, arts, spots):
    k = bits.Kit(arts["in_uv"], arts["in"])
    for x, y, z, ln in spots:
        k.at(x, y, z).tube([(1.4, -0.6), (1.4, ln), (0.6, ln + 0.8)], "pin", "z", 8)
    return k.make("bits_shafts", m["bits"])


def open_kit(a, arts):
    from machines.sam import model as sam

    c = op.closed(sam.build(a, arts), "system", "keys")
    m = materials(a)
    g = sort(c, m)
    tray = next(o for o in g["base"] if o.name.split(".")[0] == "tray")
    shift = sam.AT_PC
    place([tray], (0, -shift[1], 0))
    new = {
        "base": base_extra(m, arts, tray),
        "screws_drives": [shafts(m, arts, [(x, y, case.FLOOR + 2.4, 6.0) for x, y in case.DIMPLES if y > 60])],
        "screws_case": [
            shafts(m, arts, [(x, y, case.FLOOR - 0.6 + (1.6 if y < 19 else 0), 10.0) for x, y in case.SCREWS])
        ],
        "panel_top": [well(m), *posts(m)],
        "key_frame": frame(m, arts),
        "key_mat": mat(m),
        "key_membrane": membrane(m, arts),
        "key_plate": backing(m, arts),
        "panel_label": [label_back(m, arts)],
        "ram_card": board.ram_card(m, arts),
    }
    plugs = []
    for (_, px, py, n), pid in zip(lay.KEY_PLUGS, ("cable_keys_rear", "cable_keys_front"), strict=True):
        x, y = lay.X(px + (n - 1) * 8.05), lay.Y(py)
        new[pid] = tail(m, arts, x, y, n)
        plugs.append((pid, x, y, n))
    k = bits.Kit(arts["in_uv"], arts["in"])
    board.board_screws(k)
    new["screws_board"] = [k.make("bits_bscrews", m["bits"])]
    new |= board.chips(m, arts)
    left, right = -case.STRIP_X, case.JOINT + 0.25
    new["panel_drive_left"] = drive.shell(m, left, False)
    new["drive_lid"] = drive.shell(m, left, True)
    new["drive_cover"] = drive.top_plate(m, arts, left)
    new["drive_mech"] = drive.mechanism(m, arts, left)
    new["drive_board"], new["ic_fdc"] = drive.card(m, arts, left)
    ctl, chip = drive.card(m, arts, right)
    new["panel_drive_right"] = [
        *drive.shell(m, right, False),
        *drive.shell(m, right, True),
        *drive.filler(m, right),
        *ctl,
        *chip,
    ]
    new["mainboard"] = board.mainboard(m, arts, [])
    for obs in new.values():
        place(obs, shift)
    place([tray], shift)
    new["base"] += [o for o in g["base"] if not o.name.startswith("dimple")]
    for o in g["base"]:
        if o.name.startswith("dimple"):  # drawn anew above, with a softer edge
            geo.bpy.data.objects.remove(o)
    new["screws_drives"] += g["drive"]
    new["screws_case"] += g["case"]
    new["panel_label"] += g["label"]
    new["mainboard"] += g["rear"]
    new["panel_top"] += c["panel_top"]
    new["key_frame"] += c["panel_keyboard"]
    new["panel_drive_left"] += c["panel_drive_left"]
    new["panel_drive_right"] += c["panel_drive_right"]
    for obs in new.values():
        swatch(obs, arts["swatch"], m["plate"])
    return {"parts": parts(new, plugs), "steps": STEPS, "replaces": ["system", "keys"], "cables": tails(plugs, shift), "at": (0, 0, 0),
            "motions": [op.move(1, (0, 0, 84), (0, 0.45))]}  # fmt: skip


def tails(plugs, shift):
    """The two green tails between the membrane and their plugs, drawn by the player as rows of wires."""
    out = []
    for pid, x, y, n in plugs:
        wires = ["#2fa587" if i % 2 == 0 else "#5d6a64" for i in range(2 * n + 1)]
        px, py, pz = slope_point(max(SLOT[0] + 12, min(SLOT[1] - 12, x)), 175.0, -13.2)
        pitch = 1.27 * lay.S
        out.append({"wires": wires, "r": 0.72, "a": op.end("key_membrane", (px, py + shift[1], pz), (0, 0.15, -1), (pitch, 0, 0)),
                    "b": op.end(pid, (x, y + shift[1], lay.ZB + 13.0), (0, 0.05, 1), (pitch, 0, 0))})  # fmt: skip
    return out


def parts(o, plugs):
    P, mv = op.Part, op.move
    (rear, _, ry, _), (front, _, fy, _) = plugs
    slot_y = slope_point(0, 175.0, -14)[1]
    lift = 120  # the keyboard over the lid: first square to the sloping well, then straight up
    at = (-17.2, 85.2 - 330, case.FLOOR)
    side = -310
    out = [mv(2, (0, -210, 0), (0, 0.52)), mv(2, (0, 90, 0), (0.84, 1))]  # forward, aside, then level with the computer
    back = mv(9, (0, 8.5, 0), (0.15, 0.3))  # from under the edge of the front
    big, mid = (2048, 1024), (1024, 512)
    return [
        P("base", "Steel base", o["base"], ao=(1024, 1024), note="Folded sheet steel, with the port panel turned up at the rear."),
        P("screws_drives", "Drive screws", o["screws_drives"], [mv(1, (0, 0, -52), (0.4, 0.8)), mv(1, (0, -165, 0), (0.7, 1))], note="Two for each drive, from below."),
        P("screws_case", "Case screws", o["screws_case"], [mv(3, (0, 0, -36), (0, 0.6)), mv(3, (0, -60, 0), (0.6, 1))], note="Six screws hold the top case to the base."),
        P("panel_drive_left", "Disk drive 1: front and tray", o["panel_drive_left"], [*out, mv(2, (side, 0, 0), (0.52, 0.84))], ao=mid,
          note="Each drive sits in a plastic shell of its own that slides in from the front."),
        P("drive_lid", "Drive shell, upper half", o["drive_lid"], [mv(9, (0, 3, 0), (0, 0.12)), mv(9, (0, 0, 290), (0.1, 0.6))], "panel_drive_left", ao=(512, 512), note="Clipped on; the slots let warm air out over the controller chip."),
        P("drive_cover", "Drive cover plate", o["drive_cover"], [back, mv(9, (0, 0, 180), (0.3, 0.86))], "panel_drive_left", ao=(512, 512), note="Citizen U0DC-09A, a slim 3.5 inch drive."),
        P("drive_mech", "Drive mechanism", o["drive_mech"], [back, mv(9, (0, 0, 66), (0.36, 0.95))], "panel_drive_left", ao=(1024, 1024),
          note="A rubber belt turns the disk; the stepper motor at the rear moves the heads."),
        P("drive_board", "Disk controller card", o["drive_board"], [mv(9, (0, 54, 0), (0.5, 0.75)), mv(9, (112, 0, 0), (0.75, 1))], "drive_mech", note="Every drive carries its own controller, so the computer needs none."),
        P("ic_fdc", "VL1772 disk controller", o["ic_fdc"], [mv(10, (0, 0, 30))], "drive_board", note="The same type of chip as in the Atari ST."),
        P("panel_drive_right", "Disk drive 2", o["panel_drive_right"], [*out, mv(2, (-side, 0, 0), (0.52, 0.84))], ao=mid, note="Shown closed, as it comes out of the computer."),
        P("panel_top", "Top case", o["panel_top"], [mv(4, (0, 0, 62), (0, 0.35)), mv(4, (0, 0, 150), (0.5, 0.78)), mv(4, (0, 340, 0), (0.7, 1))], ao=(1024, 1024), note="The keyboard lies in a shallow well and comes off with it."),
        P("key_frame", "Keys and frame", o["key_frame"], [mv(5, (0, -5.6, 27), (0.35, 0.55)), mv(5, (0, 5.6, lift - 27), (0.55, 1)), mv(6, (0, 0, 78))], "panel_top", ao=big, planar=("key",), note="72 keys; white plungers press on the rubber mat."),
        P("key_mat", "Rubber mat", o["key_mat"], [mv(6, (0, 0, -34))], "key_frame", ao=mid, note="One rubber dome under every key pushes it back up."),
        P("key_membrane", "Keyboard membrane", o["key_membrane"], [mv(6, (0, 0, -34))], "key_mat", note="Plastic foils with printed tracks; a key press joins two of them."),
        P("key_plate", "Backing plate", o["key_plate"], [mv(6, (0, 0, -34))], "key_membrane", ao=(512, 256), note="A metal sheet that closes the keyboard from below and gives the membrane a firm back."),
        *(P(pid, name, o[pid], [mv(4, (0, 0, -62), (0, 0.35)), mv(4, (0, 0, 40), (0.36, 0.52)), mv(5, (0, slot_y - y, 0), (0, 0.3)), mv(6, (0, 26, 20), (0.3, 1))], "key_membrane", note=note)
          for pid, y, name, note in (
              (rear, ry, "Rear keyboard tail", "The second flat end of the membrane. Between them the two carry all the keys."),
              (front, fy, "Front keyboard tail", "One of the two flat ends of the keyboard membrane. Each pushes into a socket of its own on the main board."))),
        P("panel_label", "Label plate", o["panel_label"], [mv(7, (0, 0, -40), (0, 0.3)), mv(7, (-58, -225, 14), (0.3, 0.66)), op.hinge(7, at, (1, -1, 0), 180, (0.66, 1))]  # one turn: the player does not add up two of them
         ,
          note="Held by four screws; behind it is the slot for more memory."),
        P("ram_card", "256 KB memory card", o["ram_card"], [mv(7, (0, -10, 0), (0.3, 0.42)), mv(7, (0, 0, -46), (0.42, 0.62)), mv(7, (92, -215, 0), (0.62, 1))], ao=None, note="Doubles the memory from 256 KB to 512 KB."),
        P("mainboard", "Main board", o["mainboard"], [mv(8, (0, -13, 0), (0.25, 0.5)), mv(8, (0, 0, 78), (0.5, 1))], ao=big, note="Version 1.1 of 1989, T-shaped to leave room for the drives."),
        P("screws_board", "Board screws", o["screws_board"], [mv(8, (0, 0, 32), (0, 0.25))], "mainboard", note="Seven screws hold the main board to the steel base."),
        P("ic_cpu", "Z80B processor", o["ic_cpu"], [mv(10, (0, 0, 44))], "mainboard", note="Runs at 6 MHz."),
        P("ic_asic", "SAM custom chip", o["ic_asic"], [mv(10, (0, 0, 60))], "mainboard", note="Made by VLSI for MGT: it draws the picture, shares out the memory and reads the ports."),
        P("ic_rom", "32 KB ROM", o["ic_rom"], [mv(10, (0, 0, 44))], "mainboard", note="Holds the start-up code and SAM BASIC."),
        P("ram_main", "256 KB RAM", o["ram_main"], [mv(10, (0, 0, 36))], "mainboard", note="Two chips of 128 KB each."),
        P("ic_sound", "SAA1099 sound chip", o["ic_sound"], [mv(10, (0, 0, 44))], "mainboard", note="Philips chip with six voices in stereo."),
    ]  # fmt: skip
