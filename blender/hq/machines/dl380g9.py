"""HP ProLiant DL380 Gen9 (8 SFF, 2014) lying on the desk beside an EliteDisplay E232, with keyboard KU-0316 and mouse."""

import geo
import keyboard as kb
import pipeline as pl
import ports
from machines import merge, paint, place
from machines import dl380g9_art as artwork
from machines import dl380g9_art_desk as art_desk
from machines import dl380g9_case as case
from machines import dl380g9_desk as desk
from machines import dl380g9_front as front
from machines import dl380g9_live as live
from machines import dl380g9_monitor as monitor
from machines import dl380g9_rear as rear
from machines.dl380g9_kit import B, F, IO, SEAM, block, cord

AT_UNIT, AT_MON, AT_KEYS, AT_MOUSE = (296, 50, 0), (-290, 90, 0), (-292, -190, 0), (-10, -200, 0)


def art(a):
    out = artwork.artwork(a, (art_desk.labels, art_desk.monitor, art_desk.desk))
    out["ku0316"] = kb.legends(desk.keys(), f"{a}/dl_keys.png", (0, 0, 0), "Nimbus Sans", desk.TOPCUT)
    # `legends` prints on white; these caps are near black with pale ink, so turn the sheet round
    im = artwork.art.Image.open(f"{a}/dl_keys.png").convert("L")
    artwork.art.Image.merge(
        "RGB",
        [
            im.point([round(p + (c - p) * (255 - i) / 255) for i in range(256)])
            for c, p in ((214, 38), (217, 40), (220, 44))
        ],
    ).save(f"{a}/dl_keys.png")
    return out


def materials(a):
    g = {"grain": a}
    m = {
        "galv": pl.material("galv", "#8f9394", 0.4, 0.4, normal=0.025, **g),
        # the plates of the rear wall: as pale as the cover in every photo, though they face away from the light
        "galvrear": pl.material("galvrear", "#bcc1c2", 0.42, 0.25, normal=0.025, **g),
        "steel": pl.material("steel", "#c6c7c8", 0.3, 0.8),
        "satin": pl.material("satin", "#8b8c8f", 0.44, 0.3, normal=0.03, **g),
        "black": pl.material("black", "#151618", 0.46, normal=0.05, **g),
        "dark": pl.material("dark", "#101011", 0.7),
        "decal": pl.material("decal", "#ffffff", 0.45, tex=f"{a}/dl_decals.png", blend=True),
        "print": pl.material("print", "#ffffff", 0.42, tex=f"{a}/dl_print.png"),
        "shell": pl.material("shell", "#25272a", 0.52, normal=0.06, **g),
        "matt": pl.material("matt", "#25272a", 0.66, normal=0.04, **g),  # the mouse
        "silver": pl.material("silver", "#87888b", 0.45, 0.2, normal=0.03, **g),
        "screen": pl.material("screen", "#101114", 0.35),
        "tube": pl.material("tube", "#08090a", 0.3),
        "key": pl.material("key", "#ffffff", 0.5, tex=f"{a}/dl_keys.png"),
        "cable": pl.material("cable", "#1b1c1e", 0.5),
        "strap": pl.material("strap", "#3c3d42", 1.0, normal=0.5, **g),  # hook-and-loop: no shine
    }
    m["gold"] = m["steel"]
    # hollows: no mirror light at a glancing look, or the walls of a black recess shine white
    for n in ("dark", "strap"):
        m[n].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.0
    return m


def server(m, arts):
    by = {k: [] for k in ("case", "media", "blank", "cage", "drives", "panel", "ears", "riser", "ports", "psu", "fill")}
    case.tray(m, arts, by["case"], by["fill"])
    case.front_plate(m, arts, by["case"])
    front.front(m, arts, by)
    rear.rear(m | {"galv": m["galvrear"]}, arts, by)
    return [o for k in by for o in by[k]], case.cover(m, arts)


def usb_plug(m, arts, cord):
    """USB A plug looking to +Y: the shell's visible root, moulded grip with a step, relief."""
    s = [(15.6, 7.6, 1.6, 2.2), (16, 8, 1.8, 3.2), (16, 8, 1.8, 20), (14.6, 7.6, 1.8, 22), (11, 7, 2.4, 27)]
    s += ports.relief(cord + 2.8, 27.2, 38, 2, cord + 1.2)
    return [ports.grip("uplug", s, m["cable"]), geo.box("unose", (12, 3, 4.6), (0, 1.0, -2.3), m["steel"], 0.2, 1)]


