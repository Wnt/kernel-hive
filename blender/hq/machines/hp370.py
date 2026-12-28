"""HP 9000 Model 370 (1988), Hewlett-Packard's 33 MHz 68030 workstation, as a desk set: computer, HP 7958A disc drive, 98752A
19-inch monitor, 46021A keyboard, 46060A mouse and the HP-HIL/audio extension.

What comes off the computer, in the service manual's order (chapter 2):
  1 power supply cover: 90 mm back      2 top cover: back and up
  3 front panel: tips forward and comes off
The plates of the card slots belong to their boards, which slide out to the rear in the openable version.
"""

import geo
from commodore import swatch
from machines import hp370_art as ha
from machines import hp370_cables as hw
from machines import hp370_case as hc
from machines import hp370_desk as hd
from machines import hp370_disk as disk
from machines import hp370_layout as L
from machines import hp370_live as hl
from machines import hp370_monitor as mon
from machines import hp370_rear as rear
from machines import paint, place
from machines.ultra20_live import gather


def art(a):
    return ha.artwork(a)


def system(m, arts):
    """The computer in parts, on the desk: {name: objects}."""
    out = {
        "front": hc.bezel(m, arts, L.F, L.Z0, 0, "b_spu", 0, "lamp_power"),
        "cover": hc.cover(m, L.F + L.BZ + 0.5, L.B, 4.0, L.H),
        "psu_cover": rear.psu_cover(m, arts),
        "psu": rear.psu_face(m, arts),
        "interface": rear.interface(m, arts),
        "bus": rear.bus(m, arts),
        "video": rear.video(m, arts),
        "chassis": rear.chassis(m),
    }
    for obs in out.values():
        place(obs, L.SPU_AT)
        swatch(obs, arts["swatch"], m["print"])
    return out


def far(m):
    c, b = m["cream"], hc.bx
    out = []
    for at, d, z1 in ((L.SPU_AT, L.D, L.H), (L.DISK_AT, L.DD, L.DH)):
        out += place([b(-L.W / 2, L.W / 2, -d / 2, d / 2 - 4, 3, z1, c, 2.0, 1)], at)
    w, h, cz = L.MW, L.MH, L.MZ + L.MH / 2
    F = L.MF
    gw, gh = L.GLASS

    def ring(w, h, r, y, cz, bent):
        return [geo.Vector((x, y + (mon.bow(x) if bent else 0), z)) for x, z in geo.rrect_n(w, h, r, 1, 4, 0, cz)]

    loops = [ring(L.CW - 4, L.CH - 4, 8, mon.BACK, L.CZ + L.CH / 2, False), ring(L.CW, L.CH, 10, mon.BACK - 4, L.CZ + L.CH / 2, False), ring(L.CW, L.CH, 10, F + L.MB, L.CZ + L.CH / 2, False),
             ring(w, h, 12, F + L.MB, cz, False), ring(w, h, 12, F + 3, cz, True), ring(w - 6, h - 6, 10, F, cz, True), ring(gw + 8, gh + 9, 5, F + 0.2, L.GZ, True)]  # fmt: skip
    loops.append(
        [
            geo.Vector((x, geo.tube_y(x, z, L.GZ, F + 11, mon.R, 0) + 0.5, z))
            for x, z in geo.rrect_n(gw, gh, 5, 1, 4, 0, L.GZ)
        ]
    )
    screen = [
        geo.loft("f", loops, c, True, False),
        b(-137, 149, F + 45, F + 315, 0, L.MZ, c, 0),
        b(-120, 130, F + 115, F + 315, L.MZ, L.CZ + 1, c, 0),
    ]
    out += place(screen, L.MON_AT)
    d, k, r, t = L.KD / 2, L.KW / 2, L.RIDGE, L.deck
    prof = [(-d, 1), (-d, 12), (r, t(r)), (r + 5, t(r) + 5), (d - 8, t(r) + 8), (d, t(r)), (d, 1)]
    keys = [geo.prism("f", prof, "x", -k, k, c)]
    u = L.U
    for x0, x1, a0, a1, mat in (
        (0, 2, 0, 1, "keyw"),
        (2.5, 14.5, 0, 1, "keyf"),
        (15, 17, 0, 1, "keyw"),
        (17.75, 21.75, 0, 1, "keyw"),
        (0, 17, 2, 7, "keya"),
        (17.75, 21.75, 2, 7, "keya"),
    ):
        y0, y1 = L.KY - a0 * u, L.KY - a1 * u
        q = [(y1 + 1, t(y1)), (y1 + 2, t(y1) + 6), (y0 - 2, t(y0) + 7), (y0 - 1, t(y0))]
        keys.append(geo.prism("f", q, "x", L.KX + x0 * u + 1, L.KX + x1 * u - 1, m[mat]))
    out += place(keys, L.KBD_AT)
    body = geo.loft("f", [geo.xy(hd.outline(q, 6), z) for q, z in ((0.5, 1), (0, 3), (0, 17.5), (1.5, 19))], c)
    dome = geo.loft(
        "f",
        [
            geo.xy([(a, b_ - 18) for a, b_ in geo.rrect(2 * r_, 2 * r_, r_ * 0.99, 3)], z)
            for r_, z in ((30.5, 18.5), (25, 23.2), (13, 27))
        ],
        c,
        False,
        True,
    )
    out += place([body, dome], L.MOUSE_AT, L.MOUSE_TURN)
    w, d, h = L.BOX
    return out + place([b(-w / 2, w / 2, -d / 2, d / 2, 1, h, c, 1.5, 1)], L.BOX_AT)


