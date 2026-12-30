"""AlphaServer ES40 taken apart: what is behind the doors and under the covers. The closed model gives the cabinet,
every cover, the drive fronts and all that shows at the rear; this file adds the rest and sorts both into parts.

Set-up: Model 2 with ten PCI slots, all empty as the closed rear shows; two of four processors, air deflectors in
the other two slots; four memory motherboards with memory sets 0 and 1 (eight DIMMs); three power supplies; one
cage with four disks on the left, a blank plate on the right, a second shelf of disks below. Sources, sizes and estimates: sources.md, "Inside".
The order of the steps is that of the Service Guide, chapter 8."""

import commodore as cbm
import geo
import openable as op
import pipeline as pl

from machines import place
from machines.es40 import body as es40_body, inart as es40_inart, model as es40
from machines.es40 import boards as brd
from machines.es40 import units as unit

FOLD = ("dark", "black", "void", "green", "amber", "lampoff", "gold", "ocpdark", "edge", "shade", "latch", "teal")
PSU = {
    "grille",
    "psuface",
    "lampring",
    "lamp",
    "inlet",
    "well",
    "blade",
    "lever",
    "stem",
    "web",
    "foot",
    "tab",
    "psulabel",
    "screw",
    "d_cross",
}
BRACKET = {"bracket2", "key", "key2", "screw", "d_cross"}
MEDIA = ("bezel", "bay", "tray", "eject", "cd", "fd")
PANEL = ("ocp", "funnel", "rule", "dish", "button", "vent", "foot", "d_name", "d_power", "d_halt", "d_reset")

STEPS = ["Unlock and open the front doors", "Take off the top and right panels", "Lift the three chassis covers off", "Pull out the fans",
         "Lift out the processors and memory", "Undo the bracket and pull the power supplies", "Take out the control panel and both drive cages",
         "Take out the middle bracket and the PCI backplane", "Tilt the system board out"]  # fmt: skip


def open_art(a):
    return {"es40_inside": es40_inart.artwork(a)}


def middle(o):
    """Centre of an object's box in the cabinet's own frame."""
    v = [p.co for p in o.data.vertices]
    c = [(min(p[i] for p in v) + max(p[i] for p in v)) / 2 for i in range(3)]
    return c[0] - es40.AT[0], c[1] - es40.AT[1], c[2]


def sort(obs):
    """The closed machine's `system` objects by real part."""
    out = {k: [] for k in ("chassis", "psu0", "psu1", "psu2", "bracket", "media", "drives", "ocp")}
    for o in obs:
        n = o.name.split(".")[0]
        x, y, z = middle(o)
        if y > 690 and x < 49 and z < 579 and n in PSU:
            out[f"psu{min(2, max(0, int((x + 219.7) / 88.9)))}"].append(o)
        elif y > 690 and x < 49 and 579 < z < 601 and n in BRACKET:
            out["bracket"].append(o)
        elif y < 0 and n.startswith(MEDIA):
            out["media"].append(o)
        elif y < 0 and n.startswith(("disk", "cagerim", "cs")):
            out["drives"].append(o)
        elif y < 0 and n.startswith(PANEL):
            out["ocp"].append(o)
        else:
            out["chassis"].append(o)
    return out


def openings(chassis):
    """Two openings that the parts need to come out. The front plate is open behind the control panel, whose board sits
    in it; the panel covers that window while the machine is closed. The top opening reaches 8 mm further left, under the
    cover, so that the middle bracket lifts straight out."""
    x0, x1, z0, z1 = -85 + es40.AT[0], 5 + es40.AT[0], 588.0, 694.0
    for o in chassis:
        name = o.name.split(".")[0]
        if name == "chassis":
            geo.cut(o, place([geo.box("c", (10, 670, 20), (-195, 351, es40_body.CH1 - 10), None, 0)], es40.AT))
        elif name == "chfront":
            geo.cut(o, place([geo.box("c", (x1 - x0, 20, z1 - z0), (-40, es40_body.CF, z0), None, 0)], es40.AT))
        elif name == "perf":  # the print on the plate is a flat sheet: split it along the window and drop what is inside
            bm = geo.bmesh.new()
            bm.from_mesh(o.data)
            for axis, at in ((0, x0), (0, x1), (2, z0), (2, z1)):
                co = [at if k == axis else 0 for k in range(3)]
                geo.bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], plane_co=co, plane_no=[int(k == axis) for k in range(3)])
            inside = [f for f in bm.faces if x0 < f.calc_center_median().x < x1 and z0 < f.calc_center_median().z < z1]
            geo.bmesh.ops.delete(bm, geom=inside, context="FACES")
            bm.to_mesh(o.data)
            bm.free()


