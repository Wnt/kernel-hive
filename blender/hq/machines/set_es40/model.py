"""Keyboard, mouse and signal leads of the AlphaServer ES40, as a unit beside the machine, so that the closed and the
open machine stay as they are. Keyboard and mouse are stand-ins: Compaq's PS/2 keyboard and M-S69 mouse of the Deskpro
EN set, built by its functions (sources.md). A thin graphics card bracket with one VGA socket lies on one blank
slot cover, so that the monitor's plug has a socket. Mains cords are left out.

Frame: that of the ES40 (origin on the floor under the middle of the machine, front -Y, millimetres). The places of the
table and the monitor are read from es40/spec.json, the sockets and slots from es40/rear.py.
"""

import json
import os

import commodore as cbm
import geo
import ports

from machines.deskproen import model as dp
from machines.deskproen import desk
from machines.deskproen import live
from machines.deskproen import mv540 as mon
from machines.es40 import rear
from machines import paint, place
from machines.set_es40 import art as print_art
from machines.table_es40 import model as table
from machines.deskproen.kit import cord
from machines.shared.ibm_live import gather
from machines.mon_mv540.model import FOOT

HERE = os.path.dirname(os.path.abspath(__file__))
SLOT = 4  # of the ten blank covers, counted from the top: about where figure 1-4 of the owner's guide draws the VGA card
BRACKET = (120.02, 18.42, 0.86)  # PCI full-height bracket: length, width, thickness
# keyboard and mouse on the table: (x from the table's middle, front edge or tail y from the table's front edge)
KEYS_AT = (-64.0, 40.0)
MOUSE_AT = (246.0, 70.0)


def art(a):
    return print_art.art_set(a)


def seats():
    """Desk places (mm) of the table and the monitor, from the "with" list of es40/spec.json."""
    with open(f"{HERE}/../es40/spec.json") as f:
        units = {w["model"]: w for w in json.load(f)["with"]}
    out = {}
    for n in ("table_es40", "mon_mv540"):
        x, y, z = units[n]["pos"]
        assert not units[n].get("rotY", 0), "the leads are laid for units that face straight forward"
        out[n] = geo.Vector((x * 1000, -z * 1000, y * 1000))
    return out


def sockets():
    """(x, keyboard z, mouse z, face y) of the two mini-DIN sockets, and (x, z, face y) of the chosen slot cover."""
    from machines.es40.model import AT

    y = rear.Y - 3.0 + AT[1]  # the port sheet of rear.io_panel
    io = (rear.X(282), rear.Z(160), rear.Z(109), y)  # lower: keyboard, upper: mouse (owner's guide, figure 1-4)
    cover = rear.Y - 2.4 + AT[1]  # rear.pci: face of a blank cover
    z = rear.Z(285.5 + 64.55 * SLOT)
    return io, ((rear.X(473) + rear.X(174.5)) / 2, z, cover)


def boot(m):
    """End of the monitor's moulded cable boot and its direction, in the monitor's own frame."""
    parts, end, way = mon.relief(m)
    for ob in parts:  # the boot itself belongs to the monitor
        geo.bpy.data.objects.remove(ob)
    return geo.Vector(end) + geo.Vector(FOOT), geo.Vector(way)


def card(m, arts, x, z, y):
    """Bracket of a graphics card on the blank cover: plate and DE-15 socket. Its ends and bent tab are inside the case."""
    ln, wide, t = BRACKET
    plate = geo.box("bracket", (ln, t, wide), (x, y + t / 2, z - wide / 2), m["dull"], 0.25, 1)
    face = y + t
    return [plate, *ports.dsub(m, arts, 9, x, z, face, "vga", size=ports.DSUB[9])], face


