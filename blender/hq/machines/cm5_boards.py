"""Circuit boards of the CM-5: what sits where, in millimetres from the upper front corner of a board (u to the backplane, v down).
The artwork and the raised parts both follow these lists. Sources: cm5.sources.md, "Inside".

clk  clock buffer (CLKBUF; the same board stands in the BUF slot of the data router cages): read off a squared-up photo, part by part
dn   clock and diagnostic network board (CLKDN): the same way
dr   data router board: the two router chips, small parts and lamp from photos, the rest ESTIMATE
cn   control network board: the strip along its front edge from photos, the rest ESTIMATE
pn   one processing node: memory, boot PROM and the parts round them from the photo of a node board, the other chips after the block
     diagram and the list of chip tests, their places ESTIMATE
cnh  half-height control network module of a node backplane: ESTIMATE in the manner of cn"""

FRONT = (160, 400)
SIZES = {"clk": FRONT, "dn": FRONT, "dr": FRONT, "cn": FRONT, "pn": (280, 392), "cnh": (280, 215)}
KINDS = tuple(SIZES)
# connector halves on the board: from v, to v
PLUGS = {"clk": ((20, 178), (202, 374)), "dn": ((20, 178), (202, 374)), "dr": ((14, 190), (208, 384)), "cn": ((20, 178), (202, 374)), "pn": ((16, 184), (208, 376)), "cnh": ((20, 195),)}  # fmt: skip
RAIL_X0, PITCH = 80, 20.32  # strip with the slot names, from slot to slot
PLUG_DEEP = 23  # the last strip of a board, where the pins of the connector are soldered
SO20, SO16, SO24, SO28 = 12.8, 10.0, 15.4, 17.9

# grid of the squared-up photos -> mm
GU, GV = 0.571, 0.8


def grid(kind, pts, *more):
    return [(kind, round(u * GU, 1), round(v * GV, 1), *more) for u, v in pts]


def slot(n):
    """x of a slot in the front cages; slot 8 is the buffer of a data router cage."""
    return 100 + PITCH * n


def clock_buffer():
    out = grid("plccs", [(77, 32), (75, 55), (140, 34), (29, 121), (75, 119), (29, 150), (75, 148), (29, 180), (75, 178), (29, 210), (75, 207), (77, 287), (124, 317), (50, 363)], True)  # fmt: skip
    out += [("plccs", 25, 343, False), ("big", 28.5, 69)]
    out += grid("so", [(133, 62), (134, 89), (134, 116), (134, 142), (134, 169)], SO24, "v")
    out += grid("so", [(173, 109), (173, 131), (173, 152), (173, 172), (212, 77), (212, 97), (212, 131), (212, 164), (212, 187)], SO20, "h")  # fmt: skip
    out += grid("so", [(20, 58)], SO20, "h") + grid("so", [(28, 391), (72, 389)], SO28, "h") + grid("so", [(200, 405)], SO20, "v")  # fmt: skip
    out += grid("sn", [(173, 49), (212, 47), (173, 83), (200, 292), (200, 315), (200, 337), (200, 361), (200, 384), (152, 314), (113, 347), (152, 346), (113, 378), (152, 377), (84, 416), (130, 413), (100, 438)], SO16, "h")  # fmt: skip
    out += grid("plcc", [(137, 201), (137, 231), (137, 254), (137, 281)], 11.5)
    out += grid("tant", [(106, 59), (106, 83), (184, 27), (219, 25), (223, 112), (189, 207), (206, 215), (225, 226), (189, 231), (206, 241), (189, 254), (224, 255), (206, 268), (189, 277), (19, 232), (52, 231), (177, 332), (177, 361), (81, 357), (228, 355)], "tantal")  # fmt: skip
    out += grid("tant", [(178, 423), (155, 461), (177, 461)], "orange") + grid("cc", [(14, 249), (36, 248)])
    out += [("leds4", 14, 230), ("toggle", 30, 248), ("led", 11, 261), ("can", 27, 273), ("round", 60, 338), ("pico", 104, 356), ("pico", 127, 356), ("hole", 46, 186)]  # fmt: skip
    return out


