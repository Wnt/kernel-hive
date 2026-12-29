"""HP Integrity rx2660 (two Itanium 2 processors, 2006) lying flat on the desk, with HP's 19-inch L1950g monitor, KU-0316 USB keyboard
and USB optical mouse. Desk frame: origin at the desk-top centre, front -Y, mm.

Monitor, keyboard and mouse are those of the dc5800 set, imported and not copied; the mouse was sold with either plug and has the USB one here.
How the shut model opens: `panel_cover`, the top cover, slides back and comes off upwards. The rest is in rx2660_open.
"""

import commodore as cbm
import geo
import pipeline as pl
import ports

from machines import dc5800 as desk
from machines import dc5800_kbd as kbd
from machines import dc5800_lcd as lcd
from machines import dc5800_mouse as mice
from machines import merge, paint, place
from machines import rx2660_art as artwork
from machines import rx2660_case as case
from machines import rx2660_front as front
from machines import rx2660_live as live
from machines import rx2660_rear as rear
from machines.mon_l1950g import drop_empty
from machines.rx2660_kit import B, EAR, F, H, HALF, LOW, SEAM, block

UNIT, MON, KEYS, MOUSE = (284, 40, 0), (-284, 30, 0), (-284, -200, 0), (-10, -206, 0)


def art(a):
    return artwork.artwork(a) | {"desk": desk.art(a)}


def materials(a):
    g = {"grain": a}
    m = {
        "galv": pl.material("rxgalv", "#8d8f8d", 0.42, 0.4, normal=0.025, **g),
        "galvrear": pl.material("rxgalvrear", "#b9bab2", 0.42, 0.3, normal=0.025, **g),
        "steel": pl.material("rxsteel", "#c6c7c6", 0.3, 0.8),
        "bezel": pl.material("rxbezel", "#5a5951", 0.5, normal=0.1, **g),
        "black": pl.material("rxblack", "#17181a", 0.42, normal=0.05, **g),
        "dark": pl.material("rxdark", "#0e0e0f", 0.7),
        "decal": pl.material("rxdecal", "#ffffff", 0.45, tex=f"{a}/rx_decals.png", blend=True),
        "print": pl.material("rxprint", "#ffffff", 0.42, tex=f"{a}/rx_print.png"),
    }
    m["gold"] = m["steel"]
    m["dark"].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.0
    return m


def server(m, arts):
    """({part of the server: objects}, the top cover)."""
    by = {k: [] for k in ("case", "bezel", "dvd", "cage", "drives", "ears", "ports", "blank", "psu", "slots", "fill")}
    case.tray(m, arts, by["case"], by["fill"])
    case.front_strip(m, arts, by["case"])
    front.front(m, arts, by)
    at_rear = {**by, "cage": by["slots"]}
    rear.rear(m, arts, at_rear)
    return by, case.cover(m, arts)


def lead(name, pts, rad, mat):
    """The dc5800's cord with its corners rounded first, so that no bend shows as a kink."""
    for _ in range(2):
        cut = [pts[0], pts[1]]  # the straight end in the plug stays
        for p, q in zip(pts[1:-2], pts[2:-1], strict=True):
            cut += [tuple(a * (1 - t) + b * t for a, b in zip(p, q, strict=True)) for t in (0.25, 0.75)]
        pts = [*cut, *pts[-2:]]
    return desk.lead(name, pts, rad, mat, 8, 11)


