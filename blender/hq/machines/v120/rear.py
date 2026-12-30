"""Rear of the Sun Fire V120, laid out after Sun's rear drawing (v120_layout.rx, rz) with details from the photo of it; the graphics
card's bracket stands in the PCI opening. Faces look to +Y; +x is on the viewer's left.
"""

import math

import geo
import ports as pt
from machines.ultra20 import ports as up

from machines.dl380g9 import kit
from machines.dim8100.live import tag
from machines.proliant380.rear import high_density
from machines.v120.art import MAIN, REC
from machines.v120.case import FLOOR, knurled, XC
from machines.v120.layout import R, RI, rx, rz, STEP, USB, VGA

BACK = (-1, 0, 0)
TOP = 41.4
PSU = (199.4, 97.2, 4.4, 36.6)  # plate of the power supply: left, right, low, high
SERIAL = (rx(517), rx(563), rz(109), rz(52))
NET = (rx(573), rx(650), rz(106), rz(73))
SLOT = (rx(704), rx(922), 24.6, 38.5)  # opening of the PCI card
LINK = (rx(663.8), rx(676.9), 11.0)
SCSI = (rx(853), 12.0)
SERVICE = (rx(943), rx(957), 11.0)
MESH = (3.0, 95.0)


def vents():
    """Round holes over the pair of fans: six rows, 14 and 13 in turn."""
    out = []
    for j in range(6):
        n, x0 = (13, 82.8) if j % 2 == 0 else (14, 85.6)
        out += [kit.disc(x0 - 5.7 * i, 4.4 + 4.94 * j, 2.46, 12) for i in range(n)]
    return out


def sheets(m, arts):
    """The rear sheet, the step and the recessed sheet with its ledge."""
    k = m["galv"]
    a, b = SERIAL[:2]
    c, d = NET[:2]
    outer = [(-STEP * -1, FLOOR), (XC, FLOOR), (XC, TOP), (STEP, TOP)]
    holes = [kit.rect(PSU[1] + 0.8, PSU[0] - 0.8, PSU[2] + 0.8, PSU[3] - 0.8), kit.rect(a, b, *SERIAL[2:]), kit.rect(c, d, *NET[2:]), *vents()]
    out = [kit.sheet("rear", outer, holes, R, R - 1.2, k, back=True)]
    out.append(kit.block("step", STEP, STEP + 1.2, RI, R - 1.1, FLOOR, TOP, k))
    a, b, c, d = SLOT
    hi = [kit.rect(a, b, c, d), kit.rect(USB[0][0] - 6.5, USB[0][0] + 6.5, 8.9, 14.3), kit.rect(USB[1][0] - 6.5, USB[1][0] + 6.5, 8.9, 14.3)]
    hi += [kit.disc(-196.4 - 2.9 * (i % 2) * 0.5 - 2.9 * q, 21.4 + 2.5 * i, 1.12, 6) for i in range(7) for q in range(2)]
    hi += [kit.disc(-184.6 - 2.9 * i + 1.45 * (j % 2), 18.9 - 2.5 * j, 1.12, 6) for j in range(2) for i in range(6)]
    out.append(kit.sheet("recess", kit.rect(STEP, -XC, 2.0, TOP), hi, RI, RI - 1.2, k, back=True))
    out.append(kit.block("fill_ventdark", -182, -204, RI - 5, RI - 4, 15, 39, m["dark"]))
    out.append(kit.block("rearwall", -XC + 1.2, -XC, RI - 1, R, FLOOR, TOP, k))
    out.append(geo.prism("ledge", [(RI, 0.6), (R - 3, 0.6), (R - 1, 2.0), (R - 3, 3.0), (RI + 2, 3.6), (RI, 5.0)], "x", STEP, -XC + 8, k))
    for i in range(5):
        out.append(geo.cylinder("dimple", 1.0, RI + 3, RI + 4.0, "y", k, (-98 - 24 * i, 4.2), 8))
    x = rx(935)  # hook of the PCI card retainer
    out.append(kit.block("hook", x - 1.2, x + 1.2, RI - 0.2, RI + 0.8, 24, 38, k))
    # PCI retention plate with its captive screw, rivet
    out.append(kit.block("retainer", rx(661), rx(695), R - 0.2, R + 0.9, rz(68), rz(42), k, 0.3))
    out += knurled(m, arts, rx(674), rz(55), R + 0.8)
    out.append(kit.turned("rivet", [(2.9, R - 0.2), (2.9, R + 0.6), (2.3, R + 1.0), (1.2, R + 1.0), (1.2, R + 0.2)], m["steel"], rx(692), rz(94), 14))
    return out


