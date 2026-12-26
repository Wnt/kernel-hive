"""The IBM z14 taken apart: the closed machine gives frames, doors and console; its drawers are made again on sheets of their own, with
bodies behind their fronts. Sources, sizes and estimates: ibmz14.sources.md, "Inside"."""

import openable as op
import pipeline as pl

from machines import ibmz14 as closed
from machines import ibmz14_inside as inn
from machines import ibmz14_layout as lay
from machines import ibmz14_live as live
from machines.ibmz14_shape import Sheet

STEPS = ["Open the front doors", "Swing out the console", "Slide out a server, a battery and a power converter", "Slide out an I/O drawer and one of its cards",
         "Unplug and slide out a processor drawer", "Lift out the water line, a processor module and a memory module", "Uncouple the hoses and pull out a pump",
         "Open the rear doors", "Pull out a blower of the radiator"]  # fmt: skip
D = lay.RECESS
AX, ZX = lay.FRAMES["a"], lay.FRAMES["z"]
OWN = {
    "server_0": "server",
    "battery_a": "battery",
    "converter_0": "converter",
    "io_0": "io_drawer",
    "cpc_0": "cpu_drawer",
    "cpc_cords": "cpu_cords",
    "pump_0": "pump",
    "pump_hoses": "pump_hoses",
    "blower_2": "blower",
}
CARD = 6  # the I/O card that comes out


def manifold(s, z):
    """Water line of the processor drawer: a square pipe across it, a bent feed, and a short hose to both ends of every cold plate."""
    d = D + 14
    top = z + 128
    s.block(52, 696, d + inn.MANIFOLD[0], d + inn.MANIFOLD[1], top, top + 18, "zx_steel")
    for x in inn.CP:
        for q, y in ((-1, 14), (1, 86)):
            s.cord(
                [
                    (x + 14, d + inn.CP_D[0] + y, z + 88),
                    (x + 14, d + inn.CP_D[0] + y + 4, z + 112),
                    (x + 18 + q * 6, d + 490, z + 130),
                    (x + 18 + q * 6, d + 522, z + 136),
                ],
                5,
                "zx_cord",
                6,
                4,
            )
    s.wire([(607, d + 522, top + 9), (607, d + 420, top + 22), (590, d + 262, top + 20)], 8, "zx_steel", 8)
    s.wire([(641, d + 522, top + 9), (641, d + 262, top + 20)], 8, "zx_steel", 8)


