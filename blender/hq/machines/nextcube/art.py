"""Printed matter of the NeXTcube desk set: rear field of the cube, plate and signs of the 21-inch display,
connector faces. What the set shares with the NeXTstation (the cube badge, port symbols, Sound Box, key
legends) is drawn by next_art and only packed here. Wording and line breaks are the real ones, read off
straight photographs; serial numbers and dates are left blank."""

import math

import art
import ports

from machines.next import art as na

H, HB, JP, W4 = na.H, na.HB, na.JP, na.W4
SWATCH = {**na.SWATCH, "magn": "#8a8b8d", "blank": "#1d1e21"}

FIELD = (157.2, 117.6)  # printed field of the cube's rear cover, mm; below, cuts that leave its mains opening free
CUTS = {"r_top": (13, 1.4, 145, 84.2), "r_left": (18, 86, 61, 101), "r_right": (100, 86, 154, 117)}


def rear_field(k=12):
    im, d = na.clear(*FIELD, k)
    mid = 78.6
    cube = na.cube_white(round(17.4 * k))
    im.paste(cube, (round((mid - 9.0) * k), round(1.8 * k)), cube)
    na.write(d, k, mid + 1.6, 32.6, 7.3, "NeXTcube™", HB, anchor="ms")
    na.write(d, k, mid, 41.0, 3.0, "Model No: N1000A", anchor="ms")
    na.write(d, k, mid, 44.0, 3.0, "Part No: 2115", anchor="ms")
    d.rectangle([v * k for v in (59.6, 45.4, 97.2, 53.6)], fill=W4)
    lines = [s.replace("© 1991", "© 1990").replace("NeXTstation", "NeXTcube") for s in na.LEGAL]
    for i, s in enumerate(lines):
        na.write(d, k, mid, 58.2 + 2.47 * i, 2.22, s, anchor="ms")
    for i, s in enumerate(na.VCCI):
        na.write(d, k, mid, 76.3 + 3.5 * i, 2.45, s, JP, anchor="ms")
    na.write(d, k, mid, 83.0, 2.0, "VCCI-1", anchor="ms")
    na.block(d, k, 21, 90.6, 2.3, ("~ 50-60 Hz", "100-240 VAC", "300 Watts 5 Amps"), H, 1.02)
    na.triangle(d, k, 51, 95.2, 7.2)
    na.write(d, k, 51, 97.6, 1.6, "TÜV Rheinland", anchor="ms")
    na.write(d, k, 51, 99.8, 1.7, "EN60950", anchor="ms")
    na.ul(d, k, 106, 92.4, 3.6)
    na.block(d, k, 102.4, 98.8, 1.75, ("LISTED EDP", "EQUIPMENT", "33Z4"), H, 1.05)
    na.csa(d, k, 122.6, 92.4, 3.5)
    na.block(d, k, 119, 98.8, 1.75, ("LR81104", "Certified Only to the Canadian", "Electrical Code.", "Certifié en Vertu du Code Canadien", "de Vertu du Code Canadien de", "l’Electricité Seulement."), H, 1.05)
    return im


PLATE = (145.0, 59.0)


