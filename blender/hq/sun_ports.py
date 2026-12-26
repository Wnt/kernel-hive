"""SPARCstation 5: rear panel, side louvres, drive bay, badge and plugs.

Sources, one line a detail (photos are private references, `scene-v2-reference/ebay-2026-12-22/`):
  rear layout, all port places    sparcstation-5/366808285223/07, square on, 3.6 px a mm
  port kinds and order            Service Manual 801-6396-11, figure 1-3; same photo
  switch, mains outlet and inlet  327380153199/07 and 366808285223/08
  rating label (wording)          336896379328/08; no serial number is copied
  SBus slot 1: empty, filler plate 407374524036/11 and /15; slot 2: wide SCSI; slot 3: 13W3   366808285223/07
  icons under the ports           327380153199/08
  louvres, right (2 rows)         366808285223/04 and 366757123511/02
  louvres, left (4 rows)          327380153199/05
  CD and floppy bezels            366808285223/04
  badge lettering                 366808285223/03
  Sun mark on its pale tile       336896379328/02, same print as 366808285223/01
  keyboard cable plug             137945087037/02; mouse plug 137945087037/03 and /06
  13W3 plug                       sun-monitor/327400885610/01 and /03 (later Sun monitor)
ESTIMATED: depth of every recess, the mains cord's plugs, the perforated screen's hole pitch.
"""

import art
import geo
import ports as pt
import sun_mark
from parts import mark

W, D = 417.0, 409.0
INK = (44, 42, 92)
LEG = (62, 62, 70)
SWATCH = {
    "dark": "#1b1b1d", "socket": "#343437", "strip": "#b9b8b4", "led": "#2f4a35", "black": "#121214",
    "gold": "#a8853c", "white": "#d9d9d6", "cable": "#a9a498", "putty": "#b5ad9e", "wheel": "#a7a294",
    "shadow": "#8f897c", "button": "#828189",
    "lamplens": "#50563f", "keylens": "#26282a", "trayin": "#2b2b2d",
}  # fmt: skip


# --- art stage -------------------------------------------------------------


