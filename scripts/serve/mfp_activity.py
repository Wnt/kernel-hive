"""GET /mfp/<station>/api/activity?since=<seq> — what the printer's mechanism is doing.

The physical-activity feed behind the hpm477 page's printer sounds
(spa/src/ui/device/hpm477/sound/). It is NOT a pass-through of the front end's
`/api/events` (that one is unrouted on purpose: it is the harness's debug log,
answers every event of the server's lifetime when asked for `since=0`, and has
no host time). It is a small, closed vocabulary of mechanism events with HOST
timestamps:

    {"seq": <latest>, "now": <host epoch s>, "events": [{"seq", "t", "kind", ...}]}

A call without `since` answers the cursor only (a page that opens mid-job does
not replay it), the same contract as /print-activity. `reset: true` says the
cursor the caller holds is not ours (the server restarted): start again.

WHERE THE EVENTS COME FROM (one `Tracker` per station, lazily started):

  * the engine model's log, `<unit>/live/run/eng.jsonl` (the emulator's DC
    controller peer: what the formatter firmware commanded and what the paper
    path did), tail-read every TICK seconds, at most READ_CAP bytes a tick, a
    bounded partial line, only the record kinds below parsed;
  * the front end's own `/api/state` every STATE_EVERY seconds, for the scanner
    (the feeder's sheet count is the ADF motor model's QOM `adf-sheets`; a scan
    the front end runs is `scan.state`).

The thread stops IDLE_STOP seconds after the last request, so nobody watching
costs nothing; events live in a ring of RING entries. Host time is the time the
record was read (the engine log is written in bursts), spread inside one burst
by the records' own virtual time (`vns`), never earlier than the previous read.

A richer emulator feed (a dedicated physical-activity event stream: motor
on/off, fuser heater, polygon, solenoids, fan) plugs in as another source of
the SAME vocabulary — `_engine_record` is the one place that maps a source
record to kinds. docs/guests/hpm477.md "Printer sounds" has the table.
"""

from __future__ import annotations

import collections
import json
import os
import re
import threading
import time

#: vocabulary -> where it comes from (also the SPA's ActivityKind union).
KINDS = (
    "power-on",  # engine log {"dir": "start"}: the engine peer started (unit powered on)
    "power-off",  # engine log {"dir": "end"}
    "wake",  # formatter command 0x5029, the first of every job's set-up burst (meaning inferred)
    "reserve",  # page reserved in an engine slot
    "pick",  # print command accepted, sheet picked from the tray
    "top",  # the sheet reaches the drum: engine /TOP
    "image-end",  # the video (laser) data of a side ended
    "duplex",  # the sheet goes into the duplexer / is re-fed
    "deliver",  # the sheet left the printer into the output bin
    "release",  # the engine released the slot (paper path empty of that sheet)
    "jam",  # a jam was raised: the paper drive stops
    "jam-clear",
    "door",  # {"door", "open"} an engine door sensor changed
    "tray",  # {"tray", "out"} tray 2 pulled / inserted
    "adf-feed",  # the document feeder took a sheet (adf-sheets went down)
    "adf-load",  # documents were put into / taken out of the feeder
    "scan-start",  # {"source"} the front end started a scan
    "scan-end",
)

UNIT_ROOT = os.environ.get("MFP_UNIT_ROOT", "/var/lib")
TICK = 0.25
STATE_EVERY = 1.5
IDLE_STOP = 45.0
RING = 256
READ_CAP = 256 << 10
LINE_CAP = 64 << 10
TOP_AHEAD_MAX = 1.5  # seconds an engine /TOP may be dated after the read that saw it
FEED_MAX_STEP = 2  # sheets the ADF can feed between two state reads
_STATION = re.compile(r"[a-z0-9][a-z0-9-]{0,40}\Z")

# Substrings that make a line worth json-decoding (everything else — status
# reads, ACKs, the 0xac00 keep-alives — is skipped without parsing).
_WANT = (b'"dir": "page"', b'"dir": "jam"', b'"dir": "start"', b'"dir": "end"', b"5029 action")
_PAGE = {
    "reserved": "reserve",
    "side2-reserved": "reserve",
    "picked": "pick",
    "top": "top",
    "video-ended": "image-end",
    "duplexer": "duplex",
    "refeed": "duplex",
    "delivered": "deliver",
    "released": "release",
}
_JAM = {"jam-raised": "jam", "misprint-raised": "jam", "jam-cleared": "jam-clear"}


