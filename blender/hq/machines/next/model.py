"""NeXTstation Color N1200 desk set for the station nextstep: the slab, the 17-inch colour display N4001
standing on it, the Sound Box N4004, the keyboard and mouse that came before ADB, and their cords.
Desk frame: origin at the desk-top centre, front -Y, millimetres. Every item's source: sources.md.

How it comes apart, in this order:
  1 panel_leads   all cords of the rear are unplugged and drawn back 250 mm
  1 panel_monitor the display with its foot and its picture is lifted off the slab, 480 mm
  2 panel_screw   the single cross-head screw in the middle of the rear vents comes out backwards, 40 mm
  3 panel_lid     the magnesium lid, with its ribbed front and side walls, swings up 62 degrees about its
                  lower front edge, where tabs of the tray hook into it, and is lifted off, 60 mm
"""

import sys

import commodore as cbm
import geo
import panels
import pipeline as pl
from commodore_live import named

from machines import paint, place
from machines.next import (
    art as next_art, bits as next_bits, kbd as next_kbd, monitor as next_monitor, slab as next_slab, sound as next_sound
)
from machines.next.inside import open_art, open_kit

__all__ = ["art", "build", "open_art", "open_kit"]

SLAB = (0, -150, 0)
MON = (0, -118, next_slab.H + 0.2)
SOUND = (-306, -136, 0)
KEYS = (0, -292, 0)
MOUSE = (292, -306, 0)
UP = 480.0  # clear of the lid as it swings


def art(a):
    return next_art.artwork(a)


def materials(a):
    m = {
        "case": pl.material("case", "#25262a", 0.6, normal=0.18, grain=a),
        "shell": pl.material("shell", "#303236", 0.6, normal=0.18, grain=a),  # the display is a shade lighter
        "matt": pl.material("matt", "#1b1c20", 0.9, normal=0.12, grain=a),  # Sound Box
        "cable": pl.material("cable", "#1c1d1f", 0.5),
        "steel": pl.material("steel", "#b9b8b2", 0.34, 0.9),
        "key": pl.material("key", "#ffffff", 0.5, tex=f"{a}/next_keys.png"),
        "decal": pl.material("decal", "#ffffff", 0.85, tex=f"{a}/next_decals.png", blend=True),
        "plate": pl.material("plate", "#ffffff", 0.8, tex=f"{a}/next_plates.png"),
        "screen": pl.material("screen", "#2b3231", 0.1),
        "tube": pl.material("tube", "#2b3231", 0.1),
    }
    m["print"] = m["gloss"] = m["plate"]
    for n, c in next_art.SWATCH.items():  # all end up in `plate`, see commodore.swatch
        m[n] = pl.material(n, c, 0.5)
    for n, v in (("matt", 0.15), ("plate", 0.12), ("decal", 0.1)):  # flat black: the sheen would turn it grey
        m[n].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = v
    return m


def at(spot, p):
    return tuple(a + b for a, b in zip(spot, p, strict=True))


