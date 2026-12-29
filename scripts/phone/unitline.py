"""The printer's phone line, as the exchange drives it."""

from __future__ import annotations

import json
import time

FAXSPI = "/machine/faxspi"


def log(kind: str, /, **kw) -> None:
    print(json.dumps({"t": round(time.time(), 3), "kind": kind, **kw}, default=str), flush=True)


class UnitError(Exception):
    """The printer's supervisor refused a request, or did not answer it."""


class UnitLine:
    """The printer's phone line, through its supervisor's control socket."""

    def __init__(self, cfg: dict, dial) -> None:
        self.number = cfg["number"]
        self.station = cfg["station"]
        self.dial = dial
        self.cord = cfg.get("cord", False)
        self.margin = int(cfg.get("margin_ms", 40)) * 1_000_000
        self.last_seq = -1
        self.vt = 0

    def ctl(self, **req):
        """One request, one connection, one JSON line each way."""
        with self.dial("unit") as s:
            s.settimeout(15.0)
            s.sendall(json.dumps(req).encode() + b"\n")
            with s.makefile("rb") as f:
                line = f.readline()
        if not line:
            raise UnitError("no answer from the printer")
        answer = json.loads(line)
        if not answer.get("ok"):
            raise UnitError(answer.get("error"))
        return answer["result"]

    def qom(self, prop: str, value=None):
        req = {"cmd": "qom", "path": FAXSPI, "property": prop}
        if value is not None:
            req["value"] = value
        return self.ctl(**req)

    def clock(self) -> int:
        self.vt = int(self.ctl(cmd="vclock")["vclock_ns"])
        return self.vt

    def events(self) -> list[tuple[int, str]]:
        out, last = [], None
        for ln in (self.qom("events") or "").splitlines():
            seq, t, text = ln.split(" ", 2)
            last = int(seq)
            if last > self.last_seq:
                out.append((int(t), text))
        if last is not None:
            self.last_seq = max(self.last_seq, last)
            self.qom("events", f"ack {last}")
        return out

    def take_tx_data(self) -> bytes:
        h = self.qom("tx-data")
        if not h:
            return b""
        data = bytes.fromhex(h)
        self.qom("tx-data", f"drop {len(data)}")
        return data

    def command(self, timed: str) -> None:
        """'at=NS TEXT', never in the unit's past (its clock runs while we talk)."""
        at, text = timed.split(" ", 1)
        t = max(int(at[3:]), self.clock() + self.margin)
        for k in range(5):
            try:
                self.qom("line", f"at={t} {text}")
                return
            except UnitError as e:
                if "in the past" not in str(e):
                    raise
                t = self.clock() + self.margin * (2 << k)
        log("line-late", cmd=text[:80])
