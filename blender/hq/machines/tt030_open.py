"""The Atari TT030 opened, in the order of the service manual (section 4): ten screws, the narrow lid with the hard disk, the top
cover with the floppy disk drive, power supply, memory boards, VME housing, main board. Case, sockets and the drive's front are the
closed machine's own objects (`openable.closed`). Places: tt030_layout.py; board: tt030_board.py; units: tt030_units.py; pictures:
tt030_inart.py; sources: tt030.sources.md, "Inside". Coordinates as in tt030_case.py until everything goes to its place on the desk.

ESTIMATE: the way each unit takes, the posts, which walls the red-brown coating covers, the courses of the loose leads."""

import math

import geo
import openable as op
import pipeline as pl
from commodore import swatch
from machines import place
from machines import tt030_board as board
from machines import tt030_case as case
from machines import tt030_inart as pictures
from machines import tt030_layout as lay
from machines import tt030_units as units
from machines.atarist_open import drop, stem, take
from machines.atarist_units import slab

try:
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
except ImportError:
    bpy = Vector = BVHTree = None


def open_art(a):
    return pictures.artwork(a)


def materials(a):
    keep = {
        n: bpy.data.materials[n] for n in ("case", "base", "void", "rim", "prints", "black") if n in bpy.data.materials
    }
    tex = {
        n: pl.material(n, "#ffffff", r, tex=f"{a}/{f}.png")
        for n, r, f in (
            ("board", 0.42, "tt030_board"),
            ("under", 0.4, "tt030_under"),
            ("cards", 0.42, "tt030_cards"),
            ("bits", 0.46, "tt030_inside"),
        )
    }
    return keep | tex | {
        "coat": pl.material("coat", "#84403a", 0.7, grain=a, normal=0.12), "zinc": pl.material("zinc", "#a3b1b9", 0.38, 0.6), "cast": pl.material("cast", "#3a3b3e", 0.5, 0.3),
        "drive": pl.material("drive", "#a9acad", 0.4, 0.65), "gild": pl.material("gild", "#c2a052", 0.36, 0.75), "fibre": pl.material("fibre", "#78685e", 0.85), "darkgreen": pl.material("darkgreen", "#1f4f36", 0.45),
    }  # fmt: skip


# --- red-brown coating ----------------------------------------------------------------------------


def skin(obs):
    """Vertices and faces of these objects in one list, for a tree of all walls."""
    vs, fs = [], []
    for o in obs:
        n = len(vs)
        vs += [v.co.copy() for v in o.data.vertices]
        fs += [[n + i for i in p.vertices] for p in o.data.polygons]
    return vs, fs


def outside(n, c, d):
    """Walls of the narrow gaps round the lids: hardly a ray gets out, yet one sees them."""
    if n in ("lid", "cover"):
        (x0, x1), (y0, y1) = case.LIDS[n == "cover"], case.LID_Y
        return not (x0 + 1 < c.x < x1 - 1 and y0 + 1 < c.y + 130 < y1 - 1)  # on the desk the case stands 130 mm nearer
    if n == "wall":
        return d.z > 0.5 or (205.5 < abs(c.x) < 208 and c.z > 49.5)
    if n in ("skirt", "step"):  # the narrow faces at the front corners lie in the outer skin, whichever way they look
        return d.z > 0.2 or (n == "skirt" and c.z > case.shelf(c.y + 130) - 1.6)
    return (
        n == "backwall" or d.z > -0.5
        if n in ("ledge", "backwall")
        else d.z > -0.5
        if n in ("bar", "backrail")
        else False
    )