def build(a, arts):
    kit = closed.build(a, arts)
    glass = kit.pop("glass")
    kit["groups"]["inside"].append(glass)  # a flat glass: `closed` would only keep the one of a picture tube
    c = op.closed(kit, "covers", "cabinet", "inside")
    m = {x.name: x for x in op.bpy.data.materials}
    m["inside"] = pl.material(
        "inside", "#ffffff", 0.5, tex=f"{a}/ibmz14_inside.png", shine=f"{a}/ibmz14_inside_shine.png"
    )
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

    made, sheet = closed.grouped(
        arts,
        lambda key, group: (
            OWN.get(key) or ("console" if group == "console" else "cords" if group == "wires" else "rest")
        ),
    )
    closed.stock(sheet, (CARD,))
    closed.wires(sheet)
    new = {}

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
    x = lay.PUMPS[1]
    inn.body(s, x + 1, x + 151, 161, 734, d0=D + 126, deep=300)
    s.block(40, 700, 700, 706, 760, 1980, "in_dark")
    s = inner("rest", "z")
    s.block(40, 700, 700, 706, 110, 1980, "in_dark")
    s = inner("rest", "a", True)
    for i in (0, 1):
        x, z = lay.MDAS[i]
        inn.body(s, x + 1, x + 299, z + 1, z + 239, deep=150)
    inn.radiator(inner("radiator", "a", True))

    inn.body(inner("server", "a"), lay.SE_AT[0] + 1, 679, lay.SE_AT[1] + 44, lay.SE_AT[1] + 87)
    z = lay.BATTERIES["a"][0]
    inn.body(inner("battery", "a"), 92, 705, z + 1, z + 87, deep=440)
    z = lay.BPR_Z[0]
    inn.body(inner("converter", "z"), 102, 592, z + 1, z + 55, "top", deep=440)
    z = lay.PCIE_Z[0]
    dark = made["io_drawer"].face("z")
    x = lay.CARDS[CARD]
    dark.block(x - 1, x + 23, D + 300, D + 302, z + 16, z + 212, "zx_void")
    inn.body(inner("io_drawer", "z"), lay.PCIE_X + 1, lay.PCIE_X + 615, z + 1, z + 288, d0=D + 70)
    z = lay.CPC_Z[0]
    inn.drawer(inner("cpu_drawer", "a"), z)
    inn.module(inner("cpu", "a"), inn.CP[-2], z)
    inn.memory(inner("memory", "a"), inn.DIMMS[12], z)
    water = Sheet(arts)
    manifold(water.face("a"), z)
    made["water"] = water
    inn.body(inner("pump", "a"), 157, 307, 161, 734, d0=D + 126, deep=300)
    x, z = lay.MDAS[2]
    inn.body(inner("blower", "a", True), x + 1, x + 299, z + 1, z + 239, deep=150)
    card = made["io_card"] = Sheet(arts)
    slot = lay.CARDS[CARD] - lay.PCIE_X
    zc, back = lay.PCIE_Z[0], D + 26
    card.face("z")
    for p, q, r, t, e in ((0, 34, 22, 194, 26), (1, 20, 21, 31, 33), (1, 196, 21, 207, 33)):
        x = lay.PCIE_X + slot
        card.proud(
            x + p - 0.3,
            x + r + 0.3,
            zc + q,
            zc + t,
            back - e,
            back - (2 if q == 34 else 20),
            card.bit("pcie", lay.PCIE, (slot + p, q, slot + r, t)),
        )
    inn.card(inner("io_card", "z"), CARD, zc)

    def obs(name):
        out = [s[name].make(name, m[mat]) for s, mat in ((made, "z14_print"), (new, "inside")) if name in s]
        return out

    def add(pid, name, objs, motions=(), note="", **kw):
        parts.append(op.Part(pid, name, objs, list(motions), note=note, **kw))

    go = lambda step, by, a=0, b=1: op.move(step, by, span=(a, b))  # noqa: E731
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
        ao=(2048, 2048),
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
    add(
        "io_drawer",
        "PCIe I/O drawer",
        obs("io_drawer"),
        [go(4, (0, -430, 0), 0, 0.6)],
        "Thirty-two cards fit in it, sixteen at the front and sixteen at the rear.",
        ao=mid,
    )
    add(
        "io_card",
        "I/O card",
        obs("io_card"),
        [go(4, (0, -230, 0), 0.6, 1)],
        "It can be changed while the machine runs.",
        parent="io_drawer",
    )
    add("cpu_cords", "Cords of the processor drawer", obs("cpu_cords"), [go(5, (0, -1150, 0), 0, 0.3), op.hinge(5, (0, lay.Y0 + 30, 1380), (1, 0, 0), -90, (0.25, 0.45)), go(5, (0, 0, -1310), 0.3, 0.55)],
        "Links to the other drawers, to the I/O drawers and to the water.")  # fmt: skip
    add(
        "cpu_drawer",
        "Processor drawer",
        obs("cpu_drawer"),
        [go(5, (0, -800, 0), 0.45, 1)],
        "One of four. Each holds up to six processor modules, a storage controller and 25 memory modules.",
        ao=big,
    )
    add(
        "water",
        "Water line of the drawer",
        obs("water"),
        [go(6, (0, 0, 330), 0, 0.45)],
        "Water runs through a cold plate on every processor module.",
        parent="cpu_drawer",
    )
    add(
        "cpu",
        "Processor module with cold plate",
        obs("cpu"),
        [go(6, (0, 0, 190), 0.4, 0.8)],
        "Ten cores at 5.2 GHz on one chip.",
        parent="cpu_drawer",
    )
    add(
        "memory",
        "Memory module",
        obs("memory"),
        [go(6, (0, 0, 175), 0.6, 1)],
        "Memory works in groups of five modules, so that a failed one loses nothing.",
        parent="cpu_drawer",
    )
    add(
        "pump_hoses",
        "Hoses of the pump",
        obs("pump_hoses"),
        [go(7, (0, -760, 0), 0, 0.4)],
        "Blue quick couplings join them to the pump.",
    )
    add(
        "pump",
        "Radiator pump",
        obs("pump"),
        [go(7, (0, -480, 0), 0.4, 1)],
        "Two pumps push the water round; one is enough.",
        ao=mid,
    )
    door("door_rear_z", "Rear door, frame Z", 8, "Its louvres turn the warm air away.", 0, 0.6)
    door(
        "door_rear_a", "Rear door, frame A", 8, "It can be hung either way up, to blow the air up or down.", 0.4, 1, 112
    )
    add(
        "blower",
        "Radiator blower",
        obs("blower"),
        [go(9, (0, 420, 0))],
        "It pulls room air through the radiator.",
        ao=mid,
    )
    add("radiator", "Radiator", obs("radiator"), note="The heat of the processors leaves the water here.")
    return {
        "parts": parts,
        "steps": STEPS,
        "replaces": ["covers", "cabinet", "inside", "wires", "screen"],
        "at": (0, 0, 0),
        "cables": [],
    }
