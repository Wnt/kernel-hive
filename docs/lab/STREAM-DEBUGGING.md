# Debugging a streaming complaint

**Start here when the operator says a station "froze", "went blurry", "got
laggy", "stopped", or "dropped quality".** This is the runbook: where the
evidence already is, how to read it, and the failure signatures we have seen.

You almost never need to reproduce a streaming bug. The client records its own
state continuously and ships it to the box, so the evidence for a complaint that
happened an hour ago is usually already on disk.

---

## 1. The places evidence lives

| Plane | Where | Covers |
|---|---|---|
| **Log plane** | `lab:/data/vms/streamhost/serve/logs.db`, or `POST /auth/logs/search` | Every producer's records — browser, serving plane, station daemon — with severity and, where a span was open, `traceId`/`spanId`. 7 days. |
| **Client telemetry** | `lab:/data/vms/streamhost/serve/clientlog.jsonl` | The same browser events as the log plane, as flat JSONL. Rolling ~36 h. **Being retired** — see §1.1. |
| **Station daemon** | `ssh lab 'journalctl -u streamhost@<station>'` | Everything the daemon printed. The subset at WARN and above is also in the log plane, correlated. |
| **Live overlay** | the SPA, **Ctrl/Cmd+N** | The same client state as the log, live. Ask the operator for a screenshot. |

**The client plane is the one people forget, and it is usually the decisive
one.** The server cannot see most of what the browser knows (§3).

### 1.1 Start here now: the log plane, and the pivot

The instruction that used to open this document — *start with
`clientlog.jsonl`, not a repro* — is still right about where to start and wrong
about the file. The same events now land in `logs.db` **carrying the trace
context that was open when they happened**, which turns the two questions this
document exists to answer into one query each:

```sh
# "What did EVERY plane say during this trace?" — the pivot. `id` is the trace
# id from a slow span, or off the `traceresponse` header of the request itself.
ssh lab 'curl -sk -X POST https://127.0.0.1:8443/auth/logs/trace \
  -H "Content-Type: application/json" -H "Cookie: osg_session=$TOK" \
  -d "{\"id\":\"<trace id>\"}"'

# "What went wrong for anybody in the last hour?" — severity is a RANGE.
#   {"minSeverity":"WARN","sinceMs":<now-3600000>,"limit":200}
# Filter further with service (kernel-hive-spa | -serve | -daemon), instance
# (the station or the box), session, build, traceId, or `contains` on the body.
```

Reads are **admin-only** and live under `/auth/logs/*`, exactly like
`/auth/traces/*`; ingest is open, so a visitor can report the error that broke
their visit without holding an admin session. Straight SQL against
`/data/vms/streamhost/serve/logs.db` works too and is often faster to iterate
on — the schema is in `scripts/serve/logs_schema.py`.

The reverse direction is the one that was impossible before: take a
`traceId` out of a log row, open it in `/admin/observability`, and read the
flame graph the record was emitted inside.

**What is NOT here yet**, so you know when to fall back to the file: the
pre-bundle bootstrap error handler in `spa/index.html` still posts only to
`/clientlog` (it runs before any module loads and has no span to name), and
`clientlog.jsonl` is still being written in parallel for one deploy. Until both
are settled, a client error from the very first moments of a page load is in the
file and not in the store.

---

## 2. Client telemetry: `clientlog.jsonl` (being retired)

**This file is on its way out.** Everything below is still true and still works;
it is documented because the file is still written and still holds the ~36 hours
before the log plane landed. New investigations should start at §1.1 — the same
events, with severity and a trace id, and a query surface that is not `grep`.

Written by `POST /clientlog` in `scripts/serve/osgallery-https-server.py`.
Untokened, and open to **every** session — on the public listener the visitor's
own sign-in authorizes it, on LAN it is simply open. No operator setup is
involved anywhere. One JSON object per line:

| Field | Meaning |
|---|---|
| **`clientTs`** | **Millisecond epoch, stamped in the BROWSER at the moment the event happened** (`logClientEvent`, `clientDebug.ts`). **Use this for every timing question.** |
| `srvTs` | Server receive time, epoch *seconds*. This is when the BATCH arrived, not when the event happened. |
| `ip`, `sessionId`, `tile`, `event`, `detail` | Source, 8-hex per page load, station id, event name, payload. |
| `ua`, `build` | The user agent and the **bundle the tab is running** (`<branch>@<short-sha>`), both on the **first event of a batch only**. `build` is what answers "is this session even running the code I am reading?" — see [`docs/ANALYTICS.md`](../ANALYTICS.md) §8.3. |

**Timing must be read from `clientTs`, never from `srvTs`.** Events are batched
and flushed every ~5 s, so a whole batch shares one `srvTs` — sorting or
measuring on it quantises everything to the flush cadence and makes sub-5 s
intervals vanish. `clientTs` has none of that: it is per-event and
millisecond-accurate, and two events in the same flush routinely sit seconds
apart. (Measuring reconnects on `srvTs` is exactly how a 2026-08-23 session
talked itself into "sub-5 s timing is not recoverable from this log". It is.)

The one thing `srvTs` is authoritative for is **retention**, which prunes on it.

### Every session logs from its first moment

`session-start` is the first row of every session, written when the SPA boots —
before a station is chosen, before signaling, before anything can fail. Its
`detail` is a capability probe (`wt`, `vd`, `rtc`, `secure`, `sw`, `net`,
`href`), which is usually enough on its own to explain an early failure.
`station-open` follows when a station page opens, with the same probe.

**This is the fix for the session that logged nothing.** Every telemetry call
used to hang off the stream effect, so a tab that never started a stream — a
manifest that did not load, a non-streamable binding, a visitor sitting on the
grid — emitted NOTHING, for as long as they sat there. Worse, the `/clientcmd`
poller started in the same place, so that tab could not be reached by an
operator command either: **invisible and unreachable at the same time.** The
poller now belongs to the tab, not to the station, and keeps running after a
station closes.

The give-up path is logged too. `connect-retry` carries each attempt and its
reason; `connect-giveup` is written when the session falls back to the poster;
`connect-stalled` is written when the WebTransport handshake has not settled
after 3 s, which is what a network that silently blackholes QUIC looks like from
the browser. All three used to exist only in the *visitor's* console — the one
place an operator can never look.

So a broken session now reads end to end:

```
session-start   {"tile":"","wt":true,"vd":true,"secure":true,...}
station-open    {"tile":"win95",...}
connect-retry   attempt=1/4 live=false why=connect: WebTransportError: ...
connect-giveup  timed out negotiating tile stream (poster fallback) attempts=4
```

`clientcmd.sh sessions` derives from this file, not from who is polling, and
prints a STATE column (`live`, `retrying`, `STALLED`, `FAILED`, `no-station`),
so a session that never managed to stream is listed rather than absent.

