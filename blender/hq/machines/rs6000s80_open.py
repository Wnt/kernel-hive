"""The RS/6000 S80 taken apart in the order of IBM's service guide: the covers and shields of the system rack and what slides out at its front, the
primary I/O drawer from the front, then the rear of both. Sources: rs6000s80.sources.md, "Inside"."""

import openable as op
import pipeline as pl

from machines import rs6000s80 as closed
from machines import rs6000s80_cable as cable
from machines import rs6000s80_cards as cards
from machines import rs6000s80_case as case
from machines import rs6000s80_drawer as drw
from machines import rs6000s80_in as inn
from machines import rs6000s80_indraw as ind
from machines import rs6000s80_inlay as plan
from machines import rs6000s80_layout as lay
from machines import rs6000s80_live as live
from machines.rs6000s80_kit import Sheet, letters, rect, wall

STEPS = ["Lift the front covers off the system rack", "Swing out the operator panel and take off the shields", "Pull out a blower, a bulk supply and a regulator", "Pull out a memory card and a processor card",
         "Open the I/O rack and take the covers off the upper drawer", "Pull out its blower, a disk, the CD-ROM and the tape drive", "At the rear: lift off the covers, open the rack and unplug the drawer", "Take off the rear shields and pull out the AC box, a blower and two cards",
         "Slide out the I/O tray and a power supply", "Lift out two adapters and take the fans off the supply"]  # fmt: skip
CEC = lay.UNITS["cec"]
OUT = {"M02": "memory", "M05": "processor", "M17": "hub", "M18": "processor_rear"}


class Bench:
    """Sheets of the parts, made on first use: `f` with the print of the closed machine, `s` with that of the inside."""

    def __init__(self, arts, m):
        self.arts, self.m, self.f_, self.s_, self.more = arts, m, {}, {}, {}
        u0, v0, u1, v1 = arts["s80i_outer"]  # the old sheet lies inside the new one
        put = lambda q: [(u0 + (u1 - u0) * k if i % 2 == 0 else v0 + (v1 - v0) * k) for i, k in enumerate(q)]  # noqa: E731
        self.old = {
            "s80": {n: [put(v[0]), *v[1:]] for n, v in arts["s80"].items()},
            "s80_flat": {n: put(v) for n, v in arts["s80_flat"].items()},
        }

    def f(self, name, unit="cec", rear=False):
        return self.f_.setdefault(name, Sheet(self.old)).face(unit, rear)

    def s(self, name, unit="cec", rear=False):
        return self.s_.setdefault(name, inn.Inner(self.arts)).face(unit, rear)

    def add(self, name, *obs):
        self.more.setdefault(name, []).extend(obs)

    def take(self, name):
        out = self.more.pop(name, [])
        for d in (self.f_, self.s_):
            if name in d:
                out.append(d.pop(name).make(name, self.m["inside"], 60 if "cable" in name else 40))
        assert out, name
        return out

    def left(self):
        return [*self.more, *self.f_, *self.s_]


