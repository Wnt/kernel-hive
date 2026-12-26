"""The cassette side of the C2N recorder (c2n.py): the lid with its smoked pane and the well under it. Same origin as there.

SCALED     ebay-2026-12-22/commodore-64/840218937331/03 to /06 (lid open) and /08 (straight from above, through the pane):
           hinge along the rear edge, two clear holders under the lid, two spindles, grey plate between them, three openings
           at the rear and the sides, a steel capstan and black parts at the front edge.
ESTIMATED  depth of the well (a cassette and its holder fit), opening angle, shapes of the head and the roller, which stand
           under the front edge.
"""

import math

import geo
import pipeline as pl
from commodore_live import named

H = 50.0  # top of the recorder
LID = (-13.2, 26.7)  # middle of the lid
MOUTH = (114.6, 68.0)  # opening in the silver plate
WELL = (105.0, 56.8)  # the deeper part, below a ledge
WY = 24.6  # its middle
FLOOR = 25.3
REAR = LID[1] + 35.5  # rear edge of the lid: its hinge
SPINDLES = ((-34.4, 26.4), (8.1, 26.4))  # 42.5 mm, as in every cassette
PANE = (-68.0, 40.4, 0.2, 51.8)
OPEN = 34.0


def well(top, m):
    """Cut the stepped well out of the upper half of the case."""
    cx, cy = LID
    steps = [geo.xy(geo.rrect(*s, 1.6, 3, cx, y), z) for s, y, z in ((MOUTH, cy, H + 5), (MOUTH, cy, 45.4), (WELL, WY, 45.3), (WELL, WY, FLOOR))]
    geo.cut(top, [geo.loft("t", steps, None)], m["case"])
    y = WY + WELL[1] / 2
    dark = [geo.box("t", (7.4, 6, 12.5), (-12.8, y, 31.5), None, 0), geo.box("t", (5.0, 6, 8.5), (-49.0, y, 31.5), None, 0)]
    dark += [geo.box("t", (6.0, 26, 1.8), (x, 25.5, FLOOR - 0.9), None, 0) for x in (-59.5, 33.1)]
    dark += [geo.box("t", (68.0, 14, 18.0), (cx + 1, WY - WELL[1] / 2 - 5, FLOOR + 0.4), None, 0)]  # the heads stand under the deck
    geo.cut(top, dark, m["void"])


def works(m):
    """What stands in the well."""
    p, z = [], FLOOR
    for x, y in SPINDLES:
        ring = [(6.0, 0.05), (6.0, 0.3), (4.9, 0.3), (4.9, 0.06)]
        p.append(geo.loft("spindlering", [circle(x, y, r, z + d, 18) for r, d in ring], m["dark"], False, True))
        p.append(geo.loft("spindle", [circle(x, y, r, z + d, 12) for r, d in ((3.5, 0), (3.5, 7.5), (3.1, 8.0), (2.9, 11.5), (1.0, 14.5))], m["black"], False, True))
        for i in range(3):
            a = math.tau * i / 3 + 0.4
            fin = geo.box("spindlefin", (1.0, 1.6, 7.0), (0, 3.3, z + 3.5), m["black"], 0)
            p.append(geo.move(fin, (x, y, 0), (0, 0, math.degrees(a))))
    p.append(geo.box("cassplate", (24.0, 17.6, 0.25), (-12.9, 27.4, z), m["steelgrey"] if "steelgrey" in m else m["socket"], 0))
    p.append(geo.box("clip", (5.0, 4.6, 13.0), (-12.8, WY + WELL[1] / 2 - 1.6, 27.5), m["black"], 0.6, 1))
    # along the front edge, where the open side of the cassette comes: erase head, head, roller and capstan
    y = WY - WELL[1] / 2 - 6.5
    p.append(geo.box("headbar", (54.0, 5.0, 3.0), (-11.2, y + 3.4, z + 0.3), m["dark"], 0.3, 1))
    p.append(geo.box("erasehead", (8.0, 6.5, 9.0), (-31.0, y + 4.2, z), m["black"], 0.8, 1))
    p.append(geo.box("head", (12.6, 7.0, 10.5), (-12.9, y + 4.4, z), m["alu"], 1.6, 2))
    p.append(geo.box("headface", (4.6, 1.2, 6.2), (-12.9, y + 7.6, z + 2.4), m["dark"], 0.3, 1))
    p.append(geo.cylinder("roller", 5.0, z + 1.2, z + 9.0, "z", m["black"], (9.0, y + 5.0), 18, 0.5))
    p.append(geo.cylinder("rollerpin", 1.2, z, z + 10.6, "z", m["alu"], (9.0, y + 5.0), 8))
    p.append(geo.cylinder("capstan", 1.1, z - 1.5, z + 14.0, "z", m["alu"], (9.6, y + 12.0), 10, 0.3))
    p.append(geo.cylinder("capstanring", 3.4, z, z + 0.7, "z", m["black"], (9.6, y + 12.0), 14))
    for sx in (-1, 1):  # screws on the ledge
        p.append(geo.cylinder("ledgescrew", 1.1, 45.3, 45.6, "z", m["alu"], (LID[0] + sx * 55.0, LID[1] - 6), 8))
    return p


