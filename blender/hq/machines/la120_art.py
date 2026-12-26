"""Printed matter of the LA120, all drawn: key legends, SET-UP table, indicator strip, badge, paper, plates.
Traced from the sources listed in la120.sources.md. Lengths in millimetres."""

import math

import art
import keyboard as kb
from machines import vt100_art as va
from machines import vt100_font as vf
from machines import vax780_art as vax

INK, WHITE, CAPBG = (30, 30, 32), (226, 226, 220), (22, 22, 24)
PLATE = (44, 45, 48)
RED = (192, 54, 50)
TOPCUT = (5.75, 7.05)  # how much narrower a cap top is than its pitch
HELV = "Helvetica Neue"

SWATCH = {
    "dark": (20, 20, 21), "void": (6, 6, 6), "rubber": (27, 27, 28), "knob": (24, 25, 28), "tractor": (128, 123, 112),
    "ledoff": (66, 26, 27), "digitoff": (82, 20, 24), "copper": (122, 84, 66), "ribbon": (26, 23, 24), "sheet": (150, 146, 132), "inner": (84, 82, 78),
    "bulk": (226, 224, 214), "slot": (4, 4, 4),
}  # fmt: skip

# --- keyboard: u = key columns with Q at 0, v = rows with Q's at 0 (see la120.sources.md) ---


def place(u, v):
    """Middle of a key on the black panel: x from the middle of the machine, s up the slope from the panel's front edge."""
    return -4 + (u - 5.5) * kb.U, 82.7 - 19.05 * v


PAD_U = 5.5 + 193.4 / kb.U  # column of the first keypad key


def keys():
    """(caps, low ledges beside CAPS LOCK and the two SHIFTs)."""
    out, low = [], []

    def add(u, v, w=1.0, items=(), h=1.0, notch=None, dish=0.8, to=None):
        x, s = place(u, v)
        w, h = w * kb.U, h * kb.U
        mx, my = (w - TOPCUT[0]) / 2, (h - TOPCUT[1]) / 2
        its = [("w", t, mx + dx, my + dy, c) for t, dx, dy, c in items]
        (out if to is None else to).append(kb.Key(x - w / 2, -s - h / 2, w, h, its, "a", round(v), dish, notch))

    def one(c):
        return [(c, 0, 2.6, 5.2)]

    def two(a, b):
        return [(a, 0, -0.8, 3.5), (b, 0, 4.7, 3.7)]

    def words(*w, cap=1.75):
        n = len(w)
        return [(t, 0, cap / 2 + (i - (n - 1) / 2) * 3.1, cap) for i, t in enumerate(w)]

    add(-1.25, -2, 1.5, words("SET-UP", cap=1.9))
    add(9.5, -2, 1, words("LINE", "_", "LOCAL"))
    add(10.5, -2, 1, words("HERE", "IS"))
    add(11.5, -2, 1, words("LOCAL", "FORM", "FEED"))
    add(12.5, -2, 1, words("LOCAL", "LINE", "FEED"))
    add(-1.5, -1, 1, words("ESC", cap=2.0))
    for i, (a, b) in enumerate(zip("!@#$%^&*()_+~", "1234567890-=`", strict=True)):
        it = [("#", -2.7, -0.8, 3.4), ("\u00a3", 2.7, -0.8, 3.4), ("3", 0, 4.7, 3.7)] if b == "3" else two(a, b)
        add(i - 0.5, -1, 1, it)
    add(12.5, -1, 1, words("BACK", "SPACE"))
    add(13.5, -1, 1, words("BREAK"))
    add(-1.25, 0, 1.5, words("TAB", cap=2.0))
    for i, c in enumerate("QWERTYUIOP"):
        add(i, 0, 1, one(c))
    add(10, 0, 1, two("{", "["))
    add(11, 0, 1, two("}", "]"))
    add(13, 0, 1, words("DELETE", cap=1.7))
    add(-2.25, 1, 1, words("CTRL", cap=2.0))
    add(-1.25, 1, 1, words("CAPS", "LOCK"))
    ctl = {"G": "BELL", "K": "VT", "L": "FF"}
    for i, c in enumerate("ASDFGHJKL"):
        add(i + 0.25, 1, 1, [(ctl[c], 0, -1.6, 1.9), (c, 0, 4.2, 3.6)] if c in ctl else one(c))
    add(9.25, 1, 1, two(":", ";"))
    add(10.25, 1, 1, two('"', "'"))
    add(11.625, 0.5, 1.75, [("RETURN", 0.8, kb.U / 2 + 1, 2.0)], 2, (0.75 * kb.U, kb.U, "tl"), 0.4)
    add(13, 1, 1, two("|", "\\"))
    add(-2.25, 2, 1, words("VIEW", cap=2.0))
    add(-0.75, 2, 1, words("SHIFT", cap=2.0))
    for i, c in enumerate("ZXCVBNM"):
        add(i + 0.75, 2, 1, one(c))
    for i, (a, b) in enumerate(("<,", ">.", "?/")):
        add(7.75 + i, 2, 1, two(a, b))
    add(11.25, 2, 1, words("SHIFT", cap=2.0))
    add(12.75, 2, 1, words("LINE", "FEED"))
    add(5.0, 3, 9, (), dish=-0.6)
    p = PAD_U
    for i in range(4):
        add(p + i, -2, 1, words(f"PF {i + 1}", cap=2.1))
    for v, line in enumerate(("789_", "456,", "123"), -1):
        for i, c in enumerate(line):
            add(p + i, v, 1, one(c))
    add(p + 0.5, 2, 2, one("0"))
    add(p + 2, 2, 1, one("."))
    add(p + 3, 1.5, 1, words("ENTER", cap=1.9), 2)
    add(-0.53, 1, 0.56, to=low, dish=0)  # stepped caps: a low ledge at the right of CAPS LOCK
    for u in (-0.75, 11.25):  # and at both sides of each SHIFT, reaching to the foot of the raised part
        add(u - 0.72, 2, 0.56, to=low, dish=0)
        add(u + 0.72, 2, 0.56, to=low, dish=0)
    return out, low


