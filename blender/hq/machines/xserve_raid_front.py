"""Front of the Xserve RAID: the aluminium bezel with buttons, lamps and air slots, and the fourteen Apple Drive Modules."""

from machines.xserve_raid_kit import (
    BACK,
    EAR,
    RIGHT,
    THICK,
    UP,
    F,
    H,
    block,
    dep,
    disc,
    geo,
    lens,
    mark,
    picture,
    rect,
    ring,
    sheet,
    tag,
    turned,
    well,
)

OPEN = (10.9, 220.5, 5.6, 116.2)  # the two openings for the drives, mirrored
FIRST, PITCH, WIDE = 2.2, 29.95, 24.6  # first plate behind the edge of its opening, pitch, width of a plate
Z0, Z1 = 7.0, 115.2
MODULES = tuple(-OPEN[1] + FIRST + PITCH * i for i in range(7)) + tuple(OPEN[0] + FIRST + PITCH * i for i in range(7))
LAMP_DX, LAMP_Z = (6.4, 17.95), 110.0
ROW = 124.5
BUTTONS = {"lock": -189.5, "alert": -173.0, "mute": -156.4}
SMALL = {"lock": -182.6, "uid_0": -166.4}  # lamps beside the buttons
STATUS = ((-128.0, -120.0, -112.0, -104.0), (103.7, 111.7, 119.7, 127.7))
STATUS_Z, SIGN_Z = 120.6, 126.4
SLOT_X = tuple(s * (40.5 + 4.0 * i) for s in (-1, 1) for i in range(14))
HOST_X, HOST_Z = 5.7, tuple(108.2 - 4.01 * i for i in range(23))
FIBRE_Z = 12.2
SCREW = (232.6, 67.0)
SLIDE = 165.0  # how far a module comes out
LONG = 203.0


def openings(q=0.0):
    a, b, c, d = OPEN
    return [rect(s * a, s * b, c - q, d + q, 2.0, 3) for s in (-1, 1)]


def bezel(m):
    r, k = 0.95, m["alu"]
    holes = [disc(s * HOST_X, z, r, 8) for s in (-1, 1) for z in HOST_Z]
    holes += [disc(s * HOST_X, FIBRE_Z, r, 8) for s in (-1, 1)]
    holes += [disc(x, STATUS_Z, r, 8) for row in STATUS for x in row]
    holes += [disc(x, ROW, r, 8) for x in SMALL.values()]
    holes += [geo.rrect(1.9, 7.4, 0.94, 3, x, 123.8) for x in SLOT_X]
    holes += [disc(x, ROW, 4.5, 24) for x in BUTTONS.values()]
    holes += [disc(s * SCREW[0], SCREW[1], 6.3, 24) for s in (-1, 1)]

    def outline(i):
        return geo.rrect(2 * EAR - 2 * i, H - 2 * i, 6.0 - i, 5, 0, H / 2)

    out = [sheet("bezel_face", outline(0.8), [*holes, *openings()], F, F + 2.0, k, rim=False)]
    q = ((0.8, 0), (0.25, 0.25), (0, 0.9), (0, THICK - 0.5), (0.5, THICK))
    out.append(geo.loft("bezel_rim", [ring(outline(i), F + y) for i, y in q], k, False, False))
    screws = [disc(s * SCREW[0], SCREW[1], 5.0, 12) for s in (-1, 1)]
    out.append(sheet("bezel_back", outline(0.5), [*openings(), *screws], dep(THICK), dep(THICK - 1), k, rim=False))
    for p in openings():
        out += well("bezel_mouth", p, F, dep(THICK), k)
    for x0, x1, z0, z1 in ((-200, 200, 117.5, 129.5), (-9, 9, 9, 116)):
        out.append(block("fill_dark", x0, x1, F + 3.4, F + 3.8, z0, z1, m["black"]))
    return out