def coat(obs, m, tree):
    """Paint the faces of the mouldings that no one can see while the case is shut: nearly all rays from them hit other walls."""
    dirs = []
    for i in range(160):
        z, t = 1 - (i + 0.5) / 80, i * 2.399963
        dirs.append(Vector((math.sqrt(1 - z * z) * math.cos(t), math.sqrt(1 - z * z) * math.sin(t), z)))
    n = 0
    for o in obs:
        if stem(o) in ("ribs", "pad", "wallend", "foot"):
            continue
        me, spots = o.data, {}
        me.calc_loop_triangles()
        for t in me.loop_triangles:
            if t.area > 0.05:
                q = [me.vertices[i].co for i in t.vertices]
                c = sum(q, Vector()) / 3
                spots.setdefault(t.polygon_index, []).extend([c, *(c.lerp(v, 0.85) for v in q)])
        me.materials.append(m["coat"])
        for p in me.polygons:
            if me.materials[p.material_index].name not in ("case", "base") or p.index not in spots:
                continue
            up = [d for d in dirs if d.dot(p.normal) > 0.05]
            if outside(stem(o), p.center, p.normal):
                continue
            free = [sum(tree.ray_cast(c + p.normal * 0.05, d)[0] is None for d in up) for c in spots[p.index]]
            if max(free) <= 12 and sum(free) <= 2 * len(free):
                p.material_index = len(me.materials) - 1
                n += 1
    print("[hq] coated faces", n, flush=True)


# --- the kit --------------------------------------------------------------------------------------


def sort_closed(pc):
    """The closed machine's own objects in the base group, given to the parts they belong to. What is left is the base."""
    drop(take(pc, "p_cross", where=lambda p: p.z < 6))
    vme = take(pc, "vmeplate", "screw", "p_cross", "d_Serial 2", "d_Serial 1", "d_pc")
    vme += take(pc, "seat", "shell", "p_db9m", "pin", "nut", "nh", where=lambda p: p.z > 32 and p.y > 260 and p.x > -60)
    mains = take(pc, "iec", "rocker") + take(pc, "pin", where=lambda p: p.z > 32 and p.y > 260)
    names = {stem(o) for o in pc if stem(o).startswith("p_") and stem(o) != "p_rating"}
    sockets = take(
        pc, "seat", "shell", "pin", "nut", "nh", "din", "rcaback", "rca", "rcacore", "jack", "edge", "sheet", *names
    )
    return vme, mains, sockets


Y = lay.Y
HX, FX = (lay.HDD[0] + lay.HDD[1]) / 2, (lay.FDD[0] + lay.FDD[1]) / 2 + 8
# loose plugs on the drives: x, y of the middle, z of the underside, size, colour in the atlas
PLUGS = {
    "cable_hdd": (HX + 3, lay.HDD[3] + 9.4, lay.HDD[4] - 0.4, (69, 8.6, 6.8), "black"), "cable_fdd": (FX, lay.FDD[3] + 4.4, lay.FDD[4] + 3.6, (48, 8.6, 6.8), "black"),
    "cable_power": (HX - 38, lay.HDD[3] + 11.4, lay.HDD[4] + 1.0, (20, 12, 8), "white"), "cable_power_fdd": (lay.FDD[0] + 21, lay.FDD[3] + 6.6, lay.FDD[4] + 3.4, (11.4, 12, 7), "header"),
}  # fmt: skip


def lid_room(top, m):
    """The closed model fills the dark gaps round the lids with walls that the real units stand in: open them where no one looks."""
    for o in top:
        n = stem(o)
        if n == "backwall":
            geo.cut(o, [slab(-206, 92, 260, 270, 40, 80.5)], m["coat"])
        elif n == "lid":
            geo.cut(o, [slab(-199.2, 63, 256, 270, 45, 80.5)], m["coat"])
        elif n == "bar":
            geo.cut(o, [slab(60, 95, 92, 270, 45, 55.2)], m["coat"])
        elif n == "ledge":
            x, y = (sum(v.co[i] for v in o.data.vertices) / len(o.data.vertices) for i in (0, 1))
            if y > 250:
                geo.cut(o, [slab(-206, 92, 250, 270, 45, 55)], m["coat"])
            elif 70 < x < 85:
                geo.cut(o, [slab(60, 86, 92, 270, 45, 55)], m["coat"])


