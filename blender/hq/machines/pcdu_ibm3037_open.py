"""The IBM 3037 as separate parts with their motions. The covers swing about the hinges of IBM's plan; the order and the way of the parts
inside are ours. Parts that come out stand in front of the machine or beside it, within the 36 in of clearance that IBM asks for."""

import bpy
import openable as op
from machines import pcdu_ibm3037_ac as ac
from machines import pcdu_ibm3037_case as case
from machines import pcdu_ibm3037_water as water
from machines.ibm7094_kit import print_material
from machines.pcdu_ibm3037_power import AC
from machines.vt100_open import share

STEPS = (
    "Lift the middle front cover off",
    "Open the rear covers",
    "Unscrew the shielding cover",
    "Open the front and end covers",
    "Open the AC compartment",
    "Take the covers of the cable entry off",
    "Draw one contactor out",
    "Slide one power supply out",
    "Take the supply apart",
    "Lift the top covers",
    "Lift the heat exchanger cover",
    "Draw the motor of pump B out",
    "Take pump B apart",
)


def kit(a, arts, closed):
    s = {}
    for g in ("pdu", "cdu"):
        for o in closed[g]:
            s.setdefault(o["part"], []).append(o)
    for n in (f"supply_{ac.ONE}", "casing_b"):
        for o in s.pop(n):
            bpy.data.objects.remove(o)
    art, gm = arts["in"], print_material(a, "pcdu_ibm3037_in")
    b = water.PUMPS["b"]

    def make(name, *draws):
        return [ac.make(art, gm, name, *draws)]

    wall = make("ac_wall", lambda k: ac.contactors(k, ("A5K1",)), ac.supplies, ac.iron, ac.leads)
    entry = make("entry", ac.bars, ac.entry)
    base, chute = make("contactor", lambda k: ac.lone(k, False)), make("chute", lambda k: ac.lone(k, True))
    chassis, lid, sink, card = (
        make("supply", ac.chassis),
        make("supply_lid", ac.lid),
        make("sink", ac.sink),
        make("card", ac.card),
    )
    ends = make("tube_ends", water.tube_ends)
    volute, plate, wheel = (
        make("volute", lambda k: water.volute(k, b)),
        make("back_plate", lambda k: water.back_plate(k, b)),
        make("impeller", lambda k: water.impeller(k, b)),
    )
    share(
        [o for d in s.values() for o in d],
        [*wall, *entry, *base, *chute, *chassis, *lid, *sink, *card, *ends, *volute, *plate, *wheel],
    )
    P, mv = op.Part, op.move
    Z = (0, 0, 1)
    big, mid, small = (1024, 1024), (512, 512), (256, 256)

    def swing(n, step):
        return op.hinge(step, case.pivot(n), Z, case.COVERS[n][3])

    def flat(*names):
        return [o for n in names for o in s[n]]

    guess = "Its form is our estimate."
    parts = [
        P("frame15", "Frame 15, power", s["frame15"], ao=big, note="Welded square tube, 60 inches wide. Its left end is open at the floor, so that the frame can stand over the cables."),
        P("frame16", "Frame 16, coolant", s["frame16"], ao=big, note="Welded square tube, 32 inches wide. The two frames travel apart and are bolted together where they stand."),
        P("door_front_middle", "Front cover, right, frame 15", s["door_front_middle"], [mv(1, (0, -76, 0), (0, 0.25)), mv(1, (1660, 0, 0), (0.25, 1))], ao=mid,
          note="Sheet steel with a lining that dampens the sound. It hangs on hinge pins at the joint of the frames."),
        P("door_rear_left", "Rear cover, frame 15, cable end", s["door_rear_left"], [swing("door_rear_left", 2)], ao=mid, note="IBM painted the front and rear covers in the colour that the customer ordered."),
        P("door_rear_middle", "Rear cover, frame 15, joint", s["door_rear_middle"], [swing("door_rear_middle", 2)], ao=mid, note="IBM asked for 36 inches of free floor on every side, room for the covers to swing."),
        P("door_rear_right", "Rear cover, frame 16", s["door_rear_right"], [swing("door_rear_right", 2)], ao=mid, note="Behind it the customer's chilled water comes up through the floor."),
        P("cover_b", "Shielding cover", s["cover_b"], [mv(3, (0, 860, 0), (0, 0.35)), mv(3, (-1580, 0, 0), (0.35, 0.65)), mv(3, (0, -1670, 0), (0.65, 1))], ao=mid,
          note="28 screws hold it over the connectors at the rear of frame 15. IBM fitted such covers against radio noise."),
        P("tail_box", "Connector tailgate", [*s["tail_box"]], ao=mid, note="Here the cables that switch the other frames on and off in sequence are plugged in. The connectors at its side are drawn from IBM's figure."),
        P("sockets", "Sequence sockets", make("sockets", sockets), ao=mid, note="How many sockets there are, and which of them are in use, is our estimate."),
        P("door_front_left", "Front cover, left, frame 15", s["door_front_left"], [swing("door_front_left", 4)], ao=mid, note="Behind it stand the power supplies."),
        P("door_front_right", "Front cover, frame 16", s["door_front_right"], [swing("door_front_right", 4)], ao=mid, note="Behind it stand the pumps and the heat exchanger."),
        P("door_end_left", "End cover, frame 15", s["door_end_left"], [swing("door_end_left", 4)], ao=mid, note="The end covers came in one colour only. The opening is there for the unit emergency switch."),
        P("door_end_right", "End cover, frame 16", s["door_end_right"], [swing("door_end_right", 4)], ao=mid, note="Behind it are the gauges and the hoses to the processor."),
        P("emergency", "Unit emergency switch", s["emergency"], ao=mid,
          note="Pushed down, it cuts the power of the unit. IBM's text says that only service personnel can then restore it. We drew its face after the switch on the 3036 console."),
        P("bay", "Cable space", s["bay"], ao=big, note="Cables rise here from below the raised floor. The slanted vanes are in IBM's figure; that they guide air is our reading."),
        P("breakers_front", "Circuit breakers, front", s["breakers_front"], ao=mid, note="One breaker for each group of supplies. The places are from IBM's figure, the wires are ours."),
        P("breakers_rear", "Circuit breakers, rear", s["breakers_rear"], ao=mid, note="The same column again at the rear. A clear guard covered the leads beside it; we show only its frame."),
        P("rack", "Rack of the supplies", s["rack"], ao=big, note="Notched rails carry the supplies one above the other."),
        P("rear_panels", "Rear panels", s["rear_panels"], ao=mid, note="Three plain panels close the rack at the rear."),
        P("supplies", "Power supplies", flat(*(f"supply_{i}" for i in range(6) if i != ac.ONE)), ao=big, note=f"They make the direct voltages from 415 hertz power. Their number is read from IBM's figure. {guess}"),
        P("ac_box", "AC compartment", s["ac_box"], ao=big, note="All the incoming power is switched here. A fan in the roof draws the warm air out."),
        P("ac_cover", "Door of the AC compartment", s["ac_cover"], [op.hinge(5, (AC[0] + 1, AC[2] - 5, 0), Z, -100)], ao=mid, note="Four fasteners hold it. The power had to be off at the wall before anyone opened it."),
        P("ac_breakers", "Main circuit breakers", s["ac_breakers"], ao=mid, note="Five openings, as in IBM's figure. That each holds a pair of breakers is our estimate."),
        P("ac_wall", "Contactors, transformers and bars", wall, ao=big,
          note="Laid out after IBM's own figure, with the same names: contactors at the right, transformers T1 to T4 and supplies PS1 and PS2 at the left. T1 feeds the service outlets."),
        P("cover_c", "Cover of the cable entry", s["cover_c"], [mv(6, (0, -300, 0), (0, 0.5)), mv(6, (-20, -240, -118), (0.5, 1))], ao=small, note="Twelve screws. Behind it the customer's cables are joined to the machine."),
        P("cover_d", "Cover of the bus bars", s["cover_d"], [mv(6, (0, -300, 0), (0, 0.5)), mv(6, (0, -240, -118), (0.5, 1))], ao=small, note="A plain cover over the bars that take the 415 hertz power."),
        P("entry", "415 hertz input", entry, ao=big,
          note="Three copper bars, 3 inches apart. The machine did not run on the 50 or 60 hertz of the wall but on 415 hertz from a motor generator, because that needs smaller transformers and capacitors."),
        P("contactor", "Contactor A5K1", base, [mv(7, (0, -430, 0), (0, 0.6))], ao=small, note="A magnet pulls three copper bridges against six fixed contacts and so switches all three phases at once."),
        P("chute", "Arc chute", chute, [mv(7, (0, -120, 0), (0.6, 1))], parent="contactor", ao=small, note="It cools and splits the arc that burns when the contacts part."),
        P("supply", "One power supply", chassis, [mv(8, (0, -500, 0))], ao=mid, note="A transformer, three large capacitors and a regulator. The parts are what such a supply needs; we found no drawing of this one."),
        P("supply_lid", "Lid of the supply", lid, [mv(9, (0, 0, 300), (0, 0.5))], parent="supply", ao=small, note=f"Pierced to let the air through. {guess}"),
        P("sink", "Rectifiers and regulators", sink, [mv(9, (0, 0, 40), (0.5, 0.6)), mv(9, (0, 0, 130), (0.6, 1))], parent="supply", ao=small, note="Power transistors on a finned plate. They turn the surplus voltage into heat."),
        P("card", "Regulator card", card, [mv(9, (0, 0, 120), (0.5, 1))], parent="supply", ao=small, note=f"It compares the voltage with a reference and steers the transistors. {guess}"),
        P("top15", "Top cover, frame 15", s["top15"], [mv(10, (0, 0, 330))], ao=mid, note="Dark, as in both photos of the machine. The pierced field over the fan is our estimate."),
        P("top16", "Top cover, frame 16", s["top16"], [mv(10, (0, 0, 330))], ao=mid, note="Dark, as in both photos of the machine."),
        P("exchanger", "Heat exchanger", flat("exchanger"), ao=mid, note="The machine's own purified water gives its heat here to the customer's chilled water. The two never mix."),
        P("tube_ends", "Tube ends", ends, ao=small, note="One water flows inside the tubes, the other around them. The number of tubes is our estimate."),
        P("exchanger_cover", "Heat exchanger cover", s["exchanger_cover"], [mv(11, (0, 0, 134))], ao=small, note="The fitting takes the vent hose, or the hose of a filter that takes minerals out of the water."),
        P("pipes", "Pipes and valves", s["pipes"], ao=big, note="Each pump has a gate valve before it, and a check valve and a gate valve after it, so one can be repaired while the other runs. The run of the pipes is ours."),
        P("tank", "Expansion tank", s["tank"], ao=mid, note="It is filled with purified water to 4 inches from the top. Frame 16 holds about 7 gallons, 26.5 litres. Its place is our estimate."),
        P("manifold_supply", "Supply manifold", s["manifold_supply"], ao=mid, note="Cooled water leaves here for the processor through hoses with quick connectors. This manifold has the sockets."),
        P("manifold_return", "Return manifold", s["manifold_return"], ao=mid, note="Warm water comes back here. It has plugs where the other has sockets, so that hoses cannot be swapped."),
        P("ce_panel", "Panel of the coolant unit", s["ce_panel"], ao=mid, note="Local or remote control, choice of pump, and circuit breakers. We did not find what its lamps mean, so they stay dark."),
        P("gauges", "Water gauges", s["gauges"], ao=mid, note="Temperature of the system water with two limit hands, and temperature and flow of the customer's water."),
        P("pump_a", "Pump A", flat("bed_a", "motor_a", "coupling_a", "casing_a"), ao=mid, note="Only one pump runs at a time. The other stands by."),
        P("bed_b", "Mounting plate of pump B", s["bed_b"], ao=small, note="It stands on rubber feet."),
        P("motor_b", "Motor of pump B", s["motor_b"], [mv(12, (0, -640, 0), (0, 0.75)), mv(12, (0, 0, -122), (0.75, 1))], ao=mid, note="An arrow on the pump shows which way it must turn. After the installation IBM's people checked it."),
        P("coupling_b", "Shaft coupling", s["coupling_b"], [mv(13, (0, -590, 0), (0, 0.5)), mv(13, (0, 0, -122), (0.8, 1))], ao=small, note="IBM's instructions say to turn it by hand if a pump does not start."),
        P("plate_b", "Back plate with the shaft seal", plate, [mv(13, (0, -530, 0), (0.1, 0.65)), mv(13, (0, 0, -122), (0.8, 1))], ao=small, note=guess),
        P("impeller_b", "Impeller", wheel, [mv(13, (0, -490, 0), (0.2, 0.8)), mv(13, (0, 0, -122), (0.8, 1))], ao=small, note=f"It throws the water outwards into the casing. {guess}"),
        P("volute_b", "Pump casing", volute, ao=small, note="It stays on the pipes. The small socket at its side drains it."),
    ]  # fmt: skip
    return {"parts": parts, "steps": STEPS, "replaces": ["pdu", "cdu"], "at": (0, 0, 0)}


def sockets(k):
    """Rows of cable sockets on the wall of the tailgate, with some cables plugged in."""
    from machines.pcdu_ibm3037_power import TAIL, rear

    x0, x1, y0, _, z0, z1 = TAIL
    y = y0 + 3
    c = (x0 + x1) / 2
    for i, z in enumerate((z0 + 830, z0 + 420)):
        rear(k, y).label("tailgate", 500, 375, -c, z + 60 * (i == 0))
        k.at(0, 0, 0)
    for r in range(4):
        for i in range(6):
            if (r * 5 + i * 2) % 3 == 0:
                continue
            x, z = c - 208 + 82 * i, z0 + 1030 - 92 * r
            k.slab(x - 33, x + 33, y, y + 44, z - 36, z + 36, "black2", 2)
            q = c - 220 + 80 * i
            k.cord(
                [
                    (x, y + 42, z),
                    (x, y + 74 + 10 * r, z - 26),
                    (q, y + 84 + 14 * r, z - 200),
                    (q, y + 60 + 16 * r, z0 + 60),
                    (q, y + 60 + 16 * r, 4),
                ],
                9,
                "cable" if i % 3 else "cablegrey",
                7,
                3,
            )
