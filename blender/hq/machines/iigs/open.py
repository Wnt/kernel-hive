"""The Apple IIGS as separate parts, for openable.py.

Order of the work: service manual, "Take-Apart": cover, power supply, card, main board. Case, ports, slot covers, latches,
inlet and switch are the closed model's own objects; the rest is in iigs_boards and iigs_metal. The board is ROM 01,
607-0173-A, like the machine whose photos the closed model follows. Sources and estimates: sources.md, "Inside".
"""

import math

import geo
import openable as op
import pipeline as pl
from machines.iigs import boards
from machines.iigs import layout as lay
from machines.iigs import metal
from machines.iigs import supply
from machines import place

STEPS = ["Press the two latches at the rear", "Lift the cover off, rear edge first", "Unplug the power and speaker leads", "Lift out the power supply", "Pull out the memory card",
         "Take off the slot clips and covers", "Slide the main board forward and lift it out", "Lift out the speaker and the inner shield", "Open the power supply", "Take the chips out of their sockets"]  # fmt: skip

BOARD = {
    "shield",
    "flange",
    "shell",
    "face",
    "nut",
    "bore",
    "seat",
    "collar",
    "core",
    "hole",
    "key",
    "notch",
    "rw",
    "rs",
    "ri",
    "rh",
    "jack",
    "d_contacts",
}
SUPPLY = {"iec", "iecb", "blade", "swframe", "rocker", "d_sw_bar", "d_sw_ring"}


def open_art(a):
    from machines.iigs import inart as iigs_inart, model as iigs

    return {**iigs.art(a), **iigs_inart.artwork(a)}


def materials(a):
    return {
        "inside": pl.material("inside", "#ffffff", 0.5, tex=f"{a}/iigs_inside.png"),
        "steel": pl.material("sheet", "#d9d7d0", 0.28, 0.88),
        "gilt": pl.material("gilt", "#c8ab74", 0.34, 0.8),
        "case": pl.material("caseinside", "#cfc9bb", 0.56),
        "recess": pl.material("recess", "#77726a", 0.7),
        "void": pl.material("inner_void", "#070708", 0.9),
        "ink": pl.material("ink", "#ffffff", 0.5, tex=f"{a}/iigs_ink.png", blend=True),
    }


def sort(q):
    """Objects of the closed rear panel by the part that carries them."""
    out = {"base": [], "mainboard": [], "psu": [], "latches": [], "slot_covers": []}
    for o in q:
        n = o.name.split(".")[0]
        out[
            "mainboard"
            if n in BOARD or n.startswith("d_dsub")
            else "psu"
            if n in SUPPLY
            else "latches"
            if n == "lever"
            else "slot_covers"
            if n == "cover"
            else "base"
        ].append(o)
    return out


def swing(centre, at, deg, goal):
    """Move that brings `centre` to `goal` when the part is also turned by `deg` about x through `at`."""
    a = math.radians(deg)
    y, z = centre[1] - at[1], centre[2] - at[2]
    now = (centre[0], at[1] + y * math.cos(a) - z * math.sin(a), at[2] + y * math.sin(a) + z * math.cos(a))
    return less(goal, now)


def less(a, *bs):
    return tuple(v - sum(b[i] for b in bs) for i, v in enumerate(a))


def open_kit(a, arts):
    from machines.iigs import model as iigs

    shut = op.closed(iigs.build(a, arts), "system")
    m = materials(a)
    r = sort(shut["panel_rear"])
    for ob in r["mainboard"]:  # floors of the port recesses: always in shadow, which a bake part by part does not know
        if ob.name.startswith("shield") and ob.data.materials[0].name.split(".")[0] == "case":
            ob.data.materials[0] = m["recess"]
    new = {
        "base": metal.mouldings(m), "shield": metal.shield(m), "slot_clips": metal.clips(m), "psu": metal.supply_box(m, arts), "psu_cover": metal.supply_lid(m, arts),
        "psu_board": supply.supply_board(m, arts, 46.4), "plug_power": metal.power_plug(m, arts), "card_memory": boards.memory_card(m, arts), "mainboard": boards.main_board(m, arts),
        "battery": boards.battery(m, arts), "speaker": metal.speaker(m, arts), "plug_speaker": metal.speaker_plug(m, arts), **boards.chips(m, arts),
    }  # fmt: skip
    for obs in new.values():
        place(obs, iigs.AT_BOX)
    o = {n: new.get(n, []) + r.get(n, []) for n in {**new, **r}}
    hollow(shut["system"])
    o["base"] = shut["system"] + o["base"]
    o["panel_lid"] = shut["panel_lid"]
    return {
        "parts": parts(o, iigs.AT_BOX),
        "steps": STEPS,
        "replaces": ["system"],
        "at": (0, 0, 0),
        "cables": cables(iigs.AT_BOX),
    }


