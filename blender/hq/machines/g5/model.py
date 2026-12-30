"""Apple Power Mac G5 (June 2004, model A1047) with the 20 inch aluminium Cinema Display (A1081), the white Apple
Keyboard (A1048) and the white Apple Mouse. Desk frame: origin at the desk-top centre, front -Y, millimetres.

How it opens (one step, no tools):
  1 panel_side   lift the latch at the rear, tip the top of the left side panel outwards and lift it off its lower edge.
                 The latch, the frame with its two openings and the rest of the skin stay.
Everything else is one bent sheet (`skin`: both handles, both feet, top edge, the closed side and the under edge), the two
perforated sheets (`mesh_front`, `mesh_rear`), a deck and a floor. Loose parts are objects of their own: `side_door` with
`side_door_rail`, `optical_door`, `latch_lever`, `slot_cover_1..3` each with its `_emboss`, `agp_bracket` with
everything named `agp_*` (DVI, ADC, posts, sign), `stand`, `hinge_pin`. The clear air
deflector belongs to the inside and is not modelled; its slots are in the frame. The bay behind is empty.
Display, keyboard, mouse and power brick are closed units.

The perforated sheets are a group of their own without a shade map: 151 rows of faces would leave no room in one.
"""

import commodore as cbm
import geo
import pipeline as pl
import ports

from machines.shared import apple_pro_input as pro
from machines.g5 import art as ga
from machines.g5 import display as gd
from machines.g5 import input as gi
from machines.g5 import live as gl
from machines.g5 import shell as sh
from machines.g5 import tower as gt
from machines import paint, place
from machines.g5.inside import open_art, open_kit

__all__ = ["art", "build", "open_art", "open_kit"]

UNIT = (355, 20, 0)
MON = (-60, -30, 0)
KEYS = (-60, -250, 0)
MOUSE = (232, -262, 0)
BRICK = (120, 170, 0)


def art(a):
    return ga.artwork(a)


def perforated(name, a, color, flat, two=""):
    """The hole pattern: colour, roughness, metalness and normals from one repeating tile."""
    m = pl.material(name, color, ga.ROUGH, ga.METAL, tex=f"{a}/g5_perf{two}.png", shine=f"{a}/g5_perf{two}_mr.png")
    nt = m.node_tree
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = pl.image(f"{a}/g5_perf{two}_n.png", True)
    uv = nt.nodes.new("ShaderNodeUVMap")
    uv.uv_map = "art"
    n = nt.nodes.new("ShaderNodeNormalMap")
    n.uv_map = "art"
    nt.links.new(uv.outputs[0], t.inputs[0])
    nt.links.new(t.outputs[0], n.inputs["Color"])
    nt.links.new(n.outputs[0], nt.nodes["Principled BSDF"].inputs["Normal"])
    m["flat"] = pl.srgb(flat)[:3]
    m["mean"] = flat
    return m


ALU = "#e3e4e5"


def materials(a):
    m = {
        "alu": pl.material("alu", ALU, ga.ROUGH, ga.METAL, grain=a, normal=0.05),
        "mplain": pl.material("mplain", ALU, ga.ROUGH, ga.METAL),
        "perf": perforated("perf", a, ALU, "#a0a2a4", "2"),
        "perffar": perforated("perffar", a, ALU, "#a0a2a4"),
        "steel": pl.material("steel", "#c6c8ca", 0.28, 0.9),
        "turned": pl.material("turned", "#d3d6d9", 0.2, 0.95),
        "chromate": pl.material("chromate", "#cfc9b6", 0.35, 0.6),
        "sheet": pl.material("sheet", "#ffffff", 0.4, tex=f"{a}/g5_sheet.png"),
        "matt": pl.material("matt", "#ffffff", 0.95, tex=f"{a}/g5_sheet.png"),  # insides of sockets and grilles: no glare in them
        "decal": pl.material("decal", "#ffffff", 0.4, tex=f"{a}/g5_decals.png", blend=True),
        "keys": pl.material("keys", "#eeefed", 0.5, tex=f"{a}/g5_keys.png"),
        "clear": pro.clear_material(a, far=(0.72, 0.72, 0.68)),
        "mclear": pro.clear_material(a, far=(0.78, 0.78, 0.77), name="mclear"),
        "mwhite": pl.material("mwhite", "#eeefed", 0.18),
        "satin": pl.material("satin", "#e6e8e8", 0.35),
        "screen": pl.material("screen", "#15171a", 0.32),
    }
    for n, c in ga.SWATCH.items():  # all end up in `sheet`, see cbm.swatch
        m[n] = pl.material(n, c, 0.4)
    m["print"] = m["sheet"]
    return m


