"""What works on the VAX-11/780: the lamps of the console control panel and of the power supplies, the LSI-11's two lamps,
and the three front doors with a simple inside behind them (docs/lab/HQ-LIVE-PARTS.md).
Sources: sources.md, "Lamps and parts that open".

The inside is only for near.glb: every object of it is named fill_, which the case and the opened machine leave out. It has
the places of layout.py; what lies deep in the shade is drawn (`cage`, `rack`), what stands out is a shape. The doors
take all their colours from the same sheet, so that each of them is one drawing."""

import random

try:
    import bpy
except ImportError:
    bpy = None

import art
import geo
import inside_art as ia
import pipeline as pl
from commodore import swatch
from machines.vax780_racks import art as va
from machines.vax780_racks import inside_art as via
from machines.vax780_racks import layout as lay

GREEN, RED = "#2ee56a", "#ff2a2a"
SIZE = (2048, 2048)
# the closed model's paints that a door carries, under their materials' names
DOOR = {
    "cream": (203, 200, 192),
    "black": (19, 19, 22),
    "steel": (138, 139, 142),
    "p_matt": (15, 15, 18),
    "p_void": (3, 3, 3),
}
FAULTS = ("regulator", "overcurrent", "overvoltage", "inverter")  # down from POWER NORMAL
CAGE = (76.0, 1105.0, lay.CARD_Z - 28, lay.CARD_Z + lay.BOARD[0] + 48)  # x and z of the drawing of the card cages
BACK = 480.0  # how deep the simple inside goes
LSI_Y = 37.0  # front of the LSI-11 box

LAMPS = {
    "lamp_attn": {"on": RED},
    "lamp_run": {"on": GREEN},
    "lamp_power": {"on": GREEN},
    "lamp_remote": {"on": RED},
    **{f"lamp_supply_{i}": {"on": GREEN} for i in range(1, 5)},
    **{f"lamp_{n}_{i}": {"on": RED} for n in FAULTS for i in range(1, 5)},
    "lamp_lsi_power": {"on": RED},
    "lamp_lsi_run": {"on": RED},
}
SWING = {"axis": (0, 0, 1), "time": 1.4}


def doors(edge, front, wide, exp, cpu):
    """Hinges in the pair's frame: the outer front edges of the doors."""
    return {
        "door_exp": {"name": "UNIBUS cabinet door", "at": (exp[0] + edge, exp[1] + front, 760), "open": {**SWING, "deg": -108}},
        "door_left": {"name": "Left front door", "at": (cpu[0] + edge, cpu[1] + front, 760), "open": {**SWING, "deg": -100}},
        "door_right": {"name": "Right front door", "at": (cpu[0] + wide - edge, cpu[1] + front, 760), "open": {**SWING, "deg": 100}},
    }  # fmt: skip


# --- drawings -------------------------------------------------------------------------------------------------------


def cage(k=1.35):
    """The card cages from the front: the boards' metal edges with their levers, black blanks, dark between them."""
    x0, x1, z0, z1 = CAGE
    im = art.Image.new("RGB", (round((x1 - x0) * k), round((z1 - z0) * k)), (9, 9, 10))
    d, r = art.ImageDraw.Draw(im), random.Random(780)

    def rect(a, b, c, e, ink):
        d.rectangle(((a - x0) * k, (z1 - e) * k, (b - x0) * k, (z1 - c) * k), fill=ink)

    lo, hi = lay.CARD_Z, lay.CARD_Z + lay.BOARD[0]
    for c, (_, n, slots) in lay.CAGES.items():
        a, b = lay.slot(c, n) - 7, lay.slot(c, 1) + 7
        for q in (a - 4, b):
            rect(q, q + 4, lo - 20, hi + 26, (84, 78, 58))
        for z in (lo - 12, hi + 6):  # the guides' front bars
            rect(a, b, z, z + 7, (70, 66, 52))
        for s, kind in slots.items():
            x = lay.slot(c, s)
            if kind == "b":
                rect(x - 5.2, x + 5.2, lo + 10, hi - 10, (26, 27, 30))
                continue
            for z in range(round(lo) + 18, round(hi) - 40, 34):  # ends of the chips, some deeper than others
                if r.random() < 0.6:
                    g = r.randrange(22, 60)
                    rect(x + 1.2, x + 5.4, z, z + 20, (g, g, g))
            rect(x - 1.9, x + 1.6, lo, hi, (118, 113, 100))
            for z in (lo + 2, hi - 34, lay.MID_Z - 60, lay.MID_Z + 54):
                rect(x - 3.6, x + 3.2, z, z + (32 if z in (lo + 2, hi - 34) else 6), (92, 92, 97))
    rect(920, 1016, lo - 24, hi + 26, (74, 70, 52))  # zinc panel over an empty place
    return im


