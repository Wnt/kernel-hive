"""HP Workstation zx6000 (one Itanium 2 processor, 2002) as the deskside tower, with HP's L1825 display, KU-0316 USB keyboard and USB
optical mouse. Desk frame: origin at the desk-top centre, front -Y, mm. The display is a model of its own, mon_l1825.

Keyboard and mouse are those of the dc5800 set, imported and not copied. How the shut model opens: the left side comes off outwards, as
HP's service guide begins; the perforated cover under it follows. The rest is in zx6000_open.
"""

import commodore as cbm
import geo
import pipeline as pl

from machines import dc5800 as desk
from machines import dc5800_kbd as kbd
from machines import dc5800_mouse as mice
from machines import merge, paint, place
from machines import mon_l1825 as display
from machines import zx6000_art as artwork
from machines import zx6000_case as case
from machines import zx6000_front as front
from machines import zx6000_live as live
from machines import zx6000_rear as rear
from machines.dl380g9_kit import cord as lead

UNIT, MON, KEYS, MOUSE = (-290, 30, 0), (105, 20, 0), (95, -200, 0), (378, -206, 0)


def art(a):
    return artwork.artwork(a) | {"desk": desk.art(a)}


def materials(a):
    g = {"grain": a}
    m = {
        "silver": pl.material("zxsilver", "#b9bbbe", 0.42, 0.35, normal=0.015, **g),
        "black": pl.material("zxblack", "#1a1c1f", 0.48, normal=0.12, **g),
        "lid": pl.material("zxlid", "#2c2b2b", 0.55, normal=0.12, **g),
        "galv": pl.material("zxgalv", "#b4b6ae", 0.42, 0.3, normal=0.03, **g),
        "nickel": pl.material("zxnickel", "#b3a79d", 0.42, 0.3, normal=0.02, **g),
        "steel": pl.material("zxsteel", "#c6c7c6", 0.3, 0.8),
        "dark": pl.material("zxdark", "#0c0c0d", 0.7),
        "decal": pl.material("zxdecal", "#ffffff", 0.45, tex=f"{a}/zx_decals.png", blend=True),
        "print": pl.material("zxprint", "#ffffff", 0.45, tex=f"{a}/zx_print.png"),
    }
    m["gold"] = m["steel"]
    m["dark"].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.0
    return m


def tower(m, arts):
    """({part: objects}, {"left": the side that comes off, "lid": the cover under it})."""
    by = {k: [] for k in ("case", "right", "cover", "bezel", "dvd", "disks", "supply", "rear", "ports", "cards", "ac")}
    by["case"] += [*case.box(m), *case.cage(m)]
    by["right"] += case.side(m, 1)
    by["cover"] += [*case.cover(m), *case.cap(m, arts)]
    front.front(m, arts, by)
    rear.rear(m, arts, by)
    left = case.side(m, -1)
    w, h = 19.0, 24.4
    left.append(
        geo.decal(
            "d_itanium",
            w,
            h,
            (-case.OUT - 0.15, case.F + 18.5, 128.0),
            (0, -1, 0),
            (0, 0, 1),
            m["print"],
            arts["itanium"][0],
        )
    )
    return by, {"left": left, "lid": case.lid(m, arts)}


def at_rear(obs, u, v, y=0.0):
    """A plug whose mating face is at the origin with its body to +y, set into the socket at (u, v) of the rear wall."""
    x, z = rear.spot(u, v)
    return [geo.move(o, (UNIT[0] + x, UNIT[1] + rear.Y + y, z), (0, -90, 0)) for o in obs]