def off(p, q):
    return tuple(a + b for a, b in zip(p, q, strict=True))


def port(u, v):
    """Desk place of a rear socket."""
    return off(UNIT, gt.off(gt.REAR, u, v, 0.5)[:2] + (gt.off(gt.REAR, u, v)[2] + gt.UP,))


def cables(m):
    c, out = m["cable"], []

    def seat(parts, at, turn=0.0):
        out.extend(geo.move(o, at, (0, 0, turn)) for o in parts)

    k = off(KEYS, gi.CORD)
    # keyboard to the upper USB port of the computer
    x, y, z = port(gt.PORT_U, 23.7)
    seat(gi.usb_plug(m), (x, y, z))
    rx = UNIT[0] - 128
    out.append(geo.tube("kbdcord", [(k[0], k[1] + 6, k[2]), (k[0], k[1] + 20, 6), (k[0] + 30, k[1] + 44, 2.2), (k[0] + 190, k[1] + 62, 2.2), (rx - 16, k[1] + 118, 2.2), (rx, 40, 2.2),
                                    (rx, 270, 2.2), (rx + 40, 330, 2.2), (x - 40, y + 118, 12), (x - 4, y + 84, z - 60), (x, y + 62, z - 6), (x, y + 41, z)], 2.0, c, 6, 7))  # fmt: skip
    # mouse to the right-hand port of the keyboard
    px, py, pz = off(KEYS, gi.USB_R)
    seat(gi.usb_plug(m), (px, py + 0.5, pz))
    w = off(MOUSE, pro.MOUSE_CORD)
    out.append(geo.tube("mousecord", [(px, py + 41, pz), (px + 8, py + 58, 3), (px + 60, py + 74, 1.9), (px + 150, py + 60, 1.9), (w[0] - 26, w[1] + 72, 1.9), (w[0] - 4, w[1] + 40, 1.9), (w[0], w[1] + 14, 6), w], 1.7, c, 6, 7))  # fmt: skip
    # the display's one cable parts into video, USB, FireWire and power
    e = off(MON, gd.spot(gd.CABLE))
    j = (UNIT[0] - 60, UNIT[1] + sh.Y + 178, 6.0)
    out.append(geo.tube("videocord", [e, (e[0], e[1] + 22, e[2] - 2), (e[0], e[1] + 52, e[2] - 34), (e[0] + 2, e[1] + 72, 70), (e[0] + 16, e[1] + 100, 8), (e[0] + 90, e[1] + 170, 4.4),
                                      (j[0] - 110, j[1] + 8, 4.4), (j[0] - 26, j[1], 6), (j[0] - 12, j[1], 6)], 4.2, c, 8, 8))  # fmt: skip
    out.append(geo.move(geo.box("breakout", (34, 20, 11), (0, 0, -5.5), c, 3.5, 2), j))
    vx, vy, vz = port(0.35, gt.CARD_V[3])
    vy -= 1.0
    seat(gi.dvi_plug(m), (vx, vy, vz))
    a, s = (j[0] + 16, j[1]), 2.4
    out.append(geo.tube("dvicord", [(a[0], a[1] - 5, 6), (a[0] + 30, a[1] - 6, 14), (vx - 8, vy + 126, 120), (vx, vy + 106, vz - 30), (vx, vy + 78, vz - 3), (vx, vy + 57, vz)], 3.4, c, 8, 7))
    ux, uy, uz = port(gt.PORT_U, 27.6)
    seat(gi.usb_plug(m), (ux, uy, uz))
    out.append(geo.tube("usbcord", [(a[0], a[1], 6), (a[0] + 6, a[1] - 14, 9), (ux + 2, uy + 96, uz - 86), (ux, uy + 60, uz - 12), (ux, uy + 41, uz)], s, c, 6, 7))
    fx, fy, fz = port(gt.PORT_U, 31.9)
    seat(gi.fw_plug(m), (fx, fy, fz))
    out.append(geo.tube("fwcord", [(a[0], a[1] + 5, 6), (a[0] + 26, a[1] + 2, 8), (fx + 14, fy + 100, fz - 80), (fx, fy + 62, fz - 10), (fx, fy + 39, fz)], s, c, 6, 7))
    b = off(BRICK, (gi.DC_X, 77, 14.5))
    out.append(geo.tube("dccord", [(j[0] - 14, j[1] - 5, 6), (j[0] - 34, j[1] - 12, 3), (b[0] + 26, b[1] + 62, 2.6), (b[0] + 4, b[1] + 26, 5), b], s, c, 6, 7))
    # mains leads of the computer and of the display's supply, each to a plug lying behind the desk
    x, y, z = port(0, 62.3)
    out.append(ports.iec_plug(m, x, z, y, mat="cable"))
    end = (x + 84, y + 206, 9.6)
    out.append(geo.tube("mains", [(x, y + 57, z), (x + 3, y + 82, z - 8), (x + 18, y + 104, 26), (x + 52, y + 118, 3.8), (x + 88, y + 140, 3.7), (end[0], end[1] - 26, 5), end], 3.6, c, 8, 6))
    seat(gi.mains_plug(m), end)
    x, y, z = off(BRICK, (gi.INLET_X, 48.3, 14.5))
    out.append(ports.iec_plug(m, x, z, y, mat="cable"))
    end = (x - 90, y + 224, 9.6)
    out.append(geo.tube("mains", [(x, y + 57, z), (x - 2, y + 80, 9), (x - 16, y + 108, 3.8), (x - 48, y + 134, 3.7), (x - 80, y + 164, 3.7), (end[0], end[1] - 26, 5), end], 3.6, c, 8, 6))
    seat(gi.mains_plug(m), end)
    return out


