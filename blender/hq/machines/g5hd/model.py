"""Apple Power Mac G5 dual 2.5 GHz (June 2004, A1047) with the 30 inch Cinema HD Display (A1083), the white Apple Keyboard (A1048)
and the white Apple Mouse. Desk frame: origin at the desk-top centre, front -Y, millimetres.

Tower, keyboard and mouse are those of `g5`; `g5hd_tower` gives the tower the wide card of this set, `g5hd_display` holds the display,
its supply and the plugs. How the case opens: see g5/model.py and, for the inside, inside.py."""

import commodore as cbm
import geo
import ports

from machines.shared import apple_pro_input as pro
from machines import paint, place
from machines.g5 import model as g5
from machines.g5 import art as ga
from machines.g5 import input as gi
from machines.g5 import live as gl
from machines.g5 import shell as sh
from machines.g5 import tower as gt
from machines.g5hd import display as hd
from machines.g5hd import tower as ht
from machines.g5hd.inside import open_art, open_kit

__all__ = ["art", "build", "open_art", "open_kit"]

UNIT = (350, 20, 0)
MON = (-150, 40, 0)
KEYS = (-150, -245, 0)
MOUSE = (142, -258, 0)
BRICK = (100, 222, 0)


def art(a):
    return {**ga.artwork(a), "hd": hd.artwork(a)}


def materials(a):
    return {**g5.materials(a), "hd": hd.materials(a)}


off = g5.off


def port(u, v):
    """Desk place of a rear socket."""
    p = gt.off(gt.REAR, u, v, 0.5)
    return off(UNIT, (p[0], p[1], p[2] + gt.UP))


def hang(at, tail, drop, back=30.0):
    """Points of a lead that leaves a plug seated at `at`: straight out, then down."""
    x, y, z = at
    return [(x, y + tail + back, z - drop), (x, y + tail + 12, z - 5), (x, y + tail - 0.5, z)]


def cables(m, arts):
    """(cords in the tower's materials, cords and plugs of the display)"""
    c, k = m["cable"], m["hd"]["cable"]
    out, own = [], []

    def seat(parts, at, turn=0.0, to=out):
        to.extend(geo.move(o, at, (0, 0, turn)) for o in parts)

    # keyboard to the upper USB port of the computer
    s = off(KEYS, gi.CORD)
    x, y, z = port(gt.PORT_U, 23.7)
    seat(gi.usb_plug(m), (x, y, z))
    rx = UNIT[0] - sh.X - 12
    out.append(geo.tube("kbdcord", [(s[0], s[1] + 6, s[2]), (s[0], s[1] + 18, 6), (s[0] + 30, s[1] + 34, 2.2), (s[0] + 200, s[1] + 44, 2.2), (rx - 30, s[1] + 78, 2.2), (rx, 0, 2.2),
                                    (rx, 230, 2.2), (rx + 4, 300, 2.2), (x - 28, y + 80, 12), (x - 27, y + 66, z - 80), (x - 22, y + 62, z - 18), (x - 9, y + 54, z - 2), (x, y + 41, z)], 2.0, c, 6, 7))  # fmt: skip
    # mouse to the right-hand port of the keyboard
    px, py, pz = off(KEYS, gi.USB_R)
    seat(gi.usb_plug(m), (px, py + 0.5, pz))
    w = off(MOUSE, pro.MOUSE_CORD)
    out.append(geo.tube("mousecord", [(px, py + 41, pz), (px + 8, py + 54, 3), (px + 60, py + 66, 1.9), (px + 160, py + 54, 1.9), (w[0] - 26, w[1] + 68, 1.9), (w[0] - 4, w[1] + 40, 1.9), (w[0], w[1] + 14, 6), w], 1.7, c, 6, 7))  # fmt: skip
    # the display's one cable passes the opening of the foot and parts into video, USB, FireWire and power
    e = off(MON, hd.spot(hd.CABLE))
    j = (UNIT[0] - 76, 436, 6.9)
    ey, bx = MON[1] + 118, BRICK[0] + hd.BW / 2 + 22
    h = MON[1]
    out_of = [e, (e[0], e[1] + 18, e[2] - 2), (e[0] + 1, h + 60, 170), (e[0] + 3, h + 82, 126), (e[0] + 7, h + 101, 66), (e[0] + 20, ey, 14), (e[0] + 64, ey + 1, 5.6)]
    own.append(geo.tube("videocord", [*out_of, (BRICK[0], ey - 2, 5.6), (bx - 16, ey + 18, 5.6), (bx, ey + 80, 5.6), (bx + 8, j[1] - 80, 5.6), (j[0] - 26, j[1] - 14, 5.8), (j[0] - 8, j[1], 6.6), (j[0] + 1, j[1], 6.9)], hd.CORD, k, 10, 8))  # fmt: skip
    seat(hd.breakout(m["hd"]), j, -90, own)

    def leave(n, ahead=16):
        q = j[1] - hd.FORK[n]
        return [(j[0] + 33, q, 6.9), (j[0] + 33 + ahead, q, 6.4)]

    vx, vy, vz = v = off(UNIT, ht.socket(0))
    seat(hd.dvi_plug(m["hd"], arts["hd"]), v, 0, own)
    own.append(geo.tube("dvicord", [*leave("dvi"), (vx + 4, vy + 132, 60), (vx + 2, vy + 108, vz - 90), *hang(v, hd.TAIL["dvi"], 26)], hd.LEADS["dvi"], k, 8, 7))
    u = port(gt.PORT_U, 27.6)
    seat(hd.usb_plug(m["hd"], arts["hd"]), u, 0, own)
    own.append(geo.tube("usbcord", [*leave("usb"), (u[0] + 62, u[1] + 134, 20), (u[0] + 14, u[1] + 98, u[2] - 80), *hang(u, hd.TAIL["usb"], 22)], hd.LEADS["usb"], k, 6, 7))
    f = port(gt.PORT_U, 31.9)
    seat(hd.fw_plug(m["hd"], arts["hd"]), f, 0, own)
    own.append(geo.tube("fwcord", [*leave("fw"), (f[0] + 66, f[1] + 146, 12), (f[0] + 18, f[1] + 110, f[2] - 74), *hang(f, hd.TAIL["fw"], 20, 40)], hd.LEADS["fw"], k, 6, 7))
    b = off(BRICK, hd.DC)
    seat(hd.dc_plug(m["hd"]), (b[0], b[1] + 1, b[2]), 0, own)
    own.append(geo.tube("dccord", [*leave("dc", 12), (j[0] + 52, j[1] + 30, 3), (j[0], j[1] + 46, 2.7), (b[0] + 40, j[1] - 10, 2.7), (b[0] + 8, b[1] + 84, 2.7), (b[0], b[1] + 50, 10), (b[0], b[1] + hd.TAIL["dc"], b[2])], hd.LEADS["dc"], k, 8, 7))
    # mains leads of the computer and of the display's supply, each to a plug lying behind the desk
    x, y, z = port(0, 62.3)
    out.append(ports.iec_plug(m, x, z, y, mat="cable"))
    end = (x + 84, y + 152, 9.6)
    out.append(geo.tube("mains", [(x, y + 57, z), (x + 3, y + 76, z - 8), (x + 14, y + 90, 24), (x + 42, y + 94, 3.8), (x + 74, y + 106, 3.7), (end[0], end[1] - 26, 5), end], 3.6, c, 8, 6))
    seat(gi.mains_plug(m), end)
    x, y, z = off(BRICK, hd.INLET)
    out.append(ports.iec_plug(m, x, z, y - 0.5, mat="cable"))
    end = (x - 90, y + 152, 9.6)
    out.append(geo.tube("mains", [(x, y + 56, z), (x - 2, y + 74, 10), (x - 15, y + 90, 3.8), (x - 44, y + 98, 3.7), (x - 80, y + 108, 3.7), (end[0], end[1] - 26, 5), end], 3.6, c, 8, 6))
    seat(gi.mains_plug(m), end)
    return out, own


