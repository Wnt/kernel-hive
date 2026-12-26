"""The IBM z14 taken apart: the closed machine gives frames, doors and console; its drawers are made again on sheets of their own, with
bodies behind their fronts. Sources, sizes and estimates: ibmz14.sources.md, "Inside"."""

import openable as op
import pipeline as pl

from machines import ibmz14 as closed
from machines import ibmz14_incard as cards
from machines import ibmz14_incool as cool
from machines import ibmz14_incpc as cpc
from machines import ibmz14_inside as inn
from machines import ibmz14_layout as lay
from machines import ibmz14_live as live

STEPS = ["Open the front doors", "Swing out the console", "Slide out a server, a battery and a power converter", "Open the rear doors",
         "Pull out a blower of the radiator", "Uncouple the hoses and pull out a pump", "Slide out an I/O drawer and two of its cards",
         "Unplug and slide out a processor drawer", "Take off its covers and lift out the water line",
         "Take out a processor module, memory and cards"]  # fmt: skip
D = lay.RECESS
AX, ZX = lay.FRAMES["a"], lay.FRAMES["z"]
OWN = {
    "server_0": "server",
    "battery_a": "battery",
    "converter_0": "converter",
    "io_0": "drop",  # both fronts are drawn again, without the cards that come out
    "cpc_0": "drop",
    "cpc_cords": "cpu_cords",
    "pump_0": "pump",
    "pump_hoses": "pump_hoses",
    "blower_2": "blower",
}
OUT = 920  # how far the processor drawer comes out
SHOW = lay.Y0 - 470  # depth at which the parts taken out stand, their faces to the visitor


