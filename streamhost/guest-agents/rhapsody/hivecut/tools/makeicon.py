#!/usr/bin/env python3
"""makeicon.py <out.tiff>: draws HiveCut's icon, a strip of film cut on a cell of honeycomb. Needs Pillow."""

import math
import sys

from PIL import Image, ImageDraw

S = 8  # drawn at eight times the size, then reduced
SIZE = (48 * S, 48 * S)


def box(x0, y0, x1, y1):
    return [x0 * S, y0 * S, x1 * S, y1 * S]


def cell(x, y, r):
    a = [math.radians(60 * i + 30) for i in range(6)]
    return [((x + r * math.cos(t)) * S, (y + r * math.sin(t)) * S) for t in a]


icon = Image.new("RGBA", SIZE, (0, 0, 0, 0))
draw = ImageDraw.Draw(icon)
draw.polygon(cell(26, 25, 22), fill=(0, 0, 0, 70))
draw.polygon(cell(24, 23, 22), fill=(120, 78, 10, 255))
draw.polygon(cell(24, 23, 20.6), fill=(246, 184, 44, 255))
draw.polygon(cell(24, 23, 18), fill=(255, 208, 84, 255))

film = Image.new("RGBA", SIZE, (0, 0, 0, 0))
draw = ImageDraw.Draw(film)
draw.rectangle(box(-4, 15, 52, 33), fill=(28, 28, 40, 255))
for x in range(-3, 52, 5):
    draw.rectangle(box(x, 16.4, x + 2.6, 18.6), fill=(235, 235, 240, 255))
    draw.rectangle(box(x, 29.4, x + 2.6, 31.6), fill=(235, 235, 240, 255))
for i, colour in enumerate(((90, 110, 220), (70, 170, 150), (210, 90, 80))):
    draw.rectangle(box(3 + i * 15, 20, 16 + i * 15, 28), fill=colour + (255,))
film = film.rotate(18, resample=Image.BICUBIC, center=(24 * S, 24 * S))
inside = Image.new("L", SIZE, 0)
ImageDraw.Draw(inside).rectangle(box(1, 1, 47, 46), fill=255)
icon.paste(film, (0, 0), Image.composite(film.getchannel("A"), Image.new("L", SIZE, 0), inside))

draw = ImageDraw.Draw(icon)
for colour, width in (((255, 255, 255, 255), 2.2), ((200, 30, 30, 255), 1.2)):
    draw.line(box(33, 3, 21, 45), fill=colour, width=int(width * S))
icon = icon.resize((48, 48), Image.LANCZOS)
icon.putalpha(icon.getchannel("A").point(lambda v: 255 if v > 110 else 0))
icon.save(sys.argv[1])
