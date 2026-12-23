"""Silicon Graphics O2 (1996): the curved blue desktop workstation, with its granite keyboard and mouse.

An early machine of the R5000 class with two drive bays and the AV module. The monitor, a Silicon Graphics 1600SW, is a model of
its own (mon_1600sw.py), so there is no `screen` here. Desk frame: origin at the desk-top centre, front -Y, millimetres.

How it comes apart, in this order. Everything but the lid, the door and the skin leaves through the rear:
  1 panel_system_module  its lever turned, slides 130 mm out of the rear, with every port of the board
  2 panel_psu            the blue insert with its louvres and the mains inlet, 100 mm to the rear
  3 panel_disk           cover of the disk sled, 100 mm to the rear
  4 panel_bay2           cover of the second bay, 100 mm to the rear
  5 panel_av_module      rear plate and side sockets go together, 100 mm to the rear
  6 panel_lid            the dark top plate, lifts 440 mm, to stay clear above the skin
  7 panel_door           the front of the CD tray, 90 mm forward
  8 panel_skin           unclips and lifts 330 mm; the lid and the door are off by then
"""

import math

import commodore as cbm
import geo
import pipeline as pl
import ports
import sgi_input

from machines import o2_art, o2_case, o2_keys, o2_rear, paint, place
from machines.o2_inside import open_art, open_kit

__all__ = ["art", "build", "open_art", "open_kit"]

AT = (190, 30, 0)  # the computer on the desk
KEYS, MOUSE = ((-196, -262, 0), 0), ((92, -258, 0), -6)
MONITOR = (-196, 40)  # as in o2.json; its jack in mon_1600sw.py
JACK = (MONITOR[0] + 38, MONITOR[1] + 34, 224)


def art(a):
    return o2_art.artwork(a)


def materials(a):
    g = {"grain": a}
    m = {
        "blue": pl.material("blue", "#304a63", 0.4, normal=0.07, **g),
        "base": pl.material("base", "#272b37", 0.52, normal=0.16, **g),
        "lid": pl.material("lid", "#232a37", 0.5, normal=0.14, **g),
        "gran": pl.material("gran", "#c3c4bb", 0.55, speck=f"{a}/speck_gran.png", normal=0.2, **g),
        "key": pl.material("key", "#e4e5e2", 0.5, tex=f"{a}/o2_keys.png"),
        "keymod": pl.material("keymod", "#a4a9ae", 0.5, tex=f"{a}/o2_keys.png"),
        "decal": pl.material("decal", "#ffffff", 0.4, tex=f"{a}/o2_decals.png", blend=True),
        "sheet": pl.material("sheet", "#ffffff", 0.5, tex=f"{a}/o2_sheet.png", shine=f"{a}/o2_shine.png"),
        "print": None,
        "chrome": pl.material("chrome", "#e6e4de", 0.14, 1.0),
        "cable": pl.material("cable", "#a9aaa4", 0.55),
        "cord": pl.material("cord", "#1c1c1f", 0.5),
    }
    for n, (c, rough, metal) in o2_art.SWATCH.items():  # all end up in `sheet`, see cbm.swatch
        m[n] = pl.material(n, "#%02x%02x%02x" % c, rough, metal)
    m["print"] = m["sheet"]
    return m


def leads(m):
    """Seated plugs and their leads, in the machine's own frame. Their course over the desk is ours."""
    y = o2_rear.Y
    out = []
    for x, end in ((62.8, "k"), (49.6, "m")):
        plug = ports.minidin_plug(m, 0, 0, y + 0.4, "cable", 20)
        out += o2_rear.upright(plug, x, 35.2)
        s = [(x, y + 29, 35.2), (x, y + 46, 32), (x - 6, y + 62, 14), (x - 40, y + 70, 3.2)]
        if end == "k":
            s += [(-60, y + 74, 3), (-150, y + 40, 3), (-172, -40, 3), (-215, -150, 3), (-300, -196, 5), (KEYS[0][0] - AT[0], KEYS[0][1] - AT[1] + 90, 10)]
        else:
            s += [(-50, y + 64, 3), (-138, y + 32, 3), (-158, -40, 3), (-150, -150, 3), (MOUSE[0][0] - AT[0] - 4, MOUSE[0][1] - AT[1] + 110, 4),
                  (MOUSE[0][0] - AT[0] + 6, MOUSE[0][1] - AT[1] + 62, 11)]  # fmt: skip
        out.append(geo.tube("lead", s, 2.3, m["cable"], 6, 6))
    # monitor lead in the flat panel adapter: black plug with two thumb buttons, thick black lead
    p = ports.grip("mdrplug", [(33, 9.5, 2, y + 4.4), (33, 9.5, 2, y + 20), (28, 9, 3, y + 26), (12, 9, 4, y + 31)] + ports.relief(9, y + 31, y + 46, 3, 7.4), m["cord"])
    out += o2_rear.upright([p], 47.9, 114.8)
    j = (JACK[0] - AT[0], JACK[1] - AT[1], JACK[2])
    # behind both machines, over the foot of the monitor, up between its column and the panel
    s = [(47.9, y + 45, 114.8), (47, y + 64, 108), (30, y + 84, 60), (-20, y + 92, 8), (-110, y + 84, 4), (j[0] + 170, j[1] + 116, 4), (j[0] + 124, j[1] + 66, 16),
         (j[0] + 72, j[1] + 18, 30), (j[0] + 32, j[1] - 4, 100), (j[0] + 4, j[1] + 2, 165)]  # fmt: skip
    out.append(geo.tube("lead", [*s, (j[0], j[1] + 6, j[2] - 14), (j[0], j[1] + 3, j[2])], 3.6, m["cord"], 8, 4))
    # mains cord: the plug stands on its side like the inlet
    ix, iz = o2_rear.IX, o2_rear.IZ
    yi = o2_rear.insert_y(ix, iz) - 5.0
    c = ports.iec_plug(m, 0, 0, yi + 6.2, mat="cord")
    for v in c.data.vertices:
        x, z = v.co.x, v.co.z
        if v.co.y < yi + 9.3:
            x, z = x * 19.6 / 23.5, z * 14.0 / 16.5
        v.co.x, v.co.z = ix - z, iz + x
    c.data.update()
    out.append(c)
    s = [(ix, yi + 64, iz), (ix, yi + 82, iz - 6), (-58, yi + 98, 110), (-40, yi + 106, 30), (-10, yi + 114, 4.4), (60, yi + 126, 4.2), (150, yi + 150, 4.2), (220, yi + 160, 4.2)]
    out.append(geo.tube("lead", s, 3.9, m["cord"], 8, 4))
    return out


