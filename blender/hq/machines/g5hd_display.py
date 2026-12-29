"""Apple Cinema HD Display 30 inch, A1083 (2004), with its 150 W supply A1098 and the four plugs of its one cable.

Complete in itself: any machine may use it. Call, in this order:
  arts = artwork(folder)            draws the pictures (g5hd_display_art.py)
  m = materials(folder)             materials of its own, all named hd_*
  parts, glass = display(m, arts)   own frame: middle of the foot at x = 0, hinge axis at y = 0, desk z = 0, front -Y, mm; tipped back TILT degrees
  parts = brick(m, arts)            the supply: middle of its underside at the origin, sockets towards +Y, label towards -Y
  dvi_plug, usb_plug, fw_plug(m, arts), dc_plug, breakout(m)   see each
  plain(parts, arts, m)             last: moves the plain colours into one sheet, so that the set costs few draws
  far(m), far_brick(m)              for the far model
CABLE is where the cord leaves the upright panel, `spot(CABLE)` the same place on the tipped one."""

import math

import commodore as cbm
import geo
import parts as pt
import pipeline as pl
import ports

from machines import g5_ports as gp
from machines import g5hd_display_art as ha

artwork = ha.artwork

W, H, D = 688.0, 452.0, 45.0
CAP = 1.8  # the white caps lie almost flush in the ends of the sheet
PIC = (640.0, 400.0)  # 2560 x 1600 of 0.250 mm
GAP = 1.7  # black round the picture
LOW = 28.0  # bezel below the picture
BASE = 543.0 - H  # lower edge of the upright panel above the desk
TILT = 5.0
PIN = 8.8  # radius of the hinge
HINGE = (0.0, 318.0)  # y, z of its axis
BACK = HINGE[0] - PIN - 2.6  # y of the rear face
FACE = BACK - D  # y of the front
PZ = BASE + LOW + PIC[1] / 2  # middle of the picture
CABLE = (0.0, BACK + 26.0, BASE + 103.0)
LEAN = math.radians(17.5)
THICK = 6.5  # of the foot
FRONT = -114.4  # y of its front edge: 215 mm deep with the bend
SIZE = (688.0, 215.0, 543.0)
CORD = 5.5  # radius of the thick cable, then of the four leads
LEADS = {"dvi": 3.0, "usb": 1.7, "fw": 1.7, "dc": 2.6}


def materials(a):
    alu = "#e3e4e5"
    m = {
        "alu": pl.material("hd_alu", alu, 0.35, 0.62, grain=a, normal=0.05),
        "steel": pl.material("hd_steel", "#c6c8ca", 0.28, 0.9),
        "sheet": pl.material("hd_sheet", "#ffffff", 0.4, tex=f"{a}/g5hd_display_sheet.png"),
        "matt": pl.material("hd_matt", "#ffffff", 0.95, tex=f"{a}/g5hd_display_sheet.png"),
        "decal": pl.material("hd_decal", "#ffffff", 0.4, tex=f"{a}/g5hd_display_decals.png", blend=True),
        "satin": pl.material("hd_satin", "#e9ebea", 0.27),
        "screen": pl.material("hd_screen", "#15171a", 0.32),
    }
    for n, c in ha.SWATCH.items():
        m[n] = pl.material("hd_" + n, c, 0.4)
    m["print"] = m["sheet"]
    return m


def plain(parts, arts, m):
    """Plain colours go into the sheet; the dark insides of sockets into the matt twin, so that no light glares in them."""
    sw = {"hd_" + n: uv for n, uv in arts["swatch"].items()}
    cbm.swatch(parts, {n: sw[n] for n in ("hd_black", "hd_dark", "hd_sock")}, m["matt"])
    cbm.swatch(parts, sw, m["sheet"])


# --- display ---------------------------------------------------------------


def section(x, inset=0.0, seg=5):
    return geo.yz(geo.rrect(D - 2 * inset, H - 2 * inset, 6.5 - inset, seg, FACE + D / 2, BASE + H / 2), x)


