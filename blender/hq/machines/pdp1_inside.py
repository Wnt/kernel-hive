"""DEC PDP-1, main frame and console opened: parts, steps and the way each part goes. The shell is made of the closed model's own objects;
inside: pdp1_inside_racks.py, _doors.py, _modules.py, _console.py, places in pdp1_layout_in.py. Sources: pdp1.sources.md, "Inside"."""

import random

import bpy
import openable as op
import pipeline as pl
from machines import pdp1_inside_console as pc
from machines import pdp1_inside_doors as pd
from machines import pdp1_inside_modules as pm
from machines import pdp1_inside_racks as rk
from machines import pdp1_layout as lay
from machines import pdp1_layout_in as li
from machines import place

STEPS = [
    "Open the front doors",
    "Open the rear doors",
    "Swing the plenum doors out",
    "Pull two modules out of their panels",
    "Turn the loose module over",
    "Slide the tape reader out of the console",
    "Lift the tape punch off its studs and take it out",
    "Undo two thumbscrews and lift out a fan",
]
# loose wires over each panel: across, short, thick ones between the columns; read by eye from figure 2-3
WIRES = {
    "11": {"H": (12, 14, 5), "J": (20, 12, 7), "K": (16, 14, 6)},
    "1": {"Y": (0, 8, 19), "Z": (6, 14, 15), "A": (13, 16, 13), "B": (18, 12, 9), "C": (24, 14, 13), "D": (30, 12, 14), "E": (26, 10, 14), "F": (28, 10, 14), "H": (11, 16, 11), "J": (9, 14, 11), "K": (12, 14, 5), "L": (4, 5, 1)},
    "2": {"Y": (2, 22, 6), "Z": (0, 10, 12), "A": (6, 26, 14), "B": (5, 28, 22), "C": (7, 28, 20), "D": (15, 18, 22), "E": (17, 12, 17), "F": (13, 16, 20), "H": (17, 12, 14), "J": (6, 18, 14)},
    "3": {"Y": (6, 20, 3), "A": (44, 4, 0), "B": (44, 4, 0), "C": (12, 6, 0), "D": (0, 24, 7), "H": (9, 6, 6), "J": (8, 14, 3), "K": (0, 4, 0)},
}  # fmt: skip
# bundles from bay to bay in the gap under a row, figure 2-3
TIES = (
    [(0, "J", "tw_bw")]
    + [(1, r, "tw_bw" if r in "YBCH" else "bu_w") for r in "YZABCDEFH"]
    + [(2, "Y", "bu_w"), (2, "H", "tw_bw")]
)
BLANK = {"11": [("L", 1)], "2": [("K", 2)], "3": [("Z", 1), ("E", 1), ("L", 1)]}


def heroes():
    return {(b, r, n): t for b, r, n, t in li.HEROES.values()}


