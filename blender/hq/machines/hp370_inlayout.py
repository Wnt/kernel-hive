"""Where things sit inside the HP 9000 Model 370: its four boards, read off square photos of the same boards (hp370.sources.md, "Inside").

Every place is a pixel of its photo. A row is "y | x0 x1 text/second line; ..." with the ends of the chips' bodies; a letter before the
row's numbers names another kind of part: y yellow resistor pack, w chip with a blank white label, e empty places are left out.
`Board.put` turns pixels into the board's own millimetres: origin at its rear edge, in the middle of its width.
"""

from dataclasses import dataclass

SLOT = {"interface": 105.5, "cpu": 75.5, "ram": 45.5, "video": 15.5}  # top of each board above the foot of the computer
MIDDLE = 52.0  # x of the middle of the boards
REAR = 181.0  # y of their rear edges
MATE = -109.0  # y where their front connectors meet the motherboard's
WALL = -127.0  # sheet that carries the fans
PCB = (-119.6, -118.0)  # motherboard
SIDE = 157.6  # inner face of the side wall with the card guides
AFT = ((0, 1, 0), (-1, 0, 0), (0, 0, 1))  # photo with the rear at its right
FORE = ((0, -1, 0), (1, 0, 0), (0, 0, 1))  # photo with the rear at its left


@dataclass
class Board:
    name: str
    k: float  # pixels a millimetre
    rear: float  # column of the rear edge
    mid: float  # row of the middle
    rows: tuple  # its axes in the machine
    outline: tuple  # pixels
    chips: str
    caps: str  # colour of the small capacitors between the chips
    upside: bool  # the print on the chips reads from the other side

    def put(self, x, y):
        return (x - self.rear) / self.k, (self.mid - y) / self.k

    def field(self, x0, y0, x1, y1):
        (a, b), (c, d) = self.put(x0, y1), self.put(x1, y0)
        return (a + c) / 2, (b + d) / 2, c - a, d - b

    def edge(self):
        return [self.put(*q) for q in self.outline]

    def box(self):
        xs, ys = zip(*self.edge(), strict=True)
        return min(xs), min(ys), max(xs), max(ys)

    def table(self):
        """(kind, x, y, length, lines of print) of every chip in a row."""
        out = []
        for line in self.chips.strip().splitlines():
            row, _, rest = line.partition("|")
            for item in rest.split(";"):
                kind = "chip"
                item = item.strip()
                if item[0] in "yw":
                    kind, item = {"y": "pack", "w": "blank"}[item[0]], item[1:]
                a, b, *text = item.split(None, 2)
                x, y = self.put((int(a) + int(b)) / 2, int(row))
                out.append((kind, x, y, (int(b) - int(a)) / self.k, text[0].split("/") if text else []))
        return out

    def gaps(self):
        """Places of the small capacitors: between two neighbours of a row, as on the boards."""
        rows = {}
        for _, x, y, w, _ in self.table():
            rows.setdefault(y, []).append((x - w / 2, x + w / 2))
        out = []
        for y, ends in rows.items():
            ends.sort()
            for (_, a), (b, _) in zip(ends, ends[1:], strict=False):
                if 3.0 < b - a < 14.5:
                    out.append(((a + b) / 2, y))
        return out


