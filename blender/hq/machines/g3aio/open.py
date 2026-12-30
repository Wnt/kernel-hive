"""Power Macintosh G3 All-in-One taken apart. The closed model gives the case, the ports, the front and the leads; this file adds what is
inside. Order of the steps: Apple's service manual for this model, "Take Apart". Sources, sizes, estimates: sources.md, "Inside"."""

import geo
import openable as op
import pipeline as pl
from commodore import swatch
from machines.g3aio import front as g3aio_front, rear as g3aio_rear
from machines.g3aio import inboard as brd
from machines.g3aio import inframe as frm
from machines.g3aio import intube as tub
from machines.g3aio import layout as lay

STEPS = ["Unplug the cords", "Loosen the four rear screws and slide the chassis carrier out", "Unhook the front door and pull it off", "Move the housing back and lift it off",
         "Lift off the metal shield", "Take off the bezel of the picture tube", "Take out the video board, the power supply and the analog board",
         "Take out the picture tube, the front panel board and the speakers", "Take the drives out of the chassis carrier", "Take off the rear door and lift out the logic board"]  # fmt: skip
AT = (0, -110, 0)
FRONT = {
    "front": ("jackrim", "jackcontact", "lamppower", "rocker"),
    "cd": ("lampcd", "ejectkey"),
}
SYSTEM = {
    "crt": ("tube_edge",),
    "supply": ("inlet", "blade", "switch"),
    "base": (
        "tub",
        "base",
        "neck",
        "pad",
    ),
    "bezel": ("bezel", "frame", "gasket", "d_apple", "d_mic", "mic"),
}
CARRIER = {
    "ports": ("dshell", "dface", "dpost", "dplate", "dscrew", "dsub", "mdring", "mdface", "rj"),
    "card": ("cardplate", "p_cardface", "cardface", "rca", "ajack", "ahole", "jack"),
}


def open_art(a):
    from machines.g3aio import inart

    return {"in": inart.artwork(a)}


def materials(a):
    import bpy

    m = {mat.name: mat for mat in bpy.data.materials}
    return m | {
        "inside": pl.material("inside", "#ffffff", 0.5, tex=f"{a}/g3_inside.png"),
        "perf": pl.material("perf", "#ffffff", 0.42, 0.55, tex=f"{a}/g3_perf.png"),
        "zinc": pl.material("zinc", "#a2a8aa", 0.5, 0.5),
        "alu": pl.material("alu", "#c3c7ca", 0.36, 0.75),
        "chrome": pl.material("chrome", "#cfd2d3", 0.24, 0.9),
        "frame": pl.material("frame", "#d8d4c8", 0.55, normal=0.12, grain=a),
        "ivory": pl.material("ivory", "#cdc7b0", 0.55, normal=0.12, grain=a),
        **{
            n: pl.material(n, "#26272a", 0.6) for n in ("blackplastic", "dag", "cone", "foam")
        },  # their colours lie in g3_inside.png
    }


def centre(o):
    q = [o.matrix_world @ geo.Vector(c) for c in o.bound_box]
    return sum(q, geo.Vector()) / 8


def sort(objs, table, rest):
    """Objects of the closed model by the real part they belong to; what no name matches goes to `rest`."""
    out = {k: [] for k in (*table, rest)}
    for o in objs:
        out[next((k for k, names in table.items() if o.name.startswith(names)), rest)].append(o)
    return out


def bowl_floor(bowl, m):
    """Give the mains recess a floor with an opening, through which the inlet and the switch of the power supply look out."""
    import bmesh

    low = min(v.co.y for v in bowl.data.vertices)
    bm = bmesh.new()
    bm.from_mesh(bowl.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if max(v.co.y for v in f.verts) - low < 0.05], context="FACES")
    bm.to_mesh(bowl.data)
    bm.free()
    y = g3aio_rear.WELL
    ob = geo.prism("bowlfloor", g3aio_rear.spoon(0.24), "y", y - 0.8, y, m["glow"])
    geo.cut(ob, [geo.box("c", (30.4, 9, 62.4), (g3aio_rear.INLET[0], y, 306.8), None, 0)], m["glow"])
    return ob


def open_tub(tub, m):
    """Take out the rear wall of the tub between the two lower screws: it goes with the carrier. Returns what stays on either side."""
    import bmesh
    import bpy

    bm = bmesh.new()
    bm.from_mesh(tub.data)
    far = max(v.co.y for v in bm.verts) - 6.5
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if min(v.co.y for v in f.verts) > far], context="FACES")
    bm.to_mesh(tub.data)
    bm.free()

    def on(x, z):
        return (x, AT[1] + 436.0 - 6.0 * (z - 67.0) / 31.5, z)

    vs = [
        on(*q)
        for q in ((-124, 67), (124, 67), (150, 98.5), (119, 98.5), (119, 70), (-119, 70), (-119, 98.5), (-150, 98.5))
    ]
    me = bpy.data.meshes.new("tubrear")
    me.from_pydata(vs, [], [(1, 0, 5, 4), (2, 1, 4, 3), (0, 7, 6, 5)])
    me.materials.append(m["base"])
    ob = bpy.data.objects.new("tubrear", me)
    bpy.context.collection.objects.link(ob)
    return ob