def rack(k, i, rng):
    """One bay: mounting panels, modules, wiring, blank panels, label."""
    b, y0 = li.BAYS[i], li.bay_y(i)
    Y = lambda n: li.slot_y(i, n)  # noqa: E731
    out = heroes()
    for r, row in li.MAP[b].items():
        zt = li.row_z(r)
        rk.shell(k, y0, zt, name=li.NAMES.get((b, r), b + r))
        core = (b, r) == ("3", "C")
        taper = (b, r) == ("3", "H")
        for n, t in enumerate(row, 1):
            if t and (b, r, n) not in out:
                rk.module(k, Y(n), zt, t)
        used = [n for n, t in enumerate(row, 1) if t] or [1, 25]
        across, jumps, thick = WIRES[b][r]
        white = b == "3" and r in "AB"
        style = (
            "white"
            if white
            else "vert"
            if across < 4
            else "horiz"
            if across > 13
            else "sparse"
            if across + jumps < 22
            else "mixed"
        )
        end = {("2", "Z"): 13, ("1", "L"): 8, ("3", "H"): 12, ("3", "C"): 14, ("3", "K"): 3}.get((b, r), 25)
        rk.web(k, style + ("2" if style in ("mixed", "horiz") and rng.random() < 0.5 else ""), Y, zt, 1, end)
        rk.strips(k, range(end + 1, 26), Y, zt, brown=range(13, 26) if taper else ())
        used = [n for n in used if n <= end]
        across, jumps = across // 2, jumps // 2
        cols = ("white",) if white else ("white", "white", "white", "wireyellow", "wireblue", "wiregrey", "wireblack")
        rk.wiring(k, Y, used, zt, rng, across, jumps, cols, lift=(5, 20) if white else (4, 15))
        slots = rng.sample(range(used[0], used[-1]), min(thick, used[-1] - used[0]))
        for n in slots:
            z0 = (
                zt
                - li.BOX
                + 8
                - rng.choice((0, 0, 133, 133)) * (r not in "LK" and (b, r) not in (("2", "J"), ("3", "D"), ("3", "Y")))
            )
            rk.column(
                k,
                Y(n) + li.PITCH / 2,
                z0,
                zt - rng.uniform(12, 60),
                rng,
                rng.choice(("tw_bw", "tw_bw", "bu_w", "tw_wy", "tw_wb")),
            )
        if core:  # stack of core planes in the right half, seen from the rear with its woven cover
            a, c = Y(13) - 7, Y(25) + 9
            k.bar(li.EDGE + 6, li.CONTACT - 6, a + 34, c - 34, zt - li.BOX + 4, zt - 4, "core", "x-")
            k.rear("core", li.EDGE + 5, a + 28, c - 28, zt - li.BOX + 3, zt - 3)
            k.bar(li.EDGE + 5, li.EDGE + 40, a, a + 26, zt - li.BOX + 8, zt - 8, "dark")
            for n in (19, 20, 21, 22, 23):  # broad white bundles from the panel above
                k.rope(
                    [
                        (li.LUGS + 5, Y(n) + 7, zt + 62),
                        (li.LUGS + 7, Y(n) + 6, zt - 6),
                        (li.LUGS + 6, Y(n) + 7.5, zt - 58),
                        (li.LUGS + 3, Y(n) + 9, zt - 92),
                    ],
                    3.6,
                    "bu_w",
                    n=5,
                )
        if taper:
            k.rear("taper", li.CONTACT - 6, Y(13) - 7.6, Y(25) + 7.6, zt - li.BOX + 12, zt - 12)
    for r, n in BLANK.get(b, []):
        zt = li.row_z(r)
        rk.blank(k, i, zt, zt - li.ROW * n + 3)
    if b == "3":
        plugs(k, i, rng)
    k.front("label", 288, y0 + 186, y0 + 304, 1713, 1736)
    k.bar(285, 287.8, y0 + 186, y0 + 304, 1713, 1736, "paper", "x+")


def plugs(k, i, rng):
    """Rows E and F of bay 3: in-out connectors to the rear; from the front row F shows a plate with four openings full of wire."""
    y0 = li.bay_y(i)
    for r in "EF":
        zt = li.row_z(r)
        x = li.EDGE + 2
        k.bar(x, x + 2, y0 + 30, y0 + 470, zt - li.BOX - 6, zt + 4, "plate")
        for j in range(6):  # from the console end: one blank cover, five connectors
            c = y0 + 84 + 66 * j
            k.rear("cover" if j == 0 else "plug", x - 0.6 if j == 0 else x - 7, c - 29, c + 29, zt - 98, zt - 24)
            if j:
                k.bar(x - 7, x, c - 26, c + 26, zt - 89.5, zt - 33, "black", "x-")
    zt = li.row_z("F")
    k.bar(283, 286, y0 + 11, y0 + 493, zt - li.BOX - 14, zt + 2, "plate")
    for a in (19, 485):
        for z in (zt - 34, zt - 88):
            k.screw_x(286, y0 + a, z, 5, 1, "steel")
    for j, c in enumerate((58, 124, 189, 254, 319, 384)):
        k.front("cover", 286.3, y0 + c - 29, y0 + c + 29, zt - 106, zt - 32)
        if j < 2:
            continue
        void = k.uv["void"]
        k.quad(
            [
                (286.6, y0 + c - 19, zt - 92),
                (286.6, y0 + c + 19, zt - 92),
                (286.6, y0 + c + 19, zt - 46),
                (286.6, y0 + c - 19, zt - 46),
            ],
            (*void, *void),
        )
        for _ in range(16):
            a = (287, y0 + c + rng.uniform(-15, 15), zt - rng.uniform(50, 82))
            k.lead(
                [
                    a,
                    (296, (a[1] + y0 + c) / 2, a[2] - 14),
                    (297, y0 + c + rng.uniform(-5, 5), zt - 100),
                    (295, y0 + c + rng.uniform(-7, 7), zt - 132),
                ],
                0.8,
                "wireblack" if j == 2 and rng.random() < 0.6 else "white",
            )
        z = li.row_z("H")
        for s in (-1, 1):
            k.rope(
                [(295, y0 + c + s * 3, zt - 128), (298, y0 + c + s * 13, z - 34), (293, y0 + c + s * 16, z - 92)],
                4,
                "bu_w",
                n=5,
            )


