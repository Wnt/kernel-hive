"""What the sliding panel of the Silicon Graphics 540 uncovers: the drives in their black frame, reset and power, and the CD tray that comes out.

Positions from the straight photo of the open front; the sizes of the drives are the standard ones."""

import geo

from machines.sgi540 import kit as k
from machines.fuel.kit import chain, smooth
from machines.shared.ibm_live import gather, tag
from machines.sgi540.case import CENTRE, DROP, SLIDE

FACE = 116.0  # front of the drives
WALL = FACE + 3.0  # the black frame round them
CD_X, CD_TOP = 16.7, 559.0
TRAY_X = 15.05  # middle of the tray's front
DOOR, TRAY = "door_front", "tray_cd"
OUT = 138.0
FOOT, HEAD = 540.6, 554.0
AT = {"floppy": (4.4, 611.0), "option": (4.4, 580.0)}

PARTS = {
    "lamp_power": {"on": "#c8f03c"},
    "lamp_fd0": {"on": "#5cf05a", "behind": DOOR},
    "lamp_cd": {"on": "#ffb02e", "behind": DOOR},
    **{f"lamp_{n}": {"on": "#8cf24a"} for n in ("num", "caps", "scroll")},
    DOOR: {"name": "Sliding panel", "open": {"move": DROP, "axis": (1, 0, 0), "deg": SLIDE, "time": 1.0}},
    TRAY: {"name": "CD-ROM tray", "open": {"move": (0, -OUT, 0), "time": 1.6}, "behind": DOOR},
    "button_cd": {"press": (0, 1.2, 0), "works": TRAY, "behind": DOOR},
}


def G(px, pz):
    """Reads the photo of the open front."""
    return (px - 774) / 3.39, k.FOOT + (2230 - pz) / 3.39


def rect(x0, z0, x1, z1, y0, y1, mat, r=0.4):
    """Block from photo corners."""
    (a, b), (c, d) = G(x0, z1), G(x1, z0)
    return geo.box("bezel", (c - a, y1 - y0, d - b), ((a + c) / 2, (y0 + y1) / 2, b), mat, r, 1)


def slot(ob, x0, z0, x1, z1, y0, y1, mat):
    (a, b), (c, d) = G(x0, z1), G(x1, z0)
    geo.cut(ob, [geo.box("s", (c - a, y1 - y0, d - b), ((a + c) / 2, (y0 + y1) / 2, b), None, 0)], mat)


def named(obs, name):
    for ob in obs:
        ob.name = name
    return obs


def floppy(m):
    x, z = AT["floppy"]
    body = geo.box("floppy", (101.6, 10, 25.4), (x, FACE + 5, z - 12.7), m["drive"], 0.8, 2)
    slot(body, 637, 236, 949, 250, FACE - 2, FACE + 9, m["void"])
    slot(body, 731, 262, 848, 292, FACE - 2, FACE + 3.5, m["drivelip"])
    flap = rect(731, 222, 848, 262, FACE - 1.4, FACE + 2, m["drivelip"], 0.7)
    button = rect(870, 276, 909, 296, FACE - 2.4, FACE + 2, m["drivelip"], 0.6)
    lamp = tag("lamp_fd0", rect(686, 276, 705, 288, FACE - 0.4, FACE + 1, m["lampoff"], 0.3))
    return named([body, flap, button], "floppy") + lamp


def option(m):
    x, z = AT["option"]
    body = geo.box("optionbay", (101.6, 4, 26.6), (x, FACE + 2.6, z - 13.3), m["drivelip"], 0.8, 2)
    ears = [
        geo.box("optionbay", (1.6, 1.4, 14), (x + s * 49.2, FACE + 0.3, z - 9), m["drive"], 0.3, 1) for s in (-1, 1)
    ]
    return [body, *ears]


def cdrom(m, arts):
    body = geo.box("cdrom", (148, 9, 41.3), (CD_X, FACE + 4.5, CD_TOP - 41.3), m["drive"], 0.9, 2)
    slot(body, 603, 438, 1047, 510, FACE - 2, FACE + 20, m["void"])
    door = rect(605.5, 440.5, 1044.5, 507.5, FACE - 1.0, FACE + 2.4, m["drive"], 0.6)
    frame = rect(616, 449, 1034, 499, FACE - 1.35, FACE + 1, m["drivelip"], 0.5)
    r, asp = arts["disc"]
    x, z = G(824, 474)
    mark = geo.decal("d_disc", 3.6 * asp, 3.6, (x, FACE - 1.42, z), (1, 0, 0), (0, 0, 1), m["decal"], r)
    jx, jz = G(619, 545)
    out = [
        geo.cylinder("cdrom", 2.6, FACE - 0.7, FACE + 1, "y", m["black"], (jx, jz), 14, 0.3),
        geo.cylinder("cdrom", 1.6, FACE - 0.75, FACE + 0.4, "y", m["void"], (jx, jz), 10),
    ]
    out.append(rect(652, 538, 696, 552, FACE - 1.2, FACE + 1, m["dark"], 0.5))
    px, pz = G(811, 529)
    out.append(geo.cylinder("cdrom", 0.8, FACE - 0.05, FACE + 1, "y", m["void"], (px, pz), 8))
    lamp = tag("lamp_cd", rect(740, 540, 766, 549, FACE - 0.4, FACE + 1, m["lampoff"], 0.3))
    (a, b), (c, d) = G(960, 565), G(1027, 545)
    push = geo.prism(
        "cdrom",
        [(px + (a + c) / 2, pz + (b + d) / 2) for px, pz in geo.rrect(c - a, d - b, 2.7, 3)],
        "y",
        FACE - 2.2,
        FACE + 1,
        m["drivelip"],
        0.5,
        1,
    )
    r, asp = arts["eject"]
    sign = geo.decal(
        "d_eject", 2.6 * asp, 2.6, ((a + c) / 2, FACE - 2.27, (b + d) / 2), (1, 0, 0), (0, 0, 1), m["decal"], r
    )
    return (
        named([body, *out], "cdrom")
        + lamp
        + tag("button_cd", push, sign)
        + tag(TRAY, *named([door, frame], "cdrom"), mark)
    )


