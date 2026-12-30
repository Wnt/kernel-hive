"""Labels inside the Compaq Deskpro 2000 desktop, set anew after photos. Serial numbers, CT numbers, dates and the stickers of
owners are left out. Sizes in millimetres. Sources: sources.md, "Inside".
"""

import art

from machines.dp2000 import marks
from machines.gateway import labels as gateway_labels

SANS, HEAVY = "Nimbus Sans", "Nimbus Sans:bold"
INK = (30, 30, 32)


class Draft(gateway_labels.Draft):
    """The drafting sheet, with text that starts at a point, and the maker's word mark."""

    def line(self, a, h, s, mm, ink=INK, spec=SANS, fit=None):
        """Words from (a, h) to the right, h on the base line; `fit` squeezes them to a width."""
        f = art.font(spec, mm * self.k * 1.37)
        w = max(1, round(self.d.textlength(s, font=f)))
        t = art.Image.new("RGBA", (w + 4, round(mm * self.k * 2)), (*ink, 0))
        art.ImageDraw.Draw(t).text((2, mm * self.k * 1.5), s, font=f, fill=(*ink, 255), anchor="ls")
        if fit and t.width > fit * self.k:
            t = t.resize((round(fit * self.k), t.height), art.Image.LANCZOS)
        x, y = self.xy(a, h)
        self.im.paste(t, (round(x), round(y - mm * self.k * 1.5)), t)

    def mark(self, a, h, w, ink, turn=0):
        """COMPAQ, w wide, its middle at (a, h)."""
        m = marks.word_mask(w * self.k)
        if turn:
            m = m.rotate(turn, expand=True)
        x, y = self.xy(a, h)
        self.im.paste(ink, (round(x - m.width / 2), round(y - m.height / 2)), m)

    def recognised(self, a, h, mm, ink=INK):
        """The recognised component mark: a mirrored R and a U."""
        f, x = art.font(HEAVY, mm * self.k * 1.37), 0
        for c in "RU":
            w = round(self.d.textlength(c, font=f))
            t = art.Image.new("L", (w, round(mm * self.k * 1.6)), 0)
            art.ImageDraw.Draw(t).text((0, mm * self.k * 1.4), c, font=f, fill=255, anchor="ls")
            if c == "R":
                t = t.transpose(art.Image.FLIP_LEFT_RIGHT)
            u, v = self.xy(a, h)
            self.im.paste(ink, (round(u + x), round(v - mm * self.k * 1.4)), t)
            x += w

    def path(self, pts, ink=INK, w=0.18):
        self.d.line([self.xy(*p) for p in pts], fill=ink, width=max(1, round(w * self.k)))

    def frame(self, a0, h0, a1, h1, ink=INK, w=0.2, r=0.0):
        (x0, y0), (x1, y1) = self.xy(a0, h1), self.xy(a1, h0)
        self.d.rounded_rectangle((x0, y0, x1, y1), r * self.k, outline=ink, width=max(1, round(w * self.k)))

    def warn(self, a, h, s, ink=INK, sign="!"):
        """Warning triangle of side s, its middle at (a, h)."""
        self.path(
            [
                (a - s / 2, h - s * 0.4),
                (a, h + s * 0.46),
                (a + s / 2, h - s * 0.4),
                (a - s / 2, h - s * 0.4),
                (a, h + s * 0.46),
            ],
            ink,
            s * 0.07,
        )
        if sign == "!":
            self.words(a, h - s * 0.05, "!", s * 0.42, ink, 0, HEAVY)
        elif sign == "bolt":
            q = [(0.06, 0.24), (-0.1, -0.02), (0.04, 0.0), (-0.04, -0.26), (0.12, 0.06), (-0.02, 0.04)]
            self.d.polygon([self.xy(a + x * s, h + y * s) for x, y in q], fill=ink)
        else:  # heat
            for i in (-1, 0, 1):
                x = a + i * s * 0.14
                self.path(
                    [(x, h - s * 0.24), (x + s * 0.05, h - s * 0.12), (x - s * 0.03, h), (x + s * 0.03, h + s * 0.12)],
                    ink,
                    s * 0.05,
                )