CPU = Board("cpu", 6.1, 1845, 731, AFT,
            ((105, 1145), (125, 1145), (125, 100), (1845, 100), (1845, 288), (1738, 288), (1738, 910), (1812, 910), (1812, 1200), (1845, 1232), (1845, 1362), (105, 1362)),
            """
157|241 392 P8842/1820-3145;y421 549;582 762 TC55417P-20;797 978 TC55417P-20;1010 1165 74F569N
217|241 392 74F373N/1820-2700;427 540 SN74LS14BN/1820-1851;580 762 TC55417P-20;797 978 TC55417P-20;1010 1165 74F241N/1820-2699
279|241 392 74F373N/1820-2700;427 532 SN74ALS1035N/1820-3437;580 762 TC55417P-20;797 978 TC55417P-20;1013 1162 TIBPAL16R4-10CN
341|241 385 SN74ALS245AN/1820-3121;422 532 74F164N;580 762 TC55417P-20;797 978 TC55417P-20;1013 1162 TIBPAL16R4-10CN
402|241 385 SN74ALS245AN/1820-3121;427 575 1820-2724;621 734 74F30N;800 945 1820-4795;1013 1162;1383 1535 1820-2724
463|236 392 74F373N/1820-2700;427 573 TIBPAL16L8-25CN;621 734 74F11N/1820-2686;795 905 74F64N/1820-2676;1013 1162;1203 1315;1352 1535 TIBPAL20R4-15CNT
525|241 390 P8842/1820-3145;427 570 SN74AS574N/1820-4318;626 741;795 905 74F10N/1820-2687;1013 1162;1196 1307 SN74AS1000AN;1383 1535 1820-2724
585|y236 362;w427 570;626 741;795 905 74F64N/1820-2676;1013 1162;1196 1307 74F04N/1820-2506;1383 1535 1820-2724
648|234 345 1820-2657;390 577 TIBPAL20R4-15CNT;621 734 74F00N/1820-2684;793 950 1820-2887;1010 1165 1820-2887;1196 1307 74F10N/1820-2687;1383 1535 1820-2724
709|234 345 SN74ALS10AN/1820-2775;390 577 TIBPAL20R6-15CNT;626 741;793 950 1820-2887;1008 1120 SN74AS1000AN;1196 1307 74F74N/1820-2691;1350 1535 SN74AS646NT
771|231 345 1820-2656;421 575 1820-3783;621 734 1820-2635;797 942 TIBPAL16L8-10CN;1000 1160 MK41H80N-20;1200 1347 TIBPAL16R4-15CN;1385 1535 1820-2724
832|231 345 1820-2635;427 540 SN74LS590N/1820-3144;621 734 74F260N;797 910;1000 1160 MK41H80N-20;1203 1315;1350 1535 SN74AS646NT
894|241 385 SN74ALS245AN/1820-3121;422 540 74F74N/1820-2691;621 734 1820-2888;797 910 74F20N/1820-2689;1000 1160 MK41H80N-20;1196 1307 74F51N;1350 1535 SN74AS646NT
956|241 387 SN74ALS245AN/1820-3121;422 540 74F51N;621 734 SN74ALS10AN/1820-2775;795 905 74F00N/1820-2684;1000 1160 MK41H80N-20;1196 1307 74F30N;1350 1535 SN74AS646NT
1019|234 392 74F373N/1820-2700;422 540;626 741;800 912 74F283N;993 1105 SN74ALS04BN;y1194 1325;1352 1540 74F543N
1080|236 390 P8842/1820-3145;427 540 74F283N;629 741 74F283N;797 905 1820-2881;998 1112;1196 1307 SN74ALS1004N/1820-3633;1350 1540 74F543N
1141|234 388 PC74HCT273P;425 538 1820-3466;595 741 SN74ALS576AN/1820-2882;793 948 PC74HCT273P;977 1167 74F543N;1203 1315;1350 1540 74F543N
""", "teal", False)  # fmt: skip

