"""The Alto display that comes apart: parts, order and motions. Case frame, laid back with the case.
How it comes apart, and what is not proven, is in sources.md, "Inside the display"."""

import math

import geo
import openable as op
import pipeline as pl
from machines import place
from machines.alto import cabinet as alto_cabinet, model as alto
from machines.alto import display as ad
from machines.alto import display_inside as di
from machines.ks10_racks.cards import kit_part

STEPS = [
    "Undo three screws and take off the rear cover",
    "Unplug the circuit board and the high voltage lead",
    "Take the circuit board out with its holder",
    "Take out the high voltage parts",
    "Pull off the tube socket and the deflection coil",
    "Take out the power supply",
    "Take out the black mask and slide the picture tube forwards",
    "Take off the front frame and lift the metal frame off its foot",
]
C, S = math.cos(math.radians(ad.TILT)), math.sin(math.radians(ad.TILT))


def lie(p):
    """A direction of the case frame, in desk axes: the case leans back."""
    x, y, z = p
    return (x, y * C + z * S, z * C - y * S)


def mv(step, by, span=(0, 1)):
    return op.move(step, lie(by), span)


def at(p):
    """A point of the case frame, on the desk."""
    q = lie([a + f - c for a, f, c in zip(p, ad.FRONT, ad.PIVOT, strict=True)])
    return tuple(a + c + d for a, c, d in zip(q, ad.PIVOT, alto.DISP, strict=True))


def end(node, p, out, spread=(0, 0, 0)):
    return op.end(node, at(p), lie(out), lie(spread))


