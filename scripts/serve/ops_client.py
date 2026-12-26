"""The serving process's side of the operations service (`ops_server.py`).

`RemoteBroker` has the walk-in broker's surface, so the plane above it does not
know whether the pool lives in this process or in the other one. Which it is
follows `OPS_SOCKET`: set by the unit on the box, unset in the tests and in a
development copy, where everything stays in one process.
"""

from __future__ import annotations

import base64
import contextlib
import json
import os
import socket
import sys
import time

import ops_protocol as wire

try:
    import probes
    import tracing
except ImportError:  # pragma: no cover - import shape only
    from serve import probes, tracing

SOCKET = os.environ.get("OPS_SOCKET", "")
#: A claim wakes a guest and a release ends one: seconds, sometimes tens of them.
CALL_TIMEOUT_SECS = 120.0
RESTORE_TIMEOUT_SECS = 200.0


class OpsError(RuntimeError):
    """The operations service refused, failed or did not answer."""


def enabled() -> bool:
    return bool(SOCKET)


def call(method: str, *args, timeout: float = CALL_TIMEOUT_SECS):
    span = tracing.current()
    request = {"m": method, "a": list(args), "t": [span.trace_id, span.span_id]}
    if not span.trace_id:
        del request["t"]
    try:
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as conn:
            conn.settimeout(timeout)
            conn.connect(SOCKET)
            conn.sendall(wire.encode(request))
            with conn.makefile("rb") as answer:
                line = answer.readline()
        reply = json.loads(line)
    except (OSError, ValueError) as exc:
        raise OpsError(f"{method}: {type(exc).__name__}: {exc}") from exc
    if "e" not in reply:
        return reply.get("r")
    if reply["e"] == "BrokerError":
        from walkin import BrokerError  # noqa: PLC0415 - only where there is a pool

        raise BrokerError(reply.get("message", ""))
    raise OpsError(f"{method}: {reply['e']}: {reply.get('message', '')}")


def restore(osid: str) -> dict:
    """`{"rc": int | None, "detail": str}`; rc None is a reset that timed out."""
    return call("restore", osid, timeout=RESTORE_TIMEOUT_SECS)


_USED: dict = {}


def used(station: str) -> None:
    """Somebody used the machine in a way its own daemon does not see (idle_reset.py).
    Told at most once a minute, and never in the way of what they asked for."""
    now = time.monotonic()
    if not enabled() or now - _USED.get(station, -60.0) < 60.0:
        return
    _USED[station] = now
    try:
        call("used", station, timeout=2.0)
    except OpsError as exc:
        sys.stderr.write(f"[serve] {exc}\n")


def signal_docs(name: str) -> dict:
    """`station_docs.read` for a station or clone, by name."""
    docs = call("signal_docs", name, timeout=10.0)
    if docs is None:
        raise OpsError("no certificate hash yet")
    return docs


class RemoteHints:
    """`deploy_hint.HintReceiver`, whose keys only the operations service has."""

    _HEADERS = ("X-Hub-Signature-256", "X-GitHub-Event", "X-GitHub-Delivery")

    def verify(self, raw: bytes, headers: dict):
        import deploy_hint  # noqa: PLC0415 - the one user of its Verdict here

        if len(raw) > deploy_hint.BODY_CAP:
            return deploy_hint.Verdict(413, "body over cap")
        lowered = {k.lower(): v for k, v in headers.items()}
        named = {k: lowered[k.lower()] for k in self._HEADERS if k.lower() in lowered}
        try:
            out = call("hint", base64.b64encode(raw).decode("ascii"), named, timeout=15.0)
        except OpsError as exc:
            sys.stderr.write(f"[serve] deploy hint: {exc}\n")
            return deploy_hint.Verdict(503, "unavailable")
        return deploy_hint.Verdict(out["code"], out["reason"])


def _broker_method(name: str):
    def method(self, *args):  # noqa: ARG001 - the broker's own shape
        return call(name, *args)

    method.__name__ = name
    return method


class RemoteBroker:
    """The walk-in broker, one call away. Every argument is given, none defaulted."""

    def __init__(self, wait_secs: float = 3600.0):
        """Returns when the pool's process is ready to answer. It first clears
        what an earlier one left behind, so that can take minutes; the caller is
        the plane's own bring-up thread."""
        #: The other process started again on its own: its pool is empty and
        #: its switch closed until the plane sets both.
        self.started_again = False
        deadline = time.monotonic() + wait_secs
        while True:
            with contextlib.suppress(OpsError):
                self._process = call("ready", timeout=10.0)
                if self._process:
                    return
            if time.monotonic() > deadline:
                raise OpsError("the walk-in pool did not start")
            time.sleep(0.5)

    @property
    def access(self) -> str:
        return call("get_access")

    @access.setter
    def access(self, value: str) -> None:
        call("put_access", value)

    def tick(self) -> dict:
        process = call("ready", timeout=10.0)
        if process and process != self._process:
            self._process, self.started_again = process, True
        out = call("tick")
        made = call("telemetry")
        tracing.adopt(made.get("spans", []))
        probes.adopt(made.get("counts", {}))
        return out


for _name in wire.BROKER:
    if _name != "tick":
        setattr(RemoteBroker, _name, _broker_method(_name))