WARN = (
    ("WARNING!", "HAZARDOUS AREA", ("Do not remove this cover.", "No serviceable components inside.")),
    (
        "ATTENTION!",
        "ZONE DANGEREUSE",
        (
            "Ne retirez pas ce couvercle sous aucun prétexte.",
            "Ne contient pas de composants qui puissent être",
            "entretenus par l'utilisateur ou par la clientèle.",
        ),
    ),
    (
        "VORSICHT!",
        "GEFAHR ZONE",
        (
            "Diese Abdeckung auf keinen Fall abnehmen.",
            "Unter dieser Abdeckung befinden sich keine Teile,",
            "die einer Wartung bedürfen.",
        ),
    ),
    (
        "ATTENZIONE!",
        "ZONA PERICOLOSA",
        ("Non rimuovere questa copertura.", "Nessuna possibilità di riparazione dei componenti all'interno."),
    ),
    (
        "¡PRECAUCIÓN!",
        "ÁREA PELIGROSA",
        ("No debe quitarse la tapa bajo ninguna circunstancia.", "Debajo de esta tapa no hay piezas reparables."),
    ),
    (
        "ATENÇÃO!",
        "ÁREA PERIGOSA",
        ("Não remova esta tampa sob nenhuma hipótese.", "Internamente não existem peças reparáveis."),
    ),
)


def supply(k=11):
    """Orange-red label of the DPS-200PB-55 B, 101 x 96 mm."""
    p = Draft(0, 0, 101, 96, k, (233, 74, 48))
    p.mark(16.5, 90.4, 25, INK)
    for i, s in enumerate(
        ("Product of China", "Model: DPS-200PB-55  B", "Part Number:    278740-001", "Spares Number: 278756-001")
    ):
        p.line(1.4, 82.2 - 3.3 * i, s, 1.75, fit=30)
    for x in (4.6, 18.6):  # recognised component marks
        p.recognised(x, 57.4, 5.0)
    p.words(3.6, 57.0, "\u00ae", 1.6, INK)
    p.words(17.6, 57.0, "c", 1.8, INK)
    p.line(4.6, 53.6, "E 131881", 1.7)
    p.path([(4.4, 44.6), (9.4, 51.4), (14.4, 44.6), (4.4, 44.6)], w=0.5)
    p.path([(6.6, 44.6), (9.4, 48.4), (12.2, 44.6)], w=0.4)
    p.line(3.4, 41.4, "TÜV Rheinland", 1.6)
    p.line(3.4, 38.8, "R 9552289", 1.6)
    x, y = p.xy(24, 45.4)
    r = 4.0 * k
    p.d.ellipse((x - r, y - r, x + r, y + r), outline=INK, width=5)
    p.words(24, 45.4, "N", 4.4, INK, 0, HEAVY)
    p.frame(32.5, 34.6, 99.6, 94.8, w=0.3)
    p.warn(68, 88.4, 8.4, sign="bolt")
    y = 85.0
    for head, zone, rows in WARN:
        p.warn(36.0, y - 0.6, 4.6)
        p.line(39.6, y, head, 1.9)
        p.line(98.2 - p.d.textlength(zone, font=art.font(SANS, 1.65 * k * 1.37)) / k, y, zone, 1.65)
        for j, s in enumerate(rows):
            p.line(39.6, y - 2.3 - 1.95 * j, s, 1.3, fit=46)
        y -= 3.7 + 1.95 * len(rows)
    for y, s in ((30.4, "INPUT  :  100-120/200-240  V~  ,  5.5A/3A  ,  50Hz-60Hz"),):
        p.line(9.6, y, s, 2.0, fit=74)
    p.line(9.6, 24.6, "OUTPUT  :", 2.0)
    for i, (v, c, v2, c2) in enumerate(
        (("+5V", "22A,", "-5V", "0.15A,"), ("+12V", "7A,", "-12V", "0.5A,"), ("+3.5V", "10A,", "", ""))
    ):
        h = 24.6 - 5.2 * i
        for x, volt, amp in ((33, v, c), (62, v2, c2)):
            if not volt:
                continue
            p.line(x, h, volt, 2.0)
            p.rect(x + 11.4, h + 1.4, 4.6, 0.25, INK)
            for j in (-1.7, 0, 1.7):
                p.rect(x + 11.4 + j, h + 0.5, 1.1, 0.25, INK)
            p.line(x + 15.4, h, "/", 2.0)
            p.line(x + 19.4, h, amp, 2.0)
    p.line(9.6, 8.8, "+5V  &  +3.5V  TOTAL OUTPUT POWER  110W  MAX.", 1.9, fit=74)
    p.line(9.6, 4.4, "TOTAL  OUTPUT  POWER  200W  MAX.", 1.9, fit=54)
    p.line(97, 4.4, "CM", 1.3)
    return p.im


