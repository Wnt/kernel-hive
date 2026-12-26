"""The DPS 8/70M cabinets opened: doors, end panels, the CPU's cables, connectors and boards, its regulators and its blower.

Doors, end panels and frames are the closed model's own objects, so both follow dps8_racks_layout.py. Logic side: dps8_racks_logic.py,
power side: dps8_racks_power.py, places: dps8_racks_slots.py. What each part was drawn from: dps8_racks.sources.md, "Inside".
"""

import commodore as cbm
import openable as op
import pipeline as pl
from machines import dps8_racks_layout as lay
from machines import dps8_racks_logic as lg
from machines import dps8_racks_power as pw
from machines import dps8_racks_slots as sl
from machines import place

try:
    import bpy
except ImportError:
    bpy = None

MID = -lay.D / 2
OUT = 425.0  # how far cables and connectors come forward
STEPS = (
    "Open the front doors",
    "Open the rear doors",
    "Take off the end panels",
    "Unplug the cables between the CPU's boards",
    "Pull the free-edge connectors off the boards",
    "Slide six boards out of their slots",
    "Slide out the three +5 V regulators",
    "Take off the blower's air filter",
    "Slide out the blower",
)
STAYS = ("frame", "lug", "pin", "trim", "fork", "wheel", "hub", "stem", "pad", "floor", "roof")
FOLD = {"dr_louvre": "dr_soft", "dr_shade": "dr_void", "dr_metal": "dr_steel"}  # colours the print sheet has already


def fold(obs, m, flat, solid):
    """Fewer materials a door: louvres, dark sheets and bare metal sample the print sheet, which is seen from outside only. The louvre
    strips are open sheets, so each gets a second face for the inside; the dark sheets stay see-through from there."""
    for o in obs:
        me = o.data
        names = [x.name if x else "" for x in me.materials]
        if "dr_louvre" in names:
            i = names.index("dr_louvre")
            big = [list(f.vertices)[::-1] for f in me.polygons if f.material_index == i and f.area > 700]
            extra = bpy.data.meshes.new("inner")
            extra.from_pydata([v.co.copy() for v in me.vertices], [], big)
            extra.materials.append(me.materials[i])
            o2 = bpy.data.objects.new("inner", extra)
            bpy.context.collection.objects.link(o2)
            solid.append(o2)
    todo = [*obs, *solid]
    cbm.swatch(todo, {k: flat[v] for k, v in FOLD.items()}, m)
    for o in todo:
        for i, x in enumerate(o.data.materials):
            if x and x.name in ("dr_print", "dr_lettering"):
                o.data.materials[i] = m
    return todo


