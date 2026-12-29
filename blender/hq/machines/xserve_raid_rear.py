"""Rear of the Xserve RAID: two RAID controllers, two cooling modules, two power supplies, two cache batteries and two small panels.
Places as `u`, `z`, seen from behind: photo in Apple's Technology Overview, checked against the drawing in the User's Guide."""

import ports

from machines.xserve_raid_kit import (
    BACK,
    FACE,
    F,
    cross,
    dep,
    disc,
    geo,
    lens,
    mark,
    math,
    picture,
    ring,
    seen,
    sheet,
    slab,
    tag,
    turned,
    well,
)

CTL = {"a": 105.4, "b": 3.6}  # foot of each controller's plate
COOL = {"a": 67.8, "b": 30.0}
HIGH = {"ctl": 22.4, "cool": 36.0}
PSU = {"left": -214.0, "right": 87.8}  # left edge of each supply
PSU_BOX = (124.0, 6.0, 100.7)
FAN = (49.3, 53.6)  # middle of the fan from the left edge, and its height
INLET = (109.3, 34.4)
SFP, RJ, DB9 = (38.6, 9.9), (10.0, 11.4), (-19.0, 11.1)
BATTERY = {"left": (-211.5, -121.2), "right": (121.2, 211.5)}
BZ = (105.4, 128.2)
Y = FACE


def lever(m, s, z):
    """Pale ejector at the end of a module: ribbed grip outside, toothed claw inside."""
    out = [slab("lever", s * 70.5, s * 84.6, Y + 1.0, Y + 13.5, z, z + 12.4, m["lever"], 1.0)]
    out.append(slab("lever_rib", s * 72.0, s * 83.0, Y + 13.4, Y + 14.4, z + 2.0, z + 10.4, m["lever"], 0.4))
    for q in (0.6, 5.0, 9.4):
        out.append(slab("lever_claw", s * 64.5, s * 70.6, Y + 0.2, Y + 6.5, z + q, z + q + 2.4, m["claw"]))
    return out


def controller(m, arts, k):
    """Face of one RAID controller: (parts, lamps)."""
    z = CTL[k]
    lamp_at = {"status": (-61.4, z + 7.6), "lan_ready": (22.8, z + 12.6), "lan_busy": (22.8, z + 7.6), "fibre_ready": (49.9, z + 12.6), "fibre_busy": (49.9, z + 7.6)}  # fmt: skip
    holes = [disc(-u, q, 1.35, 10) for u, q in lamp_at.values()] + [disc(45.0, z + 8.6, 0.9, 8)]
    sfp = seen(SFP[0] - 6.7, SFP[0] + 6.7, z + SFP[1] - 4.7, z + SFP[1] + 4.7, 0.3, 1)
    jack = seen(RJ[0] - 8.4, RJ[0] + 8.4, z + RJ[1] - 6.9, z + RJ[1] + 6.9)
    out = [sheet("ctl_face", seen(-80, 80, z, z + HIGH["ctl"], 0.6, 1), [*holes, sfp, jack], Y, Y - 1.2, m["tin_"])]
    out.append(slab("fill_ctl", -79, 79, Y - 16, Y - 15.6, z + 0.6, z + 21.6, m["black"]))
    # serial port with its two nuts
    x, q = -DB9[0], z + DB9[1]
    out += ports.dsub({**m, "dark": m["inlet"]}, arts, 9, x, q, Y, None, posts=False, male=True)
    for s in (-1, 1):
        out.append(turned("ctl_nut", [(2.8, Y), (2.8, Y + 4.4), (2.3, Y + 4.8)], m["nickel"], x + s * 12.5, q, 6))
        bore = [(a, Y + 4.84, b) for a, b in disc(x + s * 12.5, q, 1.3, 8)]
        out.append(geo.face("ctl_bore", bore, (0, 1, 0), m["black"]))
    out += ports.rj45({**m, "steel": m["bright"]}, -RJ[0], z + RJ[1], Y - 0.2, 16.6, 13.6)
    # cage for the small optical or copper transceiver, its spring door shut
    rim = seen(SFP[0] - 6.0, SFP[0] + 6.0, z + SFP[1] - 4.0, z + SFP[1] + 4.0)
    out.append(sheet("sfp_cage", sfp, [rim], Y + 1.0, Y - 1.0, m["bright"]))
    out += well("sfp_well", rim, Y - 0.6, Y - 7.0, m["plastic"], m["sock"])
    for s in (-1, 1):
        out += cross(m, arts, s * 73.3, z + 17.6, Y, 1, 2.7)
        out += lever(m, s, z + 0.6)
    for n, h, u, q in (("chip", 2.6, -61.4, 3.6), ("ups", 3.0, DB9[0], 2.8), ("ethernet", 3.0, RJ[0], 2.4), ("fibre", 2.6, SFP[0], 2.6)):  # fmt: skip
        out.append(mark(m, arts, n, h, -u, z + q, Y + 0.05, BACK))
    lamps = {n: lens(m, arts, -u, q, Y + 0.3, 1, 1.3, "lens_g", 10) for n, (u, q) in lamp_at.items()}
    names = {"status": f"controller_{k}_normal", "lan_ready": f"lan_{k}_link", "lan_busy": f"lan_{k}_busy", "fibre_ready": f"sfp_{k}_ready", "fibre_busy": f"sfp_{k}_busy"}  # fmt: skip
    lamps = {"lamp_" + names[n]: o for n, o in lamps.items()}
    tag([*out, *lamps.values()], f"controller_{k}")
    return out, lamps


