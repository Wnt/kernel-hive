"""Philips NMS 8250, opened: which parts it comes apart into and how they move.

The case, the front, the slots and the rear panel are the ones of the closed model (nms8250_case, nms8250_rear), built
again with the faces that the closed model leaves out. The boards are in nms8250_boards, the metal between them in
nms8250_frame, every place in nms8250_layout. The order is that of the service manual 4822 727 15809: cover, front with
the drives, rear panel, analog unit, power supply, main board.
"""

import openable as op
import pipeline as pl
from commodore import swatch
from machines.nms8250 import art as prints
from machines.nms8250 import boards
from machines.nms8250 import case
from machines.nms8250 import frame
from machines.nms8250 import layout as lay
from machines.nms8250 import rear
from machines.nms8250 import wires

STEPS = ["Undo the seven screws of the cover", "Slide the cover back and lift it off", "Take out the bar over the drives", "Pull the front off with the drive",
         "Take the drive and its bracket out", "Unplug the mains cord and take the rear panel off", "Unplug the wiring and lift the analog board", "Take out the slots and the power supply", "Lift the main board",
         "Pull the chips"]  # fmt: skip


def open_art(a):
    from machines.nms8250 import inart as nms8250_inart

    return nms8250_inart.artwork(a)


def materials(a):
    from machines.nms8250 import model as nms8250

    return {
        **nms8250.materials(a),
        "boards": pl.material("boards", "#ffffff", 0.4, tex=f"{a}/nms8250_boards.png"),
        "bits": pl.material("bits", "#ffffff", 0.46, tex=f"{a}/nms8250_inside.png"),
        "zinc": pl.material("zinc", "#a9aaa8", 0.42, 0.8),
        "tin": pl.material("tin", "#cbc9c2", 0.28, 0.9),
        "sink": pl.material("sink", "#17171a", 0.5, 0.3),
    }


def middle(o):
    v = [c.co for c in o.data.vertices]
    return [(min(q[i] for q in v) + max(q[i] for q in v)) / 2 for i in range(3)]


def sort(obs, rule):
    """{part: [objects]} by rule(name, x, y, z); None throws an object away."""
    import bpy

    out = {}
    for o in obs:
        n = rule(o.name.split(".")[0], *middle(o))
        if n is None:
            bpy.data.objects.remove(o)
        else:
            out.setdefault(n, []).append(o)
    return out


def of_rear(name, x, y, z):
    if name.startswith("fill"):
        return None
    if name in ("rearpanel", "gland", "tag", "shelf") or name.startswith("d_"):
        return "panel"
    return ("modulator" if x > 140 else "analog") if z > 38 else "main"


def of_front(name, x, y, z):
    if name.startswith("fill"):
        return None
    if name == "blank":
        return "bracket"
    return "drive" if name in ("drivefront", "shutter", "eject", "lampdrive") else "front"


def of_tray(name, x, y, z):
    if name in ("slotbox", "guide", "flap1", "flap2", "line1", "line2", "d_slot1", "d_slot2"):
        return "slots"
    if name == "barscrew":
        return None  # they sit in other holes here, see frame.bar_extra
    return "bar" if name == "bar" else "tray"


def of_cover(name, x, y, z):
    return {"screw": "rear", "cross": "rear", "foldscrew": "base"}.get(name, "cover")


