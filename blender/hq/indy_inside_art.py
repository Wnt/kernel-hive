"""Printed boards, chip markings and warning labels inside the Indy: one colour atlas."""

import random

import art
from indy_board_art import (
    CHIP,
    GOLD,
    LEG,
    UNDER,
    Painter,
    cpu_board,
    cpu_under,
    gfx_board,
    gfx_under,
    main_board,
    main_under,
)
import indy_layout as lay

SIZE = (4096, 4736)


def simm():
    """Side of a 72-pin SIMM, 108 x 25.4 mm: eight memory chips with their legs, gold edge."""
    im = art.Image.new("RGB", (1080, 254), (34, 84, 58))
    me = art.Image.new("L", im.size, 0)
    d, m = art.ImageDraw.Draw(im), art.ImageDraw.Draw(me)
    for i in range(72):
        x = 40 + i * 13.9 + (12 if i > 35 else 0)
        for q, c in ((d, (212, 176, 96)), (m, 235)):
            q.rectangle((x, 226, x + 9, 253), fill=c)
    for i in range(8):
        x = 40 + i * 126
        d.rectangle((x + 6, 30, x + 112, 200), fill=(18, 40, 28))
        for k in range(10):
            for q, c in ((d, (190, 192, 188)), (m, 230)):
                q.rectangle((x + 8 + k * 11, 30, x + 13 + k * 11, 200), fill=c)
        d.rectangle((x, 50, x + 118, 180), fill=CHIP)
        m.rectangle((x, 50, x + 118, 180), fill=0)
        for k, s in enumerate(("TOSHIBA", "TC5117400")):
            d.text((x + 10, 84 + k * 28), s, font=art.font("Nimbus Sans:bold", 20), fill=(178, 178, 172))
    return im, me


def simm_socket():
    """Top of a memory socket, 6.6 x 109 mm: two combs of plastic with the contacts between."""
    im = art.Image.new("RGB", (109 * 9, 60), (212, 202, 176))
    me = art.Image.new("L", im.size, 0)
    d, m = art.ImageDraw.Draw(im), art.ImageDraw.Draw(me)
    for i in range(72):
        x = 18 + i * 12.5 + (30 if i > 35 else 0)
        for y0, y1, c, s in (
            (6, 20, (150, 138, 112), 0),
            (34, 54, (92, 78, 48), 0),
            (8, 19, (206, 200, 178), 120),
            (36, 52, (204, 160, 78), 235),
        ):
            d.rectangle((x, y0, x + 6.5, y1), fill=c)
            m.rectangle((x, y0, x + 6.5, y1), fill=s)
    d.rectangle((14, 22, im.width - 14, 32), fill=(36, 32, 26))
    return im, me


def riser():
    """Small upright board that carries the upper row of a stacked connector."""
    im = art.Image.new("RGB", (400, 260), (16, 86, 60))
    me = art.Image.new("L", im.size, 0)
    d, m = art.ImageDraw.Draw(im), art.ImageDraw.Draw(me)
    for y in (26, 52, 200, 226):
        for i in range(13):
            x = 24 + i * 29 + (14 if y in (52, 226) else 0)
            d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=(206, 208, 200))
            m.ellipse((x - 8, y - 8, x + 8, y + 8), fill=255)
    return im, me


def warning():
    """The power supply's yellow label, 68 x 172 mm, reading up the long side."""
    im = art.Image.new("RGB", (1376, 544), (24, 24, 24))
    d = art.ImageDraw.Draw(im)
    d.rounded_rectangle((16, 16, 1359, 527), 24, fill=(244, 200, 22))
    head, body = art.font("Nimbus Sans:bold", 27), art.font("Nimbus Sans", 18)
    left = (
        ("CAUTION!", "HAZARDOUS AREA", "DO NOT REMOVE THIS COVER\nTRAINED SERVICE PEOPLE ONLY.\nNO SERVICEABLE COMPONENTS INSIDE."),
        ("ATTENTION!", "ZONE DANGEREUSE", "NE PAS OUVRIR LES COUVERCLES SOUS AUCUN PRETEXTE.\nRESERVE AU PERSONNEL AUTORISE.\nIL N'Y A PAS DE COMPOSANTS QUI PUISSENT ETRE\nENTRETENUS PAR L'UTILISATEUR."),
        ("VORSICHT!", "GEFAHRENZONE", "ABDECKUNGEN UNTER KEINEN UMSTANDEN ABNEHMEN.\nZUTRITT NUR FUR AUSGEBILDETES PERSONAL.\nES SIND KEINE VOM BENUTZER WARTBAREN BAUTEILE VORHANDEN."),
    )  # fmt: skip
    right = (
        ("ATTENZIONE!", "PERICOLO", "NON APRIRE IL COPERCHIO IN NESSUN CASO.\nSOLO PERSONALE ADDESTRATO.\nNON CI SONO COMPONENTI CHE POSSONO ESSERE\nSOTTOPOSTI A SERVIZIO DALL'UTENTE."),
        ("PRECAUCION!", "AREA PELIGROSA", "LAS CUBIERTAS NO DEBEN ABRIRSE BAJO\nNINGUNA CIRCUNSTANCIA.\nSOLO PERSONAL DE MANTENIMIENTO CUALIFICADO."),
    )  # fmt: skip
    for x, col in ((44, left), (712, right)):
        y = 34
        for a, b, t in col:
            d.text((x, y), a, font=head, fill=(20, 20, 20))
            d.text((x + 610 - head.getlength(b), y), b, font=head, fill=(20, 20, 20))
            d.multiline_text((x, y + 32), t, font=body, fill=(20, 20, 20), spacing=3)
            y += 58 + 22 * (t.count("\n") + 1)
    d.multiline_text((250, 456), "NOTE: FOR SAFETY CONSIDERATIONS, POWER SUPPLY MUST\nBE INSTALLED IN COMPUTER BEFORE POWER IS CONNECTED.", font=body, fill=(20, 20, 20), spacing=3)  # fmt: skip
    return im.rotate(90, expand=True)