def cables(d, arts):
    c = d["cord"]
    out = []
    back = UNIT[1] + rear.Y

    def where(u, v):
        x, z = rear.spot(u, v)
        return UNIT[0] + x, z

    # keyboard and mouse: behind the display to the two sockets HP marks for them
    for (u, v), kind in zip(rear.USB, ("keys", "mouse"), strict=True):
        out += at_rear(kbd.plug(d, arts), u, v, 1.2)
        px, pz = where(u, v)
        end = [(px + 2, back + 112, 60), (px, back + 92, pz - 60), (px, back + 66, pz - 6), (px, back + 47, pz)]
        if kind == "keys":
            kx, ky, kz = (p + q for p, q in zip(kbd.CORD, KEYS, strict=True))
            path = [
                (kx, ky + 7, kz),
                (kx + 1, ky + 14, kz - 1),
                (kx - 6, ky + 26, 5),
                (kx - 40, ky + 44, 2.4),
                (kx - 150, ky + 60, 2.4),
                (-105, -20, 2.4),
                (-112, 200, 2.4),
                (-116, back + 20, 2.4),
                (-140, back + 92, 2.4),
                (-190, back + 128, 3),
                (-240, back + 134, 14),
                *end,
            ]
            out.append(lead("cord", path, 2.0, c, turn=11.0))
        else:
            x, y, w = MOUSE[0] - mice.CORD[0], MOUSE[1] - mice.CORD[1], mice.CORD[2]
            path = [
                (x, y, w),
                (x, y + 14, w - 4),
                (x - 3, y + 40, 1.8),
                (x - 10, y + 120, 1.8),
                (x - 40, 130, 1.8),
                (240, 262, 1.8),
                (60, 300, 1.8),
                (-80, back - 20, 1.8),
                (-128, back + 70, 1.8),
                (-180, back + 116, 3),
                (-244, back + 124, 16),
                *end,
            ]
            out.append(lead("mcord", path, 1.6, c, turn=11.0))
    # picture: DVI from the first head of the card to the display
    hx, hy, hz = (p + q for p, q in zip(display.DVI, MON, strict=True))
    out += [geo.move(q, (hx, hy, hz), (-90, 0, 0)) for q in display.dvi_plug(d)]
    u, v = rear.DVIS[0], 13.2
    out += at_rear(display.dvi_plug(d), u, v, -18.4)
    px, pz = where(u, v)
    y1 = back - 18.4
    path = [
        (hx, hy, hz - 57),
        (hx, hy + 1, hz - 70),
        (hx - 4, hy + 24, 60),
        (hx - 20, hy + 90, 8),
        (hx - 60, hy + 160, 4.4),
        (-60, back - 26, 4.4),
        (-130, back + 60, 4.4),
        (-220, back + 122, 4.4),
        (px - 10, back + 128, 24),
        (px, back + 104, pz - 34),
        (px, y1 + 78, pz - 3),
        (px, y1 + 57, pz),
    ]
    out.append(lead("vgacord", path, 4.0, c, turn=11.0))
    # mains
    u, v = rear.AC[1]
    out += at_rear([ports_plug(d)], u, v, 0.4)
    px, pz = where(u, v)
    path = [
        (px, back + 57, pz),
        (px, back + 72, pz - 2),
        (px - 1, back + 92, pz - 40),
        (px - 6, back + 100, 160),
        (px - 10, back + 106, 30),
        (px - 20, back + 118, 5),
        (px - 46, back + 132, 5),
        (px - 76, back + 134, 14),
        (px - 91, back + 134, 16.6),
    ]
    out.append(lead("mains", path, 3.8, c, turn=11.0))
    out += desk.schuko(d, (px - 90, back + 134, 16.6))
    nx, ny, nz = (p + q for p, q in zip(display.POWER, MON, strict=True))
    q = ports_plug(d)
    out.append(geo.move(q, (nx, ny, nz), (-90, 0, 0)))
    end = (nx + 60, ny + 220, 16.6)
    path = [
        (nx, ny, nz - 56),
        (nx, ny + 2, nz - 70),
        (nx + 6, ny + 26, 62),
        (nx + 24, ny + 80, 8),
        (nx + 60, ny + 150, 4),
        (nx + 110, ny + 200, 4),
        (nx + 104, ny + 219, 10),
        (end[0] + 14, end[1], 16),
        (end[0] + 1, end[1], 16.6),
    ]
    out.append(lead("mains", path, 3.4, c, turn=11.0))
    out += desk.schuko(d, end)
    return out


def ports_plug(d):
    import ports

    return ports.iec_plug(d, 0, 0, 0, mat="cord")


def build(a, arts):
    m, d, da = materials(a), desk.materials(a), arts["desk"]
    by, doors = tower(m, arts)
    unit = [o for obs in by.values() for o in obs]
    place([*unit, *doors["left"], *doors["lid"]], UNIT)
    keys, mouse, cords = kbd.keyboard(d, da), mice.mouse(d, da), cables(d, da)
    for group in (keys, mouse, cords):
        cbm.swatch(group, da["swatch"], d["plate"])
    place(keys, KEYS)
    place(mouse, MOUSE, 180)
    merge(cords, [(d["steel"], d["plate"])])
    merge(doors["left"], [(m["black"], m["black"])])
    groups = {"system": unit, "keyboard": keys, "mouse": mouse, "cables": cords}
    ux, uy = UNIT[:2]

    def far():
        k = d["mon"]
        return [
            *place([*case.far(m), *front.far(m, arts)], UNIT),
            *place(kbd.far_keys(k), KEYS),
            *place(mice.far(k), MOUSE, 180),
        ]

    return {
        "groups": groups, "controls": live.controls(groups, live.LAMPS, live.PARTS), "ground": paint(m["silver"]),
        "far": far, "far_size": 2048, "noao": ("cables",),
        "ao_size": {"system": (4096, 4096), "keyboard": (2048, 1024), "mouse": (512, 512)},
        "planar": {"keyboard": ("key",)},
        "panels": {
            "panel_left": {"of": "system", "parts": doors["left"], "pivot": (ux - case.OUT, uy, 0), "move": (-260, 0, 0), "order": 1},
            "panel_lid": {"of": "system", "parts": doors["lid"], "pivot": (ux - 48, uy, 250), "move": (-160, 0, 90), "order": 2},
        },
        "bays": {"system": ((ux - 40, uy + case.F + 60, 38), (ux + 40, uy + case.B - 36, 455))},
        "units": by,
    }  # fmt: skip


from machines.zx6000_open import open_art, open_kit  # noqa: E402, F401