def system_rack(b, m, arts):
    s = b.s("frame")
    b.add("frame", *case.body(m)[1:], inn.frame(m))
    case.casters(b.f("frame"), "cec")
    inn.shelves(s)
    inn.posts(s)
    inn.rear_plane(b.s("frame", rear=True))
    cards.spare_box(b.s("frame", rear=True))
    for up in (True, False):
        for front in (True, False):
            b.add(f"panel_{'front' if front else 'rear'}_{'upper' if up else 'lower'}", *case.cover(m, front, up))
    top = "panel_front_upper"
    case.mark(b.f(top), lay.IBM)
    q = lay.NAME
    b.add(top, letters("name", arts["s80_name"], q[0], q[1], q[2], q[3], "cec", 0, m["white"]), *case.panel_door(m))
    at = case.operator(m, b.f("operator"))
    b.add("operator", *live.panel_lamps(m, at))
    inn.operator_box(b.s("operator"))
    for zone in plan.SHIELDS:
        inn.shield(b.s(f"shield_{zone}"), zone)
        hole = {"cards": [(-62, 62, 850, 1250), (66, 116, 900, 1300)], "regulators": [(192, 240, 612, 748)]}.get(
            zone, ()
        )
        inn.shield(b.s("shields_rear", rear=True), zone, hole)
    for row, y, rear in ((plan.FRONT, plan.CARD_Y, False), (plan.REAR, plan.REAR_CARD_Y, True)):
        for slot in row:
            cards.card(b.s(OUT.get(slot[0], "cards_rear" if rear else "cards"), rear=rear), slot, y)
    for i, q in enumerate(plan.REGULATORS):
        cards.regulator(b.s("regulator" if i == 1 else "supplies"), *q)
    cards.spcn(b.s("cards_rear", rear=True))
    lamp = lambda name, x, z, rear=False: b.add(name, live.bead("cec", x, plan.LOW_Y, z, 2.6, m["lens"], rear))  # noqa: E731
    for rear in (False, True):
        for i, q in enumerate(plan.BLOWERS):
            name = ("blower_rear" if rear else "blower") if i == 0 else "supplies"
            cards.blower(b.s(name, rear=rear), *q)
            lamp(name, q[1] - 34, plan.BLOW_Z[1] - 24, rear)
    for i, q in enumerate(plan.BULKS):
        name = "bulk" if i == 4 else "supplies"
        cards.bulk(b.s(name), *q, i == 5)
        if i < 5:
            lamp(name, q[1] - 13, plan.BULK_Z[1] - 11)
    cards.ac_box(b.s("ac_box", rear=True))
    inn.rear_cords(b.f("cables_hub", rear=True))


def io_rack(b, m, unit, arts):
    """A whole I/O rack; of the first one the upper drawer is left out."""
    name, apart = f"rack_{unit}", unit == lay.PRIMARY[0]
    b.add(name, *case.rack(unit, m, b.f(name, unit)))
    case.casters(b.f(name, unit), unit)
    case.stabilizer(b.f(name, unit))
    mesh = []
    for i, top in enumerate(lay.DRAWERS):
        if apart and i == lay.PRIMARY[1]:
            continue
        drw.front(b.f(name, unit), top, False, mesh)
        drw.back(b.f(name, unit, True), unit, top, False)
        b.add(name, *live.drawer_lamps(m, unit, i, top))
    drw.fillers(b.f(name, unit))
    drw.uprights(b.f(name, unit))
    drw.uprights(b.f(name, unit, True), True)
    drw.strip(b.f(name, unit, True))
    polys = [q for *box, d in mesh for q in rect(*box, d)]
    b.add(name, wall("bank_mesh", unit, polys, [m["mesh"]], tile=case.TILE))
    rows = (1,) if apart else (0, 1)
    for part, r in (("cables_rack", rows), *((("cables_drawer", (0,)),) if apart else ())):
        drw.cords(b.f(part, unit, True), r)
        cable.bundle(b.f(part, unit, True), unit, r)
    for part, s, rear in ((f"door_front_{unit}", case.front_door, False), (f"door_rear_{unit}", case.rear_door, True)):
        part = part if apart else name  # the doors of the second rack stay shut
        f = b.f(part, unit, rear)
        b.add(part, *(s(unit, m, f) if rear else s(unit, m, f, arts["s80_name"])))