**Retention is a rolling window pruned by age** — `CLIENTLOG_RETENTION_SECS`
(default 36 h), with `CLIENTLOG_MAX` (64 MiB) only as a runaway backstop. Rows
that cannot be dated are never pruned.

### The `stats` event — the one you want

Emitted **every 5 s by every live session**, carrying the full Ctrl+N overlay
state. Built by `formatStatsLine` in `spa/src/three/streamClient/telemetry.ts`.
Because `clientDebug` flushes on `pagehide`/`visibilitychange` with a keepalive
fetch, **the last sample before a session dies still reaches disk** — that is
what makes a post-mortem of a freeze possible at all.

```
T0/crf10 1024x768@30 rx1.8M fps30 dec2.1/q0 rtt12.4/fl10.3/ex2
rttpk27@2396ms/br0 loss0.0/w0.0n82 pk33n6! dr2/40pm fz0/0pm
tier2ch path0→1→0 age18s good avc err1 rb1 STALLED
```

| Field | Meaning |
|---|---|
| `T0/crf10` | ABR tier and CRF. T0 best, T3 floor. |
| `1024x768@30` | Encoded geometry and fps cap. A drop here is a real resolution step (tier 3). |
| `rx1.8M` | Received video bitrate, Mbps. **`rx0.0M` with `fps0` = the stream is dead.** |
| `dec2.1/q0` | Decode ms per frame / decoder queue depth. |
| `rtt12.4/fl10.3/ex2` | RTT / learned path floor / **excess over floor**. The server decides on `ex`, threshold 80 ms. |
| `rttpk27@2396ms/br0` | Worst raw RTT in the 3 s window, its age, and **ticks over the 80 ms threshold**. Catches bursts an instantaneous reading misses. |
| `loss0.0/w0.0n82` | Instantaneous loss % / 3 s-window loss % / **frames the window figure came from**. |
| `pk33n6!` | Worst single-tick loss and its sample size. **A trailing `!` means the percentage is untrustworthy** — over the 5 % downshift threshold but computed from <10 frames. |
| `dr2/40pm` `fz0/0pm` | Cumulative drops/freezes and their per-minute rates. |
| `tier2ch path0→1→0 age18s` | Tier changes in 5 min, the trajectory, and age of the last one. **A long `path` is flapping, not adapting.** |
| trailing words | banner state, decode path (`avc`/`annexb`), `errN` decoder errors, `rbN` session rebuilds, `STALLED`. |

### Querying it

```bash
ssh lab 'python3 - <<EOF
import json, datetime
for line in open("/data/vms/streamhost/serve/clientlog.jsonl", errors="replace"):
    try: d = json.loads(line)
    except: continue
    if d.get("tile") != "win311": continue           # <- station
    ts = d.get("clientTs")                           # ms epoch, per EVENT
    if ts is None or ts < 1786968600_000: continue   # <- ms cutoff
    print(datetime.datetime.fromtimestamp(ts / 1000).strftime("%H:%M:%S.%f")[:-3],
          d.get("sessionId"), d.get("event"), "|", str(d.get("detail"))[:200])
EOF'
```

Sort on `clientTs` too — a batch is appended in flush order, which is not
necessarily event order across sessions.

Other events: `connect`, `wt-close` (carries the exit reason), `stall`,
`decoder-config`, `decoder-error`, `drag-tel`, `ptr`, `client-error`.

### Measuring a reconnect

Time-to-recover is `clientTs` of the first `stats` line with `fps>0` minus
`clientTs` of the preceding `wt-close`. Over the stats era that baseline is
**n=61, p50 6.6 s, p90 36 s, max 56 s** — and the cost is dominated by how long
the client takes to *notice*, not by the re-handshake. Exclude samples spanning
a long absence (say > 120 s): those measure how long the tab was away, not how
long recovery took.

---

## 3. What the server does NOT know

The station daemon's only client feed is the 29-byte `T_STATS` datagram at
10 Hz (`streamhost/streamhost/src/abr.rs`, `parse_report`): rtt, recv_kbps, the
decode counters, frames_dropped, freeze_count, loss_pct, last_frame_id.

**Everything else in the overlay is derived in the browser and exists only in
`clientlog.jsonl`**: loss peaks with their sample sizes, RTT peak/floor/excess,
breach ticks, drop and freeze rates, tier history, decoder errors, banner state.
If you are trying to answer "why did the tier drop" purely from journald, you
are missing half the picture.

---

## 4. Station daemon log

```bash
ssh lab 'journalctl -u streamhost@<station> --since "-1 hour" --no-pager | grep -vE "input-tel|input-router|enc latency"'
```

Filtering out `input-tel`/`input-router`/`enc latency` is essential — they are
per-second and drown everything else.

| Grep for | Meaning |
|---|---|
| `[abr] DOWN why=` | **A quality drop, and the metric that caused it**: `why=loss/backlog` or `why=rtt`, with the loss %, rtt excess, skip rate and session count. |
| `[abr] UP` | A quality recovery, same metrics. |
| `[abr] tier N -> M (restart)` | The change itself. |
| `[encode] geometry ... tier=N -> out WxH crf=C maxrate=Mk` | What the encoder actually reconfigured to. |
| `SESSION_ACCEPTED` / `SESSION_ENDED` | Session lifecycle. Count them: accepted minus ended = live sessions. |
| `SESSION_ENDED streams= bytes= age_ms= aus= refused= input_streams= send="…" close="…"` | **Why it ended.** `send` is the error that stopped the relay, `close` the connection's own reason (`-` = the connection still stood). `refused` counts video streams the browser turned away; one is survived with a new keyframe, eight in a row end the session. `input_streams` is 3 for a healthy browser that may use the machine, 0 for one that only watches. |
| `[idle] no sessions for 60s -> guest paused` | Idle auto-pause. **Only fires with zero sessions** — if a guest paused "while in use", the session died first; that is the bug, not the pause. |
| `[idle] session connected -> guest resumed` | Resume on reconnect. |
| `LISTENING udp/<port> tile=<id>` | Startup readiness line. |

---

## 5. Known failure signatures

### Safari freezes for good after about 16 MiB
The picture stops while pings (datagrams) stay healthy, no `wt-close` comes, and
`rx0.0M fps0` repeats. Safari does not extend the connection's receive window past
16 MiB when the data came in many short streams (WebKit bug 317084, moved to an
Apple framework, no fix). On win311 that is some two minutes of steady use, sooner
on a busier screen; an idle machine may get past it. Measured 2026-12-25: four
stalls, each with 15.1-15.3 MiB of video sent (`sum(send_kbps)` in `vitals.db`).

A WebKit page therefore asks for one stream for everything (`streams=one` in the
session path; `transport/wire.rs`, `streamClient/serverStreams.ts`). `SESSION_ENDED`
says `streams=one|many bytes=`: `many` from a Safari means an old page or daemon.
Whatever stops the streams, the page notices 3 s without a record (the daemon sends
one a second) while datagrams come, and moves to WebRTC: `transport-switch
to=webrtc-fallback why=the picture stopped arriving`.