def bars(d, x, y, w, h, seed):
    r, q = random.Random(seed), x
    while q < x + w:
        t = r.choice((3, 3, 5, 8))
        d.rectangle((q, y, q + t, y + h), fill=(24, 24, 26))
        q += t + r.choice((3, 5, 7))


def rating():
    """The power supply's rating label, 42 x 99 mm. Its serial number is left blank."""
    im = art.Image.new("RGB", (990, 420), (234, 234, 230))
    d = art.ImageDraw.Draw(im)

    def t(x, y, s, px, bold=False):
        d.text((x, y), s, font=art.font("Nimbus Sans" + (":bold" if bold else ""), px), fill=(24, 24, 26))

    t(24, 18, "SONY", 58, True)
    t(230, 24, "MODEL NO.  APS-81", 26)
    t(24, 84, "(TOTAL 171W)   PART NO.  8-68-1179-31", 25)
    t(24, 118, "OUTPUT   +5VDC/25A   +3.3VDC/7A", 25)
    t(24, 150, "5VAUX/20mA   +12VDC/4.5A   -12VDC/0.75A", 25)
    t(24, 212, "SGI P/N:", 40)
    bars(d, 210, 190, 430, 84, 3)
    t(250, 280, "*060-0008-001*", 28)
    t(24, 340, "S/N:", 40)
    bars(d, 330, 322, 260, 70, 8)
    t(780, 40, "UL   CSA", 38, True)
    t(780, 110, "LEVEL 3", 20)
    d.rectangle((780, 150, 900, 205), outline=(24, 24, 26), width=4)
    t(795, 156, "TÜV", 44, True)
    t(760, 330, "MADE IN JAPAN", 24)
    return im.rotate(90, expand=True)


def disk():
    """Top of the Seagate disk: black lid with its white label, 146 x 101.6 mm."""
    im = art.Image.new("RGB", (1168, 813), (30, 30, 32))
    d = art.ImageDraw.Draw(im)
    f = art.font("Nimbus Sans:bold", 27)
    t = art.Image.new("RGB", (560, 40), (30, 30, 32))
    art.ImageDraw.Draw(t).text((6, 4), "WARRANTY VOID IF SEAL IS BROKEN", font=f, fill=(226, 226, 222))
    im.paste(t.rotate(90, expand=True), (12, 130))
    im.paste(t.rotate(90, expand=True), (1112, 130))
    lab = art.Image.new("RGB", (590, 330), (232, 232, 226))
    q = art.ImageDraw.Draw(lab)
    q.text((18, 12), "Seagate", font=art.font("Nimbus Sans:bold", 44), fill=(24, 24, 28))
    q.text((18, 66), "ST31230N", font=art.font("Nimbus Sans:bold", 54), fill=(24, 24, 28))
    for i, v in enumerate(("1.05 GB  SCSI-2   5V 0.60A  12V 0.90A", "HDA P/N", "S/N", "MADE IN SINGAPORE")):
        q.text((18, 132 + i * 46), v, font=art.font("Nimbus Sans", 23), fill=(40, 40, 44))
        if i in (1, 2):
            bars(q, 130, 130 + i * 46, 330, 32, 5 + i)
    q.rectangle((470, 16, 570, 60), outline=(24, 24, 28), width=4)
    q.text((482, 20), "TUV", font=art.font("Nimbus Sans:bold", 32), fill=(24, 24, 28))
    im.paste(lab.rotate(90, expand=True), (150, 112))
    for x, y in ((610, 150), (950, 420)):
        d.ellipse((x - 34, y - 34, x + 34, y + 34), fill=(214, 206, 202))
    for x, y in ((40, 40), (1128, 40), (40, 773), (1128, 773), (560, 34), (560, 779)):
        d.ellipse((x - 17, y - 17, x + 17, y + 17), fill=(96, 98, 100))
        d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=(20, 20, 22))
    return im


