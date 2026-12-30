"""What closes the front of the Onyx2 rack: covers of both modules, the controller door, the display console, disk door, intake baffle,
connector cover and the cable cover at the foot. All places read off the rectified photo onyx2-origin2000 (sources.md)."""

import geo

from machines.shared.ibm_live import tag
from machines.onyx2.shape import bent_label, bow, label, quarter, screws, slab, wall, xs

F = 62.0  # depth of the covers' face
WIN = (-165.0, 102.0, 1583.0, 1756.0)  # controller door of the graphics module
MSC = (-150.0, -62.0)  # controller behind it


def sag(x):
    """Lower edge of the controller door: lowest in the middle."""
    u = (x - (WIN[0] + WIN[1]) / 2) / (WIN[1] - WIN[0]) * 2
    return WIN[2] + 9 * u * u


def grille(m, name, x0, x1, zs, d0, deep, mat, t=3.6, drop=5.0):
    """Horizontal slats that follow the bow and lean down to the front."""
    out = []
    for z in zs:
        out.append(geo.loft(name, [[(x, d0 + bow(x), z), (x, d0 + bow(x), z + t), (x, d0 + deep + bow(x), z + t + drop), (x, d0 + deep + bow(x), z + drop)] for x in xs(x0, x1)], mat))
    return out


def controller(m, arts, n, x0, x1, z0, z1, d):
    """Module system controller: four lamps, eight-character display, key switch and two push buttons."""
    k = (z1 - z0) / 133
    out = [slab("msc", x0, x1, d, d + 60, z0, z1, m["black"], 1.5, 1), label(m, arts, "msc", x1 - x0 - 4, (x0 + x1) / 2, d - 0.15, (z0 + z1) / 2, h=z1 - z0 - 4)]
    out.append(slab("msc_display", x0 + 3, x1 - 9, d - 0.8, d, z0 + 75 * k, z0 + 88 * k, m["lcd"]))
    kx = x0 + (x1 - x0) * 0.42
    out += [geo.cylinder("msc_key", 10, d - 3, d, "y", m["steel"], (kx, z0 + 55 * k), 20), slab("msc_key", kx - 1.2, kx + 1.2, d - 14, d - 3, z0 + 49 * k, z0 + 61 * k, m["brass"], 0.4, 1),
            geo.cylinder("msc_button", 11, d - 2.5, d, "y", m["steel"], (kx, z0 + 24 * k), 20), geo.cylinder("msc_button", 6, d - 3, d - 2.4, "y", m["black"], (kx, z0 + 24 * k), 16)]  # fmt: skip
    for name, x, z in (("reset", 0.18, 117), ("nmi", 0.62, 117)):
        out.append(geo.cylinder("msc_push", 3.6, d - 1.5, d, "y", m["dark"], (x0 + (x1 - x0) * x, z0 + z * k), 12))
    for name, x, z in (("dc", 0.18, 106), ("fan", 0.18, 98), ("temp", 0.62, 106), ("hot", 0.62, 98)):
        led = geo.cylinder("msc_led", 1.9, d - 0.9, d, "y", m["dark"], (x0 + (x1 - x0) * x, z0 + z * k), 10)
        if name == "dc":
            out += tag("lamp_power" if n == 1 else "lamp_power_2", led)
        else:
            out.append(led)
    return out


def graphics_cover(m, arts):
    p = m["cover"]
    face = wall("gfx_cover", -292, 236, 1214, 1642, F, F + 5, p, 1.5, 22)
    geo.cut(face, [wall("s", WIN[0] - 1, WIN[1] + 1, sag, 1700, F - 30, F + 30, None, 0, 14)])
    out = [face, wall("gfx_cover_pocket", WIN[0] - 1, WIN[1] + 1, lambda x: sag(x) - 1, 1600, F + 22, F + 26, p, 0, 14)]
    out.append(wall("gfx_cover_pocket", WIN[0] - 1, WIN[1] + 1, lambda x: sag(x) - 2, sag, F + 1, F + 26, p, 0, 14))
    out += [wall("gfx_cover", -292, -272, 1640, 1766, F, F + 26, p, 0.8), wall("gfx_cover", -292, 236, 1757, 1767, F, F + 26, p, 0.8), wall("gfx_cover", 229, 236, 1640, 1766, F, F + 26, p, 0.8)]
    out += grille(m, "gfx_slat", -274, 232, (1652, 1672.5, 1693, 1713.5, 1734), F + 1, 26, p)
    for x in (MSC[0] - 12, MSC[1] + 8):  # the walls of the controller's well
        out.append(slab("gfx_cover_well", x, x + 4, F + 8, F + 62, 1596, 1756, p))
    out += [bent_label(m, arts, "cube", 18, -34, F, 1281), bent_label(m, arts, "sgi_word", 97, -34, F, 1252.5)]
    for z in (1300, 1500, 1700):
        out += [slab("cover_catch", x, x + 8, F + 34, F + 64, z, z + 14, m["dark"]) for x in (-284, 222)]
    return out


