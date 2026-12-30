"""Apple Lisa 2/5: the Lisa 2 of lisa/model.py with an Apple ProFile (A9M0005, 5 megabytes) on top of it.

The ProFile stands on the flat part of the Lisa's cover and leans back with it, 4.5 degrees; its flat
cable goes to the Lisa's built-in Parallel port. See sources.md.

How it comes apart: the ProFile's two leads are pulled out and it is lifted off; it is a unit of its own
(disk.py). The Lisa then opens as in lisa/model.py.
"""

import math

import geo
from machines.bbc import slim as bbc_slim
from machines.lisa import case as lisa_case, model as lisa
from machines.lisapro import art as lisapro_art, cables as lisapro_cables, case as lisapro_case
from machines.shared.apple_live import lamp
from openable import Part, move

SET_BACK = 100.0  # the ProFile's face behind the Lisa's, fitted to figures 1 and 2 of the Owner's Guide


def seat(x, y, z):
    """A place on the ProFile -> on the desk."""
    s, c = math.sin(math.radians(lisa_case.SLOPE)), math.cos(math.radians(lisa_case.SLOPE))
    return (x, lisa.CPU[1] + SET_BACK + y * c + z * s, lisa_case.top_line(SET_BACK) - y * s + z * c)


seat.tilt = -lisa_case.SLOPE


def stand(parts):
    o = seat(0, 0, 0)
    for p in parts:
        geo.move(p, o, (seat.tilt, 0, 0))
    return parts


def art(a):
    return {**lisa.art(a), "profile": lisapro_art.artwork(a)}


def drive(a, arts):
    """(the closed ProFile on the Lisa, its data cable, its mains cord)."""
    m, pa = lisapro_case.materials(a), arts["profile"]
    parts = stand(lisapro_case.closed(m, pa))
    data, mains = lisapro_cables.leads(m, pa, seat)
    lisapro_case.paint(data, m, pa)
    lisapro_case.paint(mains, m, pa)
    return parts, data, mains


# leads and their ribbed ends: a cord 4 mm thick keeps its roundness with fewer rings
THIN = {"coil": 0.55, "mc": 0.6, "relief": 0.5, "prelief": 0.5, "neck": 0.5, "jackscrew": 0.6, "washer": 0.6}


def slim_down(kit):
    """Leave out the faces that nothing outside their own piece can see: ends of tubes inside others, backs of
    closed boxes. The set would otherwise pass the limit for a desk, with two machines in it."""

    def thin(o, ratio):
        mod = o.modifiers.new("thin", "DECIMATE")
        mod.ratio = ratio
        geo.apply_mods(o)
        geo.shade(o, math.radians(60))

    # what only a machine lifted off the desk would show: the soles of keyboard and mouse
    for name, below in (
        ("panel_mouse", ("ball ring", "ball well", "clamp", "clampscrew", "d_mouse")),
        (None, ("horseshoe", "rib", "d_kb")),
    ):
        obs = kit["panels"][name]["parts"] if name else kit["groups"]["keyboard"]
        for o in [o for o in obs if o.name.split(".")[0] in below]:
            obs.remove(o)
            geo.bpy.data.objects.remove(o)
    held = {o for c in kit["controls"].values() for o in c["parts"]}
    sets = [*kit["groups"].values(), *(d["parts"] for d in kit["panels"].values())]
    for obs in sets:
        mine = [o for o in obs if o not in held and not o.name.startswith(("tube_edge", "fill_"))]
        if not mine:
            continue
        rest = [o for o in obs if o not in mine]
        piece = Part("near", "", mine + rest)
        keep = {o: (o.name, o.data.copy()) for o in rest}
        bbc_slim.trim(piece)
        for o, (name, mesh) in keep.items():
            o.name, o.data = name, mesh
        for o in mine:
            q = THIN.get(o.name.removeprefix("bits_").split(".")[0])
            if q:
                thin(o, q)
        for o in mine:  # weighed already: build.py leaves these alone
            o.name = "caps_" + o.name.removeprefix("bits_")


