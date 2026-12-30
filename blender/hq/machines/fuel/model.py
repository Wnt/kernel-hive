"""Silicon Graphics Fuel visual workstation (2002, CMN017): the red tower with its slate keyboard and mouse. The monitor beside it is mon_gdm5411.

Desk frame: origin at the desk-top centre, front -Y, millimetres; the tower stands on the left, keyboard and mouse on the right.
Tower: fuel_front (door, bezel, drive), fuel_rear (case, rear units); keyboard and mouse: fuel_keys. Sources and measures: sources.md.

How the tower opens (SGI 007-4480-001, pages 49-50 and 104-106), in this order:
  1 panel_screws   the two red captive thumbscrews at the rear are loosened; they stay in the panel, here drawn 25 mm out
  2 panel_side     the panel on the viewer's left slides to the rear, its top swings outwards, it lifts off: here 230 mm to the left
  3 panel_door     (together with the bezel) the door swings on its right-hand edge (it can be opened at any time); it rides on the bezel, so its travel is the sum of both turns
  3 panel_bezel    four tabs on the left let go, the bezel swings to the right like a door until it is square to the case, then lifts off
Units that come out later, each a function with objects named after it: psu, io_panel, pci_blank_1..4, pci_cover, gfx_bracket, rear_fan, cdrom, bay_cover.
"""

import math

import commodore as cbm
import geo
import pipeline as pl
import ports

from machines.fuel import art as print_art
from machines.fuel import front
from machines.fuel import keys as desk
from machines.fuel import live as fuel_live
from machines.fuel import rear
from machines import paint, place
from machines.fuel.inside import open_art, open_kit
from machines.fuel.kit import D

TOWER = (-400.0, -250.0, 0.0)
KEYS = (150.0, -330.0, 0.0)
MOUSE = (440.0, -320.0, 0.0)
PIVOT = (105.0, 56.0)  # upright line at the right rear edge of the bezel
SWING, DOOR = 90, 62


def art(a):
    return print_art.artwork(a)


def fine(mat, k):
    """Repeat the moulded grain k times as often: the photos show a fine satin, no leather."""
    nt = mat.node_tree
    for t in [t for t in nt.nodes if t.type == "TEX_IMAGE"]:
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (k, k, k)
        nt.links.new(t.inputs[0].links[0].from_socket, mp.inputs["Vector"])
        nt.links.new(mp.outputs[0], t.inputs[0])


def materials(a):
    g = {"grain": a}
    sheet = f"{a}/fuel_plates.png"
    m = {
        "red": pl.material("red", "#8f2734", 0.6, normal=0.2, **g),
        "panel": pl.material("panel", "#9a3150", 0.6, normal=0.18, **g),
        "kbd": pl.material("kbd", "#45474b", 0.56, normal=0.2, **g),
        "slate": pl.material("slate", "#4b4e58", 0.56, normal=0.2, **g),
        "zinc": pl.material("zinc", "#bcc6c3", 0.46, 0.15, speck=f"{a}/fuel_zinc.png", grain=a, normal=0.1),
        "psuzinc": pl.material("psuzinc", "#e2e5e1", 0.46, 0.08, speck=f"{a}/fuel_zinc.png", grain=a, normal=0.1),
        "alu": pl.material("alu", "#f4f6f7", 0.45, 0.0),
        "steel": pl.material("steel", "#cfcdc6", 0.24, 0.92),
        "mesh": pl.material("mesh", "#ffffff", 0.46, 0.3, tex=f"{a}/fuel_mesh.png"),
        "lens": pl.material("lens", "#a5868f", 0.36),
        "lensart": pl.material("lensart", "#ffffff", 0.36, tex=sheet),
        "knob": pl.material("knob", "#b8221f", 0.18),
        "key": pl.material("key", "#ffffff", 0.5, tex=f"{a}/fuel_keys.png", grain=a, normal=0.25),
        "decal": pl.material("decal", "#ffffff", 0.45, tex=f"{a}/fuel_decals.png", blend=True),
        "print": pl.material("print", "#ffffff", 0.45, tex=sheet),
    }
    for n, c in print_art.SWATCH.items():  # all end up in `print`, see cbm.swatch
        m[n] = pl.material(n, "#{:02x}{:02x}{:02x}".format(*c), 0.5)
    for n in ("red", "panel", "kbd", "slate"):
        fine(m[n], 3.5)
    m["steelplate"], m["bracket"] = m["psuzinc"], m["alu"]
    m["brass"], m["lampoff"], m["label"] = m["steel"], m["shade"], m["whiteplug"]
    return m


