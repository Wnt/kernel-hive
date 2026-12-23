"""The MPF-II opened: the upper case comes straight off the keyboard, which stands on brass spacers on the main board; the board carries
all sockets and, on the European machine, the PAL colour card. Case, keys and socket faces are the closed machine's own objects
(`openable.closed`). Boards: mpf2_board.py; places: mpf2_layout.py; pictures: mpf2_inart.py; sources: mpf2.sources.md, "Inside".
ESTIMATE: inside of both halves of the case, length of the screws, how the speaker is held."""

import geo
import openable as op
import pipeline as pl
from bits import Kit
from commodore import swatch
from machines import mpf2_board as pcb
from machines import mpf2_case as case
from machines import mpf2_inart as pictures
from machines import mpf2_layout as lay
from machines import place

try:
    import bpy
except ImportError:
    bpy = None


def open_art(a):
    return pictures.artwork(a)


def stem(o):
    return o.name.split(".")[0]


def take(obs, *names, where=lambda x, y: True):
    """Remove the objects with these names from the list and return them; `where` tests the middle of their box."""

    def mid(o):
        v = [q.co for q in o.data.vertices]
        return tuple((min(q[i] for q in v) + max(q[i] for q in v)) / 2 for i in (0, 1))

    out = [o for o in obs if stem(o) in names and where(*mid(o))]
    obs[:] = [o for o in obs if o not in out]
    return out


def materials(a):
    keep = {n: bpy.data.materials[n] for n in ("case", "void", "plate")}
    return keep | {n: pl.material(n, "#ffffff", r, q, tex=f"{a}/{f}.png") for n, r, q, f in (
        ("board", 0.4, 0, "mpf2_board"), ("cards", 0.4, 0, "mpf2_cards"), ("bits", 0.46, 0, "mpf2_inside"), ("tinbits", 0.34, 0.6, "mpf2_inside"))}  # fmt: skip


def post(m, x, y, z0, z1, r, up):
    """Post with a screw hole; `up`: the hole looks upwards."""
    e = z1 if up else z0
    return [
        geo.cylinder("post", r, z0, z1, "z", m["case"], (x, y), 16),
        geo.cylinder("hole", 1.5, e - 0.03, e + 0.03, "z", m["void"], (x, y), 12),
    ]


def lower(m, obs, plain):
    """White tubes for the case screws, which stand in the holes of the main board, and pegs for the board's own screws."""
    new = []
    for x, y in lay.CORNERS:
        new += post(m, x, y, 3.2, lay.ZB + 1.0, 3.0, True)
    for x, y in lay.SCREWS:
        new += post(m, lay.X(x), lay.Y(y), 3.2, lay.Z0 - 0.02, 3.0, True)
    for x, y in ((-80, 110), (80, 110), (0, 110), (-20, 60), (40, 170)):  # rests under the board
        new.append(geo.box("rib", (8, 1.6, 1.9), (x, y, 3.4), m["case"], 0))
    plain(new)
    return [*obs, *new]


def upper(m, obs, plain):
    for o in take(obs, "baffle"):  # the closed model's stand-in for what shows in the slots
        bpy.data.objects.remove(o)
    new = []
    for x, y in lay.CORNERS:
        new += post(m, x, y, lay.ZB + 1.3, 29.6, 2.9, False)
    plain(new)
    return [*obs, *new]


def case_screws(m, uv, heads):
    k = Kit(uv)
    for x, y in lay.CORNERS:
        k.at(x, y, case.FOOT + 1.6).tube(
            [(1.4 if i % 2 else 1.15, i * 0.95) for i in range(15)] + [(0.3, 14.2)], "steel", "z", 8
        )
    return [*heads, k.make("bits_casescrews", m["bits"])]


def screws(m, uv, places, z, ln, name):
    k = Kit(uv)
    for x, y in places:
        pcb.cross_screw(k, x, y, z, ln)
    return [k.make(name, m["bits"])]