def open_sheet(ob, m):
    """Real openings for the ports in the rear sheet, so that it can be drawn off over them."""
    y = AT[1] + g3aio_rear.SEAT
    cuts = []
    for n, w, h in (("scsi", 56, 13.6), ("video", 42, 13.6), ("adb", 16, 16), ("ether", 17.6, 16.8)):
        x, z = g3aio_rear.PORTS[n]
        cuts.append(geo.box("c", (w, 9, h), (x, y, z - h / 2), None, 0))
    x, _z = g3aio_rear.PORTS["printer"]
    cuts.append(geo.box("c", (16, 9, 30), (x, y, 126), None, 0))  # the two serial ports stand one above the other
    x0, z0, w, h = g3aio_rear.CARD
    cuts.append(geo.box("c", (w + 0.8, 9, h + 0.8), (x0 - w / 2, y, z0 - h - 0.4), None, 0))
    for q in cuts:  # some of them meet
        geo.cut(ob, [q], m["plate"])


def leads(objs):
    """Cords by the end they serve: mains, keyboard lead on the desk, its rise to the port, mouse."""
    out = {"mains": [], "keyboard": [], "rise": [], "mouse": []}
    for o in objs:
        n, c = o.name.split(".")[0], centre(o)
        rear = c.y > AT[1] + 400
        key = (
            "keyboard"
            if n == "bus"
            else "rise"
            if n == "busrise" or (rear and c.x < 90)
            else "mains"
            if rear
            else "mouse"
            if c.x > 100
            else "keyboard"
        )
        out[key].append(o)
    return out