def display_plate(k=16):
    """Rear plate of the N4005, as on a unit of late 1991."""
    im = art.Image.new("RGBA", (round(PLATE[0] * k), round(PLATE[1] * k)), (24, 24, 26, 255))
    d = art.ImageDraw.Draw(im)
    cube = na.cube_white(round(11.6 * k))
    im.paste(cube, (round(2.2 * k), round(3.0 * k)), cube)
    for y, w, s in ((7.6, 29.0, "MegaPixel 21-inch"), (12.4, 21.0, "Color Display")):
        t = art.text(s, HB, 4.9 * k, na.WHITE, 0)
        t = t.resize((round(w * k), t.height), art.Image.LANCZOS)
        im.paste(t, (round(15.2 * k), round((y + (1.3 if "p" in s else 0)) * k) - t.height), t)
    na.write(d, k, 15.2, 16.2, 2.15, "Model No: N4005 (CM2186A3NE)")
    na.triangle(d, k, 5.2, 28.6, 6.2)
    warn = (("Warning:", ("To prevent electrical", "shock, do not remove cover. No", "user-serviceable parts inside. Refer", "servicing to qualified personnel.")),
            ("Attention:", ("Pour éviter les chocs", "électriques, ne pas enlever le", "couvercle. Il n’y a pas de pièces de", "rechange a l’intérieur. Pour tout", "service, référez vous aux personnes", "qualifiées.")),
            ("Warnung:", ("Vorsicht Spannung, Gerät", "nicht öffnen. Das Gerät ist von Laien", "nicht reparierbar. Bei Störungen", "oder Schäden Servicewerkstatt", "aufsuchen.")))  # fmt: skip
    y = 23.6
    for head, lines in warn:
        na.block(d, k, 10.2, y, 1.8, lines, H, 1.2, first=head)
        y += 2.16 * len(lines)
    x = 47.6
    na.block(d, k, x, 6.0, 1.85, ("This equipment has been tested with a Class A computing device and has been found to", "comply with Part 15 of FCC Rules. See Owner’s manual. Operation of this equipment in a residential", "area may cause unacceptable interference to radio and TV reception requiring the operator to", "take whatever steps are necessary to correct the interference."), H, 1.16)
    na.write(d, k, x, 15.4, 1.85, "This product complies with DHHS Rules 21 CFR Subchapter J applicable at the date of manufacture.")
    na.block(d, k, x, 18.4, 1.85, ("Die in diesem Gerät entstehende Röntgenstrahlung ist ausreichend abgeschirmt.", "Die Beschleunigungsspannung beträgt maximal 29.6kv."), H, 1.16)
    na.block(d, k, x, 24.6, 2.05, ("この装置は、商工業地域で使用されるべき第一種情報装置です。住宅地域又はその隣接", "した地域で使用するとラジオ、テレビジョン受信機等に受信障害を与えることがあります。 VCCI-1"), JP, 1.4)
    na.write(d, k, x, 32.6, 1.85, "Date of Manufacture:")
    d.rectangle([v * k for v in (43.4, 34.2, 88, 42.4)], fill=W4)
    na.write(d, k, x, 45.6, 1.85, "Serial No.")
    d.rectangle([v * k for v in (43.4, 47.0, 88, 55.4)], fill=W4)
    na.block(d, k, 90.4, 36.6, 1.85, ("© 1991 NeXT Computer, Inc., Redwood City,", "CA 94063. All Rights Reserved. The NeXT logo is a", "registered trademark in the U.S. and other countries.", "NeXT is a trademark of NeXT Computer, Inc."), H, 1.18)
    na.block(d, k, 90.4, 46.6, 1.85, ("Manufacturer/Fabricant: Hitachi, Ltd. Made in", "Yokohama, Japan. Fabriqué à Japon, Yokohama."), H, 1.18)
    na.write(d, k, 120, 55.4, 1.85, "SWP-SM")
    return im


SIDE = (24.0, 66.0)


def side_plate(k=16):
    """Narrow plate left of it: the voltage it is set to and the test mark."""
    im = art.Image.new("RGBA", (round(SIDE[0] * k), round(SIDE[1] * k)), (24, 24, 26, 255))
    d = art.ImageDraw.Draw(im)
    na.block(d, k, 2.2, 26.4, 2.7, ("200–240V~", "50/60Hz", "max. 1.3A"), "Helvetica Neue:style=Condensed Bold", 1.12)
    d.rounded_rectangle([v * k for v in (2.0, 34.4, 22, 47.4)], 1.0 * k, outline=W4, width=round(0.3 * k))
    d.line([v * k for v in (11.6, 34.4, 11.6, 47.4)], fill=W4, width=round(0.3 * k))
    p = [(6.8, 36.2), (10.0, 43.2), (3.6, 43.2)]
    d.line([(a * k, b * k) for a, b in (*p, p[0], p[1])], fill=W4, width=round(0.7 * k), joint="curve")
    na.write(d, k, 6.8, 45.8, 1.35, "TÜV Rheinland", HB, anchor="ms")
    na.write(d, k, 12.4, 40.6, 1.9, "BAUART", HB)
    na.write(d, k, 12.4, 43.0, 1.9, "GEPRÜFT", HB)
    return im