def open_kit(a, arts):
    from machines import mpf2 as machine

    c = op.closed(machine.build(a, arts), "system", "keys")
    home = machine.AT_PC
    away = tuple(-q for q in home)
    m = materials(a)
    uv, rects, sheets = {k: tuple(v) for k, v in arts["in_uv"].items()}, arts["in"], arts["sheets"]

    def plain(obs):
        swatch(obs, arts["swatch"], m["plate"])

    base, top, keys, front, rear = (
        place(c[n], away) for n in ("system", "panel_top", "panel_keys", "panel_front", "panel_rear")
    )
    heads = take(base, "screw", "slot", where=lambda x, y: abs(x) > 10)
    cart = take(base, "cart", "cardslot", "d_cells", "hole")
    heads_pins = take(base, "header", "pin")
    lamp = take(top, "lamp")
    tv = lambda x, y: -18 < x < 0  # noqa: E731
    aerial = take(rear, "sleeve", "insul", "bore", where=tv)
    for o in take(rear, "dark"):  # stood for the dark round the aerial socket
        bpy.data.objects.remove(o)
    faces = take(rear, "sleeve", "insul", "bore", "inlet", "d_power", "jackbody", "collar", "jackbore", "bush")
    ic = pcb.chips(m, uv, rects)
    logic = ic.pop("")
    spots = [(lay.X(x), lay.Y(y)) for x, y in lay.SCREWS]
    cpost = [(lay.X(lay.CARD_POST[0]), lay.Y(lay.CARD_POST[1]))]
    obs = {
        "base": lower(m, base, plain), "screws_case": case_screws(m, uv, heads), "panel_top": upper(m, top, plain), "panel_front": front, "panel_rear": rear,
        "keyboard": pcb.keyboard(m, uv, rects, sheets, keys), "screws_keyboard": screws(m, uv, lay.SPACERS, lay.KZ + 0.02, 7.0, "bits_kbscrews"),
        "mainboard": [pcb.board(m, uv, sheets), pcb.small_parts(m, uv, rects), pcb.lamp_leads(m, uv), *lamp, *logic], "screws_board": screws(m, uv, spots, lay.ZB + 0.02, 5.0, "bits_boardscrews"),
        "colour_card": pcb.card(m, uv, rects, sheets), "screw_card": screws(m, uv, cpost, lay.ZC + 0.02, 6.0, "bits_cardscrew"), "speaker": pcb.speaker(m, uv, rects),
        "rf_modulator": pcb.modulator(m, uv, rects, aerial), "connectors": pcb.rear_sockets(m, uv, rects, faces), "port_cartridge": pcb.cartridge(m, uv, rects, cart),
        "port_printer": pcb.headers(m, uv, heads_pins), **ic,
    }  # fmt: skip
    for g in obs.values():
        place(g, home)

    P, go = op.Part, op.move
    hx, hy, hz = home
    side, away_x = (1, 0, 0), 204.0
    lid = [
        go(2, (0, 0, 80), (0, 0.3)),
        go(2, (0, 178, 0), (0.25, 0.65)),
        go(2, (0, 0, 162), (0.25, 0.6)),
        op.hinge(2, (hx, hy + 250, hz + 24), side, 74, (0.6, 0.92)),
        go(2, (0, 0, -54), (0.9, 1)),
    ]
    out = go(5, (away_x, 0, 0), (0.4, 1))
    B = "mainboard"

    def up(z, s=0.0, e=1.0):
        return [go(8, (0, 0, z), (s, e))]

    parts = [
        P("base", "Base", obs["base"], ao=(1024, 1024), note="It holds no electronics: every socket is on the main board and only looks out through an opening."),
        P("screws_case", "Case screws", obs["screws_case"], [go(1, (0, 0, -44), (0.4, 1))], note="Four long screws from below hold the two halves together."),
        P("panel_top", "Upper case", obs["panel_top"], lid, ao=(2048, 2048), note="The keyboard does not hang in it: it stays on the main board."),
        P("panel_front", "Front panel", obs["panel_front"], [go(3, (0, 0, 46), (0, 0.4)), go(3, (0, -160, 0), (0.35, 0.8)), go(3, (0, 0, -76), (0.65, 1))], note="The front edge of the case."),
        P("panel_rear", "Rear plate", obs["panel_rear"], [go(3, (0, 14, 0), (0, 0.25)), go(3, (0, 0, 44), (0.25, 0.55)), go(3, (away_x, 0, 0), (0.45, 0.85)), go(3, (0, 180, -20), (0.7, 1)),
          op.hinge(3, (hx, hy + 246.6, hz + 3), side, 90, (0.6, 1))], note="It stands in a groove; the sockets pass through its holes."),
        P("keyboard", "Keyboard", obs["keyboard"], [go(4, (0, 0, 34), (0.2, 0.6)), go(4, (0, -116, 0), (0.45, 1)), out], ao=(1024, 1024), note="49 small keys on a board of their own, on four brass spacers. A flat lead joins it to the main board."),
        P("screws_keyboard", "Keyboard screws", obs["screws_keyboard"], [go(4, (0, 0, 16), (0, 0.25))], "keyboard", note="They hold the keyboard on its brass spacers."),
        P(B, "Main board", obs[B], [go(5, (0, 0, 34), (0.1, 0.45)), out], ao=(2048, 2048), note="Almost all of it is ordinary logic chips from Texas Instruments."),
        P("screws_board", "Board screws", obs["screws_board"], [go(5, (0, 0, 12), (0, 0.12))], B, note="They hold the main board to the lower case."),
        P("colour_card", "PAL colour card", obs["colour_card"], [go(6, (0, 0, 44), (0.1, 0.4)), go(6, (-away_x - 16, 0, 0), (0.3, 0.75)), go(6, (0, -172, 0), (0.6, 1)), go(6, (0, 0, -74), (0.7, 1))], B, ao=(1024, 512), note="Makes the colours for European televisions, with a crystal of 4.43 MHz of its own. The machine for America does not have it."),
        P("screw_card", "Card screw", obs["screw_card"], [go(6, (0, 0, 12), (0, 0.15))], "colour_card", note="Holds the colour card to the main board."),
        P("speaker", "Loudspeaker", obs["speaker"], [go(7, (0, 0, 44), (0, 0.35)), go(7, (-away_x - 52, 0, 0), (0.25, 0.75)), go(7, (0, -284, 0), (0.45, 1)), go(7, (0, 0, -70), (0.8, 1))], B, ao=(512, 512), note="It sits right under the slots in the upper case."),
        P("rf_modulator", "TV modulator", obs["rf_modulator"], [go(7, (0, 0, 40), (0.2, 1))], B, note="Made by Astec. It turns the picture into an aerial signal for a television."),
        P("connectors", "Rear sockets", obs["connectors"], [go(7, (0, 24, 0), (0, 0.5)), go(7, (0, 0, 12), (0.5, 1))], B, note="Power, tape recorder (EAR and MIC) and monitor."),
        P("port_cartridge", "Cartridge socket", obs["port_cartridge"], [go(7, (-20, 0, 0), (0, 0.7))], B, note="50 contacts for program cartridges, on the left side of the case."),
        P("port_printer", "Printer and keyboard headers", obs["port_printer"], [go(7, (-14, 0, 0), (0, 0.7))], B, note="One for the printer, one for the full-size keyboard."),
        P("ic_cpu", "6502 processor", obs["ic_cpu"], up(34, 0, 0.8), B, note="The same kind of processor as in the Apple II."),
        P("ic_rom", "16 KB ROM", obs["ic_rom"], up(28, 0.1, 0.9), B, note="Two chips of 8 KB with BASIC. Black lacquer covers their windows, because light would erase them."),
        P("ic_hal", "HAL logic chip", obs["ic_hal"], up(22, 0.15, 0.95), B, note="A 14L8 from Monolithic Memories; its logic was fixed at the factory."),
        P("ram", "64 KB RAM", obs["ram"], up(22, 0.2, 1), B, note="Eight Toshiba chips of 64 kilobits, one for each bit of a byte."),
    ]  # fmt: skip
    bx, by = lay.LEAD
    wire = dict(spread=(0, 2.4, 0))
    return {
        "parts": parts,
        "steps": lay.STEPS,
        "replaces": ["system", "keys"],
        "at": (0, 0, 0),
        "motions": [go(1, (0, 0, 50), (0, 0.4))],
        "cables": [{"wires": ["#d6cdb8"] * 16, "r": 0.14, "flat": True, "reach": [14, 14],
                    "a": op.end(B, (hx + bx, hy + by, hz + lay.ZB + 2.6), (-0.2, 0, 1), **wire), "b": op.end("keyboard", (hx + bx - 1.0, hy + by + 2.0, hz + lay.KZ0), (-0.2, 0, -1), **wire)}],
    }  # fmt: skip