DRAM = ";".join(f"{a} {b} TC511001P-10" for a, b in ((582, 714), (752, 885), (1077, 1210), (1247, 1380)))
RAM = Board("ram", 6.1, 65, 741.5, FORE,
            ((80, 108), (1797, 108), (1797, 1375), (82, 1375), (82, 1168), (172, 1168), (172, 575), (158, 553), (65, 553), (65, 270)),
            f"""
158|{DRAM};922 1042;1567 1717 SN74ALS273N/1820-3318
220|{DRAM};922 1042;y255 382;1560 1716 74F373N/1820-2700
281|{DRAM};922 1042;230 375 PAL16L8A-2CN;400 513 SN74LS502/1820-3167
342|{DRAM};y918 1045;240 350 74F51N;360 522 74F373N/1820-2700
402|{DRAM};y918 1045;268 380 74F74N/1820-2691;408 522 SN74AS1000AN
463|{DRAM};y918 1045;y421 550;1413 1523 74F51N;1555 1703
525|{DRAM};922 1042;436 548
586|{DRAM};922 1042
648|{DRAM};922 1042
310|1413 1570 74F373N/1820-2700;1585 1735
388|1410 1523 74F52N/1820-2690;1550 1705 74F373N/1820-2700
483|268 382
505|104 220
545|1413 1527;1550 1705 74F373N/1820-2700
560|268 382
605|436 548
620|1413 1527 SN74AS1004AN;1550 1705 74F373N/1820-2700
636|257 408
665|436 548
693|257 408 SN74AS373N/1820-3542;1413 1527 SN74AS20N;1560 1703 SN74ALS533N
742|436 550 SN74AS1004AN
757|280 395 SN74AS1004AN
772|1247 1394 TIBPAL16R6-15CN;1434 1583;1600 1710 SN74AS1004AN
803|444 590 TIBPAL16L8-15CN
817|255 405 1820-3378
852|627 778;806 922 74F11N/1820-2688;950 1060 74F51N;1197 1308 SN74AS1000AN;1320 1432 SN74AS02N;1463 1573 SN74AS1004AN;1600 1710 SN74AS1004AN
862|444 590 TIBPAL16R6-15CN
878|255 405 SN74AS373N/1820-3542
925|450 563 SN74AS1000AN;597 743 TIBPAL16R8-15CN;785 898;933 1045 74F51N;1080 1193 74F175N;1229 1340 SN74AS1000AN;1373 1520 TIBPAL16L8-15CN;1556 1707 1820-3378
940|255 405 1820-3378
1003|255 405 SN74AS373N/1820-3542;440 590;623 783 74F373N/1820-2700;793 903;930 1047;1072 1185 SN74AS1004AN;1204 1350 TIBPAL16L8-15CN;1390 1537 TIBPAL16L8-15CN;1556 1707 1820-3378
1065|255 405 1820-3378
1080|440 590;623 783 74F373N/1820-2700;793 903;933 1045 SN74AS1000AN;1072 1185 SN74AS1000AN;1203 1352 74F245;1383 1541 74F373N/1820-2700;1555 1715 74F373N/1820-2700
1130|255 405 SN74AS373N/1820-3542
1160|440 590;623 783 74F373N/1820-2700;810 922;1170 1320 74F245;1352 1507 74F373N/1820-2700;1537 1700 74F373N/1820-2700
1193|295 405 74F126N
1220|117 230
1237|440 590;623 783 74F373N/1820-2700;806 920;955 1102;1135 1247 SN74AS02N;1463 1575 SN74AS1004AN
1253|285 395 74F175N
1315|288 405;482 595 SN74AS1000AN;623 783 74F373N/1820-2700;814 962 TIBPAL16L8-15CN;1002 1113;1553 1664 74F125N
""", "glassred", True)  # fmt: skip

