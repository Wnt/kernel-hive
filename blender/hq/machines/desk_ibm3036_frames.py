"""The two display frames of the IBM 3036 as pictures, 25 rows of 80 columns.

    python3 blender/hq/machines/desk_ibm3036_frames.py [layout.json]

writes desk_ibm3036_operator.webp and desk_ibm3036_activity.webp beside this file and, if a name is given, the layout of the
activity frame for whoever moves its bars. Both follow IBM's guide GC20-1859-4, figures 20.25.1 and 20.25.5, with the placeholders
as printed there. The letters are drawn with a free font: the shape of the console's own characters is an ESTIMATE.
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
COLS, ROWS = 80, 25
CELL = (20, 46)
GREEN, GROUND = (112, 255, 150), (3, 12, 7)
LEFT = 1  # column 0 holds the attribute of the line

OPERATOR = (
    (0, 27, "OPERATOR CONTROLS"),
    (1, 0, "O-OPERATOR FUNCTIONS"), (1, 27, "L-LOAD UNIT ADDRESS"), (1, 51, "W-INITIALIZE COMPONENTS"),
    (2, 1, "2-RESTART"), (2, 30, "000"), (2, 52, "1-ENTIRE COMPLEX"),
    (3, 1, "3-SYSTEM RESET"), (3, 52, "2-PROCESSOR ONLY"),
    (4, 1, "4-LOAD"), (4, 27, "I-SET IC"), (4, 52, "3-DIRECTOR 1 ONLY"),
    (5, 1, "5-STORE STATUS"), (5, 30, "00 00 00"), (5, 52, "4-DIRECTOR 2 ONLY"),
    (6, 1, "6-SYSTEM RESET (CLEAR)"), (6, 52, "5-DIRECTOR 3 ONLY"),
    (7, 1, "7-LOAD (CLEAR)"), (7, 27, "R-RATE CONTROL"), (7, 52, "6-PROCESSOR UCODE ONLY"),
    (8, 29, "1-PROCESS"), (9, 29, "2-I STEP"),
    (10, 0, "X-EXECUTE OPERATOR FUNCTION"),
    (12, 2, "ADDRESS COMPARE FUNCTIONS"),
    (13, 0, "_" * 42), (13, 55, "F-CHECK STOP"),
    (14, 0, "A-ADDRESS COMPARE"), (14, 25, "B-ADDR COMP ACTION"), (14, 57, "1-NO STOP"),
    (15, 0, "S-ADDRESS COMPARE"), (15, 26, "1-NO STOP"), (15, 57, "2-STOP"),
    (16, 2, "(ON STORE ONLY)"), (16, 26, "2-STOP"),
    (17, 1, "1-IC LOGICAL"),
    (18, 1, "2-PROC LOGICAL"), (18, 25, "C-ADDRESS COMPARAND"),
    (19, 1, "3-PROC ABSOLUTE"), (19, 30, "00 00 00"),
    (20, 1, "4-PROC/CHAN"), (21, 1, "5-CHAN"),
    (24, 15, "FRM OP (KASI) PSW=HHHHHHHH HHHHHHHH  SMWTV D YYYY T <XX>"),
)  # fmt: skip
BAR, WIDE = 5, 41  # first column of the rulers and their length
RULERS, BARS = tuple(range(3, 22, 2)), tuple(range(4, 21, 2))
SCALE = "0  10  20  30  40  50  60  70  80  90  100"
ACTIVITY = (
    (0, 28, "SYSTEM ACTIVITY"),
    (2, BAR, SCALE), (22, BAR, SCALE), (3, 0, "FUNC"),
    *((r, BAR, "+---" * 10 + "+") for r in RULERS),
    (2, 49, "S-SELECT FUNCTION"), (3, 52, "1 - PROC/CHAN"), (4, 52, "2 - PROC BY KEY"), (5, 52, "3 - CHAN UTIL"), (6, 52, "4 - CHAN OVERLAP"),
    (9, 49, "M-CHANNEL  MASK (0/1)"), (10, 52, "0123456789ABCDEF"), (11, 52, "0000000000000000"),
    (13, 49, "C-PROCESSOR MODE"), (14, 52, "1 - TOTAL"), (15, 52, "2 - SUPERVISOR"), (16, 52, "3 - PROBLEM"),
    (18, 49, "R-REFRESH PERIOD- 01"), (19, 52, "(1-60 SECONDS)"), (21, 49, "A-ACTIVATE"), (22, 49, "P-CANCEL"),
)  # fmt: skip


def rows(items):
    grid = [[" "] * COLS for _ in range(ROWS)]
    for r, c, s in items:
        for i, ch in enumerate(s):
            if grid[r][LEFT + c + i] != " " and ch != " ":
                raise ValueError(f"two texts at row {r}, column {c + i}")
            grid[r][LEFT + c + i] = ch
    return ["".join(r) for r in grid]


def picture(lines, path):
    from PIL import Image, ImageDraw, ImageFilter, ImageFont

    k = 3
    w, h = CELL[0] * k, CELL[1] * k
    im = Image.new("L", (COLS * w, ROWS * h), 0)
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(f"{os.environ['HQ_FONTS']}/MPLUSRounded1c-Medium.ttf", round(h * 0.76))
    cell = {}
    for ch in {c for r in lines for c in r if c not in " _-"}:
        x0, y0, x1, y1 = f.getbbox(ch, anchor="ls")
        t = Image.new("L", (x1 - x0 + 4, h), 0)
        ImageDraw.Draw(t).text((2 - x0, h * 0.78), ch, font=f, fill=255, anchor="ls")
        if t.width > w * 0.84:
            t = t.resize((round(w * 0.84), h), Image.LANCZOS)
        cell[ch] = t
    for r, line in enumerate(lines):
        for c, ch in enumerate(line):
            x, y = c * w, r * h
            if ch == "_":
                d.rectangle((x, y + h * 0.84, x + w, y + h * 0.9), fill=255)
            elif ch == "-":
                d.rectangle((x + w * 0.16, y + h * 0.49, x + w * 0.84, y + h * 0.545), fill=255)
            elif ch in cell:
                t = cell[ch]
                im.paste(255, (x + (w - t.width) // 2, y), t)
    im = im.resize((COLS * CELL[0], ROWS * CELL[1]), Image.LANCZOS)
    glow = im.filter(ImageFilter.GaussianBlur(5)).point(lambda v: v * 0.45)
    lit = Image.composite(im, glow, im)
    out = Image.composite(Image.new("RGB", im.size, GREEN), Image.new("RGB", im.size, GROUND), lit)
    out.save(path, quality=90, method=6)


def layout():
    """What the hall needs to move the bars: rows and columns from 0, as in the picture."""
    return {
        "source": "GC20-1859-4, A Guide to the IBM 3033, figure 20.25.5 and the text on its pages 64 and 65",
        "picture": "desk_ibm3036_activity.webp",
        "size": {"columns": COLS, "rows": ROWS, "cell_px": list(CELL), "picture_px": [COLS * CELL[0], ROWS * CELL[1]]},
        "colours": {"text": "#%02x%02x%02x" % GREEN, "ground": "#%02x%02x%02x" % GROUND},
        "percent_scale": {"first_column": LEFT + BAR, "last_column": LEFT + BAR + WIDE - 1, "zero": LEFT + BAR, "hundred": LEFT + BAR + WIDE - 1,
                          "percent_per_column": 2.5, "tick_every_columns": 4, "scale_rows": [2, 22], "ruler_rows": list(RULERS)},
        "bars": [{"bar": i + 1, "row": r, "first_column": LEFT + BAR, "last_column": LEFT + BAR + WIDE - 1} for i, r in enumerate(BARS)],
        "function_code_columns": [LEFT, LEFT + 3],
        "empty_in_the_figure": "The figure shows the frame before monitoring starts: no bar has a length and no code stands at its left.",
        "not_known": "Which character a bar is made of, and what stands under FUNC beside each bar, is not in the guide: an ESTIMATE if shown.",
        "functions": {
            "1": {"name": "PROC/CHAN", "bars": {"1": "processor activity in the selected processor mode (C)", "2": "first channel of the channel mask (M), counted left to right",
                  "3-5": "second to fourth selected channel", "6-9": "overlap of processor and channel, for the same four channels in the same order"}},
            "2": {"name": "PROC BY KEY", "bars": {"1": "total activity of the selected storage protect keys in the selected processor mode",
                  "2-9": "up to eight selected storage protection keys, left to right in the PROC KEY MASK"}},
            "3": {"name": "CHAN UTIL", "bars": {"1": "utilization of any of the selected channels", "2-9": "utilization of each of the first eight selected channels, left to right in the mask"}},
            "4": {"name": "CHAN OVERLAP", "bars": {"1": "percentage of overlap of all the channels selected in the mask"}},
        },
        "items": {
            "S": "select function: 1 to 4", "M": {"meaning": "channel mask, one digit 0 or 1 under each channel 0 to F", "row": 11, "columns": [LEFT + 52, LEFT + 67]},
            "C": "processor mode: 1 total, 2 supervisor, 3 problem state",
            "R": {"meaning": "refresh period, 1 to 60 seconds; a minimum, the real one may be longer", "row": 18, "columns": [LEFT + 67, LEFT + 68]},
            "A": {"meaning": "starts monitoring; while it runs a lozenge right of the item goes on and off with every refresh", "row": 21, "lozenge_after_column": LEFT + 58},
            "P": "stops monitoring",
        },
        "message": {"where": "upper right corner", "running": "MEASUREMENT ACTIVE", "port_taken": "PROC PORT BUSY (the first port that cannot be had)"},
        "text_rows": rows(ACTIVITY),
    }  # fmt: skip


if __name__ == "__main__":
    picture(rows(OPERATOR), f"{HERE}/desk_ibm3036_operator.webp")
    picture(rows(ACTIVITY), f"{HERE}/desk_ibm3036_activity.webp")
    if len(sys.argv) > 1:
        with open(sys.argv[1], "w", encoding="utf-8") as out:
            json.dump(layout(), out, indent=1)
