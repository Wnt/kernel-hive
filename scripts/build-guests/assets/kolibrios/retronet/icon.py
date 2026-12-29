"""icon.py IN.png OUT.png: adds icon 130, a speech bubble, to the end of KolibriOS' icon strip"""

import sys

from PIL import Image, ImageDraw

i = Image.open(sys.argv[1]).convert("RGBA")
o = Image.new("RGBA", (32, i.height + 32))
o.paste(i, (0, 0))
b = Image.new("RGBA", (128, 128))
d = ImageDraw.Draw(b)
for off, col in ((0, (20, 90, 40, 255)), (6, (90, 200, 90, 255))):
    d.rounded_rectangle((8 + off, 14 + off, 120 - off, 92 - off), 26, fill=col)
    d.polygon([(30 + off, 84 - off), (30 + off, 120 - 2 * off), (66 - off, 84 - off)], fill=col)
for x in (36, 64, 92):
    d.ellipse((x - 8, 45, x + 8, 61), fill="white")
o.paste(b.resize((32, 32), Image.LANCZOS), (0, i.height))
o.save(sys.argv[2], optimize=True)
