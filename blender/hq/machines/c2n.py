"""Commodore C2N (1530) cassette recorder: the wide cream version with the brushed plate that was sold beside the VIC-20.

Origin: middle of the footprint, desk level, front -Y, millimetres. 195 W x 150 D x 50 H (c64-wiki, page 1530). Everything
else is scaled from ebay-2026-12-22/commodore-64/840218937331 (01-10) and checked on muut-c2n-datasette-1.jpg: see
vic20.sources.md. `recorder(m, arts)` is a closed desk mate; `plug(m)` is its edge connector, pushing towards -Y with its
mouth at the origin. Artwork: c2n_art.pictures(), rects handed in by the machine that uses it.
Materials used: case, belly, alu, plate, decal, black, void, dark, socket, groove, lead, red.
"""

import math

import commodore as cbm
import geo

W, D, H = 195.0, 150.0, 50.0
SPLIT, TILT = 24.0, -46.6  # parting line, about half-way up; the groove behind the keys, in front of which the case slopes down
CABLE = (23.0, SPLIT)  # x, z of the lead: through a grommet on the parting line
SILL, UNDER = 28.5, 21.0  # upper edge of the bar under the keys; lower edge of the whole U-shaped frame
KEYS, PITCH, KW = -69.6, 19.06, 17.7  # left edge of RECORD
LEGS = ((-78.3, -70.6), (45.0, 52.0))


def slope(y, z):
    """The case in front of the groove falls 5.5 mm to the front edge."""
    t = max(0.0, (TILT - y) / (D / 2 + TILT))
    return z - max(0.0, z - SPLIT) / (H - SPLIT) * 5.5 * t


def sloped(ob):
    for v in ob.data.vertices:
        v.co.z = slope(v.co.y, v.co.z)
    return ob


def body(m):
    def lp(z, i, r):
        return geo.xy(geo.rrect(W - 2 * i, D - 2 * i, r, 6), z)

    up = [lp(SPLIT + 0.25, 0.3, 15), lp(26, 0, 15), lp(33, 0.8, 15)]
    for k in range(1, 7):  # broad soft shoulder, 13 mm in and 16 mm up
        t = math.pi / 2 * k / 6
        up.append(lp(33 + 17 * math.sin(t), 0.8 + 12.5 * (1 - math.cos(t)), 15 - 1.0 * k))
    top = geo.loft("body", up, m["case"])
    low = [lp(SPLIT - 0.25, 0.3, 15), lp(22, 0, 15)]
    for k in range(1, 7):  # as round below as above, down to the flat underside with its raised plate
        t = math.pi / 2 * k / 6
        low.append(lp(21 - 14.8 * math.sin(t), 13.8 * (1 - math.cos(t)), 15 - 1.4 * k))
    low += [lp(6.1, 16.0, 5), lp(3.1, 16.6, 5), lp(2.6, 17.1, 5)]
    base = geo.loft("base", low, m["case"])
    ring = [(-W / 2 - 3, SPLIT - 1), (-W / 2 + 1.3, SPLIT - 1), (-W / 2 + 2.0, 33), (-W / 2 + 5.6, 42.5), (-W / 2 + 13.5, H - 1.3)]
    ring = [*ring, *[(-x, z) for x, z in reversed(ring)], (W / 2 + 3, H + 4), (-W / 2 - 3, H + 4)]
    geo.cut(top, [geo.prism("t", ring, "y", TILT - 1.5, TILT, None)], m["groove"])
    geo.cut(top, [geo.box("t", (LEGS[1][0] - LEGS[0][1] + 3, 60, 60), ((LEGS[1][0] + LEGS[0][1]) / 2, TILT - 30, SILL), None, 0)], m["void"])
    # the groove goes on round the lower half to the raised plate
    side = [(-W / 2 - 3, SPLIT + 1), (-W / 2 + 1.3, SPLIT + 1), (-W / 2 + 1.5, 17.2), (-W / 2 + 5.2, 10.4), (-W / 2 + 10.5, 7.6), (-W / 2 + 14.5, 7.2), (-W / 2 + 14.5, 3), (-W / 2 - 3, 3)]
    geo.cut(base, [geo.prism("t", [(s * x, z) for x, z in side], "y", TILT - 1.5, TILT, None) for s in (-1, 1)], m["groove"])
    # sunk trays for the counter and the lamp, open towards the silver plate
    geo.cut(top, [geo.box("t", (29.4, 16.2, 4), (65.0, -1.5, H - 1.0), None, 0), geo.box("t", (29.4, 9.6, 4), (65.4, -20.0, H - 1.0), None, 0)], m["case"])
    sloped(top)
    # screw wells, two of them through the edge of the raised plate, and a small hole
    wells = [geo.cylinder("t", 3.6, 0, 11, "z", None, at, 14) for at in ((47.6, 58.0), (-72.6, 49.0), (45.8, -54.0), (-78.0, -50.0))]
    geo.cut(base, [*wells, geo.cylinder("t", 1.3, 0, 8, "z", None, (-36.6, -48.7), 10)], m["void"])
    _belly(base, m)
    for ob in (top, base):
        geo.shade(ob, math.radians(32))
    return [top, base]


