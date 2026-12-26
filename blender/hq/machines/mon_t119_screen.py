"""First picture of the p5 550Q's display: AIX 5L 5.3 with the Common Desktop Environment, 1280 x 1024. Drawn here from the look of the
system: a front panel with four workspaces, a terminal window and the Motif form of SMIT. Every icon and pattern is my own drawing, none
of it is a copied bitmap. Run by the art stage, which writes mon_t119_screen.webp beside this file."""

import pathlib

import art

W, H = 1280, 1024
BLACK, WHITE = (0, 0, 0), (255, 255, 255)
SLATE, SAND, ROSE = (113, 139, 165), (174, 178, 195), (180, 135, 141)
SANS, BOLD, MONO = "Helvetica", "Helvetica:bold", "Courier New:bold"


def shade(c, k):
    return tuple(max(0, min(255, round(v * k))) for v in c)


class Desk:
    def __init__(self):
        self.im = art.Image.new("RGB", (W, H), (60, 88, 112))
        self.d = art.ImageDraw.Draw(self.im)
        for y in range(0, H, 16):  # woven ground
            for x in range(0, W, 16):
                k = (x // 16 + y // 16) % 2
                c, e = ((66, 96, 121), (54, 80, 103)) if k else ((58, 85, 109), (70, 101, 127))
                self.d.rectangle((x, y, x + 15, y + 15), fill=c)
                for i in range(2, 15, 4):
                    self.d.line((x + i, y + 1, x + i, y + 14) if k else (x + 1, y + i, x + 14, y + i), fill=e)

    def text(self, x, y, s, px=14, font=SANS, ink=BLACK, anchor="ls"):
        self.d.text((x, y), s, font=art.font(font, px), fill=ink, anchor=anchor)

    def raised(self, x0, y0, x1, y1, c, t=2, sunk=False):
        self.d.rectangle((x0, y0, x1, y1), fill=c)
        a, b = shade(c, 1.35), shade(c, 0.52)
        if sunk:
            a, b = b, a
        for i in range(t):
            self.d.line((x0 + i, y1 - i, x0 + i, y0 + i, x1 - i, y0 + i), fill=a)
            self.d.line((x0 + i, y1 - i, x1 - i, y1 - i, x1 - i, y0 + i), fill=b)

    def window(self, x, y, w, h, title, c):
        """Motif frame; returns the corner of the inside."""
        self.raised(x, y, x + w, y + h, c)
        self.raised(x + 6, y + 6, x + w - 6, y + h - 6, c, 1, True)
        for a in (30, w - 30):
            self.d.line((x + a, y, x + a, y + 6), fill=shade(c, 0.5))
            self.d.line((x + a, y + h - 6, x + a, y + h), fill=shade(c, 0.5))
        for b in (30, h - 30):
            self.d.line((x, y + b, x + 6, y + b), fill=shade(c, 0.5))
            self.d.line((x + w - 6, y + b, x + w, y + b), fill=shade(c, 0.5))
        self.raised(x + 7, y + 7, x + 28, y + 28, c)
        self.raised(x + 13, y + 16, x + 22, y + 19, c, 1)
        self.raised(x + 29, y + 7, x + w - 51, y + 28, c)
        self.text(x + w // 2 - 10, y + 23, title, 15, BOLD, WHITE if sum(c) < 420 else BLACK, "ms")
        self.raised(x + w - 50, y + 7, x + w - 29, y + 28, c)
        self.raised(x + w - 41, y + 16, x + w - 38, y + 19, c, 1)
        self.raised(x + w - 28, y + 7, x + w - 7, y + 28, c)
        self.raised(x + w - 23, y + 12, x + w - 12, y + 23, c, 1)
        return x + 8, y + 30

    def bar(self, x, y, w, names, c, right=None):
        self.raised(x, y, x + w, y + 27, c)
        at = x + 12
        for n in names:
            self.text(at, y + 19, n, 15)
            ln = art.font(SANS, 15).getlength(n[0])
            self.d.line((at, y + 21, at + ln, y + 21), fill=BLACK)
            at += art.font(SANS, 15).getlength(n) + 20
        if right:
            self.text(x + w - 12, y + 19, right, 15, anchor="rs")

    def terminal(self):
        x, y = self.window(40, 46, 690, 520, "Terminal", SLATE)
        w = 673
        self.bar(x, y, w, ("Window", "Edit", "Options"), SAND, "Help")
        self.raised(x, y + 28, x + w, y + 481, SAND, 1, True)
        self.d.rectangle((x + 5, y + 33, x + w - 24, y + 476), fill=(250, 250, 244))
        self.raised(x + w - 20, y + 33, x + w - 4, y + 476, shade(SAND, 0.85), 2, True)
        self.raised(x + w - 18, y + 280, x + w - 6, y + 458, SAND)
        rows = (
            "# oslevel -r", "5300-03", "# prtconf | head -14", "System Model: IBM,9133-55A", "Processor Type: PowerPC_POWER5",
            "Number Of Processors: 4", "Processor Clock Speed: 1648 MHz", "CPU Type: 64-bit", "Kernel Type: 64-bit", "LPAR Info: 1 p5550q",
            "Memory Size: 8192 MB", "Good Memory Size: 8192 MB", "Platform Firmware level: SF240", "Console Login: enable", "Auto Restart: true",
            "Full Core: false", "# lsdev -Cc disk", "hdisk0 Available  16 Bit LVD SCSI Disk Drive", "hdisk1 Available  16 Bit LVD SCSI Disk Drive",
            "hdisk2 Available  16 Bit LVD SCSI Disk Drive", "hdisk3 Available  16 Bit LVD SCSI Disk Drive", "# smit &", "[1]     274562",
        )  # fmt: skip
        for i, r in enumerate(rows):
            self.text(x + 11, y + 51 + 18 * i, r, 15, MONO)
        self.d.rectangle((x + 11, y + 453, x + 19, y + 468), fill=BLACK)
        self.text(x + 11, y + 465, "#", 15, MONO, (250, 250, 244))

    def smit(self):
        x, y = self.window(556, 268, 660, 566, "System Management Interface Tool : root@p5550q", ROSE)
        w = 643
        self.bar(x, y, w, ("Exit", "Show"), SAND, "Help")
        self.raised(x, y + 28, x + w, y + 527, SAND, 1)
        self.text(x + 14, y + 52, "Return To:", 15, BOLD)
        self.raised(x + 12, y + 60, x + w - 12, y + 112, shade(SAND, 0.92), 2, True)
        self.text(x + 14, y + 138, "System Management", 15, BOLD)
        self.raised(x + 12, y + 148, x + w - 12, y + 480, shade(SAND, 0.92), 2, True)
        rows = (
            "Software Installation and Maintenance", "Software License Management", "Devices", "System Storage Management (Physical & Logical Storage)",
            "Security & Users", "Communications Applications and Services", "Print Spooling", "Advanced Accounting", "Problem Determination",
            "Performance & Resource Scheduling", "System Environments", "Processes & Subsystems", "Applications", "Installation Assistant",
        )  # fmt: skip
        for i, r in enumerate(rows):
            self.text(x + 24, y + 172 + 22.4 * i, r, 15)
        self.raised(x + w // 2 - 48, y + 490, x + w // 2 + 48, y + 518, SAND)
        self.text(x + w // 2, y + 509, "Cancel", 15, anchor="ms")

    def icon(self, kind, x, y):
        """Small pictures of the front panel, about 40 pixels across."""
        d = self.d
        ink, pale = (36, 44, 60), (226, 230, 236)
        if kind == "clock":
            d.ellipse((x - 20, y - 20, x + 20, y + 20), fill=pale, outline=ink, width=2)
            d.line((x, y, x, y - 14), fill=ink, width=2)
            d.line((x, y, x + 9, y + 5), fill=ink, width=3)
        elif kind == "date":
            d.rectangle((x - 18, y - 20, x + 18, y + 20), fill=pale, outline=ink)
            d.rectangle((x - 18, y - 20, x + 18, y - 8), fill=(150, 60, 62))
            self.text(x, y - 10, "OCT", 11, BOLD, WHITE, "ms")
            self.text(x, y + 15, "4", 24, BOLD, ink, "ms")
        elif kind == "files":
            d.polygon(
                [
                    (x - 20, y - 12),
                    (x - 6, y - 12),
                    (x - 2, y - 7),
                    (x + 20, y - 7),
                    (x + 20, y + 16),
                    (x - 20, y + 16),
                ],
                fill=(222, 190, 104),
                outline=ink,
            )
            d.line((x - 19, y - 1, x + 19, y - 1), fill=(248, 226, 160), width=2)
        elif kind == "edit":
            d.rectangle((x - 16, y - 19, x + 10, y + 19), fill=pale, outline=ink)
            for i in range(5):
                d.line((x - 11, y - 11 + 6 * i, x + 5, y - 11 + 6 * i), fill=(120, 130, 146))
            d.line((x + 2, y + 9, x + 19, y - 13), fill=(206, 148, 52), width=5)
        elif kind == "mail":
            d.rectangle((x - 21, y - 13, x + 21, y + 14), fill=pale, outline=ink)
            d.line((x - 21, y - 13, x, y + 4, x + 21, y - 13), fill=ink, width=2)
        elif kind == "print":
            d.rectangle((x - 12, y - 19, x + 12, y - 2), fill=WHITE, outline=ink)
            d.rectangle((x - 21, y - 5, x + 21, y + 14), fill=(150, 156, 170), outline=ink)
            d.rectangle((x - 13, y + 6, x + 13, y + 9), fill=ink)
        elif kind == "style":
            for i, c in enumerate(((190, 74, 70), (80, 140, 96), (74, 104, 176), (214, 176, 72))):
                d.rectangle(
                    (x - 18 + 19 * (i % 2), y - 18 + 19 * (i // 2), x - 2 + 19 * (i % 2), y - 2 + 19 * (i // 2)),
                    fill=c,
                    outline=ink,
                )
        elif kind == "apps":
            d.rectangle((x - 20, y - 14, x + 20, y + 17), fill=(120, 132, 158), outline=ink)
            for i in range(3):
                d.rectangle((x - 16 + 12 * i, y - 9, x - 8 + 12 * i, y + 1), fill=pale)
                d.rectangle((x - 16 + 12 * i, y + 4, x - 8 + 12 * i, y + 13), fill=(222, 190, 104))
        elif kind == "help":
            d.ellipse((x - 19, y - 19, x + 19, y + 19), fill=(74, 104, 176), outline=ink)
            self.text(x, y + 12, "?", 34, BOLD, WHITE, "ms")
        else:
            d.polygon(
                [(x - 14, y - 12), (x + 14, y - 12), (x + 10, y + 20), (x - 10, y + 20)],
                fill=(150, 156, 170),
                outline=ink,
            )
            d.rectangle((x - 17, y - 17, x + 17, y - 12), fill=(176, 182, 194), outline=ink)
            for i in (-6, 0, 6):
                d.line((x + i, y - 8, x + i * 0.8, y + 16), fill=ink)

    def panel(self):
        x0, y0, x1, y1 = 130, 926, 1150, 1018
        self.raised(x0, y0, x1, y1, SAND, 3)
        icons = ("clock", "date", "files", "edit", "mail", None, "print", "style", "apps", "help", "trash")
        x = x0 + 26
        for k in icons:
            if k is None:
                self.raised(x + 6, y0 + 10, x + 288, y1 - 10, SAND, 2, True)
                for i, n in enumerate(("One", "Two", "Three", "Four")):
                    a, b = x + 46 + 104 * (i % 2), y0 + 16 + 31 * (i // 2)
                    c = (SLATE, ROSE, (128, 152, 128), (170, 150, 110))[i]
                    self.raised(a, b, a + 98, b + 27, shade(c, 0.85) if i == 0 else c, 2, i == 0)
                    self.text(a + 49, b + 19, n, 15, BOLD, WHITE, "ms")
                self.raised(x + 14, y0 + 30, x + 38, y0 + 60, SAND)
                self.text(x + 272, y0 + 42, "EXIT", 11, BOLD, anchor="ms")
                x += 296
                continue
            self.icon(k, x + 34, y0 + 52)
            self.raised(x + 6, y0 + 7, x + 62, y0 + 21, SAND, 1)
            self.d.polygon([(x + 28, y0 + 17), (x + 40, y0 + 17), (x + 34, y0 + 11)], fill=shade(SAND, 0.5))
            x += 69


def draw():
    k = Desk()
    k.terminal()
    k.smit()
    k.panel()
    k.d.polygon(
        [(842, 602), (842, 622), (847, 617), (851, 626), (855, 624), (851, 616), (858, 616)], fill=BLACK, outline=WHITE
    )
    out = pathlib.Path(__file__).with_name("mon_t119_screen.webp")
    k.im.save(out, quality=90, method=6)
    return out