def clock_network():
    out = grid("plccs", [(80, 110), (126, 105), (77, 135), (126, 130), (76, 160), (126, 155), (75, 185), (125, 180), (75, 210), (123, 205), (56, 235), (98, 231), (225, 51), (39, 352), (107, 433)], True)  # fmt: skip
    out += grid("tant", [(18, v) for v in (105, 127, 140, 153, 168, 193, 205, 217, 255, 270)], "tantal")
    out += grid("tant", [(230, 110), (225, 230), (223, 245), (223, 265), (222, 279), (219, 322), (223, 337), (42, 308), (69, 344), (17, 366), (61, 471), (78, 473)], "tantal")  # fmt: skip
    out += grid("plcc", [(94, 280), (152, 253), (153, 278), (202, 264), (203, 232), (200, 287), (100, 304), (222, 304), (189, 310), (101, 331), (141, 334), (203, 333), (100, 355), (205, 362), (91, 378), (142, 375), (106, 412)], 11.5)  # fmt: skip
    out += grid("so", [(178, 37), (212, 30), (175, 59)], SO20, "h") + grid("so", [(134, 54), (170, 391), (205, 391)], SO20, "v")  # fmt: skip
    out += grid("so", [(52, 258), (25, 327)], SO24, "h") + grid("so", [(94, 451), (131, 449), (125, 470)], SO20, "h")
    out += grid("sn", [(u, v) for u in (150, 178) for v in (80, 103, 124, 143, 165, 184, 203)] + [(207, v) for v in (82, 103, 145, 174, 203)], SO16, "h")  # fmt: skip
    out += grid("sn", [(142, 410), (178, 410), (207, 413), (150, 436), (178, 436), (207, 433), (207, 450), (178, 462), (152, 475), (18, 285), (18, 305), (22, 384), (45, 392), (52, 279)], SO16, "h")  # fmt: skip
    out += [("can", 91, 175), ("canv", 42, 250), ("relay", 62, 210), ("reg", 18, 333), ("reg", 18, 361), ("dipsw", 47, 11), ("hole", 48, 197)]  # fmt: skip
    out += [("tant", 8 + 7.2 * i, 347, "tantal", "v") for i in range(5)]
    out += [("sn", 36, 38, SO16, "h"), ("sn", 36, 51, SO16, "h"), ("sn", 13, 49, SO16, "h"), ("sn", 13, 67, SO16, "h"), ("sn", 62, 61, SO16, "h"), ("round", 27, 61), ("tant", 38, 60, "tantal"), ("cc", 80, 12)]  # fmt: skip
    return out


def router():
    out = [("router", 101, 110), ("router", 101, 292)]  # with the lid towards the viewer
    out += [("white", 24, 193), ("white", 24, 224), ("tant", 20, 169, "orange"), ("tant", 20, 178, "orange"), ("tant", 20, 208, "orange"), ("led", 13, 325), ("chip", 82, 374, 10, 10)]  # fmt: skip
    out += [("tant", 133, v, "tantal", "v") for v in (30, 52, 104, 158, 196, 246, 287, 322, 356)]
    return out


def control():
    out = [("tant", 9, v, "tantal", "v") for v in (51, 107, 140)]
    out += [("white", 13, 121), ("plccs", 13, 220, False), ("plccs", 13, 241, False), ("sn", 13, 262, SO16, "h"), ("clip", 13, 327), ("clip", 13, 343)]  # fmt: skip
    out += [("router", 88, 112), ("router", 88, 262)]
    out += [("so", 44, v, SO24, "v") for v in (52, 72, 92, 112, 132, 172, 192, 212, 232, 252, 312, 332)]
    out += [("so", 124, v, SO20, "h") for v in range(36, 370, 18)]
    out += [("plccs", x, 350, True) for x in (72, 96)] + [("can", 86, 187), ("tant", 66, 60, "tantal"), ("tant", 82, 60, "tantal"), ("tant", 98, 60, "tantal"), ("tant", 70, 320, "tantal"), ("tant", 90, 320, "tantal")]  # fmt: skip
    return out


# the photo of the node board shows 76 x 100 mm; its upper left corner on the board
PATCH = (62, 140)
SIMMS = tuple(PATCH[0] + x for x in (42.8, 53.4, 63.0, 72.2))  # the four rows of memory
SIMM = (108, 16)


def memory_at(back=False, upper=True):
    """Middles of the five chips on one side and the four on the other; the free place is the one next to the other module of the row."""
    five = [14 + 20 * i for i in range(5)]
    return five if not back else five[:-1] if upper else five[1:]


SIMM_V = (PATCH[1] + 55.5 - 57, PATCH[1] + 55.5 + 57)  # middles of the upper and the lower module of a row
SPARC = (
    (32, 82, 44, 0),
    (32, 136, 44, 1),
    (32, 188, 38, 2),
)  # controller of cache and memory maps, integer unit, floating-point unit
VECTOR = ((174, 92), (174, 300))
NET = {"ni": (174, 196), "dr": (230, 118), "cn": (228, 268)}


