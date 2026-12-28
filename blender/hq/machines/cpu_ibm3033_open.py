"""The IBM 3033 Processor taken apart: doors, a blower, a board with its cards, a regulator, a power supply, gate A of frame 05.

From IBM's books: the swings of the doors and of the gates of frame 05 (GC22-7004-14, INST 400), what is a unit of its own (INST 291, INST
360, REMOV 30). How far a part is drawn out and where it is laid down is our own choice.
"""

import random

import geo
import openable as op
from machines import cpu_ibm3033_case as case
from machines import cpu_ibm3033_detail as det
from machines import cpu_ibm3033_gate as gates
from machines import cpu_ibm3033_layout as lay
from machines import cpu_ibm3033_power as power
from machines.cpu_ibm3033_art import FLAT
from machines.cpu_ibm3033_kit import K, swatch
from machines.cpu_ibm3033_layout import COL, DUCT, FRAMES, FRONT, GAP, PLANE, REG, row_top, x

STEPS = (
    "Open the front doors",
    "Lift the doors off and stand them at the two sides",
    "Lift the top of frame 02 off and take a blower down",
    "Take the cover off a board in frame 03",
    "Unplug a board in frame 02 and draw it out",
    "Pull one card out of the board",
    "Draw a voltage regulator out and turn it round",
    "Unbolt the cables of power supply PS5 and draw it out",
    "Lift the cover off the supply and set it on the floor",
    "Open the covers of frames 01 and 05",
    "Swing gate A of frame 05 out",
)
PULL = (1, 1)  # column and row of the board that comes out of frame 02
TURN = (2, 2)  # and of the regulator
BARE = (2, 2)  # the board in frame 03 that loses its cover
SOCKET = 7