def build(a, arts):
    kit = closed.build(a, arts)
    glass = kit.pop("glass")
    kit["groups"]["inside"].append(glass)  # a flat glass: `closed` would only keep the one of a picture tube
    c = op.closed(kit, "covers", "cabinet", "inside")
    m = {x.name: x for x in op.bpy.data.materials}
    m["inside"] = pl.material(
        "inside", "#ffffff", 0.5, tex=f"{a}/ibmz14_inside.png", shine=f"{a}/ibmz14_inside_shine.png"
    )
    for im in op.bpy.data.images:  # half the size is enough for the gloss of the fronts here, and saves a download
        if im.name.startswith("ibmz14_shine"):
            im.scale(im.size[0] // 2, im.size[1] // 2)
    parts = []

    doors = {n: [] for n in live.HINGES}
    rest = list(c["cabinet"])
    hold = {id(o): n for n, d in kit["controls"].items() for o in d["parts"]}
    for o in c["covers"]:
        doors[hold[id(o)]].append(o) if id(o) in hold else rest.append(o)

    lens = {n: [o for o in kit["controls"][n]["parts"]] for n in kit["controls"] if n.startswith("lamp_")}
    rest += [o for n, obs in lens.items() if n != "lamp_se1_power" for o in obs]
    edge = [o for o in c["inside"] if o.name.startswith("panel_edge")]
    keep = {o for obs in lens.values() for o in obs} | {*edge, glass}
    for o in c["inside"]:
        if o not in keep:
            op.bpy.data.objects.remove(o)

    sheet_of = lambda d, n: d.setdefault(n, closed.Sheet(arts))  # noqa: E731
    made, sheet = closed.grouped(
        arts,
        lambda key, group: (
            OWN.get(key) or ("console" if group == "console" else "cords" if group == "wires" else "rest")
        ),
    )
    closed.stock(sheet)
    closed.wires(sheet)
    made.pop("drop")
    new = {}

    def own(name):
        return sheet_of(made, name)

    def inner(name, frame, rear=False):
        s = new.setdefault(name, inn.Inner(arts))
        return s.face(frame, rear)

    # bodies: whole boxes behind the fronts that stay and behind those that come out
    s = inner("rest", "z")
    x, w = lay.BATTERY_X, lay.BATTERY[0]
    for z in lay.BATTERIES["z"]:
        inn.body(s, x + 2, x + w - 2, z + 1, z + 87, deep=440)
    for z in lay.PCIE_Z[1:]:
        inn.body(s, lay.PCIE_X + 1, lay.PCIE_X + 615, z + 1, z + 288, d0=D + 70)
    inn.body(s, 101, 660, 1363, lay.BPR_Z[0] - 1, "top", deep=440)
    s = inner("rest", "a")
    inn.body(s, lay.SE_AT[0] + 1, 679, lay.SE_AT[1], lay.SE_AT[1] + 43)
    inn.body(s, lay.PCIE_A[0] + 1, lay.PCIE_A[0] + 615, lay.PCIE_A[1] + 1, lay.PCIE_A[1] + 288, d0=D + 70)
    for z in lay.CPC_Z[1:]:
        inn.body(s, lay.CPC_X + 1, lay.CPC_X + 655, z + 1, z + 172, deep=560)
    cool.pump(s, lay.PUMPS[1])
    s.block(40, 700, 800, 806, 760, 1980, "in_dark")
    s = inner("rest", "z")
    s.block(40, 700, 700, 706, 110, 1980, "in_dark")
    s = inner("rest", "a", True)
    for i in (0, 1):
        x, z = lay.MDAS[i]
        inn.body(s, x + 1, x + 299, z + 1, z + 239, deep=150)
    cool.radiator(inner("radiator", "a", True))

    inn.body(inner("server", "a"), lay.SE_AT[0] + 1, 679, lay.SE_AT[1] + 44, lay.SE_AT[1] + 87)
    z = lay.BATTERIES["a"][0]
    inn.body(inner("battery", "a"), 92, 705, z + 1, z + 87, deep=440)
    z = lay.BPR_Z[0]
    inn.body(inner("converter", "z"), 102, 592, z + 1, z + 55, "top", deep=440)
    z = lay.PCIE_Z[0]
    cards.front(own)
    inn.body(inner("io_drawer", "z"), lay.PCIE_X + 1, lay.PCIE_X + 615, z + 1, z + 288, d0=D + 70)
    cards.slots(new["io_drawer"])
    cards.ficon(inner("io_card", "z"))
    cards.crypto(inner("crypto_card", "z"))
    z = lay.CPC_Z[0]
    cpc.front(own)
    cpc.drawer(inner("cpu_drawer", "a"), z)
    cpc.cpu(inner("cpu", "a"), z)
    cpc.cpu_cap(inner("cpu_cap", "a"), z)
    cpc.sc_sink(inner("sc_sink", "a"), z)
    cpc.memory(cpc.frame(inner("memory", "a"), z), cpc.BANKS[cpc.OUT_DIMM])
    cpc.pol(cpc.frame(inner("regulator", "a"), z), cpc.POLS[cpc.OUT_POL], True)
    cpc.water(inner("water", "a"), z)
    cpc.cover(inner("fan_cover", "a"), z)
    cpc.lid(inner("drawer_cover", "a"), z)
    cpc.loose_card(inner("fanout", "a"), z, "fanout")
    cpc.loose_card(inner("fsp", "a"), z, "fsp")
    cool.pump(inner("pump", "a"), lay.PUMPS[0])
    cool.blower(inner("blower", "a", True), *lay.MDAS[2])

    def obs(name):
        out = [s[name].make(name, m[mat]) for s, mat in ((made, "z14_print"), (new, "inside")) if name in s]
        return out

    def add(pid, name, objs, motions=(), note="", **kw):
        parts.append(op.Part(pid, name, objs, list(motions), note=note, **kw))

    go = lambda step, by, a=0, b=1: op.move(step, by, span=(a, b))  # noqa: E731

    def carry(step, at, to, legs, turn=None, dy=0, tilt=0):
        """Takes a part whose middle is `at` to the place `to`: legs are (from, to, axes), each doing what is left along its axes; an
        axis with a number stops short by it. `turn` = (axis, degrees, from, to) about its own middle; `dy` is where the parent went."""
        left, out = [q - p for p, q in zip(at, (to[0], to[1] + dy, to[2]))], []
        for a, b, axes in legs:
            by = [0.0, 0.0, 0.0]
            for k, short in axes.items():
                by[k] = left[k] - short
                left[k] = short
            out.append(op.move(step, tuple(by), span=(a, b)))
        if turn:  # `tilt`: it also leans back, its face up to the visitor
            both = [(turn[0], turn[1])] + ([((1, 0, 0), -tilt)] if tilt else [])
            out.append(op.turn(step, at, *both, span=(turn[2], turn[3])))
        return out

    X, Y, Z = 0, 1, 2
    ca = lay.CPC_Z[0]
    inside = lambda x, y, z: (AX + x, lay.Y0 + D + 14 + y, ca + z)  # noqa: E731
    big, mid = (1024, 1024), (512, 512)

    def door(pid, name, step, note, a=0.0, b=1.0, deg=None):
        x, y, z = live.HINGES[pid]
        add(
            pid,
            name,
            doors[pid],
            [op.hinge(step, (x, y, z), live.UP, deg or live.PARTS[pid]["open"]["deg"], (a, b))],
            note,
            ao=big,
        )

    add(
        "chassis",
        "Two frames",
        rest + obs("rest"),
        note="The left frame, Z, holds the power and the input and output. The right one, A, holds the processors and their cooling.",
        ao=(1536, 1536),
    )
    door("door_front_z", "Front door, frame Z", 1, "The blue mesh between the plates lets the cooling air in.", 0, 0.8)
    door("door_front_a", "Front door, frame A", 1, "The same relief as on the other door, with IBM's mark.", 0.2, 1)
    tray = lay.TRAY
    add("console", "Console of the Support Elements", obs("console") + edge, [op.hinge(2, (ZX + tray[1], lay.Y0 + 60, 0), live.UP, 90)],
        "Display and keyboard of the two small servers that operators and engineers use to look after the mainframe.", ao=mid)  # fmt: skip
    add(
        "screen", "Picture of the console", [glass], parent="console", note="A flat display behind the left front door."
    )
    add(
        "cords",
        "Cords, hoses and fibres",
        obs("cords"),
        note="Black hoses carry water, coloured fibres carry data to disks and networks.",
    )
    add(
        "server",
        "Support Element server",
        obs("server") + lens["lamp_se1_power"],
        [go(3, (0, -330, 0), 0, 0.5)],
        "There are two; the second takes over if the first fails.",
    )
    add(
        "battery",
        "Integral battery",
        obs("battery"),
        [go(3, (0, -240, 0), 0.25, 0.75)],
        "It keeps the machine up through a short power cut.",
    )
    add(
        "converter",
        "Power converter",
        obs("converter"),
        [go(3, (0, -360, 0), 0.5, 1)],
        "One of six. They turn the mains into direct current for both frames.",
    )
    card_at = lambda i: (ZX + lay.CARDS[i] + 10, lay.Y0 + D + 8 + 199, lay.PCIE_Z[0] + 114)  # noqa: E731
    aside = (0, 0, 1)
    add(
        "io_drawer",
        "PCIe I/O drawer",
        obs("io_drawer"),
        [go(7, (0, -430, 0), 0, 0.35)],
        "Thirty-two cards fit in it, sixteen at the front and sixteen at the rear.",
        ao=mid,
    )
    for pid, name, slot, z, t, note in (
        ("io_card", "I/O card", cards.FICON, 716, 0.3, "A FICON Express16S+ card with two optical ports for disks and tapes. It can be changed while the machine runs."),
        ("crypto_card", "Crypto Express card", cards.CRYPTO, 905, 0.45, "A small adapter on a carrier board. It keeps the keys of a bank and wipes them if someone tampers with it."),
    ):  # fmt: skip
        at = card_at(slot)
        legs = [
            (t, t + 0.2, {Y: 80}),
            (t + 0.2, t + 0.35, {Z: 0}),
            (t + 0.35, t + 0.5, {X: 0}),
            (t + 0.45, t + 0.55, {Y: 0}),
        ]
        add(pid, name, obs(pid), carry(7, at, (-470, SHOW - 30, z), legs, (aside, -90, t + 0.35, t + 0.47), 430, 33), note, parent="io_drawer", ao=(384, 384))  # fmt: skip
    add("cpu_cords", "Cords of the processor drawer", obs("cpu_cords"), [go(8, (0, -1150, 0), 0, 0.3), op.hinge(8, (0, lay.Y0 + 30, 1380), (1, 0, 0), -90, (0.25, 0.45)), go(8, (0, 0, -1310), 0.3, 0.55)],
        "Links to the other drawers, to the I/O drawers and to the water.")  # fmt: skip
    add(
        "cpu_drawer",
        "Processor drawer",
        obs("cpu_drawer"),
        [go(8, (0, -OUT, 0), 0.45, 1)],
        "One of four. Each holds up to six processor modules, a storage controller and 25 memory modules.",
        ao=big,
    )
    flat, up = (1, 0, 0), {"parent": "cpu_drawer"}
    at = inside(374, 482, 168)
    add("drawer_cover", "Top cover of the drawer", obs("drawer_cover"),
        carry(9, at, (-430, lay.Y0 - 300, 236), [(0, 0.08, {Z: -1234}), (0.08, 0.25, {Y: 750}), (0.28, 0.45, {Z: 0, X: 0}), (0.45, 0.55, {Y: 0})], (flat, 90, 0.2, 0.3), OUT),
        "A plain steel sheet; the air of the drawer has to flow along the memory.", **up)  # fmt: skip
    at = inside(298, 110, 166)
    add("fan_cover", "Cover over the fanout cards", obs("fan_cover"),
        carry(9, at, (-380, lay.Y0 - 210, 1325), [(0.25, 0.32, {Z: -173}), (0.32, 0.48, {X: 0}), (0.45, 0.53, {Y: 0}), (0.53, 0.6, {Z: 0})], None, OUT),
        "One field of holes for each card lets the cooling air through.", **up)  # fmt: skip
    at = inside(371, 537, 100)
    add("water", "Water line of the drawer", obs("water"),
        carry(9, at, (AX + 371, lay.Y0 - 62, 1626), [(0.5, 0.7, {Z: 0}), (0.85, 1, {Y: 0})], (flat, 90, 0.7, 0.87), OUT),
        "Water runs through a cold plate on every processor module; black hoses link the plates to one pipe across the drawer.", ao=mid, **up)  # fmt: skip
    at = inside(cpc.CP[cpc.OUT_CPU], 422, 58)
    add("cpu", "Processor module with cold plate", obs("cpu"),
        carry(10, at, (-190, SHOW, 1430), [(0.4, 0.55, {Z: -70}), (0.55, 0.77, {X: 0}), (0.77, 0.9, {Y: 0, Z: 0})], (flat, 90, 0.65, 0.8), OUT),
        "Ten cores at 5.2 GHz on one chip.", **up)  # fmt: skip
    at = inside(cpc.CP[cpc.OUT_CAP], 419, 37)
    add("cpu_cap", "Thermal cap of a processor module", obs("cpu_cap"),
        carry(10, at, (-190, SHOW, 1600), [(0.35, 0.52, {Z: 0}), (0.52, 0.72, {X: 0}), (0.8, 0.9, {Y: 0})], (flat, 90, 0.6, 0.72), OUT),
        "It carries the heat of the bare chip, 25 by 28 mm, up to the cold plate.", **up)  # fmt: skip
    add("sc_sink", "Heat sink of the storage controller", obs("sc_sink"), carry(10, inside(*cpc.SC, 82), (-190, SHOW, 1730), [(0, 0.2, {Z: 0}), (0.2, 0.42, {X: 0}), (0.4, 0.55, {Y: 0})], None, OUT),
        "The chip that links the processors and holds 672 MB of cache is cooled by air, not by water.", **up)  # fmt: skip

    def side(t):
        return aside, -90, t + 0.3, t + 0.45

    def rise(t):
        return [(t, t + 0.18, {Z: 0}), (t + 0.18, t + 0.32, {Y: 0}), (t + 0.3, t + 0.55, {X: 0})]

    at = inside(cpc.BANKS[cpc.OUT_DIMM], 581, 81)
    add("memory", "Memory module", obs("memory"), carry(10, at, (-655, SHOW, 1622), rise(0.05), side(0.05), OUT, 33),
        "Memory works in groups of five modules, so that a failed one loses nothing.", **up)  # fmt: skip
    at = inside(cpc.POLS[cpc.OUT_POL], 581, 84)
    add("regulator", "Voltage regulator card", obs("regulator"), carry(10, at, (-400, SHOW, 1622), rise(0.35), side(0.35), OUT, 33),
        "Ten of them stand between the memory modules and make the low voltages right beside the chips.", **up)  # fmt: skip
    for pid, name, x, to, t, note in (
        ("fsp", "Service processor card", 91 + 5, -655, 0, "It switches the drawer's supplies on and watches over them. There are two, in case one fails."),
        ("fanout", "PCIe fanout card", lay.FANOUT[cpc.FAN_OUT] + 5, -400, 0.12, "A cable from its socket feeds an I/O drawer."),
    ):  # fmt: skip
        at = inside(x + 8, 98, 102)
        legs = [(t, t + 0.18, {Y: SHOW + OUT - at[Y] + 250}), (t + 0.18, t + 0.26, {Z: 0}), (t + 0.26, t + 0.5, {X: 0}), (t + 0.5, t + 0.6, {Y: 0})]  # fmt: skip
        add(pid, name, obs(pid), carry(10, at, (to, SHOW, 1440), legs, (aside, -90, t + 0.28, t + 0.42), OUT, 33), note, **up)  # fmt: skip
    add(
        "pump_hoses",
        "Hoses of the pump",
        obs("pump_hoses"),
        [
            go(6, (0, -760, 0), 0, 0.3),
            op.hinge(6, (0, -532, 452), (1, 0, 0), -90, (0.25, 0.4)),
            go(6, (0, 0, -376), 0.3, 0.45),
        ],
        "Blue quick couplings join them to the pump.",
    )
    add("pump", "Radiator pump", obs("pump"), [go(6, (0, -480, 0), 0.45, 1)], "Two pumps push the water round; one is enough.", ao=mid)  # fmt: skip
    door("door_rear_z", "Rear door, frame Z", 4, "Its louvres turn the warm air away.", 0, 0.6)
    door(
        "door_rear_a", "Rear door, frame A", 4, "It can be hung either way up, to blow the air up or down.", 0.4, 1, 112
    )
    add("blower", "Radiator blower", obs("blower"), [go(5, (0, 420, 0))], "Its wheel pulls room air through the radiator.", ao=mid)  # fmt: skip
    add("radiator", "Radiator", obs("radiator"), note="The heat of the processors leaves the water here.")
    return {
        "parts": parts,
        "steps": STEPS,
        "replaces": ["covers", "cabinet", "inside", "wires", "screen"],
        "at": (0, 0, 0),
        "cables": [],
    }
