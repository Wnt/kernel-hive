"""Commodore CBM 720 (1983), the high-profile CBM-II with 256 KB: base with a tilting 12 inch green display, keyboard docked in front,
and a CBM 8050 dual disk drive beside it on the IEEE-488 bus.

Sources and the state of every dimension: sources.md. The machine is 465 x 595 x 443 mm (ESTIMATE, solved from seven photographs with
the 19.05 mm key pitch and the 40 mm of the mains inlet as scale). The drive (shared/cbm8050.py) stands DRIVE mm to the right as its own group.
The inside is in open.py.
"""

import commodore
import geo
import pipeline as pl
from machines import paint, place
from machines.cbm610 import model as cbm610
from machines.cbm710 import art as cbm710_art
from machines.shared import cbm8050
from machines.cbm610 import keys
from machines.cbm710 import case
from machines.cbm710 import monitor as mon
from machines.cbm710 import rear

AT_PC = (0.0, -118.0, case.FEET)
DRIVE = 468.0
DARKER = ("void", "pcb", "shield", "gold", "dark", "inner", "edge")  # what lies behind openings must not shine


def art(a):
    return cbm710_art.artwork(a)


def materials(a):
    m = cbm610.materials(a)
    g = {"grain": a}
    m["mask"] = pl.material("mask", "#1e1a18", 0.52, normal=0.35, **g)
    m["paint"] = pl.material("paint", "#d9d5c6", 0.52, normal=0.3, **g)
    m["pan"] = pl.material("pan", "#2b2d36", 0.5, normal=0.16, **g)
    m["bezel"] = pl.material("bezel", "#1d1f25", 0.5, normal=0.5, **g)
    for n in cbm710_art.DRIVE + ("copper", "tin", "zinc"):
        m[n] = pl.material(n, cbm710_art.SWATCH[n], 0.5)
    return m


def open_vents(ob):
    """The drive's 656 vents as openings over one dark sheet for each side, in place of 656 pits with walls and a floor."""
    import bmesh
    from mathutils import Vector

    slot = ob.data.materials.find("void")
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    pits = [f for f in bm.faces if f.material_index == slot]
    floors = {}
    for f in pits:
        if all(g.material_index == slot for v in f.verts for g in v.link_faces):
            n = f.normal
            key = next((k for k in floors if k.dot(n) > 0.99), None) or n.copy().freeze()
            floors.setdefault(key, []).extend(v.co.copy() for v in f.verts)
    bmesh.ops.delete(bm, geom=pits, context="FACES")
    for n, pts in floors.items():
        side = Vector((1, 0, 0)) if abs(n.x) < 0.7 else Vector((0, 1, 0))
        u = (side - n * side.dot(n)).normalized()
        v = n.cross(u)
        a, b, c = ([p.dot(q) for p in pts] for q in (u, v, n))
        quad = [
            u * x + v * y + n * min(c)
            for x, y in (
                (min(a) - 1, min(b) - 1),
                (max(a) + 1, min(b) - 1),
                (max(a) + 1, max(b) + 1),
                (min(a) - 1, max(b) + 1),
            )
        ]
        bm.faces.new([bm.verts.new(q) for q in quad]).material_index = slot
    bm.to_mesh(ob.data)
    bm.free()


def disk_unit(m, arts):
    """The CBM 8050 without the stickers of the 117 V version."""
    out = []
    for o in cbm8050.drive(m, arts):
        if o.name.split(".")[0] in ("p_shock", "p_csa_drive", "p_off", "p_fuse_drive"):
            geo.bpy.data.objects.remove(o)
        else:
            if o.name.startswith("cover"):
                open_vents(o)
            out.append(geo.move(o, (DRIVE, 0, 0)))
    return out


THIN = {
    "caps": 0.62,
    "screw": 0.7,
    "shell_tray": 0.6,
    "c13": 0.6,
    "schuko": 0.7,
    "thumb": 0.6,
    "knuckle": 0.6,
    "hub": 0.6,
}