def sign(kind, k=36):
    """White signs printed under the picture: sun, half disc, the two marks of the mains rocker."""
    im, d = na.clear(18, 9, k)
    t = round(0.4 * k)
    if kind == "mains":
        im, d = na.clear(4, 13, k)
        d.rectangle([v * k for v in (1.2, 0.6, 2.8, 1.6)], fill=W4)
        d.rectangle([v * k for v in (1.75, 2.6, 2.25, 5.2)], fill=W4)
        d.rectangle([v * k for v in (1.2, 6.4, 2.8, 8.2)], outline=W4, width=t)
        d.ellipse([v * k for v in (0.8, 9.2, 3.2, 12.0)], outline=W4, width=t)
        return im
    if kind == "contrast":
        d.ellipse([v * k for v in (7.0, 0.4, 11.0, 4.4)], outline=W4, width=t)
        d.pieslice([v * k for v in (7.2, 0.6, 10.8, 4.2)], -90, 90, fill=W4)
    else:
        d.ellipse([v * k for v in (7.7, 1.2, 10.3, 3.8)], outline=W4, width=t)
        for i in range(8):
            a = math.pi * i / 4
            d.line([v * k for r in (1.75, 2.35) for v in (9 + r * math.cos(a), 2.5 + r * math.sin(a))], fill=W4, width=t)
    na.write(d, k, 9, 6.9, 1.9, kind.upper(), H, anchor="ms")
    na.write(d, k, 1.7, 8.7, 2.0, "+", H, anchor="ms")
    na.write(d, k, 16.3, 8.7, 2.0, "–", H, anchor="ms")
    return im


def word(s):
    return art.text(s, H, 60, na.WHITE, 4)


def comb(k=20):
    """50-way socket of the SCSI port, two rows of contacts on a dark tongue."""
    return ports.comb_art(37.0, 6.2, 25, 1.27, 2.2)


DIN4 = [(-1.9, 1.7), (1.9, 1.7), (-2.6, -1.6), (2.6, -1.6)]


def artwork(a):
    from machines.next import kbd as next_kbd, legends as next_legends, under as next_under

    out = {}
    at = art.Atlas(2048, 2048, bg=(*na.CASE, 255), pad=6)
    dt = art.Atlas(4096, 2816, pad=6)

    def put(name, pic, atlas=at):
        out[name] = (atlas.add(pic.convert("RGBA")), pic.width / pic.height)

    for n, pic in (("cube", na.cube_colour()), ("w3", na.pins_13w3()), ("hd50", comb()), ("md8", na.socket_face(9.0, 9.0, na.DIN8)), ("md6", na.socket_face(9.0, 9.0, na.DIN6)), ("md4", na.socket_face(9.0, 9.0, DIN4))):  # fmt: skip
        put(n, pic)
    for n in (9, 15, 19):
        put(f"dsub{n}", na.socket_face(ports.DSUB[n][0] + 0.4, 8.7, [p[:2] for p in ports.rows(n)]))
    out["swatch"] = {}
    for n, c in SWATCH.items():
        r = at.add(art.Image.new("RGBA", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.convert("RGB").save(f"{a}/nextcube_plates.png")

    loose = {"grille": na.grille(), "nplate": display_plate(), "nside": side_plate()}
    label = rear_field()
    for n, box in CUTS.items():
        loose[n] = label.crop([round(v * 12) for v in box])
    loose |= {"sound": na.sound_label(), "kbdlabel": next_under.keyboard_label(), "mlabel": next_under.mouse_label(), "mscrew": next_under.sunk_screw(), "cross": na.cross(), "plugmark": na.cube_mark()}
    for n in ("scsi", "A", "B", "dsp", "screen", "paper", "net", "phones", "left", "right", "line", "cube", "keys", "mic"):
        loose["i_" + n] = na.icon(n)
    for n in ("brightness", "contrast", "mains"):
        loose["s_" + n] = sign(n)
    loose["v_out"], loose["v_in"] = word("Video-Out"), word("Video-In")
    for n in ("Undo", "Cut", "Copy", "Paste", "AlphaLock", "Enter", "Mute"):
        loose["g_" + n] = art.text(n, H, 46, next_legends.KEYGREEN, 4)
    for n, pic in sorted(loose.items(), key=lambda kv: -kv[1].height):
        put(n, pic, dt)
    used = dt.y + dt.shelf
    print("[hq] decal atlas used to", used)
    dt.im.save(f"{a}/nextcube_decals.png")
    out["keyart"] = next_legends.key_atlas(next_kbd.layout(), f"{a}/next_keys.png", next_kbd.TOP)
    return out
