"""makeicons.py <out.tiff>: draws the buttons' icons, one row of 16x16 squares. Needs Pillow.
The order is that of the enum in app.h."""

import sys

from PIL import Image, ImageDraw

INK = (28, 30, 40, 255)
GREEN = (22, 128, 58, 255)
RED = (186, 32, 32, 255)
BLUE = (46, 74, 168, 255)
STEEL = (196, 202, 214, 255)
WHITE = (255, 255, 255, 255)
AMBER = (232, 160, 24, 255)
FAINT = (120, 122, 132, 255)
NONE = (0, 0, 0, 0)

icons = []


def icon():
    im = Image.new("RGBA", (16, 16), NONE)
    icons.append(im)
    return ImageDraw.Draw(im)


def right(d, x, w, colour=INK, y=8):
    """A triangle that points to the right, its sides one clean step a row."""
    for i in range(w):
        d.line([x + i, y - w + 1 + i, x + i, y + w - 1 - i], fill=colour)


def left(d, x, w, colour=INK, y=8):
    for i in range(w):
        d.line([x + w - 1 - i, y - w + 1 + i, x + w - 1 - i, y + w - 1 - i], fill=colour)


def art(rows, colours):
    d = icon()
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c != ".":
                d.point([x, y], fill=colours[c])


d = icon()  # start
d.rectangle([1, 3, 2, 13], fill=INK)
left(d, 3, 6)
left(d, 9, 6)
d = icon()  # the cut before
d.rectangle([3, 3, 4, 13], fill=INK)
left(d, 6, 6)
d = icon()  # play
for i in range(5):
    d.rectangle([3 + 2 * i, 3 + i, 4 + 2 * i, 13 - i], fill=GREEN)
d.rectangle([13, 8, 13, 8], fill=GREEN)
d = icon()  # stop
d.rectangle([3, 3, 12, 12], fill=RED)
d.line([3, 3, 12, 3], fill=(232, 110, 100, 255))
d.line([3, 3, 3, 12], fill=(232, 110, 100, 255))
d = icon()  # the cut after
right(d, 4, 6)
d.rectangle([11, 3, 12, 13], fill=INK)
d = icon()  # end
right(d, 1, 6)
right(d, 7, 6)
d.rectangle([13, 3, 14, 13], fill=INK)

INKS = {"#": INK, "s": STEEL, "w": WHITE, "r": RED, "a": AMBER, "b": BLUE, "g": GREEN, "f": FAINT}
# split: a clip and a blade through it
art(
    [
        ".......##.......",
        ".......##.......",
        "......#ss#......",
        "......#ws#......",
        "......#ws#......",
        "......#ws#......",
        "bbbbb.#ws#.bbbbb",
        "bwwwb.#ws#.bwwwb",
        "bwwwb.#ws#.bwwwb",
        "bwwwb.#ws#.bwwwb",
        "bwwwb..##..bwwwb",
        "bwwwb..##..bwwwb",
        "bbbbb......bbbbb",
        ".......rr.......",
        ".......rr.......",
        "................",
    ],
    INKS,
)
# delete: a waste basket
art(
    [
        "................",
        "......####......",
        "..############..",
        "..#ssssssssss#..",
        "..############..",
        "...#wsswsswss#..",
        "...#w#sw#sw#s#..",
        "...#w#sw#sw#s#..",
        "...#w#sw#sw#s#..",
        "...#w#sw#sw#s#..",
        "...#w#sw#sw#s#..",
        "...#w#sw#sw#s#..",
        "...#wsswsswss#..",
        "...###########..",
        "................",
        "................",
    ],
    INKS,
)
UNDO = [
    "................",
    "................",
    ".....b..........",
    "....bb..........",
    "...bbb..........",
    "..bbbbbbbbb.....",
    ".bbbbbbbbbbbb...",
    "..bbbbbbbbbbbb..",
    "...bbb.....bbb..",
    "....bb......bbb.",
    ".....b......bbb.",
    "............bbb.",
    "...........bbb..",
    ".........bbbb...",
    "................",
    "................",
]
art(UNDO, INKS)
art([row[::-1] for row in UNDO], INKS)  # redo
# snap: a magnet
art(
    [
        "................",
        "..####....####..",
        "..#ww#....#ww#..",
        "..#ww#....#ww#..",
        "..####....####..",
        "..#rr#....#rr#..",
        "..#rr#....#rr#..",
        "..#rr#....#rr#..",
        "..#rr#....#rr#..",
        "..#rrr#..#rrr#..",
        "...#rrr##rrr#...",
        "...#rrrrrrrr#...",
        "....#rrrrrr#....",
        ".....######.....",
        "................",
        "................",
    ],
    INKS,
)


