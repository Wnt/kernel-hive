"""Frame 16 of the IBM 3037, the coolant distribution unit: heat exchanger, two pumps, valves, manifolds, expansion tank.

Places of the heat exchanger, the pumps and the panels: figures INST 200, REMOV 20 and REMOV 190 of part 8271600. The run of the pipes is an
ESTIMATE that keeps the valves of the figure in their order: pump, check valve, discharge gate valve; inlet gate valve before the pump.
"""

import math

from machines.pcdu_ibm3037.case import FY, U, XR, Y
from machines.pcdu_ibm3037.kit import Works

HX = (U(430), -120.0)
PUMPS = {"a": U(600), "b": U(215)}
AXIS = 228.0  # height of the pump shafts
RISE = 90.0  # y of the discharge pipes
BACK = 240.0  # y of the inlet pipes
R = 20.0
SUPPLY, RETURN = (U(650), -175.0), (U(650), 185.0)


def exchanger(k):
    x, y = HX
    k.turned(
        x,
        y,
        0,
        [(40, 560), (100, 600), (130, 604), (130, 622), (105, 624), (105, 1498), (124, 1500), (124, 1516)],
        "shell",
        "z",
        32,
    )
    k.turned(x, y, 0, [(130, 590), (130, 603)], "casting", "z", 32)
    for i in range(12):
        k.at(x, y, 603, 30 * i).bolts((117, 0, 20), r=6)
    k.at(0, 0, 0)
    for z in (780, 1240):  # straps
        k.turned(x, y, z, [(105, 0), (107, 0), (107, 24), (105, 24)], "zinc", "z", 32)
    # box at the side of the shell, as in the figure
    k.slab(x - 42, x + 42, y + 96, y + 168, 1376, 1452, "casting", 8)


def exchanger_cover(k):
    """Lid with the elbow and the plug for the hose of the demineralizer."""
    x, y = HX
    k.turned(x, y, 0, [(126, 1517), (128, 1519), (128, 1542), (124, 1548)], "shell", "z", 32)
    for i in range(8):
        k.at(x, y, 1548, 45 * i + 20).bolts((106, 0), r=6)
    k.at(0, 0, 0)
    k.bar(x, y, 0, 13, 1548, 1572, "brass", "z", 8)
    k.run([(x, y, 1570), (x, y, 1606), (x, y - 40, 1606)], 12, "brass", 12, 1.2)
    k.collar(x, y - 40, 1606, 16, "y", "brass", 14, 6)
    k.coupling(x, y - 46, 1606, "y", -1, True, 13)


def pump_bed(k, x):
    """Folded mounting plate on rubber feet with two saddles for the motor."""
    k.slab(x - 112, x + 112, -318, 210, 118, 122, "zinc2")
    for s in (-1, 1):
        k.slab(*sorted((x + s * 108, x + s * 112)), -318, 210, 96, 118, "zinc2")
        k.slab(*sorted((x + s * 112, x + s * 138)), -318, 210, 96, 99, "zinc2")
        for y in (-270, 160):
            k.bar(x + s * 124, y, 0, 13, 83, 96, "rubber", "z", 12)
            k.bar(x + s * 124, y, 0, 6, 99, 105, "bright", "z", 6)


def motor(k, x):
    k.bar(x, 0, AXIS, 80, -300, -36, "motor", "y", 28, 14)
    for y in (-262, -76):
        k.bar(x, 0, AXIS, 82, y, y + 5, "motor", "y", 28)
    for s in (-1, 1):  # feet
        k.slab(*sorted((x + s * 48, x + s * 96)), -232, -108, 122, 130, "motor")
        k.slab(*sorted((x + s * 48, x + s * 56)), -232, -108, 130, 176, "motor")
        for y in (-214, -126):
            k.bar(x + s * 80, y, 0, 7, 130, 137, "bright", "z", 6)
    k.slab(x - 40, x + 40, -218, -128, 300, 344, "motor", 4)  # terminal box
    k.slab(x - 42, x + 42, -220, -126, 344, 347, "motor")
    k.slab(x - 28, x + 28, -301.5, -300, AXIS - 18, AXIS + 18, "zinc")
    k.bar(x, 0, AXIS, 9, -36, -14, "bright", "y", 12)


def coupling(k, x):
    """Shaft coupling, open to the hand: it is turned to find out whether the pump runs free."""
    k.bar(x, 0, AXIS, 27, -22, -4, "steel", "y", 16)
    k.bar(x, 0, AXIS, 31, -4, 6, "rubber", "y", 8)
    k.bar(x, 0, AXIS, 27, 6, 22, "steel", "y", 16)


