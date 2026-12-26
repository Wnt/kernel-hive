"""Cuts a mainframe printer's paper where the operator burst it: at JES2's separator pages.

JES2 prints a page with the job's name in large letters before and after each job. At its foot is
one line, four times over, which says what it is:

    ****A  START  JOB    1  PRIMFORG  Eratosthenes Sieve    ROOM  ...  START  A****
    ****A   END   JOB    1  PRIMFORG  Eratosthenes Sieve    ROOM  ...   END   A****

JOB is a job, TSU a terminal user's session, STC a task the system started for itself.
"""

from __future__ import annotations

import re

_END = re.compile(rb"(?:^\*{4}. {1,8}END {1,8}(JOB|STC|TSU) {1,8}(\d{1,5}) {1,4}(\S{1,8}) [^\n]{0,200}\n){4}", re.M)
_NO_NAME = re.compile(r"[^A-Z0-9$%@]")


def cut(data: bytes, skip: str = "") -> tuple[list[tuple[str, bytes]], bytes]:
    """The whole jobs in `data` as (name, paper), and what has come of the next one. Those of the
    kinds in `skip` are left out, as is one whose beginning was not seen."""
    jobs, at = [], 0
    for end in _END.finditer(data):
        kind, number, name = (part.decode("latin-1") for part in end.groups())
        paper, at = data[at : end.end()], end.end()
        begins = rb"^\*{4}. {1,8}START {1,8}%b {1,8}%b " % (end[1], number.encode())
        if kind not in skip.split() and re.search(begins, paper, re.M):
            jobs.append((_NO_NAME.sub("$", name) or "JOB", paper.lstrip(b"\r\n\f") + b"\f"))
    return jobs, data[at:]
