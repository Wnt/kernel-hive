"""GET /signal/index.json and GET /signal/<tile>.json — the per-tile signaling
document read LIVE from the tile's streamhost cert-hash file, so cert
ROTATION is picked up with no restart.
"""

from __future__ import annotations

import json
import sys

import hosts
import ops_client
import station_docs
from auth import tickets
from config import SIGNAL_CONFIG, SIGNAL_HOST
from probes import hit
from static_files import MIME

# Spans (serve/tracing.py). Two module names for one module — see probes.py.
# Unlike the probes import there is no third no-op fallback: `tracing` is in the
# same static box-sync list as this file and scripts/lint/deploy-pair-imports.py
# fails the build if a paired file imports an unpaired module, so "deployed
# without it" is not a state this plane can reach.
try:
    import tracecontext
    import tracing
except ImportError:  # pragma: no cover - import shape only
    from serve import tracecontext, tracing
from webrtc import ice_servers

# The walk-in pool, bound by the server at startup (contract ledger §3.1). A
# clone is not in tiles.json — it exists for twenty minutes — so its signaling
# row comes from the broker instead, in tiles.json's own shape. Both stay None
# on a box with no walk-in plane, and every path below degrades to what it did
# before the plane existed.
BROKER = None
WALKIN_TICKETS = None


def bind_walkin(broker, tickets=None) -> None:
    """Wire the pool broker (and its ticket registry) into the signaling path."""
    global BROKER, WALKIN_TICKETS
    BROKER = broker
    WALKIN_TICKETS = tickets


def _walkin_ticket_ttl(identity: str) -> int:
    """How long a ticket for this CLONE may live, in seconds.

    A walk-in ticket is re-minted on EVERY fetch of this document — every
    connect, reconnect and transport fallback — so a fixed five-minute TTL is
    not a bound on how long anybody plays; it is a bound on how long one
    handshake window stays open. That was fine when the shortest session was
    twenty minutes and is not fine now that a stranger's is a few minutes: a
    reconnect made just before the wall would buy a fresh five-minute window
    on the far side of it, on a machine the visitor had already been asked to
    register for.

    So the broker caps it at what is LEFT on the session that owns the clone,
    and answers 0 for a clone frozen behind the conversion wall — no reconnect,
    no second tab, no other browser. A clone with no session at all is a warm
    pool member nobody holds and keeps the default.

    Fails OPEN, deliberately: a broker that cannot answer must not stop the
    museum streaming, and the ticket is not the only thing standing there — the
    guest's vCPUs are stopped at the wall (`walkin/holds.py`), which is what
    makes an already-open socket useless whatever the ticket says.
    """
    if BROKER is None:
        return tickets.DEFAULT_TTL_SECS
    try:
        return int(BROKER.ticket_ttl_for(identity, tickets.DEFAULT_TTL_SECS))
    except Exception as exc:  # noqa: BLE001 — reported; today's TTL is the fallback
        sys.stderr.write(f"[serve] walk-in ticket TTL unavailable for {identity}: {exc}\n")
        return tickets.DEFAULT_TTL_SECS


def _pool_rows() -> dict:
    """`{identity: {udpPort, hashFile}}` for the live pool members, or `{}`."""
    if BROKER is None:
        return {}
    try:
        return BROKER.signal_entries()
    except Exception as e:  # noqa: BLE001 — the fleet's own signaling must survive it
        sys.stderr.write(f"[serve] walk-in pool rows unavailable: {e}\n")
        return {}


def load_tiles():
    """Read the tiles config fresh each request so edits need no restart.

    The walk-in pool is merged on top: a clone answers `/signal/<clone>.json`
    exactly the way a station answers its own, which is what lets one stream
    client serve both. Pool identities are `walkin-<os>-<n>` (ledger §5.1) and
    cannot collide with a registry id, which the station registry forbids.
    """
    try:
        tiles = json.loads(SIGNAL_CONFIG.read_text())
    except Exception as e:
        sys.stderr.write(f"[serve] tiles config unreadable: {e}\n")
        tiles = {}
    tiles.update(_pool_rows())
    return tiles


def serve_index(handler):
    tiles = load_tiles()
    out = {t: {"udpPort": v.get("udpPort")} for t, v in tiles.items()}
    return handler._send(200, json.dumps(out), MIME[".json"], cache=False)


def _station_ticket(stream_key, station: str, signal_doc: dict, admitted) -> str | None:
    """A station's ticket for this visitor. None: it cannot be given what it is allowed."""
    if admitted is None or not (admitted.until or admitted.view):
        return tickets.mint(stream_key, station)
    if signal_doc.get("ticket") == 2:
        return tickets.mint_until(stream_key, station, admitted.until, admitted.view)
    # A daemon from before turns: the page still ends the hour by itself, but a
    # passer-by would get a session that can type.
    return None if admitted.view else tickets.mint(stream_key, station)