INTERFACE = Board("interface", 5.94, 135, 725, FORE, ((145, 108), (1820, 108), (1820, 1342), (145, 1342)), """
210|y1088 1212;1573 1710 TIBPAL16R6-25CN
268|924 1033 74LS393N/1820-2096;1066 1205 SN74ALS520N/1820-3416;1253 1363 SN74ALS74AN/1820-2488;1392 1533 SN74ALS520N/1820-3416;1571 1745 SN74ALS874BNT
326|924 1033 74LS393N/1820-2096;1060 1210 1820-3378;1253 1363 1820-2657;1390 1536 1820-3145;1560 1712 SN74ALS245AN/1820-3121
384|742 850 1820-3437;y922 1047;1060 1210 1820-3378;1253 1363 SN74AS32N;1390 1536 1820-3145;1560 1712 SN74ALS245AN/1820-3121
443|1060 1210 1820-3378;1253 1363 SN74ALS74AN/1820-2488;1392 1536 TIBPAL16R6-25CN;1560 1712 SN74ALS245AN/1820-3121
505|1060 1210 1820-3378;1253 1363 SN74ALS21AN;1432 1540 74F00N/1820-2684;1568 1716 1820-2024
566|706 815 SN74ALS257N/1820-3438;865 1015 1820-3378;1062 1210 1820-3145;y1240 1363;1433 1540 1820-2693;1573 1712 DM74ALS161BN
625|706 815 SN74ALS257N/1820-3438;1018 1168 1820-3378;1180 1290 74F08N/1820-2688;1452 1560 SN74AS30N
667|317 430 UA1488DC;437 550 UA1489ADC;560 673 UA1489ADC
683|706 815 SN74ALS257N/1820-3438;1018 1163 1820-3145;1215 1325 SN74ALS138N/1820-3100;1376 1527 1820-3145
745|706 815 SN74ALS257N/1820-3438;1023 1161 SN74ALS245AN;1247 1356 SN74S156N/1820-1427;1408 1513 SN74AS08N/1820-3730
757|493 605 SN76494N
803|y1058 1183;y1240 1363;1405 1515 SN74ALS08N/1820-2635;1560 1700 SN74ALS245AN/1820-3121
863|1247 1356 SN74ALS138N/1820-3100;1405 1515 1820-2634;1560 1700 SN74ALS245AN/1820-3121
924|248 364 SN74LS175N/1820-1195;y442 567;1253 1362 74F163N;1405 1515 SN74ALS21AN;1560 1700 SN74ALS245AN/1820-3121
983|250 364 RTC 58321A;414 565 1820-3145;1253 1362 1820-2657;y1403 1530;1560 1700 SN74ALS245AN/1820-3121
1045|y244 370;414 565 1820-3145;1240 1352 SN74ALS21AN;1396 1505 SN74ALS138N/1820-3100;1560 1700 SN74ALS245AN/1820-3121
1103|252 393 SN75160AN/1820-2485;457 568;1405 1515 SN74LS125AN/1820-1568;1558 1706 1820-2024
1165|250 413;w462 590;1405 1515 SN74ALS11AN;1558 1706 1820-2024
1225|1397 1507 SN74S156N/1820-1427;1562 1700 SN74ALS245AN/1820-3121
1285|1405 1515 SN74LS125AN/1820-1568;1562 1700 SN74ALS245AN/1820-3121
""", "teal", True)  # fmt: skip

