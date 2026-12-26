"""The T3E taken apart: the power box of the first cabinet, the side and one module of the second. The covers come off as the maker's repair
manual tells (HMM-175: side panels pulled out at the foot and lifted, access panels, module with its handle); how far parts travel and
the hinge edge of the module door and side door are chosen here."""

import commodore as cbm
import geo
import openable as op
import pipeline as pl
from machines import crayt3e_ends as ends
from machines import crayt3e_inside as ins
from machines import crayt3e_layout as lay
from machines import crayt3e_module as mod
from machines import crayt3e_shape as shape
from machines import place

STEPS = ["Open the door over the power box", "Swing out the upper plate with the switches", "Take off the covers of the control supplies and the lower plate",
         "Pull out a group of control supplies and the main breaker", "Open the side door and take off the three side panels", "Take off the covers of the wire mat",
         "Pull out a power supply of a module", "Open the door over the modules", "Unplug two hoses and pull out a module", "Take the module apart"]  # fmt: skip
UP = (0, 0, 1)
A, B = 0, 1


def split(obs):
    out = {}
    for o in obs:
        out.setdefault(o.name.split(".")[0], []).append(o)
    return out


def build(a, arts, m):
    art, flat = arts["inside"], arts["print"]["flat"]
    x = pl.material("inside", "#ffffff", 0.5, tex=f"{a}/crayt3e_inside.png", shine=f"{a}/crayt3e_inside_shine.png")
    parts = []

    def bits(name, *fills):
        k = ins.Kit(art["patch"], art["xt"])
        for f, *args in fills:
            f(k, *args)
        return k.make("bits_" + name, x)

    def add(i, pid, name, note, objs, motions=(), world=(), **kw):
        obs = [*place(objs, *lay.world(i)), *world]
        cbm.swatch(obs, flat, m["print"])
        parts.append(op.Part(pid, name, obs, list(motions), note=note, **kw))

    def mv(i, step, by, span=(0, 1)):
        """Slide in the frame of cabinet i."""
        s = -1 if i else 1
        return op.move(step, (s * by[0], s * by[1], by[2]), span)

    def turn(i, step, at, axis, deg, span=(0, 1)):
        s = -1 if i else 1
        return op.hinge(step, lay.to_world(i, at), (s * axis[0], s * axis[1], axis[2]), deg, span)

    # ---- first cabinet
    def lettering():
        from machines import crayt3e

        return crayt3e.lettering(m, arts["ink"])

    walls = [shape.side(m, w, k) for w in ("right", "left") for k in range(4)]
    add(A, "cabinet_1", "First cabinet", "Each cabinet holds up to 34 modules with eight processors each and a clock module. A liquid cools them.",
        [*walls, *shape.roof(m), *shape.rear_door(m), bits("frame_1", (ins.frame, False))], ao=(1024, 1024))  # fmt: skip
    add(A, "door_front", "Door over the power box", "Its red strips turn the corner in four steps.", shape.front_door(m) + lettering(),
        [turn(A, 1, (lay.X(57), lay.FRONT_BACK, 0), UP, -176)], ao=(512, 512))  # fmt: skip
    add(A, "power_box", "Power box", "The mains come in here and go out to the supplies on copper rails. A horn warns of a fault.", [bits("box", (ins.power_box,), (ins.small_breakers,))], ao=(512, 512))  # fmt: skip
    top, lamps = ends.wacs_plate(m, arts["print"])
    add(A, "plate_switches", "Plate with switches and display", "The system behind it watches warnings and controls power and cooling. Two dew point monitors sit on its back.",
        [*top, *(o for obs in lamps.values() for o in obs), bits("plate", (ins.panel_rear,))], [turn(A, 2, (ins.BOX[0] + 2, lay.BOX_Y - 5, 0), UP, -90)], ao=(512, 512))  # fmt: skip
    add(A, "boards_control", "Boards and capacitors of the control system", "One board controls the cabinet, the other watches the modules. The capacitors carry them over a short loss of power.",
        [bits("boards", (ins.control_boards,), (ins.capacitors,))])  # fmt: skip
    aside = -1010
    add(A, "covers_supplies", "Covers of the control supplies", "Three breakers can be reached through the middle window.", ends.strip(m, arts["print"]),
        [mv(A, 3, (0, -130, 0), (0, 0.15)), mv(A, 3, (aside, 0, 0), (0.15, 0.6))])  # fmt: skip
    add(A, "plate_lower", "Lower access plate", "The main breaker has to be switched off before this plate comes off.", ends.access(m),
        [mv(A, 3, (0, -130, 0), (0.4, 0.55)), mv(A, 3, (aside, 0, 0), (0.55, 1))])  # fmt: skip
    add(A, "supply_left", "Control supplies, left group", "Three small supplies feed the control system.", [bits("sup0", (ins.control_supply, 0))], [mv(A, 4, (0, -330, 0), (0, 0.6))])  # fmt: skip
    add(
        A,
        "supply_right",
        "Control supplies, right group",
        "A second group stands beside the breakers.",
        [bits("sup1", (ins.control_supply, 1))],
    )
    add(
        A,
        "filters",
        "Mains filters",
        "Four filters keep the noise of the machine out of the mains.",
        [bits("filters", (ins.filters,))],
    )
    add(
        A,
        "breaker_main",
        "Main breaker",
        "It cuts the mains of the whole cabinet.",
        [bits("cb1", (ins.main_breaker,))],
        [mv(A, 4, (0, -330, 0), (0.4, 1))],
    )

    # ---- second cabinet
    slot, hoses, mine, mods = ins.OUT_SLOT, [], [], []
    for n in range(1, lay.SLOTS_N + 1):
        if n == slot:
            mine += ends.hose(m, "red", n) + ends.hose(m, "blue", n)
            continue
        mods += ends.module_front(m, arts["print"], n)
        if n != lay.CLOCK:
            mods += [geo.join(ends.power_lamps(m, n), "led")]
        hoses += ends.hose(m, "red", n) + ends.hose(m, "blue", n)
    fixed = [shape.side(m, "right", k) for k in range(4)]
    add(B, "cabinet_2", "Second cabinet", "It stands turned round, with its modules to the front. Cables in the covered way join it to the first one.",
        [*fixed, *shape.roof(m), *shape.front_door(m), *lettering(), bits("frame_2", (ins.frame,), (ins.side_wall,))], world=shape.link(m), ao=(1024, 1024))  # fmt: skip
    add(B, "door_side", "Side door", "Behind it one can reach the breakers and cords of all the supplies.", [shape.side(m, "left", 0)],
        [turn(B, 5, (lay.X(38), lay.SEAMS[1] - lay.GAP, 0), UP, -90, (0, 0.3))], ao=(256, 512))  # fmt: skip
    for k, word in ((1, "front"), (2, "middle"), (3, "rear")):
        s, e = 0.1 + 0.2 * (3 - k), 0.5 + 0.2 * (3 - k)
        q = e - s
        far = 380 + 125 * (3 - k)
        y0 = lay.SEAMS[k]
        add(B, f"panel_side_{k}", f"Side panel, {word}", "Magnets hold its foot. It is pulled out at the foot and lifted off.", [shape.side(m, "left", k)],
            [turn(B, 5, (lay.X(57), y0, 1900), (0, 1, 0), 3, (s, s + 0.15 * q)), mv(B, 5, (0, 0, 45), (s + 0.15 * q, s + 0.3 * q)), mv(B, 5, (-far, 0, 0), (s + 0.3 * q, s + 0.6 * q)),
             turn(B, 5, (lay.X(57), y0, 1900), (0, 1, 0), -3, (s + 0.6 * q, s + 0.7 * q)), mv(B, 5, (0, 2110 - y0, 0), (s + 0.6 * q, e)), mv(B, 5, (0, 0, -45), (e - 0.1 * q, e))], ao=(256, 512))  # fmt: skip
    add(B, "power_rear", "Breakers and copper rails of the supplies", "The rails spread the mains along the whole height. Every module has breakers of its own, so that one module can be switched off.",
        [bits("rear", (ins.box_rear,), (ins.bus_rails,))], ao=(512, 512))  # fmt: skip
    add(B, "supplies", "Power supplies of the modules", "Two supplies stand behind every module and are cooled by the same liquid.", [bits("supplies", (ins.supplies,), (ins.supply_hoses,))], ao=(1024, 1024))  # fmt: skip
    add(B, "supply_out", "Power supply of a module", "It sits on a cold plate of its own, with a red and a blue hose.", [bits("supply", (ins.supply, 0, ins.slot_z(ins.OUT_SUPPLY), True))],
        [mv(B, 7, (0, -348, 0), (0, 0.45)), mv(B, 7, (-640, 0, 0), (0.45, 1))])  # fmt: skip
    for i, word in ((1, "Upper"), (0, "Lower")):
        s = 0.3 * (1 - i)
        add(B, f"cover_mat_{i}", f"{word} cover of the wire mat", "Dozens of small screws hold it.", [bits("mat_cover", (ins.mat_panel, i))],
            [mv(B, 6, (-(830 + 50 * i), 0, 0), (s, s + 0.35)), mv(B, 6, (0, 880, 0), (s + 0.35, s + 0.7))])  # fmt: skip
    add(B, "plate_centre", "Centre plate", "It covers the joint between the two openings.", [bits("centre", (ins.centre_plate,))], [mv(B, 6, (-780, 0, 0), (0.6, 0.8)), mv(B, 6, (0, 880, 0), (0.8, 1))])  # fmt: skip
    add(B, "wire_mat", "Wire mat", "Ribbon cables join the processors into a three-dimensional torus: every one has six neighbours.", [bits("mat", (ins.wire_mat,))], ao=(512, 512))  # fmt: skip
    add(B, "door_module", "Door over the modules", "It carries the largest steps of the covers.", shape.rear_door(m), [turn(B, 8, (0, lay.REAR_BACK, 0), UP, 90)], ao=(512, 512))  # fmt: skip
    add(
        B,
        "modules",
        "Modules in their slots",
        "Slot 18 in the middle holds the clock module.",
        [*mods, *ends.rails(m), bits("modules", (ins.module_block,))],
        ao=(512, 512),
    )
    add(B, "hoses", "Hoses and manifolds", "Blue brings the cool liquid, red takes the warm one away. The couplings shut by themselves when unplugged.",
        [*hoses, *ends.manifold(m, "red"), *ends.manifold(m, "blue")], ao=(1024, 1024))  # fmt: skip

    at = ins.module_at()
    out = mv(B, 9, (0, 905, 0))

    def piece(name, *fills):
        ob = bits(name, *fills)
        return [geo.move(ob, at)]

    add(B, "module_plate", "Cold plate of the module", "The liquid runs through it and cools the boards on both sides. Two hoses and a handle are at its front.", [*piece("plate", (mod.plate,)), *mine], [out])  # fmt: skip
    add(B, "board_upper", "Upper motherboard", "Four processing elements, each with a gold-capped Alpha processor and two silver chips that join it to its memory and its neighbours.",
        piece("upper", (mod.board, 1)), [out, mv(B, 10, (0, 0, 150), (0.2, 1))])  # fmt: skip
    add(
        B,
        "cards_memory",
        "Memory cards",
        "Every processor has its own memory on small cards.",
        piece("cards", (mod.cards,)),
        [out, mv(B, 10, (0, 0, 290), (0, 1))],
    )
    add(B, "board_lower", "Lower motherboard", "It hangs head down under the cold plate and holds four more processors.", piece("lower", (mod.board, -1)), [out, mv(B, 10, (0, 0, -170))])  # fmt: skip
    return {"parts": parts, "steps": STEPS, "replaces": ["covers", "insides"], "at": (0, 0, 0)}