def _belly(ob, m):
    """What looks down gets "belly", the case colour without baked shadow: the desk would turn it black for one who lifts it."""
    slots = [k.name for k in ob.data.materials]
    ob.data.materials.append(m["belly"])
    for f in ob.data.polygons:
        if f.normal.z < -0.6 and slots[f.material_index] == m["case"].name:
            f.material_index = len(slots)


def deck(m, arts):
    """Silver plate, door with the smoked window, printed strip, frame round the keys."""
    p = [geo.prism("plate", geo.rrect(130.2, 111.6, (0.3, 4, 4, 0.3), 4, -13.2, 9.4), "z", H - 0.4, H + 0.45, m["alu"], 0.2, 1)]
    cx, cy = -13.2, 26.7
    p.append(geo.prism("gap", geo.rrect(121.4, 74.0, 2.6, 4, cx, cy), "z", H, H + 0.55, m["void"]))
    p.append(geo.prism("door", geo.rrect(118.4, 71.0, 1.6, 4, cx, cy), "z", H, H + 1.3, m["alu"], 0.3, 1))
    x0, x1, y0, y1 = -68.0, 40.4, 0.2, 51.8
    pts = [(x0, y1 - 5.3), (x0, y0 + 5.0), (x0 + 17, y0 + 5.0), (x0 + 19.6, y0), (x1 - 19.6, y0), (x1 - 17, y0 + 5.0), (x1, y0 + 5.0), (x1, y1 - 5.3), (x1 - 15.2, y1 - 5.3), (x1 - 18.6, y1), (x0 + 18.6, y1), (x0 + 15.2, y1 - 5.3)]
    for d, z, name in ((0.35, H + 1.36, "void"), (0.0, H + 1.42, "plate")):
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        q = [(x + math.copysign(d, x - mx), y + math.copysign(d, y - my)) for x, y in pts]
        f = geo.loft("window", [geo.xy(q, z - 0.05), geo.xy(q, z)], m[name], False, True)
        if name == "plate":
            _planar(f, arts["c2nwindow"][0], x0, y0, x1, y1)
        p.append(f)
    p.append(geo.decal("strip", 126, 37, (-14.1, -30.9, H + 0.52), (1, 0, 0), (0, 1, 0), m["decal"], arts["c2nstrip"][0]))
    # frame: two legs and a sill, silver on top, standing a little proud of the sloping front
    side = [(TILT - 2.2, UNDER), (TILT - 2.2, H - 0.6), (-75.0, H - 5.9), (-76.6, H - 7.6), (-76.6, UNDER)]
    frame = geo.prism("frame", side, "x", LEGS[0][0], LEGS[1][1], m["case"])
    a, b = LEGS[0][1], LEGS[1][0]
    mouth = [[geo.Vector((x, y, z)) for x, z in ((a - d, 60), (a - d, SILL - d), (b + d, SILL - d), (b + d, 60))] for d, y in ((1.2, -78.0), (1.2, -76.6), (0, -75.4), (0, -40))]
    geo.cut(frame, [geo.loft("t", mouth, None)], m["case"])  # bevelled inner edge
    _belly(frame, m)
    geo.shade(frame, math.radians(30))
    p.append(frame)
    for a, b in LEGS:
        q = [(TILT - 2.2, H - 0.7), (TILT - 2.2, H + 0.25), (-75.2, H - 5.1), (-75.2, H - 6.0)]
        p.append(geo.prism("legplate", q, "x", a + 0.1, b - 0.1, m["alu"]))
    return p


