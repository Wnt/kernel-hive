"""The Spectravideo SVI-738 opened, in the order of its service manual (chapter 5): six screws underneath, the upper case turned over
toward the typist with the keyboard on its inside, then drive, cartridge frame, power supply, main board, handle. Case, keys and
connector faces are the closed machine's own objects (`openable.closed`). Electronics: svi738_board.py; mechanical parts:
svi738_inside.py; places: svi738_layout.py; pictures: svi738_inart.py; sources: svi738.sources.md, "Inside"."""

import math

import geo
import openable as op
import pipeline as pl
from commodore import swatch
from machines import svi738_board as pcb
from machines import svi738_case as case
from machines import svi738_inart as pictures
from machines import svi738_inside as inner
from machines import svi738_layout as lay

try:
    import bpy
except ImportError:
    bpy = None

HANDLE = ("arm", "rack", "bar", "barseam", "d_barxpress", "rubber", "groove")
DRIVE = ("drivefront", "slotroof", "flap", "below", "corner", "eject")
SIDE = ("joy", "pin", "din", "dinface")
POWER = ("dc", "dcpin", "switchbed", "slider", "dot", "dotarm")
REAR = (
    "flange",
    "dshell",
    "dface",
    "jack",
    "cenplate",
    "cenear",
    "censhell",
    "cenface",
    "censcrew",
    "clip",
    "rcaplate",
    "rca",
    "sleeve",
    "contact",
    "slidebed",
    "slideknob",
)


def open_art(a):
    return pictures.artwork(a)


def middle(o):
    vs = o.data.vertices
    return [(min(v.co[i] for v in vs) + max(v.co[i] for v in vs)) / 2 for i in range(3)]


def take(obs, names, test=None):
    """Remove the objects with these names, at places that pass the test, from the list and return them."""
    out = [o for o in obs if o.name.split(".")[0] in names and (not test or test(*middle(o)))]
    obs[:] = [o for o in obs if o not in out]
    return out


def materials(a):
    keep = {n: bpy.data.materials[n] for n in ("case", "void", "plate", "black")}
    sheet = {n: pl.material(n, "#ffffff", r, q, tex=f"{a}/{f}.png") for n, r, q, f in (
        ("board", 0.4, 0, "svi738_board"), ("solder", 0.36, 0, "svi738_solder"), ("supply", 0.5, 0, "svi738_supply"), ("bits", 0.46, 0, "svi738_inside"),
        ("tinbits", 0.36, 0.7, "svi738_inside"), ("kbback", 0.42, 0, "svi738_kbback"))}  # fmt: skip
    wires = {
        n: pl.material(n, "#{:02x}{:02x}{:02x}".format(*pictures.COLOURS[n]), 0.5)
        for n in ("wyellow", "wbrown", "wblue", "wred", "worange")
    }
    return keep | sheet | wires


def recolour(obs, uv, mat):
    """Wires in one colour each move to the shared atlas."""
    swatch(obs, uv, mat)
    return obs


def open_kit(a, arts):
    from machines import svi738 as machine

    pose = machine.POSE
    c = op.closed(machine.build(a, arts), "system", "keys")
    m = materials(a)
    im = next(i for i in bpy.data.images if "svi738_under" in i.filepath)
    im.scale(
        im.size[0] * 5 // 8, im.size[1] * 5 // 8
    )  # the prints underneath: rarely seen from near in the open machine
    uv, rects = {k: tuple(v) for k, v in arts["in_uv"].items()}, arts["in"]
    for obs in c.values():  # back into the machine's own frame, where everything inside is measured
        for o in obs:
            geo.move(o, tuple(-v for v in pose.off))
            geo.move(o, rot=(-pose.deg, 0, 0))
    base, top, keys = c["system"], c["panel_top"], c["panel_keys"]

    heads = take(base, ("screw",), lambda x, y, z: z > 0 and (y < 20 or y > 280))
    handle = take(base, HANDLE) + take(base, ("screw", "cross"), lambda x, y, z: z < -20)
    clips, front, side, power = take(base, ("bail",)), take(base, DRIVE), take(base, SIDE), take(base, POWER)
    television = take(base, REAR, lambda x, y, z: abs(x + 65.3) < 5)
    rear = take(base, REAR) + take(base, ("cross",))
    inner.pocket(m, base)
    posts, low = inner.upper_posts(m), inner.lower_posts(m)
    top, base = [*top, *posts], [*base, *low]

    ic = pcb.chips(m, uv, rects)
    logic = ic.pop("")
    supply = pcb.supply(m, uv, rects)
    shell = supply[2:]
    leads = recolour(pcb.supply_leads(m), uv, m["bits"])
    cable = recolour(inner.drive_cable(m, uv, rects), uv, m["bits"])
    frame, clamps = inner.cartridge_frame(m, uv), inner.handle_clamps(m, uv)
    swatch([*posts, *low, *shell, *frame, *clamps], arts["swatch"], m["plate"])
    obs = {
        "base": base, "screws_case": [*heads, inner.shanks(m, uv)], "panel_top": top, "keyboard": [*keys, *inner.keyboard_back(m, uv)], "screws_keyboard": [inner.keyboard_screws(m, uv)],
        "drive": [*front, inner.drive_body(m, uv)], "cable_drive": cable, "cartridge_frame": frame, "power_supply": [*supply, *leads, *power],
        "screws_supply": [pcb.board_screws(m, uv, lay.PSU_SCREWS, "supplyscrews")],
        "mainboard": [pcb.main_board(m, uv), pcb.small_parts(m, uv, rects), *logic, *side], "screws_board": [pcb.board_screws(m, uv, [*lay.BOARD_SCREWS, *lay.DRIVE_SCREWS], "boardscrews")],
        "printer_clips": clips, "rf_modulator": [pcb.modulator(m, uv, rects), *television], "connectors": [*rear, pcb.rear_bodies(m, uv), *pcb.audio_bracket(m, uv)],
        "slot": [pcb.cartridge_socket(m, uv)], "handle": handle, "handle_clamps": clamps, **ic,
    }  # fmt: skip
    for g in obs.values():
        pose.parts(g)
    return {
        "parts": parts(obs, pose), "steps": lay.STEPS, "replaces": ["system", "keys"], "at": (0, 0, 0),
        "motions": [op.move(1, (0, 0, 70), (0, 0.35))], "cables": film(pose),
    }  # fmt: skip


