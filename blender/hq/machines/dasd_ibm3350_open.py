"""The Model A2 as separate parts with their motions; its left drive, address 150, is taken fully apart.

The order follows the removal procedures of the maintenance manual (HDA 705 to 730). Where the parts are set down is ours: in one row in front,
on the covers of the Model B2, and the logic gate at the right end of the string, so that all of them are seen from the front.
"""

import openable as op
from machines import dasd_ibm3350_air as air
from machines import dasd_ibm3350_case as case
from machines import dasd_ibm3350_drive as drive
from machines import dasd_ibm3350_gate as gate
from machines import dasd_ibm3350_layout as lay
from machines import dasd_ibm3350_power as power
from machines import ibm7094_kit as kits
from machines.vt100_open import share

STEPS = (
    "Open the lower front covers",
    "Lift the top rear covers off",
    "Open the top front covers",
    "Take the trim panel off and lift out the head disk assembly",
    "Take out the voice coil motor",
    "Take the belt off and lift out the drive motor",
    "Take out the prefilter housing",
    "Take out the AC compartment and draw the DC compartment forward",
    "Take out the hoses, the absolute filter and the blowers",
    "Open the lower rear covers and take out the logic gate",
    "Draw a card",
)
Z = (0, 0, 1)


def path(step, *legs):
    """Moves one after another within one step, each with a share of its time by its length."""
    size = [sum(abs(c) for c in leg) ** 0.6 for leg in legs]
    out, t = [], 0.0
    for leg, s in zip(legs, size, strict=True):
        e = t + s / sum(size)
        out.append(op.move(step, leg, (round(t, 4), round(min(e, 1), 4))))
        t = e
    return out


def late(step, a, b, *legs):
    """The same between the shares a and b of the step."""
    return [{**q, "span": [round(a + (b - a) * v, 4) for v in q["span"]]} for q in path(step, *legs)]


def aside(n, over):
    """A rear cover goes up, over to the B2 and turns its slot to the front; the second one waits above the first."""
    up, a = (288, 620)[n], 0.5 * n
    at = (lay.LEFT[n] + 266.75, 257.5, 1040)  # hinge points are those of the shut machine
    return [
        op.move(2, (0, 0, up), (a, a + 0.12)), op.move(2, (over, 0, 0), (a + 0.12, a + 0.28)),
        op.hinge(2, at, Z, 180, (a + 0.28, a + 0.42)), op.move(2, (0, 0, 284 - up), (a + 0.42, a + 0.5)),
    ]  # fmt: skip


