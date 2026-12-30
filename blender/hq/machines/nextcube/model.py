"""NeXTcube N1000A desk set for the station nextstep: the cube with its NeXTdimension colour board, optical drive
and 1.4 GB disk, the 21-inch colour display N4005, the Sound Box N4004, and the keyboard and mouse of that time.
Desk frame: origin at the desk-top centre, front -Y, millimetres. Every item's source: sources.md."""

import commodore as cbm
import geo
import pipeline as pl
from commodore_live import named

from machines import paint, place
from machines.next import bits as next_bits, kbd as next_kbd, sound as next_sound
from machines.nextcube import art as nextcube_art, case as nextcube_case, monitor as nextcube_monitor
from machines.next.model import covered, LIFT, SHEEN

MON = (-82, -140, 0)
CUBE = (336, -60, 0)
SOUND = (-411, -132, 0)
KEYS = (-82, -292, 0)
MOUSE = (212, -306, 0)


def art(a):
    return nextcube_art.artwork(a)


def materials(a):
    m = {
        "case": pl.material("case", "#25262a", 0.56, normal=0.16, grain=a),
        "shell": pl.material("shell", "#2b2d32", 0.6, normal=0.2, grain=a),
        "matt": pl.material("matt", "#1b1c20", 0.9, normal=0.12, grain=a),
        "cable": pl.material("cable", "#1c1d1f", 0.5),
        "steel": pl.material("steel", "#b9b8b2", 0.34, 0.9),
        "key": pl.material("key", "#ffffff", 0.5, tex=f"{a}/next_keys.png"),
        "decal": pl.material("decal", "#ffffff", 0.85, tex=f"{a}/nextcube_decals.png", blend=True),
        "plate": pl.material("plate", "#ffffff", 0.8, tex=f"{a}/nextcube_plates.png"),
        "screen": pl.material("screen", "#2b3231", 0.1),
        "tube": pl.material("tube", "#2b3231", 0.1),
    }
    m["print"] = m["gloss"] = m["plate"]
    for n, c in nextcube_art.SWATCH.items():  # all end up in `plate`, see commodore.swatch
        m[n] = pl.material(n, c, 0.5)
    for n, v in (("matt", 0.15), ("plate", 0.12), ("decal", 0.1)):
        m[n].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = v
    return m


def at(spot, p):
    return tuple(a + b for a, b in zip(spot, p, strict=True))


def turned_plug(m, arts, x, z, y, w, **kw):
    """A D plug standing on end, for the upright sockets of the cube."""
    p, ends = next_bits.dplug(m, arts, 0, 0, 0, w, **kw)
    for o in p:
        geo.move(o, (x, y, z), (0, 90, 0))
    return p, [(x + ez, y + ey, z - ex) for ex, ey, ez in ends]


