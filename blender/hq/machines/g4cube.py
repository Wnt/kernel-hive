"""Apple Power Mac G4 Cube (M7886, 2000, 450 MHz) with its desk set: power adapter, the two Harman Kardon ball
loudspeakers with their digital amplifier, Apple Pro Keyboard, Apple Pro Mouse and the 15-inch Apple Studio Display (ADC).
A machine without a station: nothing is shown on the screen, which is switched off.
Desk frame: origin at the desk-top centre, front -Y, millimetres.

How it opens (one step, no tools). On the real machine the Cube is stood on its head, the latch in its underside is
pressed so that it swings out as a handle, and the whole core is lifted out of the sleeve:
  1 panel_sleeve   slides up by 260 mm: clear acrylic with the silver box, vent grille and prints in it.
What is left is the core, a cage with the sockets and the handle in its bottom plate; its room is empty.
Display, loudspeakers, amplifier, adapter, keyboard and mouse are closed units, made of named parts all the same.
"""

import commodore as cbm
import geo
import pipeline as pl
import ports

from machines import apple_pro_input as pro
from machines import g4cube_art as ca
from machines import g4cube_audio as au
from machines import g4cube_case as cc
from machines import g4cube_display as sd
from machines import g4cube_live as live
from machines import g4cube_ports as cp
from machines import merge, paint, place
from machines.g4cube_inside import open_art, open_kit

__all__ = ["art", "build", "open_art", "open_kit"]

UNIT = (205, 40, 0)
MON = (-120, -30, 0)
KEYS = (-120, -210, 0)
MOUSE = (180, -235, 0)
SPK = {-1: (-382, -10, 0), 1: (365, -10, 0)}
AMP = (-50, -38, 0)
BRICK = (330, 235, 0)  # its long side lies along x, low voltage lead to the left


def art(a):
    return ca.artwork(a, sd.outline())


def materials(a):
    m = {
        "plate": pl.material("plate", "#ffffff", 0.42, 0.1, tex=f"{a}/g4cube_plate.png", blend=True),
        "sheet": pl.material("sheet", "#ffffff", 0.4, tex=f"{a}/g4cube_sheet.png"),
        # the underside is looked at closely but stands in its own deep shade: no baked shade there
        "sheetn": pl.material("sheetn", "#ffffff", 0.4, tex=f"{a}/g4cube_sheet.png"),
        "steeln": pl.material("steeln", "#c9cccd", 0.26, 0.9),
        "steel": pl.material("steel", "#c9cccd", 0.26, 0.9),
        "decal": pl.material("decal", "#ffffff", 0.3, tex=f"{a}/g4cube_decals.png", blend=True),
        "sclear": pl.material("sclear", "#ffffff", 0.05, tex=f"{a}/g4cube_glass.png", blend=True),
        "clear": pro.clear_material(a),
        "mclear": pro.clear_material(a, far=(0.03, 0.03, 0.035), name="mclear"),
        "prokey": pro.key_material(a),
        "gloss": pl.material("gloss", "#101116", 0.1),
        "bright": pl.material("bright", "#c9cdcf", 0.3),
        "screen": pl.material("screen", "#101113", 0.5),
    }
    for n, c in (ca.SWATCH | pro.SWATCH).items():  # all end up in `sheet`, see cbm.swatch
        if n not in m:
            m[n] = pl.material(n, c, 0.4)
    m["bright"]["noao"] = 1
    for n in ("plate", "sheetn", "steeln"):
        m[n]["noao"] = 1
    m["screen"].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.25  # matt panel
    m["plate"]["far"] = (0.52, 0.57, 0.61)
    m["sclear"].use_backface_culling = True  # its near walls then throw no shadow on the box behind them
    m["print"] = m["sheet"]
    return m


def off(p, q):
    return tuple(a + b for a, b in zip(p, q, strict=True))


def usb_into_display(m, k):
    """Plug in port k of the display; returns the parts and where its cord starts and heads."""
    x, d, v = sd.usb_at(k)
    plug = pro.usb_plug(m)
    for o in plug:
        geo.move(o, (x, d, v))
        sd.lean(o)
        geo.move(o, MON)
    a, b = (off(MON, sd.point(x, d + e, v)) for e in (44, 62))
    return plug, a, b