def drawer(b, m):
    u, i = lay.PRIMARY
    top = lay.DRAWERS[i]
    f = b.f("drawer", u)
    f.slab(drw.L, drw.L + lay.PANEL_W, drw.F, drw.F + 3, top - 2 * lay.U + 0.6, top - 0.6, "case", "case", False)
    drw.blower(f, drw.px(380), drw.px(759), top - 2 * lay.U + 2, top - 2)
    ind.right_blower(f)
    ind.chassis_front(f, b.s("drawer", u))
    ind.chassis_rear(b.f("drawer", u, True), b.s("drawer", u, True))
    ind.blower(b.f("drawer_blower", u), b.s("drawer_blower", u))
    ind.media_cover(b.f("media_cover", u))
    mesh = []
    drw.bank(b.f("disk_cover", u), ind.Z, mesh)
    *box, d = mesh[0]
    b.add("disk_cover", wall("bank_mesh", u, rect(*box, d), [m["mesh"]], tile=case.TILE))
    slot = (drw.px(228), drw.px(448), ind.fz(784), ind.fz(757))
    ind.drive(b.f("cdrom", u), b.s("cdrom", u), ind.CD, slot, 196)
    drw.cd_tray(b.f("cdrom", u), ind.Z, drw.F - 7.6)
    ind.drive(b.f("tape", u), b.s("tape", u), ind.TAPE, None, 190)
    for k in range(6):
        for col in (0, 1):
            pulled = (k, col) == (1, 1)
            name = "disk" if pulled else "drawer"
            ind.disk(b.f(name, u), b.s(name, u), k, col, pulled)
    ind.access_panel(b.f("access_panel", u, True), b.s("access_panel", u, True))
    ind.tray(b.f("io_tray", u, True), b.s("io_tray", u, True))
    t = b.s("io_tray", u, True)
    ind.adapter(t, 1, "pci1", 44)
    ind.adapter(t, 2, "pci1", 44)
    ind.adapter(t, 5, "pci2", 14)
    ind.adapter(b.s("graphics", u, True), 4, "pci2", 30)
    ind.adapter(b.s("service_processor", u, True), 7, "pci1", 32)
    ind.supply(b.f("supply", u, True), b.s("supply", u, True))
    ind.supply_fans(b.s("supply_fans", u, True))
    # the lamps go where they sit: on the cover, the drives and the two supplies
    lamps = live.drawer_lamps(m, u, i, top)
    for o, name in zip(lamps, ("media_cover", "supply", "drawer", "cdrom", "drawer"), strict=True):
        b.add(name, o)
    y = drw.depth_back(u)
    for k, x in enumerate((1512, 1916)):
        del k
        drw.lead(b.f("cables_drawer", u, True), u, drw.qx(x - 0.5), ind.Z + lay.rz(517), y - 6)


def build(a, arts):
    m = closed.materials(a)
    m["inside"] = pl.material(
        "s80_inside", "#ffffff", 0.5, tex=f"{a}/s80_inside.png", shine=f"{a}/s80_inside_shine.png"
    )
    m["steel"] = pl.material("s80_steel", "#8a8d8f", 0.4)
    m["rack"] = pl.material("s80_rack", "#1e1f21", 0.6)
    b = Bench(arts, m)
    system_rack(b, m, arts)
    for u in lay.RACKS:
        io_rack(b, m, u, arts)
    drawer(b, m)
    cable.floor(b.f_["cables_rack"].at())
    kit = parts(b)
    assert not b.left(), b.left()
    return kit


def go(step, by, a=0.0, b=1.0):
    return op.move(step, by, span=(a, b))