def rack(k=0.5):
    """The deep part of the UNIBUS cabinet: near black, its rear uprights just seen."""
    im = art.Image.new("RGB", (round(612 * k), round(1330 * k)), (10, 10, 11))
    d = art.ImageDraw.Draw(im)
    for x in (28, 548):
        d.rectangle((x * k, 0, (x + 34) * k, im.height), fill=(40, 38, 28))
    return im


def artwork(a):
    pics = [
        ("cage", cage()), ("rack", rack()), ("supply", via.supply(2.7)), ("blank_supply", via.blank_supply(1.0)), ("battery", via.battery().resize((736, 147), art.Image.LANCZOS)),
        ("lsi", via.lsi(3.4)), ("lock", _lock()), ("carrier", via.plated(412, 371, 0.8, 21, via.OLIVE)), ("plate", via.plated(420, 420, 0.8, 31, via.OLIVE)),
        ("plate_up", via.plated(420, 420, 0.5, 33, (128, 118, 84), 0.86)), ("plate_dark", via.plated(420, 420, 0.5, 32, (102, 94, 68), 0.6)),
    ]  # fmt: skip
    return ia.pack(
        [(n, p.convert("RGB")) for n, p in pics],
        f"{a}/vax780_live.png",
        SIZE,
        {n: c[0] for n, c in via.FLAT.items()} | DOOR,
    )


def _lock():
    pic = va.lock()
    im, r = (
        art.Image.new("RGBA", pic.size, (*DOOR["cream"], 255)),
        pic.width * 0.55,
    )  # the picture is 20 mm wide, the lock's collar 22
    c = pic.width / 2
    art.ImageDraw.Draw(im).ellipse((c - r, c - r, c + r, c + r), fill=(*DOOR["steel"], 255))
    im.alpha_composite(pic)
    return im


# --- shapes ---------------------------------------------------------------------------------------------------------


def one_sheet(obs, arts, a):
    """A door's paints and its lock's face to the one sheet."""
    uv, rects = arts["live"]
    mat = bpy.data.materials.get("vaxdoor") or pl.material(
        "vaxdoor", "#ffffff", 0.5, tex=f"{a}/vax780_live.png", normal=0.5, grain=a
    )
    old, new = arts["lock"][0], rects["lock"][0]
    for o in obs:
        if any(m.name == "decal" for m in o.data.materials):
            for q in pl.layer(o.data, "art").data:
                q.uv = [new[i] + (q.uv[i] - old[i]) * (new[i + 2] - new[i]) / (old[i + 2] - old[i]) for i in (0, 1)]
            o.data.materials.clear()
            o.data.materials.append(mat)
    swatch(obs, {n: uv[n] for n in DOOR}, mat)
    return obs


def shades(x0, x1, fields, y):
    """Black behind a door's slots, seen from outside only: from inside the open door one looks out through them."""
    mat = bpy.data.materials.get("vaxshade") or pl.material("vaxshade", "#030303", 1.0)
    mat.use_backface_culling = True
    return [
        geo.face("fill_shade", [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], (0, -1, 0), mat)
        for z0, z1 in fields
    ]


def _lens(k, x, y, z, r, col):
    k.tube_at(x, y - r * 1.2, z, [(r * 0.5, 0), (r, r * 0.45), (r, r * 1.2)], col, "y", 8)


def _supply(k, x):
    """An H7100 from the front: its face, the breaker, the handle and the mains inlet."""
    w, y, z = lay.SUPPLY[0], lay.SUPPLY_Y, lay.SUPPLY_Z
    top = z + lay.SUPPLY[2]
    k.bar(x, x + w, y, BACK, z, top, "zinc", "y- y+ z-")
    k.sheet("supply", x, x + w, z, top, y)
    for d in lay.LAMPS:  # black bezels, flat: the lenses stand on them
        k.spot(x + lay.LAMP_X, y - 0.4, top - d, 4.4, "blackp")
    k.bar(x + 129, x + 163, y - 1.2, y, top - 82, top - 63, "blackp", "y+")
    k.bar(x + 131, x + 161, y - 17, y - 1, top - 77, top - 66, "plasticw", "y+")
    a, b, zb = x + 8, x + w - 8, top - 122
    k.wire(
        [(a, y, zb), (a, y - 28, zb), (a + 9, y - 35, zb), (b - 9, y - 35, zb), (b, y - 28, zb), (b, y, zb)],
        3.7,
        "alu",
        5,
    )
    k.tube_at(x + 32, y - 8, top - 250, [(16, 0), (19, 2), (19, 8)], "blackp", "y", 12)