def cables(m, arts):
    """Cords as in the rear photographs: the slab's 13W3 plug feeds the display and the Sound Box, the
    keyboard hangs on the Sound Box, the mouse on the keyboard; each ends in a plug in its own socket.
    Returns (cords behind the machine, cords on the desk)."""
    m = {**m, "plugb": m["cable"]}
    b, out, desk, c = next_bits, [], [], m["cable"]
    rear = next_slab.D - next_slab.PANEL
    # 13W3 plug with two cords
    p, ends = b.dplug(m, arts, SLAB[0] + next_slab.MON, next_slab.ROW, SLAB[1] + rear, 52, cords=(-9.5, 9.5), cord=7.0, nose=(38.9, 8.3))
    out += p
    (sx, sy, sz), (dx, dy, dz) = ends
    vx, vz, vy = MON[0] + next_monitor.VID_X, MON[2] + next_monitor.VID_Z, MON[1] + next_monitor.BACK - 3.4
    p, ((vx, vy, vz),) = b.dplug(m, arts, vx, vz, vy, 52, cord=7.4, nose=(38.9, 8.3))
    out += p
    f0, f1 = (96, 392, 13), (128, 404, 13)
    out.append(geo.tube("video", [(dx, dy - 4, dz), (dx, dy + 8, dz), (dx + 14, dy + 44, 8), (60, 368, 7), f0, f1, (160, 418, 7), (182, 448, 24), (160, 470, 80), (100, 462, 150), (vx + 34, vy + 46, vz + 2), (vx + 4, vy + 24, vz + 2), (vx, vy, vz), (vx, vy - 6, vz)], 3.7, c, 7, 5))
    out.append(b.ferrite(m, f0, f1))
    # to the Sound Box
    y = SOUND[1] + next_sound.Y1 - 4.4
    p, ((qx, qy, qz),) = b.dplug(m, arts, SOUND[0] + next_sound.COMP, next_sound.ROW, y, 43.5, screws=38.5, cord=6.6, nose=(30.4, 8.3))
    out += p
    g0, g1 = (-226, 262, 11.4), (-254, 244, 11.4)
    out.append(geo.tube("lead", [(sx, sy - 4, sz), (sx, sy + 8, sz), (sx - 20, sy + 40, 8), (sx - 90, sy + 62, 5), (-150, 304, 5), g0, g1, (-292, 210, 5), (qx + 2, 150, 5), (qx, qy + 34, qz - 5), (qx, qy, qz), (qx, qy - 6, qz)], 3.3, c, 7, 5))
    out.append(b.ferrite(m, g0, g1))
    # keyboard: plug at the Sound Box, a loop, the coil along the slab, a straight end to the boot
    p, (kx, ky, kz) = b.din(m, SOUND[0] + next_sound.KEYS, next_sound.ROW, SOUND[1] + next_sound.Y1 - 2.4)
    desk += p
    big, xc = 5.8, -213.5
    z = big + 2.7 + 0.1
    bx, by, bz = at(KEYS, next_kbd.tipped(next_kbd.CORD_X, next_kbd.CD / 2 + 17, 13.6))
    before = [(kx, ky - 4, kz), (kx, ky + 8, kz), (kx + 6, ky + 50, 9), (kx + 34, ky + 84, 3), (kx + 84, ky + 88, 2.6), (xc - 4, 32, 2.8), (xc + 5, 4, 2.8)]
    axis = [(xc, -10, z), (xc, -70, z), (xc + 0.5, -128, z), (xc + 13, -170, z), (xc + 46, -190, z)]
    after = [(xc + 53, -200, 2.8), (xc + 76, -200, 2.8), (-96, -188, 2.8), (-44, -176, 3.4), (bx - 10, by + 14, bz - 8), (bx, by + 5, bz - 1), (bx, by - 5, bz)]
    desk.append(b.coiled(m, before, axis, after, big, 2.7, 5.9))
    # mouse
    mx, my, mz = at(KEYS, next_kbd.tipped(next_kbd.PORT_X, next_kbd.CD / 2 - 1.4, 13.6))
    p, (ex, ey, ez) = b.din(m, 0, 0, 0, 3.6)
    for o in p:
        geo.move(o, (mx, my - 2, mz - 0.2), (next_kbd.RISE, 0, 0))
    desk += p
    ey, ez = my + 28.6, mz + 2.7
    tail = at(MOUSE, (0, next_kbd.ML / 2 + 12.6, 9.0))
    desk.append(geo.tube("mcord", [(ex + mx, ey - 5, ez - 0.4), (mx + 1, ey + 5, ez - 1), (mx + 12, ey + 16, ez - 10), (mx + 50, ey + 20, 3), (150, -176, 1.9), (232, -186, 1.9), (tail[0] - 14, tail[1] + 32, 2.6), (tail[0], tail[1] + 8, 8), (tail[0], tail[1] - 4, 9)], 1.8, c, 6, 5))
    # mains cords, leaving over the rear edge of the desk
    ix, iz = next_slab.IEC, next_slab.IEC_Z
    p, (x, y, z) = b.mains(m, ix, iz, SLAB[1] + next_slab.D)
    out += p
    out.append(geo.tube("mains", [(x, y - 4, z), (x, y + 10, z - 2), (x - 4, y + 44, 14), (x - 8, y + 84, 4), (x - 12, 420, 3.9), (x - 14, 450, 8), (x - 14, 462, 11)], 3.8, c, 7, 5))
    out += b.wall_plug(m, x - 14, 460, 11)
    ix, iz = MON[0] + next_monitor.IEC_X, MON[2] + next_monitor.IEC_Z
    p, (x, y, z) = b.mains(m, ix, iz, MON[1] + next_monitor.BACK - 1)
    out += p
    out.append(geo.tube("mains", [(x, y - 4, z), (x + 1, y + 10, z - 3), (x + 8, y + 36, z - 40), (x + 22, y + 48, 60), (x + 42, y + 60, 10), (x + 56, y + 88, 3.9), (x + 60, 450, 8), (x + 60, 462, 11)], 3.8, c, 7, 5))
    out += b.wall_plug(m, x + 60, 460, 11)
    return out, desk


SHEEN, LIFT, VENT = 0.15, 0.014, 0.4


def covered(far, size, test):
    """Pixels of the far sheet that belong to the triangles whose centre passes `test`, 3 px of margin included."""
    import numpy as np

    yy, xx = np.mgrid[0:size, 0:size] + 0.5
    out, uv, me = np.zeros((size, size), bool), far.data.uv_layers["ao"].data, far.data
    me.calc_loop_triangles()
    for t in me.loop_triangles:
        if not test(sum((me.vertices[v].co for v in t.vertices), geo.Vector()) / 3):
            continue
        p = [np.array(uv[i].uv) * size for i in t.loops]
        near = []
        for a, b in ((p[0], p[1]), (p[1], p[2]), (p[2], p[0])):
            near.append(((b[0] - a[0]) * (yy - a[1]) - (b[1] - a[1]) * (xx - a[0])) / max(np.linalg.norm(b - a), 1e-6))
        lo, hi = np.min(p, 0) - 3, np.max(p, 0) + 3
        here = (xx > lo[0]) & (xx < hi[0]) & (yy > lo[1]) & (yy < hi[1])
        out |= here & ((np.min(near, 0) > -3) | (np.max(near, 0) < 3))
    return out