def build(a, arts):
    from commodore_live import named

    kit = lisa.build(a, arts)
    m = lisapro_case.materials(a)
    parts, data, mains = drive(a, arts)
    lens = named(parts, "ready")
    kit["groups"] |= {"profile": [], "profile_leads": []}
    # off with the disk first: the Lisa's cover rises through its place
    for d in kit["panels"].values():
        d["order"] += 1
    off = {"pivot": seat(0, 112, 0), "move": (0, 0, 330), "order": 1}
    kit["panels"] |= {
        "panel_disk": {"of": "profile", "parts": parts, **off},
        "panel_disk_leads": {"of": "profile_leads", "parts": [*data, *mains], **off},
    }
    kit["controls"]["lamp_ready"] = lamp("profile", lens, "#ff1a12")
    kit["noao"] = (*kit["noao"], "profile_leads")
    kit["ao_size"] = {**kit["ao_size"], "profile": (1024, 1024)}
    slim_down(kit)
    whole = kit["far"]
    kit["far"] = lambda: [*whole(), *stand(lisapro_case.far(m))]
    return kit


PLAIN = ("base", "side_left", "side_right", "top_cover", "card_cage")
FIRST = "Switch off, unplug the mouse and the hard disk's cables and lift the disk off"
THUMB = "Undo the two thumbscrews and take the back panel off"
UP = 480  # the disk ends above the place that the Lisa's own cover needs later


def smaller(name, a, size):
    """The Lisa's sheet of circuit boards at 7/8: two machines share the room that one file has."""
    im = next(i for i in geo.bpy.data.images if geo.bpy.path.basename(i.filepath) == name + ".png")
    im.scale(size, size)
    im.filepath_raw, im.file_format = f"{a}/{name}_open.png", "PNG"
    im.save()


def open_art(a):
    from machines.lisa import inside as lisa_inside

    return lisa_inside.open_art(a)


def open_kit(a, arts):
    """The Lisa as lisa/inside.py opens her, one step later: first the hard disk goes."""
    from machines.lisa import inside as lisa_inside

    kit = lisa_inside.open_kit(a, arts)  # clears the scene of all but the Lisa
    for p in kit["parts"]:
        p.motions = [{**q, "step": q["step"] + 1} for q in p.motions]
        if p.id == "back_panel":  # 20 mm nearer, so that all of it stays inside 1.45 m
            p.motions.append(move(3, (-20, 0, 0), (0.6, 1)))
        if p.id == "mouse":  # its cord lies over the flat cable: it goes first
            p.motions = [move(1, (0, 34, 0), (0, 0.1)), move(1, (340, 0, 0), (0.1, 0.35))]
        if p.ao:  # room for the disk in the file: plain walls keep a smaller shade map
            n = 512 if p.id in PLAIN else 1024
            p.ao = (n, n)
    body, data, mains = drive(a, arts)
    back, up = move(1, (0, 45, 0), (0.35, 0.5)), move(1, (0, 0, UP), (0.5, 1))
    disk = Part(
        "hard_disk",
        "Hard disk",
        body,
        [up],
        ao=(512, 512),
        note="Apple ProFile, 5 megabytes. It opens as a unit of its own.",
    )
    ribbon = Part(
        "data_cable", "Data cable", data, [back, up], note="25 wires side by side, from the disk to the parallel port."
    )
    cord = Part(
        "mains_cord",
        "Mains cord of the disk",
        mains,
        [back, up],
        note="The disk has its own supply, so it needs a socket in the wall too.",
    )
    for p in (disk, ribbon, cord):
        bbc_slim.trim(p)
    kit["parts"] += [disk, ribbon, cord]
    smaller("lisa_boards", a, 3584)
    kit["steps"] = (FIRST, *(THUMB if "mouse" in s else s for s in kit["steps"]))
    kit["replaces"] = [*kit["replaces"], "profile", "profile_leads"]
    return kit
