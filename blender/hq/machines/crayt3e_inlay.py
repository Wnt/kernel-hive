"""Where everything sits on the boards inside a Cray T3E, plain data. Sources in crayt3e.sources.md, "Inside".

Motherboard: HMM-173 fig 5 is a plan of its chip side in its own units: u from the hose end (0..740), v from the Y side (0..370).
Memory card: HMM-147 fig 1 and 2, in points of that drawing. Control boards: HMM-175 fig 46 and 47 squared up from the slanting view, as
fractions of width and height. All sizes in millimetres are ESTIMATES from the width of a module in the cabinet, 330 mm."""

BOARD = (284, 540)  # across, along the module
S = BOARD[1] / 740
T = BOARD[0] / 370
TRIOS = (74, 211.5, 345, 479, 615.5)  # rows of chips across the board, u
CPUS = ((74, 85), (213, 283), (479, 86), (615, 283))
ASICS = (
    (74, 179),
    (74, 261),
    (211, 104),
    (211, 189),
    (479, 179),
    (479, 262),
    (616, 105),
    (616, 189),
    (346, 104),
    (341, 258),
)
CLOCK = (344, 184)
CPU, ASIC = 57.4, 39.0  # the processor's ceramic package is 2.26 inches wide
CONTACTS = (
    (74, 37.5),
    (211.5, 37.5),
    (479, 37.5),
    (615.5, 37.5),
)  # trio, distance in mm of the two rows of contacts from it
# shuttle blocks along the two edges: first and last u, number of shuttles; 0 is an empty guide
Y_SIDE = ((-1, 121, 0), (127, 171, 3), (173, 218, 3), (220, 264, 3), (268, 311, 3), (315, 366, 4), (369, 422, 4), (426, 540, 0),
          (546, 590, 3), (593, 637, 3), (641, 684, 3), (687, 731, 3))  # fmt: skip
Z_SIDE = ((0, 43, 3), (46, 88, 3), (92, 134, 3), (136, 180, 3), (194, 248, 4), (251, 304, 4), (307, 361, 4), (364, 417, 4),
          (420, 461, 3), (465, 508, 3), (511, 554, 3), (557, 599, 3), (603, 728, 0))  # fmt: skip


def spot(u, v):
    """Chip side of a motherboard seen from above, hose end towards +y: millimetres from the middle of the board."""
    return (185 - v) * T, BOARD[1] / 2 - u * S


# --- memory card: x along the module, y across it, millimetres from its middle
Q = 0.42


def card_xy(px, py):
    return (px - 522) * Q, (500.5 - py) * Q


CARD = (113.4, 124)
OUTLINE = [card_xy(*p) for p in ((387, 648), (387, 611), (410, 611), (410, 541), (387, 541), (387, 460), (410, 460), (410, 392), (387, 392), (387, 353),
                                 (657, 353), (657, 392), (633, 392), (633, 460), (657, 460), (657, 541), (633, 541), (633, 611), (657, 611), (657, 648))]  # fmt: skip
DRAM = [card_xy(443 + 53.3 * c, r) for r in (378, 421, 580, 623) for c in range(4)] + [card_xy(443 + 53.3 * c, r) for r in (481, 520) for c in range(2)]  # fmt: skip
DRAM_SIZE = (48 * Q, 30 * Q)
OPTION, OPTION_SIZE = card_xy(575.5, 501), 82 * Q
PLUGS = [card_xy(x, 501) for x in (399, 645)]
POSTS = [card_xy(x, y) for x in (393, 650) for y in (359, 641)]
ALONG = (61, 175.5, 350, 464.5)  # middles of the cards from the hose end of the board
ACROSS = (-62.5, 62.5)

# --- control boards: kind, x, y, w, h as fractions from the lower left corner; "plug" has latches, "strip" is a terminal strip
CCS = [("strip", 0.27, 0.93, 0.22, 0.045), ("strip", 0.55, 0.93, 0.22, 0.045), ("plug", 0.11, 0.80, 0.17, 0.05), ("dip", 0.05, 0.71, 0.06, 0.05), ("chip", 0.16, 0.58, 0.085, 0.17),
       ("chip", 0.36, 0.57, 0.085, 0.17), ("plug", 0.10, 0.43, 0.17, 0.05), ("plug", 0.28, 0.39, 0.17, 0.05), ("plug", 0.13, 0.14, 0.2, 0.05), ("plug", 0.13, 0.07, 0.2, 0.05),
       ("plug", 0.85, 0.72, 0.21, 0.05), ("plug", 0.85, 0.53, 0.21, 0.05), ("plug", 0.85, 0.33, 0.21, 0.05), ("plug", 0.85, 0.23, 0.21, 0.05), ("plug", 0.85, 0.13, 0.21, 0.05)]  # fmt: skip
MMS = [("tall", 0.02 + 0.055 * n, 0.76, 0.03, 0.34) for n in range(6)] + [("tall", 0.355, 0.67, 0.03, 0.19), ("dip", 0.365, 0.90, 0.06, 0.045), ("dip", 0.365, 0.83, 0.06, 0.045), ("dsub", 0.43, 0.83, 0.035, 0.2),
       ("dsub", 0.472, 0.83, 0.035, 0.2), ("tall", 0.55, 0.80, 0.03, 0.34), ("tall", 0.59, 0.80, 0.03, 0.34), ("tall", 0.63, 0.80, 0.03, 0.34), ("strip", 0.83, 0.91, 0.23, 0.045), ("chip", 0.775, 0.62, 0.085, 0.17),
       ("tall", 0.09, 0.22, 0.03, 0.34), ("tall", 0.215, 0.22, 0.03, 0.34), ("tall", 0.34, 0.22, 0.03, 0.34), ("tall", 0.465, 0.22, 0.03, 0.34), ("tall", 0.565, 0.43, 0.03, 0.34), ("tallstrip", 0.96, 0.21, 0.025, 0.36)]  # fmt: skip
INTER = [("plug", 0.14, 0.92 - 0.1125 * n, 0.26, 0.028) for n in range(8)] + [
    ("sub9", 0.12, 0.865 - 0.1125 * n, 0.2, 0.045) for n in range(8)
]
INTER += [("plug", 0.86, 0.92 - 0.1125 * n, 0.26, 0.028) for n in range(8)] + [
    ("sub9", 0.88, 0.865 - 0.1125 * n, 0.2, 0.045) for n in range(8)
]
INTER += [
    ("tall", x, y, 0.05, h) for x in (0.33, 0.67) for y, h in ((0.90, 0.1), (0.69, 0.2), (0.44, 0.2), (0.19, 0.2))
]