def legends(m, arts):
    out = []
    for n, box, y in (("leg_main", MAIN, R + 0.08), ("leg_rec", REC, RI + 0.08)):
        x0, x1, z0, z1 = box
        out.append(geo.decal(n, x0 - x1, z1 - z0, ((x0 + x1) / 2, y, (z0 + z1) / 2), BACK, (0, 0, 1), m["decal"], arts[n][0]))
    out.append(kit.ink(m, arts, "earth", 5.6, (rx(328), R + 0.08, 24.3), BACK))
    out.append(kit.ink(m, arts, "r_wrench", 4.2, (SERVICE[0], RI + 0.08, 6.4), BACK))
    out.append(kit.ink(m, arts, "r_power", 3.6, (SERVICE[1], RI + 0.08, 6.4), BACK))
    return out


def jacks(m):
    """Two RJ45 over each other (the upper one upside down) and two side by side, each pair in one steel shell."""
    out = []
    m = {**m, "black": m["dark"]}
    y = R + 1.0
    a, b, c, d = SERIAL
    x, w = (a + b) / 2, a - b
    mid = (c + d) / 2
    out += pt.rj45(m, x, (mid + d) / 2 + 0.2, y, w - 0.3, d - mid - 0.5, up=True)
    out += pt.rj45(m, x, (c + mid) / 2 - 0.2, y, w - 0.3, mid - c - 0.5)
    a, b, c, d = NET
    w = (a - b) / 2
    out += [pt.rj45(m, a - w * (i + 0.5), (c + d) / 2, y, w - 0.2, d - c - 0.3) for i in range(2)][0]
    out += pt.rj45(m, a - w * 1.5, (c + d) / 2, y, w - 0.2, d - c - 0.3)
    return out


def led(m, arts, name, x, z, y, r=2.3):
    lens = kit.turned("lamp", [(r, y - 0.6), (r, y + 0.2), (r * 0.55, y + 1.05)], m["print"], x, z, 10)
    return tag(name, kit.paint(lens, m, arts, "lensrear"))


def usb(m, arts, x, z, y):
    face = up.chamfer(x, z, 12.4, 5.0, 0.3, 0.3)
    return [up.shell(m, face, 0.45, y - 0.8, y + 0.9, 3.0), up.plate(m, arts, "usbface", face, y - 1.6)]