def graphics_door(m, arts):
    out = [wall("gfx_door", WIN[0] + 1.5, WIN[1] - 1.5, lambda x: sag(x) + 1.5, WIN[3], F - 5, F - 0.5, m["glass"], 1.0, 14)]
    out.append(bent_label(m, arts, "onyx2", 150, -31, F - 5, 1664))
    out += [slab("gfx_door_pin", WIN[0] + 3, WIN[0] + 9, F - 2 + bow(150), F + 9 + bow(150), z, z + 6, m["dark"]) for z in (1596, 1744)]
    return out


def console(m, arts):
    """Band right across the rack with the display console of the multimodule system controller."""
    p = m["band"]
    xe, d = -238, 14
    rings = []
    for ins, z in ((9, 1055), (3, 1057), (1, 1062), (-1, 1100), (-1, 1140), (1, 1178), (3, 1184), (26, 1196), (34, 1197)):
        out, inn = quarter(ins, xe, 92, step=40), quarter(33, xe, 92, step=40)
        n = min(len(out), len(inn))
        rings.append([(x, y + d, z) for x, y in out[:n] + inn[:n][::-1]])
    body = geo.loft("band", rings, p)
    parts = [body]
    lo = [(-221, 13, 1044), (113, 9, 1044), (113, 60, 1044), (-221, 60, 1044)]
    hi = [(-214, 26, 1190), (107, 20, 1190), (107, 60, 1190), (-214, 60, 1190)]
    lo, hi = ([(x, y - 9, z) for x, y, z in q] for q in (lo, hi))
    box = geo.hull("console", lo, hi, m["console"], 4.0, 3)

    def face(x, z):
        """Depth of the sloping front."""
        u, v = (z - 1044) / 146, (x + 221) / 334
        return 4 - 4 * v + u * (13 - 2 * v)

    a, b, c, e = -164, -10, 1068, 1172
    rim = [(a, c), *[(b + 5 * (1 - (2 * i / 8 - 1) ** 2), c + (e - c) * i / 8) for i in range(9)], (a, e), *[(a - 5 * (1 - (2 * i / 8 - 1) ** 2), e - (e - c) * i / 8) for i in range(1, 8)]]
    geo.cut(box, [geo.prism("s", rim, "y", -20, 24, None)], m["console"])
    geo.cut(body, [slab("s", a - 8, b + 8, -20, 25, c - 4, e + 4, None)], m["dark"])
    parts += [box, slab("display", a - 5, b + 5, 23.2, 24.5, c - 1, e + 1, m["black"])]
    q = [(a, 22.9, c), (b, 22.9, c), (b, 22.9, e), (a, 22.9, e)]
    glass = geo.face("lcd", q, (0, -1, 0), m["print"])
    from machines.onyx.shape import print_on

    print_on(glass, arts["mmsc"][0], (a, b, c, e))
    parts.append(glass)
    x = 51
    for z in (1160, 1073):  # Menu/Cancel and Execute
        ob = geo.prism("console_key", [(x + 9.5 * c1, z + 5.2 * s1) for c1, s1 in circle(20)], "y", face(x, z) - 2.6, face(x, z) + 6, m["cap"], 1.0, 2)
        parts.append(ob)
    for dx, dz, w, h in ((-18, 0, 20, 5.4), (18, 0, 20, 5.4), (0, 17, 5.4, 20), (0, -17, 5.4, 20)):
        parts.append(geo.prism("console_key", geo.rrect(w, h, 2.6, 4, x + dx, 1112 + dz), "y", face(x, 1112 + dz) - 2.4, face(x, 1112) + 6, m["cap"], 0.8, 2))
    for n, z in (("menu", 1149.5), ("execute", 1062)):
        parts.append(label(m, arts, n, 27 if n == "menu" else 15, x, face(x, z) - 0.7, z))
    return parts


def circle(n):
    import math

    return [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]


def disk_door(m):
    return [wall("disk_door", -288, 234, 890, 1054, F + 2, F + 8, m["cap"], 1.5), wall("disk_door_lip", -286, 232, 1040, 1054, F + 8, F + 22, m["dark"], 0)]


def baffle(m):
    p = m["cap"]
    out = [wall("baffle", -290, 236, 881, 889, F, F + 60, p, 0.8), wall("baffle", -290, 236, 756, 764, F, F + 60, p, 0.8), wall("baffle", -290, -258, 757, 888, F + 7, F + 60, p, 0), wall("baffle", 226, 236, 757, 888, F, F + 60, p, 0.8)]
    out += grille(m, "baffle_slat", -288, 234, (773, 792, 811, 830, 849, 868), F + 1, 42, p, 3.4, 9)
    return out + [slab("baffle_rib", x - 1.6, x + 1.6, F + 6 + bow(x), F + 58 + bow(x), 760, 886, p) for x in (-125, 118)]


