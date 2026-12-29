"""Rear of the Xserve (Early 2008): expansion slots, ports, identifier button, system information tab and the power supply bays.

u, z from the rear view on page 8 of Apple's User's Guide (SCALED), u running to the viewer's right; colours and depths from the photo of
the rear. A model's x is -u."""

import math

import geo
import ports

from machines import g5_ports as gp
from machines.xserve_front import lens
from machines.xserve_kit import (
    B,
    FLOOR,
    SLOTS,
    block,
    disc,
    fix,
    hexes,
    lathe,
    rear,
    rect,
    ring,
    sheet,
    swatch_uv,
    up,
    well,
)

BACK, Z = (-1, 0, 0), (0, 0, 1)
SLOT = ((-189.31, -95.3), (-56.06, 37.93))
SZ = (up(19.39), up(36.2))
SERIAL, DVI = (-184.0, up(10.3)), (-153.83, up(8.42))
ETH = (-78.65, -46.99, up(3.8), up(17.62))
RJ = (-69.92, -55.73)
FW, USB = (29.14, 45.96), (58.92, 67.72)
UID = (-207.88, up(7.55))
PSU = (76.9, 149.6)
EDGE = 76.9
TAG = (-33.5, 8.72, up(-1.28))


def flip(ps):
    """Outline seen from behind to model x, still counter-clockwise."""
    return [(-u, z) for u, z in reversed(ps)]


def fields():
    out = hexes(-182.36, 9, 10.04, (up(32.95), up(26.13), up(19.31)), up(20.48 - 1.19), up(36.4))
    out += hexes(-177.32, 8, 10.04, (up(36.39), up(29.55), up(22.79)), up(19.29), up(36.4))
    two = [[(u + 133.06, z) for u, z in p] for p in out]
    low = hexes(-143.5, 6, 10.47, (up(10.79), up(3.87), up(17.55)), up(1.5), up(16.53), 4.98, 4.81)
    low += hexes(-138.36, 6, 10.47, (up(14.21), up(7.29), up(0.4)), up(1.5), up(16.6), 4.98, 4.81)
    low += hexes(-165.1, 1, 1, (up(10.68), up(3.76), up(17.5)), up(1.4), up(16.53), 4.98, 4.81)
    low += hexes(-159.25, 2, 10.54, (up(14.2),), up(12.72), up(16.6), 4.98, 4.81)
    low += hexes(-154.09, 1, 1, (up(17.5),), up(12.72), up(16.53), 4.98, 4.81)
    low += hexes(-42.4, 7, 10.05, (up(14.43), up(7.6), up(0.78)), up(1.91), up(16.81))
    low += hexes(-37.33, 6, 10.05, (up(11.04), up(4.26), up(17.8)), up(1.89), up(16.81))
    mid = hexes(-80.8, 2, 10.42, (up(31.68), up(24.76)), None, None, 5.0, 4.8)
    mid += hexes(-75.64, 1, 1, (up(35.1), up(28.18), up(21.27)), up(22.42), up(36.35), 5.0, 4.8)
    return out, two, low, mid