def cables(d, arts):
    ux, uy = UNIT[0], UNIT[1] + B
    c = d["cord"]
    out = []

    def usb(px, pz):
        return front_turn(kbd.plug(d, arts), px, pz, uy + 1.4)

    # keyboard: round behind the monitor to the lower rear USB socket
    px, pz = ux - rear.USB, 12.6
    out += usb(px, pz)
    kx, ky, kz = (p + q for p, q in zip(kbd.CORD, KEYS, strict=True))
    path = [(kx, ky + 7, kz), (kx + 1, ky + 14, kz - 1), (kx + 6, ky + 26, 5), (kx + 40, ky + 40, 2.4), (kx + 150, ky + 44, 2.4), (kx + 226, ky + 80, 2.4), (-28, 40, 2.4), (-6, 240, 2.4), (4, 360, 2.4), (22, 420, 2.4), (64, 464, 2.4), (px - 60, uy + 120, 2.4), (px - 10, uy + 104, 3.4), (px, uy + 74, 7), (px, uy + 47, pz)]  # fmt: skip
    out.append(lead("cord", path, 2.0, c))
    # mouse: the same way to the upper one
    pz = 20.6
    out += usb(px, pz)
    x, y, w = MOUSE[0] - mice.CORD[0], MOUSE[1] - mice.CORD[1], mice.CORD[2]
    path = [(x, y, w), (x, y + 14, w - 4), (x + 3, y + 40, 1.8), (x + 16, y + 100, 1.8), (x + 20, 60, 1.8), (x + 24, 260, 1.8), (x + 30, 360, 1.8), (x + 48, 410, 1.8), (x + 84, 440, 1.8), (px - 40, uy + 96, 2.6),
            (px - 6, uy + 92, 9), (px, uy + 70, 17), (px, uy + 47, pz)]  # fmt: skip
    out.append(lead("mcord", path, 1.6, c))
    # monitor: picture cord to the server's rear VGA socket
    mx, my, nose = MON[0] + lcd.VGA, MON[1] + lcd.SOCKET_Y, lcd.CEIL + MON[2]

    def vga():
        return ports.dsub_plug(d, 0, 0, 1.2, 31, 14.6, 28, "vgablue", 25.0, 6.6, 2.2, 10)

    out += [geo.move(q, (mx, my, nose), (-90, 0, 0)) for q in vga()]
    vx, vz = ux - rear.VGA, rear.SOCK
    out += [geo.move(q, (vx, uy, vz)) for q in vga()]
    path = [(mx, my, nose - 45), (mx, my + 2, nose - 60), (mx + 6, my + 24, nose - 96), (mx + 30, my + 74, 40), (mx + 70, my + 150, 5), (mx + 150, my + 236, 3.6), (mx + 260, my + 290, 3.6), (20, 440, 3.6),
            (vx - 90, uy + 118, 3.6), (vx - 14, uy + 104, 4.4), (vx, uy + 74, 9), (vx, uy + 45, vz)]  # fmt: skip
    out.append(lead("vgacord", path, 3.3, c))
    # mains cords, each ending in a plug on the desk
    x0 = MON[0] + lcd.POWER
    out.append(geo.move(ports.iec_plug(d, 0, 0, 2.4, mat="cord"), (x0, my, nose), (-90, 0, 0)))
    end = (MON[0] - 60, my + 262, 16.6)
    path = [
        (x0, my, nose - 58),
        (x0, my + 3, nose - 72),
        (x0 - 4, my + 26, nose - 112),
        (x0 - 10, my + 80, 22),
        (x0 - 22, my + 150, 4),
        (x0 - 50, my + 222, 4),
        (x0 - 100, my + 256, 5),
        (end[0] + 14, end[1], 14),
        (end[0] + 1, end[1], 16.6),
    ]
    out.append(lead("mains", path, 3.4, c))
    out += desk.schuko(d, end)
    ix, iz = ux - 188.0, 61.8
    out.append(ports.iec_plug(d, ix, iz, uy + 1.4, mat="cord"))
    path = [
        (ix, uy + 57, iz),
        (ix, uy + 72, iz - 2),
        (ix + 2, uy + 92, iz - 26),
        (ix + 2, uy + 94, 14),
        (ix - 14, uy + 104, 5),
        (ix - 60, uy + 110, 4.4),
        (ix - 110, uy + 111, 9),
        (ix - 131, uy + 111, 16.6),
    ]
    out.append(lead("mains", path, 3.8, c))
    out += desk.schuko(d, (ix - 130, uy + 111, 16.6))
    return out


def front_turn(obs, x, z, y):
    """A plug whose mating face is at the origin with its body to the rear, set into a rear socket."""
    return [geo.move(o, (x, y, z)) for o in obs]


def far_solids(m, d):
    z = m["galv"]
    x = [block("f", -LOW, LOW, F + 10, B, 0, H, z), block("f", -HALF, HALF, F + 11, B, 38, H + 0.1, z)]
    x += [block("f", s * 221, s * EAR, F - 1.6, F + 34, 0.4, 87, m["bezel"]) for s in (-1, 1)]
    x.append(block("f", -220.6, 220.6, F, F + 11, 0.6, 86, m["bezel"]))
    x.append(block("f", -210, -176, B, B + 24, 34, 74, m["black"]))
    k = d["mon"]
    return [*place(x, UNIT), *place(lcd.far(k), MON), *place(kbd.far_keys(k), KEYS), *place(mice.far(k), MOUSE, 180)]


def build(a, arts):
    m, d, da = materials(a), desk.materials(a), arts["desk"]
    by, lid = server(m, arts)
    unit = [o for obs in by.values() for o in obs]
    place([*unit, *lid], UNIT)
    mon, glass = lcd.monitor(d, da)
    for o in mon:
        if o.name.startswith("panel_edge"):
            drop_empty(o)
    keys, mouse, cords = kbd.keyboard(d, da), mice.mouse(d, da), cables(d, da)
    for group in (mon, keys, mouse, cords):
        cbm.swatch(group, da["swatch"], d["plate"])
    place([*mon, glass], MON)
    place(keys, KEYS)
    place(mouse, MOUSE, 180)
    merge(lid, [(m["dark"], m["black"])])
    groups = {"system": unit, "monitor": mon, "keyboard": keys, "mouse": mouse, "cables": cords}
    ux, uy = UNIT[:2]
    return {
        "groups": groups, "controls": live.controls(groups, live.LAMPS, live.PARTS), "glass": glass, "ground": paint(m["galv"]),
        "far": lambda: far_solids(m, d), "far_size": 2048, "noao": ("cables",),
        "ao_size": {"system": (4096, 4096), "monitor": (2048, 2048), "keyboard": (2048, 1024), "mouse": (512, 512)},
        "planar": {"keyboard": ("key",)},
        "panels": {"panel_cover": {"of": "system", "parts": lid, "pivot": (ux, uy, H), "move": (0, 20, 180), "order": 1}},
        "bays": {"system": ((ux - 210, uy + SEAM + 130, 4), (ux + 210, uy + B - 92, 76))},
        "units": by,
    }  # fmt: skip


from machines.rx2660_open import open_art, open_kit  # noqa: E402

__all__ = ["art", "build", "open_art", "open_kit"]