def face(w, h, items, ppm=9.6):
    """A cap top with thin single-stroke legends."""
    k = ppm * 4
    im = art.Image.new("RGB", (round(w * k), round(h * k)), CAPBG)
    d = art.ImageDraw.Draw(im)
    for _, s, cx, base, cap in items:
        vf.draw(d, s, cx, base, cap, k, (232, 232, 226), 0.105 if cap > 2.5 else 0.15)
    return im.resize((round(w * ppm), round(h * ppm)), art.Image.LANCZOS)


def key_atlas(path):
    at = art.Atlas(2048, 1024, bg=(*CAPBG, 255), pad=3)
    blank = at.add(art.Image.new("RGB", (16, 16), CAPBG))
    mid = ((blank[0] + blank[2]) / 2, (blank[1] + blank[3]) / 2) * 2
    ks = keys()[0]
    rects = [mid] * len(ks)
    for i in sorted((i for i, k in enumerate(ks) if k.items), key=lambda i: -ks[i].h):  # the two tall ones share a shelf
        k = ks[i]
        rects[i] = at.add(face(k.w - TOPCUT[0], k.h - TOPCUT[1], k.items))
    at.im.convert("RGB").save(path)
    return {"white": mid, "rects": rects}


# --- plates on the keyboard panel --------------------------------------------------

SETUP = """REC|Receive baud rate||
XMT|Transmit baud rate||
A|Auto-answerback|0=Off|1=On
B|Buffer control|0=Small|1=Large
C|Printer char. set|1=US|2=UK
D|Auto-disconnect|0=Off|1=On
E|Local echo|0=Off|1=On
F|Form length|Lines per form|
G|Bell volume|0=Low|1=High
H|Horizontal pitch|Char. per inch|
J|Auto-newline|0=Off|1=On
K|Key click|0=Off|1=On
L|Auto-linefeed|0=Off|1=On
M|Modem/protocol|See Manual|
N|Keyboard char. set|1=US|2=UK
O|Alt. char. set|0=Off|1=On
P|Parity/data bits|See Manual|
Q|HDX initial state|0=XMT|1=REC
R|Auto-repeat|0=Off|1=On
S|Secondary channel|0=No|1=Yes
U|Break enable|0=No|1=Yes
V|Vertical pitch|Lines per inch|
W|Printer NL char.|1=None|2=LF  3=CR
X|XON/XOFF|0=No|1=Yes
Y|Alt keypad mode|0=No|1=Yes
Z|Last char. view|0=Manual|1=Auto
I|Initialize to factory settings||
T|Self test:  Type a character to stop||""".split("\n")