def thin(parts):
    """Fewer triangles where they do not show: collapsed edges, with the shading of the full shape kept."""
    for o in parts:
        keep = THIN.get(o.name.split(".")[0])
        if not keep:
            continue
        full = o.copy()
        full.data = o.data.copy()
        geo.bpy.context.scene.collection.objects.link(full)
        o.modifiers.new("d", "DECIMATE").ratio = keep
        t = o.modifiers.new("n", "DATA_TRANSFER")
        t.object, t.use_loop_data, t.data_types_loops, t.loop_mapping = (
            full,
            True,
            {"CUSTOM_NORMAL"},
            "POLYINTERP_LNORPROJ",
        )
        geo.apply_mods(o)
        geo.bpy.data.objects.remove(full)
    return parts


def flatten(groups, arts, m):
    sw = {k: tuple(v) for k, v in arts["swatch"].items()}
    for s in groups:
        solid = [o for o in s if not o.name.startswith("tube_edge")]
        commodore.swatch(solid, {k: v for k, v in sw.items() if k in DARKER}, m["deep"])
        commodore.swatch(solid, {k: v for k, v in sw.items() if k not in DARKER}, m["plate"])


def build(a, arts):
    m = materials(a)
    lid = [
        case.base(m),
        case.hood(m),
        *case.band(m),
        case.badge(m, arts),
        *case.liner(m),
        *case.mesh(m, arts),
        *case.joint(m),
    ]
    system = [*lid, case.tray(m), *case.underside(m), *rear.panel(m, arts), *rear.behind(m)]
    board = case.keyboard(m, arts)
    glass, edge = mon.tube(m)
    screen = [*mon.bezel(m), mon.mask(m), edge, *mon.shell(m, arts), *mon.foot(m)]
    drive = disk_unit(m, arts)
    leads = rear.leads(m, AT_PC, DRIVE)
    for s in (system, board, screen, drive, leads):
        thin(s)
    for s in (system, board, screen, [glass]):
        place(s, AT_PC)
    for o in [*board, *leads]:  # few and small metal parts: a colour of the sheet saves a draw each
        for i, mat in enumerate(o.data.materials):
            if mat == m["steel"]:
                o.data.materials[i] = m["tin"]
    flatten((system, board, screen, drive, leads), arts, m)

    def far():
        c = m["case"]
        pc = [*case.far(m), *mon.far(m)]
        u = keys.U
        for x0, x1, v0, v1 in ((keys.X0, keys.X0 + 10 * u, keys.V0, keys.V0 + u), (keys.XA, keys.XA + 4 * u, keys.V0, keys.V0 + u), (keys.XO, keys.XO + 4 * u, keys.V0, keys.V0 + u),
                               (keys.X0, keys.X0 + 14.9 * u, keys.V1, keys.V1 + 4 * u), (keys.X0 + 28.6, keys.X0 + 12 * u, keys.V1 + 4 * u, keys.V1 + 5 * u),
                               (keys.XP - 6, keys.XP + 4 * u, keys.V1, keys.V1 + 5 * u)):  # fmt: skip
            low = [(x0, -v1, -1), (x1, -v1, -1), (x1, -v0, -1), (x0, -v0, -1)]
            top = [(x0 + 2, -v1 + 3, 10), (x1 - 2, -v1 + 3, 10), (x1 - 2, -v0 - 1.5, 10), (x0 + 2, -v0 - 1.5, 10)]
            pc.append(case.lay(geo.hull("f", low, top, c)))
        d = cbm8050.far(c)
        for o in d:
            geo.move(o, (DRIVE, 0, 0))
        return [*place(pc, AT_PC), *d, *rear.far(m, AT_PC, DRIVE)]

    x, y, z = AT_PC
    return {
        "controls": cbm8050.controls(drive, DRIVE),
        "groups": {"system": system, "keyboard": board, "monitor": screen, "drive": drive, "cables": leads},
        "glass": glass, "ground": paint(m["case"]), "far": far, "far_cables": True, "noao": ("cables",), "far_size": 2048,
        "ao_size": {"system": (2048, 2048), "keyboard": (2048, 1024), "monitor": (2048, 1024), "drive": (1024, 1024)},
        "planar": {"keyboard": ("key",)},
        "bays": {"board": ((x - 150, y + 130, z + 30), (x + 150, y + 340, z + 95))},
    }  # fmt: skip


from machines.cbm710.open import open_art, open_kit  # noqa: E402,F401