def casing(k, x):
    k.turned(x, 0, AXIS, [(12, 22), (34, 30), (50, 34), (100, 40), (104, 44), (104, 60)], "casting", "y", 28)
    k.turned(
        x, 0, AXIS, [(104, 61), (104, 74), (92, 82), (88, 118), (52, 132), (34, 134), (34, 176)], "casting", "y", 28
    )
    for i in range(8):
        a = math.radians(45 * i + 22)
        k.bar(x + 94 * math.cos(a), 0, AXIS + 94 * math.sin(a), 6, 36, 42, "bright", "y", 6)
    k.at(0, 0, 0)
    k.slab(x - 34, x + 34, 60, 120, 122, 140, "casting")
    k.bar(x, RISE + 10, 0, 27, AXIS + 70, AXIS + 126, "casting", "z", 16)
    k.collar(x, RISE + 10, AXIS + 132, 32, "z", "brass", 14)
    k.collar(x, 182, AXIS, 36, "y", "brass", 16)
    # drain socket at the lowest point and the arrow for the direction
    k.bar(x - 60, 100, AXIS - 66, 9, x - 96, x - 60, "brass", "x", 8)
    k.collar(x - 100, 100, AXIS - 66, 12, "x", "bright", 14)
    k.slab(x - 26, x + 26, 131, 132.5, AXIS + 40, AXIS + 50, "red")


def pipes(k):
    y1 = RISE + 10
    for x in PUMPS.values():
        # inlet: down through the gate valve, forward into the pump
        k.run([(x, 186, AXIS), (x, BACK, AXIS), (x, BACK, 520)], R, "pipe", 12)
        k.gate_valve(x, BACK, 392, R, "y", -64)
        # outlet: check valve, then the gate valve
        k.bar(x, y1, 0, R, AXIS + 138, 1330, "pipe", "z", 12)
        k.check_valve(x, y1, 470, R, "x", 1)
        k.gate_valve(x, y1, 640, R, "y", -72)
    a, b = PUMPS["b"], PUMPS["a"]
    k.bar(0, BACK, 520, R, a - 26, b + 26, "pipe", "x", 12)
    k.bar(0, y1, 1330, R, a - 26, b + 26, "pipe", "x", 12)
    for x, y, z in ((a, BACK, 520), (b, BACK, 520), (a, y1, 1330), (b, y1, 1330), (HX[0], BACK, 520)):
        k.bar(x, y, z, R * 1.3, x - 30, x + 30, "brass", "x", 12)
        if x != HX[0]:
            k.bar(x, y, z, R * 1.3, z, z - 34, "brass", "z", 12)
    x, y = HX
    k.run([(x, y, 566), (x, y, 520), (x, BACK, 520)], R, "pipe", 12)
    sx, sy = SUPPLY
    k.run([(b + 26, y1, 1330), (sx, y1, 1330), (sx, sy, 1330), (sx, sy, 1286)], R, "pipe", 12)
    rx, ry = RETURN
    k.run([(rx, ry, 1180), (rx, ry, 1268), (x, ry, 1268), (x, y + 100, 1268)], R, "pipe", 12)
    k.collar(x, y + 116, 1268, 30, "y", "brass", 18)
    # customer's chilled water, up from the floor opening at the rear
    k.run([(U(290), 292, 150), (U(290), 292, 780), (U(272), y, 780), (x - 100, y, 780)], 17, "pipe", 12)
    k.collar(x - 114, y, 780, 26, "x", "brass", 18)
    k.run([(x, y + 100, 900), (x, 292, 900), (U(500), 292, 900), (U(500), 292, 150)], 17, "pipe", 12)
    k.collar(x, y + 114, 900, 26, "y", "brass", 18)
    for u in (290, 500):
        k.collar(U(u), 292, 158, 26, "z", "brass", 22)
        k.bar(U(u), 292, 0, 22, 4, 146, "rubber", "z", 14)
    # water control valve with the head of the controller
    k.bar(U(500), 292, 0, 34, 690, 750, "brass", "z", 14, 8)
    k.slab(U(472), U(528), 210, 268, 690, 790, "casting", 4)
    k.bar(U(500), 292, 720, 12, 262, 282, "brass", "y", 10)