SOCKET = (207.4, 297.0, 137.0)  # video input 1 of mon_gdm5411 where spec.json places it


INLET = (281.8, 273.5, 157.6)  # and its power inlet


def wall_plug(m, x, y):
    """Moulded American mains plug (NEMA 5-15) lying on the desk, blades to the rear. ESTIMATE: no photo shows the far end of the lead."""
    body = [(9, 9, 4, y - 14), (13, 13, 5, y), (24, 22, 8, y + 6), (26, 23, 9, y + 26)]
    out = [ports.grip("mainsplug", body, m["cable"], x, 11.5)]
    for s in (-1, 1):
        out.append(geo.box("mainsblade", (1.5, 17, 6.3), (x + s * 6.35, y + 34, 11.6), m["steel"], 0))
    out.append(geo.cylinder("mainsblade", 2.4, y + 25, y + 45, "y", m["steel"], (x, 5.8), 8, 0.8))
    return out


def leads(m):
    """Mains lead, the two PS/2 leads and the monitor lead; in the photos of the set the leads are dark grey. Their course is an estimate."""
    out = []

    def at(rx, ry, y):  # desk frame
        x, z = rear.P(rx, ry)
        return x + TOWER[0], z, y + TOWER[1]

    def lead(pts, r, n, per=3):
        out.append(geo.tube("lead", pts, r, m["cable"], n, per))

    x, z, y = at(31.6, 30.4, rear.Y + 1)
    out.append(ports.iec_plug(m, x, z, y, mat="cable"))
    px, py = x + 40, y + 250  # the wall plug lies on the desk behind the tower
    lead([(x, y + 56, z), (x + 4, y + 88, z - 22), (x + 8, y + 104, z - 170), (x + 4, y + 92, z - 380), (x + 8, y + 112, 14), (x + 26, y + 150, 4), (px, py - 60, 5), (px, py - 34, 11.5), (px, py, 11.5)], 3.7, 6, 4)
    out += wall_plug(m, px, py)
    # the display's own mains lead; its inlet lies on its side
    ix, iy, iz = INLET
    out.append(geo.move(ports.iec_plug(m, 0, 0, 0, mat="cable"), (ix, iy, iz), (0, 90, 0)))
    px, py = ix - 60, iy + 250
    lead([(ix, iy + 56, iz), (ix, iy + 84, iz - 16), (ix - 4, iy + 96, 50), (ix - 14, iy + 116, 6), (ix - 40, iy + 160, 4), (px, py - 60, 5), (px, py - 34, 11.5), (px, py, 11.5)], 3.7, 6, 4)
    out += wall_plug(m, px, py)
    # keyboard and mouse: out of the rear, along the tower's side and between the monitor's foot and the keyboard
    kx, ky, _ = KEYS
    a, b, c = desk.tail()
    mx, my = MOUSE[0] + a, MOUSE[1] + b
    ends = ([(-252, 285, 3), (-244, 120, 3), (-222, -60, 3), (-140, -172, 3), (0, -198, 3), (kx - 40, ky + 130, 3), (kx + 12, ky + 104, 8), (kx + 15, ky + 86, 14)],
            [(-228, 300, 3), (-216, 120, 3), (-186, -50, 3), (-70, -158, 3), (60, -176, 2.4), (mx - 170, -178, 2.4), (mx - 50, my + 78, 2.4), (mx - 8, my + 46, 3), (mx, my + 16, c - 1), (mx, my - 1, c)])  # fmt: skip
    for rx, dx, end in zip((22.6, 38.4), (0, 16), ends, strict=True):
        x, z, y = at(rx, 180.8, rear.Y + 1.7)
        out += ports.minidin_plug(m, x, z, y, "cable", 20)
        lead([(x, y + 29, z), (x + 4, y + 52, z - 14), (x + 16, y + 66 + dx / 2, z - 130), (x + 26 + dx, y + 68 + dx, 40), *end], 2.2, 5, 6)
    # the monitor: white DVI-to-VGA adapter with the blue plug, and the same plug under the display's first socket
    x, z, y = at(89, 450, rear.Y + 1)
    body = [(32, 13, 3, y + 5.6), (38, 14, 3, y + 7), (38, 14, 3, y + 24), (31, 12.5, 3, y + 34), (31, 12.5, 3, y + 42)]
    out.append(ports.grip("adapter", body, m["whiteplug"], x, z))
    plug = [(29, 12, 3, 0), (31, 14.5, 3, 2), (31, 14.5, 3, 23), (22, 12, 4, 31), (11, 11, 5, 35), (9.5, 9.5, 4.6, 49)]
    out.append(geo.move(ports.grip("vgaplug", plug, m["blueplug"]), (x, y + 43, z)))
    sx, sy, sz = SOCKET
    out.append(geo.move(ports.grip("vgaplug", plug, m["blueplug"]), (sx, sy, sz), (-90, 0, 0)))
    lead([(x, y + 91, z), (x + 6, y + 112, z - 14), (x + 60, y + 134, 13), (-190, y + 140, 5), (40, y + 146, 5), (sx - 40, sy + 74, 5), (sx, sy + 36, 14), (sx, sy + 4, sz - 72), (sx, sy, sz - 48)], 4.2, 7)
    for s in (-1, 1):
        out.append(geo.cylinder("thumb", 3.0, y + 44, y + 72, "y", m["blueplug"], (x + s * 16.8, z), 9))
        out.append(geo.cylinder("thumb", 3.0, sz - 29, sz - 1, "z", m["blueplug"], (sx + s * 14.5, sy), 9))
    return out