def far_solids(m):
    k = m["alu"]
    ob = place(gt.far(m), UNIT) + place(hd.far({"alu": k}), MON) + place(gi.far(m), KEYS) + place(gi.far_mouse(m), MOUSE) + place(hd.far_brick({"alu": k}), BRICK)
    nt = m["perf"].node_tree  # the baked picture gets the mean tone: single holes would leave a false pattern
    p = nt.nodes["Principled BSDF"].inputs["Base Color"]
    for ln in list(p.links):
        nt.links.remove(ln)
    p.default_value = g5.pl.srgb(m["perf"]["mean"])
    return ob


def build(a, arts):
    m = materials(a)
    own = m["hd"]
    own["steel"] = m["steel"]
    own["alu"] = m["alu"]
    mesh, body, door = ht.tower(m, arts)
    parts, glass = hd.display(own, arts["hd"])
    box = hd.brick(own, arts["hd"])
    keys, caps = gi.keyboard(m, arts)
    rat = gi.mouse(m, arts)
    cords, leads = cables(m, arts)
    cbm.swatch(body, {n: arts["swatch"][n] for n in ("black", "dark", "sock", "grid", "slope")}, m["matt"])
    for group in (mesh, body, door, keys, rat):
        cbm.swatch(group, arts["swatch"], m["sheet"])
    cbm.swatch(cords, arts["hd"]["swatch"], own["sheet"])
    for group in (parts, box, leads):
        hd.plain(group, arts["hd"], own)
    place([*mesh, *body, *door], UNIT)
    place([*parts, glass], MON)
    place([*keys, *caps], KEYS)
    place(rat, MOUSE)
    place(box, BRICK)
    ux, uy = UNIT[:2]
    return {
        "groups": {"system": body, "mesh": mesh, "monitor": parts + box, "keyboard": keys, "caps": caps, "mouse": rat, "cables": cords + leads},
        "glass": glass, "ground": paint(m["alu"]), "far": lambda: far_solids(m), "far_extra": lambda: place([gt.far_mesh(m)], UNIT),
        "noao": ("cables", "mesh"), "under": 46,
        "ao_size": {"system": (2048, 2048), "monitor": (2048, 2048), "keyboard": (1024, 1024), "caps": (2048, 1024), "mouse": (512, 512)},
        "planar": {"caps": ("keys",)},
        "panels": {"panel_side": {"of": "system", "parts": door, "pivot": (ux + 103, uy, sh.SEAM + gt.UP), "axis": (0, 1, 0), "deg": 14, "move": (150, 0, 40), "order": 1}},
        "controls": gl.controls(body, parts, keys, caps),
        "bays": {"system": ((ux - 94, uy - 190, 46), (ux + 84, uy + 170, 464))},
    }  # fmt: skip