def _planar(ob, rect, x0, y0, x1, y1):
    import pipeline as pl

    u0, v0, u1, v1 = rect
    lay = pl.layer(ob.data, "art")
    for lp in ob.data.loops:
        c = ob.data.vertices[lp.vertex_index].co
        lay.data[lp.index].uv = (u0 + (u1 - u0) * (c.x - x0) / (x1 - x0), v0 + (v1 - v0) * (c.y - y0) / (y1 - y0))


def keys(m):
    """Six piano keys: a lip at the back, a flat sloping face with a finely ribbed pad set in from all sides, a front edge over
    a dark gap."""

    def face(y):
        return H - 0.2 + (y - TILT + 3.8) * 0.19

    prof = [(TILT - 0.4, 30), (TILT - 0.4, H + 0.3), (TILT - 3.2, H + 0.5), (TILT - 3.8, H - 0.2), (-74.8, face(-74.8)), (-76.0, 44.2), (-76.2, 38.5), (-73.5, 37.0), (-70, 30)]
    pad = [(-73.6, face(-73.6) - 0.3)]
    for i in range(6):
        y = -73.6 + i * 1.12
        pad += [(y, face(y) + 0.35), (y + 0.72, face(y) + 0.45), (y + 0.76, face(y) + 0.08)]
    pad[-1] = (-67.2, face(-67.2) - 0.3)
    p = []
    for i in range(6):
        x = KEYS + i * PITCH
        p.append(geo.prism("ckey", prof, "x", x, x + KW, m["black"]))
        geo.shade(p[-1], math.radians(20))
        p.append(geo.prism("ckeypad", pad[::-1], "x", x + 1.3, x + KW - 1.3, m["black"]))
        geo.shade(p[-1], math.radians(20))
    p.append(geo.box("under", (LEGS[1][0] - LEGS[0][1], 25, 10), (-12.8, -59.5, SILL), m["void"], 0))
    for x in (LEGS[0][1] + 0.15, LEGS[1][0] - 0.15):  # the bay is dark down to its corners
        p.append(geo.prism("bayside", [(-48.4, SILL), (-48.4, 47.0), (-74.6, 42.2), (-74.6, SILL)], "x", x - 0.15, x + 0.15, m["void"]))
    return p


def grommet(m):
    """Round black grommet on the parting line, dished towards the lead in its middle."""
    x, z = CABLE
    turn = ((7.3, 71.0), (7.3, 76.0), (6.7, 76.6), (5.2, 76.6), (3.6, 75.6), (2.7, 75.2))
    rings = [geo.xz([(x + q * math.cos(math.tau * i / 24), z + q * math.sin(math.tau * i / 24)) for i in range(24)], y) for q, y in turn]
    return [geo.loft("grommet", rings, m["black"], False, True)]