def eng_path(station: str) -> str:
    return os.path.join(UNIT_ROOT, f"kh-{station}", "unit", "live", "run", "eng.jsonl")


def _engine_record(r: dict) -> list[tuple[str, dict, int | None]]:
    """One engine-log record -> [(kind, fields, vns)]. The only mapping from the source to the vocabulary."""
    d, ev = r.get("dir"), r.get("event")
    vns = r.get("vns") if type(r.get("vns")) is int else None
    slot = {"slot": r["slot"]} if type(r.get("slot")) is int else {}
    if d == "start":
        return [("power-on", {}, None)]
    if d == "end":
        return [("power-off", {}, None)]
    if d == "fmt>eng":
        cmds = r.get("cmd") if isinstance(r.get("cmd"), list) else []
        if any(isinstance(c, str) and c.startswith("5029 ") for c in cmds):
            return [("wake", {}, None)]
        return []
    if d == "page" and ev in _PAGE:
        f = dict(slot)
        if ev == "delivered" and type(r.get("sides")) is int:
            f["sides"] = r["sides"]
        if ev == "top" and vns is not None and type(r.get("top_at")) is int and r["top_at"] > vns:
            # Logged at the pick with the time the sheet WILL reach the drum: date it ahead.
            f["_ahead"] = min(TOP_AHEAD_MAX, (r["top_at"] - vns) / 1e9)
        return [(_PAGE[ev], f, vns)]
    if d == "jam":
        if ev in ("door-open", "door-closed") and isinstance(r.get("door"), str):
            return [("door", {"door": r["door"][:20], "open": ev == "door-open"}, vns)]
        if ev in ("tray-pulled", "tray-inserted"):
            return [("tray", {"tray": 2, "out": ev == "tray-pulled"}, vns)]
        if ev in _JAM:
            return [(_JAM[ev], {}, vns)]
    return []


def scanner_events(prev: dict | None, state: dict) -> list[tuple[str, dict]]:
    """Two /api/state snapshots -> scanner events (pure)."""
    out: list[tuple[str, dict]] = []
    if not isinstance(state, dict):
        return out
    feeder = (state.get("scanner") or {}).get("feeder") or {}
    scan = state.get("scan") or {}
    sheets = feeder.get("sheets") if type(feeder.get("sheets")) is int else None
    running = scan.get("state") == "running"
    if prev is not None:
        was = prev.get("sheets")
        if sheets is not None and was is not None and sheets != was:
            # The feeder takes a sheet every few seconds; a bigger drop is a visitor taking the documents out.
            if 0 < was - sheets <= FEED_MAX_STEP:
                out += [("adf-feed", {})] * (was - sheets)
            else:
                out.append(("adf-load", {"sheets": sheets}))
        if running and not prev.get("running"):
            src = scan.get("source") if scan.get("source") in ("glass", "feeder") else "glass"
            out.append(("scan-start", {"source": src}))
        if prev.get("running") and not running:
            out.append(("scan-end", {}))
    elif running:
        src = scan.get("source") if scan.get("source") in ("glass", "feeder") else "glass"
        out.append(("scan-start", {"source": src}))
    return out


