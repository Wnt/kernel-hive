"""Apple Cinema Display 20 inch, A1081 (2004): one bent aluminium sheet with white end caps on an aluminium L-shaped foot.

Own frame: middle of the foot at x = 0, desk z = 0, front -Y, mm. Built upright, then tipped back about the hinge."""

import math

import geo
import parts as pt
import ports

from machines import g5_ports as gp

W, H, D = 471.0, 314.0, 36.0
CAP = 1.6  # the white caps lie almost flush in the ends of the sheet
PIC = (433.4, 270.9)  # 1680 x 1050 of 0.258 mm
LOW = 22.3  # bezel below the picture
BASE = 410.0 - H - 1.5  # lower edge of the panel above the desk
TILT = 5.0
HINGE = (62.0, 246.0)  # y, z of the pin
FACE = HINGE[0] - 11.0 - D  # y of the front
PZ = BASE + LOW + PIC[1] / 2  # middle of the picture
CABLE = (0.0, FACE + D + 20.0, BASE + 66.0)
LEAN = math.radians(17.5)


def section(x, inset=0.0, seg=5):
    return geo.yz(geo.rrect(D - 2 * inset, H - 2 * inset, 9.0 - inset, seg, FACE + D / 2, BASE + H / 2), x)


def shell(m):
    a = W / 2 - CAP
    ob = geo.loft("display_shell", [section(-a), section(a)], m["alu"])
    geo.cut(ob, [geo.box("c", (PIC[0] + 3.0, 7, PIC[1] + 3.0), (0, FACE - 0.5, PZ - PIC[1] / 2 - 1.5), None, 0)])
    caps = []
    for s in (-1, 1):
        q = [(a + 0.35, 0.1), (W / 2 - 1.0, 0.1), (W / 2 - 0.3, 0.4), (W / 2, 1.2)]
        caps.append(geo.loft("display_cap", [section(s * x, i) for x, i in q], m["satin"]))
        caps.append(geo.loft("display_gap", [section(s * (a - 0.2), 0.6), section(s * (a + 0.5), 0.6)], m["dark"], False, False))
    return ob, caps


def path():
    """Middle line of the stand: (y, z, way travelled), and the way at which the bend starts."""
    t, r = 6.0, 17.0
    y0, z0 = HINGE
    zb = t / 2 + r
    ln = (z0 - zb - r * math.sin(LEAN)) / math.cos(LEAN)
    cy = y0 + ln * math.sin(LEAN) - r * math.cos(LEAN)
    line = [(y0 + ln * math.sin(LEAN) * i / 8, z0 - ln * math.cos(LEAN) * i / 8) for i in range(8)]
    turn = math.pi / 2 + LEAN
    line += [(cy + r * math.cos(LEAN - turn * i / 8), zb + r * math.sin(LEAN - turn * i / 8)) for i in range(9)]
    front = -88.0
    line += [(cy + (front + 16 - cy) * i / 4, t / 2) for i in range(1, 5)]
    line += [(front + 16 - 16 * math.sin(math.pi / 2 * i / 5), t / 2) for i in range(1, 6)]
    out, s = [], 0.0
    for i, p in enumerate(line):
        s += math.dist(p, line[i - 1]) if i else 0.0
        out.append((*p, s))
    return out, ln