def processor(Kit, uv, rects, sheet):
    """Behind the two doors of the CPU cabinet, in its own frame: ({lamp: objects}, the rest)."""
    k = Kit(uv, rects)
    y = lay.CARD_Y
    x0, x1, c0, c1 = CAGE
    k.sheet("cage", x0, x1, c0, c1, y)
    k.bar(48, 1133, y - 30, y, c0 - 24, c0, "zinc", "y+")  # shelf under the cages, rail over them
    k.bar(48, 1133, y - 22, y, c1 - 21, c1, "zinc", "y+")
    k.bar(1016, 1024, 176, y, c0, c1, "zincdark", "y+")
    k.bar(1024, 1110, 176, 178, 978, 1382, "blackp")  # airflow panel
    k.bar(1024, 1110, 175.4, 176, 1198, 1211, "orange", "y+")
    for x, s in ((30, "x+"), (1150, "x-")):  # sides, and a lid over the cages
        p = [(x, 119, 118), (x, BACK, 118), (x, BACK, 1448), (x, 119, 1448)]
        k.poly([k._add(p) + i for i in ((0, 1, 2, 3) if s == "x+" else (3, 2, 1, 0))], "zincdark")
    k.bar(30, 1150, 50, BACK, 1448, 1450, "zincdark", "y+ x- x+ z+")
    k.bar(74, 1107, 43.5, 45.5, 1409, 1426, "zinc", "y+")
    for i in range(4):
        _supply(k, lay.SUPPLY_X[i])
    for i, n in ((4, "ecream"), (5, "zinc")):
        a = lay.SUPPLY_X[i]
        k.bar(a + 3, a + 171, lay.SUPPLY_Y + 2, BACK, lay.SUPPLY_Z + 4, lay.SUPPLY_Z + 284, n, "y+ z-")
    s0, s1 = lay.SHELF
    k.bar(74, 1107, 46, BACK, s0, s1, "zinc", "y+")
    k.bar(*lay.POST, 46, 110, 118, s0, "zinc", "y+ z+ z-")
    k.poly(
        [k._add([(30, BACK, 118), (1150, BACK, 118), (1150, BACK, s0), (30, BACK, s0)]) + i for i in range(4)], "hole"
    )
    x = lay.BLOWERS[0]  # the left blower, its motor under it, nearer the front than in the opened model
    k.tube_at(x + 60, 310, s0 - 131, [(150, 0), (165, 7), (165, 128)], "drum", "z", 20)
    k.tube_at(x + 60, 310, s0 - 215, [(52, 0), (72, 14), (72, 84)], "motor", "z", 14)
    # battery and clock panel, LSI-11
    a, b, c, d = lay.BATTERY
    k.bar(a, b, 43, 300, c, d, "ecream", "y- y+")
    k.sheet("battery", a, b, c, d, 43)
    k.tube_at(a + 56, 35, c + 24, [(6, 0), (8, 2), (8, 8)], "blackp", "y", 8)
    a, b, c, d = lay.LSI
    k.bar(a, b, LSI_Y, 300, c, d, "blackp", "y+")
    k.sheet("lsi", b - 178, b - 28, c + 30, c + 64, LSI_Y - 0.3)
    for i in range(3):
        q = b - 102 + 22 * i
        k.bar(q - 3, q + 3, LSI_Y - 8, LSI_Y, c + 44, c + 54, "plasticw", "y+")
    k.spot(b - 58, LSI_Y - 0.6, c + 59, 2, "ledoff")  # the third lamp is not used
    # the floppy drive on its plate, with its window and handle
    a, b, c, d = lay.DRIVE
    k.bar(a, b, 50, 300, c, d, "drive", "y+")
    k.bar(a + 5, b - 5, 48, 50, c + 14, d - 12, "ecream", "y+")
    k.bar(a - 2, b + 2, 48, 302, d, d + 40, "plasticw", "y+")
    p, q, r, t = lay.CARRIER
    k.sheet("carrier", b, q, r, t, 94)
    e, f, g, h = lay.WINDOW
    k.bar(e, f, 93, 94, g, h, "blackp", "y+")
    k.wire([(q - 16, 94, 398), (q - 16, 62, 406), (q - 16, 62, 480), (q - 16, 94, 488)], 4.6, "blackp", 5)
    k.bar(542, 606, 130, 420, 279, 497, "blackp", "y+")

    lamps = {}

    def lamp(name, x, yy, zz, rad, col):
        n = Kit(uv, rects)
        _lens(n, x, yy, zz, rad, col)
        lamps[name] = n.make("fill_" + name, sheet)

    top = lay.SUPPLY_Z + lay.SUPPLY[2]
    for i in range(4):
        for n, d, col in zip(("supply", *FAULTS), lay.LAMPS, ("ledgreen", *["ledoff"] * 4), strict=True):
            lamp(f"lamp_{n}_{i + 1}", lay.SUPPLY_X[i] + lay.LAMP_X, lay.SUPPLY_Y - 0.4, top - d, 2.7, col)
    for i, n in enumerate(("lamp_lsi_power", "lamp_lsi_run")):
        lamp(n, lay.LSI[1] - 102 + 22 * i, LSI_Y - 0.3, lay.LSI[2] + 59, 2, "ledoff")
    return lamps, [k.make("fill_inside", sheet)]


