#!/usr/bin/env python3
"""Writes Demo.hivecut, the project HiveCut opens with. Times are in seconds."""

T = {"V3": 0, "V2": 1, "V1": 2, "A1": 3, "A2": 4, "A3": 5}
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


N, FAX, HALL = "NotThisOne.mov", "FaxYourBestie.mov", "HallTour.mov"
add("V1", 0, 4.5, N, 65.1, fades=(0.3, 0))
add("V1", 4.5, 4.5, N, 6.5, begin=DISSOLVE)
add("V1", 9, 4.5, N, 14, begin=DISSOLVE)
add("V1", 13.5, 4, N, 21.6, begin=WIPE)
for i, at in enumerate((37.5, 38.8, 40.2, 41.5, 42.9, 44.1, 45.5, 47.1)):
    add("V1", 17.5 + i * 0.9, 0.9, N, at)
add("V1", 24.7, 5.3, N, 50.5, begin=DISSOLVE)
add("V2", 26, 1.9, N, 69.7, place=TR, fades=(0.3, 0.3))
add("V1", 30, 6, FAX, 24.5, place=LEFT)
add("V2", 30, 6, HALL, 0, place=RIGHT, fades=(0.5, 0))
add("V1", 36, 6.6, "Ident.mov", link=1)
add("V3", 0.9, 3.2, "Kernel Hive", fades=(0.4, 0.4))
add("V3", 5.2, 3.2, "NeXT Cube", place=BL, fades=(0.3, 0.3))
add("V3", 9.8, 3.2, "Cray X-MP", place=BL, fades=(0.3, 0.3))
add("V3", 25, 4.4, "Commodore 64", place=BL, fades=(0.3, 0.3))
add("A1", 0, 36.6, "Prelude.mov", 1.3, fades=(0, 1.5))
add("A2", 30, 6, "FaxSounds.mov", 0, fades=(0.2, 0.5), level=45)
add("A3", 36, 6.6, "Ident.mov", link=1)

out = ['{\n    format = "HiveCut 1";\n    off = ("0", "0", "0", "0", "0", "0");\n    clips = (']
out.append(",\n".join("        {" + " ".join(f'{k} = "{v}";' for k, v in c.items()) + "}" for c in clips))
out.append("    );\n}\n")
open(__file__.rsplit("/", 1)[0] + "/Demo.hivecut" if "/" in __file__ else "Demo.hivecut", "w").write("\n".join(out))
