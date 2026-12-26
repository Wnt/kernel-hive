"""The CRAY X-MP/48 that comes apart: outer doors of three columns, the clear cover of the power wedge, the seat and front cover beside it,
two modules drawn out of a column and one of them parted, four covers inside the C. Everything else stays as in the closed model and
is made by its own functions; the insides are in crayxmp_inside.py. The order and the ways are ESTIMATES unless crayxmp.sources.md says so."""

import math
import random

import bits
import commodore as cbm
import geo
import pipeline as pl
from machines import crayxmp_bench as bench
from machines import crayxmp_inside as ins
from machines import crayxmp_layout as lay
from machines import crayxmp_slots as sl
from machines import crayxmp_tower as tower
from machines import crayxmp_wedge as wedge
from openable import Part, hinge, move

STEPS = (
    "Take the doors off three columns",
    "Slide the clear cover off the power supplies",
    "Lift the next seat onto its neighbour",
    "Lay down the front cover of the bench",
    "Pull the red leads off two modules",
    "Slide two modules out from between the cold bars",
    "Part the two copper plates of a module",
    "Lift a circuit board off its copper plate",
    "Take out the two middle covers inside the C",
    "Take out the covers beside them",
)
ORIGIN = (0, 0, 0)


def out(phi, d, z=0.0):
    x, y = lay.polar(d, phi)
    return (x, y, z)


def orbit(step, shift, deg, span):
    """Turn about the axis of the C a part that `shift` has carried there: hinges are given in the rest place."""
    return hinge(step, (-shift[0], -shift[1], 0), (0, 0, 1), deg, span)


def doors(m):
    parts = []
    for i in sl.DOORS:
        phi, c = lay.phi(i), lay.COLS[i]
        obs = tower.door(m, {"B": "blue", "Y": "yellow"}.get(c))
        if c == "O":
            obs.append(tower.skin(m["clear"], 3, name="pane"))
        tower.turn(obs, phi)
        away = out(phi, 950)
        # it clears the seats, goes round the bench and is set down on the floor
        end = {4: -83, 5: -70, 6: 76}[i]
        a, b = {4: (0.0, 0.62), 5: (0.16, 0.8), 6: (0.0, 0.62)}[i]
        how = [
            move(1, out(phi, 14), (a, a + 0.03)),  # clear of the hung plate at the foot of the column
            move(1, (0, 0, 45), (a + 0.02, a + 0.09)),
            move(1, out(phi, 936), (a + 0.07, a + 0.34)),
            orbit(1, away, end - phi, (a + 0.34, b + 0.08)),
            move(1, (0, 0, -45 - lay.DOOR[0]), (b + 0.08, b + 0.2)),
        ]
        name = {"B": "Blue column door", "Y": "Yellow column door", "O": "Clear column door"}[c]
        note = {
            "B": "Hollow sheet in a black frame, 1.5 m tall. The doors only cover: the frame carries the machine.",
            "Y": "Built like the blue one. Blue and yellow doors take turns round the machine.",
            "O": "Clear, so that the modules can be seen.",
        }[c]
        parts.append(Part(f"panel_door_{i + 1}", name, obs, how, note=note))
    return parts


def covers(m):
    parts = []
    for n, i in enumerate(sl.INNER):
        phi = lay.phi(i)
        frame, sheet = tower.inner_panel(m)
        obs = tower.turn([*frame, sheet], phi)
        s = 1 if i > 5 else -1
        c = lay.polar(lay.CHORD_IN, phi)
        if i in (5, 6):  # straight out through the opening of the C, then aside
            how = [
                move(9, (0, 1500, 0), (0, 0.6)),
                move(9, (s * 570, 0, 0), (0.6, 0.9)),
                move(9, (0, 0, -lay.DOOR[0]), (0.6, 1)),
            ]
        else:
            a, b = (0.0, 0.5) if i == 4 else (0.5, 0.5)  # one after the other: the opening is narrow
            how = [
                move(10, (-0.72 * c[0], 330, 0), (a, a + 0.3 * b)),
                move(10, (0, 1400, 0), (a + 0.3 * b, a + 0.65 * b)),
                move(10, (s * 840, 0, 0), (a + 0.65 * b, a + b)),
                move(10, (0, 0, -lay.DOOR[0]), (a + 0.65 * b, a + b)),
            ]
        word = ("outer left", "middle left", "middle right", "outer right")[3 - n]
        parts.append(
            Part(
                f"panel_inner_{i + 1}",
                f"Inner cover, {word}",
                obs,
                how,
                note="Behind these flat covers run all the wires between the modules."
                if i == 5
                else "One of the flat covers inside the C. The wiring between the modules runs behind it.",
            )
        )
    return parts


