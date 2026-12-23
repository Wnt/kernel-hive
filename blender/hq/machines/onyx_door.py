"""Front doors of the Onyx rack: louvres that run round both corners, the purple band, the badge and the logo.
Heights are read from rack-ronyx.jpg with its camera solved on SGI's size."""

import geo

from machines.onyx_shape import W, belt, dee, hinge_door, holed, label, pan, plate, print_on, slab, tray

UP_TOPS = (1494, 1459, 1425), (1178, 1145, 1111, 1078, 1045, 1011)  # upper edge of every opening, 16.5 mm high
HINGES = (120, 765, 1010, 1520)  # heights of the four cast hinges
RISE = 16.5  # what a slat climbs on its 33 mm, from the width of the light strips in rack-ronyx.jpg
LOW = (565, 531, 497, 465, 431, 397, 363, 330, 297, 263, 230, 196, 162, 128, 94)  # lower edge of every opening, 16 mm high
MULLIONS = ((-332, -313), (-118, -97), (97, 118), (313, 332))
WINDOW = (-208, -57, 810, 907)
GLASS = (-198, -60, 817, 891)


def louvres(m, name, openings):
    """Bars between the openings, and the frame 12 mm behind them that leaves three windows in front and one in each side."""
    p = m["plastic"]
    openings = sorted(openings)
    out = [belt(f"{name}_bar", a[1], b[0], 12, p) for a, b in zip(openings, openings[1:])]
    z0, z1 = openings[0][0] - 6, openings[-1][1] + 6
    for x0, x1 in MULLIONS:
        end = abs(x0 + x1) > 600
        out.append(slab(f"{name}_mullion", x0, x1, 12, 75 if end else 32, z0, z1, p))
    for s in (-1, 1):
        gaps = [q for h in HINGES if s < 0 and z0 - 33 < h < z1 for q in (h - 34, h + 34)]  # the hinges take its place
        ends = [z0, *gaps, z1]
        out += [slab(f"{name}_mullion", s * 320, s * 332.5, 125, 139, a, b, p) for a, b in zip(ends[::2], ends[1::2]) if b > a]
    # Every bar runs back as a slat that climbs inwards: from outside and above the photo shows its lit face and nothing behind,
    # from below (upper door) and from inside, looking down (rack-rols.jpg), one sees through.
    for z in (a - 0.8 for a, _ in openings):
        out.append(geo.prism(f"{name}_slat", [(11, z - 4), (11, z), (44, z + RISE), (44, z + RISE - 4)], "x", -332, 332, p))
        out += [geo.prism(f"{name}_slat", [(s * 333.6, z - 4), (s * 333.6, z), (s * 303, z + 15), (s * 303, z + 11)], "y", 76, 124, p) for s in (-1, 1) if s > 0 or all(abs(z + 8 - h) > 42 for h in HINGES)]
    return out


def handle(m, ob, y0, y1, z0, z1):
    geo.cut(ob, [slab("c", W - 8, W + 4, y0, y1, z0, z1, None)])
    return tray("door_handle", W - 3.4, y0, y1, z0, z1, 22, m["plastic"])


def foam(m, z0, z1):
    """Grey strip along the rim that meets the frame."""
    out = [slab("door_foam", 322, 336, 139.6, 149.6, z0 + 12, z1 - 12, m["foam"])]
    cuts = [z0 + 12, *(c for h in HINGES if z0 < h < z1 for c in (h - 35, h + 35)), z1 - 12]  # left strip stops at the hinges
    out += [slab("door_foam", -336, -322, 139.6, 149.6, a, b, m["foam"]) for a, b in zip(cuts[::2], cuts[1::2]) if b - a > 5]
    return [*out, slab("door_foam", -266, 321, 139.6, 149.6, z1 - 26, z1 - 12, m["foam"])]


def upper(m, arts):
    p = m["plastic"]
    top, low = ([(z - 16.5, z) for z in g] for g in UP_TOPS)
    out = [belt("door_upper", 945, low[-1][0], 3.5, p), belt("door_upper", low[0][1], top[-1][0], 3.5, p), belt("door_upper", top[0][1], 1575, 3.5, p, r=3)]
    out.append(handle(m, out[1], 80, 135, 1206, 1351))
    out += [dee("door_upper_lid", 1571, 1574.8, 3.4, p), dee("door_upper_floor", 945.3, 949, 3.4, p), slab("door_upper_lip", -338, 338, 136, 139, 931.5, 946, p)]
    out += louvres(m, "door_upper", low) + louvres(m, "door_upper", top) + foam(m, 945, 1575)
    out += hinge_door(m, -1, 1010) + hinge_door(m, -1, 1520)
    # behind the three top openings and the first of the lower group the photo is dark although bright sheet lies in line: something in the door covers them
    out.append(slab("door_upper_baffle", -333, 333, 66, 68, 1164, 1568, m["black"]))
    y = -0.25
    out.append(label(m, arts, "cube", 55.4, -272.1, y, 1338.5))
    out.append(label(m, arts, "logo", 128.9, -174.6, y, 1338.0))
    out.append(label(m, arts, "logo2", 81.2, -198.8, y, 1322.4))
    return out


def band(m, arts):
    p = m["plastic"]
    x = 342
    face = holed("band", -x, x, 798, 930, 33, [WINDOW], m["print"], 3, sign=-1)
    print_on(face, arts["band"][0], (-x, x, 798, 930))
    out = [face, slab("band_frame", -x, -x + 3, 33.5, 140, 797, 930, p), slab("band_frame", x - 3, x, 33.5, 140, 797, 930, p)]
    out.append(slab("band_frame", -x, x, 33.5, 140, 927, 930.4, p, 1))

    def ring(b, y):
        return geo.xz([(b[1], b[2]), (b[1], b[3]), (b[0], b[3]), (b[0], b[2])], y)

    out.append(geo.loft("band_bezel", [ring(WINDOW, 33.2), ring(GLASS, 50)], m["foam"], False, False))
    g = GLASS
    out.append(geo.face("band_display", [(g[0], 49, g[2]), (g[1], 49, g[2]), (g[1], 49, g[3]), (g[0], 49, g[3])], (0, -1, 0), m["lcd"]))
    # the system controller hangs behind the band, inside the door
    out.append(pan("system_controller", -298, 300, 803, 924, 136, 82, m["chromate"], sign=1, t=1.2, r=1.5, corner=1.5))
    out.append(slab("system_controller", -296, 298, 53.4, 54.6, 805, 922, m["chromate"]))
    return out


def lower(m, arts):
    p = m["plastic"]
    openings = [(z, z + 16) for z in LOW]
    out = [belt("door_lower", 25, LOW[-1], 3.5, p), belt("door_lower", LOW[0] + 16, 797, 3.5, p, r=2.5)]
    out.append(handle(m, out[1], 85, 135, 595, 739))
    out += [dee("door_lower_floor", 25.3, 29, 3.4, p), dee("door_lower_shelf", 793, 796.8, 3.4, p)]
    out += louvres(m, "door_lower", openings) + foam(m, 25, 797) + band(m, arts)
    out += hinge_door(m, -1, 120) + hinge_door(m, -1, 765)
    out += [plate("badge", 197, 267.5, 752.5, 768, -1.0, 0.5, 0.8, p), label(m, arts, "badge", 70.1, 232.25, -1.15, 760.25, h=15.2)]
    return out