def kit(a, arts, closed):
    import bpy

    sort = {}
    m = {n: bpy.data.materials[n] for n in FLAT}  # the plain colours that build() made
    for g in ("shell", "inside"):
        for o in closed[g]:
            sort.setdefault(o["part"], []).append(o)
    mat = m["print"] = closed["shell"][0].data.materials[0]
    for n in ("gate_02", "gate_03", "inside_04", "housing_02", "inside_08", "front_05_left", "front_05_right"):
        for o in sort.pop(n):
            bpy.data.objects.remove(o)

    def draw(name, fn):
        k = K(arts, mat)
        fn(k)
        return [k.out(name)]

    gx = lay.GATE_X["02"]
    px, pz = gx + COL * PULL[0], row_top(PULL[1])
    rx, rz = gx + COL * TURN[0], row_top(TURN[1])
    new = {}

    def gate_02(k):
        gates.gate(k, "02", False, coarse=False, without=(PULL,), loose=(TURN,))
        gates.backs(k, "02")
        det.blower(k, *spot(0))

    def spot(i):
        x0, x1, y0, y1 = FRAMES["02"]
        return x0 + (x1 - x0) * (0.2825, 0.7075)[i], (y0 + y1) / 2, 1818

    rnd = random.Random(2)

    def cards_02(k):
        for c, r, q, z in gates.places("02"):
            if (c, r) != PULL:
                for i in range(12):
                    if rnd.random() > 0.05:
                        det.card_edge(k, det.card_x(q, i), z, i, rnd)

    def board(k):
        det.board(k, px, pz, SOCKET)
        for i in range(12):
            if i != SOCKET:
                det.card_edge(k, det.card_x(px, i), pz, i, rnd)

    bx, bz = lay.GATE_X["03"] + COL * BARE[0], row_top(BARE[1])

    def gate_03(k):
        gates.gate(k, "03", True, coarse=True, bare=(BARE,))
        gates.backs(k, "03")
        for i in range(12):
            det.card_edge(k, det.card_x(bx, i), bz, i, rnd)

    _, p0, p1, z0, z1 = next(s for s in lay.SUPPLIES if s[0] == "PS5")
    box = (lay.x4(p0) + 3, lay.x4(p1) - 3, z0 + 5, z1 - 5, power.Y0)

    def ps5(k):
        det.supply_inside(k, box)
        det.supply_end(k, "PS5", box)

    new["gate_02"] = draw("gate_02", gate_02)
    new["cards_02"] = draw("cards_02", cards_02)
    new["plugs"] = draw("plugs", lambda k: gates.jumpers(k, px + DUCT[0], pz, PULL[1], False))
    new["board"] = draw("board", board)
    new["card"] = draw("card", lambda k: det.card_full(k, det.card_x(px, SOCKET), pz, SOCKET))
    new["regulator"] = draw("regulator", lambda k: det.regulator(k, rx, rz))
    new["blower"] = draw("blower", lambda k: det.blower(k, *spot(1)))
    new["housing_02"] = case.hollow(m, arts, mat)
    new["gate_03"] = draw("gate_03", gate_03)
    new["cover_03"] = draw(
        "cover_03", lambda k: det.cover_open(k, bx, bz, gates.NAMES["03"][BARE[0]] + str(BARE[1] + 1))
    )
    new["inside_04"] = draw("inside_04", lambda k: power.frame_04(k, True, without=("PS5",)))
    new["ps5"] = draw("ps5", ps5)
    new["ps5_cover"] = draw("ps5_cover", lambda k: det.supply_cover(k, box))
    new["ps5_cables"] = draw("ps5_cables", lambda k: power.leads(k, "PS5", 5, False))
    new["inside_08"] = draw("inside_08", lambda k: power.frame_08(k, False))
    # frame 01: the same gate, turned a quarter, its cards towards the notch behind frame 03
    g1 = draw("gate_01", gate_01)
    c2, c1 = ((FRAMES[n][0] + FRAMES[n][1]) / 2 for n in ("02", "01"))
    d2, d1 = ((FRAMES[n][2] + FRAMES[n][3]) / 2 for n in ("02", "01"))
    geo.move(g1[0], (c1 - c2, d1 - d2, 0), (0, 0, -90), (c2, d2, 0))
    new["gate_01"] = g1
    a5, b5, c5, d5 = FRAMES["05"]
    m5, e5 = (a5 + b5) / 2, GAP / 2
    b1 = FRAMES["01"][1]
    new["door_05_left"] = case.leaf(m, arts, mat, "d05l", b1 + e5, m5 - e5, c5, "l")
    new["door_05_right"] = case.leaf(m, arts, mat, "d05r", m5 + e5, b5 - e5, c5, "r")
    ga = (b5 - 66 - 742, b5 - 66, c5 + 70)
    new["gate_05_a"] = draw("gate_05_a", lambda k: det.swing_gate(k, *ga))

    def inside_05(k):
        det.swing_gate(k, ga[0], ga[1], c5 + 230)
        det.swing_gate(k, a5 + 66, a5 + 66 + 742, c5 + 440, -1)
        det.swing_gate(k, a5 + 66, a5 + 66 + 742, c5 + 620, -1)
        k.slab(a5 + 4, b5 - 4, d5 - 60, d5 - 58, lay.FOOT, lay.TOP, "void")
        k.slab(a5 + 2, a5 + 4, c5 + 60, d5 - 60, lay.FOOT, lay.TOP, "void")
        det.tailgate(k, a5 + 70, ga[0] - 40, c5 + 110)

    new["inside_05"] = draw("inside_05", inside_05)
    mine = [o for obs in new.values() for o in obs]
    swatch(mine, arts, m)

    P, mv, hg = op.Part, op.move, op.hinge
    Z = (0, 0, 1)
    big, mid, small = (1024, 1024), (512, 512), (256, 256)
    parts = []
    # doors: left ones to the left side, right ones to the right side, one after another
    L0, R0 = x(-lay.END), x(216.5 + lay.END)
    order = [("door_04_left", 0, L0 - 690), ("door_04_right", 1, L0 - 460), ("door_03_left", 2, L0 - 230)]
    order += [
        ("door_02_right", 0, R0 + 760),
        ("door_02_left", 1, R0 + 540),
        ("door_08", 2, R0 + 320),
        ("door_03_right", 3, R0 + 150),
    ]
    words = {"04": "power supplies", "03": "logic", "08": "cables", "02": "logic"}
    for n, i, to in order:
        f, x0, x1, side = lay.DOORS[n]
        left = side == "l"
        at = (x0 + GAP / 2 if left else x1 - GAP / 2, FRONT, 900)
        n_of = 3 if "04" in n or n == "door_03_left" else 4
        s0, s1 = 0.05 + 0.55 * i / n_of, 0.05 + 0.55 * (i + 1) / n_of
        which = {"left": "Left door", "right": "Right door"}.get(n.split("_")[-1], "Door")
        note = {
            "door_04_left": "Folded sheet steel, 838 mm wide with its gap. IBM offered the covers in white, rose, blue, yellow, grey, brown and green.",
            "door_02_right": "The small plate with the eight bar logo sits on the outermost doors only.",
            "door_08": "Frame 08 is 470 mm wide, so it has a single door, hinged at the left as in IBM's plan.",
        }.get(
            n,
            "The doors of a frame are hinged at its outer edges and meet in the middle, where a coin turns the latch.",
        )
        parts.append(P(n, f"{which} of frame {f} ({words[f]})", sort[n], [hg(1, at, Z, -90 if left else 90), mv(2, (0, -16, 0), (0, 0.05)), mv(2, (to - at[0], 0, 0), (s0, s1)), mv(2, (0, 850, 0), (0.62, 1))], ao=mid, note=note))  # fmt: skip
    frames = [o for n in lay.FRAMES for o in sort[f"frame_{n}"]]
    covers = [o for n, obs in sort.items() if n.startswith(("rear_", "end_", "cover_07")) for o in obs]
    covers += [o for n in lay.FRAMES if n != "02" for o in sort[f"housing_{n}"]]
    side = sort["side_01"]
    left = [next(o for o in side if o.name.startswith(n)) for n in ("side_01_0", "side_01_1")]
    covers += [o for o in side if o not in left]
    b = spot(1)
    a1, _, c1f, d1f = FRAMES["01"]
    parts += [
        P("frames", "Seven frames on casters", frames, ao=big, note="Welded square tube. The frames travel one by one and are bolted together in the shape of an H, 5.6 m wide. Frames 06 and 14 belong to options and are missing here."),
        P("covers", "Covers that stay in place", covers, ao=big, note="End covers and top housings are white whatever the colour of the doors. Dark grids let the air out over the frames with supplies and channels, raised grilles over the logic frames."),
        P("housing_02", "Top housing of frame 02", new["housing_02"], [mv(3, (0, 0, 430), (0, 0.4))], ao=mid, note="It covers two blowers and leads their air out through two raised grilles."),
        P("blower", "Blower of frame 02", new["blower"], [mv(3, (0, 0, 150), (0.35, 0.5)), mv(3, (0, FRONT - 420 - b[1], 0), (0.5, 0.75)), mv(3, (150, 0, 0), (0.6, 0.75)), mv(3, (0, 0, -150 - b[2] + 2), (0.75, 1))], ao=mid,
          note="Blowers above and below the boards drive room air through the cards. A thermal switch on the screen warns when the air gets too hot. The form of the blower is our estimate."),
        P("gate_02", "Gate A of frame 02", new["gate_02"], ao=(2048, 2048), note="Four columns A to D of five boards, with a column of regulators beside each. Water from the 3037 runs through the copper pipes to the regulators and to four heat exchangers between the rows; the cards are cooled by air."),
        P("cards_02", "Cards of gate A", new["cards_02"], note="Logic and storage chips sit on cards in square metal modules, and the cards stand in sockets on the boards. We drew twelve cards on a board; the real number is not in our sources."),
        P("plugs", "Flat cables of the board", new["plugs"], [mv(5, (0, -150, 0), (0, 0.2)), mv(5, (8, 0, 0), (0.2, 0.35))], note="Flat signal cables, called tri-lead, plug into the edges of a board. One wire between two grounded ones keeps the pulses clean."),
        P("board", "Logic board", new["board"], [mv(5, (0, -600, 0), (0.35, 1))], ao=mid, note="The back of a board carries the pins, wired in yellow. The run of the wires is drawn by a rule. The look follows a board of an older System/370."),
        P("card", "Logic card", new["card"], [mv(6, (0, -130, 0), (0, 0.4)), mv(6, (170, 0, 130), (0.4, 1)), hg(6, (det.card_x(px, SOCKET), PLANE - 60, pz - 93), Z, -72, (0.4, 1))], parent="board", ao=small, note="A faulty card is pulled out by its black handles and a good one put in its place. The square cans hold the chips; which ones sit where is not copied from a real card."),
        P("regulator", "Voltage regulator with cold plate", new["regulator"], [mv(7, (0, -470, 0), (0, 0.55)), hg(7, (rx + (REG[0] + REG[1]) / 2, PLANE - 112, rz - 95), Z, -76, (0.5, 1)), mv(7, (90, -80, 0), (0.55, 1))], ao=mid,
          note="It makes the exact voltage for its board from the supply next to it. Its power transistors sit on a copper plate through which water runs. The look follows a regulator of a System/370 of 1974."),
        P("gate_03", "Gate A of frame 03", new["gate_03"], ao=(2048, 2048), note="The second half of the instruction processor's logic and storage. At its left stands the dc bus: copper bars K to A in five sections, fed by cables from the supplies in frame 04."),
        P("cover_03", "Cover of a board", new["cover_03"], [mv(4, (0, -430, 0), (0, 0.6)), mv(4, (-120, 0, -40), (0.6, 1)), hg(4, (bx + 169, PLANE - 60, bz - 95), Z, -38, (0.6, 1))], ao=small, note="Tinned sheet that keeps the air stream between the cards. Such covers are seen on the gates of a 3803 of the same family; for the 3033 they are our estimate."),
        P("inside_04", "Power supplies of frame 04", new["inside_04"], ao=(2048, 2048), note="PS5 to PS9 in the middle, PS1 to PS4 at the right, PS10 and the transformers TR1 to TR3 at the lower left, logic gate A1 above. Places after IBM's figure for 16 MB machines; the blowers and the faces of the supplies are partly our estimate."),
        P("ps5_cables", "Output cables of PS5", new["ps5_cables"], [mv(8, (0, -80, 0), (0, 0.1)), hg(8, (lay.x4(0.647), power.Y0 - 42, z0), Z, 180, (0.1, 0.3)), mv(8, (0, 80, 0), (0.3, 0.4))], ao=small, note="Two pairs of heavy cables run to bars J and F of the dc bus in frame 03."),
        P("ps5", "Power supply PS5", new["ps5"], [mv(8, (0, -690, 0), (0.4, 1))], ao=mid, note="It gives +3.3 V for storage. The two blocks E1 and E2 at its right end are its outputs. IBM's figures show only its outline, so the parts inside are our estimate."),
        P("ps5_cover", "Cover of PS5", new["ps5_cover"], [mv(9, (0, 0, 330), (0, 0.3)), mv(9, (-540, 0, 0), (0.3, 0.5)), mv(9, (0, 0, 2 - z0 - 5 - 330), (0.5, 0.85)), mv(9, (540, 0, 0), (0.85, 1))], parent="ps5", ao=small, note="Perforated sheet over the front and the top."),
        P("inside_08", "Cables between the frames", new["inside_08"], ao=big, note="Frame 08 has no logic. Here the flat cables of frames 01, 02 and 03 meet at tailgates: 63 plugs at frame 03, 60 at frame 01, 12 on the box at the floor."),
        P("side_01_a", "Left cover of frame 01, near frame 08", left[:1], [hg(10, (a1, c1f + 4, 900), Z, 90)], ao=mid, note="Frame 01 stands behind frame 08, so its long sides look into the notches of the H. IBM's plan draws the swing of this cover, 803 mm."),
        P("side_01_b", "Left cover of frame 01, near frame 07", left[1:], [hg(10, (a1, d1f, 900), Z, -90)], ao=mid, note="The two covers meet in the middle of the frame, like the doors in front."),
        P("gate_01", "Gate A of frame 01", new["gate_01"], ao=mid, note="The third logic gate, with 20 board places like the others."),
        P("door_05_left", "Left front door of frame 05", new["door_05_left"], [hg(10, (b1 + e5, c5, 900), Z, -88)], ao=mid, note="Frame 05 holds the channels, which move data between storage and the disk and tape control units."),
        P("door_05_right", "Right front door of frame 05", new["door_05_right"], [hg(10, (b5 - e5, c5, 900), Z, 92)], ao=mid, note="Doors of this frame are 762 mm wide."),
        P("inside_05", "Channel gates B, C and D", new["inside_05"], ao=big, note="Frame 05 has four gates one behind the other. D swings out to the rear in the same way as A to the front. At the left are the tailgates where the channel cables arrive from under the floor."),
        P("gate_05_a", "Gate A of frame 05", new["gate_05_a"], [hg(11, (ga[1] + 10, ga[2] - 6, 900), Z, 90)], ao=mid, note="It turns on its right edge into the open space beside frame 01. The number of boards is our estimate."),
    ]  # fmt: skip
    return {"parts": parts, "steps": STEPS, "replaces": ["shell", "inside"], "at": (0, 0, 0)}


def gate_01(k):
    gates.gate(k, "02", False)
    x0, x1, _, _ = FRAMES["02"]
    k.slab(x0 + 60, x1 - 60, lay.IN1 + 1, lay.IN1 + 3, lay.FOOT, lay.TOP, "void")
