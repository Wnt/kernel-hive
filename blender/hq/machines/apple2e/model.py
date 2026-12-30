"""Apple IIe (1983, beige case) with an Apple Monitor II on two Disk II drives and the Apple mouse.

Sources and the state of every size: sources.md. Origin: middle of the computer's footprint.

How the closed model opens (what is inside: open.py):
  order 1  panel_leads     every cord and ribbon is pulled off and drawn back 250 mm,
           panel_mouse     and the mouse goes with its lead
  order 1  panel_monitor   lifts off the drives, straight up 330 mm
  order 1  panel_drives    both drives lift off the lid, 250 mm
  order 2  panel_lid       no screws: pull the two rear tabs up, the lid comes up 130 mm
  order 3  panel_shell     10 screws from below; upper shell and keyboard lift 60 mm off the base plate,
           panel_keys      which keeps the rear panel, the ports and the power supply
"""

import sys

import commodore
import geo
from machines.mac128k import rear as mac_rear
import panels
import pipeline as pl
from commodore_live import named
from machines.shared import apple2_monitor2 as mon
from machines import paint, place
from machines.apple2e import art as apple2e_art
from machines.shared import disk2
from machines.apple2e import case
from machines.apple2e import keys as kbd
from machines.apple2e import mouse as a2mouse
from machines.apple2e import rear
from machines.shared.apple_live import lamp

try:
    from mathutils import Matrix, Vector
except ImportError:
    Matrix = Vector = None

TILT = 0.74  # the drives stand on the rising field of the lid
DRIVE = (103.5, 232.0, 106.5)  # half the pitch of the two drives, their fronts, foot height there
MONITOR = (0.0, 246.0, 106.5 + 0.18 + 96.0)
MOUSE = (268.0, 96.0)


def art(a):
    return apple2e_art.artwork(a)


def materials(a):
    g = {"grain": a}
    sheet = f"{a}/a2_print.png"
    m = {
        "case": pl.material("case", "#c2b792", 0.55, normal=0.2, **g),
        "pan": pl.material("pan", "#676050", 0.6, normal=0.5, **g),
        "cream": pl.material("cream", "#c8c0a2", 0.5, normal=0.25, **g),
        "bface": pl.material("bface", "#232428", 0.5, normal=0.6, **g),
        "taupe": pl.material("taupe", "#9b8d70", 0.55, normal=0.2, **g),
        "grey": pl.material("grey", "#96929a", 0.55, normal=0.2, **g),
        "key": pl.material("key", "#776e5d", 0.42, tex=f"{a}/a2_keys.png"),
        "steel": pl.material("steel", "#c3c3c0", 0.32, 0.9),
        "cable": pl.material("cable", "#b5a98a", 0.5),
        "sheet": pl.material("sheet", "#ffffff", 0.55, tex=sheet),
        "deep": pl.material("deep", "#ffffff", 1.0, tex=sheet),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=f"{a}/a2_decals.png", blend=True),
        "screen": pl.material("screen", "#1f2827", 0.1),
        "tube": pl.material("tube", "#1f2827", 0.1),
    }
    m["gold"] = pl.material("sw_brass", "#808080", 0.5)
    m["print"] = m["plate"] = m["sheet"]
    for n in set(apple2e_art.SWATCH) - {"brass"}:
        m[n] = pl.material("sw_" + n, "#808080", 0.5)
    return m


def swatches(m, arts, parts, leads=False):
    """Plain colours go to one glossy and one matt material; what lies in the shade behind openings must not shine."""
    sw = {"sw_" + k: tuple(v) for k, v in arts["swatch"].items()}
    if leads:  # rubber and flat cable: all matt, and blacker, for they have no baked shade
        for o in parts:
            for i, x in enumerate(o.data.materials):
                if x is m["sheet"]:
                    o.data.materials[i] = m["deep"]
        return commodore.swatch(parts, {**sw, "sw_black": sw["sw_matt"]}, m["deep"])
    inner = ("sw_void", "sw_dark", "sw_socket", "sw_groove", "sw_neck", "sw_step")
    commodore.swatch(parts, {k: v for k, v in sw.items() if k in inner}, m["deep"])
    commodore.swatch(parts, {k: v for k, v in sw.items() if k not in inner}, m["sheet"])


