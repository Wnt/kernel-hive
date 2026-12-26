#!/usr/bin/env python3
"""The gallery's operations service: everything the serving process needs done
that takes more rights than answering a web request.

    kh-gallery-ops.service  ->  /run/kh-gallery-ops/ops.sock

The serving process (`osgallery-https-server.py`) runs as its own user and holds
no key, no guest and no station directory. What it needs done, it asks for here:

  * the walk-in pool: claim, release, freeze and end a visitor's clone;
  * a station's reset to its checkpoint, for the stations the manifest names, asked for
    or an hour after its last use (idle_reset.py);
  * a station's published certificate hash and signaling document;
  * stopping a station that is closed to everybody, and starting it again
    (station_access.py);
  * what the machines do with each other, counted from logs the serving process may not
    read (lab_events.py), and the museum's numbers on YouTube and GitHub, since that
    process may not call out (outside.py);
  * the deploy trigger, whose signing keys only this process reads.

`ops_protocol.py` is the whole vocabulary, and this process answers one user.
It decides nothing about visitors: who may have a machine, and for how long, is
the auth plane's business in the serving process.

The pool lives as long as this process. The unit restarts with the serving
process, so a restart of the gallery starts the walk-in plane afresh, as it
always has.
"""

from __future__ import annotations

import base64
import grp
import json
import os
import pwd
import re
import socket
import socketserver
import struct
import subprocess
import sys
import threading
import time
from collections import deque
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import deploy_hint  # noqa: E402
import idle_reset  # noqa: E402
import lab_events  # noqa: E402
import ops_protocol as wire  # noqa: E402
import outside  # noqa: E402
import probes  # noqa: E402
import station_docs  # noqa: E402
import tracing  # noqa: E402
from walkin import Broker, BrokerError  # noqa: E402

_HERE = Path(__file__).resolve().parent
SOCKET = Path(os.environ.get("OPS_SOCKET", "/run/kh-gallery-ops/ops.sock"))
CLIENT_USER = os.environ.get("OPS_CLIENT_USER", "kh-gallery")
SIGNAL_CONFIG = Path(os.environ.get("SIGNAL_CONFIG", str(_HERE / "tiles.json")))
RESET_SCRIPT = Path(os.environ.get("RESET_SCRIPT", str(_HERE / "reset-tile.sh")))
GOLDEN_MANIFEST = Path(os.environ.get("GOLDEN_MANIFEST", str(_HERE / "golden-manifest.json")))
WALKIN_REGISTRY = Path(os.environ.get("WALKIN_REGISTRY", "/data/kernel-hive/registry/walkin"))
WALKIN_REPO = Path(os.environ.get("WALKIN_REPO", "/data/kernel-hive"))
DEPLOY_KEYS = Path(os.environ.get("DEPLOY_KEYS", "/etc/kh"))
DEPLOY_WAKEUP = Path(os.environ.get("DEPLOY_WAKEUP", "/data/vms/streamhost/.kh-reconciler/wakeup"))
#: One file per station that is out of use. streamhost@.service does not start while
#: its own is there, whoever asks: a reset, a deploy or a boot of the host.
WITHDRAWN = Path(os.environ.get("OPS_WITHDRAWN", "/etc/osgallery/withdrawn"))
#: The address of the museum, by which its own videos are known (outside.py).
#: Every address of the museum, the main one first (hosts.py).
PUBLIC_HOSTS = tuple(h for h in os.environ.get("PUBLIC_HOSTS", "").split(",") if h)
RESET_TIMEOUT_SECS = 180
#: The serving process ticks at least every WALKIN_TICK_SECS (15). When it has
#: not for this long, the expiries are enforced from here.
QUIET_SECS = 60.0
READ_TIMEOUT_SECS = 10.0


def _say(message: str) -> None:
    sys.stderr.write(f"[ops] {message}\n")