def plate(m, open_slot=None):
    """The chassis' own rear: lower strip with the ports, and the piece between the slots."""
    one, two, low, mid = fields()
    e = ETH
    holes = [*low, *mid]
    holes.append(rect(e[0], e[1], e[2], e[3]))
    holes += [geo.rrect(12.6, 10.1, 0.9, 2, u, up(9.05)) for u in FW]
    holes += [geo.rrect(6.28, 14.08, 0.5, 1, u, up(11.06)) for u in USB]
    holes.append(geo.rrect(10.55, 6.55, 1.2, 2, *DVI))
    holes.append(ports.at(ports.dshape(19.4, 10.6, 2.2), *SERIAL))
    holes.append(disc(*UID, 3.6, 20))
    holes.append(rect(TAG[0], TAG[1], up(-1.95), up(-0.6)))
    out_ = [
        (-220.4, 0.3),
        (EDGE, 0.3),
        (EDGE, 23.0),
        (-55.6, 23.0),
        (-55.6, 41.6),
        (-95.8, 41.6),
        (-95.8, 23.0),
        (-220.4, 23.0),
    ]
    parts = [sheet("rear_plate", flip(out_), [flip(h) for h in holes], FLOOR, FLOOR - 1.0, m["steel"], back=True)]
    for n, ((a, b), h) in enumerate(zip(SLOT, (one, two), strict=True)):
        cover = [] if n == open_slot else parts
        cover.append(
            sheet(
                "slot_cover",
                flip(rect(a - 0.8, b + 0.8, SZ[0] - 1.4, SZ[1] + 1.4)),
                [flip(q) for q in h],
                SLOTS,
                SLOTS - 0.9,
                m["steel"],
                back=True,
            )
        )
        parts.append(block("slot_ledge", rear(a), rear(b), SLOTS, B - 0.4, SZ[0] - 0.9, SZ[0] - 0.1, m["steel"]))
        for u, s in ((a, -1), (b, 1)):
            parts.append(
                block(
                    "slot_cheek",
                    rear(u + s * 0.1),
                    rear(u + s * 0.8),
                    SLOTS,
                    B - 1.0,
                    SZ[0] - 0.9,
                    SZ[1] + 1,
                    m["steel"],
                )
            )
    return parts


def printed(m, arts, name, h, u, z, y=FLOOR + 0.06, mat="decal"):
    r, asp = arts[name]
    return geo.decal("d_" + name, h * asp, h, (rear(u), y, z), BACK, Z, m[mat], r)


def serial(m, arts):
    u, z = SERIAL
    p = ports.dsub({**m, "dark": m["disk"]}, arts, 9, rear(u), z, FLOOR - 0.6, None, posts=False, male=True)
    for s in (-1, 1):
        x = rear(u) + s * 11.95
        p.append(
            fix(
                lathe("serial_nut", [(2.75, FLOOR), (2.75, FLOOR + 4.6), (2.3, FLOOR + 5.0)], m["nickel"], x, z, 6),
                (x, FLOOR + 2, z),
            )
        )
        p.append(
            geo.face("serial_bore", [(a, FLOOR + 5.03, b) for a, b in disc(x, z, 1.25, 10)], (0, 1, 0), m["black"])
        )
    return p


def minidvi(m, arts):
    u, z = DVI
    o, i = geo.rrect(10.2, 6.2, 1.1, 2, rear(u), z), geo.rrect(9.2, 5.2, 0.8, 2, rear(u), z)
    p = [
        geo.loft(
            "dvi_shell",
            [ring(o, FLOOR - 1), ring(o, FLOOR + 0.7), ring(i, FLOOR + 0.7), ring(i, FLOOR - 0.4)],
            m["bright"],
            False,
            False,
        )
    ]
    p += well("dvi_well", i, FLOOR - 0.4, FLOOR - 7, m["bright"], m["black"])
    p.append(block("dvi_tongue", rear(u) - 4.0, rear(u) + 4.0, FLOOR - 7, FLOOR - 0.6, z - 0.75, z + 0.75, m["tongue"]))
    p.append(geo.decal("dvi_pins", 8.0, 1.5, (rear(u), FLOOR - 0.55, z), BACK, Z, m["print"], arts["dvipins"][0]))
    return p


def firewire(m, x, z):
    """FireWire 800 lying on its side: tin shell with the step for the plug's key above, pale tongue with its nine contacts."""
    y = FLOOR + 0.55
    o = geo.rrect(12.3, 9.8, 0.8, 2, x, z)
    i = [(-4.9, -3.5), (4.9, -3.5), (4.9, 2.7), (2.2, 2.7), (2.2, 3.7), (-2.2, 3.7), (-2.2, 2.7), (-4.9, 2.7)]
    i = [(x + a, z + b) for a, b in i]
    p = [sheet("fw_shell", o, [i], y, y - 2, m["bright"])]
    p += well("fw_well", i, y - 0.6, y - 9, m["bright"], m["black"])
    p.append(block("fw_tongue", x - 3.6, x + 3.6, y - 9, y - 1.0, z - 1.9, z + 0.5, m["tongue"], 0.15))
    p.append(block("fw_key", x - 0.8, x + 0.8, y - 9, y - 1.0, z - 1.0, z + 1.5, m["tongue"], 0.15))
    for k in range(4):
        q = x + (-2.7, -1.7, 1.7, 2.7)[k]
        p.append(block("fw_pin", q - 0.3, q + 0.3, y - 8, y - 1.6, z + 0.4, z + 0.66, m["gold"]))
    return p