### Safari opens a session, plays, and drops it over and over
`connect` … `wt-close transport error: WebTransportError …` seconds later, again
and again, with frames decoded in between (Safari 27.2, session `c9d41339`,
2026-12-25: nine drops in 75 s). In that visit **none of the browser's own streams
reached the daemon** in 14 connections: no `[input] class stream tag=` line and
`dbus-sent=0`, while moves (datagrams) and the picture went through. Every drop came
60-130 ms after a key event. Why the streams do not arrive is not known; the same
Safari version elsewhere delivers them. Read both halves:

- the browser's `wt-close` row: `source`, `code`, `msg`, then `ageMs`, `silentMs`
  (how long the server had been quiet), `streams` and `rttMs`;
- the daemon's `SESSION_ENDED` for the same second: `send`, `close`, `refused`.

The daemon acknowledges the input streams (KIND_PARAMS subtype 4). When one is
still missing after 2.5 s the page logs `input-lost inputOpened= inputAcked=` and
leaves for native WebRTC at once (`streamClient/inputAck.ts`); a daemon that never
acknowledges is never judged and shows `inputAcked=-`. The page also leaves after
two drops in 60 s, or, if it never had a session, after two attempts that would not
open (`why=not opened: …`) or 5 s without an answer (`spa/src/three/transportRoute.ts`).
WebRTC is UDP too, so a network that drops all UDP is still not served. All are logged as `transport-switch
to=webrtc-fallback`. Only an open session closed with an error counts, so a
station restart, a restore or a reset does not move it. No picture in 15 s sends
it back, once and for good: `transport-switch to=webtransport`. A page therefore
never logs more than those two rows. The session's trace attribute
`kh.client.transport` keeps the path it started on.

### Quality collapses on a healthy link
Overlay/log shows a long `path` (`0→1→2→3→0`) with changes ~25 s apart — 25 s is
`SH_ABR_MIN_RESTART_MS`, so every transition sitting exactly on the dwell means
the controller wants to move *continuously*: a limit cycle, not adaptation.
Two causes, both fixed 2026-08-17 (see `abr.rs`), both worth re-checking:

- **`pk…n…!` flag set** — loss quantisation. On a low-fps station a 100 ms
  window holds 0–1 frames, so one dropped frame reads as 100 % loss. Loss is now
  measured over 3 s and reported as zero under 10 frames.
- **`rttpk` large with `br` > 0 while `rtt`/`ex` look fine** — self-inflicted
  RTT. The RTT ping shares the QUIC connection with the video and queues behind
  a keyframe; tier 0 has no bitrate ceiling (CQP, no VBV), so a big station's
  heartbeat IDR spikes the ping. RTT smoothing is now asymmetric (rise m=16,
  fall m=4) and an RTT-only breach must persist 4 s, not 1.5 s.
- **the very first `T`-line of the session reads `loss45`–`loss87`** and the
  downshift lands ~4 s after `connect` — the join, not the link. See the next
  signature; fixed 2026-09-02 in `transport/mod.rs` + `abr.rs`.

### Loss on a link that is not losing anything
The client has no packet counter. Its `lossPct` is **frame_id holes**
(`spa/src/three/streamClient/videoDecode.ts` `feedVideoAU`), and that percentage
is what it reports back in `T_STATS` for `abr.rs` to steer the ladder with. Until
2026-09-02 the id on the wire was the ENCODER's, which is wrong for one session
in three ways, all of which read as loss:

- **session start** — the relay sends the primed cached keyframe, then the join
  gate discards every mid-GOP delta until the first broadcast key (measured on
  freedos: primed 423, first relayed 453). One AU, then a 29-frame hole.
- **ABR tier change** — `encode/worker.rs` sets `frame_id = 0` on every reopen,
  so the id space rewinds under a session that lost nothing.
- **a second viewer** — their join keyframe and input burst make the relay skip
  AUs for the FIRST viewer, and the `KIND_PARAMS` subtype-2 skip credit is only
  1 Hz, far too coarse for the client's 100 ms accounting ticks. The operator's
  win95 tab read 93–96 % "loss" this way while RTT stayed 11–14 ms.

**The steady-state cycle is the same fault, on a long-lived tab.** Two viewers
of win95, same second, 2026-09-02 19:30:12-18 UTC:

```
19:30:13 18e85073  fps20 dec10.3/q0 rtt7.9/fl8.1/ex0 loss0.0/w0.0n70  dr4
19:30:18 5905d5cc  fps2  dec2.4/q0 rtt16.0/fl16.9/ex9 loss93.8/w93.8n48 dr163
```

B is typing, so the shared encoder runs at 20 fps; A is idle and is relayed ~2
fps of it, so ~90 % of the ENCODER's ids never reach A and A reports 93.8 %
"loss" with `framesDropped` 4→163 in six seconds. `worst_loss` is a MAX across
sessions and the tier is GLOBAL, so A's arithmetic downshifts the station for
everyone — including a clean observer tab reporting `loss0.0` and `rtt 8-9 ms`
on every line. That is the whole `path0→1→0→1→0→1→0` cycle; the daemon's own
`[abr] DOWN why=` said `loss/backlog` every time and never `rtt`, and
`SH_ABR_BACKLOG_DOWNSHIFT` is unset so the skip trigger was inert.

The wire now carries a **session-local** id (`transport/mod.rs` `out_id`) that
counts the AUs THIS session was actually sent, so a hole the client sees is a
hole the wire made. The skip counter is unchanged and still reported — it feeds
the HUD and the server-authoritative ABR backlog signal — it simply no longer has
to race the frames it explains. `abr.rs` additionally ignores reported loss for
the first 4 s / 20 reports of a session (`warming_up`) and requires the CURRENT
report to agree with the smoothed value before a downshift (`loss_congested`), so
one bad interval cannot trip the 1.5 s breach on its decay tail.

Two more pieces of hysteresis went in with it:

- **the persistence window is PER SESSION** (`SessionState::congested_since`). It
  was one global window, which a churning set of sessions filled between them: A
  breaches 0.8 s and leaves, B connects and breaches 0.8 s, and the global window
  — never reset while *somebody* was congested each tick — satisfied the 1.5 s
  BREACH though no single viewer ever had a sustained problem.
- **futile-cycle damping** (`breach_need`). A downshift that an upshift undoes
  within 45 s did not fix anything, so the next breach must hold twice as long,
  doubling per cycle, capped at 12 s and forgotten after 5 minutes of a still
  ladder. Each cycle costs every viewer of the station an encoder reopen and a
  fresh IDR, so the controller gets more sceptical every time it is proven wrong.
  `[abr] DOWN`/`UP` now print `futile=N`.