def tank(k):
    """Expansion tank with its filler cap; water stands 4 in below the top."""
    x0, x1, y0, y1, z0, z1 = U(62), U(250), 132, 328, 1372, 1690
    k.slab(x0, x1, y0, y1, z0, z1, "tank", 6)
    k.slab(x0 - 5, x1 + 5, y0 - 5, y1 + 5, z1 - 26, z1 - 20, "tank")
    k.bar((x0 + x1) / 2, (y0 + y1) / 2, 0, 34, z1, z1 + 18, "black2", "z", 20, 3)
    k.slab(x0 - 8, x1 + 8, y0 + 40, y0 + 60, z0 - 12, z0, "zinc")
    k.slab(x0 - 8, x1 + 8, y1 - 60, y1 - 40, z0 - 12, z0, "zinc")
    # level tube at the front face
    x = x0 + 40
    k.bar(x, y0 - 14, 0, 6, z0 + 34, z1 - 50, "glass", "z", 10)
    k.bar(x, y0 - 14, 0, 6.2, z0 + 34, z1 - 102, "water", "z", 10)
    for z in (z0 + 28, z1 - 46):
        k.bar(x, 0, z, 9, y0 - 22, y0, "brass", "y", 8)
    k.run([(U(150), 240, z0), (U(150), 240, 520), (PUMPS["b"] - 26, BACK, 520)], 13, "pipe", 10)


def manifold(k, at, z0, z1, plugs):
    """Upright manifold: sockets on the supply, plugs on the return, a hose on each to the floor opening."""
    x, y = at
    k.bar(x, y, 0, 30, z0, z1, "copper", "z", 20, 6)
    k.collar(x, y, z1 + 2, 34, "z", "brass", 16)
    n = 4
    for i in range(n):
        z = z0 + 60 + (z1 - z0 - 130) * i / (n - 1)
        k.bar(x, y, z, 13, x + 26, x + 38, "brass", "x", 10)
        e = k.coupling(x + 36, y, z, "x", 1, plugs, 15)
        q = y + (i - 1.5) * 34
        if plugs:  # the socket of the hose sits over the plug
            k.bar(x, y, z, 18, x + 62, x + 86, "bright", "x", 14, 2)
        px = min(e, x + 88)
        k.cord(
            [
                (px - 4, y, z),
                (px + 16, y + (q - y) * 0.2, z - 14),
                (U(752), q, z - 90),
                (U(750), q, z0 - 150),
                (U(735), q * 0.8, 90),
                (U(735), q * 0.8, 2),
            ],
            13,
            "foam",
            9,
            4,
        )
        k.bar(U(735), q * 0.8, 0, 14.5, 84, 98, "zinc", "z", 10)


def ce_panel(k):
    """Panel with lamps, switches and breakers; it swings on its rear edge after a latch is turned."""
    from machines.pcdu_ibm3037.art import CE_H, CE_W

    x, y0, z1 = XR - 14, Y(44), 1716.0
    k.on((x, y0, z1), (0, 1, 0))
    k.slab(0, CE_W + 42, -CE_H, 0, -3, 0, "zinc2", 0.8)
    k.label("coolant", CE_W, CE_H, 21 + CE_W / 2, -CE_H / 2, 0.4)

    def spot(u, v):
        return 21 + u, -v

    for i in range(5):
        for v in (30, 54):
            a, b = spot(36 + 22 * i, v)
            k.bar(a, b, 0, 7, 0, 2.5, "steel", "z", 12)
            k.turned(a, b, 2.5, [(5, 0), (5, 3), (3, 5)], "lens" if v == 30 else "lens2", "z", 10)
    for i in range(2):
        for v in (40, 64):
            a, b = spot(186 + 22 * i, v)
            k.bar(a, b, 0, 7, 0, 2.5, "steel", "z", 12)
            k.turned(a, b, 2.5, [(5, 0), (5, 3), (3, 5)], "lens2", "z", 10)
        a, b = spot(108 + 20 * i, 122)
        k.bar(a, b, 0, 7, 0, 2.5, "steel", "z", 12)
        k.turned(a, b, 2.5, [(5, 0), (5, 3), (3, 5)], "lens2", "z", 10)
    for u, v, t in ((63, 126, 45), (174, 120, 0)):
        a, b = spot(u, v)
        k.bar(a, b, 0, 15, 0, 5, "black2", "z", 20)
        k.bar(a, b, 0, 12, 5, 18, "black2", "z", 20, 1.5)
        k.slab(a - 1, a + 1, b, b + 11, 18, 18.6, "white")
    a, b = spot(116, 170)
    k.bar(a, b, 0, 9, 0, 4, "steel", "z", 6)
    k.bar(a, b + 3, 0, 3, 4, 20, "bright", "z", 8, 1)
    for i in range(3):
        for j in range(3):
            a, b = spot(250 + 36 * i, 74 + 58 * j)
            keep = k.m
            k.breaker(a, b, 28, 48)
            k.m = keep
    for u in (10, CE_W + 32):
        for v in (-12, -CE_H + 12):
            k.screw(u, v, 0, 5)
    k.at(0, 0, 0)


