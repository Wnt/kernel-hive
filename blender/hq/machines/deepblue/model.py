"""IBM Deep Blue, the chess machine of the 1997 match: an RS/6000 SP of two tall frames with thirty processor nodes, eight or sixteen to
a side, IBM's 2.01 m frame with its perforated front door over a deep acoustic skirt. The left frame is the one at the Computer History
Museum: sixteen thin nodes. The right one holds the other fourteen. Origin on the floor in the middle, front -Y, millimetres.

Size 2033 x 1118 x 2007 mm (IBM's planning guide). Sources and estimates: sources.md.
"""

import pipeline as pl

from machines.deepblue import art as print_art
from machines.deepblue import case
from machines.deepblue import layout as lay
from machines.deepblue import live
from machines.deepblue import units as unit
from machines import paint
from machines.deepblue.shape import letters, Sheet


def art(a):
    return print_art.artwork(a)


def materials(a):
    m = {
        "black": pl.material("db_black", "#2b2b2d", 0.5, normal=0.5, grain=a),
        "black2": pl.material("db_black2", "#0c0c0d", 0.7),
        "blue": pl.material("db_blue", "#2a3f53", 0.55, normal=0.6, grain=a),
        "beige": pl.material("db_beige", "#c4bba6", 0.5, normal=0.5, grain=a),
        "maroon": pl.material("db_maroon", "#4c1e22", 0.42, normal=0.4, grain=a),
        "mesh": pl.material("db_mesh", "#ffffff", 0.5, tex=f"{a}/deepblue_mesh.png", blend=True),
        "mesh2": pl.material("db_mesh2", "#ffffff", 0.5, tex=f"{a}/deepblue_mesh2.png", blend=True),
        "print": pl.material("db_print", "#ffffff", 0.5, tex=f"{a}/deepblue_print.png", shine=f"{a}/deepblue_shine.png"),
        "lens": pl.material("db_lens", "#243e28", 0.25),
        "lens2": pl.material("db_lens2", "#70581a", 0.25),
        "white": pl.material("db_white", "#ecece8", 0.45),
    }  # fmt: skip
    m["mesh"]["far"], m["mesh2"]["far"] = pl.srgb("#202022")[:3], pl.srgb("#8b8474")[:3]
    return m


def doors(m, arts):
    """{name of the door: its objects}"""
    out = {}
    for f in lay.FRAMES:
        s = Sheet(arts)
        obs = case.front_door(f, m, s.face(f))
        x0, x1, z0, z1 = lay.NAME
        obs.append(letters("name", arts["db_name"], x0, x1, z0, z1 - z0, f, -62.4, 2.4, m["white"]))
        out[f"door_front_{f}"] = [*obs, s.make("door_print", m["print"])]
        s = Sheet(arts)
        obs = case.rear_door(f, m, s.face(f, True))
        out[f"door_rear_{f}"] = [*obs, s.make("rear_print", m["print"])]
    return out


def grouped(arts, by):
    """Sheets made on demand: `by(key)` names the one a piece goes on. (the dictionary they end up in, the function)"""
    made = {}

    def sheet(key):
        return made.setdefault(by(key), Sheet(arts))

    return made, sheet


def insides(sheet, apart=None):
    """Everything on the printed sheet that belongs to the frames; `apart` as in deepblue_units.stock, for the left one."""
    for f in lay.FRAMES:
        case.rails(sheet(f"rails_{f}").face(f))
        case.band(sheet(f"band_{f}").face(f))
        unit.stock(
            lambda key, rear, f=f: sheet(key if key.startswith("node") else f"{key}_{f}").face(f, rear),
            f,
            apart if f == "left" else None,
        )
        unit.cables(lambda key, f=f: sheet(f"{key}_{f}"), f, 7 if f == "left" else None)


def build(a, arts):
    m = materials(a)
    covers, cabinet = [], []
    for name, obs in doors(m, arts).items():
        covers += live.tag(name, *obs)
    for f in lay.FRAMES:
        front, side = case.skirts(f, m)
        covers += case.cover(f, m)
        cabinet += front + side + case.frame(f, m) + case.mains(f, m, box := Sheet(arts).face(f))
        skirt = Sheet(arts).face(f)
        skirt.plate(*lay.OVAL_SKIRT, *lay.OVAL[2:], lay.SKIRT[3] - 0.3, 1.6, "oval", "dark")
        cabinet += [box.make(f"mains_print_{f}", m["print"]), skirt.make(f"skirt_front_print_{f}", m["print"])]
    made, sheet = grouped(arts, lambda key: "cables" if key.startswith(("cables", "cord")) else "inside")
    insides(sheet)
    inside = [s.make(n, m["print"], 60 if n == "cables" else 40) for n, s in made.items()] + live.lamps(m)
    return {
        "groups": {"covers": covers, "cabinet": cabinet, "inside": inside},
        "controls": live.controls({"covers": covers, "inside": inside}), "panels": {}, "ground": paint(m["black"]), "far": lambda: far(m), "far_size": 2048,
        "ao_size": {"covers": (2048, 2048), "cabinet": (1024, 1024), "inside": (2048, 2048)}, "bays": {},
    }  # fmt: skip


def open_art(a):
    from machines.deepblue import inart as deepblue_inart

    return deepblue_inart.artwork(a)


def open_kit(a, arts):
    """The version that comes apart: open.py."""
    from machines.deepblue import open as deepblue_open

    return deepblue_open.build(a, arts)


def far(m):
    from machines.deepblue import far as deepblue_far

    return deepblue_far.solids(m)