def seat(m):
    phi = sl.SEAT
    lid = [bench.lid(m)]
    a = math.radians(lay.STEP) - 0.004  # the board under the cushions
    r0, r1 = lay.CHORD / math.cos(a / 2) - 24, lay.RB - 14
    rim = [bench.radial(r0, t) for t in (-a, 0, a)] + [bench.radial(r1, t) for t in (a, 0, -a)]
    lid.append(tower.plate("board", rim, "z", 439.2, 440.6, m["cx_black"]))
    front = [bench.front(m)]
    tower.turn(lid + front, phi)
    fwd = out(phi, 50)
    # out from under the door behind it, up, and round
    how = [
        move(3, out(phi, 28), (0, 0.18)),
        move(3, (0, 0, 92), (0.18, 0.42)),
        move(3, out(phi, 22), (0.4, 0.5)),
        orbit(3, fwd, 45, (0.5, 1)),
    ]
    foot = out(phi, lay.RB - 12)
    ax = (math.cos(math.radians(phi)), math.sin(math.radians(phi)), 0)
    down = [move(4, out(phi, 75, 14), (0, 0.4)), hinge(4, foot, ax, 90, (0.4, 1)), move(4, (0, 0, -10), (0.4, 1))]
    return [
        Part(
            "panel_seat",
            "Seat of a bench segment",
            lid,
            how,
            ao=(512, 512),
            note="Two padded seats in one cover, over the power supplies of two columns.",
        ),
        Part(
            "panel_front",
            "Front cover of the bench",
            front,
            down,
            note="Closes the front of the bench, before the power supplies.",
        ),
    ]


def wiring(k, arts, x):
    """Bays and ladders, in one mesh and one material."""
    for n, i in enumerate(sl.INNER):
        ins.bay(k, arts, i, n)
    ins.ladders(k, [lay.phi(i) - lay.STEP / 2 for i in sl.INNER] + [lay.phi(sl.INNER[-1]) + lay.STEP / 2])
    ins.coax_loop(k, 6)
    return [k.make("bits_wiring", x)]


def modules(kit, arts, x):
    """Lower half (parent), upper half, its upper board; and a whole module."""
    i = 6
    phi = lay.phi(i)
    spot = (phi, sl.MID, sl.FRONT)
    z0, z1 = sl.edge_z(sl.APART), sl.edge_z(sl.APART + 1)
    front = (*lay.polar(-sl.FRONT, phi), z0)
    rad = math.radians(phi)
    across, back = (math.cos(rad), math.sin(rad), 0), (-math.sin(rad), math.cos(rad), 0)

    def way(a, b, c):
        return (a * across[0] + b * back[0], a * across[1] + b * back[1], c)

    k = kit()
    ins.turned(k, *spot, z0)
    ins.copper(k, arts)
    ins.spacers(k)
    ins.plate_side(k, arts, *spot, z0, "a", 1)
    ins.plate_side(k, arts, *spot, z0, "d", 1, True)
    low = Part(
        "module", "Module, lower half", [k.make("bits_module", x)],
        [move(6, out(phi, 560), (0, 0.75)), hinge(6, front, across, 32, (0.72, 1))],
        note="Two copper plates carry four circuit boards. The plates take the heat to the cold bars of the column.",
    )  # fmt: skip
    k = kit()
    ins.turned(k, *spot, z1)
    ins.copper(k, arts)
    ins.plate_side(k, arts, *spot, z1, "d", 1, True)
    high = Part(
        "module_upper",
        "Module, upper copper plate",
        [k.make("bits_upper", x)],
        [move(7, (0, 0, 80), (0, 0.6)), move(7, way(0, 100, 0), (0.55, 1))],
        parent="module",
        note="It carries two of the module's four circuit boards and takes their heat to the cold bars.",
    )
    k = kit()
    ins.plate_side(k, arts, *spot, z1, "a", 2)
    board = Part(
        "module_board", "Circuit board", [k.make("bits_board", x)], [move(8, (0, 0, 60), (0, 0.5)), move(8, way(186, 0, 0), (0.45, 1))],
        parent="module_upper", note="A 6 by 8 inch board with 80 flat-pack chips. The black connector is at the front, the gold pins plug into the chassis.",
    )  # fmt: skip
    k = kit()
    za, zb = sl.edge_z(sl.WHOLE), sl.edge_z(sl.WHOLE + 1)
    for z in (za, zb):
        ins.turned(k, *spot, z)
        ins.copper(k, arts)
        if z == za:
            ins.spacers(k)
        ins.plate_side(k, arts, *spot, z, "a", int(z == zb))
        ins.plate_side(k, arts, *spot, z, "d", 0, True)
    whole = Part(
        "module_whole",
        "Module on its way out",
        [k.make("bits_whole", x)],
        [move(6, out(phi, 165), (0.2, 1))],
        note="A column holds 72 modules in slots one above the other.",
    )
    return [low, high, board, whole], (sl.APART, sl.APART + 1, sl.WHOLE, sl.WHOLE + 1)