def ear_screw(m, arts, s):
    """Captive screw in its countersunk cup."""
    x, z = s * SCREW[0], SCREW[1]
    cup = geo.loft(
        "ear_cup",
        [ring(disc(x, z, r, 24), y) for r, y in ((6.3, F - 0.02), (6.1, F + 0.4), (4.9, F + 2.6))],
        m["steel"],
        False,
        False,
    )
    if sum(p.normal.x * (p.center.x - x) + p.normal.z * (p.center.z - z) for p in cup.data.polygons) > 0:
        cup.data.flip_normals()
    head = turned("ear_screw", [(4.8, F + 2.8), (4.7, F + 0.5), (3.6, F - 0.1)], m["steel"], x, z, 20)
    return [cup, head, mark(m, arts, "phillips", 5.0, x, z, F - 0.14)]


def buttons(m, arts):
    out = []
    for x in BUTTONS.values():
        out.append(
            turned(
                "button", [(4.35, F + 2.2), (4.35, F + 0.2), (4.1, F - 0.05), (3.6, F - 0.09)], m["steel"], x, ROW, 24
            )
        )
        out.append(mark(m, arts, "spun", 8.2, x, ROW, F - 0.11))
    out.append(mark(m, arts, "alert", 5.0, BUTTONS["alert"], ROW + 0.35, F - 0.14))
    out.append(mark(m, arts, "mute", 4.8, BUTTONS["mute"], ROW, F - 0.14))
    x = BUTTONS["lock"]
    out.append(geo.face("lock_hole", [(a, F - 0.14, b) for a, b in disc(x, ROW, 1.5, 6)], (0, -1, 0), m["black"]))
    return out


def prints(m, arts):
    y, x = F - 0.05, BUTTONS["lock"]
    out = [
        mark(m, arts, "arc", 6.2, x, ROW - 2.9, y),
        mark(m, arts, "unlocked", 2.4, x - 6.4, ROW + 2.6, y),
        mark(m, arts, "greydot", 1.5, x - 6.4, ROW, y),
        mark(m, arts, "locked", 2.0, SMALL["lock"], ROW + 2.5, y),
        mark(m, arts, "apple_inlay", 10.0, 0, 124.0, y),
        mark(m, arts, "fibre", 3.0, 0, FIBRE_Z, y),
    ]
    for row in STATUS:
        out += [mark(m, arts, n, 3.0, q, SIGN_Z, y) for n, q in zip(("bolt", "fan", "heat", "chip"), row, strict=True)]
    out += [mark(m, arts, f"n{i + 1}", 1.7, q + WIDE / 2, 2.7, y) for i, q in enumerate(MODULES)]
    return out


