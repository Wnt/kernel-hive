"""The Blade 1000's own column of connectors: two double USB sockets, Ethernet, two IEEE 1394 and Fibre Channel, in place of the
Ultra 80's keyboard and Ethernet sockets. Serial, SCSI and parallel stand where they do on the Ultra 80.

Places: a point (X, Y) of kasikirja-SunBlade1000_rear_zoom.jpg is (1.296 X + 8, 1.296 Y - 12) in the Ultra 80 photo's pixels,
which `ultra80_case.rx/rz` turn into mm. Names: service manual 816-3217, figure of the rear panel (piirros-huolto-s46.png).
"""

import geo
from machines import ultra80_case as uc
from machines import ultra80_rear as rear
from parts import mark

USB = ((385.7, 498.7), (385.7, 555.0))
TP = (380.4, 616.7)
FW = ((379.6, 669.3), (379.6, 711.0))
FC = (377.8, 773.7)


def can(m, arts, name, h, pts, wide, px, py, deep, out=1.0):
    """Metal can of a socket with its printed face `deep` mm inside. pts, wide: inner and outer line, x to the right as seen from behind."""
    x, z = uc.rx(px), uc.rz(py)

    def at(p, y):
        return geo.xz([(x - a, z + b) for a, b in p], y)

    ob = geo.loft("can", [at(wide, uc.YB - 1), at(wide, uc.YB + out), at(pts, uc.YB + out), at(pts, uc.YB - deep)], m["steel"], False, False)
    return [ob, mark({**m, "decal": m["print"]}, arts, name, h, (x, uc.YB - deep + 0.02, z), rear.RIGHT)]


def fingers(m, px, py, w, h):
    """Spring fingers of the can, pressed against the sheet on all four sides."""
    x, z, out = uc.rx(px), uc.rz(py), []
    for a, b, u, v in ((0, h / 2, 4, 1.0), (0, -h / 2, 4, 1.0), (w / 2, 0, 1.0, 4), (-w / 2, 0, 1.0, 4)):
        out.append(uc.box("finger", x + a - u / 2, x + a + u / 2, uc.YB - 0.6, uc.YB + 0.9, z + b - v / 2, z + b + v / 2, m["steel"], 0))
    return out


def ports(m, arts):
    """(cutters for the sheet, parts)"""
    cuts = [rear.dog_bone(379, 175, 13.2, 42.0, 54.0), rear.dog_bone(432, 175, 13.2, 42.0, 54.0), rear.dog_bone(432, 353, 13.2, 42.0, 54.0),
            rear.dog_bone(373, 352, 14.6, 52.5, 64.8), rear.slot_cut(*TP, 17.6, 17.8, 0.6), rear.slot_cut(*FC, 8.8, 17.4, 0.4)]  # fmt: skip
    cuts += [rear.slot_cut(*p, 16.6, 14.8, 0.5) for p in USB] + [rear.slot_cut(*p, 14.2, 9.6, 0.5) for p in FW]
    out = [*rear.db25(m, arts, 379, 175), *rear.db25(m, arts, 432, 175), *rear.db25(m, arts, 432, 353), *rear.scsi68(m, arts, 373, 352)]
    for p in USB:
        out += can(m, arts, "usb2", 12.6, geo.rrect(14.5, 12.5, 0.3, 1), geo.rrect(15.7, 13.7, 0.5, 1), *p, 4.0) + fingers(m, *p, 16.0, 14.0)
        for dx in (-3.05, 4.25):  # the tongue of each socket
            x, z = uc.rx(p[0]) - dx, uc.rz(p[1])
            out.append(uc.box("tongue", x - 1.0, x + 1.0, uc.YB - 4.0, uc.YB + 0.2, z - 5.4, z + 5.4, m["dark"], 0.2, 1))
    out += rear.modular(m, *TP)
    inner = [(-5.9, -1.7), (-4.0, -3.6), (5.9, -3.6), (5.9, 3.6), (-4.0, 3.6), (-5.9, 1.7)]
    outer = [(-6.6, -2.0), (-4.3, -4.3), (6.6, -4.3), (6.6, 4.3), (-4.3, 4.3), (-6.6, 2.0)]
    for p in FW:
        out += can(m, arts, "fw", 7.4, inner, outer, *p, 3.0) + fingers(m, *p, 13.6, 8.9)
        x, z = uc.rx(p[0]), uc.rz(p[1])
        out.append(uc.box("tongue", x - 4.2, x + 3.0, uc.YB - 3.0, uc.YB, z - 1.1, z + 1.1, m["dark"], 0.2, 1))
    out += can(m, arts, "fc", 15.6, geo.rrect(6.9, 15.5, 0.3, 1), geo.rrect(8.0, 16.7, 0.4, 1), *FC, 4.0)
    x, z = uc.rx(FC[0]), uc.rz(FC[1])
    for dz in (-5.6, 0, 5.6):
        out.append(uc.box("finger", x - 4.6, x - 3.2, uc.YB - 0.6, uc.YB + 0.9, z + dz - 1.4, z + dz + 1.4, m["steel"], 0))
    for n, h, a, b, c, d in (("fr_usb", 45.7, 354.9, 414.8, 455.0, 585.3), ("fr_fw", 28.3, 354.9, 428.1, 650.0, 730.6)):
        out.append(mark(m, arts, n, h, (uc.rx((a + b) / 2), uc.YB + 0.2, uc.rz((c + d) / 2)), rear.RIGHT))
    out += rear.printed(m, arts, [("scsi", 401, 353), ("par", 462, 353), ("sA", 380, 88), ("sB", 433, 88), ("tp", 418, 613.5), ("fc", 405.5, 773), ("arrow", 352, 453),
                                  ("arrow", 354, 808), ("phones", 433.5, 811), ("out", 498, 811), ("in", 544, 811), ("mic", 626, 809),
                                  ("mon0", 363, 916), ("pci4", 363, 981), ("mon1", 363, 1031), ("pci3", 363, 1097), ("pci2", 363, 1152), ("pci166", 363, 1207)])  # fmt: skip
    for px, py in ((480, 117.6), (481, 305.5)):  # two punched slots beside the upper vent
        out.append(geo.prism("fill_slot", geo.rrect(3.0, 6.6, 0.5, 2, uc.rx(px), uc.rz(py)), "y", uc.YB - 1, uc.YB + 0.05, m["dark"]))
    return cuts, out