def posts(k):
    """Upright angles that carry the panels at the front, cross members, the sheet under each plenum door. The closed model has plain posts."""
    for i in range(5):
        y = min(max(li.bay_y(i), 52), lay.L - 48)
        k.bar(260, 283.6, y - 12, y - 0.8, 70, 1737, "post")
        k.bar(260, 283.6, y + 0.8, y + 12, 70, 1737, "post")
        for j in range(24):  # tapped holes seen beside the console bay
            z = 150 + 66.7 * j
            if i < 2:
                c = y + 6 if i == 0 else y - 6
                n = k._add([(283.8, c - 2, z - 2), (283.8, c + 2, z - 2), (283.8, c + 2, z + 2), (283.8, c - 2, z + 2)])
                k.poly([n, n + 1, n + 2, n + 3], "void")
        for x in (-288,) if 0 < i < 4 else ():
            k.bar(x - 1, x, y - 24, y + 24, 262, 1737, "frame")
    k.bar(258, 280, 66, lay.L - 62, 72, 124, "post")
    k.bar(258, 280, 66, lay.L - 62, 1731, 1757, "post")
    k.bar(-288, -268, 66, lay.L - 62, 1737, 1757, "post")
    for i in range(4):
        y = li.bay_y(i)
        n = k._add([(-290, y + 27, 126), (-290, y + 477, 126), (-272, y + 477, 261), (-272, y + 27, 261)])
        k.poly([n + 1, n, n + 3, n + 2], "frame")
        k.poly([n, n + 1, n + 2, n + 3], "frame")
        for a in (60, 444):  # stay arms of the outer doors
            k.wire([(-262, y + a + (40 if a < 99 else -40), 100), (-306, y + a, 92)], 2.4, "steel", 5)


def tie(k, i, r, name, rng):
    """Bundle that crosses from one bay to the next in the gap under a row."""
    z, y = li.row_z(r) - li.BOX - 10, li.bay_y(i + 1)
    a, c = y - rng.uniform(60, 90), y + rng.uniform(92, 130)
    for j in range(3):
        d = (j - 1) * 4.2
        k.rope(
            [
                (293, a - 26 * j, z + 16 + d),
                (294, a + 24, z + d),
                (295 + abs(d) * 0.4, y, z + d + rng.uniform(-1, 1)),
                (294, c - 26, z + d),
                (293, c + 22 * j, z - 14 + d),
            ],
            2.9,
            name,
            n=5,
        )