def build(a, arts, whole=False):
    """`whole` keeps the inner sides of the sheets at the rear, for the openable version."""
    m = hc.materials(a)
    unit = system(m, arts)
    doors = {n: unit.pop(n) for n in ("front", "cover", "psu_cover")}
    front, body = disk.unit(m, arts)
    if not whole:
        hc.bare(unit["interface"] + unit["bus"] + unit["video"] + doors["psu_cover"], L.YP - rear.T + L.SPU_AT[1])
        hc.bare(body, disk.Y - 1.4)
    face, glass = mon.front(m, arts)
    monitor = place([*face, *mon.cabinet(m, arts), *mon.stand(m, arts), *glass], L.MON_AT)
    monitor.remove(glass[0])
    groups = {
        "system": [o for obs in unit.values() for o in obs],
        "disk": place(front + body, L.DISK_AT),
        "monitor": monitor,
        "keyboard": place(hd.keyboard(m, arts), L.KBD_AT),
        "mouse": place(hd.mouse(m, arts), L.MOUSE_AT, L.MOUSE_TURN) + place(hd.module(m, arts), L.BOX_AT),
        "cables": hw.build(m, not whole),
    }
    for n, obs in groups.items():
        if n != "system":
            swatch(obs, arts["swatch"], m["print"])
    if whole:
        unit["interface"] += hw.moved(rear.terminator(m), L.SPU_AT)
        groups["system"] = [o for obs in unit.values() for o in obs]
    x, y, z = L.SPU_AT

    def off(what, order, **way):
        return {"of": "system", "parts": doors[what], "pivot": (0, 0, 0), "order": order, **way}

    tip = {"pivot": (x, y + L.F + L.BZ, z + L.Z0), "axis": (1, 0, 0), "deg": 45, "move": (0, -60, 0)}
    seen = {n: [*obs, *(doors["front"] if n == "system" else [])] for n, obs in groups.items()}
    return {
        "groups": groups, "controls": gather(seen, hl.TABLE), "glass": glass[0], "ground": paint(m["cream"]),
        "far": lambda: far(m), "far_size": 2048, "noao": ("cables",),
        "ao_size": {"system": (2048, 2048), "monitor": (2048, 2048), "disk": (1024, 1024), "mouse": (512, 512), "keyboard": (2048, 1024)},
        "planar": {"keyboard": ("keya", "keyf", "keyw")},
        "panels": {"panel_psu_cover": off("psu_cover", 1, move=(0, 90, 0)), "panel_cover": off("cover", 2, move=(0, 60, 170)), "panel_front": {**off("front", 3), **tip}},
        "units": unit,
    }  # fmt: skip


from machines.hp370_open import open_art, open_kit  # noqa: E402

__all__ = ["art", "build", "open_art", "open_kit"]