def stand(p, at):
    """Set a desk mate on the lid's slope; returns a function for points of its own frame."""
    for o in p:
        geo.move(o, (at[0], at[1], at[2]), (TILT, 0, 0))
    t = Matrix.Translation(Vector(at)) @ Matrix.Rotation(TILT * 3.14159265 / 180, 4, "X")
    return lambda q: tuple(t @ Vector(q))


def badges(m, arts):
    """Two plates let into the slope of the lid."""
    y0, y1 = 178.6, 201.4
    a, b = (geo.Vector((0, y, case.lerp(case.TOP, y))) for y in (y0, y1))
    up = (b - a).normalized()
    n = geo.Vector((0, -up.z, up.y))
    p = []
    for x, w, name in ((-108.85, 61.9, "badge"), (-63.0, 25.0, "badge2")):
        c = (a + b) / 2 + geo.Vector((x, 0, 0))
        ring = geo.rrect(w + 0.8, 24.3, 2.2, 4)
        p.append(geo.loft("rim", [[c + geo.Vector((u, 0, 0)) + up * v + n * d for u, v in ring] for d in (-0.4, 0.12)], m["seam"]))
        p.append(commodore.rounded(m, arts, name, w, 23.5, 1.9, c + n * 0.3, (1, 0, 0), up))
        p[-1].name = "plate"
    return p