def plugs(m, uv, rects):
    """Plugs of both ribbons and both power leads, as they sit on the drives."""
    out = {}
    for n, (x, y, z, size, col) in PLUGS.items():
        k = board.bits.Kit(uv, rects)
        k.at(x, y, z).box(*size, col, taper=0.3, floor=True)
        out[n] = [k.make("bits_" + n, m["bits"], 60)]
    return out


def open_kit(a, arts):
    from machines import tt030 as machine

    kit = machine.build(a, arts)
    walls = [
        o
        for obs in (kit["groups"]["computer"], *(d["parts"] for d in kit["panels"].values() if d["of"] == "computer"))
        for o in obs
    ]
    tree = BVHTree.FromPolygons(*skin(walls))  # the closed model's stand-ins behind the openings count as walls
    c = op.closed(kit, "computer")
    coat([o for n in ("computer", "panel_top", "panel_hdcover") for o in c[n]], m := materials(a), tree)
    uv, rects = {k: tuple(v) for k, v in arts["in_uv"].items()}, arts["in"]
    home, away = machine.AT_PC, tuple(-q for q in machine.AT_PC)
    pc, top, cover = (place(c[n], away) for n in ("computer", "panel_top", "panel_hdcover"))
    vme, mains, sockets = sort_closed(pc)
    front = take(top, "bezel", "scoop", "dustflap", "driveworks", "eject")
    print(
        "[hq] base",
        sorted({stem(o) for o in pc}),
        "top",
        sorted({stem(o) for o in top}),
        "cover",
        sorted({stem(o) for o in cover}),
        flush=True,
    )
    post = (lay.POST[0], Y(lay.POST[1]))
    lid_room(top, m)
    group = {
        "base": [*pc, *units.base_posts(m)], "screws_case": [units.screws(m, uv, [*lay.SCREWS, post], 4.4, 12.0, 2.8, "bits_casescrews")],
        "panel_hdcover": [*cover, *units.vents(m, *case.LIDS[1])], "hard_disk": units.hard_disk(m, uv, rects),
        "panel_top": [*top, *units.lid_posts(m), *units.floppy_posts(m), *units.vents(m, *case.LIDS[0])], "floppy": units.floppy(m, uv, rects, front), **plugs(m, uv, rects),
        "psu": units.psu(m, uv, rects, mains), "ram_tt": board.tt_ram(m, uv, rects), "ram_st": board.st_ram(m, uv, rects), "vme_cage": units.vme_cage(m, uv, rects, vme),
        "backplane": units.backplane(m, uv, rects), "shield_rear": units.rear_shield(m), "insulator": board.insulator(m, uv), "mainboard": [board.main(m, uv), board.fixed(m, uv, rects), *sockets], **board.chips(m, uv, rects),
    }  # fmt: skip
    for obs in group.values():
        swatch(obs, arts["swatch"], m["prints"])
        place(obs, home)
    return {
        "parts": parts(group),
        "steps": lay.STEPS,
        "replaces": ["computer"],
        "at": (0, 0, 0),
        "cables": cables(),
        "motions": [op.move(1, (0, 0, lay.LIFT), (0, 0.45))],
    }


def desk(x, y, z):
    return (x, y - 130, z)


