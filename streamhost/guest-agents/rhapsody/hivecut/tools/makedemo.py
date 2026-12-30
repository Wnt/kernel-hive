#!/usr/bin/env python3
"""Writes Demo.hivecut, the project HiveCut opens with. Times are in seconds."""

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__)) + "/"
T = {"V3": 0, "V2": 1, "V1": 2, "A1": 3, "A2": 4, "A3": 5, "A4": 6}
NAMES = ("", "", "", "Searcher", "Narrator", "Music", "Sounds")
FULL, FILL, LEFT, RIGHT, TL, TR, BL, BR = range(8)
CUT, DISSOLVE, WIPE = range(3)
clips = []


def f(seconds):
    return round(seconds * 30)


def add(track, start, length, what, at=0.0, place=FULL, begin=CUT, fades=(0, 0), level=100, link=0):
    c = dict(
        track=T[track],
        start=f(start),
        length=f(length),
        fadeIn=f(fades[0]),
        fadeOut=f(fades[1]),
        level=level,
        place=place,
        transition=begin,
        overlap=20 if begin else 0,
        link=link,
    )
    c["in"] = f(at)
    c["file" if what.endswith(".mov") else "title"] = what
    clips.append(c)


# "Not This One", put together again from its parts: every shot, every line of the two
# speakers (lines.json: frames in the film and in the speaker's file), the music, the ident.
N, HALL = "NotThisOne.mov", "HallTour.mov"
MACHINE = 41.25 / 30
cuts = [0, 6.2, 13.4, 21.2, 28.2] + [37.2 + i * MACHINE for i in range(8)] + [48.2]
cuts += [49.2, 58.9, 64.8, 67.2, 69.6, 71.7, 76.9]
for a, b in zip(cuts, cuts[1:]):
    if a != 48.2:  # black
        a, b = f(a) / 30, f(b) / 30
        add("V1", a, b - a, N, a)
add("V1", 76.9, 6.6, "Ident.mov", begin=DISSOLVE, link=1)
add("V2", 56, 1.9, N, 69.7, place=TR, fades=(0.3, 0.3))
add("V2", 65.5, 4, HALL, 11, place=TR, fades=(0.4, 0.4))
for at, name in ((7, "NeXT Cube"), (14.6, "Cray X-MP"), (22, "SGI"), (29, "Power Mac G4 Cube"), (50, "Commodore 64")):
    add("V3", at, 3.2, name, place=BL, fades=(0.3, 0.3))
for x in json.load(open(HERE + "lines.json")):
    add("A1" if x["file"] == "Searcher.mov" else "A2", x["start"] / 30, x["length"] / 30, x["file"], x["at"] / 30)
add("A3", 0, 82, "TrailerMusic.mov", level=65)
add("A4", 76.9, 6.6, "Ident.mov", level=80, link=1)

out = ['{\n    format = "HiveCut 1";\n    off = ("0", "0", "0", "0", "0", "0", "0");\n    names = (' + ", ".join(f'"{n}"' for n in NAMES) + ');\n    clips = (']
out.append(",\n".join("        {" + " ".join(f'{k} = "{v}";' for k, v in c.items()) + "}" for c in clips))
out.append("    );\n}\n")
open(HERE + "../Demo.hivecut", "w").write("\n".join(out))