def supply_white(k=8):
    """White sticker beside it; its number, date and bar code are left blank."""
    p = Draft(0, 0, 48, 25, k, (226, 228, 228))
    for i, s in enumerate(("REV:", "S/N:", "DATE CODE:")):
        p.line(3, 19.6 - 3.0 * i, s, 1.9)
    p.line(3, 3.4, "CT:", 1.9)
    p.line(45, 22.6, "CM", 0.9)
    return p.im


CAUTIONS = (
    (
        ("CAUTION", ("FOR AUTHORIZED COMPAQ SERVICE", "PERSONNEL REPLACEMENT ONLY. Danger of", "explosion if battery is incorrectly", "replaced. Replace only with the battery", "designated by Compaq. Discard used batteries", "according to the manufacturer's instructions.")),
        ("ADVARSEL", ("MÅ KUN UDSKIFTES AF AUTORISERET COMPAQ", "SERVICEPERSONALE. Forkert udskiftning af", "batteriet medfører eksplosionsfare. Brug kun", "batterier, der er godkendt af Compaq.")),
        ("VAROITUS", ("VAIN VALTUUTETUN COMPAQ-HUOLLON", "VAIHDETTAVAKSI. Väärin vaihdettu paristo", "voi räjähtää. Vaihda paristo ainoastaan", "Compaqin suosittelemaan tyyppiin.")),
    ),
    (
        ("WARNUNG", ("VOM KUNDEN DÜRFEN NUR VON COMPAQ", "SERVICEPERSONAL AUSGEWECHSELT WERDEN.", "Bei unsachgemäßem Austausch der Batterie", "besteht Explosionsgefahr. Nur durch gleiche", "Batterien ersetzen.")),
        ("ATTENTION", ("À L'ATTENTION EXCLUSIVE DES SOCIÉTÉS DE", "MAINTENANCE AGRÉÉES COMPAQ. Il y a danger", "d'explosion s'il y a remplacement incorrect", "de la batterie. Remplacer uniquement par une", "batterie recommandée par Compaq.")),
        ("VARNING", ("BATTERIET FÅR ENDAST BYTAS AV", "AUKTORISERAD SERVICEPERSONAL.", "Explosionsfara vid felaktigt batteribyte.", "Använd samma batterityp.")),
    ),
    (
        ("AVVERTENZA", ("SOSTITUZIONE AUTORIZZATA SOLO A", "PERSONALE DI ASSISTENZA AUTORIZZATO", "COMPAQ. In caso di sostituzione errata della", "batteria sussiste il pericolo di esplosione.")),
        ("PRECAUCIÓN", ("SÓLO PARA PERSONAL AUTORIZADO DEL", "SERVICIO TÉCNICO DE COMPAQ. Existe riesgo", "de explosión si la batería se sustituye de", "forma incorrecta.")),
        ("CUIDADO", ("SOMENTE PARA PESSOAL AUTORIZADO DO", "SERVIÇO TÉCNICO DA COMPAQ. Há perigo de", "explosão se a bateria for substituída", "incorretamente.")),
    ),
)  # fmt: skip


def battery_caution(k=12):
    """Yellow battery label on the drive bay, 104 x 34 mm. The lines are too small to read in the photos: ESTIMATE in detail."""
    p = Draft(0, 0, 104, 34, k, (20, 20, 20))
    p.d.rounded_rectangle((0.8 * k, 0.8 * k, 103.2 * k, 33.2 * k), 1.4 * k, fill=(244, 212, 18))
    ink = (60, 54, 10)
    for c, col in enumerate(CAUTIONS):
        y = 31.0
        for head, rows in col:
            p.words(18.5 + 33.6 * c, y + 0.4, head, 0.95, ink, 0, HEAVY)
            for j, s in enumerate(rows):
                p.line(2.4 + 33.6 * c, y - 1.6 - 1.28 * j, s, 0.86, ink, SANS, 31.6)
            y -= 3.4 + 1.28 * len(rows)
    return p.im


