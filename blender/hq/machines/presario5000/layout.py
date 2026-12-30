"""Where every part sits on the system board of the open Presario 5000 tower. No Blender, no Pillow: the artwork and
the model both read this table, so each part stands on its own pads.

Photo: `video-frames/presario5000/internals/kylki-auki-jfXwl5PA8cM-00m50s.jpg`, a tower of the same series whose port
shield carries the same connectors in the same places as the closed model's. It is taken at an angle, so its camera was
solved from 21 points of the closed model (vent holes, connectors, slots, front edge; 2 to 8 px off) and every part's
pixel was cast on to the board at the part's own height. SCALED, about 3 mm. Parts under the ribbon cable, the cards
and the power leads are not seen there: marked ESTIMATE.

Millimetres: a from the board's rear edge to the front, b up from its lower edge.
"""

import random

W, H = 244.0, 240.0  # microATX form; the photo gives 245 x 241, and higher the drives leave no room

FAN = (89.0, 188.6)  # middle of the 60 mm processor fan
SINK = (101.0, 126.6, 45.0)  # pin-fin heat sink of the memory controller: middle, side
SOUTH = (193.5, 50.4, 23.0)  # I/O controller hub
BATTERY = (158.9, 41.1)
AGP = 75.9  # b of the graphics slot, first below the ports
PCI = (55.6, 35.3, 15.0)  # b of the three PCI slots, on the 20.32 mm pitch of the case's openings
PCI_A = (36.4, 121.2)  # both ends of a PCI slot
AGP_A = (62.5, 136.0)
RISER = (45.6, 124.1, 2.2)  # dark connector on the lower edge
DIMMS = (158.5, 167.8, 177.1)
DIMM_B = (82.0, 222.0)
COMB = (37.0, 128.0, 215.5, 14)  # finned heat sink of the regulator: a, both ends, fins
CORES = ((41.8, 155.6), (41.8, 186.2), (41.8, 216.8))
ATX12 = (45.6, 235.0)
ATX = (186.4, 184.0)  # ESTIMATE: under the power leads
IDE = ((205.0, 112.0), (214.5, 112.0))  # ESTIMATE: under the ribbon cable
FDD = (234.0, 118.0)  # ESTIMATE: under the ribbon cable
FRONT = (236.3, 38.7)
SCREWS = (
    (33.5, 232.5),
    (164.9, 11.8),
    (239.9, 74.7),
    (166.1, 231.6),
    (90.0, 6.8),
    (33.5, 11.8),
)  # the last two ESTIMATE

# a, b, diameter, height
CANS = [(a, b, 8.2, 18) for a, b in ((49.5, 140.7), (49.6, 151.3), (59.5, 144.1), (59.5, 154.6))]
CANS += [(48.4 + 0.12 * i, 165.2 + 10.4 * i, 8.2, 18) for i in range(6)]
CANS += [(24.6, 132.2, 8.0, 16), (24.7, 186.6, 8.0, 16), (73.6, 96.1, 8.0, 12), (145.3, 121.1, 8.0, 14), (31.3, 95.0, 6.3, 9), (23.2, 110.0, 6.3, 8),
         (23.2, 117.1, 6.3, 8), (185.6, 31.5, 5.0, 6), (199.3, 21.7, 5.0, 6), (198.0, 29.3, 5.0, 6), (238.6, 25.3, 5.0, 6)]  # fmt: skip
# surface-mounted chips: a, b, size along a, size along b, height, leads on "a" both sides along a, "b", "ab" all round, print
CHIPS = [
    (49.4, 90.4, 18.0, 8.0, 1.6, "a", ""), (38.3, 116.0, 12.5, 6.2, 1.8, "a", ""), (61.2, 233.4, 5.0, 6.0, 1.6, "b", ""),
    (140.4, 21.1, 8.6, 5.4, 1.6, "b", ""), (150.6, 21.2, 8.6, 5.4, 1.6, "b", ""), (175.0, 51.5, 5.0, 6.0, 1.6, "a", ""),
    (216.8, 220.0, 20.0, 14.0, 2.6, "ab", "SMSC"), (226.2, 14.1, 14.0, 11.6, 3.0, "ab", ""), (198.6, 8.8, 6.6, 9.4, 2.4, "b", ""),
    (148.8, 234.0, 9.0, 4.4, 1.6, "a", ""),
]  # fmt: skip
EMPTY = [(182.3, 13.0, 14.0, 11.6), (140.6, 48.8, 12.0, 8.0)]  # places left without a part: pads and outline only
ROUND = [(209.5, 10.4, 15.0, "speaker"), (58.0, 131.0, 14.0, "cap"), (225.8, 64.6, 24.0, "mark")]  # printed rings
CRYSTALS = [(109.1, 91.1), (124.6, 98.7), (152.0, 95.4)]
PLUGS = [
    (137.6, 3.6, 10.0, "socket"),
    (152.3, 3.6, 10.0, "tan"),
    (210.8, 3.6, 9.0, "nylon"),
    (237.6, 62.7, 7.0, "nylon"),
]  # small headers

