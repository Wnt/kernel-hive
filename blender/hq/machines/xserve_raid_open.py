"""The Xserve RAID taken apart in the order of Apple's service guide. The closed model gives every outside part; this file adds the inside.
Sources, sizes and estimates: xserve_raid.sources.md, "Inside". Parts are drawn in the unit's own frame and moved to its place on the desk.

The unit stands free on the desk here (xserve_raid_layout.AT): the machine that it belongs to lists it under its own "open", so the hall puts
the rest of the set away, for the parts need the whole desk."""

import commodore as cbm
import openable as op
import pipeline as pl

from machines import merge, place
from machines import xserve_raid_inart as inart
from machines import xserve_raid_layout as lay
from machines import xserve_raid_units as unit

STEPS = ["Pull out the fourteen drive modules", "Fold down the handles and slide out the two power supplies", "Swing out the levers, slide out the cooling modules and the RAID controllers",
         "Squeeze the latches and take out the two cache batteries", "Undo the screws in the side walls, slide the cover back and lift it off", "Unplug the ribbon cable and the lock switch, then take off the bezel",
         "Turn up the drive cage and lift out the midplane", "Take the boards and the light pipes off the bezel", "Unplug the rear cables, unscrew the two small panels", "Open a RAID controller: lid, processor card, memory, board"]  # fmt: skip
CLEAR = 165.0  # a part is carried this high above the desk
OUT = 225.0  # how far a drive module comes forward
BACK = 262.0  # and everything else backwards


def open_art(a):
    return {"inside": inart.artwork(a)}


def materials(m, a):
    m["inside"] = pl.material("raidinside", "#ffffff", 0.5, tex=f"{a}/raid_inside.png")
    m["inmetal"] = pl.material("raidinmetal", "#ffffff", 0.36, 0.5, tex=f"{a}/raid_inside.png")
    return m


def box(objs):
    v = [o.matrix_basis @ p.co for o in objs for p in o.data.vertices]
    return [min(p[i] for p in v) for i in range(3)], [max(p[i] for p in v) for i in range(3)]


class Desk:
    """Works out the way of every part to its place in lay.REST, and remembers where it then lies."""

    def __init__(self):
        self.lies, self.gone = {}, {}

    def carry(self, pid, objs, step, t0, t1, first=(), spin=None, parent=None, cut=0.3, over=CLEAR, to=None, foot=0.3):
        """`first`: moves out of its seat, one after another. Then up, across and down; `spin` = (axis, degrees) on the way across."""
        lo, hi = box(objs)
        was = self.gone.get(parent, (0, 0, 0))  # the parent has carried it so far
        mid = [(p + q) / 2 for p, q in zip(lo, hi, strict=True)]
        half = [(q - p) / 2 for p, q in zip(lo, hi, strict=True)]
        if spin:
            i = spin[0].index(1)
            a, b = (j for j in range(3) if j != i)
            if spin[1] % 180:
                half[a], half[b] = half[b], half[a]
        x, y = to or lay.REST[pid]
        out = [sum(v[i] for v in first) for i in range(3)]
        here = [mid[i] + was[i] + out[i] for i in range(3)]
        top = max(over + half[2], here[2])
        cut, w, motions = cut if first else 0.0, t1 - t0, []
        up, down = cut + (1 - cut) * 0.3, cut + (1 - cut) * 0.72

        def go(p, q, v):
            if max(map(abs, v)) > 0.01:
                motions.append(op.move(step, tuple(v), span=(t0 + w * p, t0 + w * q)))

        for n, v in enumerate(first):
            go(cut * n / len(first), cut * (n + 1) / len(first), v)
        go(cut, up, (0, 0, top - here[2]))
        go(up, down, (x - here[0], y - here[1], 0))
        go(down, 1, (0, 0, half[2] + foot - top))
        if spin:
            motions.append(op.hinge(step, tuple(mid), *spin, span=(t0 + w * up, t0 + w * down)))
        end = [x, y, half[2] + foot]
        self.gone[pid] = tuple(e - m for e, m in zip(end, mid, strict=True))
        self.lies[pid] = (x - half[0], y - half[1], x + half[0], y + half[1])
        return motions