def stand(m):
    """Strip of 6 mm aluminium: narrow at the hinge, wide at the desk, bent once, an oval opening for the cable."""
    line, knee = path()
    total = line[-1][2]
    loops = []
    for i, (y, z, s) in enumerate(line):
        a, b = line[max(0, i - 1)], line[min(len(line) - 1, i + 1)]
        q = math.hypot(b[0] - a[0], b[1] - a[1])
        ny, nz = (b[1] - a[1]) / q * 3, -(b[0] - a[0]) / q * 3
        w = 86.0 + 58.0 * s / knee if s < knee else 144.0 + 18.0 * (s - knee) / (total - knee)
        end = total - s
        if end < 16:  # round front corners
            w -= 2 * (16 - math.sqrt(max(0.0, 256 - (16 - end) ** 2)))
        loops.append([geo.Vector((x * w / 2, y + e * ny, z + e * nz)) for x, e in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    ob = geo.loft("stand", loops, m["alu"])
    mid = 0.48 * knee
    c = (0, HINGE[0] + mid * math.sin(LEAN), HINGE[1] - mid * math.cos(LEAN))
    turn = (math.degrees(LEAN), 0, 0)
    geo.cut(ob, [geo.move(geo.prism("c", geo.rrect(40, 74, 19.9, 7), "y", -20, 20, None), c, turn)])
    geo.bevel(ob, 0.7, 1, 50)
    lip = [geo.xz(geo.rrect(w, h, w / 2 - 0.1, 7), y) for w, h, y in ((39.8, 73.8, -3.0), (44.0, 78.0, -3.5), (36.6, 70.6, -3.5), (36.6, 70.6, 3.5), (44.0, 78.0, 3.5), (39.8, 73.8, 3.0))]
    out = [ob, geo.move(geo.loft("stand_grommet", lip, m["white"], False, False), c, turn)]
    out.append(geo.cylinder("hinge_pin", 6.4, -43, 43, "x", m["alu"], (HINGE[0], HINGE[1] + 1), 20, 0.6))
    for s in (-1, 1):
        a, b = sorted((s * 42.5, s * 43.3))
        out.append(geo.cylinder("hinge_hex", 2.3, a, b, "x", m["dark"], (HINGE[0], HINGE[1] + 1), 6))
    out.append(geo.box("stand_pad", (126, 140, 0.6), (0, -8, -0.3), m["pad"], 0.1, 1))
    for s in (-1, 1):
        out.append(geo.prism("stand_strip", geo.rrect(7, 140, 3.4, 3, s * 67, -8), "z", -0.4, 0.3, m["white"]))
    return [geo.move(o, (0, 0, 0.4)) for o in out]


def back(m, arts, body):
    y = FACE + D
    r, u = (-1, 0, 0), (0, 0, 1)
    out = [pt.mark(m, arts, "apple_rear", 51, (0, y + 0.06, BASE + H * 0.74), r, u)]
    out.append(geo.cylinder("cable_disc", 23, y - 0.5, y + 1.0, "y", m["white"], (0, CABLE[2]), 32, 0.4))
    out.append(ports.grip("cable_gland", [(13, 13, 6.4, y), (12.4, 12.4, 6.1, y + 14), (9.6, 9.6, 4.7, y + 15), (9.0, 9.0, 4.4, y + 21)], m["white"], 0, CABLE[2]))
    out.append(geo.prism("lock_slot", geo.rrect(7.2, 3.4, 1.2, 2, 0, BASE + 31), "y", y - 1, y + 0.12, m["black"]))
    out.append(pt.wide(m, arts, "cinema", 37, (0, y + 0.06, BASE + 16), r, u))
    out.append(pt.wide(m, arts, "cinema_low", 42, (0, y + 0.06, BASE + 10.3), r, u))
    for made, x in ((gp.fw400(m), 173), (gp.fw400(m), 152), (gp.usb_a(m), 124), (gp.usb_a(m), 102)):
        out += gp.set_in(body, made, x, BASE + 13.2, y)
    out += [pt.mark(m, arts, n, 4.4, (x, y + 0.06, BASE + 20.8), r, u) for n, x in (("firewire", 162.5), ("usb", 113))]
    out.append(geo.box("hinge_bracket", (78, HINGE[0] - y + 1, 9), (0, (HINGE[0] + y) / 2 - 0.5, HINGE[1] - 3.5), m["pale"], 0.8, 1))
    return out


def side(m, arts):
    """Touch buttons on the right-hand cap."""
    x, y = W / 2, FACE + D / 2
    out = []
    for name, z, ring in (("plus", 80, True), ("sun", 67.5, False), ("minus", 55, True), ("power", 22, True)):
        if ring:
            q = [(5.8, -0.1), (5.7, 0.15), (5.3, 0.15), (5.2, -0.1)]
            out.append(geo.loft("touch_ring", [geo.yz(ports.circle(a, 24, y, BASE + z), x + b) for a, b in q], m["satin"], False, False))
        out.append(pt.mark(m, arts, name, 5.0 if ring else 5.6, (x + 0.06, y, BASE + z), (0, 1, 0)))
    return out


def display(m, arts):
    """(parts, glass)"""
    ob, body = shell(m)
    glass, edge = geo.crt_glass(PIC[0] + 3.0, PIC[1] + 3.0, 0, FACE + 2.6, PZ, PIC, m["screen"], m["screen"])
    body += [edge, *back(m, arts, ob), *side(m, arts), ob]
    body.append(pt.mark(m, arts, "apple_front", 11.8, (0, FACE - 0.05, BASE + 13)))
    body.append(geo.cylinder("status_led", 0.5, FACE - 0.05, FACE + 0.5, "y", m["sock"], (W / 2 - 41, BASE + 12.3), 10))
    for o in [*body, glass]:
        geo.move(o, (0, 0, 0), (-TILT, 0, 0), (0, *HINGE))
    return body + stand(m), glass


def spot(p):
    """Where a point of the upright panel goes when it is tipped back."""
    a = math.radians(-TILT)
    y, z = p[1] - HINGE[0], p[2] - HINGE[1]
    return (p[0], HINGE[0] + y * math.cos(a) - z * math.sin(a), HINGE[1] + y * math.sin(a) + z * math.cos(a))


def far(m):
    k = m["alu"]
    ob = geo.loft("f", [geo.yz(geo.rrect(D, H, 6, 1, FACE + D / 2, BASE + H / 2), x) for x in (-W / 2, W / 2)], k)
    geo.cut(ob, [geo.box("c", (PIC[0] + 3.0, 7, PIC[1] + 3.0), (0, FACE - 0.5, PZ - PIC[1] / 2 - 1.5), None, 0)])
    geo.move(ob, (0, 0, 0), (-TILT, 0, 0), (0, *HINGE))
    y0, z0 = HINGE
    t = math.tan(LEAN)
    ends = [(y0, z0 + 7, 86, 3, 1), (y0 + (z0 - 24) * t, 24, 142, 3, 1), (y0 + (z0 - 24) * t - 4, 8, 144, 2.2, -2.2), (y0 + 46, 3.4, 145, 0, -3), (-88, 3.4, 158, 0, -3)]
    loops = [[geo.Vector((x * w / 2, y + e * ny, z + e * nz)) for x, e in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, z, w, ny, nz in ends]
    return [ob, geo.loft("f", loops, k)]