### `loss…` on the FIRST T-line of every session (fixed 2026-09-02)
The signature: the first `stats` row after every connect *and every reconnect*
reads `loss86.7/w86.7n30` (or `w50.0n12`, `w71.4n7`…), and the next row reads
`loss0`. It is not the network — a 4 ms LAN produced it on all six stations of a
sim run.

**Why it happened.** Video AUs ride *reliable* QUIC uni-streams, so a `frame_id`
gap is almost never packet loss. On subscribe the daemon sends its freshest
**cached** key and then discards every AU until the next real IDR
(`transport/mod.rs`, the `JoinGate`; measured on freedos: primed `423`, first
broadcast `453`). Those 29 ids were never sent to this session, but the client
billed them as loss — which (a) seeded `sOverall` low so the 2 s dwell tripped
`spotty` a few seconds after connect, and (b) went to the server in `T_STATS`,
so the server ABR downshifted T0→T1 about 4 s in and the ladder then oscillated
on the 25 s dwell.

**What the client does now** (`spa/src/three/streamClient/lossLedger.ts`): a gap
is *pending*, not missed. It is billed only after `REORDER_GRACE_MS` with no
arrival, never inside the join window (the hole between AU #1 and AU #2), and
the whole pending set is dropped when the encoder restarts `frame_id` at 0
(`encode/worker.rs`). Server-intentional skips are credited **retroactively**
across the 3 s reporting window (`skipCredit.ts`), because the daemon's
cumulative skip count arrives at 1 Hz while the gaps it explains appeared on
100 ms ticks up to a second earlier — the forward-only spend could never cancel
a burst.

### A second viewer makes the first viewer's client report 95 % loss
Same root cause as above, different trigger. With two active viewers on one
station the daemon's backlog gate and broadcast `Lagged` both skip AUs, and
per-AU uni-streams complete out of order much more often. Before the ledger the
first viewer read `loss93.3` → `loss96.0/w96.0n50` with three `frame watchdog
latched` WARNs at RTT 11-14 ms. If you see this again, check
`skipped_frames` in the vitals lane: if it is climbing, the daemon is skipping
on purpose and the credit is doing its job; if it is flat, the gaps are real.

### `ping-timeout: tile stopped responding to liveness pings` on a LAN
The type-9 RTT ping is a **datagram** — droppable — raced against a
`setTimeout` on a main thread that six decoders can starve, and the ABR loop
fires one every 100 ms. Three "consecutive" timeouts could therefore be banked
~800 ms into a single hiccup (or a `loadvm` pause), and the hook rebuilt a
perfectly healthy transport. Since 2026-09-02 (`streamClient/liveness.ts`) the
ping is serialised (one in flight), and unanswered pings alone only produce a
**soft** `spotty`. The session is dropped only when the server has *also* been
completely silent — no uni-stream, no datagram — for `SILENCE_MS`. Hard closes
(`wt.closed` resolve/reject) are untouched and still instant.

### `webrtc-state pc=failed ice=failed signaling=stable` = no reachable candidate (fixed 2026-09-08)
The WebRTC fallback (Safari 17, Firefox-Android, anything without WebTransport
or WebCodecs) negotiates fine — `webrtc-offer`, `webrtc-track kind=video`,
`ice=checking` — and then every attempt dies `pc=failed ice=failed` with the
bridge journal reading `peer tile=… state=connecting → failed → closed`. The
session is remote (the row's UA plus `candidate=prflx`, or the visitor is on
cellular). Nothing is wrong with the media: the bridge's SDP answer carried no
address the visitor could reach. Two causes, both live until 2026-09-08:
the bridge listened on `55950`, outside the edge's DNAT range `54080-54200`,
and it offered only the box's LAN host candidates (no `-public-ip`). It now
listens on `54200` and appends the public address as a second host candidate
(`docs/WEBRTC-PLATFORM.md` §Remote visitors). Check, in this order:
`ssh lab 'ss -lun | grep 54200'`; `ssh lab 'cat /etc/osgallery-webrtc/bridge.env'`
(must hold the address `kernelhive.madekivi.fi` resolves to); then a working
session's `webrtc-stats` row must read `remote=host@<public>:54200`
(`remote=host@?:54200` on Safari, which withholds the address). A visitor on the
public site is offered the public address only; the LAN address appears for the
LAN listener. `ssh lab 'kh-media-egress status'` shows whether replies are being
dropped (a changed LAN or tunnel network: run its `install` again). A LAN
visitor failing the same way with `remote=` empty is a different fault — the
bridge is down or the tile has no feed (`journalctl -u osgallery-webrtc-bridge`).

### A walk-in fallback session that streams video but eats input (fixed 2026-09-08)
The video is live — `webrtc-stats media=live framesDecoded=…` climbs — but the
guest never reacts to the trackpad or keyboard. This is the fallback carrying
video only, the state before the WebRTC input plane landed. A repaired session
carries INPUT too, over two DataChannels (`docs/WEBRTC-PLATFORM.md` §Input path).
Read the plane end to end:

- **Client** (`clientcmd.sh evallog <sid>` or the client log): a healthy session
  logs `webrtc-input open label=input-rel` and `webrtc-input open label=input
  ticket=present` shortly after `webrtc-state pc=connected`. No `open label=input`
  row ⇒ the reliable channel never opened (no input at all, and no ticket sent).
- **Bridge** (`journalctl -u osgallery-webrtc-bridge`): `webrtc-input: peer input
  connected tile=<tile>` on the first message. `no daemon input socket tile=<tile>`
  means the station's daemon has no input listener — an old daemon, or the bridge
  runtime dir is missing; video is unaffected, input is dropped.
  `daemon closed the input tile=<tile>` is a restarted daemon or a turn that ended;
  the client then logs `close label=input` and, unless its turn is over,
  `webrtc-reconnect … reason=input closed`.
- **Daemon** (`journalctl -u streamhost@<cell>`): `[webrtc-input] ingress
  listening at …` at boot, then `[webrtc-input] session admitted tile=<tile>` when
  the ticket verifies. `[webrtc-input] REJECTED reason=…` is a bad/expired ticket
  — the peer gets video but injects nothing (the ticket rule, working). After
  admission the ordinary `[input]` counters and `input.first_edge` span advance
  exactly as on WebTransport, because it is the same `input::handle`.

The proof is always the framebuffer, never these rows: `labctl shot <cell> <png>`
before and after driving the tab.

### Safari 26: `datagrams.writable` is undefined — `createWritable()` (fixed 2026-09-08)
A `session-start` row with `wt:true vd:true rtc:true` on an iOS/iPadOS Safari
UA (`iPhone OS 18_7 … Version/26.6.1 Mobile Safari`), then, on every attempt:

```
connect        transport ok, codec=(default), wire=v3, maxUdpPayload=1200, mtud=false
wt-close       connect failed: TypeError: undefined is not an object (evaluating 't.datagrams.writable.getWriter')
connect-retry  attempt=1/4 live=false restore=false why=connect: TypeError: undefined is not an object …
…
connect-giveup timed out negotiating tile stream (poster fallback) attempts=4
```

with every `stats` row at `rx0.0M fps0`. The handshake is fine — `transport ok`
is written after `wt.ready` settled — and the throw is ours. The W3C
WebTransport spec moved the write side of datagrams off the duplex stream:
`WebTransportDatagramDuplexStream` has `readable` and `createWritable(options)`
(returning a `WebTransportDatagramsWritable`, which owns `sendGroup`/`sendOrder`
and `outgoingMaxAge`/`outgoingHighWaterMark`); the legacy `writable` attribute
is gone. Chromium 150 still ships only the legacy shape; Safari 26 ships only
the spec shape. `streamClient/datagramWriter.ts` now feature-detects
(`createWritable` when it is a function, else `writable`) and the `connect` row
says which took: `dgApi=createWritable dgMaxAgeOn=writable` on Safari,
`dgApi=writable dgMaxAgeOn=duplex` on Chromium. The same session type also
logged a bare `unhandled-rejection WebTransportError` with an empty stack: a
`closed` promise rejecting before connect() reached the line that attaches its
handler (a refused `ready` rejects `closed` too). It is absorbed at
construction now.

A walk-in that hits this is ALSO the session the plane could not see until the
same day: the walk-in shape skipped `initClientDebug()` and gate.py refused
`GET /clientcmd` for the role, so `clientcmd.sh sessions` never listed the
guest. Both are fixed together (`clientcmd-admin-security.md`).

### Safari 17: `ReferenceError: Can't find variable: WebTransport` (fixed 2026-09-08)
A `station-open` row with `wt:false vd:true rtc:true` on a Safari 17 UA
(`Macintosh … Version/17.14 Safari/605.1.15` — an iPad "requesting desktop
site" reads the same), then four `connect-retry … why=connect: ReferenceError:
Can't find variable: WebTransport`, `wt-close`, `connect-giveup` (session
d5af8bdf, walk-in on win311). Not a Safari 26 sibling: this browser has the
decoder and no transport, and the fallback selection asked only about the
decoder, so it took the primary path. `streamTransportSelect.ts` now sends any
browser lacking either API to the WebRTC fallback; the row's new `transport`
field says which path was chosen (`webrtc-fallback` here), and the stage
reads `LIVE · WebRTC fallback` only once `framesDecoded` advances
(`docs/WEBRTC-PLATFORM.md`).

### "Spotty connection" on a session that never connected
`updateBannerImpl` used to score a client with no RTT sample and no frames: the
scorer's unknown → 250 ms default makes `latRaw` 0, `overall` 0, and after the
2 s dwell the banner accuses a link that does not exist (measured on reactos,
whose WebTransport handshake never completed: "Spotty connection" at +6.0 s,
interleaved with "Reconnecting to tile… (attempt N)"). The EWMAs are now seeded
only once an RTT sample **and** a frame have both landed (`scoring.ts`
`scorerReady`), and the banner stays quiet until then.

### "Spotty connection" over a fully painted, IDLE desktop
`T1 fps0 rx0.0M loss0.0/w0.0n12 rtt7.8 dr10 tier0ch spotty` (nt4). Loss is zero
and RTT is 8 ms on the same line, so the accusation cannot be about the network.
It was the bandwidth term: `bwRaw` is derived from `decodeQueueSize` and the
paint-freeze detector, and an idle guest emits no AUs at all, so a queue snapshot
left over from the connect burst kept scoring pressure against a decoder nobody
was asking anything of. `rawScores` now takes `received` and scores an idle
interval a clean 100.

### "Spotty connection" on a tab full of tiles
`dec1209.0/q16`, `dec1158.1/q18`, `dec1059.4/q14` on the first T-lines of a
six-tile run on one Intel Mac — about a second of decode latency with 14-18 AUs
queued. `bwRaw = 100 - (q-1)*25` floors at 0, and the old
`overall = min(lat, loss, bw)` turned that into "Spotty connection" inside 2 s
with `loss0.0` and `rtt8` beside it. That is **device** load, and the
`useDevicePressure` relabel could not catch it: `PressureObserver` is
Chrome-desktop-only, so `deviceUnderLoad` stays false on most machines that
actually struggle.

`overallRaw` is now `min(latRaw, lossRaw)` — the banner's score is the NETWORK's
score, and nothing about the local decoder can make the client blame the link.
The device story is still told: `abr.ts` dwells on `sBandwidth` separately (same
60/75 thresholds, same 2 s hysteresis) and raises a distinct banner state,
`'device-load'`, which `bannerCopy.ts` renders as **"Device under load"**. A bad
network still outranks it.

### The first attempt after a restore is always abandoned
`Reconnecting to restored tile…`, then the ladder walks 250/500/1000/2000 ms and
the flow is still in `stream.recover` ~17 s after the click. The first
post-restore attempt was spending `RELIVE_KEYFRAME_WAIT_MS` (3 s) because the
station *had* been live — but `loadvm` stops the guest and swaps its RAM, so
frame #1 legitimately takes longer. A restore now gets the cold budget
(`retryBudget.ts` `keyframeWaitMs`) and does **not** `markWarm()`, which also
stops `dropStaleSession('stream-stalled')` firing against a guest that is simply
still being restored.

### Station "freezes" while in use
Look for `rx0.0M fps0` in consecutive `stats` rows with healthy `rtt` and zero
loss. If it starts right after an `[abr] tier` change, the reconfig wedged the
stream. The client eventually gives up (`dropStaleSession`) and reconnects,
which the operator sees as a freeze-then-recover.

### The tab came back and the picture stayed black
The complaint is "I resume the session, a Reconnecting screen shows, it goes
away, and the video area stays black".

**Ask first whether the `<video>` element is PAUSED.** Not whether the transport
is up, not what the retry loop is doing — those are the questions that cost a
day. A paused element decodes nothing, so a perfectly healthy stream produces a
black rectangle, `fps0`, `dec0.0` and `rx0.0M`, and the client's own keyframe
watchdog then blames the transport for a fault that is entirely on this side of
the wire. The client-debug plane answers it directly, on the visitor's real tab:

```bash
scripts/serve/clientcmd.sh sessions
scripts/serve/clientcmd.sh eval <session> \
  'const v=document.querySelector("video");return {vis:document.visibilityState,
   paused:v.paused,rs:v.readyState,w:v.videoWidth,ct:v.currentTime,err:v.error}'
scripts/serve/clientcmd.sh evallog <session>   # reassembles the result
```

**The eval code runs inside an async function body** (`clientDebug.ts` wraps it
in `(async () => { <code> })()`), so it MUST end with an explicit top-level
`return <value>` — a bare trailing expression, or an IIFE as the last
statement, evaluates fine and then delivers `"[Undefined]"`, which reads like
a broken tab when it is only a missing `return`. `await` is available; objects
are serialized safely, no need to `JSON.stringify` yourself. The result comes
back through telemetry — read it with `evallog`, and remember delivery needs
the tab to be foreground and its network alive (Mode D below is the shape
where a `live`-listed session never answers).

**`paused: true` on a `visible` page, `readyState 4`, a correct `videoWidth`, no
`error`, and `fps0` is a PAUSED SINK, not a broken stream.** That exact reading
came off the operator's own tab on 2026-08-24 (rhapsody, Chrome 151 Android,
installed PWA). A single `await v.play()` fixed it and the media clock jumped
655 s straight to the live edge — the transport, decoder and encoder had been
healthy the whole time.

