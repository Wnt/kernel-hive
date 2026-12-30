"""Connector field of the IBM 3278. It sits at the FRONT of the lower frame, on the viewer's left, behind the
front cover; every cable goes in there and leaves through the base. Also the keyboard cord with its plug.

The deck of the four connectors hangs from the sloping underside of the upper frame and faces down and forward.
It is built flat in a plane of its own (x across, z up the deck, front -Y) and tipped forward by `lay`.
"""

import math

import geo
import ports
from parts import mark

LEFT, WIDE, FACE = -171.0, 92.0, 186.0  # left edge, width and depth of the lower sheet
DECK, LEAN = (212.0, 147.0), 53.0  # rear lower edge of the deck, and how far it tips forward
IO, PRTR, RDR, KEYBD = -153.0, -133.5, -114.5, -94.5
MID = 32.0  # middle of the connectors, up the deck


def lay(ob):
    return geo.move(ob, (0, DECK[0], DECK[1]), (LEAN, 0, 0))


def point(x, v, out):
    """Machine position of a point v up the deck and `out` in front of it."""
    s, c = math.sin(math.radians(LEAN)), math.cos(math.radians(LEAN))
    return (x, DECK[0] - v * s - out * c, DECK[1] + v * c - out * s)


def dpin(x, y, z, w, h, mat):
    """D-shaped shell standing upright."""
    pts = [(b, a) for a, b in ports.dshape(w, h)]
    return geo.prism("dshell", ports.at(pts, x, z), "y", y - 5.8, y, mat, 0.4, 1)


def field(m, arts):
    c, parts, deck = m["chrome"], [], []
    # deck: sheet with four openings; two of them are closed by covers
    sheet = geo.box("deck", (WIDE, 1.2, 66), (LEFT + WIDE / 2, 0.6, 0), c, 0)
    for x in (IO, KEYBD):
        geo.cut(sheet, [geo.prism("s", geo.rrect(14, 47, 3, 3, x, MID), "y", -4, 4, None)], c)
    deck.append(sheet)
    for x in (PRTR, RDR):
        deck.append(geo.prism("blank", geo.rrect(15, 46, 3, 4, x, MID), "y", -1.3, 0, c, 0.7, 2))
        deck.append(geo.box("tongue", (1.6, 3.2, 9), (x, -2.6, MID - 5), m["steel"], 0.5, 1))
        deck += [geo.cylinder("rivet", 1.9, -1.7, 0, "y", m["zinc"], (x, MID + s * 26.5), 10, 0.6) for s in (-1, 1)]
    # I/O: BNC on a black insulating plate, with the disc capacitor soldered across it
    deck.append(geo.box("insulator", (17, 1.4, 50), (IO, -0.7, MID - 25), m["dark"], 0.5, 1))
    z = MID - 8
    steps = [(0, 8.0), (-1.8, 8.0), (-1.8, 6.6), (-3.4, 6.6), (-3.4, 5.4), (-6, 5.4), (-6, 4.85), (-17, 4.85), (-17, 4.0), (-7, 4.0)]
    deck.append(ports.turned("bnc", [(ports.circle(r, 24), y) for y, r in steps], m["steel"], IO, z))
    deck.append(geo.cylinder("bncpin", 0.8, -14, -6, "y", m["gold"], (IO, z), 8))
    deck.append(geo.cylinder("bncwell", 3.9, -7.2, -6.6, "y", m["white"], (IO, z), 16))
    deck += [geo.box("lug", (2, 2, 2), (IO + s * 5.3, -13, z - 1), m["steel"], 0.6, 1) for s in (-1, 1)]
    disc = geo.cylinder("disc", 9.5, -2.2, 2.2, "y", m["disc"], (0, 0), 24, 1.5)
    deck.append(geo.move(disc, (IO + 9, -9, MID + 9), (18, 0, 38)))
    # KEYBD: 25-way female D connector standing upright
    deck.append(geo.prism("dflange", geo.rrect(12.6, 53, 1.6, 3, KEYBD, MID), "y", -1.2, 0, m["gold"], 0.3, 1))
    deck.append(dpin(KEYBD, -1, MID, 38.6, 8.0, m["gold"]))
    deck.append(mark(m, arts, "dfemale", 8.0, (KEYBD, -6.86, MID), (0, 0, 1), (-1, 0, 0)))
    deck += [geo.cylinder("post", 2.4, -5.2, 0, "y", m["zinc"], (KEYBD, MID + s * 23.5), 6, 0.3) for s in (-1, 1)]
    parts += [lay(p) for p in deck]
    # rounded edge between deck and lower sheet
    parts.append(geo.cylinder("ridge", 5.0, LEFT, LEFT + WIDE, "x", c, (FACE + 3.6, 127.0), 20))
    parts.append(geo.box("lowsheet", (WIDE, 1.2, 94), (LEFT + WIDE / 2, FACE + 0.6, 32), c, 0))
    parts.append(geo.box("sill", (WIDE, 10, 6), (LEFT + WIDE / 2, FACE - 2, 30), c, 2, 2))
    y = FACE - 0.12
    for n, x in (("t_io", -144.7), ("t_prtr", -125.0), ("t_rdr", -106.5), ("t_keybd", -89.4)):
        parts.append(mark(m, arts, n, 4.2, (x, y, 109)))
    # grey plate: mains inlet J1 and fuse F1
    px, pz = -165.0, 63.5
    plate = geo.prism("j1plate", geo.rrect(68, 30, 3, 4, px + 34.5, pz), "y", FACE - 1.6, FACE, m["slate"], 0.4, 1)
    lobe = geo.prism("j1lobe", geo.rrect(22, 49, 10.9, 6, px + 11.5, pz), "y", FACE - 1.62, FACE, m["slate"], 0.4, 1)
    parts += [plate, lobe]
    parts.append(geo.prism("j1rim", geo.rrect(15.5, 31, 6.5, 5, px + 11.5, pz), "y", FACE - 3.4, FACE - 1, m["dark"], 0.8, 2))
    parts.append(mark(m, arts, "inlet", 25, (px + 11.5, FACE - 3.46, pz)))
    y = FACE - 1.75
    for n, z in (("t_c", pz + 9), ("t_j1", pz), ("t_b", pz - 9)):
        parts.append(mark(m, arts, n, 4.0, (px + 24.5, y, z)))
    parts.append(geo.cylinder("fuse", 7.8, FACE - 15, FACE - 1, "y", m["dark"], (px + 41, pz - 2), 28, 0.9))
    parts.append(geo.cylinder("fusecap", 5.2, FACE - 15.7, FACE - 14, "y", m["slate"], (px + 41, pz - 2), 24, 0.3))
    parts.append(mark(m, arts, "slot", 9, (px + 41, FACE - 15.8, pz - 2), (0, 0, 1), (-1, 0, 0)))
    for n, z in (("t_f1", pz + 3.5), ("t_2a", pz - 2.6)):
        parts.append(mark(m, arts, n, 3.8, (px + (53.5 if n == "t_f1" else 58.5), y, z)))
    for x, z in ((px + 11.5, pz + 20), (px + 11.5, pz - 20), (px + 56, 41), (px + 11, 102)):
        parts.append(geo.cylinder("hexhead", 3.4, FACE - 5, FACE, "y", m["zinc"], (x, z), 6, 0.5))
    for x in (-143.0, -116.0):
        parts.append(geo.cylinder("hole", 1.9, FACE - 0.15, FACE + 0.6, "y", m["void"], (x, 102.5), 12))
    wing = geo.cylinder("wingnut", 4.6, FACE - 12, FACE, "y", m["dark"], (px + 65, 87), 14, 1)
    ear = geo.box("wing", (4.2, 4.4, 23), (0, 0, -11.5), m["dark"], 1.6, 2)
    parts += [wing, geo.move(ear, (px + 63, FACE - 14, 86), (0, 25, 0))]
    return parts + frame(m, arts)