def cooling(m, arts, k):
    """Face of one cooling module, its air holes in seven staggered rows."""
    z, top = COOL[k], COOL[k] + 29.6
    spots = [(-56.5 + 12 * i, top - 6.85 * r) for r in range(4) for i in range(10)]
    spots += [(-50.5 + 12 * i, top - 3.42 - 6.85 * r) for r in range(3) for i in range(9)]
    holes = [disc(-u, q, 2.45, 8, math.pi / 8) for u, q in spots] + [disc(-58.8, top, 1.9, 10)]
    face = seen(-80, 80, z, z + HIGH["cool"], 0.6, 1)
    out = [sheet("cool_face", face, holes, Y, Y - 1.0, m["tin_"], rim=True, walls=False)]
    out.append(slab("fill_cool", -79, 79, Y - 9, Y - 8.6, z + 0.6, z + 35.2, m["black"]))
    for s in (-1, 1):
        out += lever(m, s, z + 6.7)
    out.append(mark(m, arts, "fan", 3.0, -64.6, top, Y + 0.05, BACK))
    led = lens(m, arts, -58.8, top, Y + 0.3, 1, 1.7, "lens_g", 10)
    tag([*out, led], f"cooling_{k}")
    return out, {f"lamp_cooling_{k}_normal": led}


def grille(x, z):
    """Holes between the rings and spokes punched out of the face of a supply."""
    out, t = [], 1.35
    for r0, r1 in ((15.3, 23.4), (26.0, 32.8), (35.4, 41.0)):
        for i in range(8):
            a, p = i * math.pi / 4, []
            for r, turn in ((r0, 1), (r1, -1)):
                q = math.asin(t / r)
                n = 2 if r < 24 else 3
                arc = [q + (math.pi / 4 - 2 * q) * j / n for j in range(n + 1)]
                p += [(r * math.cos(a + b), r * math.sin(a + b)) for b in arc[::turn]]
            out.append(p[::-1])
    e, c, r = 43.4, 13.0, 43.7
    corner = [(r * math.cos(b), r * math.sin(b)) for b in (0.24, 0.4, 0.56, 0.74)]
    corner += [(e - c / 2 + 0.95, e - c / 2 - 0.95), (e, e - c), (e, r * math.sin(0.24))]
    for sx in (-1, 1):
        for sz in (-1, 1):
            for swap in (False, True):
                p = [(sx * (b if swap else a), sz * (a if swap else b)) for a, b in corner]
                area = sum(q[0] * w[1] - w[0] * q[1] for q, w in zip(p, p[1:] + p[:1], strict=True))
                out.append(p if area > 0 else p[::-1])
    return [[(x + a, z + b) for a, b in p] for p in out]


