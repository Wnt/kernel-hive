"""A processor module of the T3E in a frame of its own: middle of the cold plate at the height 0, front edge (hoses, handle) towards +y.
Two motherboards of four processing elements each lie with their chips against the plate, one above and one under it; their memory cards
look outwards. Places: crayt3e_inlay.py."""

from machines import crayt3e_inlay as plan

WIDE = 330
PLATE = 12
FRONT, BACK = 370, -220  # ends of the cold plate
GAP = 7.0  # from the plate to the face of a board: the height of the chips
THICK = 2.2
Y0 = 320 - plan.BOARD[1] / 2  # middle of the boards
CARD_Z = 4.6  # from the back of a motherboard to a memory card
W, L = plan.BOARD
FACE = [(-W / 2, -L / 2), (W / 2, -L / 2), (W / 2, L / 2), (-W / 2, L / 2)]
HOSE_X = 145  # the hoses go in under the corners


def frame(k, up):
    """Frame of a motherboard, chips up: the lower board (up = -1) lies as in the maker's plan, the upper one is turned over."""
    z = up * (PLATE / 2 + GAP)
    return k.at(0, Y0, z, ry=180 if up > 0 else 0)


def plate(k):
    w, y = WIDE, (FRONT + BACK) / 2
    k.box(w, FRONT - BACK, PLATE, "plate", 0, y, -PLATE / 2, floor=True)
    for s in (-1, 1):  # bare machined edges
        k.box(0.8, FRONT - BACK - 2, PLATE - 2.4, "steel", s * (w / 2 + 0.2), y, -PLATE / 2 + 1.2, floor=True)
    for ry in (0, 180):
        k.at(0, 0, 0, ry=ry)
        top = PLATE / 2
        for s in (-1, 1):  # raised pads along the front edge
            k.box(132, 44, GAP - 1, "plate", s * 69, FRONT - 25, top, None, 0.6)
            for n in (0, 1):
                k.screw_head(s * (28 + 84 * n), FRONT - 40, top + GAP - 1, 3.2, 1.4, "steel")
        for u in (142.5, 278, 412, 547, 695):  # seats for the screws of the boards, brass tops with two or three holes
            y = Y0 + L / 2 - u * plan.S
            for n in range(4):
                x = -114 + 76 * n
                spots = ((-7, 3, 16), (7, 3, 12), (0, -5, 16)) if u in (142.5, 412) else ((0, 0, 26),)
                for dx, dy, q in spots:
                    k.box(q, 7, GAP - 1.6, "black", x + dx, y + dy, top)
                    k.box(q, 7, 1.0, "gold", x + dx, y + dy, top + GAP - 1.6)
                    for e in (-1, 1) if ry == 0 else ():
                        old = k.inset(x + dx + e * q * 0.27, y + dy, top + GAP - 0.6)
                        k.tube([(1.5, 0), (1.5, 0.06)], "black", "z", 6)
                        k.m = old
        for u, v in plan.CPUS:  # holes for the two studs of every processor, in raised lands
            x, y = plan.spot(u, v)
            old = k.inset(-x, Y0 + y, top)
            k.box(52, 40, 0.8, "plate", 0, 0, 0, None, 0.4)
            for q in (-9.5, 9.5) if ry == 0 else ():
                o2 = k.inset(q, q * 0.35, 0.8)
                k.tube([(5.2, 0), (5.2, 0.05, "black"), (3.6, 0.05, "black"), (3.6, 0.1)], "steel", "z", 10)
                k.m = o2
            k.m = old
        for u, v in (*plan.ASICS, plan.CLOCK):
            x, y = plan.spot(u, v)
            for q in (-21, 21) if ry == 0 else ():  # plain holes beside the places of the other chips
                old = k.inset(-x + q, Y0 + y + q, top)
                k.tube([(3.4, 0), (3.4, 0.05, "black"), (2.4, 0.05, "black"), (2.4, 0.1)], "steel", "z", 8)
                k.m = old
    k.at()
    # feeler of the temperature with its lead (repair manual, fig 30)
    top = PLATE / 2 + GAP - 1
    k.box(17, 11, 4, "white", 118, FRONT - 20, top)
    k.screw_head(118, FRONT - 20, top + 4, 3, 1.4)
    k.wire(
        [(110, FRONT - 20, top + 2), (100, FRONT - 24, top + 5), (92, FRONT - 34, top + 4), (90, FRONT - 44, top + 3)],
        0.9,
        "lead",
        5,
    )
    k.box(8, 9, 4, "cream", 90, FRONT - 44, top + 0.4)
    for s in (-1, 1):  # blades that slide over the copper of the two power supplies, a pair above and below
        for z, lean in ((9, -5), (-9, 5)):
            old = k.inset(s * 80, BACK + 4, z, rx=lean)
            k.box(140, 48, 1.8, "orange", 0, -24, -0.9, floor=True)
            for n in range(4):
                o2 = k.inset(-52 + 35 * n, -9, 0.9 if z > 0 else -0.9)
                k.tube([(3.6, -0.6), (3.6, 0.6)], "steel", "z", 8)
                k.m = o2
            k.m = old
        k.box(132, 10, 18, "black", s * 80, BACK - 2, -9, floor=True)
        for n in range(3):
            k.box(3, 26, 13, "steel", s * 80 - 45 + 45 * n, BACK - 22, -6.5, floor=True)