def parts(b):
    out = []

    def add(pid, name, motions=(), note="", objs=None, **kw):
        out.append(op.Part(pid, name, b.take(objs or pid), list(motions), note=note, **kw))

    def door(pid, step, note, a, c, deg):
        d = live.PARTS[pid]
        add(pid, d["name"], [op.hinge(step, live.HINGES[pid], live.UP, deg, (a, c))], note, ao=(640, 640))

    def off(step, x, y, z, t0, t1, front=True, lift=24, far=420):
        """A cover: up off its hooks, out, along the row to its place, and down to the floor."""
        k = (t1 - t0) / 10
        s = -1 if front else 1
        return [go(step, (0, 0, lift), t0, t0 + k), go(step, (0, s * far, 0), t0 + k, t0 + 3 * k), go(step, (x, 0, 0), t0 + 3 * k, t0 + 8 * k),
                go(step, (0, s * (y - far), 0), t0 + 8 * k, t0 + 9 * k), go(step, (0, 0, z - lift), t0 + 9 * k, t1)]  # fmt: skip

    big, good, mid, low = (1024, 1024), (768, 768), (448, 448), (256, 256)
    add("frame", "System rack", note="The frame of the machine: power below, two cages of cards back to back above, and the system backplane between them.", ao=(1280, 1280), mates=("cards", "supplies"))  # fmt: skip
    add("cards", "Cards of the front cage", note="One more processor card, five memory cards and the regulators of the processors.", ao=big, mates=("frame",))  # fmt: skip
    add("cards_rear", "Cards of the rear cage", note="One more processor card, ten memory cards, the clock card and the card of the power control network.", ao=big, mates=("frame",))  # fmt: skip
    add("supplies", "Blowers, supplies and regulators", note="Nine power regulators sit on the shelf under the cards. The blowers and the bulk supplies below them can be changed while the machine runs; the sixth supply place is closed by a plate.", ao=good, mates=("frame",))  # fmt: skip
    left = -(CEC - lay.UNITS["io2"]) - 640
    add("panel_front_upper", "Upper front cover", off(1, left, 330, -(lay.SPLIT + 2), 0, 0.6), "It hangs on hooks: lift it and pull. The little door covers the operator panel.", ao=good)  # fmt: skip
    add("panel_front_lower", "Lower front cover", off(1, left - 620, 330, -lay.FOOT, 0.4, 1), "Air goes in through its perforated fields.", ao=good)  # fmt: skip
    x1, z0 = lay.PANEL[1], (lay.PANEL[2] + lay.PANEL[3]) / 2
    add("operator", "Operator panel", [op.hinge(2, (CEC + x1 + 26, lay.Y0 + 22, z0), live.UP, 152, (0, 0.3))], "Two lines of text, three buttons and the power switch. Two screws hold it; its battery keeps the clock running.", ao=mid)  # fmt: skip
    for k, (zone, name, note) in enumerate((("cards", "Shield over the cards", "These plates keep radio noise in and lead the cooling air."), ("regulators", "Shield over the regulators", "It closes the shelf of the power regulators."), ("power", "Shield over the power supplies", "It covers the blowers and the bulk supplies."))):  # fmt: skip
        z = plan.SHIELDS[zone][0]
        add(f"shield_{zone}", name, off(2, left - 40 - 560 * (k == 1), 640 + 160 * (k == 2), -z, 0.4 + 0.08 * k, 0.84 + 0.08 * k, lift=6, far=560), note, ao=mid)  # fmt: skip
    add("blower", "Blower 1", [go(3, (0, -560, 0), 0, 0.5)], "One of four. A round guard covers the fan, which blows up through the cards.", ao=mid)  # fmt: skip
    add("bulk", "Bulk power supply", [go(3, (0, -440, 0), 0.25, 0.75)], "One of five. One more than needed is always fitted, so that any of them may fail.", ao=mid)  # fmt: skip
    add("regulator", "Power regulator", [go(3, (0, -470, 0), 0.5, 1)], "It makes the low voltage for some of the cards. The front is a finned heat sink.", ao=low)  # fmt: skip
    add("memory", "Memory card", [go(4, (0, -560, 0), 0, 0.6)], "Sixteen of these, in groups of four, held up to 64 gigabytes.", ao=mid)  # fmt: skip
    add("processor", "Processor card", [go(4, (0, -500, 0), 0.4, 1)], "Six RS64 III processors at 450 MHz, each with 8 megabytes of cache. Four such cards make the 24 processors. IBM shows the card only shut in its cover, so it stays shut here.", ao=mid)  # fmt: skip
    add(
        "rack_io2",
        "Second I/O rack",
        note="It holds the third and the fourth I/O drawer. It is the same as the first one inside, so its doors stay shut.",
        ao=(1280, 1280),
    )
    add("rack_io1", "First I/O rack", note="The upper drawer is the primary one. The plate on the floor keeps the rack from tipping when a drawer is pulled out.", ao=(1280, 1280), mates=("drawer",))  # fmt: skip
    door("door_front_io1", 5, "Most of it is perforated sheet.", 0.1, 0.6, 88)
    add("drawer", "Primary I/O drawer", note="It holds the start-up disks, the drives, the service processor and fourteen PCI slots.", ao=big, mates=("rack_io1",))  # fmt: skip
    add("media_cover", "Cover of the drives", [go(5, (0, -300, 0), 0.6, 0.85), go(5, (0, 0, -470), 0.85, 1)], "Two captive screws hold it. The small window shows start-up codes.", ao=mid)  # fmt: skip
    add("disk_cover", "Cover of the disks", [go(5, (0, -230, 0), 0.6, 0.85), go(5, (0, 0, -470), 0.85, 1)], "Twelve hot-swap disks sit behind it.", ao=mid)  # fmt: skip
    add("drawer_blower", "Blower of the drawer", [go(6, (0, -330, 0), 0, 0.5)], "One of three. It can be changed while the drawer runs.", ao=mid)  # fmt: skip
    add("disk", "Hot-swap disk", [go(6, (0, -300, 0), 0.2, 0.7)], "The latch across its front turns to let it out.", ao=low)  # fmt: skip
    add("cdrom", "CD-ROM drive", [go(6, (0, -290, 0), 0.35, 0.85)], "AIX was installed from here.", ao=low)
    add("tape", "Tape drive", [go(6, (0, -220, 0), 0.5, 1)], "For backups. Which drive a machine had was the customer's choice.", ao=low)  # fmt: skip
    right = 900
    add("panel_rear_upper", "Upper rear cover", off(7, right, 560, -(lay.SPLIT + 2), 0, 0.4, False), "It hangs on hooks like those at the front.", ao=good)  # fmt: skip
    add("panel_rear_lower", "Lower rear cover", off(7, right + 620, 560, -lay.FOOT, 0.15, 0.55, False), "The cables leave under its edge.", ao=good)  # fmt: skip
    door("door_rear_io1", 7, "A plain door with louvres along its top.", 0.3, 0.7, 108)
    add("cables_rack", "Cables of the racks", note="The thick black ones join the drawers to the system rack in loops, so that a broken cable does not cut a drawer off.")  # fmt: skip
    add("cables_drawer", "Cables of the primary drawer", [go(7, (0, 90, 0), 0.7, 0.75), go(7, (0, 760, 0), 0.75, 1)], "Mains leads, remote I/O, power control, the operator panel, and the console's display, keyboard and mouse.")  # fmt: skip
    add("cables_hub", "Cables of the hub card", [go(8, (0, 60, 0), 0.32, 0.36), go(8, (0, 640, 0), 0.36, 0.5)], "Eight remote I/O cables and two thin leads of the power control network. Mark each one before unplugging it.")  # fmt: skip
    add("shields_rear", "Rear shields", off(8, right + 100, 860, -plan.SHIELDS["power"][0], 0, 0.32, False, 6, 700), "Openings let the cables of the hub card and the clock card through.", ao=mid)  # fmt: skip
    add("ac_box", "AC box", [go(8, (0, 470, 0), 0.5, 0.85)], "The mains comes in here.", ao=mid)
    add("blower_rear", "Blower 3", [go(8, (0, 440, 0), 0.5, 0.85)], "The rear pair cools the rear cage.", ao=mid)
    add("hub", "I/O hub card", [go(8, (0, 520, 0), 0.55, 0.95)], "All data between the system rack and the I/O drawers goes through its eight sockets.", ao=mid)  # fmt: skip
    add("processor_rear", "Processor card, rear cage", [go(8, (0, 450, 0), 0.55, 1)], "Two of the four processor cards sit in the rear cage.", ao=mid)  # fmt: skip
    add("access_panel", "Access panel", [go(9, (0, 130, 0), 0, 0.1), go(9, (0, 0, 330), 0.1, 0.3)], "It comes off before the tray can move.", ao=low)  # fmt: skip
    add("io_tray", "I/O tray", [go(9, (0, 500, 0), 0.3, 0.8)], "The I/O board with fourteen PCI slots. Two Ultra SCSI adapters and an Ethernet adapter are fitted; which slots they used is an estimate.", ao=big)  # fmt: skip
    add(
        "supply",
        "Power supply of the drawer",
        [go(9, (0, 620, 0), 0.5, 1)],
        "One of two; the drawer runs on either.",
        ao=mid,
    )
    add("supply_fans", "Fans of the supply", [go(10, (0, -90, 0), 0, 0.5)], "A pair of fans that also cools the disks. It moves over to the new supply.", ao=mid, parent="supply")  # fmt: skip
    add("graphics", "Graphics adapter", [go(10, (0, 0, 190), 0.1, 0.6)], "For the display on the table.", ao=low, parent="io_tray")  # fmt: skip
    add("service_processor", "Service processor", [go(10, (0, 0, 150), 0.4, 0.9)], "A small computer of its own that starts the machine, watches over it and can call for service.", ao=low, parent="io_tray")  # fmt: skip
    return {"parts": out, "steps": STEPS, "replaces": ["covers", "cabinet", "inside"], "at": (0, 0, 0), "cables": []}