PLATES = {"setup": (79.0, 100.6), "strip": (177.4, 22.0), "badge": (77.9, 11.0)}


def setup(ppm=12):
    w, h = PLATES["setup"]
    im = va.canvas(w, h, ppm)
    d = art.ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), 1.5 * ppm, fill=(*PLATE, 255))
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), 1.5 * ppm, outline=(66, 67, 70, 255), width=3)
    c, spec, cap = (214, 214, 208), "Helvetica Neue:bold", 1.62
    y = 4.6
    for line in SETUP:
        if line[0] == "I":
            d.line((5 * ppm, (y - 1.65) * ppm, (w - 5) * ppm, (y - 1.65) * ppm), fill=(*c, 255), width=3)
        k, a, b, e = line.split("|")
        va.put(im, va.word(k, cap, ppm, c, spec), 10.0, y, ppm, "r")
        for t, x in ((a, 13.0), (b, 42.2), (e, 57.2)):
            if t:
                va.put(im, va.word(t, cap, ppm, c, spec, 0.93), x, y, ppm)
        y += 3.22
    va.put(im, va.word("REV 120-", 1.4, ppm, c, spec), 6, 97.6, ppm)
    va.put(im, va.word("DIGITAL EQUIPMENT CORPORATION", 0.95, ppm, c, HELV), w - 5, 97.6, ppm, "r")
    return im


LED_X, LED_S, LED_PITCH = -65.4, 121.6, 15.3
STRIP_X, STRIP_S = -115.0, 111.0  # lower left corner of the indicator strip
DIGIT_X, DIGIT_S = -81.1, 121.8  # middle of the last digit of the number display


def strip(ppm=11):
    w, h = PLATES["strip"]
    im = va.canvas(w, h, ppm, (*PLATE, 255))
    d = art.ImageDraw.Draw(im)
    c = (196, 198, 198)

    def say(t, x, s, cap=1.62, a="c"):
        va.put(im, va.word(t, cap, ppm, c, "Helvetica Neue:medium"), x - STRIP_X, STRIP_S + h - s, ppm, a)

    d.rectangle(((-101.5 - STRIP_X) * ppm, (h - 14.4) * ppm, (-79.0 - STRIP_X) * ppm, (h - 7.2) * ppm), fill=(58, 6, 10, 255))
    for i in range(4):  # four dark digits behind their red window
        px, py = (DIGIT_X + 5.6 * (i - 3) - STRIP_X) * ppm, (STRIP_S + h - DIGIT_S) * ppm
        a, b, t = 1.05 * ppm, 1.9 * ppm, max(2, round(0.42 * ppm))
        for x0, y0, x1, y1 in ((-a, -b, a, -b), (a, -b, a, b), (-a, b, a, b), (-a, -b, -a, b), (-a, 0, a, 0)):
            d.line((px + x0, py + y0, px + x1, py + y1), fill=(82, 20, 24, 255), width=t)
    for i, t in enumerate((("ON", "LINE"), ("", "LOCAL"), ("ALT CHAR", "SET"), ("", ""), ("", "CTS"), ("", "DSR"), ("", "SET UP"), ("PAPER", "OUT"))):
        for s, row in zip((130.4, 127.6), t, strict=True):
            if row:
                say(row, LED_X + LED_PITCH * i, s)
    key = [place(i - 0.5, 0)[0] for i in range(10)]
    say("TAB", (key[0] + key[1]) / 2, 117.4)
    for s, x in ((-1, key[0]), (1, key[1])):  # bracket from SET to CLEAR
        mid = (key[0] + key[1]) / 2
        d.line([((mid + s * 3 - STRIP_X) * ppm, (STRIP_S + h - 117.4) * ppm), ((x - STRIP_X) * ppm, (STRIP_S + h - 117.4) * ppm),
                ((x - STRIP_X) * ppm, (STRIP_S + h - 116.6) * ppm)], fill=(*c, 255), width=3)  # fmt: skip
    for i, a, b in ((0, "", "SET"), (1, "", "CLEAR"), (2, "CLEAR", "ALL"), (3, "", "TOF"), (4, "TOP", "LEFT"), (5, "BOT", "RT"), (6, "MAR", "CLEAR"),
                    (7, "", "STATUS"), (8, "STORE", "RECALL"), (9, "", "BAUD")):  # fmt: skip
        if a:
            say(a, key[i], 117.4)
        say(b, key[i], 115.0)
    say("-MAR-", (key[4] + key[5]) / 2, 116.2)
    return im