The rest of this section is the older, transport-side shapes. Rule out the
paused sink before you read them.

**Recognise the transport-side shapes from one grep** — find the telemetry
silence gap, then look at what the client did on the far side of it:

```bash
ssh lab "grep -c '\"tile\": \"\"' /data/vms/streamhost/serve/clientlog.jsonl"
```

**An empty `tile` on a `connect` is a 100 % predictor of a black stream** — 0 of
14 such sessions ever decoded a frame. It is not a logging cosmetic; it is the
fingerprint of two overlapping mounts of the same station, where the outgoing
one's cleanup wiped the tag the incoming one had just claimed. If the tag is
gone, so is the guarantee that the canvas is wired to the transport that opened.

Backgrounding a tab throttles the client's 100 ms tick to ~1/min and freezes it
outright in an installed PWA, so **nothing that normally notices a dead session
runs while the tab is away**. Several shapes come out of that, and they need
different fixes (A–C below are fixed; D is open):

| | **Mode A — no reconnect at all** | **Mode B — reconnect storm** | **Mode C — paused sink** |
|---|---|---|---|
| Signature | a burst of `T-/crf- -x-@-` banner-state `stats` lines inside ~1 s, then **nothing** | many `connect` lines, **no `wt-close` between them**, `tile` empty, a different codec each attempt | `connect-retry … why=no keyframe within budget` repeating on a transport that never failed; `sink-stalled` rows |
| Cause | the frozen 5 s stats timer flushing its backlog on wake; no code path drives a reconnect from the resume event | attempts never serialised — up to 12 WebTransports open at once; the retry timer closes whichever handle it last held | Chrome-Android paused the `<video>` when the PWA was backgrounded and nothing resumed it on return |
| Also emits | — | `connect failed: WebTransportError: close() is called while connecting` | `attempt=5/4`, `6/4`, `7/4` — a retry ladder chasing a fault that is not on the wire |