class Telemetry:
    """Spans and branch counts made here, kept until the serving process, which
    owns the stores, collects them with its next tick."""

    def __init__(self):
        self._lock = threading.Lock()
        self._spans: deque = deque(maxlen=2000)
        self._counts: dict = {}

    def record(self, batch: dict) -> None:
        with self._lock:
            self._spans.extend(batch.get("spans", ()))

    def record_server(self, counts: dict) -> None:
        with self._lock:
            for name, count in counts.items():
                self._counts[name] = self._counts.get(name, 0) + count

    def take(self) -> dict:
        tracing.flush()
        probes.flush()
        with self._lock:
            out = {"spans": list(self._spans), "counts": self._counts}
            self._spans.clear()
            self._counts = {}
        return out


class Ops:
    """The answers. One instance; every method is called from many threads."""

    def __init__(self, broker_factory=None, hints=None):
        self._broker_factory = broker_factory or (lambda: Broker(WALKIN_REGISTRY, WALKIN_REPO))
        self.broker = None
        self.hints = hints
        self.telemetry = Telemetry()
        self._resets: set = set()
        self._resets_lock = threading.Lock()
        self._ticked = time.monotonic()
        self._token = os.urandom(8).hex()
        self.idle_reset = idle_reset.IdleReset(self._resettable, self.restore, self._runs, self._is_withdrawn)
        self.lab_events = lab_events.LabEvents(lambda: self._resettable().get(lab_events.PRINTER))
        self.outside = outside.Reader(PUBLIC_HOSTS)

    def bring_up(self) -> None:
        """Build the pool's broker, which first clears what an earlier process
        left behind: minutes, sometimes, so never on the accept path."""
        if not WALKIN_REGISTRY.is_dir():
            _say(f"no walk-in registry at {WALKIN_REGISTRY}: no pool")
            return
        self.broker = self._broker_factory()
        while True:
            time.sleep(QUIET_SECS / 4)
            if time.monotonic() - self._ticked < QUIET_SECS:
                continue
            try:
                self.broker.tick()
            except Exception as exc:  # noqa: BLE001 - the reaper must not die
                _say(f"tick: {type(exc).__name__}: {exc}")

    # -- dispatch ----------------------------------------------------------

    def answer(self, method: str, args):
        if method in wire.BROKER:
            args = wire.check(wire.BROKER[method], args)
            if self.broker is None:
                raise RuntimeError("the walk-in pool is still starting")
            if method == "tick":
                self._ticked = time.monotonic()
            return getattr(self.broker, method)(*args)
        fn = {
            "ready": self.ready,
            "get_access": self.get_access,
            "put_access": self.put_access,
            "restore": self.restore,
            "used": self.used,
            "signal_docs": self.signal_docs,
            "station_unit": self.station_unit,
            "units": self.units,
            "hint": self.hint,
            "deeds": self.deeds,
            "outside": self.outside.latest,
            "telemetry": self.telemetry.take,
        }.get(method)
        if fn is None:
            raise wire.BadCall("no such method")
        if not isinstance(args, list) or len(args) != fn.__code__.co_argcount - 1:
            raise wire.BadCall("wrong number of arguments")
        return fn(*args)

    def ready(self) -> str:
        """This process's own token once the pool answers, else empty."""
        return self._token if self.broker is not None else ""

    def get_access(self) -> str:
        return self.broker.access

    def put_access(self, access) -> None:
        if access not in wire.ACCESS:
            raise wire.BadCall("no such access position")
        self.broker.access = access

    def restore(self, osid) -> dict:
        wire.check((wire.TEXT,), [osid])
        if osid not in json.loads(GOLDEN_MANIFEST.read_text()).get("tiles", {}):
            raise wire.BadCall("not a station with a checkpoint")
        with self._resets_lock:
            if osid in self._resets:
                raise RuntimeError("a reset of that station is running")
            self._resets.add(osid)
        try:
            proc = subprocess.run(
                ["/bin/bash", str(RESET_SCRIPT), osid],
                capture_output=True,
                text=True,
                timeout=RESET_TIMEOUT_SECS,
                check=False,
            )
        except subprocess.TimeoutExpired:
            return {"rc": None, "detail": "timed out"}
        finally:
            with self._resets_lock:
                self._resets.discard(osid)
        return {"rc": proc.returncode, "detail": (proc.stdout or proc.stderr or "").strip()[-4000:]}

    def used(self, name) -> None:
        """Somebody used a machine by way of the web server: the printer's doors and trays."""
        wire.check((wire.TEXT,), [name])
        if name not in self._resettable():
            raise wire.BadCall("not a station with a checkpoint")
        self.idle_reset.used(name)

    def deeds(self, token, seq) -> dict:
        """The rows after `seq`, or all there are for a caller who knew an earlier process."""
        wire.check((wire.TEXT, wire.NUMBER), [token, seq])
        return {"token": self._token, "rows": self.lab_events.since(seq if token == self._token else 0)}

    @staticmethod
    def _resettable() -> dict:
        tiles = json.loads(SIGNAL_CONFIG.read_text())
        return {s: tiles.get(s, {}).get("mfpPort") for s in json.loads(GOLDEN_MANIFEST.read_text()).get("tiles", {})}

    @staticmethod
    def _runs(name: str) -> bool:
        return "ActiveState=active" in _systemctl("show", "-p", "ActiveState", f"streamhost@{name}.service")

    @staticmethod
    def _is_withdrawn(name: str) -> bool:
        return (WITHDRAWN / name).exists()

    def signal_docs(self, name) -> dict | None:
        """The published documents of a station or a clone, by its NAME: where
        they are is read here and never taken from the caller."""
        wire.check((wire.TEXT,), [name])
        row = json.loads(SIGNAL_CONFIG.read_text()).get(name)
        if row is None and self.broker is not None:
            row = self.broker.signal_entries().get(name)
        if not row:
            raise wire.BadCall("no such station")
        try:
            return station_docs.read(row["hashFile"])
        except (OSError, ValueError):
            return None

    def station_unit(self, name, act) -> None:
        """Stop a station and keep it stopped, let it start again, or restart it. Returns at once."""
        wire.check((wire.TEXT, wire.TEXT), [name, act])
        marker = WITHDRAWN / name
        if act not in ("stop", "start", "restart") or not _NAME.fullmatch(name):
            raise wire.BadCall("no such station, or no such act")
        if name not in json.loads(SIGNAL_CONFIG.read_text()) and not marker.exists():
            raise wire.BadCall("no such station")
        if act == "stop":
            WITHDRAWN.mkdir(mode=0o755, parents=True, exist_ok=True)
            marker.touch()
        else:
            marker.unlink(missing_ok=True)
        _systemctl(act, "--no-block", f"streamhost@{name}.service")
        _say(f"{name}: {act}, asked for at /admin/machines")

    def units(self) -> dict:
        """Station -> what systemd says of its unit: active, inactive, deactivating..."""
        out = _systemctl("list-units", "--all", "--plain", "--no-legend", "streamhost@*.service")
        rows = [line.split() for line in out.splitlines()]
        return {r[0][len("streamhost@") : -len(".service")]: r[2] for r in rows if len(r) > 2}

    def hint(self, raw, headers) -> dict:
        if self.hints is None or not isinstance(raw, str) or not isinstance(headers, dict):
            raise wire.BadCall("no hint")
        verdict = self.hints.verify(base64.b64decode(raw), {str(k): str(v)[:200] for k, v in headers.items()})
        return {"code": verdict.code, "reason": verdict.reason}


