"""The IBM 3830-2 as separate parts with their motions. Doors, gate and power boxes swing as the plan and the maintenance library draw them;
the order, and the way of the loose parts, are ours. Nothing goes to the left, where the next machine stands."""

import bpy
import openable as op
from machines import ctl_ibm3830_case as case
from machines import ctl_ibm3830_front as front
from machines import ctl_ibm3830_gate as gate
from machines import ctl_ibm3830_inside as inside
from machines.ctl_ibm3830 import BOX_AT, LID_AT
from machines.ctl_ibm3830_layout import BULK_Z, CARD, ONE, Kit
from machines.ibm7094_kit import print_material
from machines.vt100_open import share

STEPS = (
    "Open the front doors",
    "Open the rear doors",
    "Open the right end cover",
    "Open the power boxes",
    "Take the inner front covers off",
    "Slide one regulator out",
    "Fold the rectifiers down",
    "Draw the filter capacitors out",
    "Lift the top cover",
    "Swing the logic gate out",
    "Take one logic card out",
    "Open the diskette drive",
)


def kit(a, arts, closed):
    s = {}
    for o in closed["ctl"]:
        s.setdefault(o["part"], []).append(o)
    for n in ("front", "door_gate"):
        for o in s.pop(n):
            bpy.data.objects.remove(o)
    art, gm = arts["in"], print_material(a, "ctl_ibm3830_in")
    shut = print_material(a, "ctl_ibm3830")

    def make(name, *draws, both=False):
        k = Kit(arts if both else art, shut if both else gm)
        for d in draws:
            d(k)
        return [k.out(name)]

    bay = make("front", lambda k: front.fixed(k, (ONE,), True), front.ends, inside.depths, inside.fans)
    unit = make("regulator", lambda k: front.regulator(k, ONE, False))
    plug = make("plug", lambda k: inside.lone_plug(k, ONE))
    sinks = make("sinks", lambda k: front.sink_plate(k, "one"), inside.sinks)
    bank = make("bank", inside.bank)
    body, lamps = gate.gate(arts, shut, CARD, True)
    logic = make("logic_card", inside.lone_card)
    share([o for d in s.values() for o in d] + body + lamps, [*bay, *unit, *plug, *sinks, *bank, *logic])
    P, mv = op.Part, op.move
    Z, X = (0, 0, 1), (1, 0, 0)
    big, mid, small = (1024, 1024), (512, 512), (256, 256)

    def swing(n, step, at=None, deg=None, span=(0, 1)):
        return op.hinge(step, at or case.pivot(n), Z, deg if deg is not None else case.DOORS[n][2], span)

    parts = [
        P("frame", "Frame", s["frame"], ao=big, note="Welded square tube on four casters. Threaded feet take the weight once the unit stands in its place."),
        P("end_left", "Cover of the left end", s["end_left"], ao=mid, note="It stays on. In a machine room the next unit may stand right against it."),
        P("door_front_left", "Front door, left", s["door_front_left"], [swing("door_front_left", 1, span=(0, 0.6))], ao=mid, note="The louvres at its foot let the cooling air in. Customers chose the colour of the doors."),
        P("door_front_right", "Front door, right", s["door_front_right"], [swing("door_front_right", 1, span=(0.25, 1))], ao=mid, note="Behind it are the power supplies. The logic is reached from the rear."),
        P("door_rear_left", "Rear door, left as seen from the rear", s["door_rear_left"], [swing("door_rear_left", 2, span=(0, 0.6))], ao=mid, note="Behind it are the diskette drive and the cables to the processor."),
        P("door_rear_right", "Rear door, right as seen from the rear", s["door_rear_right"], [swing("door_rear_right", 2, span=(0.25, 1))], ao=mid, note="Behind it hangs the logic gate."),
        P("door_end_right", "Cover of the right end", s["door_end_right"], [swing("", 3, case.pivot("door_end_right"), 90)], ao=mid, note="IBM asked for 36 inches of free floor here. The operator's switches are behind it."),
        P("sequence_box", "Power sequence box", s["sequence_box"], ao=mid, note="Its relays switch the voltages on in a fixed order. Three lamps at its rear edge tell of a power failure or of too much heat."),
        P("door_sequence", "Cover of the power sequence box", s["door_sequence"], [swing("", 4, BOX_AT, 88, (0, 0.8))], ao=small, note="It has a notch for the operator's panel."),
        P("operator", "Operator's panel", s["operator"], ao=mid, note="A usage meter, one switch for each of the four channels, and the power keys. With these switches the unit was taken away from one computer and given to another."),
        P("control_box", "Power control box", s["control_box"], ao=mid, note="Mains breaker CB2, contactor K8 and the breakers of the single circuits, placed as in IBM's figure."),
        P("door_control", "Cover of the power control box", s["door_control"], [swing("", 4, BOX_AT, 88, (0.2, 1))], ao=small, note="The levers of the mains breaker reach through it."),
        P("low", "Line filter and service outlet", s["low"], ao=mid, note="The filter keeps radio noise out of the mains. The transformer beside it feeds the outlet for the service engineer's instruments."),
        P("front", "Power supplies", bay, ao=big, note="Two bulk supplies below make raw direct voltage; regulators above make steady voltages from it. The names on the parts are IBM's."),
        P("bay_cover", "Cover of the regulators", s["bay_cover"], [mv(5, (0, -780, 0), (0, 0.35)), mv(5, (-640, 0, 0), (0.35, 0.6)), mv(5, (0, 0, -748), (0.6, 0.85))], ao=mid, note="Six screws hold it. It leads the cooling air through the fins of the regulators."),
        P("fan_cover", "Cover of the blowers", s["fan_cover"], [mv(5, (0, -905, 0), (0.1, 0.45)), mv(5, (230, 0, 0), (0.45, 0.65)), mv(5, (0, 0, -1228), (0.65, 1))], ao=mid, note="Two blowers behind it draw air up through the regulators and push it out through the pierced top."),
        P("kick", "Pierced lower cover", s["kick"], [mv(5, (0, -860, 0), (0.2, 0.6)), mv(5, (0, 0, -126), (0.6, 0.8))], ao=mid, note="The bulk supply transformers stand behind it."),
        P("regulator", "Regulator PS5", unit, [mv(6, (0, -380, 0))], ao=mid, note="Power transistors on a finned block turn surplus voltage into heat. It gives -3 and +1.25 volts, the voltages of the logic circuits."),
        P("plug", "Regulator card", plug, [mv(6, (0, -110, 0), (0.5, 1))], parent="regulator", ao=small, note="It compares the voltage with a reference and steers the transistors. The small blue part sets the voltage."),
        P("sinks", "Rectifiers", sinks, [op.hinge(7, (0, front.F0, BULK_Z[0]), X, 90)], ao=mid, note="Eighteen diodes on three heat sinks turn alternating current into direct current."),
        P("bank", "Filter capacitors", bank, [mv(8, (0, -380, 0))], ao=mid, note="They smooth the rectified current. Copper bars join them."),
        P("top", "Top cover", s["top"], [mv(9, (0, 0, 330))], ao=mid, note="Pierced, because the warm air leaves here. Screws hold it to clips on the frame."),
        P("wall", "Rear wall", s["wall"], ao=big, note="Here are the cards that start the motors one after another, resistors in a cage, and the plugs of the cables to the disk drives."),
        P("blowers", "Blowers of the logic gate", s["blowers"], ao=mid, note="They push room air up between the logic cards."),
        P("door_gate", "Logic gate with the CE panel", [*body, *lamps], [swing("", 10, gate.PIVOT, -90)], ao=big,
          note="This is the computer inside the control unit. Its program works for up to 16 or 32 disk drives at a time. The panel with the lamps was for the service engineer and faces inward when the gate is shut."),
        P("logic_card", "Logic card", logic, [mv(11, (0, 120, 0), (0, 0.15)), mv(11, (0, 0, 668), (0.15, 0.4)), mv(11, (1780, 0, 0), (0.4, 0.8)), mv(11, (0, 0, -440), (0.8, 1))], parent="door_gate", ao=small,
          note="It comes from board B1. Each square can holds a few chips. The circuits are of IBM's MST family, as in the System/370."),
        P("file", "Diskette drive 23FD", s["file"], ao=mid, note="One of the first diskette drives. At power on it loaded the control program, and later programs for finding faults. It could only read."),
        P("lid_mpl", "Cover of the diskette drive", s["lid_mpl"], [op.hinge(12, LID_AT, X, -30, (0, 0.2))], ao=small, note="It leans out on its lower edge."),
        P("cartridge", "Diskette", s["cartridge"], [mv(12, (0, 0, 255), (0.2, 0.35)), mv(12, (0, 300, 0), (0.35, 0.5)), mv(12, (0, 0, 290), (0.5, 0.65)), mv(12, (-630, -1450, 0), (0.65, 0.9)), mv(12, (0, 0, -480), (0.9, 1))], ao=small,
          note="An early 8 inch diskette in its cartridge. The disk itself measures 7.5 inches and turned 90 times a minute."),
        P("gate_b", "Channel gate", s["gate_b"], ao=mid, note="Drivers and terminators for the cables to the processor, with a fan of their own."),
        P("tailgate", "Channel connectors", s["tailgate"], ao=mid, note="Room for four channels, a bus and a tag cable in and out for each. Two channels are connected here; how many were in use is our choice."),
    ]  # fmt: skip
    return {"parts": parts, "steps": STEPS, "replaces": ["ctl"], "at": (0, 0, 0)}