def meter(m, arts):
    """Tape counter with its reset button, and the SAVE lamp."""
    z, left, up = H - 1.0, (1, 0, 0), (0, 1, 0)
    p = [cbm.plate(m, arts, "c2ndigits", 14.6, 5.4, (59.6, 0.0, z + 0.08), left, up)]
    frame = [geo.xy(geo.rrect(w, h, 0.4, 2, 59.6, 0.0), q) for w, h, q in ((16.4, 7.2, z), (16.0, 6.8, z + 0.6), (14.8, 5.6, z + 0.6), (14.4, 5.2, z + 0.1))]
    p.append(geo.loft("counter", frame, m["case"], False, False))
    p.append(geo.box("resetwell", (8.6, 8.4, 0.12), (73.4, -0.2, z), m["void"], 0))
    p.append(geo.box("reset", (6.6, 6.8, 5.2), (73.4, -0.2, z), m["black"], 0.6, 2))
    p.append(geo.decal("c", 20.4, 3.4, (64.6, -6.7, z + 0.1), left, up, m["decal"], arts["c2nCOUNTER"][0]))
    p.append(geo.decal("s", 10.8, 3.4, (71.0, -20.0, z + 0.1), left, up, m["decal"], arts["c2nSAVE"][0]))
    at = (58.0, -20.0)
    rim = [geo.xy([(at[0] + q * math.cos(math.tau * i / 18), at[1] + q * math.sin(math.tau * i / 18)) for i in range(18)], h) for q, h in ((3.6, z), (3.3, z + 0.5), (2.2, z + 0.5), (2.0, z))]
    p.append(geo.loft("lamprim", rim, m["case"], False, False))
    p.append(geo.cylinder("lamp", 1.75, z - 1, z + 1.3, "z", m["red"], at, 14, 0.7))
    return p


def under(m, arts):
    """Four domed feet, the plates and stickers; mirrored from the view from below."""
    p = []
    for x, y in ((69.4, 54.0), (-64.4, 54.0), (69.4, -56.0), (-68.4, -53.0)):
        rings = [geo.xy([(x + q * math.cos(math.tau * i / 12), y + q * math.sin(math.tau * i / 12)) for i in range(12)], z) for q, z in ((3.4, 3), (3.3, 1.7), (2.6, 0.6), (1.3, 0))]
        p.append(geo.loft("cfoot", rings, m["case"], False))
    for name, w, h, x, y in (("c2nrating", 54, 34, -0.5, 9.0), ("c2nfcc", 54, 20, 0.6, 37.0), ("c2nclass", 55, 21.6, -1.6, -19.0), ("c2norigin", 16.2, 6.2, -21.0, -32.2)):
        p.append(cbm.plate(m, arts, name, w, h, (x, y, 2.5), (-1, 0, 0), (0, 1, 0)))
    return p


def recorder(m, arts):
    return [*body(m), *deck(m, arts), *keys(m), *meter(m, arts), *grommet(m), *under(m, arts)]


NECK = 52.0  # where the lead leaves the plug


def plug(m):
    """Six-way edge connector of the lead, after 840218937331/10: flat black body with round shoulders, ribbed grip and
    a screw. Its mouth is at y = 0 and it reaches to +y. Thickness and the mouth itself: photo request 152."""
    s, t = 13.6, 5.2
    half = [(s, 0), (s, 22), (s - 0.8, 27), (s - 3.4, 31.5), (7.0, 34.0), (6.4, 36), (6.0, 50), (5.0, NECK)]
    out = [*half, *[(-x, y) for x, y in reversed(half)]]
    p = [geo.prism("cplug", out, "z", -t, t, m["black"], 0.9, 2)]
    p.append(geo.box("seam", (2 * s + 0.1, 24, 0.3), (0, 12, -0.15), m["void"], 0))
    for f in (-1, 1):
        for i in range(9):
            p.append(geo.box("grip", (18, 0.7, 0.4), (0, 6 + i * 1.75, f * t - 0.2), m["dark"], 0))
        for i in range(5):
            p.append(geo.box("neckrib", (11.0, 1.3, 0.8), (0, 38 + i * 2.6, f * t - 0.3), m["black"], 0.25, 1))
    p.append(geo.cylinder("screwwell", 2.5, t - 0.3, t + 0.04, "z", m["void"], (0, 27.0), 14))
    p.append(geo.cylinder("screw", 1.8, t - 0.3, t + 0.07, "z", m["dark"], (0, 27.0), 12))
    return p


def far(m):
    side = [(75, 24), (74, 36), (63, 50), (TILT, 50), (-66, 46), (-74.5, 34), (-75, 22), (-70, 11), (-58, 3), (58, 3), (70, 11)]
    return [geo.prism("f", side, "x", -W / 2 + 4, W / 2 - 4, m["case"])]
