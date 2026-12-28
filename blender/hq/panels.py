"""Cases that can open. Every real moulding or sheet-metal part of a case is its own object
until the group is joined, with a wall and with its holes cut through; black backing plates
and solid stand-ins for what is inside are objects named fill_<what>. A kit describes that with:

  "panels": {"panel_lid": {"of": "system",             # the group it belongs to
                     "parts": [...],             # its objects, NOT also listed in that group
                     "pivot": (x, y, z),         # a point on the hinge line; any for a slide
                     "axis": (1, 0, 0), "deg": -70,   # hinge turn; leave out for a slide
                     "move": (0, 0, 180),        # travel after the turn, mm
                     "order": 1}}                # what has to come off first
  "bays": {"system": ((x0, y0, z0), (x1, y1, z1))}    # the empty room for the insides

All in desk millimetres (front -Y, up +Z), with the machine already placed. near.glb and
far.glb keep one joined mesh a group; `build.py -- <machine> <dir> --case` writes the panels
as nodes and leaves the fill_* parts out. There a node's origin is the pivot and its extras
hold group, order, axis, deg and move in glTF axes and metres (x right, y up, z front).

Keys that a visitor presses can be nodes of their own in near.glb: kit["controls"], see `loosen`. Their objects stay in
their group or panel as well, so that nothing else changes:
  "controls": {"key_a": {"of": "phone", "parts": [...], "at": (x, y, z), "under": "keys", "press": (0, 0, -0.5)}}
Lamps and parts that open are controls too: docs/lab/HQ-LIVE-PARTS.md.
"""

import json

try:
    import bpy
    from mathutils import Matrix, Vector
    from mathutils.bvhtree import BVHTree
except ImportError:
    bpy = Matrix = Vector = BVHTree = None

FILL = -1


def gl(v, k=1.0):
    return [round(v[0] * k, 5), round(v[2] * k, 5), round(-v[1] * k, 5)]


def tag(parts, doors, group):
    """Mark every face with its panel's number (fill_ parts with FILL); all parts of `group`."""
    sets = [(0, parts)] + [(i, d["parts"]) for i, d in enumerate(doors.values(), 1) if d["of"] == group]
    out = []
    if any(not n.startswith("panel_") for n in doors):
        raise ValueError("name every panel panel_<what>")
    for i, obs in sets:
        for ob in obs:
            at = ob.data.attributes.new("panel", "INT", "FACE")
            at.data.foreach_set("value", [FILL if ob.name.startswith("fill_") else i] * len(ob.data.polygons))
            out.append(ob)
    return out


def tag_controls(controls, group):
    """Mark the faces of what a visitor can press; call before the group is joined."""
    for i, d in enumerate(controls.values(), 1):
        if d["of"] == group:
            for ob in d["parts"]:
                ob.data.attributes.new("control", "INT", "FACE").data.foreach_set("value", [i] * len(ob.data.polygons))


def apart(groups, controls, by=1000.0):
    """Lift everything that opens clear of the machine while the shade is baked, so that what a shut door hides does not
    come out black, nor the inside of the door. Call the function it returns to put it all back.

    A step is at least the height of the machine: a door that hung before the top of a tall cabinet would blacken it."""
    lifted = []
    if any("open" in d for d in controls.values()):
        by = max(by, *(v.co.z for o in groups for v in o.data.vertices))
    for i, d in enumerate(controls.values(), 1):
        ob = next(o for o in groups if o.name == d["of"])
        if "open" in d:
            faces = ob.data.attributes["control"].data
            lifted.append(
                (
                    ob.data,
                    sorted({v for p in ob.data.polygons if faces[p.index].value == i for v in p.vertices}),
                    i * by,
                )
            )

    def lift(sign):
        for me, corners, z in lifted:
            for v in corners:
                me.vertices[v].co.z += sign * z

    lift(1)
    return lambda: lift(-1)


def blend(img, shut):
    """The shade with everything open, `img`, only where the shut machine is all but black (behind doors, inside of lids);
    the outside keeps the shade it has when `shut`, so that a door is no lighter than the case round it."""
    import numpy as np

    a, b = (np.empty(len(i.pixels), np.float32) for i in (img, shut))
    img.pixels.foreach_get(a)
    shut.pixels.foreach_get(b)
    part = np.clip((b / np.maximum(a, 0.02) - 0.25) / 0.25, 0, 1)
    img.pixels.foreach_set(a + (b - a) * part)
    img.update()
    img.save()
    bpy.data.images.remove(shut)


