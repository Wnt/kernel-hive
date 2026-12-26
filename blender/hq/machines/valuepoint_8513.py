"""IBM 8513 colour display (12 inch PS/2 VGA display with its tilt and swivel stand).

Local frame: x 0 in the middle, y 0 the front face, z 0 the desk. The housing is built level in its own
frame (z 0 at the lower edge of the front) and then tipped back by TILT on the stand. Needs the material
keys pearl, greige, plate, decal, screen, tube and steel and the swatches of valuepoint_art. Used by
valuepoint.py; other IBM sets may import it. Sources: valuepoint.sources.md.
"""

import math

import commodore as cbm
import geo
import ports
from commodore import plate

from machines.ibm_live import tag

# --- the picture tube, all in millimetres: measured, see the source table --------------------
GLASS = (248.0, 185.0)  # visible outline of the glass
GLASS_R = 9.0  # its corners
GLASS_BOW = (1.0, 2.7)  # how much its sides and its top and bottom bulge
TUBE_RADIUS = 520.0  # spherical, the same up and down
APEX = 12.0  # middle of the glass behind the front face
RASTER = (232.0, 174.0)  # the lit picture
# --------------------------------------------------------------------------------------------

W, H = 321.0, 262.0  # front face
D = 372.0  # front to rear face
LIFT, TILT, PIVOT = 50.0, 10.0, 165.0  # height of the front on the level display; pose; depth of the swivel
SEAM, STEP, NECK = 72.0, 91.0, 142.0  # joint behind the front, end of the collar, end of the taper
BW, TOP, REAR0, REAR1 = 268.0, 228.0, 38.0, 224.0  # rear housing: width, top at the neck, rear face from-to
CZ = 134.0  # height of the middle of the glass
G0, PITCH, GN = 157.0, 5.8, 37  # grille: first groove, pitch, number of grooves
BASE = (190.0, 205.0)


def pose(ob):
    return geo.move(ob, (0, 0, LIFT), (-TILT, 0, 0), (0, PIVOT, 0))


def bowed(w, h, r, bow, cz, y, n=8, seg=4):
    """Rounded rectangle with bulging sides at depth y, a number or a function of (x, z)."""
    out = []
    for x, z in geo.rrect_n(w, h, r, seg, n):
        if abs(abs(x) - w / 2) < abs(abs(z) - h / 2):
            x += math.copysign(bow[0] * (1 - (2 * z / h) ** 2), x)
        else:
            z += math.copysign(bow[1] * (1 - (2 * x / w) ** 2), z)
        out.append(geo.Vector((x, y(x, z) if callable(y) else y, cz + z)))
    return out


def lip(d):
    """Depth just in front of the glass at (x, z from its middle)."""
    return lambda x, z: geo.tube_y(x, z, 0, APEX, TUBE_RADIUS) + d


def outline(w, z0, z1, r, y, seg=6):
    return geo.xz(geo.rrect(w, z1 - z0, r, seg, 0, (z0 + z1) / 2), y)


def front(m, arts):
    """Pearl shell with its rim, grey surround with the opening, tube face, badge and lamp."""
    k = []
    shell = [outline(W - 7.6, 3.8, H - 3.8, 6, 9), outline(W - 7.6, 3.8, H - 3.8, 6, 2.2), outline(W - 6.4, 3.2, H - 3.2, 7, 0.5), outline(W - 5, 2.5, H - 2.5, 7.4, 0),
             outline(W - 2.2, 1.1, H - 1.1, 8.6, 0), outline(W - 0.6, 0.3, H - 0.3, 9.2, 0.6), outline(W, 0, H, 9.5, 2.2),
             outline(W + 7, -4, H + 3.4, 9.5, SEAM - 1.6), outline(W + 5.8, -3.4, H + 2.8, 9, SEAM - 1), outline(W - 4, 2, H - 2, 6, SEAM - 1)]  # fmt: skip
    ob = geo.loft("front", shell, m["pearl"], False, False)
    geo.shade(ob, math.radians(28))
    k.append(ob)
    # the grey surround: groove at its edge, flat face, rounded brow, sloped walls down to the glass
    n, c = 8, 132.0
    flat = (0, 0)
    g = [bowed(W - 7.4, H - 7.4, 6, flat, H / 2, 6, n), bowed(W - 8.6, H - 8.6, 5.6, flat, H / 2, 2.6, n), bowed(W - 10, H - 10, 5, flat, H / 2, 1.7, n),
         bowed(262, 199, 10.5, flat, c, 1.7, n), bowed(259, 196, 9.5, flat, c, 2.3, n), bowed(257, 194, 8.8, flat, c, 4.0, n),
         bowed(GLASS[0] + 1.2, GLASS[1] + 1.2, GLASS_R + 0.4, GLASS_BOW, CZ, lip(-1.4), n), bowed(*GLASS, GLASS_R, GLASS_BOW, CZ, lip(-0.7), n),
         bowed(GLASS[0] + 1, GLASS[1] + 1, GLASS_R, GLASS_BOW, CZ, lip(2.5), n)]  # fmt: skip
    ob = geo.loft("surround", g, m["greige"], False, False)
    geo.shade(ob, math.radians(26))
    k.append(ob)
    screen, rim = geo.crt_face(GLASS[0] + 10, GLASS[1] + 12, TUBE_RADIUS, APEX, CZ, RASTER, m["screen"], m["tube"], 14, corner=0)
    k.append(rim)
    x, z = -132.5, H / 2 + 112.5
    seat = [geo.xz(geo.rrect(28.9 - 2 * i, 21.4 - 2 * i, 10.7 - i, 7, x, z), y) for i, y in ((0, 1.62), (0.35, 1.62), (0.45, 1.78), (0.46, 1.78))]
    k.append(geo.loft("mseat", seat, m["mseat"], False, False))
    k.append(cbm.rounded(m, arts, "vp_mbadge", 28, 20.5, 10.2, (x, 1.45, z), (1, 0, 0), (0, 0, 1)))
    x, z = 119.0, H / 2 - 114.5
    k += [geo.box("lampwell", (7, 1, 3.8), (x, 2.06, z - 1.9), m["dark"], 0.2, 1), *tag("lamp_monitor", geo.box("lamp", (5.8, 1, 2.7), (x, 1.95, z - 1.35), m["ledoff"], 0.2, 1))]
    return k, screen