def cover_label(k=9):
    """Service label 278709-001 inside the cover, 113 x 126 mm."""
    p = Draft(0, 0, 113, 126, k, (228, 230, 232))
    p.mark(94, 118.6, 29, INK)
    o = (7.0, 71.8)  # little plan of the system board

    def at(a, b):
        return o[0] + a * 0.207, o[1] + (222 - b) * 0.207

    def box(a, b, w, t):
        x, y = at(a, b)
        p.rect(x, y, w * 0.207, t * 0.207, None, INK, 2)

    p.rect(*at(160, 111), 66.2, 46, None, INK, 3)
    for q in ((-2, 26, 16, 31), (-1, 68, 14, 50), (4, 102, 16, 14), (4, 120, 16, 14), (6, 138, 20, 14), (2, 200, 16, 30), (60, 13, 47, 12), (121, 9, 44, 9), (121, 24, 44, 9), (101, 38, 30, 8), (175, 15, 10, 14),
              (245, 12, 100, 8), (245, 12, 90, 3), (70, 66, 28, 28), (113, 62, 10, 14), (227, 59, 53, 60), (287, 52, 20, 20), (287, 84, 20, 20), (287, 30, 14, 5), (94, 94, 124, 10), (94, 94, 114, 4), (136, 131, 28, 28),
              (118, 186, 28, 28), (267, 127, 27, 27), (267, 127, 21, 21), (302, 145, 14, 5), (64, 149, 30, 7), (74, 168, 12, 18), (64, 189, 30, 7), (117, 211, 34, 6), (286, 217, 30, 3)):  # fmt: skip
        box(*q)
    for b in (178, 189, 200):
        box(236, b, 140, 8)
        for a, w in ((198, 54), (252, 40), (290, 28)):
            box(a, b, w, 2.6)
    for a, b in ((39, 37), (175, 37), (311, 37), (39, 213), (175, 213), (311, 213)):
        x, y = p.xy(*at(a, b))
        p.d.ellipse((x - 6, y - 6, x + 6, y + 6), outline=INK, width=2)
    for x, y, *rows in ((13, 122.6, "INTERNAL CLOCK/", "CMOS BATTERY"), (43, 122.8, "OPTIONAL 256K", "CACHE MODULE"), (64, 121.6, "PROCESSOR", "SOCKET"), (84, 108, "SWITCH", "SW1"), (24, 69.6, "1MB VIDEO MEMORY", "EXPANSION BOARD")):  # fmt: skip
        for i, s in enumerate(rows):
            p.words(x, y - 2.4 * i, s, 1.35, INK)
    p.words(50, 69.6, "VESA CONNECTOR", 1.35, INK)
    p.words(72, 69.6, "DIMM SLOTS", 1.35, INK)
    p.words(81, 71.4, "E9,  E6,  E8", 1.35, INK)
    for a, b in (((23, 122), at(175, 15)), ((52, 121), at(245, 12)), ((72, 121), at(240, 50)), ((79, 108), at(302, 145)), ((13, 70.6), at(60, 172)), ((40, 69.8), at(117, 211)), ((64, 69.8), at(240, 189)), ((64, 69.8), at(260, 200)), ((74, 71.6), at(286, 217))):  # fmt: skip
        p.path([a, b], w=0.14)
    y = 101.6
    for tag, head, *rows in (("E9", "External Clock/CMOS Battery", "Replace Clock/CMOS battery", "with Compaq Spares", "P/N 160274-001 only.", "(4.5V alkaline computer battery)"), ("E6", "Allow Power-On Password", "Pins  5-6 Enable Password", "Pins  6-7 Disable/Clear Password"),
                             ("E8", "CMOS Erase", "Replace Jumper E8 for 60 seconds", "and reinstall to clear CMOS.")):  # fmt: skip
        p.line(76.4, y, tag, 1.35)
        p.line(80, y, head, 1.35)
        p.path([(80, y - 0.4), (80 + len(head) * 0.98, y - 0.4)], w=0.12)
        for i, s in enumerate(rows):
            p.line(80.4, y - 2.3 * (i + 1), s, 1.35, fit=31)
        y -= 2.3 * (len(rows) + 1.6)
    cols, x0 = (11.6, 11.8, 11.6, 11.8, 18.4), 28.0
    p.frame(x0, 19.6, x0 + sum(cols), 64.0, w=0.32, r=1.6)
    p.words(x0 + 32, 62.0, "Switch Settings for SW1", 1.8, INK, 0, HEAVY)
    for i in range(18):
        p.path([(x0, 60.0 - 2.38 * i), (x0 + sum(cols), 60.0 - 2.38 * i)], w=0.14)
    x = x0
    speeds = ("Tri-State", "Tri-State", "Tri-State", "Tri-State", "50/125  (2.5)", "50/100  (2.0)", "50/150  (3.0)", "50/175  (1.5)", "66/167  (2.5)", "66/133  (2.0)", "66/200  (3.0)", "66/233  (1.5)", "60/150  (2.5)", "60/120  (2.0)", "60/180  (3.0)", "60/210  (1.5)")  # fmt: skip
    for c, (w, head) in enumerate(
        zip(cols, ("S1 (FS0)", "S2 (FS1)", "S3 (FS0)", "S4 (FS1)", "Bus/Core Frequency"), strict=True)
    ):
        if c:
            p.path([(x, 60.0), (x, 19.6)], w=0.14)
        p.words(x + w / 2, 58.8, head, 1.2, INK)
        for i in range(16):
            word = speeds[i] if c == 4 else "OFF" if (i >> (3 - c)) & 1 else "ON"
            p.words(x + w / 2, 56.4 - 2.38 * i, word, 1.2, INK)
        x += w
    p.line(12, 55.0, "* ON = CLOSED", 1.3)
    p.line(13.6, 52.8, "OFF = OPEN", 1.3)
    p.frame(23, 6.4, 90, 17.6, w=0.3)
    p.path([(55.4, 6.4), (55.4, 17.6)], w=0.3)
    p.words(39, 15.6, "CAUTION", 1.7, INK)
    for i, s in enumerate(("Do not operate the computer", "with the system unit", "cover removed.")):
        p.words(39, 12.8 - 2.2 * i, s, 1.4, INK)
    p.line(57, 15.0, "WARNING:", 1.7)
    for i, s in enumerate(("Drive and Component", "Surfaces may be hot. Allow", "to cool before touching.")):
        p.line(57, 12.2 - 2.2 * i, s, 1.4)
    p.warn(85.4, 14.0, 6.0, sign="heat")
    p.words(57, 3.4, "278709-001", 1.5, INK)
    p.line(103, 2.0, "DPI", 1.5)
    return p.im