def far(m):
    import bpy

    # the colour bake reads metal as black, and here the swatches of the shared sheet carry it: the far version takes them as plain paint
    for k in bpy.data.materials:
        if k.name.endswith("sheet"):
            tree = k.node_tree
            for ln in list(tree.nodes["Principled BSDF"].inputs["Metallic"].links):
                tree.links.remove(ln)
    out = place(o2_case.far(m), AT)
    f = o2_keys.FRONT
    prof = [(f, 1), (f, o2_keys.top(f) - 3), (f + 6, o2_keys.top(f + 6) + 3.5), (62, o2_keys.top(62) + 3.5), (78, o2_keys.top(70)), (88, 20), (88, 1)]
    out += place([geo.loft("f", [geo.yz(prof, x) for x in (-223, 223)], m["gran"])], *KEYS)
    rings = [geo.xy(sgi_input.outline(63 * k, 112 * k), z) for k, z in ((1, 1), (1, 15), (0.86, 28), (0.45, 34))]
    out += place([geo.loft("f", [r[::4] for r in rings], m["gran"])], *MOUSE)
    return out


def build(a, arts):
    m = materials(a)
    skin, door = o2_case.skin(m)
    lid = o2_case.lid(m)
    disk, bay2, av = o2_rear.bays(m, arts)
    module, psu = o2_rear.system_module(m, arts), o2_rear.supply(m, arts)
    av_all = av + o2_rear.side_sockets(m, arts)
    skin.append(o2_case.scoop(m))
    skin += o2_rear.side_signs(m, arts, o2_case.Skin(skin)) + o2_case.marks(m, arts, skin)
    plinth = o2_case.base(m, arts)
    system = plinth + [o2_case.badge(m, arts, plinth)] + o2_case.buttons(m, arts) + o2_case.slot_backs(m) + o2_rear.lock_bar(m, arts) + o2_rear.supply_metal(m)
    system.append(geo.box("fill_rear", (184, 1, 134), (-4.6, 104.5, 11), m["void"], 0))  # behind the joints between the rear plates
    system.append(geo.box("fill_rear", (166, 1, 97), (3.0, 104.5, 145), m["void"], 0))
    # black behind the door's joint, falling back with the rounded top edge
    inner = [geo.Vector((x + math.copysign(2, x), o2_case.front_y(x, z) + 6.5 + 14 * (max(0, z - 262) / 32.5) ** 2, min(z, 290))) for x, z in o2_case.DOOR]
    system.append(geo.loft("fill_door", [inner, [geo.Vector((p.x, p.y + 1.5, p.z)) for p in inner]], m["void"]))
    panels = {"module": module, "psu": psu, "disk": disk, "bay2": bay2, "av": av_all, "lid": lid, "door": door, "skin": skin}
    keyboard = place(o2_keys.keyboard(m, arts), *KEYS)
    mouse = place(sgi_input.mouse(m, arts), *MOUSE)
    cables = leads(m)
    for parts in [system, cables, *panels.values()]:
        place(parts, AT)
    for parts in [system, keyboard, mouse, *panels.values()]:
        cbm.swatch(parts, arts["swatch"], m["sheet"])
    x, y, _z = AT

    def p(name, pivot, move, order):
        return {"of": "system", "parts": panels[name], "pivot": (x + pivot[0], y + pivot[1], pivot[2]), "move": move, "order": order}

    return {
        "groups": {"system": system, "keyboard": keyboard, "mouse": mouse, "cables": cables},
        "ground": paint(m["blue"]), "far": lambda: far(m), "noao": ("cables",), "far_size": 2048,
        "ao_size": {"system": (4096, 4096), "keyboard": (2048, 2048), "mouse": (512, 512)},
        "panels": {
            "panel_system_module": p("module", (43, 115, 126), (0, 130, 0), 1), "panel_psu": p("psu", (-24, 120, 194), (0, 100, 0), 2),
            "panel_disk": p("disk", (-16, 115, 88), (0, 100, 0), 3), "panel_bay2": p("bay2", (-48, 115, 88), (0, 100, 0), 4),
            "panel_av_module": p("av", (-81, 115, 88), (0, 100, 0), 5), "panel_lid": p("lid", (0, 0, 300), (0, 0, 440), 6),
            "panel_door": p("door", (0, -118, 270), (0, -90, 0), 7), "panel_skin": p("skin", (0, 0, 180), (0, 0, 330), 8),
        },
        "bays": {"chassis": ((x - 80, y - 90, 16), (x + 80, y + 95, 240))},
    }  # fmt: skip