def recess(shell, side, y0, y1, z0, z1, depth, mat, r=4.5):
    """Sunk field in a side wall (side -1 left, 1 right)."""
    pts = geo.rrect(y1 - y0, z1 - z0, r, 4, (y0 + y1) / 2, (z0 + z1) / 2)
    a, b = sorted((side * (BW / 2 - depth), side * (BW / 2 + 30)))
    geo.cut(shell, [geo.prism("s", pts, "x", a, b, None)], mat)


def housing(m, arts):
    """Rear housing: collar with taper, ribbed box, and the controls on both sides."""
    k = []
    neck = [outline(W - 4, 2, H - 2, 6, SEAM - 2), outline(W + 5.6, -3.6, H + 2.9, 9, SEAM + 0.4), outline(W + 7, -4, H + 3.4, 9.5, SEAM + 1.2),
            outline(W + 7, -4, H + 3.4, 9.5, STEP - 1.4), outline(W + 5.4, -3.4, H + 2.4, 9, STEP + 0.6), outline(BW, 24, TOP, 8, NECK), outline(BW - 12, 30, TOP - 6, 6, NECK + 8)]  # fmt: skip
    collar = geo.loft("collar", neck, m["pearl"], True, True)
    geo.shade(collar, math.radians(24))
    k.append(geo.loft("joint", [outline(W + 3.4, -2.4, H + 1.8, 8, y) for y in (SEAM - 4, SEAM + 3)], m["dark"], False, False))
    side = [(96, -3.4), (275, 3.5), (D, REAR0), (D, REAR1), (NECK - 6, TOP + 0.3), (100, TOP - 8)]
    body = geo.prism("housing", side, "x", -BW / 2, BW / 2, m["pearl"], 5.5, 3)
    cuts = []
    for i in range(GN):
        y = G0 + PITCH * i
        low, lor = (204.0 if y < 241 else 186.0), (204.0 if y < 197 else 186.0)  # clear of the control recesses, left and right
        t = TOP - (y - NECK) * (TOP - REAR1) / (D - NECK)
        b, c = BW / 2 + 9, BW / 2 - 8.0
        ring = [(-b, low), (-b, 250), (b, 250), (b, lor), (c, lor), (c, t - 9), (c + 3.4, t - 4), (c - 1, t - 2.0),
                (-c + 1, t - 2.0), (-c - 3.4, t - 4), (-c, t - 9), (-c, low)]  # fmt: skip
        cuts.append(geo.prism("s", ring, "y", y - 1.55, y + 1.55, None))
    geo.cut(body, cuts, m["floor"])
    # on the sides the grooves are open slots: dark inside, soft and light only on top
    body.data.materials.append(m["dark"])
    floor, dark = body.data.materials.find(m["floor"].name), len(body.data.materials) - 1
    for f in body.data.polygons:
        if f.material_index == floor and abs(f.center.x) > BW / 2 - 8.6:
            f.material_index = dark
    for s in (-1, 1):  # the bars that cross the grooves on the sides, just under the skin: rows of small holes are left between them
        for z in (189.4, 194.8, 200.2, 205.6, 211.0, 216.4):
            y0 = (240.5 if s < 0 else 196.0) if z < 204 else G0 - 1
            k.append(geo.box("bar", (1.6, 370 - y0 - 3, 2.2), (s * (BW / 2 - 2.4), (y0 + 367) / 2, z), m["bar"], 0))
    for s, a, b in ((-1, 127.6, 238.0), (1, 130.0, 192.5)):
        for ob in (body, collar):
            recess(ob, s, a, b, 182.4, 200.6, 6.5, m["pearl"])
    recess(body, -1, 146.0, 222.6, 163.6, 176.0, 1.2, m["pearl"], 1.4)
    recess(body, 1, 146.0, 178.0, 163.6, 176.0, 1.2, m["pearl"], 1.4)
    k += [collar, body]
    x = BW / 2 - 6.5
    for y in (159.6, 204.0):  # brightness and contrast wheels
        arc = [(-x - 5.6 * (1 - (q / 17.5) ** 2) - 0.6, y + q) for q in (-16.4, -12, -6, 0, 6, 12, 16.4)]
        k.append(geo.prism("wheel", [(-x + 2, y - 16.4), *arc, (-x + 2, y + 16.4)], "z", 186.4, 197.0, m["teal"], 0.4, 1))
        k.append(geo.box("wheelgap", (0.5, 35.4, 13), (-x - 0.1, y, 185.2), m["void"], 0))
    k.append(geo.box("swframe", (2.4, 25.0, 12.4), (x + 0.9, 158.9, 185.3), m["black"], 0.5, 1))
    rock = [(x, 147.4), (x + 6.4, 147.4), (x + 3.5, 158.8), (x + 4.4, 170.4), (x, 170.4)]
    k.append(geo.prism("rocker", rock, "z", 186.2, 196.8, m["red"], 0.5, 2))
    for s, y, name in ((-1, 205, "sun"), (-1, 161, "contrast"), (1, 154.4, "off"), (1, 172, "on")):
        right = (0, s, 0)
        k.append(plate({"plate": m["decal"]}, arts, "vp_s_" + name, 9.5, 9.5, (s * (BW / 2 - 1.1), y, 169.8), right, (0, 0, 1)))
    n = geo.Vector((0, 36, 51)).normalized()
    for x in (-117, 117):  # screws of the housing, sunk in the upper taper
        hole = geo.cylinder("screwhole", 4.2, -1.0, 0.12, "z", m["void"], (0, 0), 16)
        k.append(geo.move(hole, (x, STEP + 12, H + 2.4 - 11.4 * 36.4 / 50.4), (-math.degrees(math.atan2(n.y, n.z)), 0, 0)))
    return k, body