def open_kit(a, arts):
    from machines import xserve_raid as whole

    old = op.closed(whole.build(a, arts), "unit")
    m = materials({q.name.split(".")[0]: q for q in pl.bpy.data.materials}, a)
    was = {}
    for o in old["unit"]:
        was.setdefault(o["part"], []).append(o)
    was["cover"], was["front"] = old["panel_cover"], [*was.pop("bezel"), *was.pop("buttons")]
    spare = {"alu": arts["swatch"]["plate"], "steel": arts["swatch"]["tin"]}
    for n in (*(f"drive_{i + 1}" for i in range(14)), "battery_left", "battery_right", "id_panel", "power_panel"):
        for o in was[n]:  # one material less for each of the many small parts
            merge([o], [(m["matt"], m["sheet"])])
        cbm.swatch(was[n], spare, m["sheet"])
    for objs in was.values():
        merge(objs, [(m["matt"], m["sheet"])])
        place(objs, lay.AT)
    desk, parts = Desk(), []

    def part(pid, name, new, step, t0, t1, note, have=None, ao=None, parent="housing", rests=(), **kw):
        objs = [*was.get(have or pid, ()), *place(new, lay.AT)]
        motions = desk.carry(pid, objs, step, t0, t1, parent=parent, **kw)
        parts.append(op.Part(pid, name, objs, motions, parent=parent, note=note, ao=ao, rests=rests))

    parts.append(op.Part("housing", "Bottom housing", [*was["chassis"], *place(unit.housing(m, arts), lay.AT)], [], ao=(1024, 1024),
                         note="Three rack units high. A frame in the middle holds the controllers and the cooling modules."))  # fmt: skip
    for i in range(14):
        n = i % 7
        t = 0.06 * n + (0.03 if i > 6 else 0)
        objs = was[f"drive_{i + 1}"]
        low = box(objs)[0][2]
        go = [op.move(1, (0, -OUT, 0), (t, t + 0.42)), op.move(1, (0, 0, 0.3 - low), (t + 0.42, t + 0.55))]
        side = "upper" if i < 7 else "lower"
        note = f"A 3.5-inch Ultra ATA disk in its carrier. Drives {'1 to 7' if i < 7 else '8 to 14'} belong to the {side} controller."
        parts.append(op.Part(f"drive_{i + 1}", f"Drive module {i + 1}", objs, go, parent="housing", note=note))
    rear = (0, BACK, 0)
    for i, (n, word) in enumerate((("left", "left"), ("right", "right"))):
        part(f"supply_{n}", f"Power supply, {word}", unit.supply_box(m, arts, n), 2, 0.3 * i, 0.7 + 0.3 * i, "One supply is enough to run the unit; the other takes over if it fails.", first=(rear,), ao=(256, 256))  # fmt: skip
    for i, (n, word) in enumerate((("a", "upper"), ("b", "lower"))):
        part(f"cooling_{n}", f"Cooling module, {word}", unit.cooling_box(m, arts, n), 3, 0.18 * i, 0.46 + 0.18 * i, "Its blowers draw air through the drives and out at the rear.", first=(rear,), ao=(256, 256))  # fmt: skip
    part("controller_b", "RAID controller, lower", unit.controller_tray(m, arts, "b") + unit.controller_board(m, arts, "b") + unit.controller_lid(m, arts, "b"), 3, 0.36, 0.82, "Runs drives 8 to 14. It has its own Fibre Channel, Ethernet and serial port.", first=(rear,), ao=(256, 256))  # fmt: skip
    part("controller_a", "RAID controller, upper", unit.controller_tray(m, arts, "a"), 3, 0.54, 1.0, "Runs drives 1 to 7. The two controllers share no data path.", first=(rear,), ao=(256, 256))  # fmt: skip
    for i, n in enumerate(("left", "right")):
        part(f"battery_{n}", f"Cache battery, {n}", unit.battery_box(m, arts, n), 4, 0.3 * i, 0.7 + 0.3 * i, "Keeps what a controller has not yet written to disk through a power failure.", first=(rear,))  # fmt: skip
    # the cover ends on its long edge at the back of the desk
    lay.REST["cover"] = (lay.AT[0], 466.0)
    part("cover", "Cover", [], 5, 0, 1, "Eight screws hold it on either side. It slides back a little before it lifts off.", first=((0, 14, 0),), cut=0.12, spin=((1, 0, 0), 90), over=330.0, ao=(512, 512))  # fmt: skip
    part(
        "lock_switch",
        "Lock switch",
        unit.lock_switch(m, arts),
        6,
        0.2,
        0.6,
        "Tells the controllers whether the enclosure is locked.",
    )
    part("bezel", "Bezel", [], 6, 0.5, 1, "Cast aluminium, with pockets for the boards of the front panel.", have="front", first=((0, -8, 0),), cut=0.12, ao=(1024, 512))  # fmt: skip
    # the front half turns up and stands in the front of the housing, so that the midplane is free
    y0 = box(was["chassis"])[0][1]
    part("drive_cage", "Drive cage", unit.drive_cage(m, arts), 7, 0, 0.5, "The whole front half of the chassis turns up on its edge.", spin=((1, 0, 0), 90), to=(lay.AT[0], y0 + 12 + 62), over=150.0, foot=1.6, ao=(512, 512))  # fmt: skip
    note = "Joins the midplane to the three boards behind the bezel. It runs through a hole in the roof and stays with the cage."
    objs = place(unit.front_cable(m, arts), lay.AT)
    parts.append(op.Part("front_cable", "Front panel cable", objs, [], parent="drive_cage", note=note))
    part("midplane", "Midplane", unit.midplane(m, arts), 7, 0.45, 1, "All drives and modules plug into this one board; no cable runs between them.", first=((0, -4, 0),), cut=0.08, spin=((1, 0, 0), -90), over=250.0, ao=(512, 256))  # fmt: skip
    kid = {"parent": "bezel", "first": ((0, 14, 0),), "cut": 0.15}
    part("board_left", "Left front panel board", unit.panel(m, arts, "left"), 8, 0, 0.5, "Buttons, the light of the lock and four status lamps.", spin=((1, 0, 0), -90), **kid)  # fmt: skip
    part("board_right", "Right front panel board", unit.panel(m, arts, "right"), 8, 0.12, 0.62, "Four more status lamps. The lock switch plugs in here.", spin=((1, 0, 0), -90), **kid)  # fmt: skip
    part("board_centre", "Centre front panel board", unit.panel(m, arts, "centre"), 8, 0.24, 0.74, "Two rows of 23 lamps show the traffic with the hosts.", spin=((0, 1, 0), 90), over=230.0, **kid)  # fmt: skip
    kid["first"] = ((0, 12, 0),)
    part("pipes_left", "Left light pipes", unit.pipes(m, arts, "left"), 8, 0.5, 0.9, "Clear plastic that leads the light of the lamps to the front.", spin=((1, 0, 0), -90), **kid)  # fmt: skip
    part("pipes_right", "Right light pipes", unit.pipes(m, arts, "right"), 8, 0.55, 0.95, "The same for the four lamps on the right.", spin=((1, 0, 0), -90), **kid)  # fmt: skip
    part("pipes_centre", "Centre light pipes", unit.pipes(m, arts, "centre"), 8, 0.6, 1, "One long strip for each row of lamps.", spin=((0, 1, 0), 90), over=230.0, **kid)  # fmt: skip
    part("button_carrier", "Button carrier", unit.button_carrier(m, arts), 8, 0.45, 0.85, "Springs of black plastic behind the identifier and mute buttons.", spin=((1, 0, 0), -90), **kid)  # fmt: skip
    for i, (s, n) in enumerate(((1, "left"), (-1, "right"))):
        part(f"rear_cable_{n}", f"Rear panel cable, {n}", unit.rear_cable(m, arts, s), 9, 0.1 * i, 0.5 + 0.1 * i, "Lies in the trough beside the centre frame.", spin=((0, 0, 1), 90))  # fmt: skip
    part("id_panel", "Identifier panel", unit.rear_board(m, arts, 1), 9, 0.35, 0.85, "Identifier and mute buttons for whoever stands behind the rack.", first=((0, -3, 0),), cut=0.1)  # fmt: skip
    part("power_panel", "Power button panel", unit.rear_board(m, arts, -1), 9, 0.5, 1, "The power button is at the rear, out of the way.", first=((0, -3, 0),), cut=0.1)  # fmt: skip
    kid = {"parent": "controller_a", "ao": (256, 256)}
    part(
        "lid_a",
        "Controller lid",
        unit.controller_lid(m, arts, "a"),
        10,
        0,
        0.45,
        "The small field of holes lets warm air out.",
        **kid,
    )
    part("card_a", "Processor card", unit.cpu_card(m, arts, "a"), 10, 0.25, 0.65, "A PowerPC MPC855T looks after the network, the lamps and the alarms.", parent="controller_a")  # fmt: skip
    part("memory_a", "Cache memory", unit.memory(m, arts, "a"), 10, 0.4, 0.8, "An SDRAM module: the cache of this controller.", parent="controller_a", first=((-14, 0, 2.6),), cut=0.15)  # fmt: skip
    part("board_a", "Controller board", unit.controller_board(m, arts, "a"), 10, 0.55, 1, "Four HighPoint chips drive the seven disks. The beige connectors plug into the midplane.", first=((0, -14, 0),), cut=0.15, **kid)  # fmt: skip
    report(desk.lies, box(was["chassis"]))
    return {"parts": parts, "steps": STEPS, "replaces": [], "at": (0, 0, 0)}


def report(lies, chassis):
    """Says at build time whether the parts on the desk are clear of one another, of the unit and of the edge."""
    (x0, y0, _), (x1, y1, _) = chassis
    q = lies | {
        "housing": (x0, y0, x1, y1),
        "drives": (lay.AT[0] - 222, y0 - 8.4 - OUT, lay.AT[0] + 222, y0 - 8.4 - OUT + 206),
    }
    names = sorted(q)
    print(
        "[hq] parts lie between x, y",
        *(round(f(v[i] for v in q.values())) for i, f in enumerate((min, min, max, max))),
        flush=True,
    )
    for i, a in enumerate(names):
        c = q[a]
        if c[0] < -725 or c[2] > 725 or c[1] < -525 or c[3] > 486:
            print("[hq] OUT", a, [round(v) for v in c])
        for b in names[i + 1 :]:
            d = q[b]
            gap = max(d[0] - c[2], c[0] - d[2], d[1] - c[3], c[1] - d[3])
            if gap < 5 and {a, b} != {"housing", "drive_cage"}:
                print("[hq] CLOSE", a, b, round(gap, 1))


__all__ = ["open_art", "open_kit"]