# "DECWRITER III" in round geometric capitals: strokes, x along the line, y down from the top of the capitals (34 high, 273 long)
DECWRITER = (
    [(2, 2), (13, 2), *((13 + 15 * math.sin(a / 8 * math.pi), 17 - 15 * math.cos(a / 8 * math.pi)) for a in range(9)), (2, 32), (2, 2)],
    [(52, 2), (37, 2), (37, 32), (52, 32)], [(37, 17), (51, 17)],
    [(73 + 15.5 * math.cos(math.radians(a)), 17 + 15.5 * math.sin(math.radians(a))) for a in range(-42, -319, -12)],
    [(91, 2), (100, 32), (109.5, 4), (119, 32), (128, 2)],
    *([(x, 32), (x, 2), (x + 9, 2), *((x + 9 + 8 * math.sin(a / 6 * math.pi), 10 - 8 * math.cos(a / 6 * math.pi)) for a in range(7)), (x, 18)]
      for x in (135, 210)),
    [(144, 18), (153, 32)], [(219, 18), (228, 32)],
    [(160, 2), (160, 32)], [(165, 2), (185, 2)], [(175, 2), (175, 32)],
    [(204, 2), (190, 2), (190, 32), (204, 32)], [(190, 17), (203, 17)],
    [(247, 2), (247, 32)], [(259, 2), (259, 32)], [(271, 2), (271, 32)],
)  # fmt: skip


def decwriter(length, ppm, pen=4.6):
    k = length * ppm / 273 * 4
    im = art.Image.new("RGBA", (round(273 * k), round(34 * k)), (*RED, 0))
    d = art.ImageDraw.Draw(im)
    for line in DECWRITER:
        d.line([(x * k, y * k) for x, y in line], fill=(*RED, 255), width=round(pen * k), joint="curve")
    return im.resize((im.width // 4, im.height // 4), art.Image.LANCZOS)


def badge(ppm=18):
    w, h = PLATES["badge"]
    im = va.canvas(w, h, ppm)
    d = art.ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), 1.2 * ppm, fill=(26, 26, 28, 255), outline=(52, 53, 56, 255), width=3)
    logo = vax.digital(ppm).resize((round(29.6 * ppm), round(8.0 * ppm)), art.Image.LANCZOS)
    im.alpha_composite(logo, (round(4.0 * ppm), round(1.5 * ppm)))
    t = decwriter(37.4, ppm)
    va.put(im, t, 35.4, h / 2, ppm)
    return im


# --- paper -------------------------------------------------------------------------

PAPER_X, PAPER_W = -10.0, 377.8  # 14 7/8 in fanfold
PRINT = (18.0, 86.0)  # where the head strikes, (y, z) from the bottom of the housing
UP = [(-70, -606), (-62, -560), (-44, -430), (-18, -230), (-5, -90), (0, 0), (8, 45), PRINT]
OVER = [PRINT, (25.5, 118), (33, 148), (40, 166), (53, 176.5), (74, 176), (100, 169.5), (135, 166.2), (160, 166.0), (176, 158),
        (188, 136), (203, 114), (226, 104.5), (252, 100.5), (284, 101.5)]  # fmt: skip