def rear(m, arts, body):
    """Rear face: two sunk strips, badge, label, mains inlet and the clamp of the video cable."""
    k = []

    def at(u, v):  # u from the left edge as seen from behind, v up from the lower edge
        return BW / 2 - u, REAR0 + v * (REAR1 - REAR0) / 190

    def field(u0, u1, v0, v1, d, r):
        (xa, za), (xb, zb) = at(u0, v0), at(u1, v1)
        pts = geo.rrect(xa - xb, zb - za, r, 3, (xa + xb) / 2, (za + zb) / 2)
        return geo.prism("s", pts, "y", D - d, D + 20, None)

    geo.cut(body, [field(3, 264.5, 148, 186.5, 3, 2), field(3, 264.5, 10.5, 61, 3, 2), field(98.6, 166.4, 67, 143.8, 0.9, 1.2)], m["pearl"])
    r, u = (-1, 0, 0), (0, 0, 1)
    x, z = at(132.5, 105.4)
    k.append(plate(m, arts, "vp_8513label", 67.4, 76.2, (x, D - 0.78, z), r, u))
    x, z = at(22.6, 130.6)
    k.append(cbm.rounded(m, arts, "vp_mrear", 27, 20, 9.9, (x, D + 0.15, z), r, u))
    y = D - 3
    x, z = at(44, 31.5)
    flange = geo.box("minlet", (33.4, 23.4, 25.6), (x, y - 10.2, z - 12.8), m["black"], 2.6, 3)
    geo.cut(flange, [geo.prism("s", [(x + a, z + b) for a, b in ports.iec_outline(24.4, 16.6, 4.4, 1.2, False)], "y", y - 15, y + 9, None)], m["black"])
    geo.move(flange, (0, 0, 0))
    geo.cut(body, [geo.prism("s", geo.rrect(29, 22, 2, 2, x, z), "y", y - 16, y + 9, None)], m["void"])
    k += [flange, *inlet_pins(m, x, z, y)]
    x, z = at(86.8, 36.8)
    clamp = geo.box("clamp", (27, 9, 46), (x, y - 2.2, z - 23), m["black"], 3.4, 3)
    k += [clamp, geo.box("clampslit", (25, 0.3, 0.7), (x, y + 2.25, z - 0.3), m["void"], 0)]
    k += [geo.cylinder("boot", 5.6, y + 1, y + 5, "y", m["black"], (EXIT[0], EXIT[2]), 16, 0.8)]
    # perforated underside behind the stand
    d = geo.Vector((0, D - 275, REAR0 - 3.5))
    ln = d.length
    d.normalize()
    out = geo.Vector((0, d.z, -d.y))
    for s in (-1, 1):  # printed, one field on each side of the middle
        k.append(geo.decal("perf", 112, 37, geo.Vector((s * 68.25, 275, 3.5)) + d * (ln - 29) + out * 0.1, (1, 0, 0), d, m["decal"], arts["vp_perf"][0]))
    return k


