"""Connectors on the rear of the Ultra 80, and those the Blade 1000 shares with it. All places are pixels of Sun's rear photo
(kasikirja-U80_rear_zoom.jpg), read off enlargements; kinds and names come from the service manual 805-6618, figure "rear view".

The board's connectors stand on end: their long axis is vertical, the wide side of every D towards the access panel.
"""

import geo
import ports as pt
from machines.ultra20 import desk as ultra
from machines.ultra80 import case as uc
from machines.ultra20 import ports as up
from parts import mark

RIGHT = (-1, 0, 0)  # reading direction of print on the rear
DEEP = uc.YB - 2.2  # face of card brackets and board connectors, behind the sheet


def upright(parts, px, py):
    """Stand a connector that was built lying at the origin on its end at a place of the photo."""
    return [geo.move(p, (uc.rx(px), 0, uc.rz(py)), (0, -90, 0)) for p in parts]


def slot_cut(px, py, w, h, r=1.5):
    """Opening for an upright connector: w across, h up."""
    return geo.prism("c", geo.rrect(w, h, r, 3, uc.rx(px), uc.rz(py)), "y", uc.YB - 6, uc.YB + 6, None)


def dog_bone(px, py, w, h, tall, t=8.2):
    """The usual opening of a D connector on its end: a body and a tongue at each jack post."""
    q = [(w / 2, -h / 2), (w / 2, h / 2), (t / 2, h / 2), (t / 2, tall / 2), (-t / 2, tall / 2), (-t / 2, h / 2)]
    q += [(-w / 2, h / 2), (-w / 2, -h / 2), (-t / 2, -h / 2), (-t / 2, -tall / 2), (t / 2, -tall / 2), (t / 2, -h / 2)]
    return geo.prism("c", pt.at(pt.rounded(q, 2.6, 3), uc.rx(px), uc.rz(py)), "y", uc.YB - 6, uc.YB + 6, None)


def db25(m, arts, px, py, posts=True):
    p = pt.dsub(m, arts, 25, 0, 0, uc.YB - 1.0, "db25", posts=posts)
    p.append(uc.box("flange", -26.5, 26.5, uc.YB - 1.4, uc.YB - 0.5, -6.6, 6.2, m["steel"], 0))
    return upright(p, px, py)


def scsi68(m, arts, px, py):
    """Wide SCSI: a D shell 46 mm long with two cheeks and jack screws, 68 contacts."""
    y = uc.YB - 1.0
    o, f = pt.dshape(48.0, 10.6, 1.2), pt.dshape(43.0, 5.4, 0.8)
    p = [pt.turned("hdshell", [(o, y - 1), (o, y + 4.8), (pt.dshape(47.4, 10.0, 1.0), y + 5.3), (f, y + 5.3), (f, y + 1)], m["steel"], 0, 0)]
    p.append(pt.plate("hdface", f, 0, 0, y + 3.8, m["print"], arts["wide68"][0], (43.4, 5.8)))
    p.append(uc.box("flange", -31.8, 31.8, y - 0.4, y + 0.5, -7.0, 7.0, m["steel"], 0))
    for s in (-1, 1):
        p.append(uc.box("cheek", s * 24.0 - 2.4, s * 24.0 + 1.8, y - 0.8, y + 3.4, -6.0, 6.0, m["steel"], 0.6, 1))
        p += [pt.standoff(m, s * 28.8, 0, y - 0.4, 4.2, 3.0)]
    return upright(p, px, py)


def modular(m, px, py):
    """Shielded RJ45, contacts towards the access panel, with the spring fingers of its shield."""
    p = pt.rj45(m, 0, 0, uc.YB + 0.5, 16.6, 16.4)
    for a, b, w, h in ((0, 8.5, 5, 0.9), (0, -8.5, 5, 0.9), (8.6, 0, 0.9, 5), (-8.6, 0, 0.9, 5)):
        p.append(uc.box("finger", a - w / 2, a + w / 2, uc.YB - 1, uc.YB + 1.1, b - h / 2, b + h / 2, m["steel"], 0.3, 1))
    return upright(p, px, py)


def bracket(m, arts, i, cuts=(), tone="card"):
    """Card bracket in slot i with its openings."""
    a, b = uc.rx(uc.CARD[1]), uc.rx(uc.CARD[0])
    z = uc.card_z(i)
    ob = uc.box("bracket", a - 4, b - 0.6, DEEP - 1.0, DEEP, z - 7, z + 7, None, 0)
    if cuts:
        geo.cut(ob, list(cuts))
    return ultra.paint(ob, m, arts, tone)


def dots(m, i, spots, r=1.55):
    """Round ventilation holes of a bracket, with the dark behind them."""
    z = uc.rz(uc.CARD[2] + uc.CARD[3] * i)
    return [geo.cylinder("c", r, DEEP - 5, DEEP + 5, "y", None, (uc.rx(px), z + dz), 8) for px, dz in spots]


