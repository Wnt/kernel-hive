"""Rear of the Apollo DN3500: the bare sheet, its two fans, mains parts, the bay with P1 and P2, and the window of the seven slots."""

import math

import commodore as cbm
import geo
import ports

from machines.dn3500.dim import BAY, CARD, FAN1, FAN2, H, INLET, IO, OUTLET, SHEET, slab, slot, SLOTS, SWITCH
from machines.symbolics3600.shape import panhead

T = 1.4
UP = 0.6  # faces that look up more than this catch the light of the room: a darker tone brings them to the sheet's own
VENTS = [(-92.4 - 27.0 * i, z) for i in range(5) for z in ((158.0, 162.6), (150.9, 155.2))]


def oval(x, z, w, h):
    return geo.prism("c", geo.rrect(w, h, min(w, h) / 2 - 0.01, 4, x, z), "y", SHEET - 9, SHEET + 9, None)


def hole(x, z, r):
    return geo.prism("c", ports.circle(r, 12, x, z), "y", SHEET - 9, SHEET + 9, None)


def octagon(grow=0.0):
    a, b, c = 45.0 + grow, 43.3 + grow, 30.0 + grow * 0.4
    x, z = FAN2
    return [(x + p, z + q) for p, q in ((a, -c), (a, c), (c, b), (-c, b), (-a, c), (-a, -c), (-c, -b), (c, -b))]


def sheet(m):
    """The zinc sheet, cut as the photo of the rear shows it."""
    x0, x1, z0, z1 = SLOTS
    o = [(262, 16), (262, 167.2), (-262, 167.2), (-262, 16), (-243, 16), (-243, 8), (243, 8), (243, 16)]
    ob = geo.prism("rear", o, "y", SHEET - T, SHEET, m["zinc"])
    b0, b1, b2, b3 = BAY
    cuts = [slab("c", FAN1[0] - 46.5, FAN1[0] + 46.5, SHEET - 9, SHEET + 9, FAN1[1] - 45.6, FAN1[1] + 45.6, None)]
    cuts.append(geo.prism("c", octagon(), "y", SHEET - 9, SHEET + 9, None))
    cuts.append(slab("c", b0, b1, SHEET - 9, SHEET + 9, b2, b3 - 1.2, None))
    cuts.append(
        geo.prism(
            "c", geo.rrect(x0 - x1, z1 - z0, 8.0, 5, (x0 + x1) / 2, (z0 + z1) / 2), "y", SHEET - 9, SHEET + 9, None
        )
    )
    cuts += [slab("c", x, x - 24.8, SHEET - 9, SHEET + 9, a, b, None) for x, (a, b) in VENTS]
    cuts += [
        oval(253.5, 159.6, 5.5, 10),
        oval(253.8, 34.7, 10, 5.5),
        oval(-252.6, 159, 5.5, 10),
        oval(-250.2, 37.7, 10, 5.5),
        oval(-36.9, 158.1, 4.4, 10),
    ]
    cuts += [
        hole(-1.2, 157.9, 2.2),
        hole(36.6, 144.9, 1.8),
        hole(231.7, 145.3, 2.2),
        hole(232.5, 15.7, 2.0),
        hole(70.0, 21.0, 1.6),
    ]
    cuts += [slab("c", FAN2[0] + s * 47.0, FAN2[0] + s * 48.6, SHEET - 9, SHEET + 9, 68, 118, None) for s in (-1, 1)]
    cuts.append(slab("c", 69.2, 70.8, SHEET - 9, SHEET + 9, 22.8, 34.0, None))
    x, z = SWITCH
    cuts.append(slab("c", x - 11, x + 11, SHEET - 9, SHEET + 9, z - 14, z + 14, None))
    cuts += [slab("c", x - 14.2, x + 14.2, SHEET - 9, SHEET + 9, z - 10.6, z + 10.6, None) for x, z in (OUTLET, INLET)]
    for i, c in enumerate(cuts):
        geo.cut(ob, [c], m["edge"] if i < 3 else None)
    out = [ob]
    # pressed rim of the slot window and the lip along the foot of the bay
    ring = []
    for grow, up in ((5.0, 0.0), (4.0, 1.0), (1.5, 1.0), (0.4, 0.0)):
        up_, down = min(grow, 1.6 + grow * 0.05), grow
        pts = geo.rrect(
            x0 - x1 + 2 * grow, z1 - z0 + up_ + down, 8 + grow, 5, (x0 + x1) / 2, (z0 + z1 + up_ - down) / 2
        )
        ring.append(geo.xz(pts, SHEET + up - 0.02))
    out.append(geo.loft("rim", ring, m["zinc"], False, False))
    lip = [
        (SHEET - T, b2),
        (SHEET, b2),
        (SHEET, b2 + 1.2),
        (SHEET - 2.4, b2 + 4.6),
        (SHEET - 9.5, b2 + 5.4),
        (SHEET - 9.5, b2 + 4.2),
        (SHEET - 3.0, b2 + 3.4),
    ]
    out.append(geo.prism("lip", lip, "x", b1 + 2.6, b0 - 2.6, m["zinc"]))
    for part in out[1:]:
        cbm.paint(part, m["lip"], lambda f: f.normal.z > UP)
    return out


