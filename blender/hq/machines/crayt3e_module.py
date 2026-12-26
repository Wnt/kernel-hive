"""A processor module of the T3E in a frame of its own: middle of the cold plate at the origin, front edge (hoses, handle) towards +y.
Two motherboards of four processing elements each, one above and one under the plate."""

SIZE = (326, 700)  # motherboard: ESTIMATE from the proportions of the maker's drawing
PLATE = 12
LIFT = 9.5  # middle of the plate to the back of a board


def elements():
    """Middles of the four processing elements of a board."""
    return [(x, y) for y in (-178, 118) for x in (-80, 80)]


def plate(k):
    w, d = SIZE
    k.box(w + 4, d + 20, PLATE, "plate", 0, 10, -PLATE / 2, floor=True)
    for x in (-(w / 2 - 6), w / 2 - 6):
        k.box(12, d, 26, "plate", x, 0, -13, floor=True)
    for x, y in (
        (-110, 300),
        (-40, 300),
        (40, 300),
        (110, 300),
        (-118, 0),
        (118, 0),
        (0, -30),
        (-60, -320),
        (60, -320),
    ):
        for z in (PLATE / 2, -PLATE / 2 - 3):  # brass seats for the screws of the boards
            k.box(22, 8, 3, "gold", x, y, z, floor=True)
    for s in (-1, 1):  # mechanical locks at the corners
        k.box(10, 26, 22, "silver", s * (w / 2 + 1), d / 2 + 22, -11, floor=True)
    f = d / 2 + 20
    k.wire(
        [(-46, f - 4, 0), (-46, f + 46, 0), (-34, f + 58, 0), (34, f + 58, 0), (46, f + 46, 0), (46, f - 4, 0)],
        5,
        "silver",
        8,
    )
    for s in (-1, 1):
        k.box(52, 16, 18, "silver", s * 118, f + 4, -9, floor=True)


def board(k, up):
    """Motherboard with the chips of its processing elements; `up` is 1 above the plate and -1 below it, where it hangs head down."""
    w, d = SIZE

    def slab(sx, sy, h, col, x, y, z, top=None):
        """Box on the board: z counts from its back, away from the cold plate."""
        k.box(sx, sy, h, col, x, y, LIFT + z, top, floor=True)

    if up < 0:
        k.at(ry=180)
    slab(w, d, 2.4, "pcbedge", 0, 0, 0, "mother")
    for s in (-1, 1):
        slab(9, d - 20, 7, "black", s * (w / 2 - 6), 0, 2.4)  # connectors along both edges
    slab(130, 34, 4, "orange", -78, -d / 2 - 14, 0.5)
    slab(130, 34, 4, "orange", 78, -d / 2 - 14, 0.5)
    for cx, cy in elements():
        for n, col in enumerate(("silver", "silver", "gold")):
            x, y = cx - 48 + 48 * n, cy + 96
            slab(43, 43, 2, "black", x, y, 2.4)
            slab(37, 37, 3, col, x, y, 4.4)
            if col == "gold":  # the processor with its two studs
                for q in (-7, 7):
                    slab(3.4, 3.4, 5, "copper", x + q, y, 7.4)
    k.at()


def cards(k, full=True):
    """Memory cards of the upper board, two on every processing element."""
    for cx, cy in elements():
        for s in (-1, 1):
            x, y = cx + 36 * s, cy - 18
            k.box(66, 118, 1.6, "pcbedge", x, y, LIFT + 9, "memory", floor=True)
            k.box(60, 6, 5, "black", x, y - 52, LIFT + 3.6)
            k.box(60, 6, 5, "black", x, y + 52, LIFT + 3.6)
            if full:
                for r in range(9):
                    for c in range(3):
                        k.box(16, 8.6, 1.8, "chip", x - 33 + 13 + 20 * c, y + 59 - 5 - 4.3 - 12.4 * r, LIFT + 10.6)