def curve(pts, per=8):
    """Catmull-Rom through the points: [(y, z, length so far)]."""
    p = [tuple(2 * a - b for a, b in zip(pts[0], pts[1], strict=True)), *pts, tuple(2 * a - b for a, b in zip(pts[-1], pts[-2], strict=True))]
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1 : i + 3]
        for k in range(per + (i == len(p) - 3)):
            t = k / per
            out.append(tuple(0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t
                                    + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t**3) for j in (0, 1)))  # fmt: skip
    n, done = 0.0, [(*out[0], 0.0)]
    for q, r in zip(out, out[1:], strict=False):
        n += math.dist(q, r)
        done.append((*r, n))
    return done


INCH = 25.4
SHEET = INCH + curve(OVER)[-1][2]  # printed sheet: one blank inch under the print line, then all that has come out

LOG = """>>>
>>>SHOW DEVICE
 CS0   CONSOLE FLOPPY        ON LINE
 DBA0  SYSTEM DISK           ON LINE
 DBA1  USER DISK             ON LINE
 MTA0  TAPE                  OFF LINE
>>>BOOT DBA0

 BOOTING FROM DBA0:

 VAX/VMS  10-MAR-1981 08:02:11
 MEMORY   4096 PAGES FREE
 LOGINS ENABLED

OPA0:  SYSTEM STARTUP COMPLETE    08:04:37

Username: OPERATOR
Password:
        WELCOME TO VAX/VMS

$ SHOW TIME
  10-MAR-1981 08:05:20
$ SHOW DEVICES D
  DEVICE    STATUS      ERRORS   FREE BLOCKS
  DBA0      MOUNTED          0        121847
  DBA1      MOUNTED          0        240112
$ SHOW QUEUE SYS$PRINT
  NO JOBS IN QUEUE
$ SHOW SYSTEM
  PROCESS         STATE    PRI       CPU
  SWAPPER         HIB       16   0:00:01.12
  ERRFMT          HIB        8   0:00:00.45
  OPCOM           LEF        8   0:00:00.71
  JOB_CONTROL     HIB        9   0:00:00.38
  OPERATOR        CUR        4   0:00:01.96
$ DIRECTORY [OPERATOR]

  BACKUP.COM      3        9-MAR-1981 17:40
  DAILY.LOG      12       10-MAR-1981 00:15
  NOTES.TXT       5        6-MAR-1981 11:22

  TOTAL OF 3 FILES, 20 BLOCKS.
$ TYPE NOTES.TXT
  CHANGE THE RIBBON ON THE CONSOLE.
  WEEKLY BACKUP ON FRIDAY, TAPE 14.
  FIELD SERVICE VISIT ON THE 17TH.
$ @BACKUP
  MOUNT TAPE 14 ON MTA0:
  TAPE 14 MOUNTED               08:21:09
  SAVING DBA1:[USERS]
  SAVE COMPLETE, 0 ERRORS       08:52:44
$ DISMOUNT MTA0:
OPA0:  MTA0 IS NOW AVAILABLE     08:53:02
$ SHOW USERS
  INTERACTIVE USERS = 4
  OPERATOR   OPA0:
  LAB1       TTA2:
  LAB2       TTA3:
  PLANNING   TTB0:
$ SHOW ERROR
  DEVICE    ERRORS
  DBA0           0
  DBA1           0
  MTA0           0
$ SHOW TIME
  10-MAR-1981 09:14:55
$ REQUEST "NEXT TAPE IS 15"
OPA0:  REQUEST FROM OPERATOR     09:15:18
  NEXT TAPE IS 15
$ LOGOUT
  OPERATOR LOGGED OUT AT 10-MAR-1981 09:16
""".split("\n")


