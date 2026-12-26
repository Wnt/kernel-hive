"""IBM z14, machine type 3906 (2017): the two-frame mainframe, radiator cooled, with its standard covers. Frame Z on the left holds the
power, four drawers of I/O cards and the console of the Support Elements; frame A on the right two servers, a fifth I/O drawer, four
processor drawers and the pumps and blowers of the closed water loop. Origin on the floor under the middle, front -Y, millimetres.

Size 1567 x 1860 x 2015 mm MEASURED (IBM GC28-6965). Sources and estimates: ibmz14.sources.md.

How it opens: four doors, each on its own hinges (ibmz14_live.py). Behind them everything stands in its frame; ibmz14_open.py takes
it further. The picture of the console belongs on `screen`, which stands behind the left front door.
"""

import commodore as cbm
import geo
import pipeline as pl

from machines import ibmz14_art as print_art
from machines import ibmz14_cables as cables
from machines import ibmz14_case as case
from machines import ibmz14_door as door
from machines import ibmz14_layout as lay
from machines import ibmz14_live as live
from machines import ibmz14_tray as console
from machines import ibmz14_units as unit
from machines import paint
from machines.ibmz14_pic import FLAT, look
from machines.ibmz14_shape import Sheet


def art(a):
    return print_art.artwork(a)


def materials(a):
    m = {
        "char": pl.material("z14_char", "#434346", 0.5, normal=0.8, grain=a),
        "hex": pl.material("z14_hex", "#e8eefc", 0.7, speck=f"{a}/ibmz14_hex.png"),
        "wire": pl.material("z14_wire", "#ffffff", 0.5, speck=f"{a}/ibmz14_wire.png"),
        "print": pl.material("z14_print", "#ffffff", 0.5, tex=f"{a}/ibmz14_print.png", shine=f"{a}/ibmz14_shine.png"),
        "glass": pl.material("screen", "#0a0c0d", 0.32),
    }
    for n, c in FLAT.items():  # stand-ins: swatch() turns them all into `print`
        rgb, rough, _ = look(c)
        m[n] = pl.material(n, "#%02x%02x%02x" % rgb, rough)
    return m


def stock(sheet, without=()):
    """Everything in the frames. `sheet(key, group)` gives the Sheet a piece goes on: the closed machine keeps one to a group, the version
    that comes apart takes some pieces onto sheets of their own, and the cards `without` out of the first I/O drawer."""

    def on(key, group):
        f, rear = {
            "frame_z": ("z", False),
            "frame_a": ("a", False),
            "rear_z": ("z", True),
            "rear_a": ("a", True),
            "console": ("z", False),
        }[group]
        return sheet(key, group).face(f, rear)

    for i, z in enumerate(lay.BATTERIES["z"]):
        unit.battery(on(f"battery_{i}", "frame_z"), lay.BATTERY_X, z)
        unit.battery(on(f"battery_rear_{i}", "rear_z"), lay.BATTERY_X, z - 32)
    for i, z in enumerate(lay.BPR_Z):
        unit.bpr(on(f"converter_{i}", "frame_z"), lay.BPR_X, z)
        unit.bpr(on(f"converter_rear_{i}", "rear_z"), lay.BPR_X, z - 32)
    for g in ("frame_z", "rear_z"):
        unit.bulk(on("bulk", g), 0 if g == "frame_z" else -32)
    for i, z in enumerate(lay.PCIE_Z):
        unit.pcie(on(f"io_{i}", "frame_z"), lay.PCIE_X, z, without=() if i else without)
        unit.pcie(on(f"io_rear_{i}", "rear_z"), lay.PCIE_X, z)
    for i in (0, 1):
        unit.server(on(f"server_{i}", "frame_a"), lay.SE_AT[0], lay.SE_AT[1] + 44 * (1 - i), 1 - i)
    unit.battery(on("battery_a", "frame_a"), 90, lay.BATTERIES["a"][0])
    unit.pcie(on("io_4", "frame_a"), *lay.PCIE_A)
    unit.hub(on("hub", "frame_a"), *lay.SCH_AT)
    for i, z in enumerate(lay.CPC_Z):
        unit.cpc(on(f"cpc_{i}", "frame_a"), lay.CPC_X, z)
        unit.cheek(on("cheek", "frame_a"), z)
        unit.cooling(on(f"cpc_rear_{i}", "rear_a"), lay.CPCR_X, lay.CPCR_Z[i])
    for i in (0, 1):
        unit.pump(on(f"pump_{i}", "frame_a"), i)
    unit.pump_bay(on("pump_bay", "frame_a"))
    ra = on("rear", "rear_a")
    unit.battery(ra, 60, 1777)
    ra.block(60, 680, lay.RECESS, lay.RECESS + 60, 1862, 1950, "zx_steel2")
    unit.pcie(ra, 67, 1484)
    unit.hub(ra, 67, 1437)
    w, h, x, z = lay.STEEL
    ra.picture(
        "steel_rear",
        (w, h),
        x,
        z,
        lay.RECESS + 6,
        [(12, 244, 114, 374, 16), (16, 440, 116, 484, 14)]
        + [(8, c - z - 17, 114, c - z + 17, 12) for c in (1292, 1116, 943, 768)],
    )
    for i in range(3):
        unit.blower(on(f"blower_{i}", "rear_a"), i)
    unit.blower_bay(on("rear", "rear_a"))
    for g, name in (("frame_z", "tag_z"), ("frame_a", "tag_a")):
        s = on("labels", g)
        x = 724 if g == "frame_a" else 4
        for z in (1690, 1520) if g == "frame_a" else (1690,):
            s.front(x + 3, x + 19, z, z + 96, -0.8, s.rects[name][0])
        s.quad([(100, 42.5, 1986.5), (620, 42.5, 1986.5), (620, 92, 1987.4), (100, 92, 1987.4)], s.rects["strip"][0])
    for part in (console.frame, console.display, console.keyboard):
        part(on("console", "console"))