VIDEO = Board("video", 5.55, 1735, 754, AFT, ((133, 178), (1728, 178), (1728, 1330), (105, 1330), (105, 1130), (165, 1130), (165, 830), (122, 750), (133, 740)), """
225|815 913 SN74AS74N/1820-3493;935 1036 MC74F175N;1069 1170 SN74AS74N/1820-3493;1203 1335 SN74ALS1804AN;1366 1473 74F86N
282|224 356 1820-3145;383 512;553 683 1820-3378;720 880 PALC22V10-25PC;1127 1227 SN74ALS04BN;1328 1430 MC74F175N
291|1503 1605 SN74ALS257N/1820-3438
336|208 360 1820-3145;383 512;553 683;720 850;905 1067 PALC22V10-25PC;1103 1265 PALC22V10-25PC;1303 1435 SN74ALS1804AN
348|1503 1605 SN74ALS257N/1820-3438
393|208 360 1820-3145;383 512;553 683;720 850;890 1020 SN74ALS1805AN;1064 1165 SN74ALS161BN;1205 1305 MC74F175N;1342 1442 SN74ALS04BN
404|1503 1605 SN74ALS257N/1820-3438
448|208 365 PALC22V10-25PC;410 540;793 925 SN74ALS240AN;961 1094 SN74AS374N;1134 1267 SN74AS373N;1318 1420 SN74ALS257N/1820-3438
460|1503 1605 SN74ALS257N/1820-3438
505|210 340 SN74ALS520N/1820-3416;377 512 MC74F244N
560|210 340 SN74ALS1804AN;377 512 MC74F244N
585|1503 1605 CA3096E
615|216 315 1820-2774
672|205 300 74F125N
725|192 297 SN74ALS161BN
783|192 297 SN74ALS161BN
840|190 320
896|190 320
953|190 320
1050|188 320
1110|188 320 SN74AS374N
1165|160 262 SN74ALS161BN
1220|188 320 SN74AS374N
880|1530 1630 SN74AS02N
935|1525 1628 MC10H101P
995|1523 1625 MC74F175N
1050|1493 1600 SN74ALS257N/1820-3438
1108|1493 1600 SN74ALS257N/1820-3438
1165|1493 1600 SN74ALS257N/1820-3438
1223|1493 1600 SN74ALS257N/1820-3438
1280|187 317 SN74ALS520N/1820-3416;357 477;630 762;803 937;1177 1312 SN74ALS1805AN;1350 1455 MC74F175N;1493 1600 SN74ALS257N/1820-3438
""", "amber", True)  # fmt: skip

BOARDS = {b.name: b for b in (CPU, RAM, INTERFACE, VIDEO)}

# large chips: board -> (x0, y0, x1, y1, kind, height, print); kinds: chip, brown (window), ceramic (gold lid), tin, blue (cans), pot (potted module)
LARGE = {
    "cpu": ((555, 1200, 780, 1290, "chip", 4.2, "MC6840P"), (823, 1200, 1043, 1290, "brown", 4.4, ""), (1088, 1200, 1308, 1290, "brown", 4.4, ""),
            (396, 1213, 515, 1290, "tin", 5.6, "KXO-CLS/250 KHz"), (1345, 1213, 1468, 1288, "tin", 5.6, ""), (1500, 1213, 1623, 1288, "tin", 5.6, "")),
    "ram": ((1067, 820, 1190, 878, "pot", 7.0, "DSP-539/1810-1055"), (944, 1128, 1067, 1187, "pot", 7.0, "DSP-540/1810-1054"), (142, 1263, 233, 1330, "blue", 5.6, "50.000 MHZ")),
    "interface": ((382, 540, 685, 628, "chip", 4.2, "1820-3623"), (686, 432, 1047, 523, "ceramic", 3.6, "AM7990DC"), (233, 800, 415, 887, "chip", 4.2, "1RD2-6001/SINGAPORE"),
                  (515, 793, 822, 885, "brown", 4.4, ""), (607, 917, 822, 1008, "chip", 4.2, "M5M5165P-12"), (607, 1023, 822, 1103, "chip", 4.2, "M5M5165P-12"),
                  (1000, 1100, 1362, 1182, "chip", 4.2, "1820-4153/CF60080N"), (1000, 1217, 1362, 1300, "chip", 4.2, "1820-4154/CF60081"), (305, 433, 490, 516, "pot", 9.5, "Reliability/2VP5U9"),
                  (310, 1222, 610, 1298, "chip", 4.2, ""), (663, 320, 737, 372, "tin", 5.2, ""), (1565, 637, 1685, 705, "tin", 5.6, "20.0 MHZ/1813-0285")),
    "video": ((555, 418, 755, 505, "brown", 4.4, ""), (1490, 190, 1600, 250, "tin", 5.6, "")),
}  # fmt: skip