class Tracker:
    """The feed of one station. `fetch_state()` -> the front end's /api/state dict or None."""

    def __init__(self, station, fetch_state, path=None, clock=time.time, start_thread=True):
        self.station = station
        self.path = path or eng_path(station)
        self.fetch_state = fetch_state
        self.clock = clock
        self.ring: collections.deque = collections.deque(maxlen=RING)
        self.seq = 0
        self.lock = threading.Lock()
        self.last_ask = clock()
        self.f = None
        self.ino = None
        self.buf = b""
        self.last_read = clock()
        self.last_vns = None
        self.scan_prev = None
        self.state_at = 0.0
        self.thread = None
        self.start_thread = start_thread

    # -- the source side ---------------------------------------------------------------------
    def _add(self, kind, fields, t):
        self.seq += 1
        self.ring.append(dict(fields, seq=self.seq, t=round(t, 3), kind=kind))

    def _open(self, at_end):
        try:
            f = open(self.path, "rb")  # noqa: SIM115 - held open across ticks
        except OSError:
            return False
        if self.f:
            self.f.close()
        self.f, self.ino, self.buf = f, os.fstat(f.fileno()).st_ino, b""
        if at_end:
            f.seek(0, os.SEEK_END)
        return True

    def read_engine(self):
        """Read what the engine log gained since the last tick; stamp it with host time."""
        now = self.clock()
        try:
            ino = os.stat(self.path).st_ino
        except OSError:
            ino = None
        if self.f is None:
            if not self._open(at_end=True):
                return
        elif ino is not None and ino != self.ino:
            self._read_lines(now)  # the end of the old run's file
            self._open(at_end=False)  # a new engine run: from its start
        self._read_lines(now)
        self.last_read = now

    def _read_lines(self, now):
        data = self.f.read(READ_CAP + 1)
        if not data:
            return
        if len(data) > READ_CAP:  # far behind (a boot burst): drop the backlog, keep up
            self.f.seek(0, os.SEEK_END)
            self.buf = b""
            return
        data = self.buf + data
        end = data.rfind(b"\n") + 1
        self.buf = data[end:][-LINE_CAP:]
        found = []
        for ln in data[:end].split(b"\n"):
            if not any(w in ln for w in _WANT):
                continue
            try:
                r = json.loads(ln)
            except ValueError:
                continue
            if isinstance(r, dict):
                found += _engine_record(r)
        if not found:
            return
        # Host time: the read time, spread back over the burst by the records' own vns.
        last_vns = max((v for _, _, v in found if v is not None), default=None)
        with self.lock:
            for kind, fields, vns in found:
                t = now
                if vns is not None and last_vns is not None:
                    t = max(self.last_read, now - (last_vns - vns) / 1e9)
                self._add(kind, fields, t + fields.pop("_ahead", 0.0))

    def read_state(self):
        now = self.clock()
        if now - self.state_at < STATE_EVERY:
            return
        self.state_at = now
        st = self.fetch_state()
        if not isinstance(st, dict):
            return
        evs = scanner_events(self.scan_prev, st)
        feeder = (st.get("scanner") or {}).get("feeder") or {}
        self.scan_prev = {
            "sheets": feeder.get("sheets") if type(feeder.get("sheets")) is int else None,
            "running": (st.get("scan") or {}).get("state") == "running",
        }
        with self.lock:
            for kind, fields in evs:
                self._add(kind, fields, now)

    def tick(self):
        try:
            self.read_engine()
        except OSError:
            self.f = None
        self.read_state()

    def _run(self):
        while self.clock() - self.last_ask < IDLE_STOP:
            self.tick()
            time.sleep(TICK)
        with self.lock:
            self.thread = None
            if self.f:
                self.f.close()
            self.f = None  # the next start reads from the end again

    def close(self):
        if self.f:
            self.f.close()
        self.f = None

    # -- the caller side ---------------------------------------------------------------------
    def ask(self, since):
        with self.lock:
            self.last_ask = self.clock()
            if self.thread is None and self.start_thread:
                self.scan_prev = None
                self.thread = threading.Thread(target=self._run, name=f"mfp-activity-{self.station}", daemon=True)
                self.thread.start()
            out = {"seq": self.seq, "now": round(self.clock(), 3), "events": []}
            if since is None:
                return out
            if since > self.seq:
                out["reset"] = True
                return out
            out["events"] = [e for e in self.ring if e["seq"] > since]
            return out


_TRACKERS: dict = {}
_TRACKERS_LOCK = threading.Lock()


def tracker(station, fetch_state):
    with _TRACKERS_LOCK:
        t = _TRACKERS.get(station)
        if t is None:
            t = _TRACKERS[station] = Tracker(station, fetch_state)
        return t


def parse_since(query: str):
    """`since=<seq>` from a raw query string -> (int | None, error | None)."""
    for part in (query or "").split("&"):
        k, _, v = part.partition("=")
        if k == "since":
            if not v.isdigit() or len(v) > 12:
                return None, "since must be a sequence number"
            return int(v), None
    return None, None