def during(a, b, fn, *args):
    return fn(*args, span=(a, b))


def open_kit(a, arts):
    c = op.closed(es40.build(a, arts, fold=False), "system", "doors")
    m = {x.name: x for x in op.bpy.data.materials}
    m["inside"] = pl.material("inside", "#ffffff", 0.52, tex=f"{a}/es40_inside.png")
    art = arts["es40_inside"]
    patch = {k: art["xt"]["patch"][k] for k in FOLD}
    s = sort(c["system"] + c["doors"])
    openings(s["chassis"])
    new = {
        "chassis": unit.inner(m, art), "fan56": unit.fans_system(m, art), "fan12": unit.fans_pci(m, art), "fan34": unit.fans_supply(m, art),
        "cpu0": brd.cpu_card(m, art, 0), "cpu1": brd.cpu_card(m, art, 1), "baffles": brd.deflector(m, art, 2) + brd.deflector(m, art, 3),
        "mem_a": brd.memory_board(m, art, 0) + brd.memory_board(m, art, 2), "mem_b": brd.memory_board(m, art, 1) + brd.memory_board(m, art, 3),
        "frame": unit.middle_frame(m, art), "plane": brd.backplane(m, art), "system": brd.system_board(m, art), "media": unit.media_cage(m, art),
        "drives": unit.drive_cage(m, art), "ocp": unit.panel_back(m, art), **{f"psu{i}": unit.supply_body(m, art, i) for i in range(3)},
    }  # fmt: skip
    for obs in new.values():
        place(obs, es40.AT)
    # the mouth of the CD-ROM drive is open in the closed model; here its drive has a dark front behind the tray
    s["media"] += place([geo.box("traygap", (134, 0.6, 23), (107.6, -33.2, 597.3), m["dark"], 0)], es40.AT)
    parts, mv, y0 = [], op.move, es40.AT[1]

    def add(pid, name, objs, motions, note="", **kw):
        cbm.swatch(objs, patch, m["inside"])
        parts.append(op.Part(pid, name, objs, motions, note=note, **kw))

    def get(k):
        return s.get(k, []) + new.get(k, [])

    turn = lambda step, x, y, deg, a, b: during(a, b, op.hinge, step, (x, y + y0, 0), (0, 0, 1), deg)  # noqa: E731
    big, mid = (768, 768), (512, 512)
    add(
        "chassis",
        "Cabinet and chassis",
        get("chassis"),
        [],
        "The system box fills the upper half. A second shelf of disks hangs below it.",
        ao=(2048, 2048),
    )
    add("panel_door_upper", "Upper front door", c["panel_door_upper"], [turn(1, -254, -2, -110, 0, 1)],
        "The little door inside it gives access to the controls without a key.", ao=big)  # fmt: skip
    add("panel_door_lower", "Lower front door", c["panel_door_lower"], [turn(1, -254, -2, -110, 0, 1)], ao=mid, note="It hides the second shelf of disks. Like the upper door it hangs on the left side.")
    add(
        "panel_top",
        "Top panel",
        c["panel_top"],
        [during(0, 0.15, mv, 2, (0, 60, 0)), during(0.15, 0.5, mv, 2, (0, 0, 420)), during(0.45, 0.8, mv, 2, (0, 560, 0))],
        ao=mid,
        note="It slides back and lifts off. The system card cage is under it.",
    )
    add(
        "panel_right",
        "Right side panel",
        c["panel_right"],
        [
            during(0.35, 0.65, mv, 2, (300, 0, 0)),
            during(0.6, 1, mv, 2, (160, 600, 0)),
        ],
        ao=mid,
        note="Behind it are the PCI cards and the fans that cool them.",
    )
    add(
        "panel_fan_cover",
        "Fan cover",
        c["panel_fan_cover"],
        [during(0, 0.4, mv, 3, (0, 0, 260)), during(0.4, 1, mv, 3, (-520, 640, 190))],
        "It comes off first: opening it stops the machine.",
        ao=mid,
    )
    add(
        "panel_card_cover",
        "System card cage cover",
        c["panel_card_cover"],
        [during(0.15, 0.5, mv, 3, (0, 0, 220)), during(0.5, 1, mv, 3, (-470, 400, 60))],
        ao=mid,
        note="Lies over the processors and memory. A quarter-turn screw with a pull ring holds it.",
    )
    add(
        "panel_pci_cover",
        "PCI cover",
        c["panel_pci_cover"],
        [during(0, 0.4, mv, 3, (190, 0, 0)), during(0.4, 1, mv, 3, (200, 520, 0))],
        ao=mid,
        note="Closes the side with the PCI cards. A quarter-turn screw with a pull ring holds it.",
    )
    add("fan_system", "Fans 5 and 6", get("fan56"), [during(0, 0.5, mv, 4, (0, 0, 220)), during(0.5, 1, mv, 4, (-300, -120, 60))],
        "The large main fan cools processors and memory. The small one takes over if it fails.", ao=mid)  # fmt: skip
    add(
        "fan_pci",
        "Fans 1 and 2",
        get("fan12"),
        [during(0, 0.2, op.hinge, 4, (138, 208 + y0, 415), (1, 0, 0), -25), during(0, 0.2, mv, 4, (0, 0, 9)),
         during(0.2, 0.5, mv, 4, (230, 0, 0)), during(0.5, 0.85, mv, 4, (30, -330, 0)),
         during(0.65, 0.85, op.hinge, 4, (138, 208 + y0, 415), (1, 0, 0), 25), during(0.65, 0.85, mv, 4, (0, 0, -9))],
        "They blow over the PCI cards.",
        ao=mid,
    )
    add("fan_supply", "Fans 3 and 4", get("fan34"), [during(0.6, 0.95, mv, 4, (590, 0, 0)), during(0.9, 1, mv, 4, (0, -60, -150))],
        "They slide out on a rail through the PCI side.", ao=mid)  # fmt: skip
    for n, by in ((0, (-560, -330, 20)), (1, (-560, -60, 190))):
        x = brd.lay.slot_x(brd.lay.CPU_SLOTS[n])
        add("ic_cpu" if n == 0 else "ic_cpu_1", f"Processor card {n}", get(f"cpu{n}"),
            [during(0.1 * n, 0.2 + 0.1 * n, mv, 5, (0, 0, 200)), during(0.2 + 0.15 * n, 0.45 + 0.15 * n, mv, 5, by), turn(5, x, 328, -62, 0.25 + 0.15 * n, 0.45 + 0.15 * n)],
            "Alpha 21264 under the large heat sink, with 4 MB of cache beside it." if n == 0 else "The machine takes one to four of these.", ao=big)  # fmt: skip
    add("air_deflectors", "Air deflectors", get("baffles"), [during(0.25, 0.45, mv, 5, (0, 0, 200)), during(0.5, 0.75, mv, 5, (-520, 260, 60))],
        "They stand in for missing processors, so that the air still goes where it should.", ao=mid)  # fmt: skip
    add("ram_1", "Memory motherboards 0 and 2", get("mem_a"), [during(0.55, 0.75, mv, 5, (0, 0, 200)), during(0.75, 1, mv, 5, (-30, -120, 330)), turn(5, -160, 575, -50, 0.75, 1)],
        "Each holds up to eight DIMMs. Here two of the four memory sets are fitted.", ao=big)  # fmt: skip
    add("ram_2", "Memory motherboards 1 and 3", get("mem_b"), [during(0.5, 0.7, mv, 5, (0, 0, 200)), during(0.7, 1, mv, 5, (330, -120, 330)), turn(5, -44, 575, -50, 0.75, 1)],
        "One set of four DIMMs is spread over two motherboards.", ao=big)  # fmt: skip
    add(
        "bracket_psu",
        "Power supply bracket",
        get("bracket"),
        [
            during(0, 0.08, mv, 6, (4, 30, 0)),
            during(0.05, 0.25, mv, 6, (0, 60, -560)),
            during(0.2, 0.4, mv, 6, (680, 0, 0)),
            during(0.35, 0.52, mv, 6, (0, -920, 0)),
        ],
        "Three keyhole slots over three screws.",
    )
    for i in range(3):
        add(f"psu_{i + 1}", f"Power supply {i}", get(f"psu{i}"),
            [during(0.5 - 0.2 * i, 0.68 - 0.2 * i, mv, 6, (0, 440, 0)), during(0.66 - 0.2 * i, 0.86 - 0.2 * i, mv, 6, (560 + 22 * i, 0, -402)),
             turn(6, -175.2 + 88.9 * i, 510, 180, 0.68 - 0.2 * i, 0.86 - 0.2 * i), during(0.84 - 0.2 * i, 1 - 0.2 * i, mv, 6, (0, -840, 0))],
            ("One is enough for two processors and one disk cage.", "They share the load between them.", "The third is the spare: one can fail while the machine runs.")[i], ao=mid)  # fmt: skip
    add(
        "control_panel",
        "Control panel",
        get("ocp"),
        [during(0, 0.5, mv, 7, (0, -170, 0)), during(0.5, 1, mv, 7, (-10, -40, 40))],
        "Three buttons and a display of 16 characters.",
        ao=mid,
    )
    add(
        "drive_media",
        "Removable media cage",
        get("media"),
        [during(0.1, 0.6, mv, 7, (0, -240, 0)), during(0.6, 1, mv, 7, (40, -90, 0))],
        "Diskette drive and CD-ROM drive, with two free places between them.",
        ao=mid,
    )
    add(
        "drive_disks",
        "Disk cage",
        get("drives"),
        [during(0.1, 0.6, mv, 7, (0, -240, 0)), during(0.6, 1, mv, 7, (-30, -90, -110))],
        "Four disks that can be changed while the machine runs.",
        ao=mid,
    )
    add(
        "bracket_middle",
        "Middle support bracket",
        get("frame"),
        [during(0, 0.4, mv, 8, (0, 0, 190)), during(0.4, 1, mv, 8, (470, -60, 150))],
        "It guides the inner edges of processors and memory.",
        ao=mid,
    )
    # it is taller than the side opening: its foot goes out first, then it leans through under the shoulder
    lean = lambda deg, a, b: during(a, b, op.hinge, 8, (70, 0, 404), (0, 1, 0), deg)  # noqa: E731
    add("backplane", "PCI backplane", get("plane"), [lean(-32, 0.1, 0.35), during(0.1, 0.35, mv, 8, (171, 0, 14)), during(0.35, 0.65, mv, 8, (167, 0, -45)), lean(32, 0.65, 0.85),
         during(0.65, 1, mv, 8, (52, -60, 31)), turn(8, 56, 520, -30, 0.7, 1)],
        "Ten 64-bit PCI slots on two buses.", ao=big)  # fmt: skip
    roll = lambda deg, a, b: during(a, b, op.hinge, 9, (-78, 0, 579), (0, 1, 0), deg)  # noqa: E731
    # left out of the connector's window in the wall, forward from under the rear card guides, then tilted and lifted
    add("mainboard", "System board", get("system"),
        [during(0, 0.09, mv, 9, (-11.4, 0, 0)), during(0.09, 0.2, mv, 9, (0, -21, 0)), roll(-34, 0.2, 0.38), during(0.2, 0.38, mv, 9, (10, 0, 84)),
         during(0.38, 0.75, mv, 9, (0, 0, 190)), roll(34, 0.76, 0.88), during(0.75, 1, mv, 9, (21.4, 81, 96)), during(0.8, 1, op.hinge, 9, (0, 150, 579), (1, 0, 0), 38)],
        "A crossbar switch: every processor has a path of its own to memory and PCI.", ao=big)  # fmt: skip
    return {"parts": parts, "steps": STEPS, "replaces": ["system", "doors"], "at": (0, 0, 0)}