_NAME = re.compile(r"[a-z0-9][a-z0-9-]*")


def _systemctl(*args) -> str:
    done = subprocess.run(["systemctl", *args], capture_output=True, text=True, timeout=20, check=False)
    if done.returncode != 0:
        raise RuntimeError(f"systemctl {args[0]}: {done.stderr.strip()[-300:]}")
    return done.stdout


class _Handler(socketserver.StreamRequestHandler):
    timeout = READ_TIMEOUT_SECS

    def handle(self):
        creds = self.connection.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, struct.calcsize("3i"))
        if struct.unpack("3i", creds)[1] not in self.server.allowed_uids:
            return
        try:
            line = self.rfile.readline(wire.MAX_LINE + 1)
            request = json.loads(line) if len(line) <= wire.MAX_LINE else None
        except (OSError, ValueError):
            return
        self.connection.settimeout(None)
        reply = self._reply(request)
        try:
            self.wfile.write(wire.encode(reply))
        except (OSError, ValueError) as exc:
            _say(f"reply lost: {type(exc).__name__}: {exc}")

    def _reply(self, request) -> dict:
        if not isinstance(request, dict) or not isinstance(request.get("m"), str):
            return {"e": "BadCall", "message": "not a request"}
        parent = _parent_span(request.get("t"))
        if parent is not None:
            tracing.push(parent)
        try:
            return {"r": self.server.ops.answer(request["m"], request.get("a", []))}
        except BrokerError as exc:
            return {"e": "BrokerError", "message": str(exc)}
        except wire.BadCall as exc:
            _say(f"refused {request['m'][:40]!r}: {exc}")
            return {"e": "BadCall", "message": str(exc)}
        except Exception as exc:  # noqa: BLE001 - told to the caller, logged here
            _say(f"{request['m']}: {type(exc).__name__}: {exc}")
            return {"e": type(exc).__name__, "message": str(exc)[:500]}
        finally:
            if parent is not None:
                tracing.pop(parent)


