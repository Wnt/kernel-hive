"""What works on the Sun Blade 1000 set: its lamps, the logo that is lit from behind, the DVD drawer and its button
(docs/lab/HQ-LIVE-PARTS.md). Sources: blade1000.sources.md, "Lamps and parts that open". Frame: the front of the enclosure, as
in blade1000_bezel.py.

The middle bay has a blank cover, so there is no diskette drive. A card is pushed into the slot of the reader: no part moves.
"""

import math

import geo
import pipeline as pl
import sun_mark

from machines import ultra80_case as uc
from machines import ultra80_live as desk
from machines.ultra20_live import tray
from machines.ultra80_live import button_lamp, gather, key_lamps, monitor_lamps, tag

ABOUT = {
    "lamp_power": {"on": desk.GREEN},
    "lamp_logo_power": {"on": "#e8f0ff"},
    "lamp_cd": {"on": desk.GREEN},
    "lamp_card": {"on": desk.GREEN},
    **desk.DESK,
    "tray_cd": {"name": "DVD tray", "open": {"move": (0, -122, 0), "time": 1.6}},
    "button_cd": {"press": (0, 0.8, 0), "works": "tray_cd"},
}


def controls(groups):
    return gather(groups, ABOUT, {})


def drawer(m, slab, rect, y, slot=0.9):
    """The DVD drawer of the drive whose front `slab` has its face at y; `rect` (x0, x1, z0, z1) is the drawer's own front.
    Returns ([what moves], [what stays])."""
    x0, x1, z0, z1 = rect
    geo.cut(slab, [uc.box("c", x0 - slot, x1 + slot, y - 3, y + 8, z0 - slot, z1 + slot, None, 0)], m["dark"])
    door = uc.box("door", x0, x1, y, y + 3.4, z0, z1, m["bezel"], 0.4, 1)
    # behind the front a dark plate that all but fills the opening: through the gap round a shut drawer nothing pale shows
    plate = uc.box(
        "doorback",
        x0 - slot + 0.15,
        x1 + slot - 0.15,
        y + 3.4,
        y + 4.4,
        z0 - slot + 0.15,
        z1 + slot - 0.15,
        m["dark"],
        0,
    )
    mats = {"tray": m["bezel"], "well": m["dark"], "wheel": m["dark"]}
    moving, still = tray(mats, (x0 + x1) / 2, y + 4.4, z0 - slot, y + 4.2, "fill_tray")
    return tag("tray_cd", door, plate, *moving), still


def make_room(core, wells):
    """Cuts the place of the drawer's box out of the black stand-in for the insides."""
    v = [c.co for ob in wells for c in ob.data.vertices]
    lo, hi = ([f(c[i] for c in v) for i in range(3)] for f in (min, max))
    geo.cut(core, [uc.box("c", lo[0] - 1, hi[0] + 1, lo[1] - 60, hi[1] + 1, lo[2] - 1, hi[2] + 1, None, 0)])


def eject(m, slab, rect, y):
    """The button: a bar with a round back, let into the drive's front."""
    x0, x1, z0, z1 = rect
    geo.cut(slab, [uc.box("c", x0 - 0.5, x1 + 0.5, y - 3, y + 8, z0 - 0.5, z1 + 0.5, None, 0)], m["dark"])
    zm, h = (z0 + z1) / 2, (z1 - z0) / 2
    arc = [(y - 1.2 * math.cos(a), zm + h * math.sin(a)) for a in (math.pi * i / 10 - math.pi / 2 for i in range(11))]
    pan = geo.face("ejectseal", geo.xz([(x0 - 1.5, z0 - 1.5), (x1 + 1.5, z0 - 1.5), (x1 + 1.5, z1 + 1.5), (x0 - 1.5, z1 + 1.5)], y + 4.2), (0, -1, 0), m["dark"])
    return pan, tag("button_cd", geo.prism("ceject", [(y + 3, z0), *arc, (y + 3, z1)], "x", x0, x1, m["bezel"]))


def inside(polys, x, y):
    """Even-odd, as the mark is filled."""
    odd = False
    for p in polys:
        for (a, b), (c, d) in zip(p, [*p[1:], p[0]], strict=True):
            if (b > y) != (d > y) and x < a + (y - b) * (c - a) / (d - b):
                odd = not odd
    return odd


def logo(m, arts, sk, w, x, z):
    """Sun's mark as a pane in the bowed bezel, w mm wide with its middle at (x, z): the letters themselves are the lens."""
    from mathutils.geometry import delaunay_2d_cdt  # Blender only, and the prints are drawn outside it

    k = w / sun_mark.SIZE[0]
    polys = []
    for d, n in ((sun_mark.DIAMOND, 4), (sun_mark.WORD, 4), (sun_mark.SMALL, 3)):
        for p in sun_mark.outlines(d, n):
            p = [q for i, q in enumerate(p) if math.dist(q, p[i - 1]) > 0.02]
            polys.append([((a - sun_mark.SIZE[0] / 2) * k, (sun_mark.SIZE[1] / 2 - b) * k) for a, b in p])
    points, edges = [], []
    for p in polys:
        i = len(points)
        points += [geo.Vector(q) for q in p]
        edges += [(i + j, i + (j + 1) % len(p)) for j in range(len(p))]
    points, _, faces, *_ = delaunay_2d_cdt(points, edges, [], 0, 1e-5)
    bm = geo.bmesh.new()
    vs = [bm.verts.new((x + a, sk.y(x + a, z + b) - 0.3, z + b)) for a, b in points]
    for f in faces:
        a, b = (sum(points[i][c] for i in f) / len(f) for c in (0, 1))
        if inside(polys, a, b):
            face = bm.faces.new([vs[i] for i in f])
            face.normal_update()
            if face.normal.y > 0:
                face.normal_flip()
    geo.bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    ob = geo._link("logo", bm, m["decal"])  # a print, so that it throws no shade on the bezel
    u0, v0, u1, v1 = arts["logo"][0]
    for lp in pl.layer(ob.data, "art").data:
        lp.uv = ((u0 + u1) / 2, (v0 + v1) / 2)
    return tag("lamp_logo_power", ob)


def flat_logo(m, arts, sk, w, x, z, at):
    """For the bake of the far version, called when the near one is saved: the printed mark takes the place of the cut-out one,
    since the bake smooths a print and not the edge of a shape. `at`: place of the front on the desk."""
    from machines import ultra80_bezel as bz

    pane = geo.bpy.data.objects["lamp_logo_power"]
    flat = bz.on_skin(sk, m, arts, "sun", w, x, z)
    flat.data.transform(geo.Matrix.Translation(geo.Vector(at) - pane.location))
    ink = pane.data.materials[0]
    pane.data = flat.data
    pane.data.materials.clear()
    pane.data.materials.append(ink)
    geo.bpy.data.objects.remove(flat)


__all__ = ["button_lamp", "controls", "drawer", "eject", "flat_logo", "key_lamps", "logo", "make_room", "monitor_lamps", "tag"]