def hollow(system):
    """The nose is a shell: the closed model leaves it solid above the floor, where nobody can look."""
    dy = iigs_at()[1]
    base = next(o for o in system if o.name.split(".")[0] == "base")
    under = [(18.5, 8.45), (49.0, 8.45), (49.0, 31.6), (18.5, 28.3)]
    geo.cut(base, [geo.prism("h", [(y + dy, z) for y, z in under], "x", -133.7, 133.7, None)])


def iigs_at():
    from machines.iigs import model as iigs

    return iigs.AT_BOX


def cables(at):
    def p(x, y, z):
        return (x + at[0], y + at[1], z + at[2])

    gx, gy, gz = supply.GROMMET
    x, y = lay.mm(*lay.POWER)
    sx, sy = lay.mm(*lay.J17)
    lead = []  # the wires fan out in three loose groups, each in an arc of its own
    for i, j, out, into in (
        (0, 3, (0.35, 0.9, 0), (0.08, -0.3, 0.9)),
        (3, 5, (0.35, 0.85, 0.2), (0.18, -0.12, 1)),
        (5, 7, (0.35, 0.8, 0.4), (0.28, 0.05, 1)),
    ):
        c = (i + j - 1) / 2 - 3
        a = op.end("psu_board", p(gx + 3, gy + 0.55 * c, gz + 0.8 * c), out, (0, 1.6, 0.9))
        lead.append(
            {
                "wires": lay.LEAD[i:j],
                "r": 1.05,
                "a": a,
                "b": op.end("plug_power", p(x + 0.6, y + 3.96 * c, lay.BZ + 16.6), into, (0, 3.96, 0)),
            }
        )
    a = op.end("speaker", p(*metal.SPOT), (1, -0.04, 0.14), (4, 6, 0))
    return [
        *lead,
        {
            "wires": ["#1c1c1e", "#1c1c1e"],
            "r": 0.75,
            "a": a,
            "b": op.end("plug_speaker", p(sx - 0.4, sy, lay.BZ + 11.9), (-1, -0.1, 0.02), (0, 2.0, 0.6)),
        },
    ]


