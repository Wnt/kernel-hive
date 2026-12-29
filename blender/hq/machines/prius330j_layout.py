"""Where everything sits on the main board of the FLORA Prius 330J. No Blender, no Pillow: the artwork and the model both read this.

No picture of this board was found. Its size, its sockets and the rough order follow the board of the sister of 2001 in the same
case; the parts of 1998 (440BX, Pentium II, a graphics chip on the board) are placed by us: ESTIMATE. Nothing on it is lettered
except plain words that name what stands there. a runs from the rear edge to the front, h from the lower edge of the standing
case upwards, both in millimetres. Sources: prius330j.sources.md, "Inside".
"""

W, H = 241.0, 218.0
ORIGIN = (32.0, 317.0, 3.7)  # rear lower corner of the board's upper face, in the frame of the standing unit

BGA = [(76.0, 60.0, 35.0, 28.0, "north"), (40.0, 34.0, 31.0, 26.0, "graphics"), (134.0, 184.0, 27.0, 23.0, "south")]
# flat packs: a, h, body, legs across and up
QFP = [
    (44.0, 190.0, 20.0, 20.0, 32, 32),
    (76.0, 182.0, 20.0, 14.0, 32, 20),
    (42.0, 100.0, 7.0, 7.0, 12, 12),
    (66.0, 28.0, 20.0, 14.0, 32, 20),
    (66.0, 10.0, 20.0, 14.0, 32, 20),
]
ROM = (104.0, 184.0, 14.0, 11.5)
# small outline chips: a, h, body along the legs' row and across it, legs a side, pitch, turn
SOIC = [(30.0, 164.0, 12.8, 7.5, 10, 1.27, 90), (30.0, 144.0, 9.9, 4.2, 8, 1.27, 90), (164.0, 206.0, 9.9, 4.2, 8, 1.27, 0), (212.0, 186.0, 9.9, 4.2, 8, 1.27, 90), (90.0, 32.0, 4.9, 3.9, 4, 1.27, 0),
        (28.0, 78.0, 9.9, 4.2, 8, 1.27, 90), (100.0, 150.0, 8.7, 3.9, 7, 1.27, 0), (218.0, 40.0, 8.7, 3.9, 7, 1.27, 90)]  # fmt: skip
DPAK = [(200.0, 204.0, 9.8, 10.2, 4.4), (216.0, 204.0, 9.8, 10.2, 4.4), (231.0, 204.0, 9.8, 10.2, 4.4)]
# upright capacitors: a, h, diameter, height
CANS = [*((a, h, 10.0, 16.0) for a in (196.0, 208.0, 220.0, 232.0) for h in (140.0, 153.0)), (196.0, 170.0, 8.0, 12.0), (30.0, 118.0, 6.3, 8.0), (60.0, 84.0, 8.0, 12.0), (104.0, 40.0, 8.0, 12.0), (24.0, 58.0, 6.3, 8.0),
        (38.0, 208.0, 6.3, 8.0), (84.0, 140.0, 6.3, 8.0), (236.0, 34.0, 8.0, 12.0)]  # fmt: skip
COILS = [(212.0, 170.0), (230.0, 170.0)]
BATTERY = (102.0, 104.0)
RISER = (67.0, 129.1)  # slot of the riser board
IDE = ((124.0, 202.3), (144.0, 142.0))  # hard disk, CD-ROM: each header lies where its cable has a free way
FLOPPY = (138.0, 131.0)
POWER = (162.0, 156.3)
PARALLEL = (66.0, 208.0)
SLOT = (166.0, 118.0)  # socket of the processor, which lets it lie over the board
DIMM_A, DIMM_H = 160.0, (12.0, 24.0)
HOLES = [(8.0, 213.0), (92.0, 12.0), (236.0, 8.0), (236.0, 213.0), (150.0, 216.0 - 3.0)]
# rear sockets: h, width, kind
REAR = [(203.3, 16.0, "lan"), (183.3, 14.0, "md"), (168.3, 14.0, "md"), (145.3, 31.0, "db9"), (122.3, 14.0, "usb"), (108.8, 10.0, "jack"), (97.8, 10.0, "jack"), (86.8, 10.0, "jack"), (76.4, 9.0, "jack"),
        (53.3, 36.0, "dfp"), (16.3, 31.0, "vga")]  # fmt: skip
# fields of small parts: a0, h0, a1, h1, step along a, step along h, how the parts lie
FIELDS = [(20, 176, 28, 212, 2.6, 2.6, "h"), (58, 170, 64, 200, 2.6, 2.6, "h"), (88, 168, 94, 200, 2.6, 2.6, "h"), (114, 170, 118, 195, 2.6, 2.6, "h"), (20, 86, 34, 94, 2.6, 2.6, "v"), (36, 108, 60, 120, 2.8, 2.8, "h"),
          (20, 6, 56, 14, 2.6, 2.6, "v"), (58, 40, 72, 41, 2.4, 2.6, "v"), (62, 80, 92, 92, 2.8, 2.8, "h"), (96, 46, 104, 96, 2.6, 2.6, "h"), (96, 14, 232, 15, 2.7, 2.6, "v"), (96, 42, 232, 44, 2.7, 2.4, "v"),
          (98, 126, 110, 146, 2.8, 2.8, "h"), (152, 172, 188, 194, 2.8, 2.8, "h"), (188, 126, 236, 131, 2.7, 2.6, "v"), (38, 140, 72, 164, 3.0, 2.8, "h"), (172, 200, 184, 212, 2.6, 2.6, "h"), (200, 186, 206, 196, 2.4, 2.4, "h"),
          (222, 180, 236, 192, 2.6, 2.6, "h"), (104, 56, 232, 108, 3.6, 3.4, "h")]  # fmt: skip

# riser board: u to the rear, v towards the main board; two card slots
RISER_BOX = (205.0, -33.0, 295.0, 27.4)
SHOULDER, EDGE = 18.6, (215.0, 285.0)
CARD_SLOTS = (-22.5, 0.5)
SLOT_U = 250.0


def rows(a, h, n, pitch, across, turn=0):
    """Pads of two rows `across` apart: turn 0 has them below and above, 90 left and right."""
    out = []
    for i in range(n):
        p = (i - (n - 1) / 2) * pitch
        for s in (-1, 1):
            out.append((a + p, h + s * across / 2) if not turn else (a + s * across / 2, h + p))
    return out


def grid(a, h, nx, ny, px, py):
    return [(a + (i - (nx - 1) / 2) * px, h + (j - (ny - 1) / 2) * py) for i in range(nx) for j in range(ny)]


def through():
    """Soldered pins, seen on the back."""
    out = []
    for a, h in IDE:
        out += grid(a, h, 20, 2, 2.54, 2.54)
    out += grid(*FLOPPY, 17, 2, 2.54, 2.54) + grid(*POWER, 10, 2, 4.2, 5.5) + grid(*PARALLEL, 13, 2, 2.54, 2.54)
    for h in DIMM_H:
        out += grid(DIMM_A, h, 84, 2, 1.55, 4.6)
    out += grid(*RISER, 60, 2, 1.27, 5.2) + grid(*SLOT, 100, 2, 1.27, 6.0)
    for h, w, _ in REAR:
        out += grid(10.0, h, 2, max(2, round(w / 4)), 2.6, 2.77)
    for a, h, d, _ in CANS:
        out += [(a - d / 4, h), (a + d / 4, h)]
    return out