The banner clears in all three because the transport layer reports *something*;
the picture stays black because nothing is painting into it — in A and B because
nothing is *arriving*, in C because nothing is being *consumed*. Those two want
opposite responses, which is why the client now logs which one it is
(`streamClient/videoResume.ts`): `sink-resumed` carries the live-edge jump,
`sink-blocked` means autoplay policy refused and the visitor was shown a **Tap to
resume** affordance, and `sink-stalled` means the keyframe watchdog declined to
tear down a healthy transport because the sink was the thing that had stopped.

All three are fixed client-side. A and B in `useStreamhostSession.ts`:
`visibilitychange`/`pageshow` drive an immediate reconnect after a short grace
window instead of waiting on a watchdog; `startAttempt` tears down any attempt
still in flight so exactly one exists; and `clearDebugTile` is guarded by an
ownership token so a stale unmount cannot blank the tag. C in
`StreamView/useStreamSession.ts`, which resumes the element on every way back to
the foreground — `visibilitychange`, `pageshow`, the Page-Lifecycle `resume`
event a frozen PWA thaws on, `focus`, and the element's own `pause` event — and
resumes it **at the live edge**, so a returning visitor sees now, never eleven
minutes of history.

**Mode D — the page is healthy but its whole network plane is dead** (OPEN;
2026-08-25, the operator's own installed PWA, Chrome 151 Android, win98se).
Seen after an app switch long enough to freeze the PWA and idle-pause the
guest. On thaw everything above WORKED: the sink resumed, signaling was
fetched, the daemon accepted a fresh WT session, resumed the guest and primed
a keyframe — and then not one video byte reached the decoder. Every later
attempt failed too, the live ladder burnt its 6 attempts and correctly parked
on `phase error` ("lost the connection to this tile — tap Reconnect"). The
page stayed fully interactive the whole time — the StageMenu opened and
rendered the right banner; a screenshot of that menu is what disproved the
renderer-hang theory this shape invites. The stage behind the banner was
BLACK, not the last frame: the canvas backing had been discarded during the
freeze. Marks that name this shape:

- **telemetry goes silent while the page lives on.** `flushNow()` slices the
  batch out of `pending` BEFORE the POST, so a failed flush drops its events —
  a network-outage window is invisible in `clientlog.jsonl` by construction.
  The last rows are ordinary `stats`; no giveup, no `wt-close`, nothing.
- `clientcmd.sh sessions` keeps answering `live` for 30 min
  (`SESSION_ACTIVE_SECS`) and queued evals never execute — the command
  poller's fetches are failing with everything else. An eval that does not
  come back from a session marked `live` is this shape until proven otherwise.
- the daemon side records a ghost: SESSION_ACCEPTED → guest resumed → encoder
  reconfigured → SESSION_ENDED ~45 s later, zero consumption in between.

Whether the outage was the phone's network path (VPN/5G rebind after doze) or
Chrome wedging the page's network context on thaw is not distinguishable from
the box; a Reload built a session that connected instantly, so nothing durable
was broken. What this shape still wants, none of it built yet: an error-phase
recovery probe (after ladder exhaustion, re-probe signaling every ~20 s and
restart the ladder on success — the visitor should never have to find the
button), the poster instead of black behind the banner, and re-queueing
telemetry batches on failed POST so the outage prints its own shape in the log.

**Retry budgets are finite on both ladders** (`streamClient/retryBudget.ts`). A
log line reading `attempt=5/4` was the old code: the budget was checked only
before the first paint, so a station that had already painted retried forever,
never terminated and never escalated. A cold connect now gets 4 attempts then
falls back to the poster; a proven-live session gets 6 then shows a working
**Reconnect** button. An attempt number above its own limit is a bug, not a
reading.

Reproduce and prove any of this in a real browser with
`scripts/e2e/paused-sink-resume-probe.mjs` — it pauses the element while the
page is hidden (where a pause is correct), returns to the foreground, and counts
DISTINCT decoded frames. **Motion is the only proof**: `videoWidth`,
`readyState` and a non-black percentage all pass on a paused element showing a
stale frame.

**A reconnect is judged on a different clock than a first connect.** A cold
connect keeps the 12 s keyframe budget — an idle station legitimately takes a
while to produce frame #1. Once a station has painted it is marked *warm*, and
the budget drops to 3 s: the daemon forces an IDR on subscribe on top of priming
its freshest cached key (`transport/mod.rs`), so a warm reconnect that has not
painted in 3 s is broken, not slow.

### The decoder is silent and rebuilding it changes nothing
`stall | decoder rebuild (silent stall: AUs arriving, no output)` repeating every
5 s, with healthy transport underneath — the giveaway is a `stats` line like
`rx11.5M fps2 ... rtt3.3/fl2.5/ex0`: **11.5 Mbps of access units arriving and
almost nothing decoding.** Rare (about 1 % of `fps0` samples also have `rx>0`)
but terminal when it happens.

The rebuild used to be a **byte-identical no-op**: 123 of 124 field rebuilds
re-created the exact same codec string, avcC descriptor length and hardware
preference, so a wedged decoder looped until the session died black. The one
recorded recovery came only when an ABR tier drop forced a genuinely *new*
encoder config. Two consequences now in the client:

- a rebuild **demotes to software decode**, and the demotion is
  page-lifetime (`softwareDecodeLatch.ts`) — `hwDecodeOk`/`hwFellBack` are
  per-`StreamClient`, so before this every reconnect built a fresh client that
  probed `prefer-hardware` again and reproduced the identical stall;
- rebuilds are **bounded** (`MAX_SILENT_STALL_REBUILDS`). Beyond the cap the
  session is left to `dropStaleSession`, which correctly refuses to act while the
  page is hidden — that is why a hidden tab could burn 10 rebuilds over 65 s.

### `frame watchdog latched`: read the limit in the message
The limit is the station's keyframe heartbeat plus 1.5 s (`frameStallMs` in
`streamClient/liveness.ts`): 4000 ms at the default heartbeat of 2.5 s. A latch
then means that a heartbeat really did not come, or was not decoded.