def parts(g):
    P, go = op.Part, op.move
    big, mid, small = (1024, 1024), (1024, 512), (512, 512)
    up = lambda s, h, a=0.0, b=0.4: go(s, (0, 0, h), (a, b))  # noqa: E731
    away = lambda s, x, y, a=0.35, b=0.8: go(s, (x, y, 0), (a, b))  # noqa: E731
    down = lambda s, h, a=0.75: go(s, (0, 0, -h), (a, 1))  # noqa: E731
    narrow = [
        op.hinge(2, desk(145, 261.7, 50.4), (1, 0, 0), -98, (0.35, 0.8)),
        up(2, 130, 0, 0.35),
        away(2, 236, 62, 0.4, 0.85),
        down(2, 168),
    ]
    # its rear wall tilts off the mains switch first, then the cover goes straight up
    hang = desk(0, 282.5, 18.8), (1, 0, 0)
    lid = [
        op.hinge(3, *hang, -5, (0, 0.12)),
        op.hinge(3, *hang, -95, (0.42, 0.88)),
        up(3, 110, 0.12, 0.45),
        go(3, (0, 18.6, 0), (0.42, 0.7)),
        down(3, 112, 0.7),
    ]
    chip = lambda dz, a=0.0: [go(9, (0, 0, dz), (a, 0.8 + a))]  # noqa: E731
    return [
        P("base", "Base", g["base"], ao=big, note="All the screws go in from below. The inside is coated with conductive paint against radio noise."),
        P("screws_case", "Case screws", g["screws_case"], [go(1, (0, 0, -50), (0.4, 1))], note="All from below. A tenth one hides under the rating label."),
        P("panel_hdcover", "Narrow lid", g["panel_hdcover"], narrow, ao=small, note="One screw frees it, so the hard disk could be changed without opening the rest."),
        P("hard_disk", "Hard disk", g["hard_disk"], [go(4, (0, 0, -60), (0, 0.5)), go(4, (0, -40, 0), (0.45, 0.8))], "panel_hdcover", ao=small, note="A SCSI disk. Atari's Unix System V came installed on it."),
        P("panel_top", "Top cover", g["panel_top"], lid, ao=big, note="Stands behind the base here, as in a workshop: the disk drive hangs in it."),
        P("floppy", "Floppy disk drive", g["floppy"], [go(4, (0, 9, 0), (0, 0.2)), go(4, (0, 0, -70), (0.2, 0.7))], "panel_top", ao=small, note="For 3.5 inch disks. It hangs from a steel plate under the wide lid."),
        P("cable_hdd", "Plug of the hard disk ribbon", g["cable_hdd"], [go(2, (0, 9, 0), (0, 0.06)), up(3, 60, 0.45, 0.6), away(3, 158, 14, 0.55, 0.85), down(3, 92, 0.8)], "mainboard", note="50 wires of the SCSI bus."),
        P("cable_fdd", "Plug of the floppy ribbon", g["cable_fdd"], [go(2, (0, 10, 0), (0, 0.06)), up(3, 60, 0.45, 0.6), away(3, 281, -40, 0.55, 0.85), down(3, 95, 0.8)], "mainboard", note="34 wires."),
        P("cable_power", "Power plug of the hard disk", g["cable_power"], [go(2, (0, 9, 0), (0, 0.06)), away(5, -144, -48, 0.6, 0.9), go(5, (0, 0, -14), (0.8, 1))], "psu", note="5 and 12 volts."),
        P("cable_power_fdd", "Power plug of the floppy drive", g["cable_power_fdd"], [go(2, (0, 10, 0), (0, 0.06)), away(5, -14, -70, 0.6, 0.9), go(5, (0, 0, -30), (0.8, 1))], "psu", note="Black, red and yellow wires: ground, 5 and 12 volts."),
        P("psu", "Power supply", g["psu"], [go(5, (0, -4.4, 0), (0, 0.12)), up(5, 90, 0.14, 0.45), away(5, -238, 0), down(5, 100)], ao=mid, note="Its fan blows out through the round grille at the rear."),
        P("ram_tt", "TT RAM board", g["ram_tt"], [up(6, 70), away(6, -238, -92), down(6, 118)], ao=small, note="Fast memory that only the processor uses, so the picture never slows it down."),
        P("ram_st", "ST RAM board", g["ram_st"], [up(6, 70), away(6, 262, -150), down(6, 118)], ao=small, note="Memory that the processor shares with the picture, as in the Atari ST."),
        P("vme_cage", "VME housing and loudspeaker", g["vme_cage"], [go(7, (0, -9.6, 0), (0, 0.12)), up(7, 90, 0.14, 0.45), away(7, 420, -25), down(7, 118)], ao=mid, note="Room for one card of the industrial VME bus. Here Atari's plate with two serial ports closes the slot. The perforated box holds the loudspeaker."),
        P("backplane", "VME backplane", g["backplane"], [up(7, 110, 0.4, 0.65), away(7, -345, -202, 0.6, 0.92), down(7, 145, 0.85)], note="Two ribbons bring the bus from the front edge of the main board."),
        P("shield_rear", "Rear shield", g["shield_rear"], [go(8, (0, 0, 70), (0.6, 1))], ao=small, note="Zinc-plated steel behind the sockets."),
        P("mainboard", "Main board", g["mainboard"], [go(8, (2.1, 0, 0), (0, 0.015)), op.hinge(8, desk(0, 280, 18), (1, 0, 0), -3.8, (0.015, 0.045)), go(8, (0, -10.4, 0), (0.04, 0.085)), op.hinge(8, desk(0, 280, 18), (1, 0, 0), 3.8, (0.4, 0.6)), up(8, 100, 0.08, 0.4), away(8, 0, -300, 0.42, 0.85), down(8, 146, 0.8)], ao=big, note="The later version of about 1991, with the processor on the board itself."),
        P("insulator", "Insulating sheet", g["insulator"], [go(8, (0, 0, 9), (0.7, 1))], note="Keeps the soldered side off the coated case."),
        P("ic_cpu", "68030 processor", g["ic_cpu"], chip(34), "mainboard", note="Motorola's 32-bit processor at 32 MHz, four times the clock of the first Atari ST."),
        P("ic_fpu", "68882 coprocessor", g["ic_fpu"], chip(38, 0.04), "mainboard", note="Calculates with decimal numbers."),
        P("ic_video", "TT Shifter", g["ic_video"], chip(38, 0.08), "mainboard", note="Makes the picture: up to 256 colours, or 1280 x 960 dots in black and white."),
        P("ic_custom", "Bus and DMA chips", g["ic_custom"], chip(30, 0.12), "mainboard", note="Atari's own chips; two of them move data from the disks to memory without the processor."),
        P("ic_mcu", "Memory controller", g["ic_mcu"], chip(34, 0.06), "mainboard", note="Shares the memory between the processor and the picture."),
        P("rom", "TOS ROMs", g["rom"], chip(36, 0.1), "mainboard", note="Four chips with Atari's own system TOS. Unix was started from the hard disk instead."),
        P("ram", "2 MB of memory", g["ram"], chip(26, 0.14), "mainboard", note="16 chips of one megabit each."),
    ]  # fmt: skip