def ring(name, x, z, r, y, t, mat, n=36, k=6):
    loops = []
    for i in range(k):
        a = math.tau * i / k
        loops.append(geo.xz(ports.circle(r + t * math.cos(a), n, x, z), y + t * math.sin(a)))
    return geo.loft(name, loops, mat, closed=True)


def rotor(m, x, z, y, hub, r, blades, mat):
    """Frame, hub and blades of a fan behind its opening."""
    out = [
        ports.turned(
            "fan_ring",
            [(ports.circle(r + 1.5, 28), y), (ports.circle(r, 28), y - 2), (ports.circle(r, 28), y - 20)],
            m["pit"],
            x,
            z,
        )
    ]
    out.append(
        ports.turned(
            "hub",
            [(ports.circle(hub, 24), y - 20), (ports.circle(hub, 24), y - 2.6), (ports.circle(hub - 0.8, 24), y - 2)],
            mat,
            x,
            z,
            False,
            True,
        )
    )
    for i in range(blades):
        a = math.tau * i / blades
        c, s = math.cos(a), math.sin(a)
        c2, s2 = math.cos(a + 0.62), math.sin(a + 0.62)
        pts = [(hub * c, y - 5, hub * s), (r * c, y - 5, r * s), (r * c2, y - 17, r * s2), (hub * c2, y - 17, hub * s2)]
        me = geo.bpy.data.meshes.new("blade")
        me.from_pydata(
            [(px + x, py + d, pz + z) for d in (0.0, -1.0) for px, py, pz in pts], [], [(0, 1, 2, 3), (7, 6, 5, 4)]
        )
        me.materials.append(mat)
        ob = geo.bpy.data.objects.new("blade", me)
        geo.bpy.context.collection.objects.link(ob)
        geo.shade(ob)
        out.append(ob)
    return out


def guard(m, arts):
    """Wire guard of the supply's fan, with its four screws."""
    x, z = FAN1
    y = SHEET + 4.2
    out = [ring("wire", x, z, r, y, 0.85, m["chrome"]) for r in (9.0, 17.0, 25.5, 34.0, 42.5)]
    for i in range(4):
        a = math.radians(45 + 90 * i)
        c, s = math.cos(a), math.sin(a)
        p = [
            (x + q * c, h, z + q * s)
            for q, h in ((9.0, y - 1.5), (42.0, y - 1.5), (49.0, y - 2.4), (54.0, SHEET + 0.9))
        ]
        out.append(geo.tube("wire", p, 0.85, m["chrome"], 6, 3))
        out.append(ring("wire", x + 57.0 * c, z + 57.0 * s, 3.2, SHEET + 0.9, 0.8, m["chrome"], 12, 6))
    spots = [(x + sx * 41.25, z + sz * 41.25) for sx in (-1, 1) for sz in (-1, 1)]
    return out + panhead(m, spots, SHEET, 4.0, 2.4, washer=5.0, arts=arts, n=12)


def fan2(m):
    """Moulded grille of the middle fan: hub, four rings, spokes; its corners stop at the edges of the opening."""
    x, z = FAN2
    y, k = SHEET - 1.8, m["resin"]
    out = [
        ports.turned(
            "grille_hub",
            [(ports.circle(19.6, 28), y - 5), (ports.circle(19.6, 28), y - 0.4), (ports.circle(19.0, 28), y)],
            k,
            x,
            z,
            False,
            True,
        )
    ]
    out += [ring("grille", x, z, r, y - 1.4, 0.85, k) for r in (25.7, 32.6, 39.6)]
    for i in range(4):  # the outermost ring shows in the corners only
        a0 = math.radians(45 + 90 * i)
        arc = [(x + 46.8 * math.cos(a0 + q), y - 1.4, z + 46.8 * math.sin(a0 + q)) for q in (-0.4, -0.2, 0.0, 0.2, 0.4)]
        out.append(geo.tube("grille", arc, 0.85, k, 6, 2))
        c, s = math.cos(a0), math.sin(a0)
        out.append(geo.tube("grille", [(x + q * c, y - 1.5, z + q * s) for q in (18, 35, 52)], 1.0, k, 6, 1))
        c, s = math.cos(a0 + math.pi / 4), math.sin(a0 + math.pi / 4)
        out.append(geo.tube("grille", [(x + q * c, y - 1.5, z + q * s) for q in (32.6, 40, 45.2)], 0.85, k, 6, 1))
    return out