def supply(m, arts):
    """Rear plate of the power supply: inlet, rocker, holes, two screws."""
    a, b, c, d = PSU
    y = R - 0.9
    holes, n = [], 0
    for j in range(10):
        z = 6.4 + 3.08 * j
        for i in range(14):
            x = 144.6 - 3.55 * (i + 0.5 * (j % 2))
            if x < 99.4 or math.hypot(x - rx(307), z - rz(79)) < 6.4:
                continue
            holes.append(kit.disc(x, z, 1.78, 6, math.pi / 2))
            n += 1
    out = [kit.sheet("psuplate", kit.rect(b, a, c, d), [kit.rect(166.0, 196.0, 10.0, 32.8), kit.rect(151.0, 162.6, 10.4, 31.2), *holes], y, y - 1.0, m["zinc"], back=True)]
    out.append(kit.block("fill_psudark", b + 1, 165, y - 7, y - 6, c + 1, d - 1, m["dark"]))
    x, z = 181.0, 21.4
    out += up.inlet({**m, "black": m["matt"]}, x, z, y)
    # rocker in its own housing beside the inlet: On above, Standby below
    x0, x1, z0, z1 = 163.6, 150.0, 9.6, 32.0
    frame = kit.sheet("rockerbox", kit.rect(x1, x0, z0, z1, 0.8), [kit.rect(x1 + 2.0, x0 - 2.0, z0 + 2.6, z1 - 2.6, 0.8)], y + 3.4, y - 1, m["matt"])
    prof = [(y - 4, z0 + 3), (y + 4.4, z0 + 3), (y + 5.4, z0 + 4.4), (y + 3.1, 20.8), (y + 5.0, z1 - 4.4), (y + 4.0, z1 - 3), (y - 4, z1 - 3)]
    rock = geo.prism("rocker", prof, "x", x1 + 2.5, x0 - 2.5, m["matt"], 0.5, 1)
    out += [frame, rock]
    xm = (x0 + x1) / 2
    for n_, z, up_ in (("one", 25.0, (0, 0.26, 1)), ("standby", 16.0, (0, -0.338, 1))):
        yy = y + (3.1 + (z - 20.8) * 0.28 if z > 20.8 else 3.1 + (20.8 - z) * 0.338) + 0.15
        out.append(kit.ink(m, arts, n_, 5.4, (xm, yy, z), BACK, up_))
    for px in (94, 307):
        out += kit.screw(m, arts, rx(px), rz(79), R - 0.4, 3.5, 2.4, 14, head="cross")
    return out


def studs(m):
    """The two earth studs, threaded."""
    out = []
    for py in (53, 88):
        st = [(3.4, R - 0.3), (3.4, R + 0.8), (2.0, R + 1.2)]
        for i in range(7):
            st += [(2.25, R + 1.8 + i * 1.2), (1.9, R + 2.4 + i * 1.2)]
        out.append(kit.turned("stud", [*st, (1.5, R + 11)], m["steel"], rx(328), rz(py), 12))
    return out


def fans(m, arts):
    """What shows through the round holes: wire cloth over two 40 mm fans, in the sheet bracket that holds them."""
    x0, x1 = MESH
    return [geo.decal("fill_mesh", x1 - x0 + 1, 38, ((x0 + x1) / 2, R - 4.0, 20.6), BACK, (0, 0, 1), m["print"], arts["mesh"][0])]


def card(m, arts):
    """Bracket of the PGX64 with its HD15 socket; the card lies flat."""
    a, b, c, d = SLOT
    y = RI - 1.3
    x, z = VGA
    out = [kit.sheet("bracket", kit.rect(a - 0.4, b + 0.4, c - 1.6, d + 1.4), [kit.rect(x - 9.4, x + 9.4, z - 5.2, z + 5.2, 1.6, 2)], y, y - 1.0, m["zinc"], back=True)]
    out += pt.dsub(m, arts, 9, x, z, y, "hd15", size=(16.9, 8.3, 24.99))
    return out


def rear(m, arts):
    """(chassis, connectors of the system board, power supply, graphics card)"""
    out = sheets(m, arts) + legends(m, arts) + studs(m) + fans(m, arts)
    board = jacks(m) + high_density(m, arts, *SCSI, RI)
    for x, z in USB:
        board += usb(m, arts, x, z, RI)
    for i, x in enumerate(LINK[:2]):
        out += led(m, arts, f"lamp_link_{i}", x, LINK[2], R)
    out += led(m, arts, "lamp_rear_fault", SERVICE[0], SERVICE[2], RI) + led(m, arts, "lamp_rear_power", SERVICE[1], SERVICE[2], RI)
    return out, board, supply(m, arts), card(m, arts)
