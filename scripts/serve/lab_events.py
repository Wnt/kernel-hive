"""What the machines do with each other: a fax, a printed page, a page of the old web, a
message to the chat partner. For the visitor counts (deeds.py).

Runs inside the operations service, which may read these logs. Each source is somebody
else's log, and of a line only this much goes on: when, which station, which of the four,
and how many. Texts, addresses and numbers dialled stay in the log they were in.

  kh-phone       the telephone exchange: a call, and a page the other end confirmed
  retronet-bot   the chat partner: a message that came to it (what it sends greets every
                 machine that signs on, and is nobody's deed)
  retronet-proxy the old web, in its own container: a page, without its pictures
  the printer    its list of jobs, asked for every PRINTER_SECS

The rows wait in memory until the web server fetches them (`since`). A restart loses
those of its seconds, and nothing older than the start is read.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import threading
import time
import urllib.request
from collections import deque
from pathlib import Path

import print_senders

PRINTER = "hpm477"
PRINTER_SECS = 10.0
EXCHANGE = Path(os.environ.get("OPS_EXCHANGE", "/data/kernel-hive/scripts/phone/exchange.json"))
BOT_ENVS = "/etc/retronet"
#: The journal of the container that has the proxy, seen from the host.
WEB_JOURNAL = Path(os.environ.get("OPS_WEB_JOURNAL", "/data/subvol-951-disk-0/var/log/journal"))
KEEP = 4000
#: T.30 "message confirmation": the page arrived. As the exchange logs a frame.
_CONFIRMED = re.compile(r"ff[01]38[cd]")
_WEB = re.compile(r'retronet-proxy (\S+) (\S+) - "(?:GET|POST) (\S+) [^"]*" 200 ')
#: Parts of a page, or a program's own traffic.
_PART = re.compile(r"\.(?:gif|jpe?g|png|xbm|bmp|ico|css|js|class|jar|cab|swf|wav|midi?|au|cb|pac|dat)$", re.I)
_OWN = re.compile(r"(?:^|\.)icq\.com$|(?:^|\.)mirabilis\.com$|^10\.")
_CHAT = re.compile(r"[\d-]+ [\d:,]+ retronet\.oscar INFO <- ([\w ]{2,20}): ")


class Phone:
    """The exchange's lines -> [(station, what, how many)]."""

    def __init__(self, exchange: dict):
        self._station = {m["name"]: m["station"] for m in exchange.get("modems", [])}
        #: They ring the exchange once and are passed on in as many calls as it takes, or in none.
        self._kept = {m["name"] for m in exchange.get("modems", []) if m.get("kind") in ("sound", "pages")}
        self._from_printer: set = set()

    def read(self, line: str) -> list[tuple[str, str, int]]:
        if not line.startswith("{") or not any(w in line for w in _PHONE_WORDS):
            return []
        try:
            row = json.loads(line)
        except ValueError:
            return []
        kind, what, name = row.get("kind"), row.get("what"), row.get("line")
        if kind == "printer-dialled":
            self._from_printer.add(row.get("rings"))
            return [(PRINTER, "fax", 1)]
        station = self._station.get(name) if isinstance(name, str) else None
        if station is None:
            return []
        if kind == "call-end":
            self._from_printer.discard(name)
        elif name in self._kept:
            if what == "dialled":
                return [(station, "fax", 1)]
            if what == "fax delivered":
                return [(station, "faxed", 1)]
        elif kind == "call":
            return [(station, "fax", 1)]
        elif what == "rx frame" and not row.get("bad") and _CONFIRMED.match(str(row.get("frame"))):
            return [(station, "faxed", 1)]
        elif what == "tx frames" and name in self._from_printer:
            n = sum(bool(_CONFIRMED.match(str(f))) for f in row.get("frames") or [])
            return [(PRINTER, "faxed", n)] if n else []
        return []


_PHONE_WORDS = ('"call', '"dialled"', '"printer-dialled"', '"rx frame"', '"tx frames"', '"fax delivered"')


class Web:
    def __init__(self, senders):
        self._senders = senders

    def read(self, line: str) -> list[tuple[str, str, int]]:
        got = _WEB.match(line)
        if not got:
            return []
        address, host, path = got.groups()
        if _PART.search(path.split("?")[0]) or _OWN.search(host.lower()):
            return []
        station = self._senders.station(address)
        return [(station, "web", 1)] if station else []


