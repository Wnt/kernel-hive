"""Measures of the Gould 5000 printer/plotter, for both Pythons: no Blender, no Pillow. Sources: gould5000.sources.md.

Machine frame, millimetres: x to the viewer's right, y = 0 at the front edge of the side panels and growing to the rear,
z = 0 the floor. `SHIFT` moves it so that the middle of the footprint is the origin.
"""

W, D = 725.0, 447.0  # over the side panels
SIDE = 23.0  # thickness of a side panel
Z0, Z1 = 90.0, 987.0  # lower and upper edge of the side panels
SHIFT = (0.0, -D / 2, 0.0)
IN = W / 2 - SIDE  # inner face of a side panel
FACE = 4.0  # the front lies this far behind the edges of the side panels
SEAM = 846.7  # between the front panel and the black fascia
LID = 966.0  # between the fascia and the top cover
PULL = (-95.0, 93.0, 896.0, 925.0)  # recess in the fascia: x, x, z, z

# --- paper ------------------------------------------------------------------------------------
PAPER = 279.4  # 11 inches: the assumption that gives the scale
WELL = 298.0  # width of the sunk bed under the paper
BED = 976.5  # its upper face
SLOT = (10.0, 26.0)  # opening in front of the bed
BAR = (20.0, 25.0)  # tear bar over the slot
FINGERS = 63.0  # x of the two thin black fingers across the slot
SHEET = (25.2, 445.2, 977.2)  # the sheet that lies on the top: y where it leaves the bar, y of its end, height

# --- controls, on the cover: x0, x1, y0, y1 --------------------------------------------------
PLATE = (203.0, 305.0, 17.0, 115.0)
STRIP = (209.0, 300.0, 92.0, 112.0)
ROCKERS = (223.5, 254.0, 284.5)
ROCKER = (27.0, 21.0, 51.0, 88.0)  # width, front, ridge, rear

# --- marks on the front: middle x, middle z, width -------------------------------------------
LOGO = (-229.0, 787.2, 160.0)
NUMBER = (251.0, 790.5, 109.0)

PLINTH = (341.0, 23.0, 15.0)  # half width, set back in front and rear, lower edge
CASTERS = [(sx * 324.0, y) for sx in (-1, 1) for y in (49.5, 397.5)]
REAR = 439.0  # rear face of the rear panel

# --- inside: all of it ESTIMATE ---------------------------------------------------------------
ROLL = (42.0, 943.0, 22.0)  # drive roller: y, z, radius
PINCH = (42.0, 908.4, 11.5)
GUIDES = [(387.0, 904.0, 17.0), (100.0, 910.5, 9.0)]
WRITE, TONER, CLEAN = 320.0, 225.0, 150.0  # y of the three heads
SHELF, DECK = 384.0, 702.5  # upper faces
LEADER = [(68, 921.3), (54, 920.9), (42, 920.7), (33.5, 922.4), (26.3, 927.3), (21.4, 934.5), (19.7, 943), (19.7, 952), (20.2, 961), (21.3, 969), (22.9, 974.8), (24.3, 976.9)]  # fmt: skip
WEB = [(404.6, 308), (404.6, 420), (404.6, 700), (404.6, 904), (403.3, 910.7), (399.4, 916.4), (393.7, 920.3), (387, 921.6),
       (345, 924.4), (330, 926.0), (320, 926.6), (310, 926.4), (285, 927.0), (255, 929.4), (240, 931.0), (225, 931.5), (210, 931.0),
       (195, 929.4), (170, 927.0), (156, 926.8), (144, 926.4), (120, 922.4), (100, 920.4), (70, 920.6)]  # fmt: skip
STACK = (188.0, 404.0, 100.0, 300.0)  # y, y, z, z of the fan-fold paper

BOARDS = [132.0 + 26.0 * i for i in range(6)]  # x of the component side of each circuit board
BW, BH = 250.0, 250.0


def boards():
    """Two plain logic boards. No photo shows them: rows of small unmarked chips."""
    from machines.ibm5160_layout import Board

    out = []
    for name, off in (("g5a", 0), ("g5b", 1)):
        b = Board(name, BW, BH, [(0, 0, 0, 0), (BW, 0, BW, 0), (BW, BH, BW, BH), (0, BH, 0, BH)])
        for r in range(7):
            for c in range(4):
                if off and r in (2, 3) and c == 1:
                    continue
                b.dip(48 + 52 * c, 26 + 33 * r, 16 if (r + c + off) % 3 else 14, "", 90)
        if off:
            b.dip(100, 108, 24, "", 90)
        b.many("tantblue", [(22 + 52 * c, 26 + 33 * r) for r in range(7) for c in range(4)], 90)
        b.many("resistor", [(236, 40 + 14 * i) for i in range(6 + 5 * off)], 0)
        out.append(b)
    return out