def ring(k, r0, r1, a, b, col, n=16):
    """Round eye in the casting: tube with a hole along y."""
    k.tube([(r0, a), (r1, a), (r1, b), (r0, b), (r0, a)], col, "y", n)


def handle(k):
    """Casting at the front of the plate: two raised ends with the eyes for the hoses, the grip, four screws, a lock at each corner."""
    f = FRONT + 1
    k.box(WIDE - 6, 11, 17, "steel", 0, f + 5.5, -8.5, None, 0.5, floor=True)
    for s in (-1, 1):
        n0 = k._add(
            [
                (s * x, f + y, z)
                for y in (0.4, 13)
                for x, z in ((82, -15), (152, -15), (160, -9), (160, 11), (152, 17), (92, 17), (82, 9))
            ]
        )
        a, b = [n0 + i for i in range(7)], [n0 + 7 + i for i in range(7)]
        k.poly(a if s > 0 else a[::-1], "steel")
        k.poly(b[::-1] if s > 0 else b, "steel")
        for i in range(7):
            j = (i + 1) % 7
            q = [a[i], b[i], b[j], a[j]]
            k.poly(q if s > 0 else q[::-1], "steel")
        k.at(s * HOSE_X, 0, 0)
        ring(k, 11, 15, f + 12, f + 17, "chrome", 14)
        k.tube([(11.2, f + 13), (11.2, f + 13.1)], "black", "y", 14)
        k.at()
        k.box(36, 1, 11, "black", s * 107, f + 13.2, -4)
        for q in (-10, 10):
            old = k.inset(s * 107 + q, f + 13.6, 1.5, rx=-90)
            k.screw_head(0, 0, 0, 4, 2.6, "solder", 10)
            k.m = old
        # lock: a hook on a pin, with its lever
        k.box(10, 24, 30, "silver", s * 166, f + 16, -15, None, 1.2, floor=True)
        k.box(18, 7, 12, "chrome", s * 157, f + 22, -6, None, 0.8, floor=True)
        k.box(5, 34, 9, "steel", s * 174, f + 14, -4, None, 0.5, floor=True)
        k.at(s * 166, f + 22, 15)
        k.tube([(3.4, 0), (3.4, 2), (2.2, 3)], "chrome", "z", 8)
        k.at()
    k.wire(
        [
            (-68, f + 8, 0),
            (-68, f + 42, 0),
            (-64, f + 52, 0),
            (-54, f + 57, 0),
            (54, f + 57, 0),
            (64, f + 52, 0),
            (68, f + 42, 0),
            (68, f + 8, 0),
        ],
        6.5,
        "steel",
        10,
    )


def shuttle_block(k, s, u0, u1, n):
    """Connector at the edge of a motherboard: a black block with a comb front, its sliding shuttles inside. n = 0 is an empty guide."""
    y0, y1 = L / 2 - u1 * plan.S, L / 2 - u0 * plan.S
    y, w = (y0 + y1) / 2, y1 - y0 - 0.8
    x = W / 2
    if n == 0:
        for q in (3, 13):
            k.box(2.4, w, 5, "black", s * (x + q), y, -2, floor=True)
        for i in range(3):
            k.box(15, 6, 7.4, "black", s * (x + 8.5), y - w / 2 + 5 + (w - 10) * i / 2, -3, floor=True)
        return
    k.box(12, w, 9.5, "black", s * (x + 4), y, -3.6, None, 0.3, floor=True)
    p = w / n
    for i in range(n + 1):
        t = 2.6 if 0 < i < n else 1.8
        k.box(
            9,
            t,
            9.5,
            "black",
            s * (x + 14.5),
            y - w / 2 + p * i + (0 if 0 < i < n else 0.9 * (1 if i == 0 else -1)),
            -3.6,
            floor=True,
        )
    for i in range(n):
        yy = y - w / 2 + p * (i + 0.5)
        xx, h = s * (x + 16.3), (p - 4.4) / 2
        for z, e in ((3.9, 1), (-2.4, -1)):  # tops and undersides of the shuttles between the teeth
            a, b = x + 9.8, x + 16.4
            q = [(s * a, yy - h, z), (s * b, yy - h, z), (s * b, yy + h, z), (s * a, yy + h, z)]
            k.flat(q if s * e > 0 else q[::-1], "cream")
        k.quad(
            [(xx, yy - s * h, -1.4), (xx, yy + s * h, -1.4), (xx, yy + s * h, 3.4), (xx, yy - s * h, 3.4)], "shuttle"
        )