def cables(m, arts):
    c, ux, uy, back = m["cable"], AT_UNIT[0], AT_UNIT[1], AT_UNIT[1] + IO
    vx, vz = ux - 43.6, 10.5
    mx, my, mz = monitor.vga_at()
    mx, my = mx + AT_MON[0], my + AT_MON[1]
    kx, kz = ux + 108.8, 5.5
    fx, fy, fz = ux - 186.8, uy + F, 55.4
    out = [
        cord("vcable", [(vx, back + 38, vz), (vx, back + 60, vz - 1), (vx - 20, back + 92, 5), (vx - 120, back + 84, 4), (0, back - 20, 4),
                            (-130, 306, 4), (-222, 276, 5), (AT_MON[0] + 18, AT_MON[1] + 134, 22),
                            (AT_MON[0] + 1, AT_MON[1] + 82, 53), (AT_MON[0] - 10, AT_MON[1] + 44, 80),
                            (mx + 5, my + 5, 120), (mx, my + 1, mz - 40)], 3.6, c, 10),
        cord("kcable", [(AT_KEYS[0], AT_KEYS[1] + desk.KY1 + 6, 12), (AT_KEYS[0], AT_KEYS[1] + desk.KY1 + 22, 6), (AT_KEYS[0] + 50, -92, 2.2), (-150, -66, 2.2),
                            (-60, 0, 2.2), (-20, 160, 2.2), (-6, 330, 2.2), (70, back + 90, 2.2), (260, back + 118, 2.2), (kx - 20, back + 104, 2.6),
                            (kx, back + 74, 4), (kx, back + 40, kz)], 2.0, c, 8),
        cord("mcable", [(AT_MOUSE[0] + 4.3, AT_MOUSE[1] + desk.ML + 4, 9.5), (AT_MOUSE[0] + 3, -112, 4), (-24, -62, 1.8), (-22, -14, 1.8), (6, 2, 1.8), (30, -28, 1.8), (38, -90, 1.8), (38, -180, 1.8), (40, -290, 1.8),
                            (62, -372, 1.8), (92, -388, 9), (fx, fy - 82, 38), (fx, fy - 56, fz - 1),
                            (fx, fy - 38, fz)], 1.7, c, 8),
    ]  # fmt: skip
    out += place(usb_plug(m, arts, 4.0), (kx, back, kz))
    out += [geo.move(geo.move(o, rot=(0, 0, 180)), (fx, fy, fz)) for o in usb_plug(m, arts, 3.4)]

    # VGA plugs: blue mouldings with their thumbscrews
    def vga():
        return ports.dsub_plug(m, 0, 0, 0, 31, 13.6, 27, "cable", 24.99, 7.2, 2.6, 8)

    out += place(vga(), (vx, back, vz))
    lean = [geo.move(o, rot=(-90 + monitor.LEAN, 0, 0)) for o in vga()]
    return out + place(lean, (mx, my, mz))


def build(a, arts):
    m = materials(a)
    unit, lid = server(m, arts)
    place([*unit, *lid], AT_UNIT)
    mon, glass = monitor.monitor(m, arts)
    place([*mon, glass], AT_MON)
    keys = place(desk.keyboard(m, arts), AT_KEYS)
    mouse = place(desk.mouse(m, arts), AT_MOUSE, -4)
    cords = cables(m, arts)
    merge(lid, [(m["black"], m["dark"]), (m["steel"], m["galv"])])
    merge(mon, [(m["steel"], m["silver"])])

    def far():
        x = [
            block("f", -216, 216, F + 1, B - 2, 0, 86.2, m["galv"]),
            block("f", -222.7, 222.7, F + 2, B - 1, 70, 86.4, m["galv"]),
        ]
        x += [block("f", s * 216, s * 241.3, F - 26, F + 3, 0.4, 87.3, m["satin"]) for s in (-1, 1)]
        x.append(block("f", -215, 215, F, F + 2, 3, 84, m["black"]))
        x.append(block("f", -139, 200, B - 3, B - 1, 21, 80, m["satin"]))
        k, mo = desk.far_desk(m)
        return [
            *place(x, AT_UNIT),
            *place(monitor.far_monitor(m), AT_MON),
            *place(k, AT_KEYS),
            *place(mo, AT_MOUSE, -4),
        ]

    ux, uy = AT_UNIT[:2]
    groups = {"system": unit, "monitor": mon, "keyboard": keys, "mouse": mouse, "cables": cords}
    return {
        "groups": groups,
        "controls": live.controls(groups, live.LAMPS, live.PARTS),
        "glass": glass,
        "ground": paint(m["galv"]),
        "far": far,
        "noao": ("cables",),
        "ao_size": {"mouse": (1024, 1024), "keyboard": (2048, 1024)},
        "planar": {"keyboard": ("key",), "mouse": ("matt",)},
        "far_size": 2048,
        "panels": {
            "panel_cover": {"of": "system", "parts": lid, "pivot": (ux, uy, 86), "move": (0, 20, 180), "order": 1}
        },
        "bays": {"system": ((ux - 212, uy + SEAM + 10, 4), (ux + 212, uy + B - 92, 70))},
    }


from machines.dl380g9_open import open_art, open_kit  # noqa: E402, F401