Rows that say `> 2000ms` come from pages built before 2026-12-29, or from a
session that had not painted yet. That limit was below the interval between two
frames of a still desktop, so it latched on healthy, quiet stations, and could
rebuild a decoder that had nothing wrong with it. Do not count those as faults.

A latch is a detector, not a verdict: chase it when it is paired with `rx>0`
(the silent-stall signature above) or with a session that then dies.

### Reconnect detection latency dominates, not the network
Measured on `clientTs`, `wt-close` → first `stats` with `fps>0`, excluding
samples spanning a background absence: **n=61, p50 6.6 s, p90 36 s, max 56 s.**
Almost all of that is the client deciding the session is dead, not the QUIC
re-handshake. By exit reason (p50):

| `wt-close` reason | n | p50 |
|---|---|---|
| `connect failed: …` | 34 | 6.6 s |
| `ping-timeout: tile stopped responding to liveness pings` | 26 | 5.8 s |
| `transport error: WebTransportError: Connection lost` | 4 | 7.0 s |

The **resume fast path only pre-empts the detection latency of a session that
died while the tab was AWAY.** A `ping-timeout` on a tab that stayed visible
still costs its full detection time and is untouched by it — an observed
post-fix Android sample took 10.8 s that way. If that path matters, it is a
separate fix (the ping budget is 3 consecutive 600 ms timeouts, so ~1.8 s is the
floor it should be approaching, not 10 s).

`TypeError: Failed to fetch` arriving in a batch of 4–5 identical lines within
the same millisecond, after a telemetry silence gap, is the reliable
**"this machine just woke up"** marker.

### `ping-timeout` on a healthy transport, right after a mouse move
Three missed liveness pings in 1.8 s and a hard reconnect, with the daemon
logging nothing but `SESSION_ENDED` and a normal `[encode]` line. Until
2026-09-02 the type-9 echo shared the datagram RECEIVE loop with
`input::handle`, whose first act is `idle::wake_for_input()` — on an
idle-auto-paused guest that takes the pauser lock and issues a QMP `cont` over a
fresh socket with 2 s read AND 2 s write timeouts (`idle.rs qmp_execute`). One
input record could hold the loop for seconds whenever the QMP socket was busy
(another transient client, an out-of-band driver's wake lease, the reconciler),
and every ping queued behind it. win95 lost the echo for >1.8 s at 18:39:03 and
18:43:41 UTC on 2026-09-02 that way. The datagram plane is now its own module
(`transport/datagram.rs`) and the receive loop only demuxes: it echoes, folds a
report, or hands the record to a channel. A slow guest now delays input, and
nothing else.

### `ping-timeout: tile silent for ~5100 ms`: the WAN, not the station
The session ends with `wt-close ping-timeout: tile silent for 5xxx ms (6
unanswered pings)`, a `frame watchdog latched` about 3 s before it, and a bare
`SESSION_ENDED` in the daemon journal. It looks like a frozen station. **In
every case measured so far it was the network between the home and the edge:
a burst of about 5 s that dropped most packets in both directions.** A frozen
guest cannot produce this signature. The daemon answers the type-9 ping from its
own datagram plane (`transport/datagram.rs`) whether or not the emulator is
running, so a SIGSTOPped guest gives `fps0` with pings still answered, never
`tile silent`.

Run **`scripts/dev/silence-scan.py`** first. It reads the vitals store, where
three fields of every session's 1 Hz row are fed by the server (`send_kbps`,
`rtt_ms`, `path_rtt_ms`). It prints every window in which those stopped
changing, with `fps 0`, and groups the windows that overlap. **Several
stations silent in the same second is the path or the box.** They share no
daemon and no guest. One station alone is UNDECIDED, and three more reads
decide it:

1. **The same client's HTTPS stalled too.** `/clientlog` and `/clientcmd`
   arrive every ~5 s (`srvTs` in `clientlog.jsonl`, `serve.clientlog` spans in
   the trace store). A batch 5-7 s late, in the same window, means the client's
   TCP was stalled as well. That rules out the daemon. The osgallery-https
   server is a different process, and a curl loop on labhost against its own
   `https://127.0.0.1:8443/healthz` never stalled during these windows.
2. **The keys still reached the daemon, in bursts.** The daemon's sampled
   `input.dispatch.key` spans (server kind, `traces.db`) carry the arrival
   time, and their parent `input.wire` span carries the send time. On the same
   clock (CT950 and the daemon share one kernel) the lag is 3-5 ms. During
   the silence the keys arrive in clumps up to 1.7 s late. That is QUIC
   retransmitting into a lossy path. A dead daemon would take no keys at all.
3. **The box's own pings to the edge lost the same seconds.** Send them
   through the tunnel and outside it (`ping -D -i 0.2` to the edge's wg
   address and to its public address). Neither path touches a station.