def frame(m, arts):
    """Bent tube of the lower frame, cable retainer of spring wire, low-voltage shield with its labels."""
    c, w = m["chrome"], m["white"]
    bend = [(-52 - 14 * math.cos(math.radians(t)), FACE + 8, 37 - 14 * math.sin(math.radians(t))) for t in (0, 22, 45, 68, 90)]
    bar = geo.tube("framebar", [(-66, FACE + 8, 158), (-66, FACE + 8, 50), *bend, (-30, FACE + 8, 23), (186, FACE + 8, 23)], 6.0, c, 16, 1)
    flange = geo.box("flange", (12, 40, 102), (LEFT - 8, FACE + 6, 30), c, 3, 2)
    clip = geo.box("clip", (16, 2.4, 47), (-69, FACE - 1.2, 87), c, 0.8, 1)
    lip = geo.box("cliplip", (16, 6, 7), (-69, FACE - 3, 84), c, 1.4, 2)
    y = FACE - 21  # it runs in front of the plugs and holds their cords
    wire = geo.tube("retainer", [(-182, y + 8, 134), (-184, y + 4, 143), (-179, y, 147), (-172, y, 141), (-167, y, 133), (-160, y, 131), (-120, y, 134),
                                 (-92, y, 135), (-86, y, 131), (-84, y, 100), (-81, y, 95), (-77, y, 100), (-77, y + 1, 132), (-77, y + 2, 156),
                                 (-71, y + 2, 164), (-63, y + 2, 161), (-65, y + 2, 153), (-76, y + 2, 146)], 1.6, m["dark"], 8, 4)  # fmt: skip
    x0, x1 = -57.0, 182.0
    mid, wide = (x0 + x1) / 2, x1 - x0
    shield = geo.box("shield", (wide, 44, 109), (mid, FACE + 22, 32), w, 4, 3)
    n = 26
    geo.cut(shield, [geo.box("s", (5.2, 8, 15), (-27 + 7.4 * i, FACE, 122), None, 0) for i in range(n)], m["void"])
    screw = [geo.prism("screwwell", geo.rrect(13, 11, 5.4, 5, 51, 111), "y", FACE - 0.3, FACE + 1, w, 0.2, 1),
             geo.cylinder("hexhead", 3.6, FACE - 3, FACE, "y", m["gold"], (48.6, 111), 6, 0.5)]
    # upper half: follows the slope of the underside forward and up, over the grille of the front cover
    hood = geo.box("hood", (wide - 6, 118, 5), (0, -59, 0), w, 1.6, 2)
    geo.cut(hood, [geo.box("s", (5.4, 54, 3), (-31 - mid + 7.65 * i, -37, -1.2), None, 0) for i in range(n)], m["void"])
    geo.move(hood, (mid, FACE + 4, 144), (-18, 0, 0))
    y = FACE - 0.12
    labels = [mark(m, arts, "rating", 22.6, (-15.2, y, 50)), mark(m, arts, "approval", 20.6, (38, y, 49.2))]
    # both halves are one moulding: the ledge between them
    ledge = geo.box("ledge", (wide - 6, 24, 13), (mid, FACE + 11, 136.5), w, 2, 2)
    return [bar, flange, clip, lip, wire, shield, hood, ledge, *screw, *labels]