def module(m, arts, i):
    """One Apple Drive Module standing on its edge: plate on two arms, dark carrier with a slotted mouth, tray and disk."""
    x0 = MODULES[i]
    x, y, cz, h = x0 + WIDE / 2, F + 0.3, (Z0 + Z1) / 2, Z1 - Z0
    g = m["plastic"]

    def lp(q, r, d, w=WIDE):
        return ring(geo.rrect(w - 2 * q, h - 2 * q, r, 2, x, cz), y + d)

    out = [geo.loft("module_plate", [lp(0, 1.2, 3.6), lp(0, 1.2, 0.6), lp(0.55, 0.8, 0)], m["alu"], False, True)]
    out.append(geo.face("module_inner", lp(0.4, 1.0, 3.6), (0, 1, 0), g))
    for a, b in ((Z0 + 1.6, Z0 + 5.4), (Z1 - 5.4, Z1 - 1.6)):
        out.append(block("module_arm", x - 10.6, x + 10.6, y + 3.4, y + 34, a, b, g, 0.5))
    out.append(block("module_sill", x - 11.4, x - 9.8, y + 3.4, y + 20, Z0 + 3, Z1 - 3, g))
    w = 28.4  # the carrier is wider than its plate
    q = [lp(0.2, 2.2, 43, w), lp(0.2, 2.2, 18.4, w), lp(1.0, 1.8, 17.6, w), lp(2.6, 1.4, 17.6, w)]
    out.append(geo.loft("module_shroud", q, g, False, False))
    mouth = geo.rrect(w - 5.2, h - 5.2, 1.4, 2, x, cz)
    out += well("module_mouth", mouth, y + 17.6, y + 31, g)
    out.append(picture(m, arts, "grille", w - 5.2, h - 5.2, (x, y + 30.9, cz), RIGHT))
    out.append(geo.face("module_end", lp(0.2, 2.2, 43, w), (0, 1, 0), g))
    # disk: 101.6 x 147 x 26.1 mm, its lid to the right; the perforated tray to the left
    a, b, z0, z1 = x - 12.9, x + 13.2, cz - 50.8, cz + 50.8
    out.append(block("module_disk", a, b - 1.6, y + 43, y + 190, z0, z1, m["zinc"]))
    out.append(block("module_lid", b - 1.7, b - 0.5, y + 44, y + 189, z0 + 1, z1 - 1, m["disk"], 0.4))
    c = [geo.yz(disc(y + 137, cz, r, 28), xx) for r, xx in ((46.5, b - 0.6), (46.2, b), (45.6, b + 0.1))]
    ob = geo.loft("module_disc", c, m["disk"], False, True)
    if max(ob.data.polygons, key=lambda p: p.area).normal.x < 0:
        ob.data.flip_normals()
    out.append(ob)
    out.append(picture(m, arts, "hddlabel", 60, 34, (b + 0.12, y + 72, cz), UP, (0, 1, 0)))
    out.append(picture(m, arts, "perf", 147, 101.6, (a - 0.05, y + 116.5, cz), (0, -1, 0)))
    out.append(block("module_cap", x - 13.8, x + 13.8, y + 188, y + LONG, cz - 53, cz + 53, m["cap"], 1.4))
    out.append(block("module_plug", x - 4, x + 4, y + LONG - 0.5, y + LONG + 2, cz - 30, cz + 30, m["black"]))
    # lamps: activity to the left, state to the right; a dark ring round each
    lamps = []
    for dx in LAMP_DX:
        lamps.append(lens(m, arts, x0 + dx, LAMP_Z, y - 0.08, -1, 0.72))
        hole = [(p, y - 0.03, r) for p, r in disc(x0 + dx, LAMP_Z, 0.95, 10)]
        out.append(geo.face("module_hole", hole, (0, -1, 0), m["black"]))
    tag([*out, *lamps], f"drive_{i + 1}")
    return out, lamps


def bays(m):
    """Dark shafts for the modules with the edge of the midplane at their end; the open version has the real cage."""
    out = []
    a, b, c, d = OPEN
    for s in (-1, 1):
        p = rect(s * (a - 1.5), s * (b - 1.9), c - 1.0, d + 1.0)
        out += well("fill_bay", p, dep(THICK), dep(LONG + 14), m["dark"], m["pcb"])
    for x0 in (*MODULES[:6], *MODULES[7:13]):  # guides between the modules
        x = x0 + (WIDE + PITCH) / 2
        out.append(block("fill_guide", x - 0.55, x + 0.55, dep(19), dep(LONG), c, d, m["black"]))
    for x0 in MODULES:
        x = x0 + WIDE / 2
        out.append(block("fill_socket", x - 4.6, x + 4.6, dep(LONG + 7), dep(LONG + 14), 30, 92, m["black"]))
    return out


def front(m, arts):
    """(fixed parts, [(parts, lamps) of each module], {name: lens})"""
    lamps = {}
    y = F + 0.35
    for s, t in ((-1, "a"), (1, "b")):
        for i, z in enumerate(HOST_Z):
            lamps[f"lamp_host_{t}_{i}"] = lens(m, arts, s * HOST_X, z, y, -1, 0.93)
        lamps[f"lamp_fibre_{t}_ready"] = lens(m, arts, s * HOST_X, FIBRE_Z, y, -1, 0.93)
    for side, row in zip(("left", "right"), STATUS, strict=True):
        for n, x in zip(("power", "cooling_normal", "temperature_normal", "controller_normal"), row, strict=True):
            lamps[f"lamp_{side}_{n}"] = lens(m, arts, x, STATUS_Z, y, -1, 0.93)
    for n, x in SMALL.items():
        lamps["lamp_" + n] = lens(m, arts, x, ROW, y, -1, 0.93)
    body = bezel(m) + prints(m, arts)
    for s in (-1, 1):
        body += ear_screw(m, arts, s)
    tag([*body, *lamps.values()], "bezel")
    body += tag(buttons(m, arts), "buttons") + tag(bays(m), "chassis")
    return body, [module(m, arts, i) for i in range(14)], lamps


__all__ = ["BACK", "MODULES", "SLIDE", "front"]