def film(pose):
    """Thin film with 22 printed conductors between keyboard and main board."""
    x, y, n = lay.J16
    out = []
    for s in (-1, 1):  # two strips side by side
        q = x + s * (n / 4 * 2.54 + 0.6)
        k = pose((q, 24.0, case.deck(24.0) + inner.KB_LOW - 1.0)), pose((q, y, lay.ZB + 1.6))
        out.append({"wires": ["#a9aeaa", "#cfd3cf"] * (n // 4) + ["#a9aeaa"], "r": 0.12, "flat": True, "reach": [12, 12],
                    "a": op.end("keyboard", k[0], pose.turn((0, 0.5, -1)), (2.4, 0, 0)), "b": op.end("mainboard", k[1], pose.turn((0, 0.1, 1)), (2.4, 0, 0))})  # fmt: skip
    return out


def parts(obs, pose):
    P, T, M = op.Part, pose.turn, "mainboard"
    axis, pivot, heel = (1, 0, 0), pose((0, -2.0, 34.0)), pose((0, 276.0, 14.0))
    over = 180.0 - pose.deg  # the upper case ends level, upside down

    def go(step, by, span=(0, 1)):
        return op.move(step, by, span)

    def along(step, by, span=(0, 1)):
        """Move along the leaning machine's own axes."""
        return op.move(step, T(by), span)

    def up(z, a=0.0, b=1.0):
        return [along(9, (0, 0, z), (a, b))]

    turn = [along(2, (0, 0, 34), (0, 0.32)), op.hinge(2, pivot, axis, over, (0.26, 1)), go(2, (0, -14, -26), (0.7, 1))]
    s5, c5 = math.sin(math.radians(case.ANG)), math.cos(math.radians(case.ANG))
    lift = T((0, 0, 34))
    done = [lift[0], lift[1] - 14 - 15 * s5 - 84, lift[2] - 26 + 15 * c5 + 56]
    goal = (398, -212, 70)  # keys up again, in front of the main board
    keyboard = [*turn, go(3, (0, -15 * s5, 15 * c5), (0.3, 0.5)), go(3, (0, 0, 56), (0.45, 0.65)), go(3, (0, -84, 0), (0.6, 1)), go(7, (goal[0], 0, 0), (0, 0.4)), op.hinge(7, pivot, axis, -over, (0.35, 0.8)),
                go(7, (0, goal[1] - done[1], goal[2] - done[2]), (0.35, 0.8))]  # fmt: skip
    board = [op.hinge(7, heel, axis, -2.6, (0.06, 0.24)), along(7, (0, -15, 0), (0.12, 0.34)), along(7, (0, 0, 74), (0.34, 0.56)), op.hinge(7, heel, axis, 2.6, (0.6, 0.8)), go(7, (398, 0, 0), (0.55, 1)), go(7, (0, 20, 0), (0.6, 1))]  # fmt: skip
    return [
        P("base", "Base", obs["base"], ao=(1024, 1024), note="The slots in the floor and in the side wall let air in under the electronics."),
        P("screws_case", "Case screws", obs["screws_case"], [along(1, (0, 0, -44), (0.4, 1))], note="Six self-tapping screws hold the two halves together."),
        P("panel_top", "Upper case", obs["panel_top"], [*turn, go(3, (-402, 0, 0), (0.55, 0.85)), go(3, (0, 318, 0), (0.82, 1))], ao=(2048, 1024), note="The service manual has you turn it over towards you, because the keyboard hangs in it on a short lead."),
        P("keyboard", "Keyboard", obs["keyboard"], keyboard, ao=(2048, 1024), planar=("key",), note="The keys sit on one red-brown circuit board; a thin film with 22 conductors joins it to the main board."),
        P("screws_keyboard", "Keyboard screws", obs["screws_keyboard"], [along(3, (0, 0, -22), (0, 0.3))], "keyboard", note="They hold the keyboard to the upper case."),
        P("drive", "3.5 inch disk drive", obs["drive"], [along(4, (0, 0, 84), (0.24, 0.55)), go(4, (4, 250, 30), (0.5, 1))], ao=(1024, 512), note="360 KB on one side of a disk. It stands on two brackets above the main board."),
        P("cable_drive", "Drive cable", obs["cable_drive"], [go(4, (-22, 0, 0), (0.6, 1))], "drive", note="A ribbon with 34 wires for the signals and a second lead for the power."),
        P("cartridge_frame", "Cartridge slot frame", obs["cartridge_frame"], [along(5, (0, 0, 76), (0, 0.5)), go(5, (-58, 240, 46), (0.45, 1))], ao=(512, 512), note="Leads a cartridge straight down to its socket on the main board."),
        P("power_supply", "Power supply", obs["power_supply"], [along(6, (0, -9, 0), (0.24, 0.36)), along(6, (0, 0, 92), (0.36, 0.66)), go(6, (-74, 240, 22), (0.6, 1))], ao=(512, 512), note="Makes +5, +12 and -12 volts from the 16 volts of the mains adaptor."),
        P("screws_supply", "Power supply screws", obs["screws_supply"], [along(6, (0, 0, 24), (0, 0.24))], "power_supply", note="They hold the power supply to the case."),
        P(M, "Main board", obs[M], board, ao=(1024, 1024), note="A whole MSX computer, a disk controller and a serial port on one board."),
        P("screws_board", "Board and drive screws", obs["screws_board"], [along(4, (0, 0, 24), (0, 0.24))], M, note="Four of the seven also hold the brackets of the disk drive; red lacquer keeps them from working loose."),
        P("printer_clips", "Printer socket clips", obs["printer_clips"], [along(7, (0, 34, 0), (0, 0.14)), go(7, (0, 40, 0), (0.14, 0.3)), go(7, (0, 0, 84), (0.3, 0.5)), go(7, (398, -20, 0), (0.55, 1))], note="Two wire bails that hold the printer plug in its socket."),
        P("handle_clamps", "Handle clamps", obs["handle_clamps"], [along(8, (0, 0, 46), (0, 0.4))], ao=(256, 256), note="Each guides one arm of the handle."),
        P("handle", "Carrying handle", obs["handle"], [along(8, (0, 0, -66), (0.2, 0.45)), go(8, (0, 0, -40), (0.36, 0.52)), go(8, (0, -340, 0), (0.5, 0.86)), go(8, (0, 0, 70), (0.84, 1))], ao=(1024, 256), note="Pulled out and folded down it is the rear stand, so that the keys slope towards you."),
        P("ic_vdp", "V9938 video chip", obs["ic_vdp"], up(36, 0, 0.8), M, note="The video chip of the MSX2, in a machine sold as MSX1: it can also show 80 columns of text. The metal plate cools it."),
        P("ic_cpu", "Z80A processor", obs["ic_cpu"], up(34, 0.05, 0.85), M, note="Made by Zilog itself; it runs at 3.58 MHz."),
        P("ic_psg", "AY-3-8910A sound chip", obs["ic_psg"], up(30, 0.1, 0.9), M, note="Three voices and noise. It also reads the two joysticks."),
        P("ic_fdc", "MB8877A disk controller", obs["ic_fdc"], up(34, 0.1, 0.9), M, note="Fujitsu's version of the Western Digital 1793."),
        P("ic_custom", "Spectravideo's own chips", obs["ic_custom"], up(34, 0.15, 0.95), M, note="Two gate arrays: they select the memory slots, refresh the RAM and read the keyboard."),
        P("ic_serial", "Serial port chips", obs["ic_serial"], up(30, 0.15, 0.95), M, note="An 8251 and its timer drive the RS-232 port, a rare thing to find built into an MSX."),
        P("ic_rom", "ROMs", obs["ic_rom"], up(32, 0.1, 0.9), M, note="From the left: the RS-232 software, the disk system and MSX BASIC."),
        P("ram", "RAM", obs["ram"], up(24, 0.2, 1), M, note="Eight chips make the 64 KB main memory; the two behind the video chip hold its 16 KB."),
        P("slot", "Cartridge socket", obs["slot"], up(30, 0, 0.8), M, note="50 contacts, the same in every MSX computer."),
        P("rf_modulator", "TV modulator", obs["rf_modulator"], [along(9, (0, 14, 0), (0, 0.3)), along(9, (0, 0, 44), (0.2, 0.9))], M, note="Made by Astec. It turns picture and sound into an aerial signal for a television."),
        P("connectors", "Rear sockets", obs["connectors"], [along(9, (0, 30, 0), (0, 0.6)), along(9, (0, 0, 12), (0.4, 1))], M, note="From the left as you see them here: sound and video, channel switch, printer, second disk drive, RS-232."),
    ]  # fmt: skip
