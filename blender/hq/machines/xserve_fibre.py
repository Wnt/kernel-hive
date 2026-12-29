"""Apple's Dual-Channel 4Gb Fibre Channel PCI Express Card (LSI7204EP) in expansion slot 1 of the Xserve (Early 2008).

Sources: LSI's photo and size (xserve_fibre_art.py). Slot 1 takes a card of any height; this one is a low card behind a bracket of full
height, as in the photo. It hangs with its parts down: with the contacts at the right (seen from the front) PCI Express allows nothing else."""

import geo

from machines import xserve_fibre_art as card
from machines import xserve_layout as lay
from machines.dc5800_units import bx
from machines.gateway_boards import sheet as printed_board
from machines.xserve_board import fins, kit
from machines.xserve_kit import SLOTS, block, disc, fix, lathe, rear, rect, sheet, swatch_uv, well
from machines.xserve_rear import SLOT, SZ

EDGE = lay.RISERS[0][0] - 3.3  # tip of the contacts, inside the slot of riser 1
FACE = lay.RISER_PLUG - 0.8  # height of the component side
MID = FACE - 5.1  # middle of the sockets


def across(a):
    """x in the server of a place `a` on the card."""
    return EDGE - card.WIDE + a


def sockets():
    """Ends of the leads: x, y, z in the server's frame, upper controller of the RAID first."""
    return [(across(a), SLOTS + 1.0, MID) for a in card.CAGES]


def outside(m, arts):
    """Bracket with two SFP cages and two light pipes: (parts, {lamp name: lens})."""
    a, b = SLOT[1]
    mouth = [rect(across(q) - 6.9, across(q) + 6.9, MID - 4.6, MID + 4.6) for q in card.CAGES]
    pipes = [(across(q), MID + 1.6) for q in card.PIPES]
    holes = [*mouth, *(disc(x, z, 1.6, 14) for x, z in pipes)]
    plate = rect(rear(b) - 0.6, rear(a) + 0.6, SZ[0] - 1.2, SZ[1] + 1.2)
    out, lamps = [sheet("fc_bracket", plate, holes, SLOTS, SLOTS - 0.9, m["steel"], back=True)], {}
    for q in card.CAGES:
        x = across(q)
        hole = rect(x - 6.7, x + 6.7, MID - 4.4, MID + 4.4)
        out.append(
            sheet(
                "fc_cage",
                rect(x - 7.1, x + 7.1, MID - 4.9, MID + 4.9),
                [hole],
                SLOTS + 1.4,
                SLOTS - 2,
                m["fcage"],
                back=True,
            )
        )
        out += well("fc_well", hole, SLOTS + 1.2, SLOTS - 30, m["fcage"], m["black"])
        out.append(block("fc_tongue", x - 4.6, x + 4.6, SLOTS - 30, SLOTS - 22, MID - 0.5, MID + 0.7, m["dark"], 0.2))
    for i, (x, z) in enumerate(pipes):
        ob = fix(
            lathe("fc_lens", [(1.45, SLOTS - 3), (1.45, SLOTS + 0.5), (1.0, SLOTS + 0.9)], m["sheet"], x, z, 12),
            (x, SLOTS - 1, z),
        )
        lamps[f"lamp_fc_{i}_ready"] = swatch_uv(ob, m, arts, "lens_g")
    return out, lamps


def inside(m, arts):
    """The board itself, for the opened server; drawn parts up, then turned over into its place."""
    k = kit(arts, FACE)
    printed_board(k, "fc4", [card.at(b, a) for b, a in card.OUTLINE], card.BOX, "fcgreen")
    for b, a, w, h, t, name in card.CHIPS:
        x, d = card.at(b, a)
        flat = name if name in ("fcram", "fcflash") else None
        k.at(x, d).box(h, w, t, "chip" if flat else name, z=0.1, taper=0.2, top=flat)
    b, a, w = card.SINK
    x, d = card.at(b, a)
    k.at(x, d).box(w - 3, w - 3, 2.2, "chip", z=0.1)
    k.at(x, d).box(w, w, 2.4, "sock", z=2.3, taper=0.4)
    fins(k, (x - w / 2 + 2, d - w / 2 + 2, x + w / 2 - 2, d + w / 2 - 2), 4.7, 10.6, 7, "sock", 1.4)
    for q in range(6):  # the cuts across the fins leave blocks
        e = d - w / 2 + 3.4 + q * (w - 6.8) / 5
        bx(k, x - w / 2 + 2, x + w / 2 - 2, e - 0.5, e + 0.5, 4.7, 9.2, "sock")
    for a in card.CAGES:
        x, d = card.at(0, a)
        bx(k, x - 7.1, x + 7.1, d - 45.0, d + 0.4, 0.2, 9.9, "zinc")
        for i in range(4):
            for s in (-1, 1):
                k.at(x + s * 4.0, d - 13 - 8.8 * i, 9.92).tube([(1.0, 0.0), (0.98, 0.01)], "dark", "z", 10)
        for s in (-1, 0, 1):
            bx(k, x + s * 4.4 - 1.5, x + s * 4.4 + 1.5, d - 5.6, d + 1.0, 9.9, 10.4, "silver")
    for a in card.PIPES:
        x, d = card.at(0, a)
        bx(k, x - 1.3, x + 1.3, d - 17, d + 0.4, 2.4, 5.0, "white")
    for b, a in card.HOLES:
        x, d = card.at(b, a)
        k.at(x, d).tube([(1.6, 0.02), (1.58, 0.03)], "dark", "z", 12)
    for a in (5.4, 57.4):  # screws of the bracket
        x, d = card.at(10.0, a)
        bx(k, x - 4, x + 4, d - 6, d + 9.6, 0.05, 0.9, "silver")
        k.at(x, d).tube([(2.9, 0.9), (2.7, 2.2), (1.6, 2.7)], "silver", "z", 14)
    return [geo.move(k.make("bits_fibre", m["inside"]), (0, 0, 0), (0, 180, 0), (EDGE / 2, 0, FACE))]


__all__ = ["inside", "outside", "sockets"]