def network(m, arts):
    """Two jacks in one tin shell: lilac-grey bodies, a green lens at the upper left and a clear one at the upper right of each."""
    a, b, c, d = ETH
    y = FLOOR + 0.7
    holes, p, lamps = [], [], {}
    for u in RJ:
        zt, zb, x = up(16.81), up(7.03), u
        holes.append(
            [
                (x - 6.16, zb),
                (x + 6.16, zb),
                (x + 6.16, zt - 2.6),
                (x + 3.2, zt - 2.6),
                (x + 3.2, zt),
                (x - 3.2, zt),
                (x - 3.2, zt - 2.6),
                (x - 6.16, zt - 2.6),
            ]
        )
    p.append(
        sheet(
            "rj_shell",
            flip(rect(a + 0.4, b - 0.4, c + 0.4, d - 0.4)),
            [flip(h) for h in holes],
            y,
            y - 6,
            m["steel"],
            inner=m["lilac"],
        )
    )
    for n, (u, h) in enumerate(zip(RJ, holes, strict=True)):
        p += well("rj_well", flip(h), y - 0.8, y - 11, m["lilac"], m["dark"])
        for i in range(8):
            x = rear(u + (i - 3.5) * 1.02)
            p.append(block("rj_pin", x - 0.24, x + 0.24, y - 8.4, y - 1.2, up(8.0), up(9.4), m["gold"]))
        for name, s, col in (("link", -1, "lens_g"), ("net", 1, "lens_c")):
            x, z = rear(u + s * 5.35), up(15.1)
            ob = block("rj_lens", x - 1.5, x + 1.5, y - 1.0, y + 0.12, z - 1.05, z + 1.05, m["sheet"], 0.15)
            swatch_uv(ob, m, arts, col)
            lamps[f"lamp_{name}_{(3 if name == 'link' else 1) - n}"] = ob  # port 2 is the left one
    return p, lamps


def tag(m, arts):
    """Pull-out plate with the system information, its bent end just outside its slot."""
    a, b, z = TAG
    x0, x1 = rear(b) + 1.2, rear(a) - 1.2
    out = [block("tag_plate", x0, x1, B - 78, B + 4.5, z - 0.35, z + 0.35, m["tag"], 0.0)]
    out.append(
        geo.prism(
            "tag_lip",
            [(B + 4.3, z - 0.35), (B + 6.4, z - 0.9), (B + 6.6, z - 0.4), (B + 4.5, z + 0.35)],
            "x",
            x0 - 2,
            x1 + 2,
            m["tag"],
        )
    )
    out.append(
        geo.decal("tag_print", 36, 40, ((x0 + x1) / 2, B - 27, z + 0.38), BACK, (0, -1, 0), m["print"], arts["tag"][0])
    )
    return out


def rotated(pts, u, z):
    """The inlet lies on its side: its cut corners look at the fan."""
    return [(u + b, z - a) for a, b in pts]


