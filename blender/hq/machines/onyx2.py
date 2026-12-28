"""Silicon Graphics Onyx2 in its rack, introduced 1996: a single rack with one graphics module (one InfiniteReality2 pipe) over one
compute module, the display console of the multimodule controller between them.

Desk frame: origin on the floor under the middle, front -Y, millimetres. Size 740 x 1850 x 990 mm MEASURED (SGI's owner's guide,
007-3457-004). Front SCALED from a photo of a real rack rectified on that size; rear from photos of a real rack and SGI's figures;
everything else in onyx2.sources.md. The rear is open, as SGI's own figure of it shows."""

import commodore as cbm
import geo
import pipeline as pl

from machines import onyx2_art as print_art
from machines import onyx2_case as case
from machines import onyx2_front as front
from machines import onyx2_live as live
from machines import onyx2_rear as rear
from machines import paint, place

AT = (0, -495, 0)


def art(a):
    return print_art.artwork(a)


def materials(a):
    def flat(name, colour, rough, metal=0.0, **kw):
        return pl.material(name, colour, rough, metal, **kw)

    g = {"grain": a, "normal": 0.6}
    m = {
        "cover": flat("cover", "#3a3344", 0.5, **g),
        "purple": flat("purple", "#41324d", 0.42, **g),
        "cap": flat("cap", "#494750", 0.55, **g),
        "band": flat("band", "#54525b", 0.52, **g),
        "console": flat("console", "#6b6a72", 0.5, **g),
        "side": flat("side", "#4a4950", 0.55, **g),
        "foot": flat("foot", "#2f2d35", 0.6, **g),
        "dark": flat("dark", "#25232a", 0.6),
        "silver": flat("silver", "#bcb3bb", 0.36, 0.45),
        "glass": flat("glass", "#150c20", 0.1),
        "steelpaint": flat("steelpaint", "#b9bab8", 0.5, 0.15),
        "zinc": flat("zinc", "#d6dadd", 0.3, 0.55, speck=f"{a}/onyx_zinc.png"),
        "zincr": flat("zincr", "#eceff2", 0.3, 0.45, speck=f"{a}/onyx_zinc.png"),
        "plate": flat("plate", "#e4e4de", 0.4, 0.2),
        "meshz": flat("meshz", "#c8cac8", 0.45, 0.3, speck=f"{a}/onyx_mesh.png"),
        "meshd": flat("meshd", "#4b4c4e", 0.5, 0.2, speck=f"{a}/onyx_mesh.png"),
        "steel": flat("steel", "#c6c6c2", 0.3, 0.8),
        "alu": flat("alu", "#c2c1bf", 0.5, 0.4),
        "gold": flat("gold", "#b98f4c", 0.35, 0.7),
        "brass": flat("brass", "#c9a24a", 0.35, 0.6),
        "brown": flat("brown", "#6b4030", 0.5),
        "white": flat("white", "#dcdad2", 0.5),
        "black": flat("black", "#101011", 0.55),
        "cord": flat("cord", "#1b1b1d", 0.6),
        "edge": flat("edge", "#5c5e60", 0.6),
        "red": flat("red", "#9c2a26", 0.45),
        "amber": flat("amber", "#a5672a", 0.4),
        "lcd": flat("lcd", "#3a1a12", 0.15),
        "print": pl.material("print", "#ffffff", 0.25, tex=f"{a}/onyx2_prints.png"),
        "decal": pl.material("decal", "#ffffff", 0.45, tex=f"{a}/onyx2_decals.png", blend=True),
    }
    for k in ("lcd", "print", "glass"):
        m[k]["noao"] = 1
    return m


def groups(m, arts):
    """Everything by real part, in the rack's own frame."""
    cd, msc2, disks = front.bay(m, arts)
    p = {
        "cap": case.cap(m), "door": case.door(m), "side_left": case.side(m, -1), "side_right": case.side(m, 1),
        "gfx_cover": front.graphics_cover(m, arts), "gfx_door": front.graphics_door(m, arts), "console": front.console(m, arts),
        "disk_door": front.disk_door(m), "baffle": front.baffle(m), "cpu_cover": front.compute_cover(m, arts), "cpu_door": front.compute_door(m),
        "connector_cover": front.connector_cover(m), "foot_cover": front.foot_cover(m), "cdrom": cd, "msc": msc2,
        "gfx_module": rear.graphics_module(m, arts), "cpu_module": rear.compute_module(m, arts), "io6g": rear.io_panel(m, arts),
        "pdu": rear.pdu(m, arts), "mmsc_unit": rear.logic_unit(m, arts), "cords": rear.cords(m), "xtown": rear.xtown_slot(m, arts), "crosstown": rear.crosstown(m),
    }  # fmt: skip
    p |= {f"disk_{i + 1}": d for i, d in enumerate(disks)}
    p |= {f"slot_{s[0]}": rear.graphics_slot(m, arts, *s) for s in rear.SLOTS}
    p |= {f"node_{i + 1}": rear.node_slot(m, arts, i) for i in range(4)}
    p["frame"] = case.posts(m) + case.frame(m) + case.hinges(m) + case.rail_holes(m, arts) + front.behind(m, arts) + front.fixings(m) + rear.shelf(m) + rear.cable_guide(m)
    return p


def fills(m):
    v = m["black"]
    return [geo.box("fill_core", (440, 640, 1140), (0, 480, 620), v, 0), geo.box("fill_core", (440, 640, 340), (0, 480, 268), v, 0), geo.box("fill_side", (690, 4, 1700), (0, 176, 60), v, 0)]


def far_solids(m):
    p = [geo.prism("f", case.squeeze(case.plan(0, 0, 90)), "z", *case.CAP, m["cap"]), geo.prism("f", case.plan(4, 26, 90), "z", 0, 1056, m["cover"]), geo.prism("f", case.plan(4, 26, 90), "z", 1196, 1782, m["cover"]), geo.prism("f", case.plan(0, 12, 90), "z", 1056, 1196, m["band"])]
    return place(p, AT)


def build(a, arts):
    m = materials(a)
    p = groups(m, arts)
    fixed = [o for k, obs in p.items() if k not in ("door", "gfx_door", "cpu_door") for o in obs] + fills(m)
    doors = [*live.tag("door_front", *p["door"]), *live.tag("door_graphics", *p["gfx_door"]), *live.tag("door_drives", *p["cpu_door"])]
    hung = [geo.box("door_stop", (2, 2, 8), (353, 106, 900), m["steel"], 0)]  # keeps the group alive when every door is a control
    everything = [*fixed, *doors, *hung]
    place(everything, AT)
    cbm.swatch([o for o in everything if not str(o.get("control", "")).startswith("lamp_")], arts["patch"], m["print"])
    return {"groups": {"doors": [*doors, *hung], "system": fixed}, "ground": paint(m["black"]), "far": lambda: far_solids(m), "noao": (), "far_size": 2048,
            "ao_size": {"doors": (1024, 1024), "system": (2048, 2048)}, "controls": live.controls(AT, doors, fixed)}  # fmt: skip


from machines.onyx2_open import open_art, open_kit  # noqa: E402, F401