def lens(sign):
    d = icon()
    d.line([9, 9, 14, 14], fill=INK, width=2)
    d.line([10, 9, 14, 13], fill=INK, width=2)
    d.ellipse([1, 1, 11, 11], fill=WHITE, outline=INK)
    d.line([4, 6, 8, 6], fill=BLUE)
    if sign:
        d.line([6, 4, 6, 8], fill=BLUE)


lens(False)  # zoom out
lens(True)  # zoom in
# the whole project
art(
    [
        "................",
        "#..............#",
        "#..............#",
        "#..b........b..#",
        "#.bb........bb.#",
        "#bbbbbbbbbbbbbb#",
        "#.bb........bb.#",
        "#..b........b..#",
        "#..............#",
        "#.############.#",
        "#.#aa#ggggg#a#.#",
        "#.#aa#ggggg#a#.#",
        "#.############.#",
        "#..............#",
        "................",
        "................",
    ],
    INKS,
)
# title: a T on a picture
art(
    [
        "................",
        "################",
        "#bbbbbbbbbbbbbb#",
        "#bbbbbbbbbbbbbb#",
        "#bbwwwwwwwwwwbb#",
        "#bbwwwwwwwwwwbb#",
        "#bbwbbwwwwbbwbb#",
        "#bbbbbbwwbbbbbb#",
        "#bbbbbbwwbbbbbb#",
        "#bbbbbbwwbbbbbb#",
        "#bbbbbbwwbbbbbb#",
        "#bbbbbwwwwbbbbb#",
        "#bbbbbbbbbbbbbb#",
        "################",
        "................",
        "................",
    ],
    INKS,
)
FILM = [
    "................",
    "############....",
    "#w#w#w#w#w#w....",
    "############....",
    "#ssssssssss#....",
    "#ssssssssss#....",
    "#ssssssssss#....",
    "#ssssssssss#....",
    "############....",
    "#w#w#w#w#w#w....",
    "############....",
]
# make movie: film, and an arrow out of it
art(
    [
        *FILM[:4],
        "#sssssssss.a....",
        "#sssssssss.aa...",
        "#ssssaaaaaaaaa..",
        "#ssssaaaaaaaaaa.",
        "#####aaaaaaaaa..",
        "#w#w#w#w#w.aa...",
        "##########.a....",
        "................",
        "................",
    ],
    INKS,
)
# import: film, and an arrow into it
art(
    [
        "......gg........",
        "......gg........",
        "......gg........",
        "...gggggggg.....",
        "....gggggg......",
        ".....gggg.......",
        "......gg........",
        "################",
        "#w#w#w##w#w#w#w#",
        "################",
        "#ssssssssssssss#",
        "#ssssssssssssss#",
        "################",
        "#w#w#w##w#w#w#w#",
        "################",
        "................",
    ],
    INKS,
)
# eye: this track is seen
EYE = [
    "................",
    "................",
    "................",
    ".....######.....",
    "...##wwwwww##...",
    "..#wwwbbbbwww#..",
    ".#wwwbb##bbwww#.",
    "#wwwwb####bwwww#",
    ".#wwwbb##bbwww#.",
    "..#wwwbbbbwww#..",
    "...##wwwwww##...",
    ".....######.....",
    "................",
    "................",
    "................",
    "................",
]
art(EYE, INKS)
art(
    [
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "f..............f",
        ".ff..........ff.",
        "...ff......ff...",
        "..f..ffffff..f..",
        ".f...f....f...f.",
        "....f......f....",
        "................",
        "................",
        "................",
        "................",
    ],
    INKS,
)
SPEAKER = [
    "................",
    "................",
    "......##....#...",
    ".....#s#.....#..",
    "....#ws#..#..#..",
    ".####ws#...#..#.",
    ".#ss#ws#...#..#.",
    ".#ss#ws#...#..#.",
    ".#ss#ws#...#..#.",
    ".####ws#...#..#.",
    "....#ws#..#..#..",
    ".....#s#.....#..",
    "......##....#...",
    "................",
    "................",
    "................",
]
art(SPEAKER, INKS)
art([row[:8].replace("#", "f").replace("w", "s") + "........" for row in SPEAKER], INKS)
d = ImageDraw.Draw(icons[-1])
d.line([10, 5, 14, 9], fill=RED)
d.line([10, 9, 14, 5], fill=RED)
# new title and clip: a plain strip of film for headings
art(["................", "................", "................", *FILM[1:]], INKS)

out = Image.new("RGBA", (16 * len(icons), 16), NONE)
for i, im in enumerate(icons):
    out.paste(im, (16 * i, 0))
out.save(sys.argv[1], compression="raw")