def disk_board():
    """The disk's own board, seen from below. Layout after a video still, chips simplified."""
    p = Painter(lay.Board((140, 98), (0, 0, 0)), "gfx", UNDER, None, 31)
    p.ground()
    r = p.rng
    for _ in range(900):
        x, y = r.uniform(4, 136), r.uniform(4, 94)
        if r.random() < 0.6:
            p.via(x, y, 0.3)
        else:
            p.rect(x, y, 1.6, 0.9, LEG, 0, 200)
            p.rect(x, y, 0.9, 0.9, r.choice(((44, 44, 46), (132, 98, 66), (96, 140, 160))))
    for q in ((40, 30, 20, 20, 3, "qfp", 0, ("SEAGATE",)), (76, 34, 14, 14, 3, "qfp", 0, ()), (40, 66, 16, 16, 3, "plcc", 0, ()), (72, 70, 18, 7.4, 2.4, "so:v", 0, ()),
              (104, 26, 14, 20, 3, "qfp", 0, ()), (104, 64, 18, 7.4, 2.4, "so:v", 0, ()), (122, 80, 9, 4, 1.7, "so:v", 0, ()), (20, 84, 9, 4, 1.7, "so:v", 0, ())):  # fmt: skip
        p.part(q)
    for x, y in ((58, 14), (90, 50), (58, 86), (120, 44)):
        p.tantalum(x, y, 5, 3.4)
    return p.done()


def ribbon():
    im = art.Image.new("RGB", (800, 64), (158, 160, 164))
    d = art.ImageDraw.Draw(im)
    for i in range(50):
        x = i * 16
        d.rectangle((x, 0, x + 3, 64), fill=(104, 106, 112))
        d.rectangle((x + 7, 0, x + 10, 64), fill=(186, 188, 192))
    d.rectangle((0, 0, 15, 64), fill=(170, 34, 40))
    return im


def galvanised(path, n=1024):
    """Tileable zinc bloom: soft grey crystals of a few millimetres, 180 mm a tile."""
    import numpy as np

    rng = np.random.default_rng(6)
    f = np.hypot(*np.meshgrid(np.fft.fftfreq(n) * n, np.fft.fftfreq(n) * n))
    out = np.full((n, n), 205.0)
    for lo, hi, gain in ((3, 9, 1.6), (40, 90, 2.4), (100, 240, 4)):
        h = np.fft.ifft2(np.fft.fft2(rng.standard_normal((n, n))) * ((f >= lo) & (f <= hi))).real
        out += gain * np.clip(h / h.std(), -2, 2)
    g = np.clip(out, 0, 255).astype("uint8")
    art.Image.fromarray(np.dstack([g, g, g])).save(path)


def artwork(a):
    galvanised(f"{a}/galv.png")
    at = art.Atlas(*SIZE, (40, 40, 40, 255), 8)
    shine = art.Image.new("L", SIZE, 0)
    out = {}

    def pair(pic):
        return pic if isinstance(pic, tuple) else (pic, None)

    pics = (("main", main_board()), ("cpu", cpu_board()), ("rating", rating()),
            ("gfx", gfx_board()), ("main_under", main_under()), ("warning", warning()),
            ("gfx_under", gfx_under()), ("cpu_under", cpu_under()), ("disk", disk()), ("disk_board", disk_board()),
            ("simm", simm()), ("simm_socket", simm_socket()), ("ribbon", ribbon()), ("riser", riser()))  # fmt: skip
    for name, pic in pics:
        pic, metal = pair(pic)
        out[name] = r = at.add(pic.convert("RGBA"))
        if metal:
            shine.paste(metal, (round(r[0] * SIZE[0]), round((1 - r[3]) * SIZE[1])))
    for name, c, m in (("chip", CHIP, 0), ("white", (216, 213, 198), 0), ("cream", (212, 202, 176), 0), ("gold", GOLD, 235), ("green", (24, 86, 60), 0),
                       ("silver", (192, 194, 193), 225), ("fin", (128, 130, 134), 130), ("rwire", (186, 34, 40), 0), ("kwire", (30, 30, 32), 0), ("ywire", (226, 184, 42), 0),
                       ("bwire", (40, 104, 178), 0), ("wwire", (222, 220, 212), 0), ("gwire", (28, 130, 76), 0), ("owire", (206, 104, 44), 0), ("pwire", (98, 70, 136), 0), ("nwire", (112, 70, 48), 0), ("sleeve", (28, 28, 30), 0)):  # fmt: skip
        out[name] = r = at.add(art.Image.new("RGBA", (24, 24), (*c, 255)))
        x, y = round(r[0] * SIZE[0]), round((1 - r[3]) * SIZE[1])
        shine.paste(m, (x, y, x + 24, y + 24))
        u, v = 6 / SIZE[0], 6 / SIZE[1]
        out[name] = (r[0] + u, r[1] + v, r[2] - u, r[3] - v)
    at.im.convert("RGB").save(f"{a}/indy_boards.png")
    half = shine.resize((SIZE[0] // 2, SIZE[1] // 2), art.Image.LANCZOS)
    rough = half.point(lambda v: round(140 - v * 0.27))
    art.Image.merge("RGB", (art.Image.new("L", half.size, 255), rough, half)).save(f"{a}/indy_shine.png")
    return out