def even_far():
    """The far version has one material for all, but the Sound Box is dull and the rest has a soft sheen. So the
    far material gets the dull paint's reflection, and everything but the box a touch of lightness instead.
    The bright metal deep behind the display's vents is darkened: seen aslant, the ribs hide most of it."""
    import bpy
    import numpy as np

    plain = pl.bake_far

    def bake(highs, far, art_dir, size=1024):
        far = plain(highs, far, art_dir, size)
        far.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = SHEEN
        img = bpy.data.images["far_color"]
        px = pl.pixels(img)
        box = covered(far, size, lambda c: c.x < -228.6 and c.y > -160)
        vents = covered(far, size, lambda c: c.z > MON[2] + 40 and c.y > MON[1] + 60)
        c = px[..., :3]
        shade = pl.pixels(bpy.data.images["far_AO"])[..., 0]
        vents &= (shade < 0.75) & (c[..., 0] > 1.05 * c[..., 2]) & (c[..., 0] > 0.25)
        lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
        lin = lin * np.where(vents, VENT, 1)[..., None] + LIFT * ~(box | vents)[..., None]
        px[..., :3] = np.clip(np.where(lin <= 0.0031308, lin * 12.92, 1.055 * np.maximum(lin, 1e-6) ** (1 / 2.4) - 0.055), 0, 1)
        img.pixels.foreach_set(px.astype("f4").ravel())
        img.save()
        return far

    pl.bake_far = bake


def far_parts(m):
    even_far()
    k = m["case"]  # each in its own paint: the bake may take it for the ground behind a print
    out = place(next_slab.far(k), SLAB) + place(next_monitor.far(m["shell"]), MON) + place(next_sound.far(m["matt"]), SOUND)
    return out + place(next_kbd.far(k), KEYS) + place(next_kbd.far_mouse(k), MOUSE)


def build(a, arts):
    m = materials(a)
    lid, screw = next_slab.lid(m, arts) + next_slab.lips(m), next_slab.screw(m, arts)
    body = next_slab.tray(m, arts) + next_slab.port_row(m, arts) + next_slab.prints(m, arts) + next_slab.fills(m)
    mon, glass = next_monitor.monitor({**m, "case": m["shell"]}, arts)
    box = next_sound.sound_box({**m, "case": m["matt"]}, arts)
    keys, mouse = next_kbd.keyboard(m, arts), next_kbd.mouse(m, arts)
    leads, cords = cables(m, arts)
    for group in (lid, screw, body, mon, box, keys, mouse, leads, cords):
        cbm.swatch(group, arts["swatch"], m["plate"])
    place([*lid, *screw, *body], SLAB)
    place([*mon, glass], MON)
    place(box, SOUND)
    place(keys, KEYS)
    place(mouse, MOUSE)
    x, y = SLAB[0], SLAB[1]
    if "--case" in sys.argv:  # the picture rides with the display
        glass["group"], glass["order"], glass["deg"] = "monitor", 1, 0.0
        glass["axis"], glass["move"] = panels.gl((1, 0, 0)), panels.gl((0, 0, UP), 0.001)
    return {
        # one lamp in two windows: both Shift keys show the Alpha Lock together. The slab and the display have no lamp
        "controls": {"lamp_caps": {"of": "keyboard", "parts": named(keys, "shiftlamp"), "at": at(KEYS, (0, 0, 20)), "on": "#4dff6a"}},
        "groups": {"system": body, "monitor": [], "soundbox": box, "keyboard": keys, "mouse": mouse, "cables": cords},
        "glass": glass, "ground": paint(m["case"]), "far": lambda: far_parts(m), "noao": (), "far_size": 1536,
        "ao_size": {"system": (2048, 2048), "monitor": (2048, 2048), "soundbox": (1024, 1024), "keyboard": (2048, 1024), "mouse": (512, 512), "cables": (512, 512)},
        "planar": {"keyboard": ("key",)},
        "panels": {
            "panel_leads": {"of": "cables", "parts": leads, "pivot": (0, 0, 0), "move": (0, 250, 0), "order": 1},
            "panel_monitor": {"of": "monitor", "parts": mon, "pivot": (0, 0, 0), "move": (0, 0, UP), "order": 1},
            "panel_screw": {"of": "system", "parts": screw, "pivot": (x + next_slab.SCREW, y + next_slab.D, 42.6), "move": (0, 40, 0), "order": 2},
            "panel_lid": {"of": "system", "parts": lid, "pivot": (x, y + 10, next_slab.RIM), "axis": (1, 0, 0), "deg": 62, "move": (0, -20, 60), "order": 3},
        },
        "bays": {"system": ((x - 92, y + 16, 6), (x + 178, y + next_slab.D - 24, 60))},
    }  # fmt: skip