def serve_tile(handler, tile, stream_key, admitted=None):
    # THE TRACE ID THE DAEMON JOINS BY (docs/lab/TRACE-CONTEXT.md §3). The input
    # plane is WebTransport straight to the station's own QUIC listener and
    # carries no headers, so there is no hop on which to put a `traceparent`.
    # This request — the signalling fetch the tab makes before it connects — is
    # therefore where the session's trace id is decided: the browser's when it
    # sent one, a fresh one when it did not. Recording it as an attribute makes
    # the join key EXPLICIT in the data rather than implicit in the span's own
    # id, so an operator holding a daemon-side id can search for it directly.
    # The ticket itself is never recorded: the ticket carries the trace id, the
    # trace never carries the ticket.
    request = tracing.current()
    request.attr("kh.session.traceId", request.trace_id)
    # Where signalling latency actually goes, part one: reading tiles.json off
    # disk and merging the walk-in broker's live pool rows on top. Both are done
    # fresh per request on purpose, and a broker under its own lock is the
    # plausible stall.
    with tracing.child("serve.signal.load", {"kh.station": tile}):
        tiles = load_tiles()
    info = tiles.get(tile)
    if not info:
        # A reaped clone is GONE, not unknown, and the difference is the whole
        # point: the client that lost its transport re-fetches this document
        # first, and a bare 404 here is exactly the "connection lost" lie the
        # §3.3 reason codes exist to prevent. 410 carries the honest answer —
        # the clock, the idle window, or the switch.
        ended = BROKER.session_end_for_clone(tile) if BROKER is not None else None
        if ended:
            return handler._send(410, json.dumps({**ended, "tile": tile}), MIME[".json"], cache=False)
        return handler._send(404, json.dumps({"error": "unknown tile", "tile": tile}), MIME[".json"], cache=False)
    # Part two: the daemon's published cert hash. A station that has not written
    # it yet is the 503 below, and this span is what says whether that 503 was
    # instant (no file) or a slow read on a loaded box.
    with tracing.child("serve.signal.certhash", {"kh.station": tile}) as certspan:
        try:
            docs = ops_client.signal_docs(tile) if ops_client.enabled() else station_docs.read(info.get("hashFile"))
            cert_hash = docs["certHash"]
        except Exception:
            certspan.end("error", {"error.type": "certHashNotReady"})
            return handler._send(
                503, json.dumps({"error": "cert hash not ready", "tile": tile}), MIME[".json"], cache=False
            )
    body = {
        "host": SIGNAL_HOST,
        "udpPort": info.get("udpPort"),
        "certHashB64": cert_hash,
    }
    # The daemon publishes its own identity beside the cert hash, and it
    # is that identity — SH_STATION — that it verifies a ticket against, so
    # that is what the ticket is signed over. The endpoint key normally
    # equals it (the registry refuses an id that differs from its
    # stationDir), but they are two different documents and the daemon is
    # the authority on its own: signing with the endpoint key while
    # `solaris` still ran as `solariscde` and `aros` as `amigaos` locked
    # both stations out of every session for four hours on 2026-08-05. Read
    # the authority from the daemon; fall back to the key for a station that
    # has not published one yet.
    signal_doc = docs["signaling"] or {}
    ticket_tile = signal_doc.get("tile") or tile
    if ticket_tile != tile:
        # The fallback is doing real work RIGHT NOW: this document's key and
        # the daemon's own name disagree, and every ticket for this station
        # is being signed over the daemon's. That is correct behaviour and it
        # is also a latent four-hour outage the registry is supposed to make
        # impossible, so a non-zero here is a station to go and look at.
        hit("signal.ticket.identityDiffers")
        # The counter says how often; the span says WHICH station, right
        # now, in a trace an operator is already looking at. A station id is
        # public in the gallery manifest, so this carries nothing private.
        request.attr("kh.station.identity", ticket_tile)
    # The stream ticket is minted for EVERY caller, LAN included: a station
    # with SH_SESSION_KEY set refuses an unticketed session from any
    # source, so making this public-only would take the LAN gallery down.
    # Reaching this endpoint is itself the authorization — open on the
    # LAN, session-gated on the public listener.
    if stream_key:
        # A walk-in clone's ticket is minted through the registry that can
        # REVOKE it: dropping the switch to Closed must make a ticket already in
        # a browser useless before the clones die, or a disconnected client
        # re-handshakes into the machine it was just removed from (brief §5.1).
        # A station's ticket stays stateless, as it has always been.
        # Which of the two ticket paths a station got, and what it cost. The
        # walk-in path takes the registry lock and expires old nonces; the
        # station path is a stateless HMAC. Only the KIND is recorded — the
        # ticket is a credential and never goes in a span.
        walkin_clone = WALKIN_TICKETS is not None and tile in _pool_rows()
        walkin_ttl = _walkin_ticket_ttl(tile) if walkin_clone else 0
        if walkin_clone and walkin_ttl <= 0:
            # The session that owned this clone is over — its budget ran out and
            # the machine is stopped behind the conversion wall. Answering with a
            # signalling document and no usable ticket would read to the client
            # as "connection lost", which is the lie the §3.3 codes exist to
            # prevent, so this takes the same 410 road a reaped clone takes.
            # Imported HERE, not at module scope, and the reason is a deploy
            # shape rather than taste. This file is a box-sync PAIR
            # (scripts/lib/box-sync-pairs.sh) while `auth/` ships wholesale from
            # scripts/serve-https-spa.sh — two different mechanisms. A pairs-only
            # deploy would otherwise land a signal_route.py that imports a module
            # the box has not been given yet, and an ImportError here does not
            # degrade a feature: it stops the serving unit, which takes the LAN
            # gallery down with the public one. That is PREFLIGHT's B1 failure
            # shape, and it cannot happen to a name resolved inside a branch that
            # a plane without the anonymous budget never reaches.
            from auth.anon import REASON_BUDGET

            ended = (
                BROKER.wall_message(tile, REASON_BUDGET)
                if BROKER is not None
                else {"type": "session-end", "reason": REASON_BUDGET}
            )
            return handler._send(410, json.dumps({**ended, "tile": tile}), MIME[".json"], cache=False)
        with tracing.child("serve.ticket.mint", {"kh.station": ticket_tile}) as mintspan:
            if walkin_clone:
                mintspan.attr("kh.ticket.kind", "walkin")
                # The TTL is an attribute because "the ticket was short" is the
                # only externally visible sign that a budget is being enforced,
                # and a trace is where an operator asks why a session would not
                # reconnect. The ticket itself is a credential and never appears.
                mintspan.attr("kh.ticket.ttlSeconds", walkin_ttl)
                body["path"] = WALKIN_TICKETS.mint(stream_key, ticket_tile, walkin_ttl)
            else:
                mintspan.attr("kh.ticket.kind", "station")
                path = _station_ticket(stream_key, ticket_tile, signal_doc, admitted)
                if path is None:
                    return handler._send(423, json.dumps({"error": "in use", "tile": tile}), MIME[".json"], cache=False)
                body["path"] = path
            # The daemon's half of the trace (docs/lab/TRACE-CONTEXT.md §3.1).
            # The input plane is raw WebTransport with no headers, so the id
            # rides the ticket's query string — which the HMAC does not cover
            # and `session_ticket.rs::verify` has always split off before
            # verifying, so appending it neither invalidates a ticket nor lets
            # a tampered query forge one.
            #
            # This is the span the whole trace hangs from: it is the id the
            # BROWSER will see in its signalling document and the id the DAEMON
            # will stamp on its session, so recording it here is what lets one
            # visit be one trace across three processes.
            body["path"] += "?traceparent=" + tracecontext.format(mintspan.trace_id, mintspan.span_id)
            mintspan.attr("kh.session.traceId", mintspan.trace_id)
    if handler.public:
        # Same station, same cert: WebTransport pins the certificate by
        # HASH, so the hostname it is reached under is not part of
        # verification. Only the route changes — the public relay host
        # instead of the LAN IP.
        body["host"] = hosts.served(handler.headers)
    # WebRTC is a platform capability for every station — walk-in cells
    # included, they are served by this same route. The client enters this
    # path when WebTransport OR VideoDecoder is absent (Safari 17 lacks the
    # first, Firefox-Android the second; spa streamTransportSelect.ts);
    # browsers with both ignore it and retain the WebTransport default.
    body["webrtc"] = {
        "offerUrl": f"/webrtc/{tile}/offer",
        "iceServers": ice_servers(),
        "jitterBufferTargetMs": 15,
    }
    # A restarted streamhost publishes its active QUIC policy beside
    # the cert hash (read above). Forward only that small optional
    # object so clients can report which MTU policy they actually
    # negotiated against; old/unrestarted stations simply omit it.
    if isinstance(signal_doc.get("quic"), dict):
        body["quic"] = signal_doc["quic"]
    return handler._send(200, json.dumps(body), MIME[".json"], cache=False)