def cables(m):
    c, out = m["cord"], []
    ux, uy = UNIT[:2]
    # display lead: from the grommet to the ADC socket under the Cube
    out += place(cp.adc_plug(m), UNIT)
    e, f = (off(MON, sd.point(0, sd.BACK + q, sd.CORD_V)) for q in (10, 26))
    ax, ay = ux + cp.ADC[0], uy + cp.ADC[1]
    out.append(geo.tube("adccord", [e, f, (e[0] + 2, e[1] + 34, 80), (e[0] + 12, e[1] + 46, 22), (e[0] + 40, e[1] + 66, 6), (e[0] + 120, e[1] + 104, 4.2), (ax - 74, ay + 96, 4.2), (ax - 22, ay + 78, 4.4),
                                    (ax - 4, ay + 44, 6), (ax, ay + 18, 9.5), (ax, ay + 3, 14.5), (ax, ay, 21)], 4.0, c, 8, 6))  # fmt: skip
    # adapter to the power socket
    out += place(cp.dc_plug(m), UNIT)
    b = off(BRICK, (au.BRICK_DC[1], 0, au.BRICK_DC[2]))
    dx, dy = ux + cp.DC[0], uy + cp.DC[1]
    out.append(geo.tube("dccord", [(b[0] + 1, b[1], b[2]), (b[0] - 14, b[1], b[2] - 3), (b[0] - 34, b[1] - 2, 5), (b[0] - 52, b[1] - 16, 3.2), (dx - 66, dy + 96, 3.2), (dx - 44, dy + 68, 3.3),
                                   (dx - 22, dy + 42, 4.2), (dx - 8, dy + 20, 7.5), (dx - 1.5, dy + 6, 17), (dx, dy, 33)], 3.0, c, 8, 6))  # fmt: skip
    # mains
    x, y, z = off(BRICK, (au.BRICK_AC[1] + 4, 0, au.BRICK_AC[2]))
    s = [(23.0, 15.5, 3, 0), (23.0, 15.5, 3, 12), (25.5, 17.5, 4, 12.4), (25.5, 17.5, 4, 34), (20, 15, 5, 40), (12, 12, 5.5, 46)] + ports.relief(10, 46.2, 62, 4, 8)
    plug = ports.grip("mainsplug", s, m["mains"])
    out.append(geo.move(plug, (x - 4, y, z), (0, 0, -90)))
    out.append(geo.tube("mains", [(x + 56, y, z), (x + 76, y + 1, z - 4), (x + 98, y + 10, 5), (x + 104, y + 44, 3.6), (x + 60, y + 86, 3.6), (x - 10, y + 100, 3.6)], 3.5, m["mains"], 8, 4))
    # keyboard and amplifier to the display's own USB ports
    k = off(KEYS, pro.CORD)
    plug, a, b = usb_into_display(m, 0)
    out += plug
    out.append(geo.tube("kbdcord", [(k[0], k[1] - 2, k[2]), (k[0], k[1] + 10, 8), (k[0] + 30, k[1] + 26, 2.2), (k[0] + 180, k[1] + 34, 2.2), (k[0] + 226, k[1] + 70, 2.2), (k[0] + 214, k[1] + 240, 7),
                                    (b[0] + 34, b[1] + 30, 40), (b[0] + 10, b[1] + 12, 130), b, a], 2.0, c, 6, 7))  # fmt: skip
    p = off(AMP, au.AMP_REAR)
    plug, a, b = usb_into_display(m, 1)
    out += plug
    out.append(geo.tube("ampcord", [(p[0], p[1] - 1, p[2]), (p[0], p[1] + 14, 6), (p[0] + 4, p[1] + 60, 2.2), (p[0] + 20, p[1] + 130, 9), (b[0] + 4, b[1] + 26, 50), (b[0] + 2, b[1] + 10, 130), b, a], 2.0, c, 6, 7))
    for s in (-1, 1):  # amplifier to the loudspeakers
        q = off(SPK[s], au.SPEAKER_CORD)
        y = p[1]
        mid = [(p[0] + s * 24, y + 40, 1.6), (p[0] + s * 110, y + 66, 1.6), (q[0] - s * 90, q[1] + 58, 1.6), (q[0] - s * 26, q[1] + 44, 1.6)]
        if s > 0:
            mid = [(p[0] + 24, y + 34, 1.6), (p[0] + 78, y + 28, 1.6), (p[0] + 120, y - 44, 1.6), (p[0] + 220, y - 104, 1.6), (q[0] - 50, y - 100, 1.6), (q[0] + 56, q[1] - 20, 1.6), (q[0] + 44, q[1] + 26, 1.6)]
        out.append(geo.tube("spkcord", [(p[0] + s * 9, y - 1, p[2]), (p[0] + s * 11, y + 14, 4.5), *mid, (q[0], q[1] + 12, 12), (q[0], q[1], q[2])], 1.5, c, 5, 6))
    # mouse to the keyboard's right-hand port
    px, py, pz = off(KEYS, pro.USB_R)
    plug = pro.usb_plug(m)
    for o in plug:
        geo.move(o, (px + 0.8, py, pz), (0, 0, -90))
    out += plug
    w = off(MOUSE, pro.MOUSE_CORD)
    out.append(geo.tube("mousecord", [(px + 44, py, pz), (px + 58, py + 1, pz - 3), (px + 84, py + 12, 2.0), (w[0] - 6, w[1] + 78, 2.0), (w[0] + 14, w[1] + 46, 2.0), (w[0] + 3, w[1] + 16, 6), (w[0], w[1], w[2])], 1.7, c, 6, 3))
    for o in out:  # the curves dip a little below the desk before they rise
        low = min(v.co.z for v in o.data.vertices)
        if low < -1.2:
            print("[hq] cord below the desk", o.name, round(low, 2))
        for v in o.data.vertices:
            v.co.z = max(v.co.z, 0.0)
    return out