# --- keyboard cord ----------------------------------------------------------------------


def even(pts, step=9.0, rounds=60):
    """The same route in even steps, its corners eased: a stiff cord."""
    out = [pts[0]]
    for a, b in zip(pts, pts[1:], strict=False):
        n = max(1, round(math.dist(a, b) / step))
        out += [tuple(p + (q - p) * i / n for p, q in zip(a, b, strict=True)) for i in range(1, n + 1)]
    for _ in range(rounds):
        mid = [tuple((p + 2 * q + r) / 4 for p, q, r in zip(*t, strict=True)) for t in zip(out, out[1:], out[2:], strict=False)]
        out = [out[0], *mid, out[-1]]
    return out


def cord(m, arts, start, off):
    """Ribbed black cord from the keyboard to KEYBD. `start` is where it leaves the keyboard (desk frame),
    `off` moves the terminal to the desk. Under the front cover, through the opening in the base's front."""
    k, parts, plug = m["dark"], [], []
    # plug: black body on the gilt shell, its cord leaving at the lower end
    plug.append(dpin(KEYBD, -7.5, MID, 40.2, 9.6, m["gold"]))
    plug.append(geo.prism("plugplate", geo.rrect(12.6, 53, 1.4, 3, KEYBD, MID), "y", -14.4, -13.2, m["gold"], 0.3, 1))
    body = [(-14, 5), (-14, 59), (-30, 59), (-40, 52), (-40, 16), (-31, 5)]
    plug.append(geo.prism("plugbody", body, "x", KEYBD - 8.2, KEYBD + 8.2, k, 1.4, 2))
    plug += [geo.box("rib", (17.2, 1.0, 34), (KEYBD, -y, 18), k, 0.4, 1) for y in (20, 24, 28)]
    parts += [lay(p) for p in plug]
    a, b, c = point(KEYBD, 12, 36), (KEYBD, 176, 116), (KEYBD - 1, 170, 98)
    pts = [a, b, c, (KEYBD - 4, 166, 78), (KEYBD - 12, 163, 50), (KEYBD - 22, 163, 24), (KEYBD - 28, 163, 7),
           (KEYBD - 33, 153, 4.4), (KEYBD - 40, 132, 4.4)]  # under the front cover, whose edge is at z 13
    world = [tuple(p + q for p, q in zip(p3, off, strict=True)) for p3 in pts]
    for p in parts:
        geo.move(p, off)
    top = even(world[:5], 7.0, 12)
    parts.append(geo.tube("braid", top[: len(top) // 2 + 1], 3.4, m["braid"], 14, 1))
    parts.append(geo.tube("ferrule", top[len(top) // 2 - 3 : len(top) // 2 - 1], 4.7, m["ferrule"], 14, 1))
    x, y, z = start
    ex, ey, ez = world[-1]
    run = [(x, y - 24, z), (x, y - 2, z)]
    for i in range(1, 6):
        t = i / 6
        u = t * t * (3 - 2 * t)
        run.append((x + (ex - x) * u, y + (ey - y) * t, max(4.4, z - (z - 4.4) * 4 * t)))
    parts.append(geo.tube("cord", [*even(run + world[:3:-1], 6.0, 5), *reversed(top[len(top) // 2 :])][:-1] + [top[len(top) // 2 - 1]], 4.3, k, 14, 1))
    for p in parts[-3:]:
        geo.shade(p, math.radians(70))
    return parts