def _parent_span(raw):
    """The caller's open span as an ambient parent here, so what the pool
    records hangs off the visitor's request. Never ended: the caller owns it."""
    if not (isinstance(raw, list) and len(raw) == 2 and all(isinstance(v, str) and len(v) <= 32 for v in raw)):
        return None
    span = tracing.Span(raw[0], None, "caller")
    span.span_id = raw[1]
    return span


class Server(socketserver.ThreadingUnixStreamServer):
    daemon_threads = True
    request_queue_size = 128

    def __init__(self, path: Path, ops: Ops, allowed_uids: set, gid: int | None = None):
        path.unlink(missing_ok=True)
        old = os.umask(0o177)
        try:
            super().__init__(str(path), _Handler)
        finally:
            os.umask(old)
        if gid is not None:
            os.chown(path, 0, gid)
            os.chmod(path, 0o660)
        self.ops = ops
        self.allowed_uids = allowed_uids


def _deploy_key(name: str) -> bytes:
    path = DEPLOY_KEYS / name
    try:
        if path.stat().st_mode & 0o077:
            return b""  # readable by others: refuse rather than trust it
        return path.read_bytes().strip()
    except OSError:
        return b""


def _notify_ready() -> None:
    address = os.environ.get("NOTIFY_SOCKET", "")
    if address:
        with socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM) as conn:
            conn.sendto(b"READY=1", "\0" + address[1:] if address[0] == "@" else address)


def main() -> None:
    client = pwd.getpwnam(CLIENT_USER)
    hints = deploy_hint.HintReceiver(
        keys={"webhook": _deploy_key("deploy-webhook-secret"), "actions": _deploy_key("deploy-actions-secret")},
        wakeup=DEPLOY_WAKEUP,
    )
    ops = Ops(hints=hints)
    tracing.bind(ops.telemetry)
    probes.bind(ops.telemetry)
    server = Server(SOCKET, ops, {0, client.pw_uid}, grp.getgrnam(CLIENT_USER).gr_gid)
    threading.Thread(target=server.serve_forever, daemon=True, name="ops").start()
    threading.Thread(target=ops.idle_reset.run, daemon=True, name="idle-reset").start()
    ops.lab_events.start()
    if PUBLIC_HOSTS:
        threading.Thread(target=ops.outside.run, daemon=True, name="outside").start()
    _notify_ready()
    _say(f"answering {CLIENT_USER} on {SOCKET}")
    ops.bring_up()
    threading.Event().wait()


if __name__ == "__main__":
    main()
