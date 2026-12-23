"""Printed matter of the DL380 Gen9's desk mates: monitor legends and rating strip, keyboard signs; and the server's
badge and regulatory label, handed on from dl380g9_art_label."""

from machines.dl380g9_art import K, SANS, SANSB, canvas, done, hp_mark, write
from machines.dl380g9_art_label import badge, mark, rating


def monitor(put, dec):
    """E232: bezel legends and the rating strip."""

    def one(name, w, h, fn, k=K):
        im, d, q = canvas(w, h, None, k)
        fn(im, d, q)
        dec(name, done(im))

    one(
        "elite",
        34,
        4,
        lambda im, d, q: write(im, "EliteDisplay E232", 0.4 * q, 2 * q, 3.0 * q, (168, 170, 172), "Lato:medium", "lm"),
    )
    dec("hpsilver", hp_mark(330, (208, 210, 212)))
    dec("hpblack", hp_mark(560, (26, 27, 29)))

    def key(im, d, q):
        d.rounded_rectangle(
            (0.2 * q, 0.2 * q, 12.8 * q, 5.8 * q), 1.4 * q, outline=(74, 76, 79, 255), width=round(0.28 * q)
        )

    one("key", 13, 6, key, 14)
    one("pwr", 5, 5, lambda im, d, q: (d.arc((1.2 * q, 1.4 * q, 3.8 * q, 4.0 * q), -55, 235, fill=(120, 122, 126, 255), width=round(0.3 * q)),
        d.line((2.5 * q, 0.9 * q, 2.5 * q, 2.6 * q), fill=(120, 122, 126, 255), width=round(0.3 * q))))  # fmt: skip
    im, d, q = canvas(160, 23, (30, 31, 33), 9, 2)
    g = (188, 190, 192)
    im.alpha_composite(hp_mark(round(5 * q), g), (round(3 * q), round(2 * q)))
    write(im, "HP EliteDisplay E232 Monitor", 10 * q, 3.4 * q, 3.6 * q, g, SANSB, "lm")
    write(im, "58.4 cm (23 in.)  LCD Color Monitor", 100 * q, 3.4 * q, 2.6 * q, g, SANS, "lm")
    write(im, "Input Rating  100-240V~  50/60 Hz", 100 * q, 7.6 * q, 2.6 * q, g, SANS, "lm")
    write(im, "Regulatory Model No.: HSTND-9421-H", 3 * q, 9.4 * q, 2.4 * q, g, SANS, "lm")
    write(im, "Made in China", 58 * q, 19 * q, 2.6 * q, g, SANS, "lm")
    for name, x in (("CE", 104), ("UL", 119), ("FC", 131), ("TICK", 141), ("CCC", 152)):
        mark(im, name, x * q, 16 * q, 5.4 * q, g)
    put("mrating", done(im, 2))


def desk(_put, dec):
    """Keyboard: lamp signs, the notice under the page keys. Letters of the notice are English for the photo's Spanish."""
    ink = (52, 54, 57)

    def lamps(im, d, q):
        write(im, "1", 3 * q, 2.3 * q, 3.4 * q, ink, SANS)
        write(im, "A", 22 * q, 2.3 * q, 3.4 * q, ink, SANS)
        d.line((41 * q, 0.8 * q, 41 * q, 3.2 * q), fill=(*ink, 255), width=round(0.35 * q))
        d.line((39.8 * q, 3.7 * q, 42.2 * q, 3.7 * q), fill=(*ink, 255), width=round(0.35 * q))
        d.polygon([(39.9 * q, 2.0 * q), (42.1 * q, 2.0 * q), (41 * q, 3.3 * q)], fill=(*ink, 255))

    im, d, q = canvas(44, 4.5)
    lamps(im, d, q)
    dec("lamps", done(im))
    im, d, q = canvas(56, 12.5)
    w = (176, 178, 181)
    d.rounded_rectangle(
        (0.2 * q, 0.2 * q, 55.8 * q, 12.3 * q), 0.6 * q, outline=(88, 90, 93, 255), width=round(0.2 * q)
    )
    write(im, "IMPORTANT NOTICE", 30 * q, 2.4 * q, 3.0 * q, w, "Inter:medium")
    d.polygon([(8.4 * q, 3.6 * q), (11.6 * q, 3.6 * q), (10 * q, 0.9 * q)], outline=(*w, 255), width=round(0.3 * q))
    d.line((2 * q, 4.4 * q, 54 * q, 4.4 * q), fill=(*w, 255), width=round(0.18 * q))
    for i, s in enumerate(
        ("For safe and comfortable use of this equipment,", "read the Safety & Comfort Guide", "www.hp.com/ergo")
    ):
        write(im, s, 28 * q, (6.0 + 2.2 * i) * q, 1.9 * q, w, "Inter")
    dec("ergo", done(im))


def labels(put, _dec):
    put("rating", rating())
    put("badge", badge())


__all__ = ["desk", "labels", "monitor"]