def build(a, arts, m):
    uv, flat = arts["in_flat"], arts["flat"]
    x = pl.material("xi_sheet", "#ffffff", 0.5, tex=f"{a}/crayxmp_open.png", shine=f"{a}/crayxmp_open_shine.png")
    m["xi_blue"] = pl.material("xi_blue", "#4c9ec6", 0.45)

    def kit():
        return bits.Kit(uv)

    mods, pulled = modules(kit, arts, x)
    # tower: as in the closed model, but for the three open columns and the webs between the open bays
    fixed, ends = [], []
    for i, c in enumerate(lay.COLS):
        phi = lay.phi(i)
        if i not in sl.DOORS:
            fixed += tower.turn(tower.door(m, {"B": "blue", "Y": "yellow"}[c]), phi)
        if c == "O":
            fixed += tower.turn(tower.open_column(m, arts), phi)
        if i in sl.DOORS:  # close the gap between the chassis and the webs
            fixed += tower.turn(
                [
                    geo.box(
                        "flange",
                        (9.5, 2, lay.DOOR[1] - 12 - lay.DOOR[0]),
                        (s * 132.3, -701, lay.DOOR[0]),
                        m["cx_frame"],
                        0,
                    )
                    for s in (-1, 1)
                ],
                phi,
            )
        if i not in sl.INNER:
            frame, sheet = tower.inner_panel(m)
            fixed += tower.turn([*frame, sheet], phi)
        ends += tower.turn(tower.roof(m), phi)
        fixed += tower.turn(
            [geo.box("kick", (2 * lay.HALF_IN + 1.6, 4, lay.DOOR[0] - 2), (0, -lay.CHORD_IN - 3, 0), m["cx_black"], 0)],
            phi,
        )
    for i in sl.INNER:  # floor of the open columns, and the dark front under it
        phi, t = lay.phi(i), math.tan(math.radians(lay.STEP / 2))
        y0, y1 = lay.CHORD_IN + 14, 733 * math.cos(math.radians(lay.STEP / 2))
        base = tower.plate(
            "base", [(-y0 * t, -y0), (y0 * t, -y0), (y1 * t, -y1), (-y1 * t, -y1)], "z", 434, 438, m["cx_alu"]
        )
        # behind the wires it is dark: a wall between the bay and the chassis, and the floor before it
        yb = 345
        dark = [(-y0 * t, -y0), (y0 * t, -y0), (yb * t, -yb), (-yb * t, -yb)]
        base = [
            base,
            tower.plate("dark", dark, "z", 438, 439, m["cx_black"]),
            geo.box("wall", (2 * yb * t, 2, lay.DOOR[1] - 445), (0, -yb, 438), m["cx_black"], 0),
        ]
        fixed += tower.turn([*base, geo.box("skirt", (2 * y1 * t, 3, 434), (0, -y1 + 2, 0), m["cx_black"], 0)], phi)
    for j in range(13):
        if sl.INNER[0] <= j <= sl.INNER[-1] + 1:
            y0, y1 = -(lay.R - 7), -ins.LADDER[2]
            web = geo.box(
                "web", (4.4, y1 - y0, lay.DOOR[1] - 6 - lay.DOOR[0]), (0, (y0 + y1) / 2, lay.DOOR[0]), m["cx_frame"], 0
            )
        else:
            web = tower.web(m)
        fixed += tower.turn([web], -135 + lay.STEP * j)
    for s in (-1, 1):
        cover, rest = tower.end_cabinet(m, arts, s)
        ends += cover + rest
    seats, shut = [], []
    for phi in (-112.5, -67.5, 22.5, 67.5, 112.5):
        case = bench.case(m)
        if phi == sl.SEAT:  # the foot under the cover stays, the box is the aluminium one of the power wedge
            gone = [o for o in case if not o.name.startswith("foot")]
            case = [o for o in case if o not in gone]
            for o in gone:
                geo.bpy.data.objects.remove(o)
        else:
            shut += tower.turn([bench.lid(m), bench.front(m)], phi)
        seats += tower.turn(case, phi)
    for s in (-1, 1):
        seats += bench.end_cover(m, s)
    shown = wedge.shell(m) + wedge.supplies(m, arts) + wedge.plumbing(m) + wedge.manifold(m) + wedge.terminals(m)
    tower.turn(wedge.fit(shown), lay.WEDGE)
    thin = [o for o in shown if o.name.split(".")[0] in ("capillary", "w")]
    thin += [o for o in fixed if o.name.split(".")[0] in ("cords", "wires")]
    shown, fixed = ([o for o in obs if o not in thin] for obs in (shown, fixed))
    cover = tower.turn(wedge.fit(wedge.rims(m) + wedge.clear(m["clear"])), lay.WEDGE)
    second, thin2 = ins.power(m, arts)
    tower.turn(second + thin2, sl.SEAT)
    k = kit()
    ins.grille(k, arts, sl.SEAT)
    second.append(k.make("bits_grille", x))
    parts = [
        Part(
            "frame",
            "Columns",
            fixed,
            ao=(2048, 2048),
            mates=("bench",),
            note="Twelve columns of 22.5 degrees.",
        ),
        Part(
            "ends",
            "Roof and end cabinets",
            ends,
            ao=(1024, 1024),
            mates=("frame", "bench"),
            note="The roof has one plate for each column; a cabinet closes each end of the C.",
        ),
        Part(
            "bench",
            "Bench",
            seats + shut,
            ao=(1024, 1024),
            mates=("frame", "panel_seat", "panel_front"),
            note="The ring of seats round the columns hides the power supplies.",
        ),
        Part(
            "power_clear",
            "Power supplies under the clear cover",
            shown,
            ao=(1024, 1024),
            mates=("bench",),
            note="Bolted to two cold plates, which refrigerant in the copper pipes keeps cool.",
        ),
        Part(
            "power_seat",
            "Power supplies under the seat",
            second,
            ao=(1024, 1024),
            mates=("bench",),
            note="The blue box is a fan. Every segment of the bench holds such a set.",
        ),
        Part(
            "wires_power",
            "Control wires",
            thin + thin2,
            note="Thin leads at the power supplies. Their task is an estimate.",
        ),
    ]
    for i, name in ((4, "Column with all its modules"), (6, "Column with empty shelves")):
        k = kit()
        ins.column(k, i, arts, lay.phi(i), pulled if i == 6 else ())
        obs = [k.make(f"bits_column_{i}", x), *tower.turn(ins.strips(m, arts), lay.phi(i))]
        note = (
            "Red plugs bring the current to an arm at each side of every plate."
            if i == 4
            else "Shelf by shelf, the cold bars at both sides hold the edges of the copper plates."
        )
        parts.append(Part(f"column_{i + 1}", name, obs, note=note))
    parts += mods
    for s, word in ((-1, "left"), (1, "right")):
        k = kit()
        ins.turned(k, lay.phi(6))
        for e in pulled:
            ins.lead(k, s, e, random.Random(e))
        rad = math.radians(lay.phi(6))
        parts.append(
            Part(
                f"leads_{word}",
                f"Power leads, {word}",
                [k.make("bits_leads", x)],
                [move(5, (s * 15 * math.cos(rad), s * 15 * math.sin(rad), 0))],
                note="Red leads that bring the current to the modules from this side.",
            )
        )
    parts += doors(m)
    way = out(lay.WEDGE, 640)
    parts.append(
        Part(
            "panel_clear",
            "Clear cover",
            cover,
            [move(2, way)],
            note="A museum's addition: in service a padded seat and a front cover lay here.",
        )
    )
    parts += seat(m)
    parts.append(
        Part(
            "wiring",
            "Wire mat",
            wiring(kit(), arts, x),
            note="Twisted pairs join the modules of all the columns here, on the short side of the C.",
        )
    )
    parts += covers(m)
    for p in parts:
        cbm.swatch(p.objs, flat, m["print"])
        cbm.swatch(p.objs, uv, x)
    return {"parts": parts, "steps": STEPS, "replaces": ["tower", "bench", "wedge", "wires", "clear"], "at": ORIGIN}
