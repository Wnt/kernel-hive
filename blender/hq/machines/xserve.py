"""Apple Xserve (Early 2008, model A1246) in a small open desk rack, with the 20 inch aluminium Cinema Display (A1081), the aluminium Apple
Keyboard (A1243) and the Mighty Mouse (A1152). Desk frame: origin at the desk-top centre, front -Y, millimetres.

How it opens: two captive screws at the rear, then `panel_cover` slides back and lifts off. The three drive modules, the system
information tab and all lamps are live parts (xserve_live.py). The bay below the cover is empty: drive cage, boards and fans belong
to the inside. The rack, the display, the keyboard and the mouse are closed units.
"""

import commodore as cbm
import geo
import pipeline as pl
import ports

from machines import g5_display as gd
from machines import merge, paint, place
from machines import xserve_art as xa
from machines import xserve_case as case
from machines import xserve_front as front
from machines import xserve_input as xi
from machines import xserve_live as live
from machines import xserve_rear as rear
from machines.xserve_kit import B, F, FLOOR, H, PITCH, SWATCH, UP, block, up

__all__ = ["art", "build", "open_art", "open_kit"]

UNIT = (283.0, 46.0, case.SEAT)
RACK = (UNIT[0], UNIT[1], 0.0)
MON = (-316.0, 20.0, 0.0)
KEYS = (-325.0, -230.0, 0.0)
MOUSE = (-46.0, -236.0, 0.0)
BRICK = (-120.0, 210.0, 0.0)
ALU = "#dfe1e2"


def art(a):
    return xa.artwork(a)


def materials(a):
    m = {
        "alu": pl.material("alu", ALU, 0.36, 0.62, grain=a, normal=0.05),
        "lid": pl.material("lid", "#a9b0b5", 0.42, 0.55, grain=a, normal=0.06),
        "steel": pl.material("steel", "#e6e0d3", 0.36, 0.45),
        "rack": pl.material("rack", "#1d1f21", 0.55, grain=a, normal=0.09),
        "sheet": pl.material("sheet", "#ffffff", 0.42, tex=f"{a}/xs_sheet.png"),
        "matt": pl.material("matt", "#ffffff", 0.95, tex=f"{a}/xs_sheet.png"),
        "decal": pl.material("decal", "#ffffff", 0.4, tex=f"{a}/xs_decals.png", blend=True),
        "keycap": pl.material("keycap", "#f1f2f1", 0.42, tex=f"{a}/xs_keys.png"),
        "gloss": pl.material("gloss", "#f0f1f0", 0.14),
        "satin": pl.material("satin", "#e6e8e8", 0.35),
        "screen": pl.material("screen", "#15171a", 0.32),
    }
    for n, c in SWATCH.items():
        m[n] = pl.material(n, c, 0.4)
    m["print"] = m["sheet"]
    m["mwhite"] = m["gloss"]
    return m


def off(p, q):
    return tuple(a + b for a, b in zip(p, q, strict=True))


def socket(u, z):
    """Desk place of a socket in the rear plate."""
    return off(UNIT, (-u, FLOOR + 0.6, z))