def inlet_pins(m, x, z, y):
    """Three blades of an IEC C14 inlet, earth uppermost."""
    out = []
    for dx, dz in ((-7, -2), (7, -2), (0, 2)):
        out.append(geo.box("blade", (2.0, 13.0, 4.0), (x + dx, y - 8.6, z + dz - 2.0), m["steel"], 0.35, 1))
    return out


EXIT = (BW / 2 - 87.6, D + 1.8, REAR0 + 38)  # where the video cable leaves, on the level display


def exit_point(d=0.0):
    """The same on the tipped display, `d` mm out."""
    a = math.radians(-TILT)
    y, z = EXIT[1] + d - PIVOT, EXIT[2]
    return (EXIT[0], PIVOT + y * math.cos(a) - z * math.sin(a), LIFT + y * math.sin(a) + z * math.cos(a))


def stand(m):
    """Square foot with its swivel ring (fixed); the bowl and its front plate tip with the display."""

    def lp(i, z, r=5.0):
        return geo.xy(geo.rrect(BASE[0] - 2 * i, BASE[1] - 2 * i, max(r - i, 1), 4, 0, PIVOT), z)

    def ring(r, z):
        return [geo.Vector((r * math.cos(2 * math.pi * i / 32), PIVOT + r * math.sin(2 * math.pi * i / 32), z)) for i in range(32)]

    foot = geo.loft("foot", [lp(2, 0), lp(1.2, 0.6), lp(2.2, 15.4), lp(2.8, 16.6), lp(4.2, 17.2), lp(46, 21.5, 47)], m["pearl"])
    geo.shade(foot, math.radians(26))
    collar = geo.loft("swivel", [ring(49, 18), ring(48, 33.6), ring(47.4, 34.4), ring(44, 34.4)], m["pearl"], False, True)
    bowl = geo.loft("bowl", [ring(38, 33.2 - LIFT), ring(46.6, 34.6 - LIFT), ring(56, 37.4 - LIFT), ring(68, 42.5 - LIFT), ring(68, 0)], m["pearl"])
    for ob in (collar, bowl):
        geo.shade(ob, math.radians(40))
    chin = geo.box("chin", (176, 150, 12), (0, 118 + 24, -13), m["pearl"], 1.2, 2)
    return [foot, collar], [bowl, chin]


def monitor(m, arts):
    """(parts, screen) standing on z 0."""
    parts, screen = front(m, arts)
    more, body = housing(m, arts)
    fixed, tipped = stand(m)
    parts += more + rear(m, arts, body) + tipped
    for ob in (*parts, screen):
        pose(ob)
    return parts + fixed, screen


def far(mat):
    """Silhouette solids for the far version."""

    def o(w, z0, z1, r, y):
        return outline(w, z0, z1, r, y, 1)

    hood = geo.loft("f", [bowed(*GLASS, GLASS_R, GLASS_BOW, CZ, lip(3), 3, 1), bowed(*GLASS, GLASS_R, GLASS_BOW, CZ, lip(-0.7), 3, 1), bowed(257, 194, 8, (0, 0), 132, 3, 3, 1),
                          bowed(W, H, 6, (0, 0), H / 2, 0.5, 3, 1), bowed(W + 7, H + 7, 8, (0, 0), H / 2, STEP, 3, 1), bowed(BW, TOP - 24, 8, (0, 0), 12 + TOP / 2, NECK, 3, 1)],
                    mat, False, True)  # fmt: skip
    side = [(98, -3), (275, 3.5), (D, REAR0), (D, REAR1), (NECK - 6, TOP), (100, TOP - 8)]
    body = geo.prism("f", side, "x", -BW / 2, BW / 2, mat)
    foot = geo.loft("f", [geo.xy(geo.rrect(BASE[0] - 2 * i, BASE[1] - 2 * i, r, 1, 0, PIVOT), z) for i, r, z in ((1, 5, 0.5), (2, 4, 17), (46, 40, 21))], mat)
    ring = geo.cylinder("f", 48, 18, 36, "z", mat, (0, PIVOT), 8)
    return [pose(ob) for ob in (hood, body)] + [foot, ring]
