"""What stands inside the 7151 console. The front half is after a photo of the console without its kick plate; the marginal check panel after the
manual's text and drawing; the card gates at the rear are known from the plan only. Depths are ESTIMATE everywhere."""

from machines import ibm7094_layout as lay
from machines.ibm7094_case import desk
from machines.ibm7094_kit import K

W = lay.W


def relay_gate(arts, mat):
    """Black contact gate at the left, its wires laced in yellow bundles."""
    k = K(arts["in"], mat)
    x0, x1, z0, z1 = -500, -100, 132, 590
    k.slab(x0, x1, 6, 70, z0, z1, "relay")
    k.on(((x0 + x1) / 2, 5.6, (z0 + z1) / 2))
    k.label("relays", x1 - x0, z1 - z0)
    k.at()
    for z in (z0 + 12, z1 - 14):
        k.slab(x0 - 6, x1 + 6, 0, 6, z, z + 4, "frame")
    for i in range(5):
        z = z1 - 8 - 89 * i - 26
        k.wire([(x0 + 14, 1, z), (x0 + 130, -3, z + 6), (x1 - 60, -3, z - 3), (x1 - 14, -4, z - 22)], 6, "yellow", 6)
    k.wire([(x1 - 10, -2, z1 - 34), (x1 - 6, -4, 400), (x1 - 9, -4, 250), (x1 - 4, -2, z0 + 8)], 11, "yellow", 8)
    return [k.out("relay_gate")]


def power(arts, mat):
    """Power section at the right: rows of small parts above two rows of round capacitors, with a steel tube before them."""
    k = K(arts["in"], mat)
    x0, x1 = -50, 690
    k.slab(x0, x1, 60, 68, 130, 590, "phenol")
    for x, w in ((x0 + 74, 140), (x0 + 340, 372), (x1 - 100, 190)):
        k.on((x, 59.6, 470))
        k.label("components", w, 230)
    k.at()
    for r, z in enumerate((318, 252)):
        for i in range(8):
            x = 180 + 62 * i + 14 * r
            k.at(x, 0, z).tube([(20, 6), (23, 9), (23, 60)], "can", "y", 16)
            k.tube([(5, 1), (5, 6)], "steel", "y", 8)
    k.at()
    k.slab(x0, x1, 68, 190, 130, 142, "frame")
    for i in range(4):
        k.slab(-10 + 170 * i, 110 + 170 * i, 78, 180, 142, 260, "relay" if i % 2 else "coil", 6)
    k.at(545, 20, 0).tube([(17, 130), (17, 590)], "can", "z", 16)
    k.at()
    for col, x in (("yellow", 610), ("wirered", 622), ("wireblue", 634)):
        k.wire([(x, 40, 588), (x + 14, 34, 450), (x - 6, 34, 300), (x - 60, 40, 170)], 5, col, 5)
    return [k.out("power_section")]


def loom(arts, mat):
    """Trunk cables at the left that run up to the lamp panels."""
    k = K(arts["in"], mat)
    for i in range(4):
        x = -690 + 24 * i
        k.wire(
            [(x + 60, 190, 134), (x + 20, 120, 160), (x, 80, 260), (x, 80, 600), (x + 6, 120, 730)],
            11,
            "yellow" if i != 2 else "brown",
            8,
        )
    for z in (300, 440, 580):
        k.slab(-704, -604, 66, 94, z, z + 8, "black")
    for i in range(3):
        k.wire(
            [(-620, 80, 250 + 90 * i), (-580, 60, 230 + 90 * i), (-530, 80, 260 + 80 * i), (-515, 110, 280 + 80 * i)],
            7,
            "yellow",
            6,
        )
    return [k.out("loom")]


def card_gates(arts, mat):
    """Eight card gates side by side behind the rear doors."""
    k = K(arts["in"], mat)
    z0, z1 = lay.GATE_Z[0] + 14, lay.GATE_Z[1] - 24
    for i in range(lay.GATES):
        x = W - 42 - lay.GATE_W * (i + 0.5)
        k.at(x)
        for a, b in ((-83, -77), (77, 83)):
            k.slab(a, b, 330, 480, z0, z1, "gate")
        k.slab(-77, 77, 330, 336, z0, z1, "relay")
        for z in (z0, (z0 + z1) / 2 - 3, z1 - 6):
            k.slab(-77, 77, 336, 480, z, z + 6, "gate")
        for z in (z0 + 6, (z0 + z1) / 2 + 3):
            h = (z1 - z0) / 2 - 9
            k.on((x, 470, z + h / 2), (-1, 0, 0))
            k.label("cube", 154, h)
            k.at(x)
    k.at()
    return [k.out("card_gates")]


def marginal(arts, mat):
    """Marginal check panel under the plain lid: two voltmeters, a row of keys and the toggles that vary the voltages."""
    k = K(arts, mat)
    x0, x1 = lay.LID + 12, W - 12
    n = lay.DESK
    desk(k, 0, n, -16)
    k.slab(x0, x1, 10, n - 8, -3, 0, "desk")
    for x, key in ((x0 + 88, "volts_low"), (x0 + 218, "volts_high")):
        k.slab(x - 58, x + 58, n - 118, n - 26, 0, 9, "black", 1.5)
        k.label(key, 106, 80, x, n - 72, 9.3)
    k.label("marginal", 230, 40, x0 + 146, 120, 0.3)
    for i in range(12):
        x = x0 + 146 - 115 + 24 + 17.6 * i - 6
        k.slab(x - 6.5, x + 6.5, 74, 98, 0, 6, "rocker2" if i % 2 else "rocker", 1)
    for i in range(4):
        desk(k, x0 + 310 + 28 * i, n - 60, -16)
        k.tube([(6, 0), (6, 2), (3.6, 3), (3.6, 6)], "steel", "z", 8)
        k.tube([(1.4, 5), (2.3, 18), (1.6, 19)], "steel", "z", 6)
    return [k.out("marginal")]