def drive_labels(k=9):
    """Two stickers on the diskette drive and the print of the hard disk; numbers of the single drives left out."""
    p = Draft(0, 0, 27, 12.5, k, (226, 228, 228))
    for i, s in enumerate(("Replace with Compaq Spare", "3-MODE FLOPPY", "(160788-201)")):
        p.words(13.5, 10.4 - 2.0 * i, s, 1.1, INK)
    p.line(1.4, 1.2, "179464-001", 0.9)
    q = Draft(0, 0, 33, 8, k, (222, 220, 212))
    q.line(1.0, 5.4, "P/N", 0.9)
    q.words(12, 6.4, "FD-235HG", 1.3, INK)
    q.words(10, 3.6, "19307773-25", 1.3, INK)
    q.words(28.4, 5.2, "UL", 1.6, INK, 0, HEAVY)
    q.words(28.4, 2.4, "TÜV", 1.2, INK)
    w = Draft(0, 0, 80, 46, 7, (40, 42, 46))
    white = (214, 216, 216)
    w.line(4, 36, "Caviar", 5.0, white, HEAVY)
    w.line(28, 36, "23200", 5.0, white)
    for i, s in enumerate(
        (
            "MDL: WDAC23200",
            "DRIVE PARAMETERS: 6296 CYL  16 HD  63 SPT",
            "3249.0 MB",
            "5 VDC   12 VDC",
            "WESTERN DIGITAL",
        )
    ):
        w.line(4, 29 - 4.0 * i, s, 1.9, white)
    return {"spare": p.im, "fdlabel": q.im, "hdlabel": w.im}