def expander(Kit, uv, rects, sheet):
    """Behind the door of the UNIBUS cabinet: the drawer unit BA11-K, two cable rollers, the dark behind."""
    k = Kit(uv, rects)
    k.sheet("rack", 26, 638, 118, 1448, BACK)
    k.poly(
        [k._add([(26.5, 119, 118), (26.5, BACK, 118), (26.5, BACK, 1448), (26.5, 119, 1448)]) + i for i in range(4)],
        "zincdark",
    )
    k.poly(
        [k._add([(652, 119, 1448), (652, BACK, 1448), (652, BACK, 118), (652, 119, 118)]) + i for i in range(4)],
        "zincdark",
    )
    k.bar(26, 652, 50, BACK, 1448, 1450, "zincdark", "y+ x- x+ z+")
    k.bar(74, 636, 43.5, 45.5, 1409, 1426, "zinc", "y+")
    for z in lay.ROLLERS:
        k.tube_at(
            74,
            78,
            z,
            [
                (19, 0, "sleeve"),
                (19, 125, "band"),
                (19, 178, "sleeve"),
                (19, 286, "band"),
                (19, 335, "sleeve"),
                (19, 446),
            ],
            "sleeve",
            "x",
            10,
        )
    a, b, y, _, c, d = lay.BOX
    k.bar(a, b, y, BACK, c, d, "zinc", "y- y+")
    a, b = lay.BEZEL
    k.bar(a, b, y - 5, y, c - 2, d + 2, "blackp", "")
    for p, q in ((c + 4, (c + d) / 2 - 5), ((c + d) / 2 + 5, d - 4)):
        k.bar(a + 6, b - 6, y - 8, y - 5, p, q, "smoke", "y+")
    return [k.make("fill_inside", sheet)]


def inside(arts, a, at_cpu, at_exp, place):
    """({lamp: object}, CPU objects, UNIBUS objects), in the pair's frame."""
    from machines.vax780_racks.boards import Kit

    uv, rects = arts["live"]
    sheet = pl.material("vaxlive", "#ffffff", 0.5, tex=f"{a}/vax780_live.png")
    lamps, cpu = processor(Kit, uv, rects, sheet)
    exp = expander(Kit, uv, rects, sheet)
    place([*lamps.values(), *cpu], at_cpu)
    place(exp, at_exp)
    return lamps, cpu, exp


def controls(body, lamps, panels, hinges):
    """The kit's "controls". The panel's lenses are found by their names, lens_run and so on."""
    out = {}
    for name, about in LAMPS.items():
        obs = (
            [lamps[name]]
            if name in lamps
            else [o for o in body if o.name.split(".")[0] == name.replace("lamp_", "lens_")]
        )
        co = [v.co for o in obs for v in o.data.vertices]
        middle = tuple((min(c[i] for c in co) + max(c[i] for c in co)) / 2 for i in range(3))
        out[name] = {"of": "cpu", "parts": obs, "at": middle, **about}
    for name, about in hinges.items():
        out[name] = {"of": "expander" if name == "door_exp" else "cpu", "parts": panels[name], **about}
    return out