def supply_fan(m, arts):
    x, z = FAN1
    box = slab("fan_box", x - 46.2, x + 46.2, SHEET - 8, SHEET - 6.5, z - 45.4, z + 45.4, m["black"])
    geo.cut(box, [geo.prism("c", ports.circle(42.3, 28, x, z), "y", SHEET - 20, SHEET + 9, None)])
    label = ports.plate(
        "hub_label", ports.circle(19.6, 24), x, z, SHEET - 4.9, m["print"], arts["hub"][0], (39.4, 39.4)
    )
    return [*rotor(m, x, z, SHEET - 3, 20.6, 42.0, 5, m["black"]), box, label]


def middle_fan(m):
    return rotor(m, *FAN2, SHEET - 6, 18.5, 43.0, 7, m["black"]) + fan2(m)


def cage(m):
    """Frame of the slot window: ribs between the brackets, each with a bright ridge."""
    out = []
    for x in [slot(n) - 10.16 for n in range(1, 8)] + [slot(7) + 10.16]:
        for s, wide in ((-1, 2.2), (1, 1.4)):
            out.append(
                slab("rib", x + s * 1.0, x + s * (1.0 + wide), CARD + 0.6, CARD + 1.6, 24.0, 129.0, m["bracket"])
            )
        out.append(slab("rib", x - 1.1, x + 1.1, CARD + 0.6, CARD + 2.6, 24.0, 129.0, m["zinc"], 0.4, 1))
    out.append(slab("rib", slot(7) + 12.6, SLOTS[0] + 4, CARD + 0.6, CARD + 1.8, 24.0, 129.0, m["zinc"]))
    out.append(slab("cage_floor", SLOTS[0] + 3, SLOTS[1] - 3, CARD, SHEET - T, 25.4, 26.4, m["drive"]))
    return out


def labels(m, arts):
    """Printed labels of the maker. The serial number and its bar code are left out, and so is the paper with handwriting."""
    y = SHEET + 0.12
    r, u, p = (-1, 0, 0), (0, 0, 1), m["print"]
    out = [geo.decal("label", 193.0, 25.0, (-167.5, y, 137.7), r, u, p, arts["maker"][0])]
    out.append(geo.decal("label", 69.6, 19.6, (222.0, y, 129.8), r, u, p, arts["fcc"][0]))
    out.append(geo.decal("label", 57.0, 37.6, (208.4, y, 85.2), r, u, p, arts["volts"][0]))
    out.append(geo.decal("label", 125.0, 6.3, (-0.6, y, 45.4), r, u, p, arts["strip"][0]))
    rect, aspect = arts["output"]
    out.append(geo.decal("d_output", 32.0, 32.0 / aspect, (204.6, y, 53.0), r, u, m["decal"], rect))
    return out


def dark(m):
    """Black behind the openings: for the far model's bake, and so that no light falls through. Gone when opened."""
    v = m["pit"]
    out = [
        slab("fill_rear", SLOTS[0] + 6, SLOTS[1] - 6, CARD - 6, CARD - 5, 16, 134, v),
        slab("fill_rear", BAY[0] + 4, BAY[1] - 6, IO - 7, IO - 6, 10, 47, v),
    ]
    out.append(slab("fill_rear", FAN1[0] - 49, FAN1[0] + 49, SHEET - 25, SHEET - 24, FAN1[1] - 49, FAN1[1] + 49, v))
    out.append(slab("fill_rear", FAN2[0] - 49, FAN2[0] + 49, SHEET - 28, SHEET - 27, 44, 143, v))
    for (x, z), back in ((FAN1, 24), (FAN2, 27)):  # a dark tunnel round each fan
        for q in (-1, 1):
            out.append(slab("fill_rear", x + q * 47.6, x + q * 48.6, SHEET - back, SHEET - T - 0.4, z - 48, z + 48, v))
            out.append(slab("fill_rear", x - 48, x + 48, SHEET - back, SHEET - T - 0.4, z + q * 47.6, z + q * 48.6, v))
    for x in (BAY[0] + 3, BAY[1] - 5):
        out.append(slab("fill_rear", x, x + 0.8, IO - 6, SHEET - T - 0.4, 17, 47, v))
    for x, z in (OUTLET, INLET):
        out.append(slab("fill_rear", x - 15, x + 15, SHEET - 19, SHEET - 18, z - 12, z + 12, v))
    out.append(slab("fill_rear", -86, -232, SHEET - 6, SHEET - 5, 146, H - 5, v))
    y = SHEET - T - 3
    for x0, x1, z0, z1 in (
        (262, 181, 47, 166),
        (262, 229, 17, 47),
        (240, 64, 9, 14),
        (84, 63, 14, 47),
        (84, 27, 48, 166),
        (180, -84, 149, 166),
        (-68, -72, 48, 166),
        (-238, -262, 17, 166),
    ):
        out.append(slab("fill_rear", x0, x1, y - 1, y, z0, z1, v))
    return out