def cables():
    """Loose leads: the ribbons of both drives and the power leads from the supply to their plugs."""
    (hx, hd, _, _), (fx, fd, _, _) = lay.HEADERS
    grey, top = "#b9bbbd", lay.ZT + 14.6
    four = ["#c4302c", "#1c1c1e", "#1c1c1e", "#d9b32c"]
    x = lay.PSU[1] + 0.6

    def end(n, out, pitch):
        px, y, z, size, _ = PLUGS[n]
        return op.end(n, desk(px, y + size[1] / 2 - 0.3, z + size[2] / 2), out, (pitch, 0, 0))

    return [
        {"wires": ["#b0453c"] + [grey] * 49, "r": 0.5, "flat": True, "reach": [20, 40], "a": op.end("mainboard", desk(hx, Y(hd), top), (-0.2, 0.15, 1), (0, 1.27, 0)), "b": end("cable_hdd", (0, 1, 0.1), 1.27)},
        {"wires": ["#b0453c"] + [grey] * 33, "r": 0.5, "flat": True, "reach": [36, 40], "a": op.end("mainboard", desk(fx, Y(fd), top), (-0.1, 0, 1), (0, 1.27, 0)), "b": end("cable_fdd", (0, 1, 0.1), 1.27)},
        {"wires": four, "r": 0.85, "reach": [90, 40], "a": op.end("psu", desk(x, 190, 58), (1, 0, 0.1), (0, 2.0, 0)), "b": end("cable_power", (-1, 0, 0.3), 4.4)},
        {"wires": four, "r": 0.85, "a": op.end("psu", desk(x, 226, 60), (1, 0, 0.3), (0, 2.0, 0)), "b": end("cable_power_fdd", (-0.6, 1, 0.2), 2.2)},
    ]  # fmt: skip


__all__ = ["open_art", "open_kit"]