def shell(m):
    a = W / 2 - CAP
    ob = geo.loft("display_shell", [section(-a), section(a)], m["alu"])
    w, h = PIC[0] + 2 * GAP, PIC[1] + 2 * GAP
    geo.cut(ob, [geo.box("c", (w, 7, h), (0, FACE - 0.5, PZ - h / 2), None, 0)])
    caps = []
    for s in (-1, 1):
        q = [(a + 0.35, 0.1), (W / 2 - 1.0, 0.1), (W / 2 - 0.3, 0.4), (W / 2, 1.2)]
        caps.append(geo.loft("display_cap", [section(s * x, i) for x, i in q], m["satin"]))
        caps.append(geo.loft("display_gap", [section(s * (a - 0.2), 0.6), section(s * (a + 0.5), 0.6)], m["dark"], False, False))
    return ob, caps


def path():
    """Middle line of the foot: (y, z, way travelled), and the way at which the bend starts."""
    t, r = THICK / 2, 21.0
    y0, z0 = HINGE[0] + PIN - t, HINGE[1] + 2.0
    zb = t + r
    ln = (z0 - zb - r * math.sin(LEAN)) / math.cos(LEAN)
    cy = y0 + ln * math.sin(LEAN) - r * math.cos(LEAN)
    line = [(y0 + ln * math.sin(LEAN) * i / 8, z0 - ln * math.cos(LEAN) * i / 8) for i in range(8)]
    turn = math.pi / 2 + LEAN
    line += [(cy + r * math.cos(LEAN - turn * i / 10), zb + r * math.sin(LEAN - turn * i / 10)) for i in range(11)]
    line += [(cy + (FRONT + CORNER - cy) * i / 4, t) for i in range(1, 5)]
    line += [(FRONT + CORNER - CORNER * math.sin(math.pi / 2 * i / 6), t) for i in range(1, 7)]
    out, s = [], 0.0
    for i, p in enumerate(line):
        s += math.dist(p, line[i - 1]) if i else 0.0
        out.append((*p, s))
    return out, ln


CORNER = 23.0  # radius of the front corners
WIDE = (121.0, 191.0, 225.0)  # at the hinge, where the bend starts, at the front
HOLE = (96.0, 195.0, 24.6, 29.6)  # opening for the cable: ends measured down from the axis, radii of its upper and lower round


def egg(inset, seg=13):
    """Outline of the opening in the leaning sheet, (x, way down from the axis), wider below."""
    r0, r1 = HOLE[2] - inset, HOLE[3] - inset
    c0, c1 = HOLE[0] + HOLE[2], HOLE[1] - HOLE[3]
    k = math.asin((HOLE[3] - HOLE[2]) / (c1 - c0))
    up = [(r0 * math.cos(t), c0 - r0 * math.sin(t)) for t in (k + (math.pi - 2 * k) * i / seg for i in range(seg + 1))]
    low = [(-r1 * math.cos(t), c1 + r1 * math.sin(t)) for t in (-k + (math.pi + 2 * k) * i / seg for i in range(seg + 1))]
    return up + low