def supply(m, arts, k):
    """Face of one power supply: punched fan guard, three lamps, the mains inlet on its side, and the folding handle."""
    a, (w, z0, z1) = PSU[k], PSU_BOX
    fx, ix = -(a + FAN[0]), -(a + INLET[0])
    face = seen(a, a + w, z0, z1, 0.8, 2)
    lamps = [(a + 101.0 + 7.8 * i, 56.0) for i in range(3)]
    holes = grille(fx, FAN[1]) + [disc(-u, z, 1.7, 10) for u, z in lamps]
    out = [sheet("psu_face", face, [*holes, seen(-ix - 12.2, -ix + 12.2, 19.0, 49.8)], Y, Y - 1.2, m["tin_"])]
    e, c = 44.6, 13.0
    duct = [(e, -e + c), (e, e - c), (e - c, e), (-e + c, e), (-e, e - c), (-e, -e + c), (-e + c, -e), (e - c, -e)]
    out += well("psu_duct", [(fx + p, FAN[1] + q) for p, q in duct], Y - 1.1, Y - 30, m["fan"], m["black"])
    out.append(turned("fan_hub", [(17, Y - 28), (17, Y - 8), (15.6, Y - 7)], m["fan"], fx, FAN[1], 20))
    for i in range(7):
        t, p = 2 * math.pi * i / 7, []
        for r, q, d in ((16.5, -0.3, -22), (42.0, -0.34, -24), (42.0, 0.3, -9), (16.5, 0.36, -9)):
            p.append(geo.Vector((fx + r * math.cos(t + q), Y + d, FAN[1] + r * math.sin(t + q))))
        out.append(geo.face("fan_blade", p, (0, 1, 0), m["sock"]))
    # mains inlet lying on its side
    turn = lambda pts: [(ix + q, INLET[1] - p) for p, q in pts]  # noqa: E731
    inner = turn(ports.iec_outline(24.4, 16.4, 4.6, 1.2))
    area = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(inner, inner[1:] + inner[:1], strict=True))
    inner = inner if area > 0 else inner[::-1]
    out.append(
        sheet("psu_inlet", seen(-ix - 12.2, -ix + 12.2, 19.0, 49.8, 0.8, 2), [inner], Y + 2.0, Y - 3, m["inlet"])
    )
    out += well("psu_socket", inner, Y - 0.2, Y - 17, m["inlet"], m["black"])
    for q, p in ((-7, -1.8), (7, -1.8), (0, 2.2)):
        z = INLET[1] + q
        out.append(slab("psu_blade", -ix + p - 2, -ix + p + 2, Y - 17, Y - 2.5, z - 1, z + 1, m["bright"], 0.3))
    s = 1.0  # wire that holds the plug, folded down
    path = [
        (-13.4, 42),
        (-13.6, 26),
        (-14.2, 6.6),
        (-6.6, 5.4),
        (-6.0, 10.6),
        (0, 13.2),
        (6.0, 10.6),
        (6.6, 5.4),
        (13.6, 6.6),
        (13.2, 26),
        (13.0, 42),
    ]
    out.append(geo.tube("psu_clip", [(ix - s * p, Y + 3.2, z) for p, z in path], 0.85, m["steel"], 5, 3))
    for u, z in ((8.5, 12.5), (117.6, 12.5), (8.5, 94.0), (117.6, 94.0)):
        out += cross(m, arts, -(a + u), z, Y, 1, 2.9)
    if arts:
        out.append(picture(m, arts, "warn", 21, 23, (-(a + 111.0), Y + 0.06, 72.5), BACK))
    # handle: a folded bar along the upper edge on two arms that turn at mid height
    out.append(slab("psu_handle", a + 13, a + 110, Y + 2.0, Y + 9.5, 89.8, 100.4, m["tin_"], 0.8, 2))
    for u in (a - 1.6, a + w + 0.2):
        out.append(slab("psu_arm", u, u + 1.4, Y - 4, Y + 9.0, 30, 100.4, m["tin_"], 0.4))
        inner_u = (a, a + 13) if u < a else (a + 110, a + w)
        out.append(slab("psu_bend", *inner_u, Y + 6.6, Y + 9.0, 94.6, 100.4, m["tin_"], 0.4))
    made = {}
    n = 0 if k == "left" else 1
    for (u, z), name in zip(lamps, (f"supply_{n}", f"warning_{n}", f"failure_{n}"), strict=True):
        made["lamp_" + name] = lens(m, arts, -u, z, Y - 0.1, 1, 1.6, "lens_g" if name[0] == "s" else "lens", 10)
    tag([*out, *made.values()], f"supply_{k}")
    return out, made