def open_kit(a, arts):
    from machines.g3aio import model as g3aio

    c = op.closed(g3aio.build(a, arts), "system", "cables")
    m = materials(a)
    was = sort(c["system"], SYSTEM, "housing")
    front = sort(c["panel_door"], FRONT, "door")
    rear = sort(c["panel_carrier"], CARRIER, "door")
    for o in [o for o in rear["ports"] if centre(o).z > 165]:  # S-video, on the card
        rear["ports"].remove(o)
        rear["card"].append(o)
    cord = leads(c["cables"])
    for o in was["housing"]:
        if o.name.startswith("bowl"):
            well = [bowl_floor(o, m)]
    for o in rear["door"]:
        if o.name.startswith("csheet"):
            open_sheet(o, m)
    for k, v in (was | {"door ": front["door"], "rear ": rear["door"]}).items():
        print("[hq] g3aio", k, *sorted({o.name.split(".")[0] for o in v}), flush=True)
    for o in [
        o for o in was["bezel"] if o.name.startswith("d_apple") and abs(centre(o).x) > 120
    ]:  # the large marks of the sides
        was["bezel"].remove(o)
        was["housing"].append(o)
    screws = [o for o in was["housing"] if o.name.startswith(("screw", "d_cross"))]
    was["housing"] = [o for o in was["housing"] if o not in screws]
    was["base"].append(open_tub(next(o for o in was["base"] if o.name.startswith("tub")), m))
    for o in (*screws, *front["front"]):  # one metal fewer in these parts: a draw each
        for i, q in enumerate(o.data.materials):
            if q == m["steel"]:
                o.data.materials[i] = m["zinc"]
    parts = []
    dull = {n: arts["in"]["xt"]["patch"][n] for n in ("blackplastic", "dag", "cone", "foam")}
    mv = op.move

    def add(pid, name, new, motions, note="", old=(), **kw):
        swatch(new, arts["swatch"], m["plate"])
        swatch(new, dull, m["inside"])
        for o in new:  # the insides are made in the computer's own frame
            geo.move(o, AT)
        parts.append(op.Part(pid, name, [*old, *new], motions, note=note, **kw))

    add("base", "Base", [], [], "The computer tilts and turns on this foot.", was["base"], ao=(1024, 1024))
    add(
        "chassis",
        "Main chassis",
        frm.chassis(m, arts),
        [],
        "Pierced sheet steel. The tube electronics sit on its deck, the carrier slides in below.",
        ao=(1024, 1024),
    )
    add("housing", "Housing", well, [mv(4, (0, 390, 0), (0, 0.35)), mv(4, (0, 0, 300), (0.35, 0.5)), mv(4, (-510, 0, 0), (0.5, 0.75)), mv(4, (0, -390, 0), (0.75, 0.93)), mv(4, (0, 0, -354), (0.9, 1))],
        "Solid sides, and a top and rear of milky plastic that light shines through.", was["housing"], ao=(2048, 1024))  # fmt: skip
    add("panel_door", "Front door", [], [mv(3, (0, -130, 0), (0, 0.3)), mv(3, (-510, 0, 0), (0.3, 0.8)), mv(3, (0, -60, -54), (0.8, 1))],
        "It hooks into the lower edge of the case and covers the drives and the speakers.", front["door"], ao=(1024, 1024))  # fmt: skip
    add("bezel", "Tube bezel", tub.microphone(m, arts), [mv(6, (0, -120, 0), (0, 0.25)), mv(6, (-510, 0, 0), (0.25, 0.75)), mv(6, (0, 25, -195), (0.75, 1))],
        "The microphone sits behind the small slot at the top.", was["bezel"], ao=(1024, 1024))  # fmt: skip
    add(
        "shield",
        "Metal shield",
        frm.shield(m, arts),
        [mv(5, (0, 12, 0), (0, 0.1)), mv(5, (0, 0, 250), (0.1, 1))],
        "Keeps the radio noise of the tube electronics inside.",
        ao=(1024, 512),
    )
    add(
        "crt",
        "Picture tube",
        tub.tube(m, arts),
        [mv(8, (0, -110, 0))],
        "15 inches, 13.8 inches of it visible. The copper coils of the yoke steer the beam.",
        was["crt"],
        ao=(1024, 1024),
    )
    parts.append(op.Part("screen", "Picture", c["screen"], [], parent="crt", note="Mac OS 8 at 800 by 600 pixels."))
    add(
        "video_board",
        "Video board",
        tub.video_box(m, arts),
        [mv(7, (0, 0, 10), (0, 0.1)), mv(7, (0, 80, 0), (0.1, 0.5))],
        "It plugs onto the neck of the tube. A tin box shields it.",
        ao=(512, 512),
    )
    add(
        "analog_board",
        "Analog board",
        tub.analog_board(m, arts),
        [mv(7, (0, 0, 10), (0.4, 0.5)), mv(7, (-95, 0, 0), (0.5, 1))],
        "Makes the high voltage of the tube and moves the beam.",
        ao=(1024, 512),
    )
    add(
        "psu",
        "Power supply",
        tub.supply(m, arts, []),
        [mv(7, (0, 0, 10), (0.4, 0.5)), mv(7, (90, 0, 0), (0.5, 1))],
        "Feeds both the computer and the monitor.",
        was["supply"],
        ao=(1024, 512),
    )
    for s, pid, name in ((-1, "speaker_left", "Left speaker"), (1, "speaker_right", "Right speaker")):
        add(
            pid,
            name,
            tub.speaker(m, arts, s),
            [mv(8, (0, -110, 0), (0.3, 0.7)), mv(8, (s * 40, 0, 0), (0.7, 1))],
            "An oval driver in a closed box.",
            ao=(512, 512),
        )
    add(
        "front_board",
        "Front panel board",
        tub.front_board(m, arts, []),
        [mv(8, (0, -90, 0), (0.2, 0.8))],
        "Two headphone sockets, the volume rocker and the power light.",
        front["front"],
        ao=(512, 256),
    )

    add("carrier", "Chassis carrier", frm.carrier(m, arts), [mv(2, (0, 440, 0), (0, 0.4)), mv(2, (450, 0, 0), (0.4, 0.75)), mv(2, (0, -414, -66), (0.75, 1))],
        "The logic board and all the drives slide out of the rear together.", screws, ao=(1024, 1024))  # fmt: skip
    add(
        "rear_door",
        "Rear door",
        [],
        [mv(10, (0, 130, 0), (0, 0.3))],
        "Covers of the three PCI slots, and openings for the ports.",
        rear["door"],
        parent="carrier",
        ao=(1024, 512),
    )
    own = [*front["cd"]]
    body, tray = frm.cd_drive(m, arts, [])
    add(
        "drive_cd",
        "CD-ROM drive",
        [*body, *tray],
        [mv(9, (0, -200, 0), (0, 0.4))],
        "24-speed drive on the ATA bus.",
        own,
        parent="carrier",
        ao=(512, 512),
    )
    add(
        "drive_zip",
        "Zip drive",
        frm.zip_drive(m, arts),
        [mv(9, (0, -200, 0), (0, 0.4)), mv(9, (0, 0, 60), (0.4, 0.6))],
        "An option: cartridges of 100 MB.",
        parent="carrier",
        ao=(512, 512),
    )
    add(
        "drive_floppy",
        "Floppy drive",
        frm.floppy_drive(m, arts),
        [mv(9, (0, -200, 0), (0, 0.4)), mv(9, (0, 0, 60), (0.4, 0.6))],
        "1.4 MB diskettes. This was one of the last Macs with a floppy drive.",
        parent="carrier",
        ao=(512, 512),
    )
    add(
        "drive_disk",
        "Hard disk",
        frm.hard_disk(m, arts),
        [mv(9, (214, 0, 0), (0.3, 0.9))],
        "4 GB, under the logic board.",
        parent="carrier",
        ao=(512, 512),
    )
    add(
        "bracket",
        "Cable bracket",
        frm.bracket(m, arts),
        [mv(9, (0, 0, 370), (0.4, 1))],
        "Holds down the ribbon cables of the drives.",
        parent="carrier",
    )
    mid = (lay.X - lay.W / 2, AT[1] + lay.Y - lay.H / 2, lay.Z)
    add("mainboard", "Logic board", brd.logic_board(m, arts), [mv(10, (0, 0, 205), (0.3, 0.6)), op.hinge(10, mid, (1, 0, 0), 38, (0.6, 0.75))],
        "Three PCI slots, and an ATI Rage Pro graphics chip on the board.", rear["ports"], parent="carrier", ao=(1024, 1024))  # fmt: skip
    add(
        "av_card",
        "Audio and video card",
        brd.av_card(m, arts),
        [mv(10, (0, 0, 60), (0.75, 1))],
        "Sound and video in and out, in a slot of its own.",
        rear["card"],
        parent="mainboard",
        ao=(512, 512),
    )
    add(
        "heatsink",
        "Heat sink",
        brd.heat_sink(m, arts),
        [mv(10, (0, 0, 75), (0.75, 1))],
        "A spring clip presses it onto the processor.",
        parent="mainboard",
        ao=(512, 512),
    )
    add(
        "cpu",
        "PowerPC G3 processor",
        brd.processor(m, arts),
        [mv(10, (0, 0, 35), (0.75, 1))],
        "266 MHz, on a small board with its own cache memory.",
        parent="mainboard",
    )
    add(
        "memory",
        "Memory",
        brd.memory(m, arts),
        [mv(10, (0, 0, 40), (0.75, 1))],
        "Two memory modules and one with the ROM.",
        parent="mainboard",
    )

    add(
        "cable_mains",
        "Power cord",
        [],
        [mv(1, (0, 70, 0), (0, 0.4)), mv(1, (-420, 0, 0), (0.4, 1))],
        "Feeds the computer and its monitor from one socket.",
        cord["mains"],
    )
    add(
        "cable_keyboard",
        "Keyboard and mouse leads",
        [],
        [],
        "One bus serves both: the mouse plugs into the keyboard.",
        [*cord["keyboard"], *cord["mouse"]],
    )
    joint = max(v.co.y for o in cord["rise"] if o.name.startswith("busrise") for v in o.data.vertices)
    hinge = (g3aio_rear.PORTS["adb"][0], joint, 3.0)
    add(
        "cable_adb",
        "Plug of the keyboard lead",
        [],
        [mv(1, (0, 24, 0), (0, 0.3)), op.hinge(1, hinge, (1, 0, 0), -106, (0.3, 1)), mv(1, (0, -24, 0), (0.6, 1))],
        "Apple Desktop Bus, a round plug with four pins.",
        cord["rise"],
        parent="cable_keyboard",
    )
    y = AT[1]
    loose = [
        {
            "wires": ["#b02024"],
            "r": 1.7,
            "reach": [22, 22],
            "a": op.end("crt", (-20, y + 114, 404), (-1, 0.5, 0.1), (0, 0, 0)),
            "b": op.end("analog_board", (-117, y + 270, 393), (0.5, -0.6, 0.6), (0, 0, 0)),
        },
        {
            "wires": ["#8f9298"] * 5,
            "r": 0.8,
            "reach": [8, 48],
            "a": op.end("video_board", (-57, y + 360, 300), (-1, 0, 0.4), (0, 0, 9)),
            "b": op.end("analog_board", (-129, y + 339, 297), (1, 0, 0), (0, 0, 3)),
        },
        {
            "wires": ["#c03030", "#26262a", "#3a5fb0", "#d8b23a"],
            "r": 0.9,
            "a": op.end("crt", (-46, y + 212, 296), (-1, 0.1, 0), (0, 0, 9)),
            "b": op.end("analog_board", (-130, y + 318, 288), (1, 0, 0), (0, 9, 0)),
        },
    ]
    return {"parts": parts, "steps": STEPS, "replaces": ["system", "cables"], "at": (0, 0, 0), "cables": loose}


__all__ = ["g3aio_front", "open_art", "open_kit"]