def paper(path):
    """The printed sheet, the newest line at the foot. Text OURS: a made-up morning at a VAX console."""
    k = 2040 / SHEET
    ss = 1
    w, h = round(PAPER_W * k), 2040
    im = art.Image.new("RGB", (w * ss, h * ss), (238, 238, 232))
    d = art.ImageDraw.Draw(im)
    n = 0
    while n * INCH / 2 < SHEET + INCH:  # half-inch bars, counted from the print line
        y1 = h - n * INCH / 2 * k
        if n % 2:
            d.rectangle((15.5 * k, y1 - INCH / 2 * k, w - 15.5 * k, y1), fill=(221, 233, 225))
        d.line((15.5 * k, y1, w - 15.5 * k, y1), fill=(168, 203, 184), width=2)
        for hole in (6.35, PAPER_W - 6.35):
            r = 2.0 * k
            y = y1 - INCH / 4 * k
            d.ellipse((hole * k - r, y - r, hole * k + r, y + r), fill=(58, 58, 56))
        n += 1
    small = art.font("Helvetica Neue", 1.7 * k)
    for x in (15.5, PAPER_W - 15.5):
        d.line((x * k, 0, x * k, h), fill=(168, 203, 184), width=2)
    for i in range(int(SHEET / (INCH / 6))):  # line numbers of the form, 66 to a page
        y = h - (INCH + i * INCH / 6 + 1.5) * k
        for x in (13.4, PAPER_W - 13.4):
            d.text((x * k, y), str(66 - (i + 20) % 66), font=small, fill=(150, 192, 170), anchor="mm")
    y = h - (INCH + 11 * INCH / 6) * k  # one fold of the fanfold web
    for x in range(0, w, 9):
        d.line((x, y, x + 4, y), fill=(196, 196, 188), width=2)
    f = art.font("Menlo", 3.05 * k * 1.12)
    lines = LOG[:-1]
    for i, line in enumerate(reversed(lines)):
        y = h - (INCH + 1.2 + i * INCH / 6) * k
        if y < 12:
            break
        for j, ch in enumerate(line):  # 10 characters to the inch
            if ch != " ":
                d.text(((21 + j * 2.54) * k, y), ch, font=f, fill=(92, 92, 100), anchor="ls")
    im.save(path)


# --- plates of the stand and the rear ------------------------------------------------


def plate(w, h, ppm=7, bg=(196, 196, 190), logo=0.0):
    im = va.canvas(w, h, ppm)
    d = art.ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), 1.0 * ppm, fill=(*bg, 255))
    if logo:
        im.alpha_composite(va.digital(round(logo * ppm), INK, bg), (round(2.5 * ppm), round(2.2 * ppm)))
    return im


def rounded(w, h, ppm=7):
    im = va.canvas(w, h, ppm)
    art.ImageDraw.Draw(im).rounded_rectangle((0, 0, im.width - 1, im.height - 1), h / 2 * ppm - 1, fill=(196, 196, 190, 255), outline=(60, 60, 60, 255), width=4)
    return im


def artwork(a):
    at = art.Atlas(2048, 2048)
    out = {}

    def add(name, pic):
        out[name] = (at.add(pic), pic.width / pic.height)

    add("strip", strip())
    add("setup", setup())
    # no photo shows what the rear, fuse and voltage plates say, so they carry DEC's logo or nothing
    add("name", plate(87, 38, logo=12, bg=(206, 206, 200)))
    add("fuse", plate(48, 40))
    add("badge", badge())
    add("listed", plate(55, 21))
    add("rate", plate(106, 21, logo=7.5))
    add("power", plate(108, 20))
    add("class", plate(54, 21))
    add("oval", rounded(53, 27))
    add("small", plate(47, 22))
    add("round", rounded(20, 20))
    add("amp", rounded(12, 12, 14))
    out["swatch"] = {}
    for n, c in SWATCH.items():
        r = at.add(art.Image.new("RGBA", (20, 20), (*c, 255)))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.save(f"{a}/la120_decals.png")
    ramp = art.Image.new("RGBA", (256, 4))
    ramp.putdata([(min(216, 104 + i), min(214, 102 + i), min(220, 106 + i), i) for _ in range(4) for i in range(256)])
    ramp.save(f"{a}/la120_clear.png")
    paper(f"{a}/la120_paper.png")
    out["keys"] = key_atlas(f"{a}/la120_keys.png")
    return out