def far_solids(m):
    from machines.fuel import far as fuel_far

    return fuel_far.solids(m, TOWER, KEYS, MOUSE)


def build(a, arts):
    m = materials(a)
    door = fuel_live.tag("door_front", *rear.named(front.door(m, arts), "door"))
    bezel = []
    for n, obs in (("frame", front.frame(m, arts)), ("strip", front.strip(m, arts)), ("lower", front.lower(m)), ("lens", front.lens(m, arts)),
                   ("grille", front.grille(m, print_art.TILE)), ("base", front.base(m))):  # fmt: skip
        bezel += rear.named(obs, "bezel_" + n)
    bay_cover = rear.named(front.blank(m), "bay_cover")
    cdrom = rear.named(front.cdrom(m, arts), "cdrom")
    side, screws = rear.side_panel(m), rear.side_screws(m)
    body = cdrom + rear.chassis(m, arts) + rear.cover(m) + rear.psu(m, arts) + rear.io_panel(m, arts) + rear.pci_cover(m, arts)
    for i in range(1, 5):
        body += rear.pci_blank(m, i)
    body += rear.gfx_bracket(m, arts) + rear.rear_fan(m) + rear.fills(m) + fuel_live.tray(m) + fuel_live.well(m)
    bezel += bay_cover
    place([*door, *bezel, *side, *screws, *body], TOWER)
    keyboard = place(desk.keyboard(m, arts), KEYS)
    mouse = place(desk.mouse(m, arts), MOUSE)
    cables = leads(m)
    for group in (door, bezel, side, screws, body, keyboard, mouse, cables):
        cbm.swatch(group, arts["swatch"], m["print"])
    tx, ty, _ = TOWER
    hx, hy = front.HINGE
    # the door rides on the bezel: total turn about its own hinge, and the hinge's own travel
    r = math.radians(SWING)
    dx, dy = hx - PIVOT[0], hy - PIVOT[1]
    move = (dx * math.cos(r) - dy * math.sin(r) - dx, dx * math.sin(r) + dy * math.cos(r) - dy, 0)
    out = (0, -12, 0)
    return {
        "groups": {"system": body, "keyboard": keyboard, "mouse": mouse, "cables": cables}, "ground": paint(m["panel"]), "far": lambda: far_solids(m),
        "ao_size": {"system": (4096, 4096), "keyboard": (2048, 2048), "mouse": (1024, 1024)},
        "controls": fuel_live.controls(TOWER, [*body, *bezel, *door], keyboard),
        "panels": {
            "panel_screws": {"of": "system", "parts": screws, "pivot": (tx - 97, ty + D, 240), "move": (-230, 65, 0), "order": 1},
            "panel_side": {"of": "system", "parts": side, "pivot": (tx - 105, ty + 270, 240), "move": (-230, 40, 0), "order": 2},
            "panel_door": {"of": "system", "parts": door, "pivot": (tx + hx, ty + hy, 410), "axis": (0, 0, 1), "deg": SWING + DOOR, "move": tuple(p + q for p, q in zip(move, out, strict=True)), "order": 3},
            "panel_bezel": {"of": "system", "parts": bezel, "pivot": (tx + PIVOT[0], ty + PIVOT[1], 240), "axis": (0, 0, 1), "deg": SWING, "move": out, "order": 3},
        },
        "bays": {"system": ((tx - 102, ty + 64, 6), (tx + 103, ty + 456, 470))},
    }  # fmt: skip


__all__ = ["art", "build", "open_art", "open_kit"]