def open_kit(a, arts):
    from machines import dps8_racks

    kit = dps8_racks.build(a, arts, True)
    turns = {n: (d["pivot"], d["deg"]) for n, d in kit["panels"].items() if "deg" in d}
    units = [u for u, *_ in lay.CABINETS]
    shut = op.closed(kit, *units)
    printed = bpy.data.materials["dr_print"]
    for node in printed.node_tree.nodes:
        if node.type == "TEX_IMAGE":
            node.image = pl.image(f"{a}/dps8_racks_open_doors.png")
    ink = printed.copy()
    ink.name = "dr_ink"
    ink.use_backface_culling = True
    sheet = f"{a}/dps8_racks_open.png"
    mi = pl.material("dr_inside", "#ffffff", 0.55, tex=sheet, shine=f"{a}/dps8_racks_open_shine.png")
    mc = pl.material("dr_clear", "#dfe3e0", 0.12)
    q = mc.node_tree.nodes["Principled BSDF"]
    q.inputs["Alpha"].default_value, mc.blend_method = 0.22, "BLEND"

    def draw(name, x, fn, *args):
        """fn(k, km, kc, *args) in the cabinet at x; bare metal, `km`, is told apart by the sheet alone, so it shares k; empty kits are dropped."""
        ks = [lg.Kit(arts) for _ in range(2)]
        fn(ks[0], *ks, *args)
        return place([k.make(f"bits_{name}", mat) for k, mat in zip(ks, (mi, mc), strict=True) if k.f], (x, MID, 0))

    P, move, hinge = op.Part, op.move, op.hinge
    pos = {u: x for u, x, *_ in lay.CABINETS}
    out = {}
    for u in units:
        gone = [o for o in shut[u] if o.name.split(".")[0] not in STAYS]
        shut[u] = [o for o in shut[u] if o not in gone]
        for o in gone:
            bpy.data.objects.remove(o)
        out[u] = fold(shut[u], bpy.data.materials["dr_print"], arts["flat"], [])

    feet = {}  # left edge and lower edge of the lowest configuration panel on each left door
    for u in units:
        at = [
            o.matrix_world @ v.co
            for o in shut[f"panel_{u}_front_left"]
            if o.name.startswith("panelbox")
            for v in o.data.vertices
        ]
        feet[u] = (min(p.x for p in at), min(p.z for p in at))
    parts = []
    word = {"iom": "I/O multiplexer", "mmu": "Memory unit", "cpu": "CPU"}
    note = {
        "iom": "Moves data between memory and the disks, tapes and terminals on its own, so the processors can compute.",
        "mmu": "Main memory and its system controller. No photo of its inside: its boards are generic, without names.",
        "cpu": "The processor: five modules of 19 board slots, A0 at the top to A4.",
    }
    for u in units:
        parts.append(
            P(
                f"frame_{u}",
                f"{word[u]} cabinet",
                out[u],
                ao=(512, 512),
                mates=(f"rack_{u}", f"back_{u}"),
                note=note[u],
            )
        )
    # doors: right one laps behind left one; between two cabinets one opens wide and the other makes way
    wide = {
        ("iom", "left"): 100,
        ("iom", "right"): 90,
        ("mmu", "left"): 90,
        ("mmu", "right"): 65,
        ("cpu", "left"): 115,
        ("cpu", "right"): 100,
    }
    boxes = {"iom": "IOM configuration panel", "mmu": "memory configuration panel", "cpu": "CPU configuration panel"}
    for n, (pivot, deg) in turns.items():
        _, u, face, side = n.split("_")
        front = face == "front"
        turn = wide[u, side] if front else min(abs(deg), 100)  # at the ends of the row 115 would cut into the end panel
        span = (0, 0.8) if side == "left" else (0.12, 1)
        text = ""
        if front and side == "left":
            text = f"The {boxes[u]} hangs on its inside."
        elif front:
            text = "The bright strip on its free edge laps behind the left door."
        else:
            text = "The rear doors follow the front ones; only their louvres are known from a photo."
        parts.append(P(n, f"{word[u]} {face} door, {side}", fold(shut[n], ink, arts["flat"], []),
                       [hinge(1 if front else 2, pivot, (0, 0, 1), turn if deg > 0 else -turn, span)], note=text))  # fmt: skip
    for s, n in ((-1, "left"), (1, "right")):
        parts.append(P(f"panel_end_{n}", f"{n.capitalize()} end panel", fold(shut[f"panel_end_{n}"], ink, arts["flat"], []), [move(3, (s * 330, 0, 0))],
                       note="Bolted on at the ends of a row only; between two cabinets there is none."))  # fmt: skip

    x = pos["cpu"]
    pulled = {(r, s) for r, s, _ in sl.SLIDING}

    def cpu_rack(k, km, kc):
        lg.cage(k, km, kc, 5, True)
        for r in sl.CPU:
            for i, _ in sl.boards(r):
                if (r, sl.LETTERS[i]) not in pulled:
                    lg.board(k, sl.z(r, i))
        lg.cable_space(k, km, "p_maint")
        k.lead(
            [
                (sl.W[0] + 82, 96, sl.up(1560)),
                (sl.W[0] + 60, 80, sl.up(1500)),
                (sl.W[0] + 40, 84, sl.up(1320)),
                (sl.W[0] + 66, 150, sl.up(1130)),
                (sl.W[0] + 84, 260, sl.up(1075)),
                (sl.W[0] + 90, 380, sl.up(1050)),
            ],
            7,
            "plug",
            10,
            6,
        )

    def cpu_power(k, km, kc):
        pw.column(k, "cpu", True)
        pw.plenum(k)

    def cpu_back(k, km, kc):
        lg.backpanel(k, km, 5, True)
        pw.power_rear(k, km, True)
        pw.filter_front(k, True)
        pw.rear_space(k)

    def connectors(k, km, kc):
        for r, u, w, s, _, _, col in sl.EDGE_CONNECTORS:
            lg.edge_connector(k, km, s, sl.z(r, w), sl.z(r, u), f"lab_{r}{u}{s}", col)

    def harness(k, km, kc):
        z = sl.z(0, "A") + 1
        lg.boot(k, kc, "L", z, "end_ETCMP-L")
        px, top = sl.W[0] + 82, sl.up(1714)
        k.lead([(sl.TONGUES["L"][0] + 70, 74, z + 1), (sl.TONGUES["L"][1] - 5, 62, z + 6), (sl.TONGUES["R"][0] + 50, 58, z + 4), (sl.TONGUES["R"][1], 64, z - 6), (sl.W[0] + 24, 70, z - 24),
                (px - 16, 66, top - 52), (px, 78, top - 54.5)], 5, "plug", 10, 6)  # fmt: skip
        k.bar(px - 21, px + 21, 78, 94, top - 61, top - 48, "blockgrey")
        lg.foot_cables(k, kc)

    parts += [
        P("rack_cpu", "CPU board modules A0 to A4", draw("rack_cpu", x, cpu_rack), ao=(1024, 1024), mates=("frame_cpu", "power_cpu", "back_cpu"),
          note="57 boards lie flat, their contacts to the front as well as to the rear. The tags at the right name each board."),
        P("power_cpu", "CPU power column", draw("power_cpu", x, cpu_power), ao=(768, 768), mates=("frame_cpu", "rack_cpu"),
          note="Mains breaker at the bottom, then power entry, control panel, voltage selector and regulators. The cream duct beside it carries cooling air."),
        P("back_cpu", "CPU backpanel", draw("back_cpu", x, cpu_back), ao=(768, 768), mates=("frame_cpu", "rack_cpu", "power_cpu"),
          note="Tens of thousands of wire-wrapped joints link the boards. The red strips carry the supply voltage."),
    ]  # fmt: skip
    ends = {
        "cable_eisdm": "Joins module A0, slot M, to module A1, slot E.",
        "cable_etcab": "One cable with three connectors: A1 slot M, A1 slot U and A2 slot U.",
        "cable_etmbb": "Runs down the left side from module A2, slot C, to A3, slot Q.",
    }
    for i, (n, name, plugs) in enumerate(sl.CABLES):
        parts.append(
            P(
                n,
                name,
                draw(n, x, lambda k, km, kc, e=plugs: lg.cable(k, kc, e)),
                [move(4, (0, -OUT - 60, 0), (0.12 * i, 0.64 + 0.12 * i))],
                note=ends[n],
            )
        )
    parts.append(
        P(
            "cable_other",
            "Cables to the rest of the system",
            draw("harness", x, harness),
            [move(4, (0, -OUT - 60, 0), (0.36, 1))],
            note="White and black bundles leave the lower modules for other units. The thin one at the top runs from board ETCMP to the maintenance connector.",
        )
    )
    parts.append(P("connectors_cpu", "Free-edge connectors", draw("connectors", x, connectors), [move(5, (0, -OUT, 0))], ao=(512, 512),
                   note="Each joins the front contacts of two boards. The label names both boards and the hand; the bail is for pulling."))  # fmt: skip
    told = {"EISDA2": "One of eight like it, A0 slot R to A1 slot D."}
    for i, (r, s, far) in enumerate(sl.SLIDING):
        name = dict(sl.boards(r))[sl.LETTERS.index(s)]

        def one(k, km, kc, r=r, s=s):
            lg.board(k, sl.z(r, s), full=True)
            lg.packages(k, sl.z(r, s), False)

        parts.append(P(f"board_{name.lower()}", f"Board {name}", draw(name, x, one), [move(6, (0, -far, 0), (0.1 * i, 0.5 + 0.1 * i))],
                       note=f"Module A{r}, slot {s}. {told.get(name, '')} No photo of its face: only the front edge follows one.".replace("  ", " ")))  # fmt: skip
    for i, (loc, kind) in enumerate((n, sl.PLATES["cpu"][n]) for n in pw.SLIDES):
        parts.append(P(f"regulator_{loc}", f"+5 V regulator {loc.upper()}, {kind}", draw(loc, x, lambda k, km, kc, n=loc, q=kind: pw.regulator(k, n, q)),
                       [move(7, (0, -pw.CLEAR, 0), (0.12 * i, 0.25 + 0.12 * i)), move(7, (pw.SHIFT, 0, 0), (0.25 + 0.12 * i, 0.35 + 0.12 * i)),
                        move(7, (0, -150 - 30 * i, 0), (0.35 + 0.12 * i, 0.75 + 0.12 * i))], ao=(256, 256),
                       note="Turns rectified mains into the 5 volts of the logic. " + ("It sets the voltage for the others." if kind == "master" else "It follows the master below.")))  # fmt: skip
    parts += [
        P("filter_cpu", "Blower air filter", draw("filter", x, lambda k, km, kc: pw.filter_front(k)), [move(8, (0, -pw.CLEAR, 0), (0, 0.25)), move(8, (pw.SHIFT, 0, 0), (0.25, 0.4)), move(8, (0, -445, 0), (0.4, 1))],
          note="A metal screen in an aluminium frame."),
        P("blower_cpu", "Blower", draw("blower", x, lambda k, km, kc: pw.blower(k)), [move(9, (0, -330, 0))], ao=(512, 512),
          note="Draws room air in through the door louvres and drives it up past the boards. Its body is an estimate."),
    ]  # fmt: skip

    def iom_rack(k, km, kc):
        lg.cage(k, km, kc, 3, False)
        for r, row in sl.IOM.items():
            for s, kind in row:
                if kind == "led":
                    continue
                z = sl.z(r, s)
                lg.board(k, z, silver=r != 1)
                if kind == "g":
                    lg.edge_connector(k, km, "R", z, z, None)
                elif kind == "x":
                    lg.boot(k, kc, "R", z + 1)
        lg.iom_leads(k)
        lg.cable_space(k, km, "p_maint")

    def plain_power(k, km, kc, u):
        pw.column(k, u, False)
        pw.plenum(k)
        pw.filter_front(k)

    def plain_back(k, km, kc, n, seed):
        lg.backpanel(k, km, n, False, seed)
        pw.power_rear(k, km, False)
        pw.filter_front(k, True)
        pw.rear_space(k)

    def led(k, km, kc):
        z = sl.z(2, "D")
        lg.board(k, z, art="ledboard", full=True)
        lg.packages(k, z, True)

    def mmu_rack(k, km, kc):
        lg.cage(k, km, kc, 5, False)
        for r in range(5):
            for i in range(0, 19, 2 if r % 2 else 1):
                lg.board(k, sl.z(r, i))
        lg.cable_space(k, km, "p_scope")

    for u, rack, n in (("iom", iom_rack, 3), ("mmu", mmu_rack, 5)):
        mates = tuple(f"{q}_{u}" for q in ("frame", "rack", "power", "back"))
        parts += [
            P(f"rack_{u}", "IOM board modules" if u == "iom" else "Memory unit boards", draw("rack_" + u, pos[u], rack), ao=(768, 768), mates=mates,
              note="Three modules are fitted; the space for two more is open to the rear door." if u == "iom" else "Generic boards: no photo or slot list of this cabinet was found."),
            P(f"power_{u}", f"{word[u]} power column", draw("power_" + u, pos[u], plain_power, u), ao=(768, 768), mates=mates,
              note="A photo shows the same column in this cabinet as in the CPU's." if u == "iom" else "Drawn like the CPU's: no photo of this one was found."),
            P(f"back_{u}", f"{word[u]} backpanel", draw("back_" + u, pos[u], plain_back, n, 5 + n), ao=(512, 512), mates=mates,
              note="Drawn like the CPU's: no photo of this one was found."),
        ]  # fmt: skip
    parts.append(P("board_iom", "IOM board with lamps", draw("led", pos["iom"], led), [move(6, (0, -300, 0), (0.5, 1))],
                   note="Seven red lamps on its front edge. Only the first few centimetres of its face follow a photo."))  # fmt: skip

    cables = []  # from the foot of the configuration panel to the post beside the hinge (open-01)
    for u in units:
        x, left, foot = pos[u], *feet[u]
        a0 = op.end(f"frame_{u}", (x - lay.HALF + 26, MID + 64, foot - 60), (0.2, -0.5, -0.8), (0, 0, 7))
        b0 = op.end(f"panel_{u}_front_left", (left + 45, MID + 44, foot), (-0.3, 0, -1), (7, 0, 0))
        cables.append({"wires": ["#232326", "#8a8d92", "#232326", "#3a3a40"], "r": 3.2, "a": a0, "b": b0})
    return {"parts": parts, "steps": STEPS, "replaces": units, "cables": cables, "at": (0, 0, 0)}