def cables(m, arts):
    """13W3 cord from the NeXTdimension to the display, the 19-way cord from the CPU board to the Sound Box, the
    keyboard on the Sound Box, the mouse on the keyboard, two mains cords. (behind the machines, on the desk)."""
    m = {**m, "plugb": m["cable"]}
    b, c, mon, cube, out, desk = next_bits, m["cable"], nextcube_monitor, nextcube_case, [], []
    ry = CUBE[1] + cube.STRIP + 1.0
    # picture
    p, ((x, y, z),) = turned_plug(m, arts, CUBE[0] + cube.ND_X - 1.6, cube.rz(1235), ry, 52, cord=8.4, nose=(38.9, 8.3))
    out += p
    vx, vy, vz = MON[0] + mon.VID, MON[1] + mon.BACK - mon.POCKET[4] + 1.2, mon.VID_Z
    p, ((ex, ey, ez),) = b.dplug(m, arts, vx, vz, vy, 52, cord=8.4, nose=(38.9, 8.3))
    out += p
    f0, f1 = (206, 380, 13), (174, 386, 13)
    out.append(geo.tube("video", [(x, y - 4, z), (x, y + 8, z), (x - 4, y + 40, z - 22), (x - 40, y + 62, 12), (300, 366, 5), f0, f1, (120, 390, 6), (50, 397, 7), (14, 401, 22), (-20, 404, 64), (ex + 22, ey + 34, 150), (ex + 5, ey + 20, ez - 12), (ex, ey, ez), (ex, ey - 6, ez)], 4.2, c, 8, 5))
    out.append(b.ferrite(m, f0, f1, 11.0))
    # sound
    p, ((x, y, z),) = turned_plug(m, arts, CUBE[0] + cube.CPU_X - 0.6, cube.rz(1260), ry, 43.5, screws=38.5, cord=6.6, nose=(30.4, 8.3))
    out += p
    sy = SOUND[1] + next_sound.Y1 - 4.4
    p, ((qx, qy, qz),) = b.dplug(m, arts, SOUND[0] + next_sound.COMP, next_sound.ROW, sy, 43.5, screws=38.5, cord=6.6, nose=(30.4, 8.3))
    out += p
    out.append(geo.tube("lead", [(x, y - 4, z), (x, y + 8, z), (x - 6, y + 34, z - 22), (x - 40, y + 44, 6), (120, 346, 4), (-60, 356, 4), (-250, 340, 4), (-370, 250, 4), (qx - 6, 130, 4), (qx - 2, qy + 36, 10.5), (qx, qy + 4, qz), (qx, qy - 6, qz)], 3.3, c, 7, 6))
    # keyboard: plug at the Sound Box, the coil beside the box under the display, a straight end to the boot
    p, (kx, ky, kz) = b.din(m, SOUND[0] + next_sound.KEYS, next_sound.ROW, SOUND[1] + next_sound.Y1 - 2.4)
    desk += p
    big, xc = 5.8, SOUND[0] + next_sound.W / 2 + 14
    z = big + 2.7 + 0.1
    bx, by, bz = at(KEYS, next_kbd.tipped(next_kbd.CORD_X, next_kbd.CD / 2 + 17, 13.6))
    before = [(kx, ky - 4, kz), (kx, ky + 8, kz), (kx + 6, ky + 46, 9), (kx + 40, ky + 82, 3), (kx + 90, ky + 84, 2.6), (xc - 4, 30, 2.8), (xc + 5, 4, 2.8)]
    axis = [(xc, -10, z), (xc, -70, z), (xc + 0.5, -128, z), (xc + 13, -170, z), (xc + 46, -190, z)]
    after = [(xc + 53, -200, 2.8), (xc + 80, -200, 2.8), (KEYS[0] - 96, -188, 2.8), (KEYS[0] - 44, -176, 3.4), (bx - 10, by + 14, bz - 8), (bx, by + 5, bz - 1), (bx, by - 5, bz)]
    desk.append(b.coiled(m, before, axis, after, big, 2.7, 5.9))
    # mouse
    mx, my, mz = at(KEYS, next_kbd.tipped(next_kbd.PORT_X, next_kbd.CD / 2 - 1.4, 13.6))
    p, (ex, ey, ez) = b.din(m, 0, 0, 0, 3.6)
    for o in p:
        geo.move(o, (mx, my - 2, mz - 0.2), (next_kbd.RISE, 0, 0))
    desk += p
    ey, ez = my + 28.6, mz + 2.7
    tx, ty, tz = at(MOUSE, (0, next_kbd.ML / 2 + 12.6, 9.0))
    desk.append(geo.tube("mcord", [(ex + mx, ey - 5, ez - 0.4), (mx + 1, ey + 5, ez - 1), (mx + 12, ey + 16, ez - 10), (mx + 50, ey + 20, 3), (tx - 142, -176, 1.9), (tx - 60, -186, 1.9), (tx - 14, ty + 32, 2.6), (tx, ty + 8, 8), (tx, ty - 4, 9)], 1.8, c, 6, 5))
    # mains cords: both plugs lie behind the cube
    ix, iz = CUBE[0] + cube.rx(753.5), cube.rz(1298.5)
    p, (x, y, z) = b.mains(m, ix, iz, CUBE[1] + cube.S - cube.COVER - 3)
    out += p
    out.append(geo.tube("mains", [(x, y - 4, z), (x, y + 10, z - 2), (x + 3, y + 34, 15), (x + 24, y + 52, 4), (x + 70, y + 44, 3.9), (430, 322, 4), (446, 332, 9), (446, 344, 11)], 3.8, c, 7, 5))
    out += b.wall_plug(m, 446, 342, 11)
    ix, iz = MON[0] + mon.IEC, mon.IEC_Z
    p, _ = b.mains(m, 0, 0, 0)
    my = MON[1] + mon.BACK - 2
    for o in p:
        out.append(geo.move(o, (ix, my, iz), (0, 90, 0)))
    y = my + 48.6
    out.append(geo.tube("mains", [(ix, y - 4, iz), (ix + 1, y + 3, iz - 6), (ix + 8, y + 7, iz - 50), (ix + 20, y + 4, 60), (ix + 44, y - 4, 10), (120, 402, 3.9), (300, 404, 3.9), (372, 372, 3.9), (398, 338, 5), (404, 342, 10), (404, 350, 11)], 3.8, c, 7, 5))
    out += b.wall_plug(m, 404, 348, 11)
    return out, desk