def parts_of(m, arts):
    """Objects of every part, in the frame of the case."""
    from machines.nms8250 import model as nms8250

    p, uv, rects = arts["p"], arts["in_uv"], arts["in"]
    c = sort(case.cover(m, p), of_cover)
    f = sort(case.front(m, p), of_front)
    t = sort(case.tray(m, p), of_tray)
    r = sort(rear.panel(m, p), of_rear)
    holes = [lay.PAGE[q](x, y) for q, x, y in lay.HOLES]
    out = {
        "tray": [*t["tray"], *frame.posts(m, uv)],
        "panel_cover": c["cover"],
        "screws_rear": c["rear"],
        "screws_base": c["base"],
        "bar": [*t["bar"], *frame.bar_extra(m, uv)],
        "panel_front": [*f["front"], *frame.front_extra(m, uv, rects)],
        "drive_bracket": [*f["bracket"], *frame.bracket(m, uv, rects)],
        "drive_a": [*f["drive"], *frame.drive_body(m, uv, rects), *wires.drive_leads(m, uv)],
        "panel_rear": r["panel"],
        "cable_mains": frame.cord(m, uv, nms8250.AT_PC),
        "board_analog": [*r["analog"], *boards.analog_board(m, uv, rects), *wires.screen_leads(m, uv)],
        "rf_modulator": [*r["modulator"], *boards.modulator(m, uv, rects)],
        "wiring": wires.loom(m, uv),
        "partition": frame.partition(m, uv),
        "cartridge_slots": [*t["slots"], *frame.cartridge(m, uv, rects), *wires.cartridge_ribbon(m, uv)],
        "power_supply": [*boards.supply_board(m, uv, rects), *wires.switch_leads(m, uv)],
        "transformer": [*frame.transformer(m, uv, rects), *wires.transformer_plugs(m, uv)],
        "mainboard": [
            *r["main"],
            *boards.main_board(m, uv, rects),
            *frame.board_screws(m, uv, holes, lay.ZB),
            *wires.drive_power(m, uv),
        ],
        **boards.chips(m, uv, rects),
    }
    out["ic_clock"] += boards.battery(m, uv, rects)
    sw = p["swatch"]
    for obs in out.values():
        swatch(obs, {n: sw[n] for n in prints.GLOSS}, m["gloss"])
        swatch(obs, {n: sw[n] for n in prints.SWATCH}, m["prints"])
    return out


def cables():
    """Loose wires between the parts, drawn by the player."""
    (pax, pay), (pbx, pby) = (lay.E(*lay.P_PLUGS[i][1:3]) for i in (0, 1))
    z, up, e = lay.ZP + 15, (0, 0, 1), op.end
    return [
        {"wires": ["#d9c03a", "#d9c03a", "#dcd8cc", "#2f5fa8", "#2f5fa8"], "r": 0.9, "a": e("transformer", (-122, 253, 41), (-0.3, -1, 0), (2.4, 0, 0)), "b": e("transformer", (pbx, pby, z), up, (0, 5, 0))},
        {"wires": ["#2a5fa0", "#5a3a28"], "r": 1.1, "a": e("transformer", (-104, 194, 47), (-0.6, -1, 0), (4, 0, 0)), "b": e("transformer", (pax, pay, z), up, (7, 0, 0))},
    ]  # fmt: skip