def node():
    px, py = PATCH
    out = [("simms", x, v) for x in SIMMS for v in SIMM_V]
    out += [("so", px + 8.3, py + 13.8, SO20, "h"), ("so", px + 17.9, py + 77, SO24, "h"), ("so", px + 7.8, py + 95.5, SO20, "h"), ("dip", px + 21.6, py + 40.8)]  # fmt: skip
    out += [("tant", px + 31.8, py + y, "pale", "v") for y in (6, 26, 46, 65.6, 85.3)]
    out += [("tant", px + 4.6, py + 68.3, "pale", "v")]
    out += [("sparc", x, v, s, n) for x, v, s, n in SPARC] + [("cache", 32, v) for v in (236, 262)]
    out += [("vector", x, v) for x, v in VECTOR]
    out += [("ni", *NET["ni"]), ("router", *NET["dr"]), ("plccs", *NET["cn"], False)]
    out += [("so", 245, v, SO20, "h") for v in (24, 40, 56, 72, 164, 180, 212, 228, 244, 296, 312, 328, 344, 360)]
    out += [("so", 214, v, SO20, "h") for v in (24, 40, 56, 180, 212, 312, 328, 344, 360)]
    out += [("so", x, 40, SO20, "v") for x in (84, 100, 116, 132)] + [("so", x, 350, SO20, "v") for x in (84, 100, 116, 132)]  # fmt: skip
    out += [("can", 32, 292), ("plccs", 32, 318, True), ("led", 9, 340), ("tant", 70, 100, "pale"), ("tant", 84, 100, "pale"), ("tant", 70, 112, "pale"), ("tant", 84, 112, "pale"), ("tant", 70, 285, "pale"), ("tant", 84, 285, "pale")]  # fmt: skip
    return out


def control_half():
    out = [("router", 110, 108), ("plccs", 40, 60, True), ("plccs", 40, 84, True), ("plccs", 64, 60, True), ("plccs", 64, 84, True), ("can", 42, 124), ("led", 9, 150)]  # fmt: skip
    out += [("so", 244, v, SO20, "h") for v in range(28, 200, 16)] + [("so", 218, v, SO20, "h") for v in range(28, 200, 16)]  # fmt: skip
    out += [("so", x, v, SO24, "v") for x in (160, 176, 192) for v in (50, 72, 94, 116, 138, 160)]
    out += [("tant", x, 180, "tantal") for x in (40, 56, 72, 88, 104)] + [("so", 40 + 20 * i, 156, SO20, "h") for i in range(4)]  # fmt: skip
    return out


ITEMS = {"clk": clock_buffer(), "dn": clock_network(), "dr": router(), "cn": control(), "pn": node(), "cnh": control_half()}  # fmt: skip