# single things of the processor board
MPU, FPU = (1220, 137, 1430, 343), (1480, 150, 1648, 315)
HEADERS = ((1655, 930, 1705, 1255), (1750, 930, 1805, 1255))
# of the interface board
GATE = (968, 858, 1180, 1075)  # the interface chip on its green carrier
COIN = (767, 1218, 13.0)
DIN60 = (862, 628, 917, 1188)
POSTS = {
    "interface": ((888, 340), (270, 447), (267, 1250), (888, 1250)),
    "ram": ((436, 206), (1514, 206), (1522, 1320), (432, 1322)),
    "cpu": (),
    "video": ((1303, 997), (322, 1167), (222, 231), (1287, 283)),
}
# of the memory board
DIN_RAM = (660, 732, 1240, 795)
# of the video board
DIN_VIDEO = (258, 195, 780, 255)
BIG = (340, 585, 530, 775)
QUADS = tuple(
    (x0, 793, x1, 965) for x0, x1 in ((357, 530), (548, 717), (735, 905), (920, 1090), (1108, 1278), (1292, 1465))
)
DAC = (1500, 648, 1650, 847)
COOLER = (1600, 745, 13.4)
ZIP_W = 171


def zips():
    """The video memory: chips that stand on edge, in pairs. (left end, row)"""
    out = []
    for x in (548, 735, 920, 1106, 1290):
        out += [(x, y + d) for y in (540, 610, 680, 750) for d in (0, 28)]
    for x in (357, 545, 733, 920, 1106, 1290):
        out += [(x + (47 if x == 1290 and y == 990 else 0), y + d) for y in (990, 1062, 1132, 1204) for d in (0, 28)]
    return out


PACKS = ((788, 473, 925, 491), (788, 494, 925, 511), (958, 473, 1097, 491), (958, 494, 1097, 511), (1130, 473, 1267, 484), (1130, 487, 1267, 500),
         (321, 660, 333, 780), (347, 797, 359, 935), (385, 782, 525, 793), (975, 1251, 1113, 1262))  # fmt: skip
# DIP switches: board -> (x0, y0, x1, y1, ways, colour)
SWITCHES = {"cpu": (), "ram": ((118, 280, 180, 453, 10, "swred"),), "interface": ((958, 147, 1075, 207, 8, "swgrey"), (1263, 147, 1340, 207, 4, "swred"), (1398, 147, 1545, 207, 9, "swred")),
            "video": ((490, 1250, 615, 1305, 8, "swhite"),)}  # fmt: skip
# front and rear connectors: board -> (x0, y0, x1, y1, colour, print); the pins lie between it and the board
PLUGS = {
    "cpu": ((75, 130, 136, 705, "ivory", "ELCO 10 8457 096 002 025"), (58, 825, 118, 1145, "amp", "AMP 532544-1"), (1733, 315, 1795, 880, "ivory", "ELCO 10 8457 096 002 025")),
    "ram": ((1790, 318, 1850, 637, "amp", "AMP 532544-1"), (1786, 765, 1845, 1328, "amp", "AMP 532505-1"), (122, 578, 180, 1148, "amp", "AMP 532505-1")),
    "interface": ((1812, 320, 1875, 632, "amp", "AMP 532544-1"), (1805, 752, 1865, 1300, "ivory", "ELCO 10 8457 096 002 025")),
    "video": ((82, 200, 150, 712, "ivory", "ELCO 10 8457 096 002 037"), (65, 830, 130, 1128, "shell", "")),
}  # fmt: skip
# axial electrolytic capacitors and the like: (x, y, length, thickness in px, upright, colour)
CANS = {
    "cpu": ((272, 1252, 108, 42, False, "foil"),),
    "ram": ((316, 160, 74, 24, False, "foil"), (1449, 205, 78, 24, True, "foil"), (1705, 1262, 70, 24, True, "foil")),
    "interface": ((243, 668, 112, 26, True, "foil"), (1638, 738, 96, 34, False, "foil"), (524, 460, 66, 20, True, "olive"), (553, 460, 66, 20, True, "olive"), (930, 1243, 66, 22, True, "olive"), (1752, 712, 64, 20, True, "olive")),
    "video": ((257, 1005, 108, 44, False, "foil"), (1417, 497, 62, 22, False, "olive"), (1318, 488, 36, 12, False, "lime"), (1310, 507, 36, 12, False, "ink"), (1483, 658, 46, 16, True, "ink")),
}  # fmt: skip