def loosen(groups, controls):
    """Cut the controls loose from the joined and shaded groups: they keep their share of the shade map.

    Each becomes a node whose origin is `at`, under an empty node named `under` if it has one. Its extra "hq" tells in glTF
    axes: press [x, y, z] mm to add to the node's position, and tilt {way: [x, y, z, degrees]} to turn it by."""
    out, homes = [], {}
    for i, (name, d) in enumerate(controls.items(), 1):
        ob = next(o for o in groups if o.name == d["of"])
        p = ob.copy()
        p.data = ob.data.copy()
        p.name = p.data.name = name
        bpy.context.collection.objects.link(p)
        _only(p, i, "control")
        _drop_slots(p)
        at = Vector(d["at"])
        p.data.transform(Matrix.Translation(-at))
        p.location = at
        about = {k: gl(d[k]) for k in ("press",) if k in d}
        if "tilt" in d:
            about["tilt"] = {way: [*gl(axis), deg] for way, (axis, deg) in d["tilt"].items()}
        about |= {k: d[k] for k in ("on", "red", "amber", "name", "works", "behind", "rides", "runs") if k in d}
        if opens := d.get("open"):
            about["open"] = {k: gl(opens[k]) for k in ("move", "axis") if k in opens} | {
                k: opens[k] for k in ("deg", "time") if k in opens
            }
        about |= {k: gl(d[k]) for k in ("spins", "slides") if k in d}
        if about.keys() & {"on", "open", "works", "spins", "slides", "runs"} or name.startswith("button_"):
            about["of"] = d["of"]  # what a unit that opens replaces goes away with it
        if about:
            p["hq"] = json.dumps(about)
        if home := d.get("under"):
            if home not in homes:
                homes[home] = bpy.data.objects.new(home, None)
                bpy.context.collection.objects.link(homes[home])
            p.parent = homes[home]
        out.append(p)
    for ob in {d["of"] for d in controls.values()}:
        ob = next(o for o in groups if o.name == ob)
        _only(ob, 0, "control")
        _drop_slots(ob)
    return [*homes.values(), *out]


def _only(ob, want, layer="panel"):
    import bmesh

    bm = bmesh.new()
    bm.from_mesh(ob.data)
    lay = bm.faces.layers.int[layer]
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f[lay] != want], context="FACES")
    bm.to_mesh(ob.data)
    bm.free()


def separate(groups, doors):
    """Cut the panels loose from the joined groups and drop the fill_ parts. Returns all objects to export."""
    out = []
    for ob in groups:
        mine = [(i, n, d) for i, (n, d) in enumerate(doors.items(), 1) if d["of"] == ob.name]
        for i, name, d in mine:
            p = ob.copy()
            p.data = ob.data.copy()
            p.name = p.data.name = name
            bpy.context.collection.objects.link(p)
            _only(p, i)
            _drop_slots(p)
            at = Vector(d["pivot"])
            p.data.transform(Matrix.Translation(-at))
            p.location = at
            p["group"], p["order"] = ob.name, d.get("order", 1)
            p["move"] = gl(d.get("move", (0, 0, 0)), 0.001)
            p["axis"], p["deg"] = gl(d.get("axis", (1, 0, 0))), float(d.get("deg", 0))
            out.append(p)
        _only(ob, 0)
        _drop_slots(ob)
        if ob.data.polygons:
            out.append(ob)
    return out


def _drop_slots(ob):
    """An unused material slot would stop a later bake and pad the file."""
    used = {p.material_index for p in ob.data.polygons}
    for i in reversed(range(len(ob.data.materials))):
        if i not in used:
            ob.data.materials.pop(index=i)


def bays(kit):
    out = {}
    for name, (a, b) in kit.get("bays", {}).items():
        lo, hi = gl(a, 0.001), gl(b, 0.001)
        out["bay_" + name] = [min(p) for p in zip(lo, hi)] + [max(p) for p in zip(lo, hi)]
    return out


def check_bays(kit):
    """Report whatever pokes into the room that must stay empty."""
    obs = [o for g in kit["groups"].values() for o in g] + [
        o for d in kit.get("panels", {}).values() for o in d["parts"]
    ]
    obs = [o for o in obs if not o.name.startswith("fill_")]
    for name, (a, b) in kit.get("bays", {}).items():
        c = [Vector((x, y, z)) for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])]
        quads = [(0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)]
        room = BVHTree.FromPolygons(c, quads)
        bad = set()
        for o in obs:
            vs = [v.co for v in o.data.vertices]
            tree = BVHTree.FromPolygons(vs, [p.vertices[:] for p in o.data.polygons])
            if tree.overlap(room) or any(all(a[i] < v[i] < b[i] for i in range(3)) for v in vs):
                bad.add(o.name)
        size = " x ".join(f"{b[i] - a[i]:.0f}" for i in range(3))
        print(f"[hq] bay {name} {size} mm:", f"BLOCKED by {sorted(bad)}" if bad else "empty", flush=True)