def build(a, arts):
    m = materials(a)
    shell, lid, fill = case.shell(m, arts)
    lid += badges(m, arts)
    keys = kbd.keyboard(m, arts)
    system = [*case.base(m, arts), *rear.panel(m, arts), *rear.ports(m, arts), *rear.supply(m, arts), *fill]
    drives, leave, live = [], [], {}
    for s, n in ((-1, 1), (1, 2)):
        d = disk2.drive(m, arts, n)
        live[n - 1] = d["front"]
        d = [*d["cover"], *d["front"], *d["base"]]
        t = stand(d, (s * DRIVE[0], DRIVE[1], DRIVE[2]))
        drives += d
        leave.append(t(disk2.CORD))
        x, y, z = t((0, *disk2.HINGE))
        live[f"at{n - 1}"] = (x, y + case.Y0, z)
    screen, glass = mon.monitor(m, arts)
    t = stand([*screen, glass], MONITOR)
    edge = next(o for o in screen if o.name.startswith("tube_edge"))
    cables = rear.cables(m, arts, leave, t(mon.VIDEO), t(mon.CORD))
    cx, cz = (rear.SIX[0] + rear.SIX[1]) / 2, (rear.SIX[2] + rear.SIX[3]) / 2 + rear.DZ
    plug = [geo.move(o, (cx, 0, cz), (0, 90, 0)) for o in mac_rear.mouse_plug(m, arts, 0, 0, case.PANEL - 0.6)]
    mouse = place(a2mouse.mouse(m, arts), (MOUSE[0], MOUSE[1], 0), -4)
    y = case.PANEL + 43
    mx, my = MOUSE[0] + 5, MOUSE[1] + 69
    lead = [(cx, y, cz), (cx + 1, y + 14, cz - 3), (cx + 12, y + 28, 8), (cx + 50, y + 38, 2.6), (cx + 130, y + 34, 2.6), (232, y - 8, 2.6), (246, 380, 2.6),
            (238, 290, 2.6), (252, 214, 2.6), (mx + 1.5, my + 14, 9), (mx, my, 14)]  # fmt: skip
    cables += [*plug, rear.cord(m, lead, 2.3, "cable")]
    sets = (shell, lid, keys, system, drives, screen, cables, mouse)
    for s in sets:
        case.desk(s)
        swatches(m, arts, [o for o in s if o is not edge], s is cables)
    case.desk([glass])

    def far():
        """Low silhouette of everything but the cables."""
        mat = m["case"]
        out = case.far(mat)
        for s in (-1, 1):
            d = geo.box("f", (155, 220, 97), (0, 110, -1), mat, 0)  # down to the lid: no view in under it
            stand([d], (s * DRIVE[0], DRIVE[1], DRIVE[2]))
            out.append(d)
        f = mon.far(mat)
        stand(f, MONITOR)
        out += f
        x0, x1, y0, y1 = case.CUT
        k = geo.box("f", (x1 - x0, 95, 9), (0, 0, -4), mat, 0)
        out.append(geo.move(k, (0, (y0 + y1) / 2, case.deck((y0 + y1) / 2)), (case.DECK_DEG, 0, 0)))
        out.append(geo.hull("f", [(x + MOUSE[0], y + MOUSE[1], 1) for x, y in geo.rrect(62, 97, 4, 1)], [(x + MOUSE[0], y + MOUSE[1], 35) for x, y in geo.rrect(54, 80, 3, 1)], mat))
        return case.desk(out)

    controls = {
        "lamp_power": lamp("system", named(keys, "lampwindow"), "#9cf06a"),
        "lamp_monitor": lamp("monitor", named(screen, "lamp"), "#b8f21e"),
    }
    for i in (0, 1):
        controls[f"lamp_fd{i}"] = lamp("drives", named(live[i], "led"), "#ff2a1c")
        controls[f"door_fd{i}"] = {"of": "drives", "parts": named(live[i], "door", "doorarm"), "at": live[f"at{i}"], "name": f"Door of drive {i + 1}",
                                   "open": {"axis": (-1, 0, 0), "deg": 90, "time": 0.4}}  # fmt: skip

    up = lambda z: {"pivot": (0, 0, 0), "move": (0, 0, z)}  # noqa: E731
    kit = {
        "controls": controls,
        "groups": {"system": system, "drives": [], "monitor": [], "cables": [], "mouse": []},
        "glass": glass, "ground": paint(m["case"]), "far": far, "noao": ("cables",),
        "ao_size": {"system": (2048, 2048), "drives": (2048, 1024), "monitor": (2048, 1024), "mouse": (512, 512)},
        "planar": {"system": ("key",)},
        "far_size": 2048,
        "panels": {
            "panel_leads": {"of": "cables", "parts": cables, "pivot": (0, 0, 0), "move": (0, 250, 0), "order": 1},
            "panel_mouse": {"of": "mouse", "parts": mouse, "pivot": (0, 0, 0), "move": (0, 250, 0), "order": 1},
            "panel_monitor": {"of": "monitor", "parts": screen, **up(330), "order": 1},
            "panel_drives": {"of": "drives", "parts": drives, **up(250), "order": 1},
            "panel_lid": {"of": "system", "parts": lid, **up(130), "order": 2},
            "panel_shell": {"of": "system", "parts": shell, **up(60), "order": 3},
            "panel_keys": {"of": "system", "parts": keys, **up(60), "order": 3},
        },
        "bays": {
            "system": ((-140, 145 + case.Y0, 6), (140, 430 + case.Y0, 74)),
            "front": ((-180, 80 + case.Y0, 6), (180, 145 + case.Y0, 40)),
        },
    }  # fmt: skip
    if "--case" in sys.argv:  # the picture rides with the monitor
        glass["group"], glass["order"], glass["deg"] = "monitor", 1, 0.0
        glass["axis"], glass["move"] = panels.gl((1, 0, 0)), panels.gl((0, 0, 330), 0.001)
    return kit


from machines.apple2e.open import open_art, open_kit  # noqa: E402, F401