# print: a, b, words, height, turn
WORDS = [
    (91.5, 94.0, "1.5V AGP", 2.0, 0),
    (91.5, 91.2, "CARDS ONLY", 2.0, 0),
    (182.3, 21.4, "XU100", 1.6, 0),
    (205.5, 233.0, "J13", 1.8, 90),
    (152.0, 154.0, "DIMM1", 1.8, 90),
]
LABELS = [(133.0, 134.0, 13.0, 24.0), (128.5, 171.0, 7.0, 24.0)]  # white stickers, their print left out: a, b, size


def blocked():
    """Rectangles that small parts keep clear of: a0, b0, a1, b1."""
    out = [
        (FAN[0] - 40, FAN[1] - 36, FAN[0] + 40, FAN[1] + 36),
        (0, 84, 28, 112),
        (0, 138, 28, 244),
        (AGP_A[0] - 2, AGP - 6, 142, AGP + 6),
    ]
    q = SINK[2] / 2 + 2
    out += [
        (SINK[0] - q, SINK[1] - q, SINK[0] + q, SINK[1] + q),
        (149, 78, 184, 226),
        (181, 160, 193, 208),
        (200, 80, 219, 144),
        (230, 90, 239, 146),
    ]
    out += [(PCI_A[0] - 1, b - 5.5, PCI_A[1] + 1, b + 5.5) for b in PCI] + [
        (BATTERY[0] - 13, BATTERY[1] - 13, BATTERY[0] + 13, BATTERY[1] + 13)
    ]
    out += [(COMB[0] - 8, COMB[1] - 2, COMB[0] + 8, COMB[2] + 2), (RISER[0] - 2, -3, RISER[1] + 2, 8)]
    out += [(a - d / 2 - 1, b - d / 2 - 1, a + d / 2 + 1, b + d / 2 + 1) for a, b, d, _ in CANS]
    out += [
        (a - u / 2 - 2.4, b - v / 2 - 2.4, a + u / 2 + 2.4, b + v / 2 + 2.4)
        for a, b, u, v, *_ in CHIPS + [(*e, 0) for e in EMPTY]
    ]
    out += [(a - 12.5, b - 12.5, a + 12.5, b + 12.5) for a, b, _ in (SOUTH,)] + [
        (a - 5, b - 5, a + 5, b + 5) for a, b in SCREWS
    ]
    out += [(a - d / 2 - 1, b - d / 2 - 1, a + d / 2 + 1, b + d / 2 + 1) for a, b, d, _ in ROUND]
    out += [(a - 5, b - 7, a + 5, b + 7) for a, b, *_ in PLUGS] + [
        (a - u / 2, b - v / 2, a + u / 2, b + v / 2) for a, b, u, v in LABELS
    ]
    out += [(a - 8, b - 8, a + 8, b + 8) for a, b in (*CORES, ATX12)] + [
        (FRONT[0] - 5, FRONT[1] - 10, FRONT[0] + 5, FRONT[1] + 10)
    ]
    return out


# where the photo shows small resistors and capacitors close together: a0, b0, a1, b1, how many
FIELDS = [(30, 84, 74, 126, 95), (4, 112, 30, 138, 22), (4, 64, 34, 84, 14), (24, 122, 36, 240, 24), (54, 222, 76, 242, 18), (124, 6, 150, 32, 22), (140, 52, 180, 78, 26),
          (170, 4, 242, 36, 58), (176, 34, 242, 80, 52), (219, 80, 230, 206, 26), (200, 146, 244, 212, 30), (72, 100, 78, 150, 9), (126, 100, 150, 226, 30), (4, 4, 34, 60, 34)]  # fmt: skip


def small():
    """The little two-ended parts: (a, b, turned, kind). Fields SCALED, single places invented."""
    rng, no, out = random.Random(5000), blocked(), []
    for a0, b0, a1, b1, n in FIELDS:
        made, b1 = 0, min(b1, H - 4)
        for _ in range(n * 30):
            if made == n:
                break
            a, b = a0 + round(rng.uniform(0, a1 - a0) / 1.6) * 1.6, b0 + round(rng.uniform(0, b1 - b0) / 1.6) * 1.6
            if any(p <= a <= r and q <= b <= s for p, q, r, s in no) or any(
                abs(a - p[0]) < 3.0 and abs(b - p[1]) < 3.0 for p in out
            ):
                continue
            out.append((a, b, rng.random() < 0.5, rng.choice(("chipres", "chipres", "chipcap", "chipcap", "chiparr"))))
            made += 1
    return out
