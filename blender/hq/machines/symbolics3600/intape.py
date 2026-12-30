"""Cartridge tape drive of the opened Symbolics 3600: Cipher's Quarterback, sold as Symbolics' TD20 (field maintenance manual, PDF page 232: photo
with one board over the front and a second, higher one at the rear). Colours from Cipher's product line brochure. The mechanism below the board
follows page 229: roller, head, sensors and switches at the inner edge of the cartridge. Its castings and motors are ESTIMATES."""

import math

from machines.symbolics3600 import layout as lay
from machines.symbolics3600.inkit import Work

CX = -115.0
X0, X1 = CX - 108.5, CX + 108.5
Y0, Y1 = lay.RECESS_Y + 18.0, lay.RECESS_Y + 372.0
Z0, Z1 = 1527.0, 1640.0
DECK = 1571.0
BOARD = (CX - 102.5, Y0 + 10, Z1 + 2)


def drive(m, arts):
    s = Work(arts)
    t = lay.TAPE
    # black front with its slot
    for a, b, c, d in ((X0, X1, Z0, t[2]), (X0, X1, t[3], Z1), (X0, t[0], t[2], t[3]), (t[1], X1, t[2], t[3])):
        s.block(a, b, Y0, Y0 + 5, c, d, "black")
    # sheet sides and floor, holes and screws as on Cipher's drives
    for x, d in ((X0 + 2, 1), (X1 - 2, -1)):
        a, b = sorted((x, x + d * 1.6))
        s.block(a, b, Y0 + 5, Y1, Z0 + 4, Z1 - 8, "white")
        for y in (Y0 + 60, Y0 + 170, Y0 + 300):
            s.rod(0, y, Z0 + 18, 4, *sorted((x - d * 0.2, x)), "dark", "x", 10)
            s.hex(x, y + 18, Z0 + 18, 3, -d * 2, "x")
    s.block(X0 + 3.6, X1 - 3.6, Y0 + 5, Y1, Z0 + 4, Z0 + 5.6, "white")
    s.block(X0 + 3.6, X1 - 3.6, Y1 - 1.6, Y1, Z0 + 5.6, 1580, "white")
    for x in (X0 + 24, X1 - 24):  # feet on the roof of the inner cabinet
        s.block(x - 10, x + 10, Y0 + 40, Y1 - 40, lay.DOOR + 0.2, Z0 + 4, "sheet2")
    # deck casting with its pillars, tracks beside the cartridge
    s.block(X0 + 12, X1 - 12, Y0 + 8, Y0 + 226, DECK - 6, DECK, "cast")
    for x in (X0 + 18, X1 - 18):
        for y in (Y0 + 20, Y0 + 214):
            s.rod(x, y, 0, 6, Z0 + 5.6, DECK - 6, "cast2", "z", 10)
    for x in (CX - 82, CX + 78):
        s.block(x, x + 4, Y0 + 8, Y0 + 116, DECK, DECK + 24, "cast2")
        s.block(x - 4, x + 8, Y0 + 60, Y0 + 80, DECK + 24, DECK + 27, "sheet")
    # cartridge: metal base, clear cover with the reels under it
    y = Y0 + 12
    s.block(CX - 76, CX + 76, y, y + 102, DECK + 1.5, DECK + 4, "foil")
    s.box(152, 100, 12.6, "smoke", CX, y + 51, DECK + 4, "reel", 0.8)
    # roller on its motor, head on the slide moved by a screw
    y = Y0 + 128
    s.rod(CX + 2, y, 0, 26, Z0 + 7, DECK - 7, "black2", "z", 24)
    s.rod(CX + 2, y, 0, 9, DECK, DECK + 6, "bright", "z", 16)
    s.rod(CX + 2, y, 0, 13, DECK + 6, DECK + 17, "rubber", "z", 20)
    s.rod(CX + 2, y, 0, 4, DECK + 17, DECK + 20, "bright", "z", 10)
    s.box(44, 36, 12, "cast", CX + 46, y + 22, DECK)
    s.box(20, 14, 16, "sheet", CX + 46, y - 2, DECK + 6, None, 1.0)
    s.box(15, 4, 12, "copper", CX + 46, y - 10, DECK + 8)
    s.box(7, 10, 14, "black2", CX + 65, y - 3, DECK + 6)
    for q in (32, 60):
        s.rod(CX + q, y + 32, 0, 3, DECK + 12, DECK + 40, "bright", "z", 10)
    s.rod(CX + 46, y + 34, 0, 4, DECK + 12, DECK + 28, "gold", "z", 10)
    s.box(38, 38, 22, "black2", CX + 46, y + 66, DECK + 1, None, 1.5)
    s.rod(CX + 46, y + 66, 0, 12, DECK + 23, DECK + 25, "bright", "z", 16)
    s.box(38, 38, 0.8, "sheet", CX + 46, y + 66, DECK + 25)
    # sensors of the tape's holes, switches for "cartridge in" and "safe"
    s.box(14, 18, 20, "chip", CX - 32, y + 2, DECK)
    s.rod(CX - 32, 0, DECK + 12, 2, y - 8, y - 6, "sred", "y", 8)
    for q in (-52, -66):
        s.box(8, 20, 13, "chip2", CX + q, y + 4, DECK)
        s.rod(CX + q, 0, DECK + 9, 2, y - 10, y - 6, "white", "y", 8)
        s.box(3, 6, 4, "bright", CX + q, y + 17, DECK + 3)
    s.loom(
        [
            (CX - 32, y + 12, DECK + 14),
            (CX - 30, y + 40, DECK + 20),
            (CX - 10, y + 70, DECK + 34),
            (CX - 4, y + 96, DECK + 60),
        ],
        ["wred", "cable", "wyellow", "wwhite", "wblue"],
        1.0,
        2.1,
        (1, 0, 0),
    )
    s.loom(
        [
            (CX + 46, y + 6, DECK + 16),
            (CX + 20, y + 24, DECK + 30),
            (CX + 8, y + 60, DECK + 40),
            (CX + 12, y + 96, DECK + 60),
        ],
        ["wred", "wwhite", "wgreen", "cable"],
        1.0,
        2.1,
        (1, 0, 0),
    )
    # posts of the front board; the higher board at the rear
    for u, v in ((5, 207), (200, 207), (5, 5), (200, 5)):
        s.rod(BOARD[0] + u, BOARD[1] + v, 0, 3.4, DECK if v < 100 else Z0 + 6, Z1 + 0.2, "white", "z", 6)
    x, y, z = BOARD[0], Y1 - 116, Z1 + 12
    s.put_board("form", (1, 0, 0), (0, 1, 0), (x, y, z), "board")
    for u, v in ((5, 107), (200, 107), (5, 5), (200, 5)):
        s.rod(x + u, y + v, 0, 3.4, Z0 + 6, z - 1.8, "white", "z", 6)
    s.rod(CX - 60, Y1 - 60, 0, 20, Z0 + 6, Z0 + 60, "bluecap", "z", 20)
    s.sink(CX - 10, CX + 80, Y1 - 90, Y1 - 20, Z0 + 6, 46, 12, "y", "fin")
    return [s.make("tape_drive", m["inside"], 40)]


def board(m, arts):
    """The board over the mechanism."""
    s = Work(arts)
    s.put_board("tape", (1, 0, 0), (0, 1, 0), BOARD)
    return [s.make("tape_board", m["inside"], 40)]


__all__ = ["BOARD", "board", "drive", "math"]