def cables(m, arts, disp=gd, mon=MON, plug=True):
    """`plug`: with the server's own mains lead, which ends in a plug on the desk."""
    c, out = m["cable"], []

    def seat(parts, at, turn=0.0):
        out.extend(geo.move(o, at, (0, 0, turn)) for o in parts)

    def upright(parts, at):
        for o in parts:
            geo.move(o, (0, 0, 0), (0, 90, 0))
            out.append(geo.move(o, at))

    # keyboard to one of the two USB ports of the server
    k = off(KEYS, xi.CORD)
    left = RACK[0] - case.RACK_W / 2
    x, y, z = socket(rear.USB[0], up(11.06))
    upright(xi.usb_plug(m), (x, y, z))
    out.append(geo.tube("kbdcord", [(k[0], k[1] + 5, k[2]), (k[0], k[1] + 20, 5), (k[0] + 40, k[1] + 46, 2.1), (-170, k[1] + 62, 2.1), (left - 24, -90, 2.1), (left - 14, 60, 2.1),
                                    (left - 14, 280, 2.1), (left + 2, 326, 2.1), (left + 40, 354, 2.1), (left + 106, 402, 2.1), (x - 34, y + 22, 2.4), (x - 6, y + 46, 34), (x, y + 60, z - 40), (x, y + 41, z)], 2.0, c, 6, 7))  # fmt: skip
    # mouse to the right-hand port of the keyboard
    px, py, pz = off(KEYS, xi.PORT)
    seat(xi.usb_plug(m), (px + 0.4, py, pz), -90)
    w = off(MOUSE, xi.MOUSE_CORD)
    out.append(geo.tube("mousecord", [(px + 41, py, pz), (px + 54, py + 4, 4), (px + 60, py + 34, 1.8), (px + 50, py + 62, 1.8), (w[0] - 2, w[1] + 42, 1.8), (w[0] + 6, w[1] + 26, 1.8), (w[0], w[1] + 8, 4.6), w], 1.7, c, 6, 7))  # fmt: skip
    # adapter in the Mini-DVI port, its block lying on the desk behind the rack
    vx, vy, vz = socket(rear.DVI[0], rear.DVI[1])
    seat(xi.minidvi_plug(m), (vx, vy + 0.4, vz))
    bx, by, bz = vx - 72, vy + 85, 9.2
    seat(xi.dvi_socket(m), (bx, by, bz), 90)
    out.append(
        geo.tube(
            "adaptercord",
            [
                (vx, vy + 36, vz),
                (vx, vy + 52, vz - 12),
                (vx - 2, vy + 66, vz - 70),
                (vx - 6, vy + 74, 60),
                (vx - 24, by - 2, 14),
                (bx + 1, by, bz),
            ],
            2.6,
            c,
            8,
            7,
        )
    )
    # the display's one cable parts into video, USB, FireWire and power
    e = off(mon, disp.spot(disp.CABLE))
    j = (left - 60, 300.0, 6.0)
    out.append(geo.tube("videocord", [e, (e[0], e[1] + 22, e[2] - 2), (e[0], e[1] + 52, e[2] - 34), (e[0] + 2, e[1] + 72, 70), (e[0] + 16, e[1] + 100, 8), (e[0] + 70, e[1] + 190, 4.4),
                                      (j[0] - 70, j[1] + 6, 4.4), (j[0] - 26, j[1], 6), (j[0] - 12, j[1], 6)], 4.2, c, 8, 8))  # fmt: skip
    out.append(geo.move(geo.box("breakout", (34, 20, 11), (0, 0, -5.5), c, 3.5, 2), j))
    a = (j[0] + 16, j[1])
    dx = bx - 40.0
    seat(xi.dvi_plug(m), (dx, by, bz), 90)
    out.append(geo.tube("dvicord", [(a[0], a[1] - 5, 6), (a[0] + 18, a[1] - 4, 8.4), (a[0] + 32, a[1] + 14, 8.4), (a[0] + 24, a[1] + 80, 3.6), (a[0] + 20, a[1] + 130, 3.6), (a[0] + 50, by - 18, 3.6),
                                    (a[0] + 120, by + 2, 3.6), (dx - 90, by, 5), (dx - 57, by, bz)], 3.4, c, 8, 7))  # fmt: skip
    ux, uy, uz = socket(rear.USB[1], up(11.06))
    upright(xi.usb_plug(m), (ux, uy, uz))
    out.append(
        geo.tube(
            "usbcord",
            [
                (a[0], a[1], 6),
                (a[0] + 26, a[1] + 1, 7),
                (a[0] + 48, a[1] + 34, 6.4),
                (left + 40, 372, 2.5),
                (left + 104, 424, 2.5),
                (ux - 26, uy + 37, 2.7),
                (ux - 5, uy + 54, 40),
                (ux, uy + 62, uz - 40),
                (ux, uy + 41, uz),
            ],
            2.4,
            c,
            6,
            7,
        )
    )
    # this server has FireWire 800 only: the display's FireWire 400 plug lies loose
    f = (a[0] - 22, a[1] + 130, 5.4)
    seat(xi.fw_plug(m), f, 180)
    out.append(
        geo.tube(
            "fwcord",
            [
                (a[0], a[1] + 5, 6),
                (a[0] + 11, a[1] + 14, 4),
                (a[0] + 8, a[1] + 34, 2.5),
                (f[0] + 3, f[1] - 62, 3),
                (f[0], f[1] - 39, 5.4),
            ],
            2.4,
            c,
            6,
            7,
        )
    )
    b = off(BRICK, (xi.gi.DC_X, 77, 14.5))
    out.append(
        geo.tube(
            "dccord",
            [
                (j[0] - 14, j[1] - 5, 6),
                (j[0] - 26, j[1] - 10, 3),
                (b[0] + 16, b[1] + 26, 2.6),
                (b[0] + 2, b[1] + 14, 8),
                b,
            ],
            2.4,
            c,
            6,
            7,
        )
    )
    # mains leads of the server (black) and of the display's supply
    if plug:
        x, y, z = off(UNIT, rear.inlet_at())
        plug = ports.iec_plug(m, 0, 0, 0, mat="cord")
        geo.move(plug, (0, 0, 0), (0, 90, 0))
        out.append(geo.move(plug, (x, y, z)))
        end = (x - 52, y + 42, 9.6)
        out.append(
            geo.tube(
                "mains",
                [
                    (x, y + 57, z),
                    (x, y + 70, z - 14),
                    (x - 1, y + 74, 100),
                    (x - 5, y + 66, 22),
                    (x - 20, y + 54, 4.6),
                    (end[0] + 14, end[1] + 4, 7),
                    end,
                ],
                3.6,
                m["cord"],
                8,
                6,
            )
        )
        seat(xi.mains_plug({**m, "cable": m["cord"], "mwhite": m["cord"]}), end, 106)
    x, y, z = off(BRICK, (xi.gi.INLET_X, 48.3, 14.5))
    out.append(ports.iec_plug(m, x, z, y, mat="cable"))
    end = (x - 90, y + 170, 9.6)
    out.append(
        geo.tube(
            "mains",
            [
                (x, y + 57, z),
                (x - 2, y + 74, 9),
                (x - 14, y + 92, 3.8),
                (x - 44, y + 106, 3.7),
                (x - 78, y + 118, 3.7),
                (end[0], end[1] - 26, 5),
                end,
            ],
            3.6,
            c,
            8,
            6,
        )
    )
    seat(xi.mains_plug(m), end)
    return out