def leads(m, arts, kb_at, mouse_at, top):
    """The three signal leads. `top` is (height, rear edge y) of the table."""
    (px, kz, mz, face), (sx, sz, cover) = sockets()
    bracket, vga = card(m, arts, sx, sz, cover)
    h, edge = top
    out = list(bracket)
    seat = face + 1.0
    out += ports.minidin_plug(m, px, kz, seat, "purple", 18)
    out += ports.minidin_plug(m, px, mz, seat, "mint", 18)
    tail = seat + 28.0  # where the cord leaves a mini-DIN plug
    c, v = m["cable"], m["vcable"]
    # keyboard: from the cord's exit straight back past the monitor's foot, over the rear edge, a loop behind the table
    k = geo.Vector(desk.CORD) + kb_at
    z = h + 2.3
    out.append(cord("cord", [(k.x, k.y + 12, k.z), (k.x, k.y + 34, z + 3), (k.x - 2, k.y + 70, z), (500, 60, z), (468, edge - 70, z), (460, edge - 14, z + 0.1),
                             (457, edge + 3, z - 0.4), (452, edge + 11, h - 14), (436, edge + 17, h - 60), (390, edge + 35, 628), (320, 396, 604),
                             (240, 434, 612), (180, 448, 650), (151, 449, 690), (px, tail + 14, kz - 1), (px, tail - 1, kz)],
                    2.3, c, 10, (3, 3, 4, 4, 3, 4, 3, 5, 6, 6, 7, 7, 6, 7, 5)))  # fmt: skip
    # mouse: back to the right of the monitor, then behind the others and lower
    o = geo.Vector(desk.MCORD) + mouse_at
    z = h + 1.9
    out.append(cord("cord", [(o.x, o.y - 2, o.z), (o.x, o.y + 24, z + 3), (o.x - 6, o.y + 60, z), (962, 0, z), (948, 150, z), (905, edge - 50, z), (876, edge - 12, z + 0.1),
                             (869, edge + 3, z - 0.4), (862, edge + 10, h - 14), (840, edge + 15, h - 66), (750, 340, 590), (600, 366, 528), (430, 400, 535),
                             (300, 440, 590), (222, 459, 660), (170, 465, 712), (px, tail + 18, mz + 1), (px, tail - 1, mz)],
                    1.9, c, 10, (3, 3, 4, 4, 4, 3, 3, 4, 5, 7, 7, 7, 6, 6, 7, 6, 5)))  # fmt: skip
    # monitor: out of the boot, over the rear edge, down behind the machine to the card
    e, d = boot(m)
    e = e + seats()["mon_mv540"]
    nose = vga + 32 + 16  # where the cord leaves the VGA plug
    out += ports.dsub_plug(m, sx, sz, vga, 31.4, 15.6, 32, "plugblue", ports.DSUB[9][2], 8.0, 2.4, 12)
    r = 3.9
    a, b = geo.Vector((640, edge + 19, 668)), geo.Vector((570, edge + 33, 592))
    out.append(cord("video", [e - d * 3, e + d * 16, (e.x - 8, edge - 13, h + 23), (e.x - 19, edge + 9, h + 2),
                              a, b, (470, 372, 522), (350, 420, 478), (250, 458, 482), (178, 473, 512), (141, 474, 547), (sx, nose + 16, sz - 0.5), (sx, nose - 1.5, sz)],
                    r, v, 10, (4, 5, 6, 8, 5, 6, 7, 8, 8, 7, 7, 4)))  # fmt: skip
    core = ports.turned("core", [(ports.circle(rad, 14), y) for rad, y in ((4, -24), (5.2, -23), (5.2, -16.5), (7.4, -16), (8.5, -15), (8.5, 15), (7.4, 16), (5.2, 16.5), (5.2, 23), (4, 24))], v, 0, 0)
    core.data.transform(geo.Vector((0, 1, 0)).rotation_difference(b - a).to_matrix().to_4x4())
    out.append(geo.move(core, (a + b) / 2))
    return out


def build(a, arts):
    m = dp.materials(a)
    at = seats()["table_es40"]
    h, front, edge = table.H, at.y - table.D / 2, at.y + table.D / 2
    kb_at = geo.Vector((at.x + KEYS_AT[0], front + KEYS_AT[1], h))
    mouse_at = geo.Vector((at.x + MOUSE_AT[0], front + MOUSE_AT[1], h))
    keys, mouse = desk.keyboard(m, arts), desk.mouse(m, arts)
    cords = leads(m, arts, kb_at, mouse_at, (h, edge))
    for group in (keys, mouse, cords):
        cbm.swatch(group, arts["swatch"], m["plate"])
    place(keys, kb_at)
    place(mouse, mouse_at)
    locks = {n: live.LAMPS[n] for n in ("lamp_num", "lamp_caps", "lamp_scroll")}
    working = gather({"keyboard": keys}, locks, {})
    # stands in for the table's top while the shade is baked; it is in no group, so it is not exported
    geo.box("shade_table", (table.W, table.D, table.TOP), (at.x, at.y, h - table.TOP - 0.7), m["shell"], 0, 1)

    def far():
        return place(desk.far(m["shell"]), kb_at) + place(desk.far_mouse(m["shell"]), mouse_at)

    return {
        "controls": working,
        "groups": {"keyboard": keys, "mouse": mouse, "cables": cords},
        "ground": paint(m["shell"]), "far": far, "noao": (),
        "ao_size": {"keyboard": (2048, 1024), "mouse": (512, 512), "cables": (1024, 1024)},
        "planar": {"keyboard": ("key",)},
    }  # fmt: skip