def grouped(arts, by):
    """Sheets made on demand: `by(key, group)` names the one a piece goes on. (the dictionary they end up in, the function)"""
    made = {}

    def sheet(key, group):
        return made.setdefault(by(key, group), Sheet(arts))

    return made, sheet


def wires(sheet):
    """The cords; `sheet(key)` as in `stock`."""
    for run, f, rear in (
        (cables.frame_z, "z", False),
        (cables.frame_a, "a", False),
        (cables.rear_z, "z", True),
        (cables.rear_a, "a", True),
    ):
        run(lambda key="cords", f=f, rear=rear: sheet(key, "wires").face(f, rear))


def doors(m, arts):
    out = {}
    for f in ("z", "a"):
        s = Sheet(arts)
        obs = door.front(f, m, s)
        out[f"door_front_{f}"] = [*obs, s.make("latch", m["print"])]
        out[f"door_rear_{f}"] = door.rear(f, m)
    return out


def build(a, arts):
    m = materials(a)
    flat = arts["z14_flat"]
    covers = []
    for name, obs in doors(m, arts).items():
        covers += live.tag(name, *obs)
    hinges = [
        geo.cylinder("hinge", 7, z, z + 60, "z", m["zx_black"], (x, y), 10)
        for x, y, _ in live.HINGES.values()
        for z in (160, 980, 1800)
    ]
    cabinet = case.shell(m) + case.side_marks(m) + case.frame("z", m) + case.frame("a", m)
    made, sheet = grouped(arts, lambda key, group: group)
    stock(sheet)
    wires(sheet)
    cords = [made.pop("wires").make("cords", m["print"], 60)]
    inside = [s.make(n, m["print"]) for n, s in made.items()] + live.lamps(m)
    screen, edge = console.glass(m)
    for obs in (covers, hinges, cabinet, inside):
        cbm.swatch(obs, flat, m["print"])
    return {
        "groups": {"covers": covers + hinges, "cabinet": cabinet, "inside": [*inside, edge], "wires": cords}, "glass": screen, "noao": ("wires",),
        "controls": live.controls({"covers": covers, "inside": inside}), "panels": {}, "ground": paint(m["zx_black"]), "far": lambda: far(m), "far_size": 2048,
        "ao_size": {"covers": (2048, 2048), "cabinet": (1024, 1024), "inside": (2048, 2048)}, "bays": {},
    }  # fmt: skip


def open_art(a):
    from machines import ibmz14_inart

    return ibmz14_inart.artwork(a)


def open_kit(a, arts):
    """The version that comes apart: ibmz14_open.py."""
    from machines import ibmz14_open

    return ibmz14_open.build(a, arts)


def far(m):
    from machines import ibmz14_far

    return ibmz14_far.solids(m)