def far_solids(m):
    k = m["liner"]
    import bpy

    cc.bare(bpy.data.objects["sleeve"], UNIT)
    cc.bare(bpy.data.objects["audio"])
    cc.unwire(bpy.data.objects["system"])
    cc.bare(bpy.data.objects["monitor"])
    ob = place(cc.far(m, k), UNIT) + place(sd.far(m, k), MON)
    kb = [geo.hull("f", [(-226, -61, 1), (226, -61, 1), (226, 61, 1), (-226, 61, 1)], [(-224, -59, 23), (224, -59, 23), (224, 59, 25), (-224, 59, 25)], k),
          geo.box("f", (362, 24, 13), (0, 71, 2), k, 0)]  # fmt: skip
    ob += place(kb, KEYS)
    lv = [(0.86, 1), (1.0, 8), (0.94, 20), (0.7, 29), (0.35, 33)]
    ob += place([geo.loft("f", [pro._oval(pro.MW * r, pro.ML * r, z, 12) for r, z in lv], k)], MOUSE)
    for s in SPK:
        ob += place(au.far_speaker(k, s), SPK[s])
    ob += place([geo.box("f", (au.AMP[0], au.AMP[1], au.AMP[2]), (0, 0, 0), k, 0)], AMP)
    ob += place([geo.prism("f", geo.rrect(au.BRICK[0], au.BRICK[2], 18.9, 2, 0, 19.5), "y", 5 - au.BRICK[1] / 2, au.BRICK[1] / 2 - 5, k)], BRICK, -90)
    return ob


def far_clear(m, arts):
    """Acrylic of the far version: one blended mesh over the baked one."""
    x = {"sclear": m["sclear"].copy()}  # the bake turns the machine's own clear material into paint
    x["sclear"].name = "farclear"
    balls = [o for s in SPK for o in place(au.far_ball(x, arts, s), SPK[s])]
    return [geo.join(place(cc.far_sleeve(x, arts), UNIT) + place(sd.far_clear(x, arts), MON) + balls, "farglass")]


def build(a, arts):
    m = materials(a)
    core, shell = cc.core(m, arts), cc.sleeve(m, arts)
    low = [o for o in core if not o.name.startswith(("core_top", "core_post", "sink_", "fill_"))]
    merge(low, [(m["sheet"], m["sheetn"]), (m["steel"], m["steeln"])])
    cbm.swatch(low, arts["swatch"], m["sheetn"])
    parts, glass = sd.display(m, arts)
    keys, rat = pro.keyboard(m, arts, True), pro.mouse(m, arts)
    audio = [o for s in SPK for o in place(au.speaker(m, arts, s), SPK[s])]
    audio = [*place(au.brick(m, arts), BRICK, -90), *audio, *place(au.amplifier(m, arts), AMP)]
    cords = cables(m)
    merge([*cords, *parts], [(m["steel"], m["metal"])])  # small bright bits there do not earn a draw of their own
    for group in (core, shell, parts, keys, rat, audio, cords):
        cbm.swatch(group, arts["swatch"], m["sheet"])
    place([*core, *shell], UNIT)
    place([*parts, glass], MON)
    place(keys, KEYS)
    place(rat, MOUSE)
    caps = [o for o in keys if o.name.startswith(("caps", "k_clear", "k_lamp"))]  # as with the Power Mac G4: the clear tray takes no shade
    keys = [o for o in keys if o not in caps]
    ux, uy = UNIT[:2]
    lo, hi = cc.BAY
    return {
        "controls": live.controls(shell, parts, caps),
        "groups": {"system": core, "sleeve": [], "monitor": parts, "audio": audio, "keyboard": keys, "caps": caps, "mouse": rat, "cables": cords},
        "glass": glass, "ground": paint(m["liner"]), "far": lambda: far_solids(m), "far_extra": lambda: far_clear(m, arts), "far_size": 2048, "noao": ("cables",), "under": 40,
        "ao_size": {"system": (2048, 2048), "sleeve": (1024, 1024), "monitor": (1024, 1024), "audio": (1024, 1024), "keyboard": (1024, 1024), "caps": (2048, 1024), "mouse": (512, 512)},
        "planar": {"caps": ("prokey",)},
        "panels": {"panel_sleeve": {"of": "sleeve", "parts": shell, "pivot": (ux, uy, 57), "move": (0, 0, 260), "order": 1}},
        "bays": {"system": ((lo[0] + ux, lo[1] + uy, lo[2]), (hi[0] + ux, hi[1] + uy, hi[2]))},
    }  # fmt: skip