def audio_card(m, arts, i=0):
    """Audio module: headphones, line out, line in, microphone, with air holes round them."""
    spots = [(x, dz) for x in (414, 429.6) for dz in (3.9, -4.6)] + [(421.6, -0.6)]
    spots += [(x, dz) for x in (635.5, 651) for dz in (4.6, -3.7)] + [(643.6, 0.5)]
    cuts = dots(m, i, spots) + dots(m, i, [(q, -0.6) for q in (454.8, 499.2, 543, 588)], 2.6) + dots(m, i, [(q, -0.6) for q in (476.8, 521, 566)], 1.7)
    out = [bracket(m, arts, i, cuts)]
    z = uc.card_z(i) - 0.7
    for px in (454.8, 499.2, 543, 588):
        out += pt.jack(m, uc.rx(px), z, DEEP, 3.4, 1.8, 2.0)
    for px in (396, 615.5):
        out += up.rivet(m, uc.rx(px), z + 1.2, DEEP, 1.9)
    return out


def graphics_card(m, arts, i=1):
    """Creator / Elite 3D: stereo socket and 13W3 monitor socket."""
    z = uc.card_z(i) - 0.7
    slots = [geo.prism("c", geo.rrect(w, h, w / 2.1, 3, uc.rx(px), z + dz), "y", DEEP - 5, DEEP + 5, None)
             for px, w, h, dz in ((411.8, 1.9, 4.4, 0), (459.6, 1.9, 4.4, 0), (623.5, 3.0, 7.0, 0), (661.5, 3.0, 7.4, 2.0))]  # fmt: skip
    slots.append(geo.cylinder("c", 5.2, DEEP - 5, DEEP + 5, "y", None, (uc.rx(436), z), 20))
    out = [bracket(m, arts, i, slots)]
    out += pt.minidin(m, arts, uc.rx(436), z, DEEP, r=4.75, ln=1.6)
    out += pt.dsub(m, arts, 25, uc.rx(540), z, DEEP, "13w3", posts=False)
    for px in (472.5, 608):
        out += up.phillips(m, arts, uc.rx(px), z, DEEP, 2.7, 1.6)
    for px in (396.5, 641.5):
        out += up.rivet(m, uc.rx(px), z, DEEP, 1.9)
    return out


def printed(m, arts, items, dy=0.2):
    """Icons (name, px, py) in their 9 x 7 mm fields."""
    out = []
    for n, px, py in items:
        out.append(mark(m, arts, "i_" + n, 7.0, (uc.rx(px), uc.YB + dy, uc.rz(py)), RIGHT))
    return out


COMMON = [("phones", 433.5, 811), ("out", 498, 811), ("in", 544, 811), ("mic", 626, 809), ("mon0", 359.5, 911), ("mon1", 359.5, 1018),
          ("slash", 362, 1032), ("pci4", 360, 1047), ("pci3", 360, 1093.5), ("pci2", 360, 1154), ("pci166", 360, 1204)]  # fmt: skip


def ports(m, arts):
    """(cutters for the sheet, parts) of the Ultra 80's own column of connectors."""
    cuts = [dog_bone(379, 175, 13.2, 42.0, 54.0), dog_bone(432, 175, 13.2, 42.0, 54.0), dog_bone(432, 353, 13.2, 42.0, 54.0),
            dog_bone(373, 352, 14.6, 52.5, 64.8), slot_cut(377, 498, 12.8, 12.8, 6.3), slot_cut(378, 613, 17.6, 17.8, 0.6)]  # fmt: skip
    out = [*db25(m, arts, 379, 175), *db25(m, arts, 432, 175), *db25(m, arts, 432, 353), *scsi68(m, arts, 373, 352)]
    out += upright(pt.minidin(m, arts, 0, 0, uc.YB, r=4.75, ln=0.9), 377, 498)
    out += modular(m, 378, 613)
    out += printed(m, arts, [("scsi", 401, 353), ("par", 462, 353), ("kbd", 377.5, 470), ("tp", 378, 573), *COMMON])
    out += printed(m, arts, [("sA", 380, 88), ("sB", 433, 88), ("arrow", 354, 455), ("arrow", 354, 808)])
    return cuts, out


def sticker(m, arts):
    """Part-number label below the fan vent, and the type label under the machine where its art is given."""
    x, z = uc.rx(574.5), uc.rz(398)
    pm = {**m, "decal": m["print"]}
    out = [mark(pm, arts, "label", 22.0, (x, uc.YB + 0.2, z), RIGHT)]
    if "type" in arts:
        out.append(mark(pm, arts, "type", 107.0, (-37.0, 181.5, uc.FOOT + 3.25), (0, -1, 0), (-1, 0, 0)))
    return out