def small(name):
    """Resistors in rows beside each other, by eye from the photos: (x, y, upright, colour)."""
    if name == "interface":
        out = [
            (x, 330, True, c)
            for x, c in zip(range(392, 450, 13), ("rblue", "beige", "rblue", "beige", "rblue"), strict=True)
        ]
        out += [(x, 338, True, "rblue") for x in range(512, 566, 13)] + [
            (x, 742, True, "rred" if i % 4 == 3 else "rblue") for i, x in enumerate(range(286, 470, 15))
        ]
        out += (
            [(x, 526, True, "rblue") for x in (242, 257, 273)]
            + [(x, 1165, True, "beige") for x in (630, 645, 661)]
            + [(x, 1272, True, "rblue") for x in (630, 645, 661)]
        )
        out += (
            [(x, 712, True, "beige") for x in (947, 963, 978)]
            + [(x, 1180, True, "beige") for x in (962, 977)]
            + [(1217, y, True, "beige") for y in (770, 850, 1030)]
        )
        return out + [(x, 700, True, "beige") for x in (1784, 1799)] + [(1640, y, False, "beige") for y in (606, 768)]
    if name == "video":
        out = (
            [(x, y, True, "beige") for x in (1467, 1481) for y in (293, 373, 448)]
            + [(x, 800, True, "beige") for x in (144, 158, 172)]
            + [(x, 1235, True, "beige") for x in (130, 145, 160)]
        )
        return (
            out
            + [(x, y, False, "beige") for x in (1515, 1590) for y in (517, 535, 551)]
            + [(x, 917, True, "beige") for x in (1486, 1500)]
        )
    if name == "cpu":
        return [
            (1273, 379, False, "rgreen"),
            (1562, 348, False, "beige"),
            (956, 540, True, "beige"),
            (366, 803, True, "rgreen"),
            (1604, 548, True, "rgreen"),
        ]
    return [
        (850, 692, False, "beige"),
        (1320, 692, False, "beige"),
        (533, 392, True, "rred"),
        (546, 392, True, "beige"),
        (235, 185, True, "rred"),
        (1746, 700, True, "rred"),
        (1761, 700, True, "rred"),
        (1776, 716, True, "beige"),
        (251, 1205, True, "rred"),
        (1625, 1240, True, "rred"),
    ]


# the memory board's upper storey: 98258B, seen from its own parts side; its size and rows are scaled from a photo in perspective
UPPER = (196.0, 262.0)
UPPER_Z = 13.0  # of its underside over the lower board
UPPER_AT = 131.0  # of its middle from the rear edge

# motherboard, x and z of the computer
MOTHER = ((-152, 8), (126, 8), (126, 124), (-152, 124))
FAN_L, FAN_S = (94.0, 65.0, 119.0, 32.0), (-101.0, 75.0, 80.0, 25.0)  # x, z, size, depth

STEPS = [
    "Loosen two thumbscrews and take the cover off the power supply", "Pull the plastic ring and draw out the power supply with the long rod of its switch", "Slide the top cover to the rear and lift it off",
    "Release the two side catches, tip the front panel forward and take it off", "Loosen two thumbscrews and slide out the interface board", "Take off the cover that joins the processor and memory boards",
    "Pull the coloured levers and slide out the processor board", "Slide out the memory board and lift its upper board off", "Slide out the video board",
    "Take out the two fans, undo four screws, draw the fan housing forward and take the motherboard off it",
]  # fmt: skip