def open_kit(a, arts):
    from machines.nms8250 import model as nms8250

    o = parts_of(materials(a), arts)
    mv, P = op.move, op.Part
    off = [
        mv(4, (0, 0, 9), (0, 0.12)),
        mv(4, (0, -360, 0), (0.12, 0.9)),
        mv(4, (0, 0, 8), (0.3, 0.4)),
        mv(4, (0, 0, -17), (0.88, 1)),
    ]
    parts = [
        P("tray", "Chassis", o["tray"], ao=(1024, 1024), note="Plated steel. The front, the cover and all boards are screwed to it."),
        P("panel_cover", "Cover", o["panel_cover"], [mv(2, (0, 338, 0), (0, 0.55)), mv(2, (0, -3, 390), (0.55, 1)), mv(7, (0, 0, 100), (0.2, 0.8))], ao=(768, 768),
          note="One bent sheet. Tongues under the case make it slide back before it lifts."),
        P("screws_rear", "Rear screws", o["screws_rear"], [mv(1, (0, 34, 0), (0, 0.35))], "panel_cover", note="Five screws along the rear edge of the cover."),
        P("screws_base", "Base screws", o["screws_base"], [mv(1, (0, 0, -34), (0.3, 0.55)), mv(1, (0, -598, 0), (0.55, 0.8)), mv(1, (0, 0, 34), (0.8, 1))], note="Two screws from below, one in each tongue of the cover."),
        P("bar", "Bar over the drives", o["bar"], [mv(3, (0, 0, 70), (0, 0.3)), mv(3, (0, -434, 0), (0.25, 0.8)), mv(3, (0, 0, -42), (0.75, 1))], note="A steel channel that stiffens the case. It is screwed to the chassis at both ends and to the drive bracket."),
        P("panel_front", "Front", o["panel_front"], off, ao=(1024, 512), note="The power switch, the lamp and the reset button sit behind it."),
        P("drive_bracket", "Drive bracket", o["drive_bracket"], [*off, mv(5, (0, 75, 0), (0, 0.4))], ao=(512, 512), note="Has room for a second drive on the left."),
        P("drive_a", "3.5-inch disk drive", o["drive_a"], [*off, mv(5, (0, 75, 0), (0, 0.4)), mv(5, (0, 0, 55), (0.4, 0.6)), mv(5, (165, 0, 0), (0.58, 0.88)), mv(5, (0, 0, -66), (0.86, 1))], ao=(512, 512), note="Double-sided, 720 KB a disk."),
        P("panel_rear", "Rear panel", o["panel_rear"], [mv(6, (0, 105, 0))], ao=(512, 256), note="Carries the openings for the sockets. Its lower edge is folded under the chassis."),
        P("cable_mains", "Mains cord", o["cable_mains"], [mv(6, (0, 105, 0))], note="Brings mains power to the transformer."),
        P("wiring", "Wiring loom", o["wiring"], [mv(7, (0, 0, 8.5), (0, 0.1)), mv(7, (0, -205, 0), (0.1, 0.35)), mv(7, (0, 0, 80), (0.35, 0.55)), mv(7, (-165, -35, 0), (0.55, 0.8)), mv(7, (0, 0, -90), (0.8, 1))],
          note="Carries the power from the supply board to the others, and the signals between the main and the analog board."),
        P("board_analog", "Analog board", o["board_analog"], [mv(7, (0, 100, 320), (0.3, 1))], ao=(1024, 512), note="Makes the pictures for the SCART, video and aerial sockets, and mixes the sound."),
        P("rf_modulator", "RF modulator", o["rf_modulator"], [mv(7, (0, 0, 42), (0.6, 1))], "board_analog", note="Turns picture and sound into a TV aerial signal."),
        P("partition", "Partition and shelf", o["partition"], [mv(8, (0, 60, 215), (0.62, 1))], ao=(512, 512), note="Keeps the mains side apart and carries the analog board."),
        P("cartridge_slots", "Cartridge slots", o["cartridge_slots"], [mv(8, (-1.4, 0, 0), (0, 0.05)), mv(8, (0, 0, 9), (0.05, 0.12)), mv(8, (-7.6, 0, 0), (0.12, 0.2)), mv(8, (0, 0, 80), (0.2, 0.55)), mv(8, (135, 0, 0), (0.55, 1))], ao=(512, 512),
          note="Two slots on the right side of the case."),
        P("power_supply", "Power supply board", o["power_supply"], [mv(8, (0, 0, 80), (0.12, 0.36)), mv(8, (0, -40, 0), (0.34, 0.45)), mv(8, (-200, 0, 0), (0.42, 0.62))], ao=(512, 512), note="Turns the low voltage of the transformer into the steady voltages of the boards."),
        P("transformer", "Mains transformer", o["transformer"], [mv(8, (0, 0, 100), (0, 0.23)), mv(8, (-200, 20, 0), (0.22, 0.44))], ao=(512, 512), note="Brings the mains down to a low voltage."),
        P("mainboard", "Main board", o["mainboard"], [mv(9, (0, 0, 95))], ao=(1024, 768), note="Made by Sanyo in Japan."),
    ]  # fmt: skip
    for n, name, dz, note in (
        ("ic_cpu", "Z80A processor", 74, "Runs at 3.58 MHz, as in every MSX."),
        (
            "ic_msx",
            "S-3527 MSX engine",
            70,
            "Slots, keyboard, joysticks and the three-voice sound generator in one chip.",
        ),
        (
            "ic_vdp",
            "V9938 video chip",
            80,
            "Draws the MSX2 picture. An aluminium channel on its back carries the heat away.",
        ),
        ("ic_fdc", "WD2793 disk controller", 70, "Turns the signal of the disk drive into bytes and back. It is a Western Digital chip."),
        (
            "ic_clock",
            "Clock chip and battery",
            68,
            "The RP5C01 keeps the time and the settings while the power is off.",
        ),
        ("rom", "ROM chips", 64, "MSX BASIC 2.0 and the disk system."),
        ("ram", "128 KB RAM", 56, "Four chips of 256 kilobits."),
        ("vram", "128 KB video RAM", 70, "As much again for the picture alone."),
    ):
        parts.append(P(n, name, o[n], [mv(10, (0, 0, dz))], "mainboard", note=note))
    lift = [mv(1, (0, 0, 46), (0, 0.3)), mv(1, (0, 0, -46), (0.8, 1))]
    return {
        "parts": parts,
        "steps": STEPS,
        "replaces": ["computer", "cables"],
        "cables": cables(),
        "at": nms8250.AT_PC,
        "motions": lift,
    }