def board(k, up):
    """Motherboard: chips towards the plate, sockets for eight memory cards on its back, connectors along both edges."""
    frame(k, up)
    k.board(FACE, W, L, THICK, "mside", "mout")
    for u, v in plan.CPUS:
        x, y = plan.spot(u, v)
        old = k.inset(x, y, 0)
        k.box(plan.CPU, plan.CPU, 2.6, "ceramic", 0, 0, 1.3, "cpu", floor=True)
        k.box(plan.CPU - 5, plan.CPU - 5, 1.3, "gold", 0, 0, 0)  # the pins, seen edge on
        k.box(34, 34, 1.7, "gold", 0, 0, 3.9, None, 0.6)
        for q in (-9.5, 9.5):
            o2 = k.inset(q, q * 0.35, 5.6)
            k.tube([(2.4, 0), (2.4, 5.2), (1.7, 6)], "copper", "z", 10)
            k.m = o2
        k.m = old
    for u, v in plan.ASICS:
        x, y = plan.spot(u, v)
        a = plan.ASIC
        k.box(a, a, 3.4, "chip", x, y, 0.6)
        k.box(a - 3, a - 3, 1.5, "lid", x, y, 4.0, "lid", 0.5)
        k.legs(a, a, "nsew", 10, 2.0, 2.8, 1.5, x, y)
    x, y = plan.spot(*plan.CLOCK)
    k.box(28, 17, 3.6, "chip", x, y, 0.4)
    k.box(17, 28, 3.6, "chip", x, y, 0.4)
    k.box(14, 14, 1.2, "chip", x, y, 4.0, "option", 0.3)
    for u, off in plan.CONTACTS:  # rows of spring contacts on both sides of the chips of a processing element
        y = L / 2 - u * plan.S
        for s in (-1, 1):
            for n in range(21):
                k.box(5.8, 3.2, 2.0, "contact", -131 + 13.1 * n, y + s * off, 0)
            for n in range(1, 6):
                k.box(3.0, 5.0, 2.0, "contact", s * 137, y - 36 + 12 * n, 0)
    k.box(9, 6, 3, "white", 40, L / 2 - 300 * plan.S, 0)
    for s in (-1, 1):
        for u0, u1, n in plan.Y_SIDE if s > 0 else plan.Z_SIDE:
            shuttle_block(k, s, u0, u1, n)
    # the back
    old = k.inset(0, 0, -THICK, ry=180)
    for a in plan.ALONG:
        for c in plan.ACROSS:
            y = L / 2 - a
            for px, _ in plan.PLUGS:
                k.box(33, 8.6, 2.0, "black", c, y + px, 0)
                k.label("pins", 31, 7.4, c, y + px, 2.05)
            for px, qy in plan.POSTS:
                o2 = k.inset(c + qy, y + px, 0)
                k.tube([(2.4, 0), (2.4, CARD_Z)], "steel", "z", 6)
                k.m = o2
    for y in (6.2, 14):
        k.box(W - 30, 5, 2.6, "gold", 0, -L / 2 + y, 0)
        for n in range(6):
            k.screw_head(-118 + 47 * n, -L / 2 + y, 2.6, 1.8, 0.9, "steel", 6)
    k.m = old
    k.at()


def card(k):
    """Memory card, x along the module, outer face up; its connectors hang under both ends."""
    k.board(plan.OUTLINE, *plan.CARD, 1.6, "ctop", "cunder")
    w, h = plan.DRAM_SIZE
    for x, y in plan.DRAM:
        k.box(w, h - 2, 2.5, "chip", x, y, 0.4, "dram", 0.25)
    x, y = plan.OPTION
    s = plan.OPTION_SIZE - 6
    k.box(s, s, 1.6, "chip", x, y, 0.5, "option", 0.3)
    for px, py in plan.PLUGS:
        k.box(9.4, 33, 2.4, "black", px, py, -4.0, floor=True)
        n = k._add(
            [
                (px + 3.7, py - 15.5, -4.05),
                (px - 3.7, py - 15.5, -4.05),
                (px - 3.7, py + 15.5, -4.05),
                (px + 3.7, py + 15.5, -4.05),
            ]
        )
        u0, v0, u1, v1 = k.rects["holes"][0]
        k.poly([n, n + 1, n + 2, n + 3], [(u0, v0), (u0, v1), (u1, v1), (u1, v0)])
        k.box(6.6, 28, 0.9, "black", px, py, 0, None, 0.2)
    for px, py in plan.POSTS:
        k.screw_head(px, py, 0, 2.7, 2.2, "steel", 6)


def cards(k, up):
    """The eight memory cards of a motherboard."""
    frame(k, up)
    old = k.inset(0, 0, -THICK - CARD_Z - 1.6, ry=180)
    for i, a in enumerate(plan.ALONG):
        for c in plan.ACROSS:
            o2 = k.inset(c, L / 2 - a, 0, rz=90 if i % 2 else -90)
            card(k)
            k.m = o2
    k.m = old
    k.at()