Measured 2026-10-05, armeval, with captures on `wg0` and on CT950's veth: at
08:03:53.8 a symbos session (another agent's browser) and an armeval session
(this investigation's browser) went silent in the same 100 ms. CT950 kept
sending 9-22 packets per 0.5 s per flow and received 0-4. `wg0` received 1-5
of them. The box's pings to the edge lost 5 s, inside and outside the tunnel,
with RTT rising from 4 to 25 ms just before. osgallery-https answered locally
in 51 ms p50 and 74 ms max throughout. CT950's own scheduler was never more
than 20 ms late during the silence. symbos crossed `SILENCE_MS` and dropped;
armeval recovered at about 4.5 s. Over the ten days before, the scan found 63
events in which two or three stations went silent together. Evidence:
`/data/vms/streamhost/stations/armeval/evidence/armeval-stall-2026-10-05/`.

**It is beyond the LAN.** For the next 40 minutes the box pinged the home
router, the edge and two public DNS resolvers (Cloudflare, Quad9) at 5 Hz. At
08:18, 08:22, 08:23 and 08:29 the edge and both resolvers lost 1-3 s together.
The router lost nothing (max 0.85 ms), and the box was sending under 2 Mbit/s
just before each burst. That leaves the router's WAN side or the ISP. No
station or daemon change removes it. The SPA only decides how long a silence
a session survives.

**What it is not.** That evidence ruled out armeval's own suspects: the
launcher's standby freeze (it landed 44-79 s before each silence, and the
reconciler logged nothing near one), idle auto-pause, the frame publisher (a
sandbox A/B of the new fixture against the old one ran 100 s at 26 publishes
per second with no gap over 250 ms), the per-start media copy (MAME never
writes the floppy back in a session; its mtime stays at the copy time), and a
starved client. A ~5 s loss burst kills any public session on any station
whose silence crosses `SILENCE_MS` (5 s, `streamClient/liveness.ts`). A long
session, such as an editor run on a half-speed machine, simply has more time
to meet one.

### The station is active and healthy and no session ever arrives
`streamhost@<id>` active and encoding, `check-stream-tickets.py` says the ticket
is accepted, `/signal/<id>.json` returns a valid path — and the daemon journal
has no `[transport] SESSION` line at all, while the browser logs "WebTransport
ready has not settled after 3000ms" then `Opening handshake failed`. The packets
never reach the box: a **public** visitor's UDP goes through the edge, whose
nftables DNAT covers `54080-54511` only (widened from `54080-54200` on
2026-09-10; the top of it, 256-511, is the walk-in clone pool's own window,
not the production lineup's — `54080-54255` is a production station's real
range), so a station outside that range is invisible to the gallery and
perfect on the LAN. It bit slots 131-134 on 2026-08-09 and `reactos` (which
sat on the legacy port 4433) until 2026-09-02. UDP port is `54000 + slot`;
`stations-registry.py validate` fails any production station outside the
range. See [PUBLIC-GALLERY.md](../PUBLIC-GALLERY.md).

### Guest paused mid-session
Check `SESSION_ENDED` *before* the `[idle]` pause line. The pause is correct
behaviour 60 s after the last session ends; the real question is why the session
ended. `wt-close` in `clientlog.jsonl` carries the reason when the client got to
report it.

---

## 6. Deploy and promotion gotchas

- **`serve-https-spa.sh deploy` republishes the runtime manifests** from the
  registry and **silently wipes dark-launch overlays**. Check
  `ssh lab 'ls /data/vms/streamhost/serve/darklaunch.d/'` first; re-run each
  declaration's `owner` script with `publish` afterwards. A clean gate reads
  `N MATCH, k DARKLAUNCH, 0 need attention`.
- **`build-deploy.sh --promote`** enumerates only `--state=active` units, so a
  deliberately-off station (sailfishos is off by intent) cannot abort a wave,
  and rejects ids containing `@` so malformed double-instance units
  (`streamhost@streamhost@<tile>`) can never be targeted.
- **`READINESS_SECS` defaults to 120.** openvms brings up a dual-VM stack and
  needs ~40 s+; a shorter wait declares it failed and the abort's own restore
  then restarts it mid-boot, compounding the failure.
- A station is per-station canaried: `--canary <tile>`, verify, then `--promote`.
  `--rollback <tile>` swaps back atomically.
- **The complaint may be about a bundle you no longer ship.** The gallery is an
  installable PWA, and its service worker keeps one HTML shell for offline use.
  Before this was fixed the shell cache was named by a constant nobody ever
  bumped, so a client could hold an old shell indefinitely; the cache is now
  named after the build id and every deploy retires the previous one. Either
  way, **check the build before you reproduce anything**: `build` on the first
  event of the session's `clientlog` batch, or the `builds` facet /
  `build` filter on the trace store. Two live builds in one window means
  somebody is on a shell the box no longer serves. The full differential —
  how to tell "ran an old shell" from "loaded a fresh document", using only the
  store and the access log — is [`docs/ANALYTICS.md`](../ANALYTICS.md) §8.3.

## An observer holding QMP stops sessions negotiating (2026-08-30)

**If a station streams for the first visitor and then every later session times
out negotiating, check what else is talking to its QMP socket before you touch
the station.** This cost a cutover a rollback and very nearly condemned an
innocent component.

QEMU's QMP chardev serves **one monitor at a time**. Anything that connects and
holds it — an observation script, a screendump poller, an interactive session
somebody left open — makes every *other* QMP client wait. `idle.rs::qmp_execute`
gives up after 2 s (that timeout exists precisely "so a busy socket ... fails
fast instead of wedging the pauser") and returns `EAGAIN`, which surfaces as:

```
[idle] resume on connect failed (Resource temporarily unavailable (os error 11)); reconciler will retry
```

The damage is not the failed resume. `IdlePauser::session_started()` holds the
pauser's `st` mutex **across** that 2 s blocking call, and `handle_session`
awaits `session_started()` **before** any priming or keyframe work. So sessions
queue behind it: the first one through is fine, everything after it blows the
SPA's negotiation timeout. The symptom is `SESSION_ACCEPTED` with nothing after
it, and input-router counters **frozen at exactly the first session's totals** —
which reads exactly like a sink holding a claim, and is not.

Reproduced deliberately on a sandbox clone, driving real browser sessions
through a real daemon, with a second QMP client screendumping at 1 Hz:

| backend | QMP holder | result |
|---|---|---|
| `ramabs` | none | 5/5 sessions negotiate, counters advance |
| `ramabs` | 1 Hz | session 1 OK (degraded), sessions 2-4 time out |
| `dbus-rel` | none | 3/3 negotiate |
| `dbus-rel` | 1 Hz | sessions 1-2 OK (degraded), 3-4 time out |

`dbus-rel` builds **no InputRouter at all**, so no sink exists on that row: the
variable that decides the outcome is the observer, not the backend.

**Two rules follow.**

1. **Never diagnose a streaming complaint with an observer attached**, and never
   compare a suspect configuration measured *with* an observer against a control
   measured *without* one. That is the mistake that pointed a whole wave at the
   wrong component. Sample sparsely, and connect/read/close rather than holding
   the monitor open.
2. **This is a fleet-wide fragility, not a station's bug.** One well-behaved QMP
   client can stall every new session on any of the 61 stations. Recorded here
   deliberately un-fixed: it belongs to `idle.rs` and deserves its own change
   with its own proof, not a rider on a station cutover.