def parts(o, at):
    mv, hinge, P = op.move, op.hinge, op.Part
    y0 = at[1]
    X, UP = (1, 0, 0), (0, 0, 1)
    # cover: turned about its front edge, rear first, then stood up behind the machine with the inside to the viewer
    front = (0, y0 + 41.0, 34.5)
    lid = swing((0, y0 + 190, 80), front, -72, (0, y0 + 465, 335))
    up = (0, 20, 170)
    cover = [
        hinge(2, front, X, 9, (0, 0.3)),
        mv(2, up, (0.22, 0.65)),
        mv(2, less(lid, up), (0.5, 1)),
        hinge(2, front, X, -81, (0.45, 1)),
    ]
    # main board, once the clips are off: forward until the ports are out of the panel, up off the hooks, forward again out of
    # the shield, rear up while the front edge dips into the hollow nose, then out along its own plane and to the right
    edge = (0, y0 + 56, 17)
    goal = swing((23, y0 + 180, 17), edge, 38, (300, y0 + 160, 130))
    ahead, loose, clear = (0, -2.75, 0), (0, 0, 2.2), (-1.5, -1.3, 0)
    ease, back, high = (0, 2.2, 0), (0, 30, 10.9), (0, 0, 130)
    board = [mv(7, ahead, (0, 0.1)), mv(7, loose, (0.1, 0.17)), mv(7, clear, (0.17, 0.24)), hinge(7, edge, X, 20, (0.24, 0.44)), mv(7, ease, (0.24, 0.44)), mv(7, back, (0.44, 0.54)),
             mv(7, high, (0.52, 0.76)), mv(7, less(goal, ahead, loose, clear, ease, back, high), (0.72, 1)), hinge(7, edge, X, 18, (0.72, 1))]  # fmt: skip
    supply = [mv(4, (0, -7.4, 0), (0, 0.18)), mv(4, (0, 0, 130), (0.18, 0.6)), mv(4, (-215, -20, -166), (0.5, 1))]
    # the card ends in front of the board, its chips to the viewer
    here, there = (121, y0 + 185, 65), (300, -235, 60)
    d = less(there, here)
    card = [
        mv(5, (0, 0, 95), (0, 0.35)),
        mv(5, (d[0], d[1], 0), (0.3, 0.75)),
        mv(5, (0, 0, d[2] - 95), (0.72, 1)),
        hinge(5, here, UP, 90, (0.4, 1)),
    ]
    row = (46, y0 + 340, 0)
    covers = [
        mv(6, (0, 50, 0), (0, 0.2)),
        mv(6, (0, 0, 88), (0.18, 0.4)),
        mv(6, (0, -330 - (y0 + 340) - 50, 0), (0.5, 0.92)),
        mv(6, (0, 0, -116), (0.88, 1)),
        hinge(6, row, UP, 180, (0.62, 0.92)),
    ]
    clips = [
        mv(6, (0, -14, 0), (0.05, 0.15)),
        mv(6, (0, 0, 120), (0.15, 0.32)),
        mv(6, (0, -400 - (y0 + 328) + 14, 0), (0.25, 0.58)),
        mv(6, (0, 0, -152), (0.52, 0.7)),
    ]
    # speaker lead: up off its pins, forward past the card's front end, and down beside it; once supply and card are out it
    # goes over to the speaker, turned about
    spot = (lay.mm(*lay.J17)[0] + 0.6, y0 + lay.mm(*lay.J17)[1], 0)
    lead = [mv(3, (0, 0, 7), (0, 0.25)), mv(3, (0, -8.4, 0), (0.22, 0.4)), mv(3, (-30, 0, 0), (0.38, 0.9)), mv(3, (0, 0, -0.6), (0.85, 1)),
            mv(6, (0, 0, 34), (0, 0.2)), mv(6, (-219, 5, 0), (0.18, 0.75)), hinge(6, spot, UP, 180, (0.35, 0.75)), mv(6, (0, -7, -48.6), (0.75, 1))]  # fmt: skip
    # inner shield: its rear comes up first and leans forward past the latches, the front goes straight up behind the nose, and
    # above it the whole sheet moves forward
    sill = (0, y0 + 57, 9)
    tin = [
        mv(8, (-0.4, 0.4, 0), (0.16, 0.34)),
        hinge(8, sill, X, 8, (0.16, 0.34)),
        mv(8, (0, 0, 37), (0.32, 0.5)),
        mv(8, (0.4, -4.55, 0), (0.47, 0.55)),
        mv(8, (0, 0, 113), (0.56, 1)),
        hinge(8, sill, X, -8, (0.7, 0.95)),
    ]
    # board of the supply: its rear edge lies under the mains inlet, so the front comes up first and it is drawn out at a slant
    under = (0, y0 + 331.5, 45)
    inner = [
        mv(9, (0, -2.6, 0), (0.12, 0.22)),
        hinge(9, under, X, -11.5, (0.22, 0.44)),
        mv(9, (0, -9.4, 2.4), (0.42, 0.55)),
        mv(9, (0, 0, 122.6), (0.53, 0.95)),
        hinge(9, under, X, 11.5, (0.65, 0.9)),
        mv(9, (0, 32, 0), (0.75, 1)),
    ]
    return [
        P("base", "Case base", o["base"], ao=(1024, 1024), note="Nose, side walls and rear wall are one moulding."),
        P("panel_lid", "Top cover", o["panel_lid"], cover, ao=(1024, 1024), note="A steel sheet inside it keeps radio noise in."),
        P("latches", "Rear latches", o["latches"], [hinge(1, (0, y0 + 338, 79), X, 5, (0, 0.7)), hinge(2, (0, y0 + 338, 79), X, -5, (0.8, 1))], note="Press both, and the rear edge of the cover comes free. No tools are needed."),
        P("psu", "Power supply", o["psu"], supply, ao=(1024, 512), mates=("psu_cover",), note="Made by Astec. It has no fan: air goes through the round holes."),
        P("psu_cover", "Power supply cover", o["psu_cover"], [mv(9, (0, 0, 110), (0, 0.5)), mv(9, (0, 90, 130), (0.4, 1))], "psu", ao=(512, 512), note="The upper half of the steel box round the power supply."),
        P("psu_board", "Power supply board", o["psu_board"], inner, "psu", ao=(512, 512), note="Turns the mains into +5, +12, -5 and -12 volts."),
        P("plug_power", "Power lead", o["plug_power"], [mv(3, (0, 0, 40), (0, 0.45)), mv(4, (-4, -100, -20), (0.2, 1))], "psu", note="Seven coloured wires from the power supply to the main board."),
        P("card_memory", "Memory expansion card", o["card_memory"], card, ao=(1024, 512), note="32 chips of 256 kilobits: one more megabyte."),
        P("mainboard", "Main board", o["mainboard"], board, ao=(2048, 2048), mates=("ic_cpu", "ic_rom", "ic_doc", "ic_vgc", "ic_mega2", "ic_fpi", "ram", "ram_sound", "battery"), note="Seven slots, as in the Apple IIe. This one is the ROM 01 board."),
        P("ic_cpu", "65C816 processor", o["ic_cpu"], [mv(10, (0, 0, 45))], "mainboard", note="A 16-bit chip that still runs the programs of the 6502."),
        P("ic_rom", "ROM", o["ic_rom"], [mv(10, (0, 0, 45))], "mainboard", note="128 KB: BASIC, the monitor and the toolbox."),
        P("ic_doc", "Ensoniq 5503 sound chip", o["ic_doc"], [mv(10, (0, 0, 45))], "mainboard", note="32 oscillators; the same chip plays in the Ensoniq Mirage sampler."),
        P("ic_vgc", "Video graphics controller", o["ic_vgc"], [mv(10, (0, 0, 45))], "mainboard", note="Adds the Super Hi-Res picture, with colours from a choice of 4096."),
        P("ic_mega2", "Mega II", o["ic_mega2"], parent="mainboard", note="Most of an Apple IIe in one chip."),
        P("ic_fpi", "Fast processor interface", o["ic_fpi"], parent="mainboard", note="Lets the processor run at 2.8 MHz beside the slow old half."),
        P("ram", "Main memory", o["ram"], parent="mainboard", note="256 KB in eight chips, half of it fast."),
        P("ram_sound", "Sound memory", o["ram_sound"], parent="mainboard", note="64 KB for the sound chip alone."),
        P("battery", "Clock battery", o["battery"], [mv(10, (0, 0, 40))], "mainboard", note="Keeps the clock and the Control Panel settings."),
        P("slot_covers", "Slot covers", o["slot_covers"], covers, note="Seven plastic covers. One comes out when a card needs a socket at the rear."),
        P("slot_clips", "Slot cover clips", o["slot_clips"], clips, note="A bent spring over the middle of each slot cover holds it in place."),
        P("speaker", "Speaker", o["speaker"], [mv(8, (0, 0, 3.4), (0, 0.06)), mv(8, (8.4, 5, 0), (0.05, 0.16)), mv(8, (0, 0, 60), (0.16, 0.4)), mv(8, (-28, -300, 0), (0.36, 0.8)), mv(8, (0, 0, -70), (0.75, 1))], note="57 mm across, at the front left. It plays the synthesizer in mono; stereo needs an extra card."),
        P("plug_speaker", "Speaker lead", o["plug_speaker"], lead, "speaker", note="Two wires that bring the sound from the main board."),
        P("shield", "Inner shield", o["shield"], tin, ao=(1024, 1024), note="Tinned steel under and behind the board."),
    ]  # fmt: skip