def supply(m, arts, seat, whole=False):
    """One 750 W power supply from its rear face forward: (parts, lens). `whole` adds the long box, which only the open version needs."""
    a, b = seat
    k, y = m["nickel"], B - 2.4
    du = a - PSU[0]
    fan = (97.98 + du, up(18.02))
    # face: a tin sheet with the fan's opening, whose top and bottom are cut flat
    r = 20.3
    hole = [
        (max(a + 1.6, fan[0] + r * math.cos(t)), min(max(fan[1] + r * math.sin(t), up(-1.2)), up(37.2)))
        for t in (2 * math.pi * i / 40 for i in range(40))
    ]
    box = rect(a + 0.9, a + 71.4, up(-2.3), up(38.4))
    inl = (122.6 + du, 145.6 + du, up(0.1), up(30.9))
    notch = [
        (inl[0], up(29.9)),
        (inl[0] + 8, up(38.2)),
        (inl[1] + 0.2, up(38.2)),
        (inl[1] + 0.2, up(0.4)),
        (inl[0] + 8, up(0.4)),
        (inl[0], up(8.4)),
    ]
    p = [sheet("psu_face", flip(box), [flip(hole), flip(notch[::-1])], y, y - 1.2, k)]
    p.append(block("psu_backing", rear(a + 1), rear(a + 71.2), y - 34, y - 33, up(-2), up(38), m["black"]))
    p.append(geo.loft("psu_duct", [ring(flip(hole), y - 1.0), ring(flip(hole), y - 32)], m["fan"], False, False))
    p += fan_rotor(m, fan, y)
    p += guard(m, fan, y)
    # black block of the mains inlet with its deep socket
    p.append(
        sheet(
            "psu_inletplate",
            flip(rect(inl[0], inl[1] + 0.4, up(0.2), up(38.3))),
            [flip(rotated(ports.iec_outline(24.9, 16.6, 4.6, 1.2)[::-1], 132.8 + du, up(15.5)))],
            y - 2.2,
            y - 10,
            m["inlet"],
        )
    )
    p.append(block("psu_shelf", rear(inl[0]), rear(inl[1]), y - 2.5, y - 1.7, up(30.8), up(38.3), m["washer"]))
    frame = flip(rotated(ports.iec_outline(30.0, 21.4, 6.2, 1.8)[::-1], 134.0 + du, up(15.5)))
    inner = flip(rotated(ports.iec_outline(24.9, 16.6, 4.6, 1.2)[::-1], 132.8 + du, up(15.5)))
    if len(frame) == len(inner):
        p.append(
            geo.loft(
                "psu_inlet",
                [ring(frame, y - 2.3), ring(frame, y + 0.5), ring(inner, y + 0.5), ring(inner, y - 4)],
                m["inlet"],
                False,
                False,
            )
        )
    p += well("psu_socket", inner, y - 4, y - 20, m["inlet"], m["black"])
    for q, w in ((-7.0, 137.0 - 132.8 - 1.8), (7.0, 137.0 - 132.8 - 1.8), (0.0, -2.6)):
        p.append(
            block(
                "psu_blade",
                rear(132.8 + du + w - 2),
                rear(132.8 + du + w + 2),
                y - 20,
                y - 4,
                up(15.5 + q) - 1,
                up(15.5 + q) + 1,
                m["steel"],
                0.3,
            )
        )
    p.append(lever(m, a + 4.9, y))
    led = lens(m, arts, "psu_lens", 0, 0, 1.9, "lens_g", 0)
    geo.move(led, (0, 0, 0), (0, 0, 180))
    geo.move(led, (rear(130.6 + du), y - 1.6, up(34.1)))
    p += clip(m, a + 41.7, y)
    # the long tin box behind it
    if whole:
        p.append(block("psu_box", rear(a + 0.9), rear(a + 71.4), B - 345, y - 34.5, up(-2.0), up(38.0), k, 0.6))
    p.append(block("psu_skirt", rear(a + 0.9), rear(a + 71.4), y - 34.5, y - 1.2, up(-2.0), up(-1.4), k))
    for s in (a + 0.9, a + 71.0):
        p.append(block("psu_skirt", rear(s), rear(s + 0.4), y - 34.5, y - 1.2, up(-2.0), up(38.0), k))
    p.append(block("psu_skirt", rear(a + 0.9), rear(a + 71.4), y - 34.5, y - 1.2, up(37.5), up(38.0), k))
    return p, led