def compute_cover(m, arts):
    p = m["cover"]
    out = [wall("cpu_cover", -287, 150, 204, 553, F, F + 5, p, 1.5), wall("cpu_cover", -287, 150, 597, 603, F, F + 30, p, 0.8), wall("cpu_cover", -287, -278, 550, 600, F, F + 28, p, 0.5), wall("cpu_cover", 141, 150, 550, 600, F, F + 28, p, 0.5)]
    import math

    for i, z in enumerate((562, 577, 590)):  # the slats run in a shallow wave
        out.append(geo.loft("cpu_slat", [[(x, F + 1 + bow(x), z + w), (x, F + 1 + bow(x), z + 2.4 + w), (x, F + 24 + bow(x), z + 6 + w), (x, F + 24 + bow(x), z + 3.6 + w)] for x in xs(-280, 143, 14) for w in (2.2 * math.sin((x + 280) / 423 * 3.4 * math.pi),)], p))
    out += [slab("cpu_rib", x - 1.2, x + 1.2, F + 3 + bow(x), F + 26 + bow(x), 552, 600, p) for x in (-172, -70, 32)]
    return out + [bent_label(m, arts, "cube", 18, -68, F, 270), bent_label(m, arts, "sgi_word", 96, -68, F, 243.5)]


def compute_door(m):
    return [wall("cpu_door", -287, 152, 606, 752, F - 3, F + 3, m["glass"], 1.5), *(slab("cpu_door_pin", -285, -279, F + bow(282), F + 14 + bow(282), z, z + 8, m["steel"]) for z in (612, 736))]


def connector_cover(m):
    """Convex cover of the CrayLink sockets, which stands out at the right of the compute module."""
    p = m["purple"]

    def ring(i, dz):
        return [(156 + i * 0.4, 96), (156 + i * 0.4, 66 + i), (164 + i * 0.5, 50 + i), (180, 43 + i), (205, 43 + i), (222, 47 + i), (237, 53 + i), (237, 96)]

    st = [(30, 197), (3, 204), (0, 210), (0, 714), (2, 722), (34, 737)]
    return [geo.loft("connector_cover", [geo.xy(ring(i, z), z) for i, z in st], p)]


def foot_cover(m):
    p = m["band"]
    rings = []
    for ins, z in ((8, 45), (3, 47), (0, 54), (-1, 110), (0, 162), (3, 168), (30, 194), (36, 196)):
        out, inn = quarter(ins, -238, 92, step=40), quarter(33, -238, 92, step=40)
        n = min(len(out), len(inn))
        rings.append([(x, y + 14, z) for x, y in out[:n] + inn[:n][::-1]])
    return [geo.loft("foot_cover", rings, p)]


def behind(m, arts):
    """What shows through grilles and behind the two small doors."""
    out = [slab("vent_sheet", -236, 224, 152, 154, 1600, 1768, m["meshd"]), slab("vent_sheet", -262, 238, 154, 156, 1190, 1600, m["zinc"])]
    out += [slab("vent_frame", -250, -236, 148, 154, 1600, 1768, m["dark"]), slab("vent_frame", 224, 238, 148, 154, 1600, 1768, m["dark"])]
    out.append(wall("band_shadow", -290, 236, 1197, 1214, 78, 82, m["dark"], 0))
    out += controller(m, arts, 1, *MSC, 1603, 1740, F + 34)
    d = F + 38
    out += [slab("bay", -262, 152, d + 24, d + 90, 604, 748, m["black"]), slab("bay", -262, 150, F + 32, d + 90, 604, 612, m["cover"]), slab("bay", -262, 150, F + 32, d + 90, 742, 748, m["cover"]), slab("bay", -262, -224, d - 4, d + 30, 612, 742, m["cover"], 1, 1)]
    return out


def bay(m, arts):
    """CD-ROM drive, controller and five disk sleds of the compute module."""
    d = F + 38
    cd = [slab("cdrom", -222, -180, d, d + 70, 616, 738, m["dark"], 1.5, 1), slab("cdrom_slot", -208, -205, d - 0.6, d, 622, 732, m["black"]), slab("cdrom_door", -217, -210, d - 1.4, d, 624, 652, m["black"], 1.0, 1), slab("cdrom_button", -192, -186, d - 1.6, d, 628, 640, m["cap"], 0.8, 1)]
    msc = controller(m, arts, 2, -176, -118, 614, 740, d)
    disks = [sled(m, -88 + 51.5 * i, d) for i in range(5)]
    return cd, msc, disks


def sled(m, x, d):
    """Black disk sled with its waisted handle."""
    out = [slab("sled", x - 23, x + 23, d + 14, d + 64, 618, 738, m["dark"], 1, 1)]
    prof = [(-19, 622), (-21, 640), (-19, 656), (-12, 684), (-12, 706), (-18, 732), (18, 732), (12, 706), (12, 684), (19, 656), (21, 640), (19, 622)]
    out.append(geo.prism("sled_handle", [(x + a, z) for a, z in prof], "y", d + 2, d + 15, m["black"], 2.5, 2))
    out += [slab("sled_hole", x + a - 2, x + a + 2, d + 13.4, d + 14.2, z, z + 4, m["black"]) for a in (-17, 17) for z in range(664, 720, 9)]
    return out


def fixings(m):
    return screws(m, [(x, z) for x in (-240, 228) for z in (1230, 1400, 1580)], 154, 4, 1.8)