def sheet(a, model):
    """The opaque print sheet: contact faces, labels, badge and plain swatches."""
    at = art.Atlas(2048, 2048, (0, 0, 0, 255), 6)
    out = {"swatch": {}}

    def put(name, pic):
        out[name] = (at.add(pic.convert("RGBA")), pic.width / pic.height)

    put("perf", perforated(118, 56))
    put("label", rating_label(model))
    put("badge", badge(model))
    put("db25", pt.face_art(39.3, 8.7, pt.rows(25)))
    pins = [(-8.4 + 2.77 * i, 1.5, 0.62) for i in range(5)] + [(-7.0 + 2.77 * i, -1.3, 0.62) for i in range(5)]
    put("13w3", pt.face_art(39.3, 8.7, pins, coax=[(x, 0, 2.7) for x in (-13.9, 8.7, 15.8)]))
    put("hd50", pt.comb_art(34, 6.6, 25))
    put("hd26", pt.comb_art(19, 4.8, 13, gap=2.0))
    put("hd100", pt.comb_art(66.5, 7, 50))
    put("minidin", pt.minidin_art(9.6))
    for n, c in SWATCH.items():
        r = at.add(art.Image.new("RGBA", (20, 20), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.convert("RGB").save(f"{a}/sun_print.png")
    return out


def perforated(w, h, k=8, pitch=6.6, r=2.35):
    """Zinc screen behind the louvres."""
    s = 3
    im = art.Image.new("RGB", (w * k * s, h * k * s), (132, 133, 130))
    d = art.ImageDraw.Draw(im)
    step = pitch * 0.866
    for j in range(int(h / step) + 2):
        for i in range(int(w / pitch) + 2):
            x, y = (i + 0.5 * (j % 2)) * pitch * k * s, j * step * k * s
            q = r * k * s
            d.ellipse((x - q, y - q, x + q, y + q), fill=(14, 14, 15))
    return im.resize((w * k, h * k), art.Image.LANCZOS)


def rating_label(model, k=20, w=26.6, h=51.0):
    """Drawn lying down, as it reads, then stood on its end; the ratings read upright."""
    ink = (38, 38, 42)
    im = art.Image.new("RGB", (round(w * k), round(h * k)), (176, 177, 182))
    d = art.ImageDraw.Draw(im)
    f = art.font("Helvetica:medium", 2.15 * k)
    for i, s in enumerate(("ELEC. RATINGS:", "AC 100-240V, 50-60Hz,", "4.6A")):
        d.text((1.0 * k, (1.0 + 2.5 * i) * k), s, font=f, fill=ink)
    d.text((15.2 * k, 7.6 * k), "B1", font=art.font("Helvetica:medium", 1.5 * k), fill=ink)
    x, y, t = 18.6 * k, 6.8 * k, round(0.45 * k)
    for q in (0, 5.0):
        d.line((x + q * k, y, x + q * k, y + 2.9 * k), fill=ink, width=t)
    d.rounded_rectangle((x + 0.9 * k, y, x + 4.1 * k, y + 2.9 * k), 0.8 * k, outline=ink, width=t)
    side = art.Image.new("RGB", (round(37 * k), round(16 * k)), (176, 177, 182))
    e = art.ImageDraw.Draw(side)
    big = art.font("Helvetica:bold", 3.0 * k)
    e.text((0, 0), "PN: 600-3755-01", font=big, fill=ink)
    e.text((0, 12.4 * k), f"SvCd: S{model}-110", font=big, fill=ink)
    seed = 11
    for y0, ln in ((3.6, 32.0),):
        x = 0.0
        while x < ln:
            seed = (seed * 73 + 41) % 1009
            bar = 0.25 if seed % 3 else 0.6
            e.rectangle((x * k, y0 * k, (x + bar) * k, (y0 + 3.4) * k), fill=ink)
            x += bar + (0.3 if seed % 5 > 1 else 0.65)
    im.paste(side.rotate(90, expand=True), (round(5.0 * k), round(12.5 * k)))
    return im


def fitted(im, text, spec, box, ink, weight, q):
    """Draw `text` so that its ink fills box = (x0, x1, y0, y1) in millimetres, `weight` mm bolder."""
    k = 600
    pic = art.Image.new("L", (k * 6, k * 2))
    d = art.ImageDraw.Draw(pic)
    f = art.font(spec, k)
    rough = d.textbbox((k // 2, k // 4), text, font=f)
    px = (rough[3] - rough[1]) / (box[3] - box[2])  # glyph pixels in a millimetre
    d.text((k // 2, k // 4), text, font=f, fill=255, stroke_width=round(weight * px / 2))
    pic = pic.crop(pic.getbbox()).resize(
        (round((box[1] - box[0]) * q), round((box[3] - box[2]) * q)), art.Image.LANCZOS
    )
    im.paste(ink, (round(box[0] * q), round(box[2] * q)), pic)


def badge(model, k=24, w=56.4, h=11.6):
    """The words SPARCstation 5, each letter where photo 366808285223/03 has it; the A stands on a bolt."""
    s = 2
    q = k * s
    im = art.Image.new("RGB", (round(w * q), round(h * q)), (205, 206, 216))
    ink = (43, 34, 112)
    for c, x0, x1 in (("S", 6.0, 8.95), ("P", 9.65, 12.65), ("R", 17.55, 20.6), ("C", 21.15, 24.95)):
        fitted(im, c, "Futura:medium", (x0, x1, 3.32 - 0.06 * (c in "SC"), 7.85 + 0.06 * (c in "SC")), ink, 0.36, q)
    a = [
        (428, 118),
        (458, 118),
        (515, 250),
        (470, 248),
        (463, 313),
        (418, 228),
        (472, 230),
        (443, 165),
        (408, 248),
        (370, 248),
    ]
    art.ImageDraw.Draw(im).polygon([((x - 6) / 30.4 * q, (y - 17) / 30.4 * q) for x, y in a], fill=ink)
    fitted(im, "station", "Futura:medium", (25.5, 42.8, 3.55, 7.92), ink, 0.12, q)
    fitted(im, model, "Futura:medium", (46.9, 50.8, 3.3, 8.0), ink, 0.1, q)
    return im.resize((round(w * k), round(h * k)), art.Image.LANCZOS)


def sun_tile(px=400):
    """The mark as printed on the case: ink on a pale tile with a hairline edge."""
    s = 2
    n = px * s
    im = art.Image.new("RGBA", (n, n), (*INK, 0))
    d = art.ImageDraw.Draw(im)
    c = n / 2
    d.polygon([(c, 1), (n - 2, c), (c, n - 2), (1, c)], fill=(*INK, 255))
    e = n * 0.012
    d.polygon([(c, e), (n - e, c), (c, n - e), (e, c)], fill=(206, 203, 214, 255))
    logo = sun_mark.brand(round(n * 0.86), INK, part="diamond")
    im.alpha_composite(logo, ((n - logo.width) // 2, (n - logo.height) // 2))
    return im.resize((px, px), art.Image.LANCZOS)


def sun_word(k=26):
    """The word beside the tile: 18 mm wide, 9.1 tall (photo 366808285223/02), from the mark's outlines."""
    im = sun_mark.brand(20 * k, INK, sub=False, bold=0.25)
    im = im.crop((round(im.width * 0.42), 0, im.width, im.height))
    return im.crop(im.getbbox()).resize((18 * k, round(9.1 * k)), art.Image.LANCZOS)


def icons(put):
    """Marks printed on the case: port legends and the relief marks of the CD-ROM bezel."""
    k = 28

    def pic(w, h, fn, ink=LEG):
        s = 3
        im = art.Image.new("RGBA", (round(w * k * s), round(h * k * s)), (*ink, 0))
        d = art.ImageDraw.Draw(im)
        q = k * s
        fn(d, q, (*ink, 255), round(0.26 * q))
        return im.resize((round(w * k), round(h * k)), art.Image.LANCZOS)

    def net(d, q, c, t, x=0.0):
        for s in (0, 1):
            a, b = (x + 0.3, x + 1.2) if s == 0 else (x + 5.7, x + 4.8)
            d.line([(b * q, 0.5 * q), (a * q, 1.4 * q), (b * q, 2.3 * q)], fill=c, width=t)
        for i in range(3):
            u = (x + 2.1 + 0.9 * i) * q
            d.ellipse((u - 0.24 * q, 1.16 * q, u + 0.24 * q, 1.64 * q), fill=c)

    def scsi(d, q, c, t):
        d.line([(3.2 * q, 0.9 * q), (2.2 * q, 0.2 * q), (0.4 * q, 1.7 * q), (2.2 * q, 3.2 * q), (3.6 * q, 1.7 * q), (2.0 * q, 1.7 * q)],
               fill=c, width=t, joint="curve")  # fmt: skip

    def par(d, q, c, t):
        for i in (0, 1.0):
            d.line(((0.6 + i) * q, 2.4 * q, (1.3 + i) * q, 0.4 * q), fill=c, width=t)
        d.line((4.0 * q, 2.5 * q, 5.2 * q, 0.3 * q), fill=c, width=t)
        net(d, q, c, t, 7.0)

    def kbd(d, q, c, t):
        d.rectangle((0.2 * q, 0.3 * q, 6.0 * q, 2.7 * q), outline=c, width=t)
        for u in (1.6, 4.6):
            d.line((u * q, 0.3 * q, u * q, 2.7 * q), fill=c, width=t)

    def phones(d, q, c, t):
        d.arc((0.5 * q, 0.2 * q, 3.5 * q, 3.4 * q), 130, 410, fill=c, width=t)
        for a, b in ((0.3, 1.2), (2.8, 3.7)):
            d.line((a * q, 3.3 * q, b * q, 3.3 * q), fill=c, width=t)

    def line(d, q, c, t, up):
        d.arc((0.5 * q, 0.9 * q, 3.3 * q, 3.7 * q), -60, 240, fill=c, width=t)
        d.line((1.9 * q, 0.2 * q, 1.9 * q, 2.2 * q), fill=c, width=t)
        y, s = (0.2, 1) if up else (2.2, -1)
        d.line([(1.2 * q, (y + 0.7 * s) * q), (1.9 * q, y * q), (2.6 * q, (y + 0.7 * s) * q)], fill=c, width=t)

    def mic(d, q, c, t):
        d.arc((0.8 * q, 0.3 * q, 3.7 * q, 3.2 * q), -170, 150, fill=c, width=t)
        d.line((0.7 * q, 1.0 * q, 0.7 * q, 2.6 * q), fill=c, width=t)
        d.line((0.7 * q, 2.9 * q, 1.7 * q, 2.9 * q), fill=c, width=t)

    def arrow(d, q, c, t):
        for z in (1.2, 2.0):
            d.line((1.2 * q, z * q, 7.6 * q, z * q), fill=c, width=t)
        d.line([(2.4 * q, 0.3 * q), (0.3 * q, 1.6 * q), (2.4 * q, 2.9 * q)], fill=c, width=t)

    put("i_net", pic(6, 2.8, net))
    put("i_scsi", pic(4, 3.4, scsi))
    put("i_par", pic(13, 2.8, par))
    put("i_kbd", pic(6.2, 3, kbd))
    put("i_phones", pic(4, 3.7, phones))
    put("i_out", pic(3.8, 3.9, lambda *a: line(*a, True)))
    put("i_in", pic(3.8, 3.9, lambda *a: line(*a, False)))
    put("i_mic", pic(4, 3.4, mic))
    put("i_arrow", pic(8, 3.2, arrow, (100, 101, 112)))

    def cross(d, q, c, t):
        for a in ((1.7, 0.4, 2.3, 3.6), (0.4, 1.7, 3.6, 2.3)):
            d.rounded_rectangle([v * q for v in a], 0.2 * q, fill=c)

    put("cross", pic(4, 4, cross, (24, 24, 26)))

    def onoff(d, q, c, t):
        t = round(0.45 * q)
        d.line((2 * q, 0.4 * q, 2 * q, 3.2 * q), fill=c, width=t)
        d.arc((0.6 * q, 7.0 * q, 3.4 * q, 9.8 * q), -50, 230, fill=c, width=t)
        d.line((2 * q, 6.4 * q, 2 * q, 8.4 * q), fill=c, width=t)

    put("i_power", pic(4, 10.2, onoff, (222, 222, 222)))
    tone = (150, 143, 126)

    def cdmark(d, q, c, t):
        d.text((6 * q, 1.7 * q), "COMPACT", font=art.font("Futura:medium", 1.75 * q), fill=c, anchor="ms")
        d.text((6 * q, 6.0 * q), "disc", font=art.font("Futura:bold", 6.0 * q), fill=c, anchor="ms")

    def eject(d, q, c, t):
        d.line([(0.3 * q, 2.0 * q), (2 * q, 0.4 * q), (3.7 * q, 2.0 * q), (0.3 * q, 2.0 * q)], fill=c, width=t)

    def wedge(d, q, c, t):
        d.line([(0.3 * q, 2.0 * q), (9.4 * q, 0.3 * q), (9.8 * q, 2.0 * q)], fill=c, width=t)

    put("i_cd", pic(12, 6.6, cdmark, tone))
    put("i_eject", pic(4, 2.4, eject, tone))
    put("i_wedge", pic(10, 2.4, wedge, tone))
    put("i_phones2", pic(4, 3.7, phones, tone))
    side = art.text("SvCd: S5-110", "Helvetica:bold", 62, (52, 52, 60), 4).rotate(90, expand=True)
    put("sidelabel", side)


# --- rear ------------------------------------------------------------------


def rear(m, arts, b):
    """Seen from behind, so +x is on the left. Returns the parts by what they are fixed to:
    case, psu, panel, screws, board and the slots gx, dma, blank; `sun.sparcstation` cuts the tray."""
    y = b - 0.6  # face of the panel
    d = y - 2.4  # face of the brackets behind it
    ps = geo.box("panel", (W / 2 - 6 - 109.9, 3, 69.6), ((W / 2 - 6 + 109.9) / 2, y - 1.5, 2), m["rear"], 0, 1)
    io = geo.box("panel", (W / 2 - 6 + 108.9, 3, 69.6), ((108.9 - W / 2 + 6) / 2, y - 1.5, 2), m["rear"], 0, 1)

    def holes(ob, *boxes):
        for x0, x1, z0, z1 in boxes:
            geo.cut(ob, [geo.box("c", (x1 - x0, 12, z1 - z0), ((x0 + x1) / 2, y, z0), None, 0)])
        geo.bevel(ob, 0.45, 1, 60)

    holes(ps, (178.0, 195.5, 30.2, 55.1), (136.2, 177.8, 12.2, 64.2))
    holes(io, (-9.4, 74.9, 30, 48.5), (-96.4, -12.3, 28.7, 47.4), (-184.4, -99.5, 28.7, 47.6),
          (38.4, 89.9, 10.3, 23.2), (3.9, 35.5, 11.9, 28.3), (-13.6, 3.4, 11.6, 26.3),
          (-67.5, -14.4, 9.1, 25.5), (-123.4, -70, 9.1, 25.5), (-185.6, -125.3, 10.6, 24.5))  # fmt: skip
    out = {k: [] for k in ("case", "psu", "panel", "screws", "board", "gx", "dma", "blank")}
    p = out["psu"]
    out["case"].append(ps)
    out["panel"].append(io)
    left, up = (-1, 0, 0), (0, 0, 1)

    def plate(x0, x1, z0, z1, depth=d, mat="steel", name="bracket"):
        p.append(geo.box(name, (x1 - x0, 1.2, z1 - z0), ((x0 + x1) / 2, depth - 0.6, z0), m[mat], 0, 1))

    def cap(x, z, at_y, r=3.2):
        p.extend(pt.screw(m, arts, x, z, at_y, r))

    # power switch
    p.append(geo.box("swframe", (17.2, 3, 21.6), (186.9, y - 1.8, 32.6), m["black"], 0.6, 1))
    rock = [(y + 0.4, 37.4), (y + 3.4, 37.9), (y + 1.2, 44.6), (y + 1.9, 51.4), (y - 1, 51.8), (y - 1, 37)]
    p.append(geo.prism("rocker", rock, "x", 181.6, 192.0, m["dark"], 0.5, 1))
    p.append(geo.decal("d_power", 3.9, 10.0, (186.8, y + 3.0, 44.8), left, up, m["decal"], arts["i_power"][0]))
    p[-1].data.vertices[2].co.y = p[-1].data.vertices[3].co.y = y + 2.15
    p[-1].data.vertices[0].co.y = p[-1].data.vertices[1].co.y = y + 3.1
    # mains block: outlet above, inlet below, one black moulding
    blk = geo.box("mains", (39.4, 20, 50), (156.9, y - 10.8, 13.2), m["black"], 0.5, 1)
    ox, oz, iz = 157.1, 50.2, 24.9
    geo.cut(blk, [geo.prism("c", pt.at(pt.iec_outline(25.0, 17.0, 5.0), 155.2, iz), "y", y - 16, y + 3, None)])
    geo.cut(blk, [geo.prism("c", pt.at(pt.iec_outline(30.4, 22.2, 6.5), ox, oz), "y", y - 9, y + 3, None)])
    p.append(blk)
    core = geo.prism(
        "outcore", pt.at(pt.iec_outline(23.6, 16.0, 5.0), ox, oz), "y", y - 9.4, y + 0.2, m["dark"], 0.4, 1
    )
    for dx, dz, w, h in ((-7, 1.9, 2.7, 5.2), (7, 1.9, 2.7, 5.2), (0, -2.6, 2.7, 5.2)):
        geo.cut(core, [geo.box("c", (w, 8, h), (ox + dx, y, oz + dz - h / 2), None, 0)], m["black"])
    p += [core, *pt.blades(m, 155.2, iz, y - 1.4)]
    out["case"].append(geo.decal("label", 26.4, 50.6, (123.6, y + 0.08, 37.9), left, up, m["print"], arts["label"][0]))
    p = out["panel"]
    # slide catch for the lid, with its screw
    lock = geo.box("lock", (12.6, 11, 16.8), (93.1, y + 4.6, 53.2), m["dark"], 0.8, 1)
    geo.cut(lock, [geo.box("c", (7.0, 9, 8.6), (93.1, y + 9, 55.2), None, 0)], m["black"])
    geo.cut(lock, [geo.cylinder("c", 3.0, 66, 74, "z", None, (93.1, y + 5), 12)], m["black"])
    p.append(lock)
    p += pt.screw(m, arts, 93.1, 60.0, y + 4.6, 2.0, 1.0, n=10)
    p.append(mark(m, arts, "i_arrow", 3.0, (81.8, y + 0.06, 63.5), left))
    ar = mark(m, arts, "i_arrow", 3.0, (-188.7, y + 0.06, 62.5), (1, 0, 0))
    ar.data.flip_normals()
    p.append(ar)
    p = out["screws"]
    # captive screws in their moulded collars
    for x, z in ((185.1, 62.1), (102.0, 6.2), (-200.0, 61.0), (-196.0, 6.2), (188, 6.4)):
        c = [
            (pt.circle(4.6, 16), y - 1),
            (pt.circle(4.4, 16), y + 2.6),
            (pt.circle(3.9, 16), y + 3.0),
            (pt.circle(3.3, 16), y + 2.2),
        ]
        p.append(pt.turned("collar", c, m["rear"], x, z))
        cap(x, z, y + 1.6)
    # SBus slot 1: empty, closed by its spring steel filler (407374524036/11 and /15)
    p = out["blank"]
    plate(-9.4, 74.9, 30, 48.5)
    p.append(geo.box("ledge", (84.0, 1.6, 1.3), (32.75, d + 0.6, 30.1), m["dark"], 0))
    for x in (66.4, -1.0):
        p.append(geo.box("clip", (9.6, 1.5, 3.4), (x, d + 0.9, 30.2), m["dark"], 0.3, 1))
    # SBus slot 2: wide SCSI
    p = out["dma"]
    plate(-96.4, -12.3, 28.7, 47.4)
    p += wide(m, arts, "hd100", -54.6, 35.8, d, 66.0, 6.8, 71.2, 2.5)
    for x in (-16.4, -91.9):
        p += pt.screw(m, arts, x, 37.2, d, 2.3, 1.2, n=10)
    # SBus slot 3: TurboGX, 13W3
    p = out["gx"]
    plate(-184.4, -99.5, 28.7, 47.6)
    p += pt.dsub(m, arts, 25, -143.2, 39.0, d, "13w3")
    for x in (-102.2, -180.8):
        p.append(geo.box("clip", (6.0, 1.6, 11.5), (x, d + 0.8, 31.2), m["steel"], 0.5, 1))
        p += pt.screw(m, arts, x, 36.8, d + 1.5, 2.3, 1.1, n=10)
    p = out["board"]
    # bottom row, on the main board: SCSI, parallel over AUI, RJ45, serial B and A, audio
    for q in ((38.4, 89.9, 10.3, 23.2), (3.9, 35.5, 11.9, 28.3), (-67.5, -14.4, 9.1, 25.5), (-123.4, -70, 9.1, 25.5)):
        plate(*q)
    p += wide(m, arts, "hd50", 63.6, 17.9, d, 33.4, 6.4, 38.0, 2.3)
    for x in (86.7, 40.8):
        p += pt.screw(m, arts, x, 17.9, d, 2.2, 1.1, n=10)
    for z in (24.4, 16.6):
        p += pt.dsub(m, arts, 0, 19.7, z, d, "hd26", posts=False, size=(18.4, 4.4, 0))
        p += [pt.standoff(m, x, z, d, 4.6, 1.9) for x in (32.0, 7.4)]
    p += pt.rj45(m, -5.2, 18.8, y - 0.2, 16.4, 14.2)
    for n, x in (("SERIAL B", -40.9), ("SERIAL A", -96.7)):
        p += pt.dsub(m, arts, 25, x, 17.4, d, "db25")
        out["panel"].append(mark(m, arts, n, 2.5, (x, y + 0.06, 5.9), left))
    pl_pts = [(-125.6, 24.2), (-125.6, 11), (-182, 11), (-185.4, 14.4), (-185.4, 20.8), (-182, 24.2)]
    p.append(geo.prism("aplate", pt.rounded(pl_pts, 1.4, 2), "y", d - 1, d + 0.8, m["steel"], 0.4, 1))
    p += pt.minidin(m, arts, -132.6, 18.8, d + 0.8)
    for x in (-146.9, -157.0, -167.1, -177.4):
        p += pt.jack(m, x, 18.8, d + 0.8)
    q = out["panel"]
    for n, x, h in (("i_scsi", 64.3, 3.4), ("i_par", 19.6, 2.5), ("i_kbd", -132.4, 2.8), ("i_phones", -146.7, 3.4),
                    ("i_out", -157.0, 3.6), ("i_in", -167.2, 3.6), ("i_mic", -177.6, 3.2), ("i_net", -9.4, 2.5)):  # fmt: skip
        q.append(mark(m, arts, n, h, (x, y + 0.06, 5.9), left))
    q.append(mark(m, arts, "TP", 2.5, (-2.4, y + 0.06, 5.9), left))
    return out


def wide(m, arts, art_name, x, z, y, w, h, outer, wall):
    """High-density SCSI socket: heavy shell, contact slot, two spring latches."""
    o = lambda a, b, r: pt.dshape(a, b, r)  # noqa: E731
    s = [
        (o(outer, h + 2 * wall, 1.2), y - 0.5),
        (o(outer, h + 2 * wall, 1.2), y + 4.6),
        (o(outer - 1, h + 2 * wall - 1, 1), y + 5.1),
    ]
    s += [(o(w, h, 0.8), y + 5.1), (o(w, h, 0.8), y + 1)]
    p = [pt.turned("hdshell", s, m["steel"], x, z)]
    p.append(pt.plate("hdface", o(w, h, 0.8), x, z, y + 3.6, m["print"], arts[art_name][0], (w + 0.5, h + 0.2)))
    for q in (-1, 1):
        p.append(
            geo.box(
                "hdear", (1.3, 7.4, h + 1.4), (x + q * (outer / 2 + 0.2), y + 3.2, z - h / 2 - 0.7), m["steel"], 0.4, 1
            )
        )
    return p


# --- sides -----------------------------------------------------------------


def louvre(m, s, y0, n, bands, blank=0, pitch=14.0, amp=5.0, z0=3.0, z1=60.6):
    """Zigzag side panel in one skin, with real openings in the rear flank of every fold.
    `bands` are the (low, high) openings, `blank` folds at the front have none."""
    import bpy

    xo = s * (W / 2 - 1.2)
    verts, faces, idx = [], [], {}

    def v(y, depth, z):
        k = (round(y, 3), round(depth, 3), round(z, 3))
        if k not in idx:
            idx[k] = len(verts)
            verts.append((xo - s * depth, y, z))
        return idx[k]

    zs = [z0, *[z for b in bands for z in b], z1]

    def strip(a, b, levels):
        for lo, hi in zip(levels, levels[1:], strict=False):
            faces.append((v(*a, lo), v(*b, lo), v(*b, hi), v(*a, hi)))

    line = []
    for i in range(n):
        y = y0 + i * pitch
        c0, c1 = (y + 6.9, 0.25), (y + 7.9, 0.25)  # rounded crest
        root0, root1 = (y + 0.3, amp), (y + pitch - 0.3, amp)
        full = [z0, z1]
        strip(root0, c0, full if i < blank else full)
        strip(c0, (y + 7.4, 0.0), full)
        strip((y + 7.4, 0.0), c1, zs if i >= blank else full)
        line += [root0, c0, (y + 7.4, 0.0), c1]
        if i < blank:
            strip(c1, root1, full)
        else:
            e0, e1 = (y + 8.3, 0.25 + amp * 0.06), (y + pitch - 0.8, amp * 0.93)
            strip(c1, e0, zs)
            strip(e1, root1, zs)
            for j, (lo, hi) in enumerate(zip(zs, zs[1:], strict=False)):
                if j % 2 == 0:
                    faces.append((v(*e0, lo), v(*e1, lo), v(*e1, hi), v(*e0, hi)))
                    continue
                q0, q1 = (e0[0] - 0.9, e0[1] + 2.0), (e1[0] - 0.9, e1[1] + 2.0)  # wall of the opening
                ring = [(*e0, lo), (*e1, lo), (*e1, hi), (*e0, hi)]
                back = [(*q0, lo), (*q1, lo), (*q1, hi), (*q0, hi)]
                for a in range(4):
                    c = (a + 1) % 4
                    faces.append((v(*ring[c]), v(*ring[a]), v(*back[a]), v(*back[c])))
            line += [e0, e1]
        line.append(root1)
        strip(root1, (y + pitch + 0.3, amp), full)
        line.append((y + pitch + 0.3, amp))
    for z in (z0, z1):  # top and bottom edges of the moulding
        for a, b in zip(line, line[1:], strict=False):
            if abs(a[0] - b[0]) > 1e-6:
                faces.append((v(*a, z), v(*b, z), v(b[0], amp + 1.5, z), v(a[0], amp + 1.5, z)))
    if s < 0:
        faces = [tuple(reversed(f)) for f in faces]
    me = bpy.data.meshes.new("louvre")
    me.from_pydata(verts, [], faces)
    me.update()
    ob = bpy.data.objects.new("louvre", me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(m["lav"])
    geo.shade(ob)
    return ob


def sides(m, arts, f, b):
    p = [louvre(m, 1, f + 167.6, 17, ((5.5, 27.6), (30.0, 53.0)), 1),
         louvre(m, -1, f + 24.5, 27, ((7.5, 17.6), (19.0, 29.1), (30.5, 40.6), (42.0, 52.1)))]  # fmt: skip
    for s, y0, y1 in ((1, f + 168, b - 6), (-1, f + 20, b - 6)):  # perforated screen of the chassis
        x, n = s * (W / 2 - 9.6), round((y1 - y0) / 118)
        w = (y1 - y0) / n
        for i in range(n):
            c = (x, y0 + (i + 0.5) * w, 31)
            p.append(geo.decal("screen_plate", w, 56, c, (0, s, 0), (0, 0, 1), m["print"], arts["perf"][0]))
    # front block's return along the side
    p += [geo.box("wrap", (7, 17.2, 60), (s * (W / 2 - 3.5), f + 8.7, 2), m["lav"], 1.1, 2) for s in (-1, 1)]
    p.append(geo.box("wrap", (6, 6.4, 57.6), (-W / 2 + 4.4, f + 21, 3), m["lav"], 0.8, 1))
    p.append(mark(m, arts, "sidelabel", 25, (W / 2 + 0.06, f + 8.6, 44), (0, 1, 0)))
    return p


def drives(m, arts, f):
    """CD-ROM over floppy behind the right-hand side opening: (cd parts, floppy parts)."""
    x = W / 2 - 1.4  # face of both bezels
    front = (0, 1, 0)

    def bit(name, y0, y1, z0, z1, mat, out=0.0, deep=4.0, r=0.4, seg=1):
        return geo.box(name, (deep, y1 - y0, z1 - z0), (x + out - deep / 2, f + (y0 + y1) / 2, z0), m[mat], r, seg)

    def icon(name, h, y, z, out=0.05):
        return mark(m, arts, name, h, (x + out, f + y, z), front)

    cd = bit("cd", 17.8, 166.6, 24.0, 63.6, "lav", 0, 8, 0.7, 2)
    geo.cut(cd, [geo.box("c", (20, 129.6, 17.8), (x, f + 92.4, 42.6), None, 0)], m["dark"])
    geo.cut(cd, [geo.box("c", (6, 15.2, 3.9), (x, f + 58.6, 31.8), None, 0)], m["dark"])
    geo.cut(cd, [geo.box("c", (3, 5.2, 2.6), (x, f + 122.8, 31.9), None, 0)], m["dark"])
    geo.cut(cd, [geo.box("c", (9, 14.4, 6.8), (x, f + 141.2, 29.8), None, 0)], m["dark"])
    p = [
        cd,
        bit("live_tray_cd", 28.2, 156.6, 43.2, 59.8, "lav", 0.5, 3, 0.6, 2),
        bit("live_button_cd", 134.6, 147.8, 30.4, 36.0, "lav", 0.9, 3, 0.6, 2),
    ]
    p.append(bit("live_lamp_cd", 120.6, 125.0, 32.2, 34.2, "led", -0.3, 2, 0.2))
    n = 26
    gear = [((7.1 if i % 2 else 6.5) * c, (7.1 if i % 2 else 6.5) * q) for i, (c, q) in enumerate(pt.circle(1, 2 * n))]
    p.append(geo.prism("wheel", [(gx + x - 5.6, gy + f + 58.6) for gx, gy in gear], "z", 32.5, 35.0, m["lav"]))
    jk = pt.jack(m, 0, 0, 0, 3.0, 1.75, 0.9, "dark")
    for o in jk:
        geo.move(o, (x - 0.3, f + 36.7, 34.3), (0, 0, -90))
    p += jk
    p.append(geo.decal("pinhole", 1.0, 1.0, (x + 0.05, f + 154.9, 37.1), front, (0, 0, 1), m["black"], (0, 0, 1, 1)))
    p += [
        icon("i_eject", 2.3, 141.2, 38.8),
        icon("i_wedge", 2.3, 58.4, 38.6),
        icon("i_phones2", 3.4, 44.3, 34.3),
    ]
    logo = icon("i_cd", 6.4, 41.5, 51.5, 0.55)
    logo.name = "live_tray_cd"
    cdp, p = [*p, logo], []
    fd = bit("fd", 17.8, 166.6, 3.2, 23.4, "lav", 0, 8, 0.7, 2)
    # room for the flap from behind, the slot with its sloping lip, the finger notch, the small hole above the slot
    geo.cut(
        fd,
        [_xz_prism([(x - 9, 12.4), (x - 9, 20.9), (x - 5.4, 20.9), (x - 5.4, 12.4)], f + 48.6, f + 141.4)],
        m["dark"],
    )
    geo.cut(fd, [_xz_prism([(x + 1, 19), (x - 5.5, 19), (x - 5.5, 15), (x + 1, 11.6)], f + 49.4, f + 140.6)])
    notch = [(x + 1, 19.8), (x - 5.5, 19.8), (x - 5.5, 13.2), (x - 4.5, 13.2), (x - 4.5, 8), (x + 1, 5.4)]
    geo.cut(fd, [_xz_prism(notch, f + 82.4, f + 108.5)])
    geo.cut(fd, [geo.cylinder("c", 1.0, x - 5, x + 1, "x", None, (f + 129.5, 19.5), 12)], m["dark"])
    return cdp, [fd, bit("live_flap_fd0", 49.2, 140.8, 13.0, 20.4, "dark", -5.8, 1.2, 0.3)]


def _xz_prism(pts, y0, y1):
    return geo.prism("c", pts, "y", y0, y1, None)


# --- front -----------------------------------------------------------------


def fuse(ob, other):
    """Boolean union, for a front plate that is folded from the same sheet as the lid."""
    mod = ob.modifiers.new("u", "BOOLEAN")
    mod.object, mod.operation, mod.solver = other, "UNION", "EXACT"
    geo.apply_mods(ob)
    import bpy

    bpy.data.objects.remove(other)
    return ob


def lid(m, f, b, arts, hollow=False):
    """One folded sheet: top, skirts and the front apron, with the badge's pocket."""
    x = W / 2
    ob = geo.box("lid", (W + 1, D + 2, 14.6), (0, 0, 63.4), m["cream"], 1.8, 3)
    a = [(-x + 24.4, 75), (-x + 24.4, 63), (-x + 68.6, 16.4), (x - 68.6, 16.4), (x - 24.4, 63), (x - 24.4, 75)]
    fuse(ob, geo.prism("apron", a, "y", f - 1, f + 5, m["cream"], 0.5, 2))
    geo.shade(ob)
    if hollow:
        geo.cut(ob, [geo.box("c", (W - 3.4, D - 5, 14), (0, 1, 61.8), None, 0)])
    geo.cut(ob, [geo.box("c", (W - 7, 12, 14), (0, b, 58.4), None, 0)])  # rear: only the thin edge of the top
    geo.cut(ob, [geo.box("c", (12, 150.4, 8), (x, f + 92, 60), None, 0)])  # higher over the drives
    geo.cut(ob, [geo.box("c", (13, 16, 8), (x - 4.5, f + 6, 59.6), None, 0)])  # window of the power lamp
    bx, bz = x - 113, 48.5
    geo.cut(ob, [geo.box("c", (57.4, 2.4, 12.6), (bx, f - 1, bz - 6.3), None, 0)], m["dark"])
    p = [ob, geo.box("bdg", (56.8, 1.6, 12.0), (bx, f - 0.45, bz - 6.0), m["strip"], 0.25, 1)]
    p.append(geo.decal("bdgf", 56.4, 11.6, (bx, f - 1.28, bz), (1, 0, 0), (0, 0, 1), m["print"], arts["badge"][0]))
    p.append(mark(m, arts, "suntile", 15.1, (-x + 68.6, f - 1.08, 45.8)))
    p.append(mark(m, arts, "sunword", 9.0, (-x + 90.0, f - 1.08, 45.6)))
    return p