def stand(m):
    """Strip of aluminium: narrow at the hinge, wide at the desk, bent once, an egg-shaped opening with a white lip for the cable."""
    line, knee = path()
    total = line[-1][2]
    loops = []
    for i, (y, z, s) in enumerate(line):
        a, b = line[max(0, i - 1)], line[min(len(line) - 1, i + 1)]
        q = math.hypot(b[0] - a[0], b[1] - a[1])
        ny, nz = (b[1] - a[1]) / q * THICK / 2, -(b[0] - a[0]) / q * THICK / 2
        w = WIDE[0] + (WIDE[1] - WIDE[0]) * s / knee if s < knee else WIDE[1] + (WIDE[2] - WIDE[1]) * (s - knee) / (total - knee)
        end = total - s
        if end < CORNER:
            w -= 2 * (CORNER - math.sqrt(max(0.0, CORNER**2 - (CORNER - end) ** 2)))
        loops.append([geo.Vector((x * w / 2, y + e * ny, z + e * nz)) for x, e in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    ob = geo.loft("stand", loops, m["alu"])
    y0, z0 = line[0][:2]

    def lean(pts, out):  # a loop of the sheet, `out` mm behind its middle plane
        c, s = math.cos(LEAN), math.sin(LEAN)
        return [geo.Vector((x, y0 + (v + 2.1) * s + out * c, z0 - (v + 2.1) * c + out * s)) for x, v in pts]

    geo.cut(ob, [geo.loft("c", [lean(egg(0.0), -20), lean(egg(0.0), 20)], None)])
    geo.bevel(ob, 0.7, 1, 50)
    t = THICK / 2
    lip = [lean(egg(i), o) for i, o in ((-0.2, t - 0.4), (-0.2, t + 0.25), (0.4, t + 0.5), (4.2, t + 0.5), (4.6, t), (4.6, -t), (4.2, -t - 0.5), (0.4, -t - 0.5), (-0.2, -t - 0.25), (-0.2, 0.4 - t))]
    out = [ob, geo.loft("stand_lip", lip, m["white"], False, False)]
    out.append(geo.cylinder("hinge_pin", PIN, -60.5, 60.5, "x", m["alu"], HINGE, 24, 0.7))
    for s in (-1, 1):  # the ends of the hinge: a dark ring of flutes round a hexagon, as Apple's side view shows it
        a, b = sorted((s * 60.0, s * 60.7))
        out.append(geo.cylinder("hinge_end", PIN - 1.6, a, b, "x", m["pale"], HINGE, 20))
        a, b = sorted((s * 60.0, s * 60.8))
        out.append(geo.cylinder("hinge_hex", 2.9, a, b, "x", m["dark"], HINGE, 6))
    out.append(geo.box("stand_pad", (196, 180, 0.6), (0, -8, -0.4), m["pad"], 0.1, 1))
    return [geo.move(o, (0, 0, 0.4)) for o in out]


def back(m, arts, body):
    y = BACK
    r, u = (-1, 0, 0), (0, 0, 1)
    out = [pt.mark(m, arts, "apple_rear", 61, (0, y + 0.06, BASE + H / 2 + 124), r, u)]
    out.append(geo.cylinder("cable_disc", 24.2, y - 0.5, y + 1.0, "y", m["white"], (0, CABLE[2]), 36, 0.4))
    s = [(8.7, 0), (8.5, 9), (7.7, 11), (6.6, 11.4), (6.1, 24)]
    out.append(ports.turned("cable_gland", [(ports.circle(q, 20), y + d) for q, d in s], m["gland"], 0, CABLE[2]))
    out.append(geo.prism("lock_slot", geo.rrect(7.2, 3.4, 1.2, 2, 1, BASE + 66), "y", y - 1, y + 0.12, m["black"]))
    for made, x in ((gp.fw400(m), 188), (gp.fw400(m), 166), (gp.usb_a(m, tongue="tongue_d"), 138), (gp.usb_a(m, tongue="tongue_d"), 115)):
        out += gp.set_in(body, made, x, BASE + 9.8, y)
    out += [pt.mark(m, arts, n, 4.4, (x, y + 0.06, BASE + 17.4), r, u) for n, x in (("firewire", 177), ("usb", 126.5))]
    out.append(geo.box("hinge_bracket", (112, HINGE[0] - y, 10), (0, (HINGE[0] + y) / 2 - 0.5, HINGE[1] - 5), m["pale"], 0.8, 1))
    return out


def side(m, arts):
    """Touch buttons on the right-hand cap."""
    x, y = W / 2, FACE + D / 2
    out = []
    for name, z, ring in (("plus", 94, True), ("sun", 79.5, False), ("minus", 65, True), ("power", 30, True)):
        if ring:
            q = [(8.7, -0.1), (8.5, 0.18), (7.9, 0.18), (7.7, -0.1)]
            out.append(geo.loft("touch_ring", [geo.yz(ports.circle(a, 28, y, BASE + z), x + b) for a, b in q], m["satin"], False, False))
        out.append(pt.mark(m, arts, name, 6.6, (x + 0.06, y, BASE + z), (0, 1, 0)))
    return out


def display(m, arts):
    """(parts, glass). Lamp: `status_led`."""
    ob, body = shell(m)
    w, h = PIC[0] + 2 * GAP, PIC[1] + 2 * GAP
    glass, edge = geo.crt_glass(w, h, 0, FACE + 2.6, PZ, PIC, m["screen"], m["screen"])
    body += [edge, *back(m, arts, ob), *side(m, arts), ob]
    body.append(pt.mark(m, arts, "apple_front", 14, (0, FACE - 0.05, BASE + 15.4)))
    body.append(geo.cylinder("status_led", 0.6, FACE - 0.05, FACE + 0.5, "y", m["led_off"], (W / 2 - 45.4, BASE + 14.8), 10))
    for o in [*body, glass]:
        geo.move(o, (0, 0, 0), (-TILT, 0, 0), (0, *HINGE))
    return body + stand(m), glass


def spot(p):
    """Where a point of the upright panel goes when it is tipped back."""
    a = math.radians(-TILT)
    y, z = p[1] - HINGE[0], p[2] - HINGE[1]
    return (p[0], HINGE[0] + y * math.cos(a) - z * math.sin(a), HINGE[1] + y * math.sin(a) + z * math.cos(a))


# --- plugs: contacts forward at y = 0 looking to -Y, the lead leaves at y = TAIL[name] ----------

TAIL = {"dvi": 40.0, "usb": 31.0, "fw": 31.0, "dc": 32.0}


def _lead(name, m, r, y0, y1):
    """Short collar where a lead enters its plug."""
    s = [(2.9 * r, 2.9 * r, 1.4 * r, y0), (2.7 * r, 2.7 * r, 1.3 * r, y1 - 1), (2.2 * r, 2.2 * r, 1.08 * r, y1)]
    return ports.grip(name, s, m["cable"])


def _hood(name, m, w, h, r, y0, y1):
    e = 0.7
    s = [(w - 2 * e, h - 2 * e, r, y0), (w, h, r + e, y0 + e), (w, h, r + e, y1 - e), (w - 2 * e, h - 2 * e, r, y1)]
    return ports.grip(name, s, m["cable"])


def usb_plug(m, arts):
    out = [geo.box("usb_nose", (12.0, 11.0, 4.5), (0, -0.5, -2.25), m["steel"], 0.3, 1), _hood("usb_hood", m, 15.4, 8.4, 1.4, 4.8, 23)]
    out.append(_lead("usb_collar", m, LEADS["usb"], 22.8, TAIL["usb"]))
    out.append(pt.mark(m, arts, "usb", 6.0, (0, 14, 4.26), (-1, 0, 0), (0, -1, 0)))
    return out


def fw_plug(m, arts):
    out = [geo.box("fw_nose", (10.0, 9.0, 4.4), (0, -2.5, -2.2), m["steel"], 0.3, 1), _hood("fw_hood", m, 14.2, 9.0, 1.6, 1.4, 20)]
    out.append(_lead("fw_collar", m, LEADS["fw"], 19.8, TAIL["fw"]))
    out.append(pt.mark(m, arts, "firewire", 6.0, (0, 11, 4.56), (-1, 0, 0), (0, -1, 0)))
    return out


def dvi_plug(m, arts):
    """Flat hood; the screws run beside it and stand out behind."""
    out = [geo.box("dvi_nose", (23.4, 6, 7.8), (0, 0.4, -3.9), m["steel"], 0.6, 1), _hood("dvi_hood", m, 39.6, 15.6, 2.2, 1.8, 32)]
    for q in (-1, 1):
        out.append(geo.cylinder("dvi_screw", 3.0, 0.5, 42, "y", m["cable"], (q * 16.6, 0), 14, 0.5))
    out.append(_lead("dvi_collar", m, LEADS["dvi"], 31.8, TAIL["dvi"]))
    out.append(pt.mark(m, arts, "monitor", 7.0, (0, 22, 7.86), (-1, 0, 0), (0, -1, 0)))
    return out


def dc_plug(m):
    """Flat round-edged plug for the output of the supply."""
    out = [geo.box("dc_nose", (10.6, 6.0, 3.6), (0, 0, -1.8), m["steel"], 0.6, 1), _hood("dc_hood", m, 14.4, 8.6, 3.4, 0.6, 23)]
    return [*out, _lead("dc_collar", m, LEADS["dc"], 22.8, TAIL["dc"])]


FORK = {"dvi": 8.6, "dc": -8.8, "usb": 1.8, "fw": -3.0}  # x where the leads leave the breakout


def breakout(m):
    """Wedge where the thick cable parts: the cable enters at y = 0, the leads leave at y = 34 at x = FORK[name]. Middle at z = 0."""
    s = [(12.6, 12.6, 4.6, 0), (13.4, 13.0, 4.6, 0.8), (26.4, 11.6, 3.6, 33.2), (25.8, 11.0, 3.2, 34)]
    return [ports.grip("breakout", s, m["cable"])]


# --- supply ----------------------------------------------------------------

BW, BD, BH = 166.0, 78.0, 36.5
DC = (60.5, BD / 2, BH / 2)  # output socket
INLET = (-55.0, BD / 2, 19.4)


def brick(m, arts):
    """White block in two halves, the seam at half height; tone-on-tone apple on top, wording on the long side without sockets."""
    pts = geo.rrect(BW, BD, 13, 7)
    e, half = 1.6, BH / 2
    inn = lambda q: geo.rrect(BW - 2 * q, BD - 2 * q, 13 - q, 7)  # noqa: E731
    rings = [(e, 0.8), (0.3, 1.6), (0, 2.6), (0, half - 0.25), (0.35, half - 0.1), (0.35, half + 0.1), (0, half + 0.25), (0, BH - 1.2), (0.35, BH - 0.35), (1.2, BH)]
    ob = geo.loft("brick", [geo.xy(inn(q) if q else pts, z) for q, z in rings], m["satin"])
    y = BD / 2
    x, z = INLET[0], INLET[2]
    frame = geo.rrect(36, 23, 4.0, 4, x, z)
    geo.cut(ob, [geo.prism("c", frame, "y", y - 17, y + 3, None)], m["inlet"])
    neck = geo.prism("brick_inlet", geo.rrect(35.6, 22.6, 3.8, 4, x, z), "y", y - 9, y - 0.7, m["inlet"])
    n = [(x + u, z + v) for u, v in ports.iec_outline(24.6, 17.0, 4.6, 1.4)]
    geo.cut(neck, [geo.prism("c", n, "y", y - 8.4, y + 3, None)], m["dark"])
    out = [ob, neck]
    for q, h in ((-7, 1.6), (7, 1.6), (0, -2.6)):
        out.append(geo.box("inlet_pin", (2.0, 6.4, 4.0), (x + q, y - 5.4, z + h - 2), m["bright"], 0.3, 1))
    x, z = DC[0], DC[2]
    o, i = geo.rrect(12.8, 6.2, 3.0, 5, x, z), geo.rrect(10.8, 4.2, 2.0, 5, x, z)
    geo.cut(ob, [geo.prism("c", o, "y", y - 6, y + 3, None)], m["dark"])
    out.append(geo.loft("dc_rim", [geo.xz(o, y - 1), geo.xz(o, y + 0.1), geo.xz(i, y + 0.1), geo.xz(i, y - 4)], m["bright"], False, False))
    for k in range(5):
        out.append(geo.box("dc_pin", (0.8, 3, 0.5), (x + (k - 2) * 1.8, y - 3.5, z - 0.25), m["gold"], 0))
    f = -y - 0.06
    out.append(pt.mark(m, arts, "apple_brick", 16, (0, 0, BH + 0.05), (1, 0, 0), (0, 1, 0)))
    out.append(pt.wide(m, arts, "adapter", 98, (0, f, half + 0.6 + 6.7)))
    out.append(pt.wide(m, arts, "signs", 92, (2, f, half - 3.0 - 4.5)))
    for sx in (-1, 1):
        for sy in (-1, 1):
            out.append(geo.cylinder("brick_foot", 4.5, 0, 0.9, "z", m["pale"], (sx * 68, sy * 25), 12))
    return out


# --- far -------------------------------------------------------------------


def far(m):
    k = m["alu"]
    ob = geo.loft("f", [geo.yz(geo.rrect(D, H, 5, 1, FACE + D / 2, BASE + H / 2), x) for x in (-W / 2, W / 2)], k)
    w, h = PIC[0] + 2 * GAP, PIC[1] + 2 * GAP
    geo.cut(ob, [geo.box("c", (w, 7, h), (0, FACE - 0.5, PZ - h / 2), None, 0)])
    geo.move(ob, (0, 0, 0), (-TILT, 0, 0), (0, *HINGE))
    line, knee = path()
    y1, z1 = line[8][:2]
    ends = [(line[0][0], HINGE[1] + 7, WIDE[0], 3, 1), (y1, z1, WIDE[1], 3, 1), (y1 - 5, 10, WIDE[1], 2.2, -2.2), (y1 - 26, 3.6, 193, 0, -3), (FRONT, 3.6, 214, 0, -3)]
    loops = [[geo.Vector((x * q / 2, y + e * ny, z + e * nz)) for x, e in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, z, q, ny, nz in ends]
    return [ob, geo.loft("f", loops, k)]


def far_brick(m):
    return [geo.box("f", (BW, BD, BH), (0, 0, 0), m["alu"], 0)]