def fan_rotor(m, at, y):
    u, z = at
    x = rear(u)
    out = [lathe("fan_hub", [(12.6, y - 22), (12.6, y - 9), (11.4, y - 8.2)], m["fan"], x, z, 24)]
    for i in range(7):
        a = 2 * math.pi * i / 7
        pts = []
        for r, t, d in ((12.2, -0.24, -20), (19.4, -0.3, -21), (19.4, 0.28, -10), (12.2, 0.3, -10)):
            pts.append(geo.Vector((x + r * math.cos(a + t), y + d, z + r * math.sin(a + t))))
        out.append(geo.face("fan_blade", pts, (0, 1, 0), m["fan"]))
    out.append(geo.face("fan_label", [(a_, y - 8.1, b_) for a_, b_ in disc(x, z, 10.4, 24)], (0, 1, 0), m["inlet"]))
    return out


def wire(name, pts, r, mat, n=6, per=5):
    return geo.tube(name, pts, r, mat, n, per)


def guard(m, at, y):
    """Two rings and the pair of bent bars that hold them."""
    u, z = at
    x, out = rear(u), []
    for r in (17.0, 8.3):
        loops = []
        for i in range(32):
            t = 2 * math.pi * i / 32
            c = geo.Vector((x + r * math.cos(t), y + 0.7, z + r * math.sin(t)))
            e = geo.Vector((math.cos(t), 0, math.sin(t)))
            loops.append(
                [
                    c + (e * math.cos(q) + geo.Vector((0, 1, 0)) * math.sin(q)) * 0.62
                    for q in (math.pi / 3 * j for j in range(6))
                ]
            )
        out.append(geo.loft("guard_ring", loops, m["steel"], False, False, True))
    for s in (-1, 1):
        q = [
            (s * 15.2, -15.0),
            (s * 7.5, -7.2),
            (s * 2.4, -2.2),
            (s * 2.0, 0),
            (s * 2.4, 2.2),
            (s * 7.5, 7.2),
            (s * 15.2, 15.0),
        ]
        out.append(wire("guard_bar", [(x + a, y + 1.7, z + b) for a, b in q], 0.62, m["steel"], 6, 3))
    return out


def lever(m, u, y):
    """Dark plastic latch that is also the handle of the supply."""
    q = lambda i, d: ring(flip(geo.rrect(7.2 - 2 * i, 36.7 - 2 * i, 3.5 - i, 4, u, up(18.0))), y + d)  # noqa: E731
    return geo.loft("psu_lever", [q(0, -1.0), q(0, 9.0), q(0.35, 10.2), q(1.3, 11.0)], m["lever"], False, True)


def clip(m, u, y):
    """Wire that holds the mains plug: two eyes on the face, the loop round the plug's neck."""
    out = []
    for z in (up(33.9), up(0.2)):
        x = rear(u)
        out.append(
            geo.loft(
                "clip_eye",
                [ring(disc(x, z, r, 12), y + d) for r, d in ((2.5, 0), (2.4, 1.5), (1.4, 2.6))],
                m["nickel"],
                False,
                True,
            )
        )
    # seen flat: s along the arm, z from its middle; the arm stands turned out so far that its bow holds the neck of the plug
    half = [
        (0, 17),
        (6, 16.2),
        (24, 13.6),
        (36, 9.8),
        (43, 9.6),
        (45.6, 7.7),
        (43, 5.8),
        (38.6, 5.8),
        (35.2, 3.4),
        (34.2, 0),
    ]
    flat = half + [(a, -z) for a, z in reversed(half[:-1])]
    t = math.radians(69)
    out.append(
        wire(
            "clip_wire",
            [(rear(u + a * math.cos(t)), y + 1.8 + a * math.sin(t), up(17.05) + z * 0.985) for a, z in flat],
            0.8,
            m["steel"],
            6,
            3,
        )
    )
    return out


def inlet_at(which=0):
    """Where the plug of a power supply sits: x, y, z."""
    return rear(132.8 + 72.7 * which), B - 1.9, up(15.5)


