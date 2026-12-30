"""What sits in the front of the Apollo DN3500: badge, five lamps with their names, and the 5.25-inch floppy drive."""

import geo
import ports

from machines.dim8100.live import tag
from machines.dn3500.case import lamp_rows
from machines.dn3500.dim import BADGE, DRIVE, FRONT, H, LAMP_X, slab, WINDOW

NAMES = ("PWR", "D", "C", "B", "A")
PIVOT = (103.7, DRIVE, 139.6)  # shaft of the lever
CAP = 3.2
GRID = [(820, 859), (868, 908), (917, 957), (965, 1006), (1014, 1054), (1062, 1102), (1111, 1151), (1200, 1238)]


def px(x):
    """Pixel column of the close photo of the drive as millimetres."""
    return 85.3 + (x - 620) / 4.55


def pz(y):
    return 108.5 + (584 - y) / 4.18


def badge(m, arts):
    x0, x1, z0, z1 = BADGE
    plate = slab("badge", x0, x1, FRONT - 0.35, FRONT + 1, z0, z1, m["dark"])
    at = ((x0 + x1) / 2, FRONT - 0.42, (z0 + z1) / 2)
    return [
        plate,
        geo.decal("badge_print", x1 - x0 - 0.1, z1 - z0 - 0.1, at, (1, 0, 0), (0, 0, 1), m["print"], arts["badge"][0]),
    ]


def lamps(m, arts):
    out = []
    for name, z in zip(NAMES, lamp_rows(), strict=True):
        a, b = LAMP_X
        lens = slab(
            "lens",
            a + 0.05,
            b - 0.05,
            FRONT + 2.8,
            FRONT + 4.9,
            z - 1.2,
            z + 1.15,
            m["lens_" + ("pwr" if name == "PWR" else "a")],
        )
        out += tag(f"lamp_{name.lower()}", lens)
        rect, aspect = arts["w_" + name]
        h = CAP
        out.append(
            geo.decal(
                "d_word",
                h * aspect,
                h,
                (44.9 - h * aspect / 2, FRONT - 0.08, z - 0.1),
                (1, 0, 0),
                (0, 0, 1),
                m["decal"],
                rect,
            )
        )
    return out


def handle(m, x0, x1, z0, z1):
    return slab("handle", x0, x1, FRONT + 0.4, DRIVE + 1, z0, z1, m["key"], 1.1, 3)


def floppy(m, arts):
    """Front of the drive: grey bezel under an open slot, the lever above, a lattice of air slits with the lamp in it."""
    x0, x1, z0, z1 = WINDOW
    y, k = DRIVE, m["drive"]
    top = pz(497)
    low = slab("bezel", x0 - 0.5, x1 + 1.0, y, y + 13, z0 - 0.3, top, k, 0.5, 2)
    slits = [
        slab("c", px(a), px(b), y - 2, y + 3, pz(d), pz(c), None)
        for a, b in GRID
        for c, d in ((528, 532.5), (540, 544.5), (553, 557.5))
    ]
    geo.cut(low, slits, m["void"])
    out = [low]
    # the plate behind the lever, with an arrow cut either side of it, and the frame round the open slot
    plate = slab("lever_plate", px(641), px(803), y + 1.2, y + 7, pz(491), z1 + 1, k, 0.4, 2)
    geo.cut(
        plate, [geo.prism("c", [(px(a), pz(b)) for a, b in t], "y", y - 1, y + 1.7, None) for t in arrows()], m["bore"]
    )
    out.append(plate)
    out.append(slab("bezel", x0 - 0.5, px(633), y + 0.6, y + 13, top - 0.2, z1 + 1, k, 0.4, 1))
    out.append(slab("bezel", px(1258), x1 + 1.0, y + 0.6, y + 13, top - 0.2, z1 + 1.8, k, 0.4, 1))
    out.append(slab("throat", px(633), px(1258), y + 6.0, y + 13, top - 0.2, top + 0.9, m["void"]))
    # the photo looks past the slot into the drive: head carrier and screws in the dark
    out.append(slab("inner", px(930), px(1090), y + 30, y + 60, top + 3, top + 8, m["black"], 0.5, 1))
    out.append(slab("inner", px(880), px(1180), y + 24, y + 40, top + 1.4, top + 3.2, m["black"], 0.4, 1))
    out += [
        ports.turned(
            "inner",
            [(ports.circle(1.6, 8), y + 20), (ports.circle(1.6, 8), y + 24)],
            m["steel"],
            px(c),
            top + d,
            True,
            True,
        )
        for c, d in ((898, 6.0), (962, 1.6))
    ]
    out.append(handle(m, px(681), px(719), pz(584), pz(511)))
    turn = handle(m, px(683), px(725), pz(500), pz(431))
    hub = geo.cylinder("hub", 4.4, DRIVE + 0.2, DRIVE + 1.5, "y", m["key"], (PIVOT[0], PIVOT[2]), 16)
    out += tag("lever_floppy", turn, hub)
    # lamp in its black frame
    a, b, c, d = px(1154), px(1198), pz(557), pz(527)
    out.append(slab("lamp_frame", a, b, y - 0.15, y + 2, c, d, m["void"], 0.2, 1))
    out += tag(
        "lamp_floppy", slab("lens", px(1163), px(1191), y - 0.4, y + 1, pz(550), pz(535), m["lens_floppy"], 0.25, 2)
    )
    return out


def arrows():
    return [[(652, 455), (670, 444), (670, 466)], [(757, 455), (738, 444), (738, 466)]]


def dark(m):
    """The dark inside of the drive's bay."""
    x0, x1, z0, z1 = WINDOW
    y, v = DRIVE, m["void"]
    out = [
        slab("fill_bay", x0 - 1, x1 + 2, y + 66, y + 67, z0 - 2, H - 4, v),
        slab("fill_bay", x0 - 1, x1 + 2, y + 13, y + 67, z1 + 2.4, z1 + 3.4, v),
    ]
    out += [slab("fill_bay", x, x + 0.8, y + 13, y + 67, z0 - 2, z1 + 3, v) for x in (x0 - 1.2, x1 + 1.2)]
    return [*out, slab("fill_bay", x0 - 1, x1 + 2, y + 13, y + 67, pz(497) - 2, pz(497) - 1, v)]