class Chat:
    """`personas` is screen name -> station."""

    def __init__(self, personas: dict[str, str]):
        self._station = personas

    def read(self, line: str) -> list[tuple[str, str, int]]:
        got = _CHAT.match(line)
        station = self._station.get(got.group(1)) if got else None
        return [(station, "chat", 1)] if station else []


def personas(directory: str = BOT_ENVS) -> dict[str, str]:
    """RN_BOT_PERSONAS of the bots' own settings: `98980:win98se,...`."""
    out: dict[str, str] = {}
    for path in sorted(Path(directory).glob("bot*.env")):
        for line in path.read_text(errors="replace").splitlines():
            if line.startswith("RN_BOT_PERSONAS="):
                pairs = (p.split(":", 1) for p in line.split("=", 1)[1].split(",") if ":" in p)
                out.update({name.strip(): station.strip() for name, station in pairs})
    return out


class Printer:
    """The printer's jobs. One is counted when it is done and has made a page."""

    def __init__(self, senders):
        self._senders = senders
        self._seen: set | None = None

    def read(self, doc: object) -> list[tuple[str, str, int]]:
        jobs = doc.get("jobs") if isinstance(doc, dict) else None
        if not isinstance(jobs, list):
            return []
        done = {}
        for job in jobs:
            if isinstance(job, dict) and job.get("state") == "done" and job.get("pages"):
                done[f"{job.get('opened')}#{job.get('id')}"] = job
        first, seen = self._seen is None, self._seen or set()
        self._seen = set(done)
        out = []
        for key, job in done.items():
            # A fax that came in was counted where it was sent.
            if first or key in seen or (job.get("log") or {}).get("app") == "Fax":
                continue
            station = self._senders.station(job.get("sender")) or PRINTER
            out += [(station, "print", 1), (station, "sheet", len(job["pages"]))]
        return out


class LabEvents:
    def __init__(self, printer_port, clock=time.time):
        self._port = printer_port  # () -> the printer's loopback port, or None
        self._clock = clock
        self._lock = threading.Lock()
        self._rows: deque = deque(maxlen=KEEP)
        self._seq = 0

    def add(self, found: list[tuple[str, str, int]]) -> None:
        with self._lock:
            for station, what, n in found:
                self._seq += 1
                self._rows.append([self._seq, int(self._clock()), station, what, n])

    def since(self, seq: int) -> list[list]:
        with self._lock:
            return [r for r in self._rows if r[0] > seq]

    def start(self) -> None:
        senders = print_senders.SENDERS
        logs = [
            ("chat", lambda: Chat(personas()), ["-u", "retronet-bot", "-u", "retronet-bot-aim"]),
            ("phone", lambda: Phone(json.loads(EXCHANGE.read_text())), ["-u", "kh-phone"]),
            ("web", lambda: Web(senders), ["-D", str(WEB_JOURNAL), "-u", "retronet-proxy"]),
        ]
        for name, reader, args in logs:
            threading.Thread(target=self._follow, args=(name, reader, args), daemon=True, name=f"lab-{name}").start()
        threading.Thread(target=self._printer, args=(Printer(senders),), daemon=True, name="lab-printer").start()

    def _follow(self, name: str, reader, args: list[str]) -> None:
        while True:
            try:
                read = reader().read
                cmd = ["journalctl", "-q", "-f", "-n", "0", "-o", "cat", *args]
                with subprocess.Popen(cmd, stdout=subprocess.PIPE, text=True, errors="replace") as log:
                    for line in log.stdout:
                        if found := read(line):
                            self.add(found)
                why = f"journalctl ended with {log.returncode}"
            except Exception as exc:  # noqa: BLE001 - one bad line must not end the rest
                why = f"{type(exc).__name__}: {exc}"
            sys.stderr.write(f"[ops] lab events, {name}: {why}\n")
            time.sleep(60.0)

    def _printer(self, printer: Printer) -> None:
        while True:
            time.sleep(PRINTER_SECS)
            try:
                if port := self._port():
                    with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/jobs", timeout=5) as answer:
                        self.add(printer.read(json.load(answer)))
            except (OSError, ValueError, TypeError, AttributeError):
                continue  # it is restarting: the next round asks again