def gauges(k):
    """Framed bay with the gauges: system water at the left, customer water at the right."""
    x, y0 = XR - 26, FY - 279 + 4
    k.on((x, y0, 1366), (0, 1, 0))
    w, h = 279 - 38 - 8, 1720 - 1366
    k.slab(0, w, 0, h, -3, 0, "zinc2")
    for name, s, u, v in (("dial_system", 100, 66, 236), ("dial_temp", 70, 178, 258), ("dial_flow", 70, 178, 168)):
        k.bar(u, v, 0, s / 2 + 5, 0, 10, "black", "z", 32)
        k.disc(name, s * 0.5, u, v, 10.3)
    k.slab(10, 24, 40, 320, 0, 8, "black2")
    k.slab(28, w - 6, 24, 30, 0, 5, "black2")
    k.at(0, 0, 0)


def near(arts, mat):
    out = {}

    def put(name, *draws):
        k = Works(arts, mat)
        for d in draws:
            d(k)
        out.setdefault(name, []).append(k.out(name))

    put("exchanger", exchanger)
    put("exchanger_cover", exchanger_cover)
    put("pipes", pipes)
    put("tank", tank)
    put("manifold_supply", lambda k: manifold(k, SUPPLY, 640, 1284, False))
    put("manifold_return", lambda k: manifold(k, RETURN, 620, 1176, True))
    for n, x in PUMPS.items():
        put(f"bed_{n}", lambda k, x=x: pump_bed(k, x))
        put(f"motor_{n}", lambda k, x=x: motor(k, x))
        put(f"coupling_{n}", lambda k, x=x: coupling(k, x))
        put(f"casing_{n}", lambda k, x=x: casing(k, x))
    put("ce_panel", ce_panel)
    put("gauges", gauges)
    return out


def tube_ends(k):
    """Tube sheet under the lid of the heat exchanger: ends of the copper tubes, set out by a rule."""
    x, y = HX
    k.at(x, y, 1516.2).disc("tubes", 122, 0, 0, 0)
    k.at(0, 0, 0)


def back_plate(k, x):
    k.turned(x, 0, AXIS, [(12, 22), (34, 30), (50, 34), (100, 40), (104, 44), (104, 60)], "casting", "y", 28)
    for i in range(8):
        a = math.radians(45 * i + 22)
        k.bar(x + 94 * math.cos(a), 0, AXIS + 94 * math.sin(a), 6, 36, 42, "bright", "y", 6)
    k.turned(x, 0, AXIS, [(24, 60), (24, 66), (12, 66)], "steel", "y", 18)


def impeller(k, x):
    """Closed impeller: two discs with curved vanes between them."""
    k.turned(x, 0, AXIS, [(8, 68), (78, 70), (78, 73), (20, 73)], "brass", "y", 28)
    k.turned(x, 0, AXIS, [(30, 88), (78, 84), (78, 87), (36, 91), (36, 100), (30, 100)], "brass", "y", 28)
    k.bar(x, 0, AXIS, 11, 66, 80, "bright", "y", 6)
    for i in range(7):
        a = math.tau * i / 7
        q = [
            (x + r * math.cos(a + t), AXIS + r * math.sin(a + t))
            for r, t in ((26, 0), (44, 0.35), (62, 0.62), (77, 0.8))
        ]
        for (x0, z0), (x1, z1) in zip(q, q[1:], strict=False):
            n = k._add([(x0, 73, z0), (x1, 73, z1), (x1, 85, z1), (x0, 85, z0)])
            k.poly([n, n + 1, n + 2, n + 3], "brass")
            k.poly([n + 3, n + 2, n + 1, n], "brass")


def volute(k, x):
    """The casing that stays on the pipes, open to the front once its plate is off."""
    k.turned(
        x,
        0,
        AXIS,
        [(82, 112), (90, 61), (104, 61), (104, 74), (92, 82), (88, 118), (52, 132), (34, 134), (34, 176)],
        "casting",
        "y",
        28,
    )
    k.bar(x, 0, AXIS, 82, 111, 113, "void", "y", 28)
    k.slab(x - 34, x + 34, 64, 120, 122, 140, "casting")
    k.bar(x, RISE + 10, 0, 27, AXIS + 94, AXIS + 126, "casting", "z", 16)
    k.collar(x, RISE + 10, AXIS + 132, 32, "z", "brass", 14)
    k.collar(x, 182, AXIS, 36, "y", "brass", 16)
    k.bar(x - 60, 100, AXIS - 66, 9, x - 96, x - 60, "brass", "x", 8)
    k.collar(x - 100, 100, AXIS - 66, 12, "x", "bright", 14)