def kit(a, arts):
    m = alto_cabinet.materials(a)
    m["case"] = m["cream"]
    m["coat"] = pl.material("coat", "#161616", 0.5)
    m["gloss"] = pl.material("gloss", "#1a1b1b", 0.16)
    m["inside"] = pl.material("inside", "#ffffff", 0.5, tex=f"{a}/alto_display_inside.png")
    uv, rects = arts["dis_uv"], arts["dis"]

    def lay(*obs):
        return place([ad.lean(o) for o in obs], alto.DISP)

    def part(name, *draw):
        return lay(kit_part(name, uv, rects, m["inside"], *draw))

    glass, edge = place(ad.tube(m), alto.DISP)
    geo.one_surface([glass, edge])
    base = place([*ad.base(m, arts), *ad.badge(m, arts), *ad.neck(m, arts, 50)], alto.DISP)
    joint, cover = ad.cover_parts(m, arts)
    shell = next(o for o in cover if o.name.split(".")[0] == "cover")
    geo.cut(
        shell, [geo.box("s", (128, 236, 90), (0, 142, -216), None, 0)], m["case"]
    )  # way for the foot when it goes back
    roof = next(o for o in cover if o.name.split(".")[0] == "ventroof")  # a solid stand-in in the closed model
    cover.remove(roof)
    op.bpy.data.objects.remove(roof)
    cover.append(geo.prism("ventroof", [(338.3, 78), (340.4, 80), (316, 114), (314, 112)], "x", -107, 107, m["black"]))
    P = op.Part
    parts = [
        P("base", "Foot of the display", base, ao=(1024, 1024), note="It stands over the keyboard. All plugs of the keyboard, the mouse and the display are on its rear."),
        P("panel_cover", "Rear cover", lay(*cover), [op.move(1, (0, 60, 0), (0, 0.12)), op.move(1, (0, 0, 8), (0.1, 0.18)), op.move(1, (0, 340, 0), (0.12, 0.55)), op.move(1, (470, 0, 0), (0.55, 1))], ao=(1024, 1024),
          note="Moulded in one piece, with an air grille high on its back."),
        P("frame", "Metal frame", [*lay(di.bottom(m)), *part("frame", di.frame)], [op.move(8, (0, 0, 105), (0.4, 1))], ao=(512, 512),
          note="Two straps hold the front frame. The black sheet at the side cools a power transistor."),
        P("panel_bezel", "Front frame", [*lay(ad.front(m), joint, *di.bezel_inside(m)), *part("pot", di.pot)], [op.move(8, (0, -50, 0), (0, 0.2)), op.move(8, (0, -98.3, 22.4), (0.18, 0.5)), op.move(8, (0, 0, 105), (0.5, 1))], ao=(1024, 1024),
          note="The slide control inside its edge sets the brightness."),
        P("mask", "Black mask", lay(ad.mask(m)), [mv(7, (0, -150, 0), (0, 0.3)), mv(7, (-420, 0, 0), (0.3, 0.6))], ao=(512, 512), note="Frames the picture in front of the tube."),
        P("crt", "Picture tube", [*lay(di.bulb(m)), edge, *part("tube", di.tube_bits)], [mv(7, (0, -330, 0), (0.45, 1))],
          note="A 15 inch tube standing on end, so that a whole page fits. Its bulb is under vacuum and stores a high voltage."),
        P("screen", "Screen", [glass], [], "crt", note="606 dots across and 808 down, about the size of a sheet of paper."),
        P("mainboard", "Monitor circuit board", part("board", di.board), [mv(3, (0, 150, 0), (0, 0.45)), mv(3, (-290, 0, 0), (0.45, 1))],
          note="It deflects the beam and amplifies the video signal. The blue discs are trimmers for the picture's size and place."),
        P("connector_board", "Edge connector", part("plug", di.edge_plug), [mv(2, (-26, 0, 0), (0, 0.5)), mv(2, (0, 34, -34), (0.5, 1))], "frame", note="It joins the circuit board to the rest of the display."),
        P("connector_anode", "High voltage lead", part("anode", di.anode), [mv(2, (0, 5, 5.5), (0, 0.3)), mv(2, (-20, 0, 0), (0.3, 0.8)), mv(2, (0, 6, 7), (0.8, 1)), mv(4, (0, 60, 160), (0.15, 0.6))],
          note="The red disc insulates the contact on the bulb. It is discharged before it comes off."),
        P("rectifier", "High voltage rectifier", part("rectifier", di.rectifier), [mv(4, (-34, 0, 0), (0.55, 0.65)), mv(4, (0, 60, 90), (0.65, 1))],
          note="In a white insulating tube, away from all metal."),
        P("flyback", "Flyback transformer", part("flyback", di.flyback), [mv(4, (0, 170, 0), (0, 0.4)), mv(4, (-60, 0, 110), (0.4, 1))],
          note="Makes the high voltage for the tube. It is bolted to the cross plate of the frame."),
        P("transformer", "Deflection transformer", part("transformer", di.transformer), [mv(4, (0, 8, 0), (0.4, 0.43)), mv(4, (-28, 0, 0), (0.43, 0.5)), mv(4, (0, 172, 0), (0.5, 0.8)), mv(4, (200, 0, 0), (0.8, 1))], note="Its name is an estimate: no document found says what it does."),
        P("connector_neck", "Tube socket", part("socket", di.socket), [mv(5, (0, 26, 0), (0, 0.2)), mv(5, (-120, 90, -60), (0.2, 0.5))], note="Sits on the pins at the end of the tube and feeds its electron gun."),
        P("yoke", "Deflection coil", part("yoke", di.yoke), [mv(5, (0, 230, 0), (0.4, 1))],
          note="Two red windings and two under them steer the beam across and down."),
        P("psu", "Power supply", part("supply", di.supply), [mv(6, (240, 0, 0), (0, 1))], note="Mains transformer, one large capacitor and the fuse."),
    ]  # fmt: skip
    sx, sy, sz = di.splice()
    _, ty, tz = di.TUBE
    fx, fy, fz = di.FLY
    zf = di.floor(300)
    cables = [
        {"wires": ["#222223"], "r": 4.6, "a": end("rectifier", (9, ty, tz), (-1, 0, 0)), "b": end("connector_anode", (sx - 1, sy + 2, sz + 1), (0.8, 0.3, 0.3))},
        {"wires": ["#222223"], "r": 4.4, "a": end("connector_anode", (sx - 8, sy + 12, sz - 5), (-0.3, 0.9, -0.3)), "b": end("flyback", (fx, fy - 34, fz + 8), (0, -1, 0.2))},
        {"wires": ["#d06a2c", "#d4b62e", "#dcd8cc", "#8a8c8c", "#b02a2e", "#2a7a44"], "r": 1.1, "a": end("connector_board", (-di.BX - 15, di.BY - 12, -112), (0, -0.5, -0.8), (0, 2.4, 0)),
         "b": end("frame", (-di.X + 16, 306, zf + 16), (0, 0.6, 0.8), (2.4, 0, 0))},
        {"wires": ["#b02a2e", "#d06a2c", "#dcd8cc", "#d4b62e", "#1d1d1f"], "r": 1.0, "a": end("connector_neck", (-14, 314, -23), (-0.5, 0, -1), (1.8, 0, 0)),
         "b": end("frame", (-di.X + 28, 300, zf + 8), (0.4, 0, 1), (2.4, 0, 0))},
        {"wires": ["#d4b62e", "#2a7a44", "#1d1d1f", "#dcd8cc", "#3c5ca0"], "r": 1.2, "a": end("psu", (di.SX + 15, di.SY[1] + 9, di.SZ[1] - 52), (-0.4, 0.1, -1), (2.4, 0, 0)),
         "b": end("frame", (26, 292, di.floor(292) + 3), (0.4, -0.2, 1), (2.6, 0, 0))},
    ]  # fmt: skip
    return {"parts": parts, "steps": STEPS, "replaces": ["display", "screen"], "at": (0, 0, 0), "cables": cables}