def rows():
    """Rows of resistors and small capacitors: board -> (u, v, count, step in u, step in v, stands upright?, colour)."""
    g = [(u * GU, v * GV, n, du * GU, dv * GV, up, c) for u, v, n, du, dv, up, c in (
        (10, 40, 5, 6.5, 0, True, "r"), (105, 98, 26, 0, 7.4, False, "r"), (158, 196, 13, 0, 7.6, False, "r"), (158, 40, 14, 6, 0, True, "r"), (158, 60, 14, 6, 0, True, "r"), (158, 73, 5, 6, 0, True, "r"),
        (120, 187, 6, 6.4, 0, True, "r"), (120, 216, 6, 6.4, 0, True, "r"), (120, 266, 6, 6.4, 0, True, "r"), (120, 294, 6, 6.4, 0, True, "r"), (226, 280, 13, 0, 4.6, False, "r"),
        (102, 337, 11, 6.2, 0, True, "r"), (102, 357, 11, 6.2, 0, True, "r"), (102, 368, 11, 6.2, 0, True, "r"), (102, 389, 11, 6.2, 0, True, "r"), (150, 303, 4, 6.2, 0, True, "r"), (150, 325, 4, 6.2, 0, True, "r"),
        (188, 303, 5, 6.4, 0, True, "c"), (188, 326, 5, 6.4, 0, True, "c"), (188, 349, 5, 6.4, 0, True, "c"), (188, 373, 5, 6.4, 0, True, "c"), (225, 382, 5, 0, 4.6, False, "r"), (223, 405, 5, 0, 4.6, False, "r"),
        (72, 405, 9, 8, 0, True, "b"), (72, 427, 5, 8, 0, True, "c"), (76, 446, 9, 9, 0, True, "b"), (80, 458, 7, 9, 0, True, "c"), (10, 262, 6, 9, 0, True, "c"), (60, 250, 4, 7, 0, True, "r"), (10, 136, 9, 9, 0, True, "c"), (10, 166, 9, 9, 0, True, "c"),
    )]  # fmt: skip
    d = [(u * GU, v * GV, n, du * GU, dv * GV, up, c) for u, v, n, du, dv, up, c in (
        *((194, v, 5, 5.6, 0, True, "r") for v in (65, 93, 120, 129, 160, 184, 216, 246)), *((120, v, 6, 6, 0, True, "r") for v in (236, 291, 316, 355, 397, 422)), (34, 100, 18, 0, 5.2, False, "r"),
        (104, 40, 4, 12, 0, False, "o"), (15, 36, 7, 7, 0, True, "r"), (15, 60, 5, 8, 0, True, "c"), (60, 70, 6, 7, 0, True, "o"), (12, 345, 4, 7, 0, True, "c"), (70, 300, 3, 6, 0, True, "r"), (160, 295, 6, 7, 0, True, "r"),
        (160, 345, 5, 7, 0, True, "r"), (160, 422, 8, 7, 0, True, "r"), (160, 449, 8, 7, 0, True, "r"), (12, 397, 8, 8, 0, True, "c"), (66, 422, 5, 7, 0, True, "r"),
    )]  # fmt: skip
    r = [(u, v, 13, 0, 5.4, False, c) for u, c in ((24, "o"), (31, "r"), (38, "o"), (46, "r"), (54, "r")) for v in (62, 246)]  # fmt: skip
    r += [(72, v, 12, 5, 0, True, "r") for v in (68, 74, 146, 152, 250, 256, 328, 334)] + [(66, v, 4, 0, 14, False, "o") for v in (164, 206)]  # fmt: skip
    c = [(9, 66, 10, 0, 2.9, False, "r"), (9, 150, 14, 0, 3.2, False, "r"), (9, 268, 6, 0, 7, False, "o"), (17, 270, 5, 0, 8, False, "r")]  # fmt: skip
    c += [(60, v, 12, 5, 0, True, "r") for v in (74, 150, 224, 300)] + [(108, 34 + 18 * i, 4, 0, 3, False, "r") for i in range(0, 18, 3)]  # fmt: skip
    x, y = PATCH
    n = [(x + 20.4, y + 1.8, 3, 0, 2.7, False, "r"), (x + 20.4, y + 19.7, 2, 0, 2.6, False, "r"), (x + 14.4, y + 33.5, 2, 0, 9.6, True, "r"), (x + 1.7, y + 53.2, 6, 2.6, 0, True, "r"), (x + 9.4, y + 63.3, 8, 2.5, 0, True, "r"),
         (x + 4.6, y + 80.5, 2, 2.5, 0, True, "r"), (x + 19.8, y + 90.4, 3, 2.4, 0, True, "r"), (x + 26.6, y + 33, 3, 0, 5.6, True, "c")]  # fmt: skip
    n += [(152, v, 10, 5, 0, True, "r") for v in (60, 124, 164, 228, 268, 332)] + [(10, v, 9, 5, 0, True, "c") for v in (56, 108, 162, 210)] + [(202, v, 8, 0, 3.4, False, "r") for v in (156, 190, 230, 290)]  # fmt: skip
    h = [(82, v, 11, 5.4, 0, True, "r") for v in (70, 76, 146)] + [(150, 34, 12, 4.4, 0, True, "r"), (150, 176, 12, 4.4, 0, True, "r"), (205, 30, 14, 0, 11, False, "c")]  # fmt: skip
    return {"clk": g, "dn": d, "dr": r, "cn": c, "pn": n, "cnh": h}


ROWS = rows()


def small(kind):
    return [(u + du * i, v + dv * i, up, c) for u, v, n, du, dv, up, c in ROWS[kind] for i in range(n)]


def foot(it):
    """Room a part takes: half its width and half its height."""
    k = it[0]
    if k in ("so", "sn"):
        a, b = it[3] / 2, 5.2 if k == "so" else 3.1
        return (a, b) if it[4] == "h" else (b, a)
    if k == "tant":
        return (2.3, 3.8) if it[-1] == "v" else (3.8, 2.3)
    if k == "sparc":
        return it[3] / 2, it[3] / 2
    if k == "chip":
        return it[3] / 2, it[4] / 2
    s = {"plccs": 8.8, "big": 16, "plcc": 6.4, "router": 30, "vector": 25, "ni": 22, "cache": 10.5, "pico": 10, "white": (5, 8.5), "can": (10.4, 6.6), "canv": (6.6, 10.4), "relay": (12, 6), "reg": (12, 5.4),
         "dip": (4.4, 15.6), "simms": (3, 57), "leds4": (7, 9), "toggle": (13, 7), "led": 3.5, "cc": (3.6, 3), "round": 4.2, "hole": 3, "clip": (4, 6), "dipsw": (5, 9)}[k]  # fmt: skip
    return s if isinstance(s, tuple) else (s, s)


def clashes():
    """Parts of a board that overlap, for a check by hand."""
    out = []
    for k, items in ITEMS.items():
        for i, a in enumerate(items):
            for b in items[:i]:
                (aw, ah), (bw, bh) = foot(a), foot(b)
                dx, dy = aw + bw - abs(a[1] - b[1]), ah + bh - abs(a[2] - b[2])
                if dx > 0.6 and dy > 0.6:
                    out.append((k, a[:3], b[:3], round(min(dx, dy), 1)))
    return out
