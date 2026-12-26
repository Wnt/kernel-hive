"""The one lamp of the Dialogue 80, in its CAPS LOCK key (docs/lab/HQ-LIVE-PARTS.md). Sources: dialogue80.sources.md, "Lamps"."""

import geo

from machines.ibm_live import gather, tag

KEY = "CAPS//LOCK"
WINDOW = (4.9, 2.5)
LAMPS = {"lamp_caps": {"on": "#ff1414"}}


def controls(keys):
    return gather({"keyboard": keys}, LAMPS, {})


def window(caps, x, y, rect, mat):
    """The red window as a leaf of its own on the hollow top of the key at x, y, in the colour printed there. Its corners
    stand 0.05 over the top."""
    from mathutils.bvhtree import BVHTree  # the art step runs without Blender

    me = caps.data
    tree = BVHTree.FromPolygons([v.co for v in me.vertices], [p.vertices for p in me.polygons])
    w, h = WINDOW
    pts = []
    for sx, sy in ((-1, -1), (0, -1), (1, -1), (1, 1), (0, 1), (-1, 1)):
        px, py = x + sx * w / 2, y + sy * h / 2
        hit = tree.ray_cast(geo.Vector((px, py, 60)), geo.Vector((0, 0, -1)))[0]
        pts.append(geo.Vector((px, py, hit.z + 0.05)))
    ob = geo.loft("caplamp", [[p - geo.Vector((0, 0, 0.04)) for p in pts], pts], mat, cap0=False)
    lay = ob.data.uv_layers.get("art") or ob.data.uv_layers.new(name="art")
    u0, v0, u1, v1 = rect
    for d in lay.data:
        d.uv = ((u0 + u1) / 2, (v0 + v1) / 2)
    return tag("lamp_caps", ob)
