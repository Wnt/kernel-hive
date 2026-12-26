"""First picture for the VT340's tube: a short session at a terminal of the BESM-6 under the Dispak system, 1280 x 960, sixteen
lines of eighty characters in green. A drawing of our own; the letters are dots on the 7 x 9 raster of the real terminal.
Run with the system Python that has Pillow: vt340_screen.py OUT.webp"""

import sys

# 5 x 9 letters, rows from the top, five bits each; the two free columns are the gap
GLYPHS = {
    "А": "0E1111111F11111111", "Б": "1F1010101E1111111E", "В": "1E1111111E1111111E", "Г": "1F1010101010101010", "Д": "060A0A0A0A0A0A1F11",
    "Е": "1F1010101E1010101F", "И": "111111131519111111", "Й": "150411131519111111", "К": "111112141814121111", "Л": "070909090909091111", "М": "111B15151111111111",
    "Н": "111111111F11111111", "О": "0E111111111111110E", "П": "1F1111111111111111", "Р": "1E1111111E10101010", "С": "0E111010101010110E",
    "Т": "1F0404040404040404", "У": "1111110F010101110E", "Ц": "121212121212121F01", "Ш": "15151515151515151F", "Ы": "111111191515151519", "Ь": "101010101E1111111E", "Я": "0F1111110F05091111", "Ч": "1111110F0101010101",
    "0": "0E1111131519110E00", "1": "040C0404040404040E", "2": "0E1101010204080010", "3": "1F0102040601010E00", "4": "02060A0A121F020202", "5": "1F10101E010101110E",
    "6": "0E10101E111111110E", "7": "1F0101020204040404", "8": "0E1111110E1111110E", "9": "0E1111110F0101010E", ":": "000004040000040400", ".": "000000000000000C0C",
    "-": "000000001F00000000", " ": "000000000000000000", "=": "0000001F001F000000", ">": "100804020102040810", "_": "00000000000000001F",
}  # fmt: skip
GLYPHS["2"] = "0E1101010204081010"[:16] + "1F"
GLYPHS["0"] = "0E111113151911110E"
GLYPHS["3"] = "1F0102040E0101110E"
LINES = ["", "ВРЕ", " ДАТА:26.12.96 ВРЕМЯ:19.13.40", "ДАТ", " ДАТА:26.12.96", "ВЦПП", " НЕТ", "", "ВРЕ", " ДАТА:26.12.96 ВРЕМЯ:19.21.05", "_"]


def picture():
    from PIL import Image, ImageChops, ImageDraw, ImageFilter

    im = Image.new("RGB", (1280, 960), (6, 17, 12))
    d = ImageDraw.Draw(im)
    for r, line in enumerate(LINES):
        for c, ch in enumerate(line):
            bits = bytes.fromhex(GLYPHS[ch])
            for y, row in enumerate(bits):
                for x in range(5):
                    if row >> (4 - x) & 1:
                        px, py = c * 16 + 2 + x * 2.4, r * 60 + 10 + y * 4
                        d.rectangle((px, py, px + 2.2, py + 2.6), fill=(128, 246, 178))
    glow = im.filter(ImageFilter.GaussianBlur(3)).point(lambda v: min(255, int(v * 1.1)))
    return ImageChops.lighter(im, glow)


if __name__ == "__main__":
    picture().save(sys.argv[1], quality=92)