def far_solids(m):
    ob = place(gt.far(m), UNIT) + place(gd.far(m), MON) + place(gi.far(m), KEYS) + place(gi.far_mouse(m), MOUSE)
    ob.append(geo.move(geo.box("f", (96, 96, 29), (0, 0, 0), m["alu"], 0), BRICK))
    nt = m["perf"].node_tree  # the baked picture gets the mean tone: single holes would leave a false pattern
    p = nt.nodes["Principled BSDF"].inputs["Base Color"]
    for ln in list(p.links):
        nt.links.remove(ln)
    p.default_value = pl.srgb(m["perf"]["mean"])
    return ob


def build(a, arts):
    m = materials(a)
    mesh, body, door = gt.tower(m, arts)
    parts, glass = gd.display(m, arts)
    keys, caps = gi.keyboard(m, arts)
    rat, box = gi.mouse(m, arts), gi.brick(m, arts)
    cords = cables(m)
    pits = {n: arts["swatch"][n] for n in ("black", "dark", "sock", "grid", "slope")}
    for group in (body, parts):
        cbm.swatch(group, pits, m["matt"])
    for group in (mesh, body, door, parts, keys, rat, box, cords):
        cbm.swatch(group, arts["swatch"], m["sheet"])
    place([*mesh, *body, *door], UNIT)
    place([*parts, glass], MON)
    place([*keys, *caps], KEYS)
    place(rat, MOUSE)
    place(box, BRICK)
    ux, uy = UNIT[:2]
    return {
        "groups": {"system": body, "mesh": mesh, "monitor": parts, "keyboard": keys, "caps": caps, "mouse": rat + box, "cables": cords},
        "glass": glass, "ground": paint(m["alu"]), "far": lambda: far_solids(m), "far_extra": lambda: place([gt.far_mesh(m)], UNIT),
        "noao": ("cables", "mesh"), "under": 46,
        "ao_size": {"system": (2048, 2048), "monitor": (2048, 2048), "keyboard": (1024, 1024), "caps": (2048, 1024), "mouse": (512, 512)},
        "planar": {"caps": ("keys",)},
        "panels": {"panel_side": {"of": "system", "parts": door, "pivot": (ux + 103, uy, sh.SEAM + gt.UP), "axis": (0, 1, 0), "deg": 14, "move": (150, 0, 40), "order": 1}},
        "controls": gl.controls(body, parts, keys, caps),
        "bays": {"system": ((ux - 94, uy - 190, 46), (ux + 84, uy + 170, 464))},
    }  # fmt: skip