def far_solids(m, disp=gd, mon=MON, blank=True):
    k = m["alu"]
    s = [block("f", -221, 221, F + 6, B, 0, H, k), block("f", -241.3, 241.3, F, F + 8, UP, H, k)]
    r = [
        block("f", x, x + case.POST, y, y + 38, case.FOOT, case.TOP, m["rack"])
        for x in (-case.RACK_W / 2, case.GAP)
        for y in (case.Y0, case.Y1 - 38)
    ]
    r += [
        block("f", x * case.RACK_W / 2, x * (case.RACK_W / 2 - 28), case.Y0 + 38, case.Y1 - 38, z, z + 24, m["rack"])
        for x in (-1, 1)
        for z in (case.FOOT, case.TOP - 24)
    ]
    if blank:
        r.append(block("f", -241.3, 241.3, case.Y0 - 2.4, case.Y0, case.U1, case.U1 + 3 * PITCH, m["rack"]))
    keys, rat = xi.far(m)
    ob = place(s, UNIT) + place(r, RACK) + place(disp.far(m), mon) + place(keys, KEYS) + place(rat, MOUSE)
    ob.append(geo.move(geo.box("f", (96, 96, 29), (0, 0, 0), k, 0), BRICK))
    return ob


def build(a, arts):
    m = materials(a)
    body, drives, lamps = front.front(m, arts)
    more, psu, blank, tag, back = rear.rear_side(m, arts)
    lamps |= back
    body += case.tray(m) + more + psu + blank
    lid = case.cover(m, arts)
    frame = case.rack(m, arts)
    screen, glass = gd.display(m, arts)
    keys, caps = xi.keyboard(m, arts)
    rat = xi.mouse(m, arts) + place(xi.brick(m, arts), off(BRICK, tuple(-v for v in MOUSE)))
    cords = cables(m, arts)
    pits = {n: arts["swatch"][n] for n in ("black", "dark", "sock", "funnel", "fan")}
    for group in (body, screen):
        cbm.swatch(group, pits, m["matt"])
    for i, (parts, _) in enumerate(drives):
        merge(parts, [(m["steel"], m["disk"])])
        cbm.swatch(parts, arts["swatch"], m["sheet"])
        for o in parts:
            o["drive"] = i
    for group in (body, lid, tag, frame, screen, keys, rat, cords):
        cbm.swatch(group, arts["swatch"], m["sheet"])
    loose = [o for parts, lens in drives for o in [*parts, *lens]]
    place([*body, *lid, *tag, *loose, *lamps.values()], UNIT)
    place(frame, RACK)
    place([*screen, glass], MON)
    place([*keys, caps], KEYS)
    place(rat, MOUSE)
    led = [o for o in screen if o.name.startswith("status_led")]
    ux, uy, uz = UNIT
    return {
        "groups": {"system": body + lid + tag + loose + list(lamps.values()), "rack": frame, "monitor": screen, "keyboard": [*keys, caps], "mouse": rat, "cables": cords},
        "glass": glass, "ground": paint(m["alu"]), "far": lambda: far_solids(m),
        "noao": ("cables",), "under": 20,
        "ao_size": {"system": (2048, 2048), "rack": (1024, 1024), "monitor": (1024, 1024), "keyboard": (2048, 1024), "mouse": (512, 512)},
        "planar": {"keyboard": ("keycap",)},
        "panels": {"panel_cover": {"of": "system", "parts": lid, "pivot": (ux, uy, uz + H), "move": (0, 30, 180), "order": 1}},
        "controls": live.controls(lamps, drives, tag, led, caps),
        "bays": {"system": ((ux - 190, uy + F + 240, uz + 4), (ux + 200, uy + B - 82, uz + 40))},
    }  # fmt: skip


from machines.xserve_open import open_art, open_kit  # noqa: E402
