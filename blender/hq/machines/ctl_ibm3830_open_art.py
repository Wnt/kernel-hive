"""Printed matter that only the opened IBM 3830-2 needs: names of transformers, capacitors and heat sinks as in figures LOC 6 to LOC 10."""

from machines import ibm7094_ink as ink
from machines.ctl_ibm3830_art import FLAT, perforated, supply, tag
from machines.pcdu_ibm3037_open_art import pcb

TAGS = ("TA", "TB", "TC", "T4-A", "T5-B", "T6-C", "HS1", "HS2", "HS3", "C12", "C13", "C14", "C15")


def sheet(a):
    s = ink.Sheet("ctl_ibm3830_in", 2048, 1024, FLAT)
    s.feed()
    s.add("pcb", pcb(), 0.45)
    for n in ("PS3", "PS4", "PS5", "PS6", "PS7"):
        s.add(n, supply(n), 0.45, 0.2)
    s.feed()
    s.add("perforated", perforated(), 0.5)
    for n in TAGS:
        s.add("tag_" + n, tag(n, 24), 0.55)
    for i in range(1, 19):
        s.add(f"CP{i}", tag(f"CP{i}", 20, 8), 0.55)
    return {"in": s.save(a)}
