"""The two pictures of the CDC 6600 console, drawn for this model: python3 blender/hq/machines/cdc6600_screen.py <out.webp>.

What the hardware does is from the dd60A manual: 512 x 512 positions on a square whose corners just touch the edge of the round glass (page 4-2), characters of 5 x 7 dots, 64 in a line, the
capitals and signs of the keyboard. What stands on the screens is invented in the manner of an operator's display: no photo shows it lit."""

import sys

from PIL import Image, ImageDraw, ImageFilter

FONT = {  # five columns a sign, lowest bit at the top
    "A": "7E1111117E", "B": "7F49494936", "C": "3E41414122", "D": "7F4141221C", "E": "7F49494941", "F": "7F09090901", "G": "3E4149497A", "H": "7F0808087F",
    "I": "00417F4100", "J": "2040413F01", "K": "7F08142241", "L": "7F40404040", "M": "7F020C027F", "N": "7F0408107F", "O": "3E4141413E", "P": "7F09090906",
    "Q": "3E4151215E", "R": "7F09192946", "S": "4649494931", "T": "01017F0101", "U": "3F4040403F", "V": "1F2040201F", "W": "3F4038403F", "X": "6314081463",
    "Y": "0708700807", "Z": "6151494543", "0": "3E5149453E", "1": "00427F4000", "2": "4261514946", "3": "2141454B31", "4": "1814127F10", "5": "2745454539",
    "6": "3C4A494930", "7": "0171090503", "8": "3649494936", "9": "064949291E", ".": "0060600000", ",": "0050300000", "=": "1414141414", "-": "0808080808",
    "+": "08083E0808", "*": "14083E0814", "/": "2010080402", "(": "001C224100", ")": "0041221C00", " ": "0000000000",
}  # fmt: skip
LEFT = """
                B. JOB STATUS

         CP  JOB      FL     RA     TIME

         1   SYSTEM   0100   0000
         2   HIVE01   0400   0100   0012.4
         3   ORBIT7   1000   0500   0147.0
         4   MATMUL   0600   1500   0003.1
         5   NEXT
         6   NEXT
         7   PRINT    0020   2300

         CP = ORBIT7      PP = 03 IDLE

         CH  0  FREE       CH  6  DISK
         CH  1  FREE       CH  7  FREE
         CH 10  DISPLAY    CH 12  PRINT
         CH 11  CARDS      CH 13  TAPE


              READY."""
RIGHT = """
                A. DAYFILE

        09.14.02.  HIVE01.  JOB CARD
        09.14.02.  HIVE01.  RUN(S)
        09.14.05.  HIVE01.  COMPILED
        09.14.06.  ORBIT7.  ASSIGN TAPE
        09.14.31.  ORBIT7.  TAPE 1 READY
        09.14.33.  MATMUL.  RUN(S)
        09.14.35.  MATMUL.  LOADED
        09.14.40.  HIVE01.  CP 012.4 SEC
        09.14.41.  HIVE01.  PP 003.0 SEC
        09.14.41.  HIVE01.  END
        09.14.44.  PRINT.   HIVE01
        09.14.58.  MATMUL.  CP 003.1 SEC
        09.15.02.  SYSTEM.  CARDS IN
        09.15.07.  ORBIT7.  WRITE TAPE 2


              TYPE  9.16.00."""


def tube(text, px):
    im = Image.new("L", (px, px), 0)
    d = ImageDraw.Draw(im)
    raster = px * 186 / 270  # the square in a circle of 264 mm; the picture is 270 mm wide
    u = raster / 512
    o = (px - raster) / 2
    for r, line in enumerate(text.strip("\n").split("\n")):
        big = r == 0
        w = 16 if big else 8
        for c, ch in enumerate(line.strip() if big else line):
            if ch == " ":
                continue
            x0 = 256 - 8 * len(line.strip()) + 16 * c if big else 48 + w * c
            y0 = 66 + 16 * r + (0 if big else 6)
            code = FONT[ch]
            for i in range(5):
                bits = int(code[2 * i : 2 * i + 2], 16)
                for j in range(7):
                    if bits >> j & 1:
                        k = w / 8 * 1.28
                        x, y, s = o + (x0 + i * k) * u, o + (y0 + j * k) * u, 0.62 * u * (1.4 if big else 1)
                        d.ellipse((x - s, y - s, x + s, y + s), fill=255)
    glow = im.filter(ImageFilter.GaussianBlur(px / 330))
    ink, halo = (178, 255, 190), (40, 150, 74)
    out = Image.new("RGB", (px, px))
    out.paste(halo, (0, 0), glow)
    out.paste(ink, (0, 0), im)
    return out


def picture(px=1024):
    out = Image.new("RGB", (2 * px, px))
    for i, t in enumerate((LEFT, RIGHT)):
        out.paste(tube(t, px), (i * px, 0))
    return out


if __name__ == "__main__":
    picture().save(sys.argv[1], quality=88, method=6)