def tray(m):
    """The tray behind its front: hollows for discs of 12 and 8 cm, the hole of the spindle and the laser's slot."""
    w, length, y0 = 127.0, 150.0, FACE + 2.0
    x, spindle = TRAY_X, y0 + 71.0
    deck = geo.box("fill_tray", (w, length, HEAD - FOOT), (x, y0 + length / 2, FOOT), m["deck"], 0.5, 1)
    for r, deep in ((60.3, 1.9), (41.0, 3.0)):
        geo.cut(deck, [geo.cylinder("s", r, HEAD - deep, HEAD + 4, "z", None, (x, spindle), 44)], m["deck"])
    arc = [(px, spindle - (23.0**2 - px * px) ** 0.5) for px in (-23, -20, -12, 0, 12, 20, 23)]
    hole = [
        *arc,
        (23, spindle + 14),
        (17.5, spindle + 20),
        (17.5, spindle + 60),
        (-17.5, spindle + 60),
        (-17.5, spindle + 20),
        (-23, spindle + 14),
    ]
    geo.cut(deck, [geo.prism("s", [(x + px, y) for px, y in hole], "z", FOOT - 2, HEAD + 4, None)], m["deck"])
    return tag(TRAY, deck)


def well(m):
    body = geo.box("fill_drive", (146, 165, 39), (CD_X, FACE + 9 + 82.5, CD_TOP - 40.2), m["dark"], 0)
    geo.cut(body, [geo.box("s", (132, 320, 19.2), (TRAY_X, FACE, FOOT - 2.4), None, 0)], m["void"])
    return [body]


def frame(m, arts):
    """The black frame: a deep field with the drives on the left, the switch panel standing further out on the right."""
    y = WALL
    out = [
        geo.prism(
            "bezel",
            [(-88, 497), (109, 497), (108, 588), (101, 606), (90, 620), (66, 638), (38, 646), (-88, 646)],
            "y",
            y,
            y + 3,
            m["bezel"],
        )
    ]
    x0, z0 = G(576, 430)
    x1, _ = G(1010, 430)
    out.append(
        geo.box("bezel", (x1 - x0 + 30, 16, 1.8), ((x0 + x1) / 2 - 15, y - 8, z0), m["bezel"], 0.5, 1)
    )  # ledge over the CD drive
    line = chain(
        [G(1012, 200), G(1012, 432), G(1112, 432)],
        smooth([G(1112, 400), G(1100, 330), G(1070, 262), G(1012, 200)], 8),
        r=1.5,
    )
    out.append(geo.prism("bezel", line, "y", FACE - 14, y + 1, m["bezel"], 0.8, 1))
    for q in ((612, 206, 966, 212), (612, 308, 966, 320), (606, 206, 612, 418), (966, 206, 974, 418)):
        out.append(rect(*q, y - 6, y + 1, m["bezel"], 0.5))
    for q in ((632, 146), (922, 173)):  # two dark knobs of the drive frame
        a, b = G(*q)
        out.append(geo.cylinder("bezel", 5.4, y - 6, y, "y", m["black"], (a, b), 14, 1.6))
    out.append(rect(718, 142, 862, 158, y - 9, y, m["drivelip"], 0.7))  # latch of the front cover
    f = FACE - 14
    a, b = G(1048, 272)
    out.append(geo.cylinder("bezel", 2.1, f - 0.4, f + 1, "y", m["drivelip"], (a, b), 12, 0.3))
    a, b = G(1046, 319)
    out.append(geo.cylinder("reset", 5.6, f - 2.2, f + 1, "y", m["black"], (a, b), 20, 0.6))
    out.append(geo.box("reset", (11.6, 1.6, 1.5), (a, f - 2.6, b - 0.75), m["drivelip"], 0.5, 1))
    a, b = G(1044, 380)
    out.append(geo.cylinder("power", 8.3, f - 1.2, f + 1, "y", m["black"], (a, b), 28, 0.6))
    out.append(geo.cylinder("power", 6.4, f - 2.6, f + 1, "y", m["drive"], (a, b), 24, 1.2))
    r, asp = arts["power"]
    out.append(geo.decal("d_power", 6.0 * asp, 6.0, (a, f - 2.68, b), (1, 0, 0), (0, 0, 1), m["decal"], r))
    return out


def wall(m):
    """Steel front of the chassis behind the slots, dark as it lies in shadow."""
    out = [geo.box("fill_front", (206, 1.2, 462), (6, 82, 33), m["bezel"], 0)]
    out.append(geo.box("fill_front", (206, 38, 1.2), (6, 101, 495), m["bezel"], 0))
    out.append(geo.box("fill_front", (1.2, 12, 122), (-88, 114, 497), m["bezel"], 0))
    out.append(geo.box("fill_front", (1.2, 20, 76), (108, 110, 497), m["bezel"], 0))
    return out


def controls(at, system, keyboard):
    x, y, z = CENTRE
    return gather({"system": system, "keyboard": keyboard}, PARTS, {DOOR: (at[0] + x, at[1] + y, z)})