def blank_plate(m, a, b):
    """Filler of the second bay."""
    out = [block("blank_face", rear(a), rear(b), B - 6.6, B - 5.6, up(-1.71), up(37.54), m["nickel"], 0.3)]
    out.append(block("blank_body", rear(a), rear(b), B - 60, B - 6.6, up(-1.7), up(-1.0), m["nickel"]))
    return out


def rear_side(m, arts, full=False):
    """(fixed parts, power supply, blank of bay 2, tag, {name: lens}). `full`: a second supply in place of the blank, a card in slot 1."""
    body = plate(m, 1 if full else None)
    lamps = {}
    q, more = network(m, arts)
    body += q + serial(m, arts) + minidvi(m, arts)
    lamps.update(more)
    for u in FW:
        body += firewire(m, rear(u), up(9.05))
    for u in USB:
        body += [
            geo.move(geo.move(o, (0, 0, 0), (0, 90, 0)), (rear(u), FLOOR + 0.2, up(11.06))) for o in gp.usb_a(m)[0]
        ]
    # system identifier: a clear button that is its own lamp
    x, z = rear(UID[0]), UID[1]
    ob = fix(
        lathe("uid_rear", [(3.35, FLOOR - 1), (3.35, FLOOR + 0.6), (2.9, FLOOR + 1.0)], m["sheet"], x, z, 20),
        (x, FLOOR - 0.5, z),
    )
    lamps["lamp_uid_1"] = swatch_uv(ob, m, arts, "lens_c")
    for name, h, u, zz in (("alert_grey", 3.3, -207.88, up(0.75)), ("serial", 3.6, -184.0, up(0.6)), ("display", 3.0, -153.78, up(0.8)), ("two", 2.7, -70.0, up(0.53)),
                           ("ethernet_grey", 3.6, -62.8, up(0.53)), ("one", 2.7, -55.43, up(0.53)), ("firewire", 4.2, 37.5, up(0.7)), ("usb_grey", 4.3, 63.35, up(0.8))):  # fmt: skip
        body.append(printed(m, arts, name, h, u, zz))
    for u in (-88.52, -62.86):  # screws of the slot covers
        x, z = rear(u), up(30.11)
        body.append(
            fix(
                lathe(
                    "riser_cup",
                    [(3.5, FLOOR + 0.1), (3.3, FLOOR + 0.5), (2.5, FLOOR + 0.5), (2.5, FLOOR + 0.05)],
                    m["nickel"],
                    x,
                    z,
                    20,
                    False,
                    False,
                ),
                (x, FLOOR, z),
            )
        )
        body.append(
            fix(
                lathe("riser_screw", [(2.26, FLOOR), (2.26, FLOOR + 0.6), (1.7, FLOOR + 0.95)], m["steel"], x, z, 16),
                (x, FLOOR - 1, z),
            )
        )
        body.append(printed(m, arts, "phillips", 2.4, u, z, FLOOR + 1.0))
    body.append(block("fill_dark", rear(-219), rear(75), B - 80, B - 79, 1.2, 40.8, m["black"]))
    body.append(block("fill_floor", rear(-219), rear(75), B - 79, FLOOR - 1.2, 2.2, 2.35, m["black"]))
    psu, led = supply(m, arts, PSU)
    lamps["lamp_supply"] = led
    a, b = 149.63 + 1.3, 219.61
    if full:
        blank, led = supply(m, arts, tuple(v + 72.7 for v in PSU))
        lamps["lamp_supply_1"] = led
    else:
        blank = blank_plate(m, a, b)
    # mouth of the bay behind the blank, and the wall between the two bays
    body.append(block("bay_divider", rear(149.63), rear(148.85), B - 62, B - 1.8, 0.8, up(38.7), m["steel"]))
    body.append(block("bay_edge", rear(77.6), rear(76.9), B - 60, FLOOR, 0.8, up(38.7), m["steel"]))
    return body, psu, blank, tag(m, arts), lamps


__all__ = ["inlet_at", "rear_side"]