def kit(a, arts, closed):
    sort, near = {}, {}
    for o in closed["a2"]:
        sort.setdefault(o["part"], []).append(o)
        for q in o.data.materials:
            if q:
                near[q.name.split(".")[0]] = q
    art, mat, flat = arts["in"], kits.print_material(a, "dasd_ibm3350_in"), near["dasd_ibm3350_print"]
    c0, c1, x0 = lay.middle(0), lay.middle(1), lay.LEFT[0]
    frame = case.frame(None, arts, flat, x0, "frame_open", bare=True)
    hoses = air.hoses(art, mat)
    new = {
        "base_0": drive.baseplate(art, mat, c0), "base_1": drive.baseplate(art, mat, c1), "vcm": drive.vcm(art, mat, c0), "vcm_1": drive.vcm(art, mat, c1),
        "motor": drive.motor(art, mat, c0), "motor_1": drive.motor(art, mat, c1), "belt": drive.belt(art, mat, c0), "belt_1": drive.belt(art, mat, c1),
        "cables": [*drive.cables(art, mat, c0), *drive.cables(art, mat, c1)], "blowers": air.blowers(art, mat), "filter": air.absolute(art, mat),
        "gate": gate.gate(art, mat), "card": gate.one_card(art, mat), "ce": gate.ce(art, mat), "tail": gate.tailgate(art, mat), "seq": gate.sequence(art, mat),
        "dc": power.dc(art, mat), "ac": power.ac(art, mat),
    }  # fmt: skip
    # the closed DC compartment is a plain block: only its front plate with the filters is kept
    front(sort["dc"])
    share(closed["a2"], [o for obs in new.values() for o in obs])
    mid, big = (512, 512), (1024, 1024)
    P = op.Part
    s, y = lay.PITCH, lay.DOOR
    over = lay.MODULE
    parts = [
        P("frame", "Frame and end cover", [*frame, *sort["end"]], ao=big, note="Two drives, A and B, share one frame with the power supplies and the logic gate. The string is bolted together from such modules."),
        P("door_left", "Lower front cover, left", sort["door_0"], [op.hinge(1, (x0 + 4, y, 485), Z, -96)], ao=mid, note="It opens with a screwdriver under the latch at its inner edge."),
        P("door_right", "Lower front cover, right", sort["door_1"], [op.hinge(1, (x0 + 2 * s - 3, y, 485), Z, 98)], ao=mid, note="The power switches show through its opening."),
        P("b2", "Model B2", closed["b2"], ao=big, note="Two more drives, 152 and 153, with their own power supply. They work under the controller in the Model A2. Up to three B2 units can follow one A2."),
        P("power_panel", "Power panel", sort["power"], note="Enable and Disable for the two control units that can share the string, the Power On light and the power switch. Only the Model A2 has it."),
        P("rear_cover_0", "Top rear cover, drive 150", sort["rear_0"], aside(0, over), ao=mid, note="One screw holds it. It stands here on the covers of the Model B2, turned round."),
        P("rear_cover_1", "Top rear cover, drive 151", sort["rear_1"], aside(1, over), ao=mid, note="Turned round to show its rear. Warm air leaves through the long slot."),
        P("lid_0", "Top front cover, drive 150", sort["lid_0"], [op.hinge(3, (c0, *lay.HINGE), (-1, 0, 0), 94)], ao=mid, note="A moulded cover with a smoked window. The operator panel of the drive rides on it: Ready light, Attention key, switches and the address."),
        P("lid_1", "Top front cover, drive 151", sort["lid_1"], [op.hinge(3, (c1, *lay.HINGE), (-1, 0, 0), 94)], ao=mid, note="The cover of the other drive, whose disks stay in place."),
        P("trim_0", "Trim panel", sort["trim_0"], late(4, 0, 0.5, (0, 0, 64), (0, -150, 0), (8, 0, 0), (0, -488, 0), (0, 0, -908)), note="It closes the gap between the cover and the doors. Two screws hold it."),
        P("trim_1", "Trim panel, drive 151", sort["trim_1"], note="The same panel, in place."),
        P("hda_0", "Head disk assembly", sort["hda_0"], late(4, 0.45, 1, (0, 0, 44), (0, -240, 0), (0, 0, 260), (0, -350, 0), (0, 0, -1194)), ao=mid,
          note="Eight 14-inch disks, the heads and their carriage are sealed under one clear cover. They hold 317.5 million bytes and turn 3600 times a minute. A faulty assembly was changed as a whole."),
        P("hda_1", "Head disk assembly, drive 151", sort["hda_1"], ao=mid, note="The same assembly in its working place."),
        P("base_0", "Baseplate, drive 150", new["base_0"], ao=mid, note="A cast trough on four rubber mounts. The disks sit in front, the voice coil motor behind and the drive motor in the opening at the front."),
        P("base_1", "Baseplate, drive 151", new["base_1"], ao=mid, note="The same casting under the other drive."),
        P("vcm_0", "Voice coil motor", new["vcm"], path(5, (0, 0, 40), (0, -775, 0), (215 - c0, 0, 0), (0, -189, 0), (0, 0, -927)), ao=mid,
          note="It works like a loudspeaker: current in a coil moves the heads in the field of this magnet. It weighs more than 34 kilograms, says the manual."),
        P("vcm_1", "Voice coil motor, drive 151", new["vcm_1"], ao=mid, note="The magnet of the other drive, behind its disks."),
        P("belt_0", "Drive belt", new["belt"], late(6, 0, 0.45, (0, 0, 220), (0, -480, 0), (440 - c0, 0, 0), (0, -236, 0), (0, 0, -1115)), note="A flat belt from the motor to the pulley under the disks."),
        P("motor_0", "Drive motor and brake", new["motor"], late(6, 0.4, 1, (0, 0, 330), (0, -330, 0), (440 - c0, 0, 0), (0, -40, 0), (0, 0, -938)), ao=mid,
          note="It runs all the time while the drive is started. The electric brake at its foot stops the disks in 8 to 14 seconds."),
        P("motor_1", "Drive motor, drive 151", [*new["motor_1"], *new["belt_1"]], ao=mid, note="The other motor with its belt on."),
        P("cables", "Drive cables", new["cables"], note="Two cables for the heads and one for the voice coil motor lead from each drive to the gate and the power amplifiers."),
        P("prefilter", "Prefilter housing", sort["prefilter"], path(7, (0, -140, 0), (0, 0, 830), (0, -50, 0), (1610, 0, 0), (0, -80, 0), (0, 0, -932)), ao=mid, note="Room air enters here. The filter slides out to the right."),
        P("ac", "AC compartment", new["ac"], late(8, 0, 0.6, (0, 0, -26), (0, -690, 0), (0, 0, -502)), ao=mid, note="Contactor, circuit breakers and relays that start the motors one after another. Its cover is left out here."),
        P("dc", "DC compartment", [*sort["dc"], *new["dc"]], late(8, 0.6, 1, (0, -270, 0)), ao=big, note="Capacitors, transformers and regulators, and the power amplifiers that drive the voice coils. Two filters in front."),
        P("hose_0", "Air hose, drive 150", hoses[0], late(9, 0.18, 0.35, (0, 0, 250), (0, -620, 0), (2124, 0, 0), (0, -260, 0), (0, 0, -927)), ao=mid, note="Clean air flows into the head disk assembly all the time, so that dust stays out."),
        P("hose_1", "Air hose, drive 151", hoses[1], late(9, 0, 0.18, (0, 8, 0), (0, 0, 425), (0, -628, 0), (1474, 0, 0), (0, -260, 0), (0, 0, -1102)), ao=mid, note="The hose of the other drive."),
        P("filter", "Absolute filter", new["filter"], late(9, 0.3, 0.7, (0, 0, 34), (26, 0, 0), (0, -680, 0), (0, 0, 980), (1251, 0, 0), (0, 862, 0), (0, 0, -25)), ao=mid, note="It rests here on the rear covers. A fine filter that holds back particles which could come between a head and a disk."),
        P("blowers", "HDA blower and gate blower", new["blowers"], late(9, 0.6, 1, (0, 0, 310), (0, -480, 0), (0, 0, 440), (1590, 0, 0), (0, -310, 0), (0, 0, -914)), ao=mid, note="Two blowers on one motor: the left one feeds the disks through the filters, the right one cools the logic gate."),
        P("rear_door_0", "Lower rear cover, left drive", sort["rear_door_0"], [op.hinge(10, (x0 + 4, lay.D, 500), Z, 90, span=(0, 0.25))], ao=mid, note="The gate and the panels for the service engineer are behind the rear covers."),
        P("rear_door_1", "Lower rear cover, right drive", sort["rear_door_1"], [op.hinge(10, (x0 + 2 * s - 3, lay.D, 500), Z, -90, span=(0, 0.25))], ao=mid, note="It opens to the other side."),
        P("gate", "Logic gate", new["gate"], late(10, 0.25, 1, (40, 0, 0), (0, 200, 0), (0, 0, 812), (2220, 0, 0), (0, -1040, 0), (0, 0, -920)), ao=big,
          note="Board A1 above serves the two drives, board A2 below is the controller of the whole string. In the machine the gate swings out to the rear on its hinge."),
        P("card", "Logic card", new["card"], [op.move(11, (0, -165, 0))], parent="gate", ao=(256, 256), note="One of the plug-in cards. IBM's square metal cans carry the circuits."),
        P("ce_panel", "CE panel", new["ce"], ao=mid, note="With its dials and lights the customer engineer ran tests on one drive while the others kept working."),
        P("sequence", "Sequence panel", new["seq"], ao=mid, note="Relays that switch the supplies on in the right order."),
        P("tailgate", "Tailgate and channel cables", new["tail"], ao=mid, note="Bus and tag cables from the 3830 storage control. Light grey plugs go into black ones."),
    ]  # fmt: skip
    return {"parts": parts, "steps": STEPS, "replaces": ["a2", "b2"], "at": (0, 0, 0)}


def front(obs):
    """Keep only what lies before the front plate of the block."""
    import bmesh

    for o in obs:
        b = bmesh.new()
        b.from_mesh(o.data)
        bmesh.ops.delete(b, geom=[v for v in b.verts if v.co.y > -362], context="VERTS")
        b.to_mesh(o.data)
        b.free()