def even_far():
    """The far version has one material for all, but the Sound Box is dull and the rest has a soft sheen: the far material gets
    the dull paint's reflection, and everything but the box a touch of lightness instead."""
    import bpy
    import numpy as np

    plain = pl.bake_far

    def bake(highs, far, art_dir, size=1024):
        far = plain(highs, far, art_dir, size)
        far.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = SHEEN
        img = bpy.data.images["far_color"]
        px = pl.pixels(img)
        box = covered(far, size, lambda c: c.x < SOUND[0] + next_sound.W / 2 + 1 and c.y > SOUND[1] - 20)
        c = px[..., :3]
        lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4) + LIFT * ~box[..., None]
        px[..., :3] = np.clip(np.where(lin <= 0.0031308, lin * 12.92, 1.055 * np.maximum(lin, 1e-6) ** (1 / 2.4) - 0.055), 0, 1)
        img.pixels.foreach_set(px.astype("f4").ravel())
        img.save()
        return far

    pl.bake_far = bake


def far_parts(m):
    even_far()
    k = m["case"]
    out = place(nextcube_case.far(k), CUBE) + place(nextcube_monitor.far(m["shell"]), MON) + place(next_sound.far(m["matt"]), SOUND)
    return out + place(next_kbd.far(k), KEYS) + place(next_kbd.far_mouse(k), MOUSE)


def build(a, arts):
    m = materials(a)
    body = nextcube_case.system(m, arts)
    mon, glass = nextcube_monitor.monitor({**m, "case": m["shell"]}, arts)
    box = next_sound.sound_box({**m, "case": m["matt"]}, arts)
    keys, mouse = next_kbd.keyboard(m, arts), next_kbd.mouse(m, arts)
    leads, cords = cables(m, arts)
    cords = [*leads, *cords]
    for group in (body, mon, box, keys, mouse, cords):
        cbm.swatch(group, arts["swatch"], m["plate"])
    place(body, CUBE)
    place([*mon, glass], MON)
    place(box, SOUND)
    place(keys, KEYS)
    place(mouse, MOUSE)
    return {
        # one lamp in two windows: both Shift keys show the Alpha Lock. The cube shows no lamp and its display has none
        "controls": {"lamp_caps": {"of": "keyboard", "parts": named(keys, "shiftlamp"), "at": at(KEYS, (0, 0, 20)), "on": "#4dff6a"}},
        "groups": {"system": body, "monitor": mon, "soundbox": box, "keyboard": keys, "mouse": mouse, "cables": cords},
        "leads": leads, "glass": glass, "ground": paint(m["case"]), "far": lambda: far_parts(m), "noao": (), "far_size": 1536,
        "ao_size": {"system": (2048, 2048), "monitor": (2048, 2048), "soundbox": (1024, 1024), "keyboard": (2048, 1024), "mouse": (512, 512), "cables": (512, 512)},
        "planar": {"keyboard": ("key",)},
    }  # fmt: skip


from machines.nextcube.open import open_art, open_kit  # noqa: E402, F401