def battery(m, arts, k):
    """Face of a cache battery: two black finger latches, a pale field between them."""
    a, b = BATTERY[k]
    z0, z1 = BZ
    out = [slab("bat_face", a, b, Y - 1.2, Y, z0, z1, m["tin_"], 0.5)]
    for u in (a + 3.4, b - 21.4):
        out.append(slab("bat_latch", u, u + 18, Y - 0.4, Y + 1.0, 110.8, 120.7, m["latch"], 0.5))
        out.append(slab("bat_finger", u + 7, u + 11, Y + 0.8, Y + 5.0, 111.6, 119.9, m["latch"], 0.6))
    mid = (a + b) / 2
    out.append(slab("bat_field", mid - 19, mid + 19, Y - 0.3, Y + 0.3, 110.4, 120.4, m["field"], 0.2))
    out.append(mark(m, arts, "cell", 3.0, -mid, 123.0, Y + 0.05, BACK))
    led = lens(m, arts, -mid, 126.0, Y + 0.25, 1, 0.8, "lens_g")
    tag([*out, led], f"battery_{k}")
    return out, {f"lamp_battery_{k}_normal": led}


def small_panels(m, arts):
    """White plates with the identifier and mute buttons (left) and the power button (right)."""
    z, made = 118.0, {}
    out = [slab("id_plate", -120.6, -87.2, Y - 1.2, Y, 104.6, 129.0, m["white"], 0.3)]
    out.append(slab("id_plate", 87.2, 120.6, Y - 1.2, Y, 104.6, 129.0, m["white"], 0.3))
    for u, n, h in ((-111.0, "alert", 5.0), (-96.7, "mute", 4.8), (97.4, "power", 5.0)):
        out.append(turned("rear_button", [(4.3, Y - 0.2), (4.3, Y + 0.9), (3.8, Y + 1.2)], m["steel"], -u, z, 20))
        out.append(mark(m, arts, n, h, -u, z + (0.35 if n == "alert" else 0), Y + 1.25, BACK))
    made["lamp_uid_1"] = lens(m, arts, 105.0, z, Y + 0.3, 1, 1.0)
    made["lamp_power"] = lens(m, arts, -103.6, z, Y + 0.3, 1, 1.0)
    sides = {"id_panel": [], "power_panel": []}
    for o in [*out, *made.values()]:
        sides["id_panel" if o.data.vertices[0].co.x > 0 else "power_panel"].append(o)
    for n, objs in sides.items():
        tag(objs, n)
    return out, made


def cage(m):
    """Centre frame that holds the four modules, and the dark spaces behind and between."""
    out = []
    for s in (-1, 1):
        out.append(slab("cage_wall", s * 86.0, s * 87.0, dep(222), Y + 9, 2.0, 128.8, m["steel"]))
        out.append(slab("cage_lip", s * 82.4, s * 86.2, Y - 6, Y - 5, 2.0, 128.8, m["steel"]))
    for z in (28.4, 66.4, 104.2):
        out.append(slab("cage_shelf", -86, 86, dep(222), Y - 1.5, z, z + 1.0, m["steel"]))
    for s in (-1, 1):
        out.append(slab("bay_shelf", s * 87.0, s * 219, dep(222), Y - 3, 102.0, 103.0, m["steel"]))
    out.append(slab("fill_back", -219, 219, F + 430, F + 430.6, 1.6, 129.0, m["black"]))
    return tag(out, "chassis")


def rear_side(m, arts):
    """(parts, {name: lens})"""
    out, lamps = cage(m), {}
    made = [small_panels(m, arts)]
    made += [controller(m, arts, k) for k in "ab"] + [cooling(m, arts, k) for k in "ab"]
    made += [supply(m, arts, k) for k in PSU] + [battery(m, arts, k) for k in BATTERY]
    for parts, some in made:
        out += parts
        lamps |= some
    return out, lamps


def sockets():
    """Mouths of the sockets in the unit's frame, all facing +y: for the cables of the machine that this unit stands with."""
    out = {f"sfp_{k}": (-SFP[0], Y + 1.0, CTL[k] + SFP[1]) for k in CTL}
    out |= {f"mains_{k}": (-(PSU[k] + INLET[0]), Y + 2.0, INLET[1]) for k in PSU}
    return out | {f"lan_{k}": (-RJ[0], Y - 0.2, CTL[k] + RJ[1]) for k in CTL}


__all__ = ["rear_side", "ring", "sockets"]