def circle(x, y, r, z, n):
    return geo.xy([(x + r * math.cos(math.tau * i / n), y + r * math.sin(math.tau * i / n)) for i in range(n)], z)


def outline(d):
    """The stepped outline of the pane, grown by d."""
    x0, x1, y0, y1 = PANE
    pts = [(x0, y1 - 5.3), (x0, y0 + 5.0), (x0 + 17, y0 + 5.0), (x0 + 19.6, y0), (x1 - 19.6, y0), (x1 - 17, y0 + 5.0), (x1, y0 + 5.0), (x1, y1 - 5.3), (x1 - 15.2, y1 - 5.3), (x1 - 18.6, y1), (x0 + 18.6, y1), (x0 + 15.2, y1 - 5.3)]
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    return [(x + math.copysign(d, x - mx), y + math.copysign(d, y - my)) for x, y in pts]


def lid(m, arts):
    """Silver lid on a black frame, the smoked pane in its hole and the two holders that take the cassette."""
    cx, cy = LID
    face = geo.prism("lid", geo.rrect(118.4, 71.0, 1.6, 4, cx, cy), "z", H + 0.6, H + 1.5, m["alu"], 0.3, 1)
    frame = geo.prism("lidframe", geo.rrect(MOUTH[0] - 1.6, MOUTH[1] - 1.6, 1.4, 3, cx, cy), "z", H - 2.4, H + 0.62, m["black"], 0.3, 1)
    for ob, d in ((face, 0.35), (frame, 0.0)):
        geo.cut(ob, [geo.prism("t", outline(d), "z", H - 6, H + 6, None)], m["void"] if ob is face else m["black"])
    p = [face, frame]
    for up in (True, False):
        z = H + (1.2 if up else 1.0)
        f = geo.loft("pane", [geo.xy(outline(0.3), z - 0.02), geo.xy(outline(0.3), z)], m["decal"], False, True)
        only_top(f)
        if not up:
            f.data.flip_normals()
        planar(f, arts["c2nwindow"][0], *PANE)
        p.append(f)
    for sx in (-1, 1):  # clear plastic in the real one, dark against the well
        x = cx + sx * 49.5
        p.append(geo.box("holder", (1.6, 40, 12.6), (x, cy - 6.5, H - 14.9), m["dark"], 0.3, 1))
        p.append(geo.box("holderlip", (6.4, 40, 1.4), (x - sx * 2.6, cy - 6.5, H - 14.9), m["dark"], 0.3, 1))
    return p


def only_top(ob):
    """Drop the thin rim of a one-sided sheet."""
    import bmesh

    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if abs(f.normal.z) < 0.5], context="FACES")
    bm.to_mesh(ob.data)
    bm.free()


def planar(ob, rect, x0, x1, y0, y1):
    u0, v0, u1, v1 = rect
    lay = pl.layer(ob.data, "art")
    for lp in ob.data.loops:
        c = ob.data.vertices[lp.vertex_index].co
        lay.data[lp.index].uv = (u0 + (u1 - u0) * (c.x - x0) / (x1 - x0), v0 + (v1 - v0) * (c.y - y0) / (y1 - y0))


def controls(parts, at):
    """The lid of a placed recorder whose group is called "recorder"."""
    return {
        "lid_tape": {"of": "recorder", "parts": named(parts, "lid", "lidframe", "pane", "holder", "holderlip"), "at": (at[0] + LID[0], at[1] + REAR, at[2] + H + 0.7), "name": "Cassette lid",
                     "open": {"axis": (-1, 0, 0), "deg": OPEN, "time": 0.4}},
    }  # fmt: skip
