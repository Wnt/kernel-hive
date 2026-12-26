"""Circuit boards of the CM-5: what sits where, in millimetres from the upper front corner of the board. The artwork and the raised parts
of a board that is pulled out both follow these lists.
"cn" (control network) and "dr" (data router) follow photos of FROSTBURG's card cages; "pn" (two processing nodes) is an ESTIMATE after
the maker's block diagram and one close photo of a node board."""

import random

SIZE = (280, 500)  # front edge to backplane, height
KINDS = ("cn", "dr", "pn")


def control():
    r = random.Random(5)
    out = [(20, 40, 42, 42, 5, "ceramic")]
    out += [(x, 92 + 36 * k, 24, 24, 5, "plcc") for k in range(5) for x in (22, 52)]
    out += [(96, 196 + 32 * k, 20, 20, 3, "qfp") for k in range(5)]
    out += [(x, 292 + 74 * k, 25, 25, 5, "plcc") for k, x in enumerate((24, 60, 24))]
    out += [
        (150, 330, 26, 26, 5, "plcc"),
        (22, 340, 28, 18, 8, "can"),
        (196, 440, 22, 26, 14, "relay"),
        (222, 440, 22, 26, 14, "relay"),
    ]
    for x in (96, 130, 158, 186, 212):
        y = 38
        while y < 420:
            if r.random() < 0.72 and not any(
                a - 14 < x < a + w + 2 and b - 24 < y < b + h + 2 for a, b, w, h, *_ in out
            ):
                out.append((x, y, 11, 20, 2.5, "so"))
            y += 27
    for k in range(22):
        x, y = r.choice((84, 122, 236)), 34 + r.randrange(400)
        if not any(a - 9 < x < a + w + 1 and b - 6 < y < b + h + 1 for a, b, w, h, *_ in out):
            out.append((x, y, 8, 5, 3, "tantal"))
    return out


def router():
    r = random.Random(8)
    out = [(150, 60 + 215 * k, 66, 66, 5, "pga") for k in range(2)]
    out += [
        (x, y, 5, 9, 2, "pack")
        for x in (34, 44, 60, 70, 100, 110, 126, 136)
        for y in range(48, 440, 14)
        if r.random() < 0.7
    ]
    out += [(x, 148 + 215 * k, 12, 22, 2.5, "so") for k in range(2) for x in (150, 168, 186, 204)]
    return [*out, (8, 398, 8, 7, 6, "led")]


def node():
    out = []
    for k in range(2):
        y = 30 + 225 * k
        out += [
            (20, y, 44, 44, 5, "pga"),
            (74, y, 40, 40, 4, "pga"),
            (20, y + 60, 28, 28, 4, "qfp"),
            (56, y + 60, 28, 28, 4, "qfp"),
        ]
        out += [(20 + 50 * i, y + 104, 40, 40, 5, "ceramic") for i in range(2)] + [
            (20 + 50 * i, y + 154, 40, 40, 5, "ceramic") for i in range(2)
        ]
        out += [(130 + 15 * i, y + 4, 5, 96, 24, "strip") for i in range(8)] + [
            (130 + 15 * i, y + 108, 5, 96, 24, "strip") for i in range(8)
        ]
    return out


def items(kind):
    return {"cn": control, "dr": router, "pn": node}[kind]()