def open_kit(a, arts):
    from machines import pdp1

    kit = pdp1.build(a, arts)
    c = op.closed(kit, "frame", "console")
    gone = [
        o
        for o in c["frame"]
        if o.name.split(".")[0] == "post"
        and max((o.matrix_world @ v.co).x for v in o.data.vertices) > lay.SHIFT[0] + 200
    ]
    c["frame"] = [o for o in c["frame"] if o not in gone]
    for o in gone:  # plain posts of the closed front: the true ones stand further back
        bpy.data.objects.remove(o)
    for o in c[
        "console"
    ]:  # the dark strips behind the seams end where the reader's plate, which now slides out between them, begins
        if o.name.split(".")[0] == "gap":
            for v in o.data.vertices:
                z = (o.matrix_world @ v.co).z
                for old, new_z in ((lay.S2 - 5, lay.S2 - 2.4), (lay.S3 + 8, lay.S3 + 7.4)):
                    if abs(z - old) < 0.1:
                        v.co.z += new_z - z
    names = {
        "binplate",
        "bin",
        "reader_back",
        "cover",
        "post",
        "deckplate",
        "knob",
        "knobface",
        "p_turned",
        "lamphouse",
        "screw",
        "disc",
        "pin",
        "capstan",
        "brake",
        "brakelow",
        "bscrew",
        "shoe",
        "idler",
        "armblock",
    }
    reader = [o for o in c["console"] if o.name.split(".")[0] in names]
    console = [o for o in c["console"] if o not in reader]
    sheet = pl.material("pdin", "#ffffff", 0.5, tex=f"{a}/pdp1_inside.png", shine=f"{a}/pdp1_inside_shine.png")
    uv, rects = arts["in_uv"], arts["in"]

    def mk(name, *draw):
        k = rk.Kit(uv, dict(rects))
        for d in draw:
            d(k)
        return place([k.make("bits_" + name, sheet)], lay.SHIFT)

    def hero(which):
        b, r, n, t = li.HEROES[which]
        i = li.BAYS.index(b)
        return lambda k: pm.board(pm.place(k, li.slot_y(i, n), li.row_z(r)), t)

    P, up, H = op.Part, op.move, op.hinge
    sx, sy, _ = lay.SHIFT
    z = (0, 0, 1)
    parts = [
        P("frame", "Main frame", [*c["frame"], *c["panel_end"], *mk("posts", posts, *(lambda k, i=i: pc.fan(k, i) for i in (0, 2, 3)))], ao=(2048, 2048), note="Four bays in a row. The front with the wiring is to the right of the console, the rear to its left."),
        P("console", "Console", [*console, *(o for n in ("panel_header", "panel_punch_left", "panel_punch_right", "panel_low") for o in c[n])], ao=(2048, 2048), note="Lamps show what the registers hold; the switches below them set an address and a word."),
        P("console_bay", "Inside the console bay", mk("console_bay", pc.shelf, pc.cables), note="Shelf of the punch, chutes for the chips and for the tape, bundles to the logic."),
    ]  # fmt: skip
    text = {
        "11": ("Bay 11: control of reader, punch and typewriter", "Three mounting panels with 75 plug-in modules."),
        "1": ("Bay 1: control and arithmetic", "Twelve mounting panels, seen from the wiring side."),
        "2": (
            "Bay 2: control and arithmetic",
            "The registers: column after column wired alike, one for each of the 18 bits.",
        ),
        "3": (
            "Bay 3: core memory and in-out plugs",
            "4096 words of 18 bits of magnetic core, with the drivers and sense amplifiers around it.",
        ),
    }
    for i, b in enumerate(li.BAYS):
        rng = random.Random(1959 + i)
        ties = [(lambda k, t=t, rng=rng: tie(k, *t, rng)) for t in TIES if t[0] == i]
        parts.append(
            P(f"bay_{b}", text[b][0], mk(f"bay_{b}", lambda k, i=i, rng=rng: rack(k, i, rng), *ties), note=text[b][1])
        )
    for side, s, step in (("right", 1, 1), ("left", -1, 2)):
        for i in range(lay.DOORS):
            far = i % 2
            hinge = lay.DOOR0 + lay.DOORW * (i + far)
            where = "Front" if s > 0 else "Rear"
            pair = i // 2
            span = (0.1 * pair, 0.7 + 0.1 * pair)
            parts.append(
                P(
                    f"panel_door_{side}_{i + 1}",
                    f"{where} door, bay {li.BAYS[pair]}, {'far' if far else 'near'} leaf",
                    c[f"panel_door_{side}_{i + 1}"],
                    [H(step, (sx + s * lay.W, sy + hinge, 900), z, 90 * s * (1 if far else -1), span)],
                    note=f"Covers the wiring side of bay {li.BAYS[pair]}."
                    if s > 0
                    else f"Behind it hangs the plenum door of bay {li.BAYS[pair]} with its power supplies.",
                )
            )
    carry = {
        "11": "Power control 812 and two supplies for the console bay.",
        "1": "Three supplies 728 and the sequence break system, four panels of modules.",
        "2": "Variable supply 734 with its meter, switches for marginal checking, two supplies 728.",
        "3": "Power control 813 with hour meter and breakers, memory supply 735, two supplies 728.",
    }
    for i, b in enumerate(li.BAYS):
        rng = random.Random(728 + i)
        parts.append(
            P(
                f"plenum_door_{b}",
                f"Plenum door, bay {b}",
                mk(f"plenum_{b}", lambda k, i=i, rng=rng: pd.door(k, i, rng)),
                [H(3, (sx + li.DOOR_X[0], sy + li.bay_y(i) + li.DOOR_Y[0], 900), z, 82, (0.1 * i, 0.7 + 0.1 * i))],
                note=carry[b],
            )
        )
    b, r, n, _ = li.HEROES["pulled"]
    mid = (sx + li.EDGE + li.DEPTH / 2, sy + li.slot_y(li.BAYS.index(b), n), li.row_z(r) - 57)
    n2 = li.HEROES["half"][2]
    parts += [
        P("module_1103", "Module 1103, six inverters", mk("module_1103", hero("pulled")), [up(4, (-900, 0, 0)), H(5, mid, z, 180)], note=f"DEC System Building Block from panel {b}{r}, slot {n}: six transistors, six logic inverters."),
        P("module_4106", "Module 4106", mk("module_4106", hero("half")), [up(4, (-300, 0, 0), (0.25, 1))], note=f"DEC System Building Block from panel 11A, slot {n2}."),
        P("reader", "Paper tape reader", [*reader, *mk("reader", pc.reader)], [up(6, (0, -340, 0))], note="Runs on rollers and slides like a drawer into the end of the console bay."),
        P("punch", "Paper tape punch", mk("punch", pc.punch), [up(7, (0, 0, 16), (0, 0.2)), up(7, (430, 0, 0), (0.2, 1))], note="A Teletype punch, 63 lines a second. It sits on two seating studs."),
        P("fan", "Fan and air filter, bay 1", mk("fan", lambda k: pc.fan(k, 1)), [up(8, (0, 0, 216), (0, 0.4)), up(8, (-520, 0, 0), (0.4, 1))], note="One in the floor of every bay. The filter was washed in hot tap water once a month."),
    ]  # fmt: skip
    return {"parts": parts, "steps": STEPS, "replaces": ["frame", "console"], "cables": [], "at": (0, 0, 0)}
