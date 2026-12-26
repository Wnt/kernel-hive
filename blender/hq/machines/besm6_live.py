"""What works on the BESM-6: the lamps on the ends of the cards that show the write buffers, the accumulator, the younger bits,
the interrupts and the instruction counter, one lamp of the last desk, and three keys (docs/lab/HQ-LIVE-PARTS.md).
Sources: besm6.sources.md, "Lamps and keys that work".

A lamp is named lamp_<register>_<bit>; bit 1 is the youngest and stands at the right, as the strips over the cards number them."""

import math

from machines import besm6_layout as lay
from machines.besm6_mesh import Sheet

NEON = "#ff6429"  # read from a photo of a running machine
CLEAR = "#ffc060"  # ESTIMATE: no photo shows a lamp of the desks lit
PRESS = 3.3  # further down the cap would meet the fixed foot inside it
# keys that stand up and whose lettering can be read: place on the desk of the control unit -> name
KEYS = {
    (-30.7, 182): ("button_generator", "Clock generator key"),
    (409, 182): ("button_reset", "Set to zero key"),
    (505.7, 182): ("button_request", "Request key"),
}
POWER = (3, -172, 48)
BRZ_GAP = 24  # the empty place between the two half words


def registers():
    """(name without lamp_, cabinet, row, place from the left, which lamp of the card from the top)."""
    for r in range(8):  # register 7 at the top, 0 at the bottom, as on the panel of SIMH's besm6
        for bit in range(48, 0, -1):
            place = 48 - bit
            yield f"brz{r}_{bit}", 0, 2, place + (place >= BRZ_GAP), 7 - r
    for bit in range(48, 0, -1):  # the strips of the arithmetic unit number 41 .. 1 over places 29 .. 69
        yield f"acc_{bit}", 2, 2, 70 - bit, 0
        yield f"rmr_{bit}", 2, 3, 70 - bit, 0
        yield f"grp_{bit}", 1, 2, 72 - bit, 0
    for bit in range(16, 0, -1):  # 16 is the mark of the supervisor mode
        yield f"pc_{bit}", 1, 1, 37 - bit, 0


def lamps(m, arts, put, at):
    """Controls of all lamps on the card ends. A lens is one flat face of eight corners just before the drawn one, with the same picture."""
    u0, v0, u1, v1 = arts["lens"]
    turn = [math.radians(22.5 + 45 * k) for k in range(8)]
    uvs = [((u0 + u1) / 2 + (u1 - u0) * 0.49 * math.cos(a), (v0 + v1) / 2 + (v1 - v0) * 0.49 * math.sin(a)) for a in turn]
    out = {}
    for name, cab, row, place, n in registers():
        kind = lay.runs(lay.CARDS[cab][row])[place]
        depths, r = lay.LENSES[kind]
        x = (place + 0.5 - lay.SLOTS / 2) * lay.PITCH
        p = (x, lay.CARD_Y - 0.5, lay.CARD_FOOT[row] + lay.CARD_H - depths[n])
        s = Sheet(arts["flat"])
        s.poly([(p[0] + 1.04 * r * math.cos(a), p[1], p[2] + 1.04 * r * math.sin(a)) for a in turn], uvs)
        out[f"lamp_{name}"] = {"of": "cards", "parts": put(cab, [s.object("lens", m["print"])]), "at": at(cab, p), "on": NEON}
    return out
