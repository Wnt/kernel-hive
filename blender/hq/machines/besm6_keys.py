"""Places of the keys and lamps on the four desks of the BESM-6: read from rectified close-ups of the London machine."""

from machines.besm6_layout import KEY_GROUPS

P = 16.23
DEPTH = 12


def half_word(desk, x1, w, up, numbers, first=24):
    """Keys first .. 1 from the left; x1 is the middle of key 1, w the front edge of the row."""
    out = []
    for n in range(first, 0, -1):
        out.append((desk, x1 - P * (n - 1), w, KEY_GROUPS[24 - n], str(n) if numbers else "#1", n in up))
    return out


def table():
    """(desk, x, w of the front edge, colour, legend, stands up)."""
    out = []
    for r in range(7):  # the two half words of the buffer registers, seven rows
        w = 83 + 28.2 * r
        out += half_word(0, -69, w, {(5, 1, 24, 14, 8, 11, 3)[r], (17, 2, 21, 9, 16, 6, 12)[r]}, False)
        out += half_word(0, 456, w, {(21, 18, 3, 16, 12, 7, 2)[r], (10, 22, 14, 5, 1, 19, 9)[r]}, False)
        for x, c, up in ((-482, "y", r % 3 == 2), (-40, "y", r % 2 == 1), (-11, "k", r % 3 == 0), (54, "y", r % 3 == 1), (491, "y", r % 2 == 0), (521, "k", r % 3 == 1)):
            out.append((0, x, w, c, "#1", up))
    x1 = 375.7
    out += half_word(1, x1, 60, {22, 21, 10}, True)
    out += half_word(1, x1, 101, {1}, True, 15)
    out += half_word(1, x1, 141, {15, 14, 13, 10, 6, 5, 4, 3, 2, 1}, True, 15)
    out += [(1, *k) for k in (
        (-30, 60, "g", "НВП", 0), (408, 60, "o", "ВКЛ", 1), (441, 60, "c", "КС", 1), (484.5, 60, "o", "#1", 1),
        (-30, 101, "y", "ТВП", 0), (80.3, 101, "g", "ЗП", 0), (115.7, 101, "w", "П", 1), (408, 101, "o", "ВКЛ", 0), (440, 101, "c", "КС", 1), (484.7, 101, "b", "#1", 0),
        (115.5, 141, "w", "П", 0), (408, 141, "o", "ВКЛ", 1), (440, 141, "c", "КС", 1),
        (-30.7, 182, "o", "", 1), (2.7, 182, "y", "", 0), (34.7, 182, "y", "", 0), (99, 182, "w", "ПСП", 1), (131, 182, "b", "#1", 1), (163, 182, "k", "ОР", 1), (228, 182, "g", "", 1),
        (376.7, 182, "o", "", 1), (409, 182, "y", "", 1), (441.7, 182, "y", "", 1), (505.7, 182, "c", "", 1),
        (131, 228, "g", "ППК", 0), (163.4, 228, "b", "#1", 0), (228, 228, "b", "#1", 1), (375.7, 288, "g", "", 1),
    )]  # fmt: skip
    low = "gcccgggcccgggyyy"
    out += [(1, 84.3 + P * i, 288, c, str(i) if i else "", 1) for i, c in enumerate(low)]
    out += [(3, -343 + 31.2 * i, 88, "g", "#2", i > 1) for i in range(5)] + [(3, -174, 88, "w", "#2", 0)]
    out += [(3, -468 + 31.2 * i, 160, "g", "#2", i in (3, 4, 6)) for i in range(9)] + [(3, -173, 160, "w", "#2", 1)]
    return out


def lamps():
    """(desk, x, w)."""
    out = [(1, 423, 280)]
    out += [(2, x, 41) for x in (-58, -8, 43)] + [(2, -150, 90), (2, 135, 91)]
    for x0, w in ((-233, 123), (25, 127)):
        out += [(2, x0 + 27.4 * i, w + d) for d in (0, 21) for i in range(8)]
    for x0, w in ((-489, 212), (-229, 214), (30, 217), (288, 219)):
        out += [(2, x0 + 25.4 * i, w + d) for d in (0, 18) for i in range(8)]
    out += [(2, x, w) for x in (-530, -505, 495, 521) for w in (31, 59, 88)]
    out += [(3, -343 + 31.2 * i, 51) for i in range(5)] + [(3, -172, 48)]
    out += [(3, -468 + 31.2 * i, 119) for i in range(9)] + [(3, -173, 118)]
    out += [(3, x, 54) for x in (119, 135, 152, 167, 184)]
    return out
