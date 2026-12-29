# The public gallery — gallery.example.com

The gallery is reachable from the internet at **https://gallery.example.com**,
behind a passkey login. The LAN origin (`https://192.0.2.10:8443`) is
unchanged and unauthenticated: every lab script, the e2e suites and `labctl`
keep working exactly as before. This document is the whole public path — how a
packet gets in, what stops it, and how to run it.

## Why it needed more than a tunnel

The [forwarder](https://github.com/Wnt/forwarder) publishes NAT'd apps over
HTTP/WS and raw TCP. The gallery's UI and signaling fit that fine; **the video
does not**. Stations stream WebTransport over QUIC — UDP end to end — and carrying
QUIC inside a TCP tunnel would replace its loss recovery with TCP's, which is
the thing a low-latency media path exists to avoid.

So the public deployment has two planes that reach labhost by different routes:

```
                    gallery.example.com  ──A──►  203.0.113.10 (vm-control)

  ┌──────────────────────── vm-control (the edge VPS) ─────────────────────────┐
  │  HAProxy :443 ──SNI──► Caddy (LE cert, /ask-gated) ──► forwarder :7080     │
  │                                                             │              │
  │  nftables: udp 54080-54511 ──dnat──► 10.66.0.3 (same port)   │              │
  └──────────────────┬──────────────────────────────────────────┼──────────────┘
      WireGuard      │ (peer dials OUT, PersistentKeepalive)     │ yamux/wss
                     ▼                                          ▼
  ┌──────────────────────────── labhost (the box) ────────────────────────────┐
  │  wg0 10.66.0.3 ──► streamhost@<tile> udp/54xxx   (QUIC, ticket-gated)      │
  │              ──► osgallery-webrtc-bridge udp/54200 (ICE, every tile; the  │
  │                  WebRTC fallback for Safari 17 / no-WebCodecs browsers)   │
  │  forwarder-agent ──► 127.0.0.1:8081  the PUBLIC listener (session-gated)   │
  │                      127.0.0.1:8443  the LAN listener (unchanged, open)    │
  └───────────────────────────────────────────────────────────────────────────┘
```

Neither route opens an inbound port at home: the WireGuard peer and the
forwarder agent both dial out.

## The addresses

`scripts/serve/hosts.py` decides by the `Host` header what each of the museum's names does.

| Address | What it does |
|---|---|
| `kernelhive.fi` | The main one (`PUBLIC_HOST`). Serves everything; canonical links, invites and device links name it. |
| `kernelhive.madekivi.fi` | The first one (`PASSKEY_HOST`). Every passkey is bound to it for good. Serves everything; with `OLD_HOST_MOVES=1` it sends a page of a visitor who is not signed in there on to the main one (302). `/login`, `/link`, `/account`, `/admin` and `/auth/` always stay. |
| `kernelhive.net`, `kernelhive.org`, and `www.` of each | Send on to the main one (301, never cached). |

To undo the 302, set `OLD_HOST_MOVES=0` in `osgallery-https.service`, deploy the unit and restart
`osgallery-https`; no browser remembers it.

Path and query are kept, and `?came=<host>` tells the page which address it was; the page takes it
out of the address bar and reports it with its first `/visit`. `/admin/visitors` shows it under
"Our own addresses". The referrer survives a redirect by itself.

**Never retire `kernelhive.madekivi.fi`.** A passkey works on `kernelhive.fi` because the browser
reads `https://kernelhive.madekivi.fi/.well-known/webauthn` and finds the main address there
(Related Origin Requests: Chrome, Safari, and Firefox, which asks first). A browser without it
gets a link to the sign-in page of the first address, whose session is then valid there only.

A new address needs a DNS `A` record with the edge's address (never the home's), a tunnel in
labhost's `/etc/forwarder-agent/agent.env` (`GALLERY_MORE_HOSTS` in
`scripts/cloud-agents/box-endpoint-setup.sh`), and its name in `PUBLIC_ALIASES` of
`osgallery-https.service` and `PUBLIC_HOSTS` of `kh-gallery-ops.service`. The edge asks for its
certificate on the first visit. DNS is at Gandi, as is mail: `info@`, `abuse@` and `postmaster@` of
each new domain, and `hello@`, `contact@`, `privacy@` and `webmaster@` of `kernelhive.fi`, are
forwards, so leave the `MX` and SPF records alone.

## The three gates

A public visitor meets three independent checks. Each is useless without the
others, which is why all three exist.

**1. The session gate** (`scripts/serve/auth/gate.py`). The public listener is
default-deny: only the login page, its assets and `/auth/*` are reachable
without a session. A browser navigating in gets a 302 to `/login`; a fetch gets
a 401. Every role but `admin` is an **allowlist** (`auth/gate.py`,
`auth/audience.py`), so a route added to the server is closed until it is named.
`scripts/test_route_audience.py` is the whole policy as one table — each route
and the widest audience it has — and it fails when a route in the source is
missing from it.

**The visitor sign-in switch** (`auth/collection.py`) decides whether visitors need
an account at all. An admin moves it at `/admin/walkin` while the server runs; it is
stored in `auth-state.json`, survives a restart, and is *required* by default.

* **Required**: everything in this document as written.
* **Not required**: a caller with no session (or with a walk-in account) uses every
  **listed** station as a viewer does: its page, stream, reset and the printer's
  hardware plane and the fleet table, plus the tab's own telemetry in.
  The list is `GUEST_PATHS` and `Collection` in `auth/audience.py`, separate from the
  viewer's, so a new route is not public until it is named there. Hidden stations,
  drafts, reports out, `/account` and everything admin stay closed. The app calls this
  visitor `guest`: no landing page, no walk-in copy, no time limit and no sign-in
  prompt. Admins sign in at `/login` as before.

Requiring sign-in again refuses every new page, stream and reconnect at once. Open
guest pages ask `/auth/state` once a minute and reload themselves. A station checks its
ticket only at connect, so a client that ignores the switch keeps a stream it already
has until it disconnects; restarting that station's daemon ends it. A ticket already
handed out can still open a stream for up to five minutes.

**Who may use each machine** (`auth/machines.py`, `serve/station_access.py`) is set one
machine at a time at `/admin/machines`, while the server runs. It is stored in
`auth-state.json` and survives a restart. Picture, card and page stay in every position.

* **everyone**: whoever the switch above lets in. The default.
* **invited**: the roles `viewer` and `admin`. A walk-in account, which anybody can make
  for themselves, is not invited. `win11` stands here until an admin moves it (`DEFAULTS`).
  Moving a machine here from *everyone* restarts it, which ends the running sessions.
* **nobody**: also closed to admins, to the LAN and to the other stations, because the
  machine is stopped. A file in `/etc/osgallery/withdrawn/` keeps `streamhost@<id>` from
  starting (`ConditionPathExists`), so a reset, a rollout or a reboot does not bring it
  back; `systemctl start` then does nothing and says so only in `systemctl status`.
  Moving the machine at `/admin/machines` removes the file and starts it.

A refused caller gets 423 with the position from `/signal`, the WebRTC offer, the reset
and `/mfp`, and `/auth/state` lists the machines closed to that caller. A machine that is
not open to everyone has no walk-in copies.

The **About page and the release notes** are open to everybody whatever the switches say:
the contact address and the word to rights holders are there.

**Turns and the load guard** (`serve/capacity.py`) are two more run-time switches, at
`/admin/capacity`, stored the same way and both **off** by default. They hold for the
public listener only; admins are exempt.

Turns need a station daemon that knows the end of a turn (`"ticket": 2` in its
`signaling.json`); on an older one only the page ends the turn. `TURNS_READY` in
`serve/capacity.py` set to false locks the switch.

* **Turns** (`serve/turns.py`): one visitor uses a station at a time, for 60 minutes.
  The others wait in a line and see their place; whoever comes to the front has a
  minute to press Start. When nobody waits, an ended turn can be started again at
  once. The printer has no turns. While the switch is off there is no limit on how
  many visitors use one station.
* **Load guard**: when the running stations wait for a CPU core for more than the limit
  (30 % of the time they want one, over the last minute, unless an admin sets another), a station nobody is using gets no new visitor and so stays
  paused, and no new walk-in copy is given out. Stations in use go on, and so do their
  lines. So does a station heard playing in the hall (`station_sounds.py`): its listeners keep it
  awake, and sitting down at it wakes nothing. It opens again after three minutes under 60 % of the limit. The number is
  waited / (waited + ran), summed over the stations' and walk-in copies' own control
  groups (`cpu.pressure`, `cpu.stat`), so it says how much of its speed a station loses.
  Only stations at work count (over 3 % of a core, or kept waiting 30 % of the time): some 175 sleeping
  ones made up four fifths of the waiting on 2026-12-28, and the guard shut at a host with room.
  With a third of the CPU free it is 3 to 6 %; `scripts/dev/load-test/burn.sh` shows it filling up.

A page keeps its turn by asking `POST /turn` every fifteen seconds, and is forgotten
after 90 seconds of silence. A page that has shown no picture for 30 seconds
(`PICTURE_SECS`; time in a hidden tab does not count) loses the turn as soon as somebody
else asks, so a robot or a network that lets no stream through holds nobody up. The first
picture settles it for that turn. Coming back, it finds the rest of the same turn, or the line
if somebody has played since. A stream whose page went silent may run on while the station
is free; the next player's ticket, which ends later, makes the station close it and refuse
it from then on, so two never play at once. The rules do not rest on the page: `/signal`, the reset and
the WebRTC offer answer 423 to a visitor they keep out, and the ticket carries the end
of the turn, at which the station closes the session. The picture a passer-by sees on a
machine in the hall is asked for with `?watch=1` and takes no turn; its ticket is
view-only. A guest is recognised by the cookie `osg_visit`, so somebody who clears
their cookies is a new visitor, who starts at the end of the line.

With or without turns, a station nobody has touched for 60 minutes goes back to its
golden, once, also under a page that was left open (`serve/idle_reset.py`,
`streamhost/docs/IDLE-PAUSE.md`).

**What a crowd costs.** The 3D hall loads the entrance hall first. Once the visitor moves,
or has stayed eight seconds, it makes the three likeliest rooms ready, one at a time (on a
phone the files of one); the room somebody walks to goes before them and stops the others. Its files and the hashed bundle are
`immutable`, so a second visit loads next to nothing. The edge keeps the files under `/hall/`,
`/assets/` and `/posters/` (the forwarder's `cache_prefixes`), so a crowd fetches each over the
home line once; no outside CDN is used. Measured on 2026-12-26 with 128 visitors arriving at
the same moment: all had the hall in 28 s with files from home (the middle one in 25), in 17 s
(16) from the edge, which then sent 487 Mbit/s and home nothing. The edge's files are held to 350 Mbit/s,
which leaves the rest to the machines' pictures. An idle page asks `/clientcmd`, `/visit` and `/auth/state`
at one moment once a minute (`spa/src/data/minute.ts`), so that it needs no connection in between;
at a machine it asks `/clientcmd` every five seconds. The edge lets an idle
connection go after 10 seconds and has 4096 of them, which is some 8 000 open pages, estimated on a copy. Measure with [`scripts/dev/load-test/`](../scripts/dev/load-test/README.md);
its requests stay out of the statistics.

The same page shows how long work waits for the CPU, the disks and memory (Linux
pressure stall information) and how much is in use, for the last 6 to 48 hours.
`serve/hostload.py` reads the world-readable files in `/proc` every ten seconds, so the
web server needs no right on the host for it, and keeps one row a minute for 48 hours in
`state/hostload.db`.

**Visitor statistics** (`serve/visits.py`, `/admin/visitors`, admins only): visitors and
visits over time, their countries and devices, how they found the museum, the most used
machines, and how many clicks and key presses, for the last 6 hours to 30 days. An open
page says every minute that it is looked at (`POST /visit`); `/turn` and `/usage` add the
machine and the counts. A visitor is a hash of the account or of the `osg_visit` cookie,
the country comes from the offline database (`serve/geo.py`), and no address, name or
typed text is kept in `state/visits.db`. Rows go after 400 days. Admins, robots and the
home network are left out of the figures. The totals of `usage-stats.json`, which began
in August 2026 and carry no dates, are shown beside them.

**Search engines and link previews** (`serve/search_pages.py`, public listener only). The app is one
HTML file; the server puts the title, description, share picture and text of the page asked for into
it, from `gallery-manifest.json` and `poster-docs.json`. `/robots.txt` lets robots read every page and
its files, and keeps them from what connects to a machine (`/signal/` and the like). `/sitemap.xml`
has the public pages and every machine on display; one with `listed: false` is left out and its page
says `noindex`. An address the museum uses for nothing is a 404 with the app in it, which opens the
hall. A new page of the app needs its words in `PAGES` there and in `spa/src/data/pageTitle.ts`.

The front page has other addresses, one for each public link: `/go`, `/start` and so on
(`serve/links.py`). Each answers with the front page, names `/` as the canonical address
in its `Link` header, and becomes `/` in the address bar; the visit is counted under it.
The page shows for every address, every other site (its host name) and direct visitors how
many arrived, entered the 3D hall, explored it, opened a machine, used it with a click or
a key, and went further: printed, faxed, browsed the old web or wrote to HiveBot.
A visitor is in one row, that of what first brought them. An admin adds, names and
removes addresses there; the list is in `auth-state.json`. Give a new public link an
address of its own.

What a visit did is kept as single lines, `did(visit, t, what, of, n)` in `visits.db`: the
deed, the machine, room or page, and how many times (`serve/deeds.py` has the list). **There
is no field for a content, and none may be added**: no text, no file, no number dialled, no
address of a page of the old web. An open page tells of walking, cards, guides and taking
apart with its `/visit` beat (`did()` in `spa/src/data/presence.ts`). Faxes, prints, pages
of the old web and messages to HiveBot are read by `serve/lab_events.py`, in the operations
service, from the logs of the exchange, the proxy and the bots and from the printer's job
list. Those know a machine and no visitor, so a deed goes to whoever used that machine last
in the last five minutes, and is dropped when nobody did.

The numbers of YouTube and GitHub are `serve/outside.py`: the operations service asks once an
hour, since the web server may not call out, and `state/outside.db` keeps the readings. A
video counts when its title or description names the museum's host, and the front page
address in the description ties it to the visitors it brought. They are sums of those sites:
the page shows them beside the visitor counts and never as a step of the same funnel. With
`{"youtube_api_key": "..."}` in labhost's `/etc/kh/outside-keys.json` (root, mode 0600) the
YouTube Data API is asked, which has the comments too; without it the channel's public feed.

When what is collected changes, change "What the museum counts" on `/about` with it.

What holds for every request and response on **both** listeners is
`scripts/serve/http_guard.py`: one plain reading of the path (dot segments,
backslashes, control characters and encoded separators are a 400); a connection
that carries a second request only after a plain GET or HEAD; writes only from the
gallery's own pages (`Origin`); no CORS header; and the security headers. The
Content-Security-Policy allows the inline scripts of a document by the hash of the
bytes actually served, so editing `spa/index.html` needs no second change; an
inline event handler or a script from another host will not run.

The client-debug plane is split by DIRECTION, and the two halves sit on
opposite sides of this gate:

* **`GET /clientcmd`** — the poll a tab makes to ask "is there a command for
  me?" — is reachable by **any authenticated session**. Every visitor tab
  registers, so any session can be debugged, which is the whole point: the
  visitor whose stream just died is the one worth reaching, and they are never
  an operator. Polling confers nothing — the tab names its session id and the
  station it has open, and is answered with the live commands addressed to it.
* **`POST /clientcmd/admin`** — the enqueue, which is what ISSUES a command
  including arbitrary-JS `eval` — is in `BLOCKED_PREFIXES` and returns a flat
  404 here. Issuing is a box-side act: it needs a loopback peer *and* the
  operator token, so **no UI session has any path to command the server**,
  whatever credential it holds. `clientcmd.sh` posts to
  `https://127.0.0.1:8443` on the box and is unaffected.

This gives up issuing commands *from* a phone. It does not give up **debugging**
a phone, which is the thing that actually matters: a phone session is the
TARGET — it polls, receives the command and reports back — so touch and stylus
bugs are more reachable than before, not less, because every session now polls
rather than only an admin's own tab.

**2. The passkey** (`scripts/serve/auth/`). WebAuthn via Yubico's `fido2`, with
discoverable credentials so signing in is one tap and no username. Sessions are
random 256-bit tokens in an `HttpOnly; Secure; SameSite=Lax` cookie, stored
server-side as SHA-256 — the state file cannot be replayed into a login. Every
state-changing call must carry the `Origin` of the address it is sent to.

**3. The media-plane ticket** (`streamhost/src/session_ticket.rs`). This one is
easy to forget and the reason the other two are not enough. A station's QUIC
listener answers whoever reaches its UDP port, and a WebTransport session
carries the guest's **input** plane as well as its video — so with the ports
published, a login guarding only the UI would have been decorative: a stranger
could watch the exhibits *and type into them*. The authenticated gateway now
mints a short-lived HMAC ticket per connect and streamhost refuses any session
whose path does not carry a live one for that station. The ticket also says until
when the session may last and whether it only looks: the daemon closes it at that
time and drops the input of a session that only looks. A daemon that knows this says
`"ticket": 2` in its `signaling.json`; an older one gets the ticket it knows.

The ticket rides the signaling doc's existing `path` field, so the UI needed no
change. It is minted for LAN callers too — a daemon refuses unticketed sessions
from **any** source, so minting only for the public listener would have taken the
LAN gallery down. A daemon started **without** `SH_SESSION_KEY` refuses every
session; a bench rig with no gateway opts out with `SH_ALLOW_UNTICKETED=1`.
Stations get the key from the `streamhost@` drop-in and walk-in clones from the
broker, both out of `/etc/osgallery/stream-ticket.env`.

## Who gets in

The first person in redeems a **one-time 15-character master token**, which the
server mints on first start and prints to `https-server.log`. Redeeming it
creates the first admin and burns the token, so the "anyone can claim an empty
gallery" window closes on use rather than staying open until someone remembers.

Everyone after that needs an invite an admin issues at `/admin`. The name and
role are baked into the invite, so using one cannot promote anybody. Roles are
`admin` (also manages people) and `viewer` (the gallery). An admin always signs in
with a passkey: an admin's invite opens the passkey ceremony, once, instead of a
session, and only somebody who has a passkey can be made an admin. The last admin
cannot be deleted or demoted. The one exception is box-side, not a browser session:
`POST /auth/invite/issue`, gated identically to `/clientcmd/admin` (loopback
peer plus the operator token) and forced to `role: "viewer"`, lets automation
such as `scripts/dev/sim-invite-rotate.sh` refresh a standing credential with
no admin passkey ceremony (`docs/lab/clientcmd-admin-security.md`).

Codes are Crockford base32 — no character pair that is misread aloud, and a
documented mapping for the mistakes people do make (`I`/`L`→`1`, `O`→`0`). They
are stored only as SHA-256, so a lost code is re-issued, never recovered.

### An invite is a link, and the passkey is optional

`/admin` hands out both forms of the same code: the grouped code to read aloud,
and `https://gallery.example.com/login#<code>` with a copy button. Opening the
link **signs the holder in on the spot** — the account is created on first use,
with no passkey — and then offers a passkey, every visit, which is what they
need to keep access once the link expires. Declining is a real answer: they can
come back to the same URL until it lapses. A second visit says how many days are
left and why a passkey is worth making.

This makes the URL a bearer token, so it is bounded on three sides:

* it expires (`INVITE_TTL_SECS`, 7 days) and an admin can revoke it sooner —
  `/admin` shows whether anyone has opened it yet, which is what tells you
  whether revoking will lock somebody out. Revoking also ends every session the
  link opened; a session opened with a passkey stays;
* while the account has no passkey, its **session is capped at the invite's own
  expiry**, so access cannot outlive the link that granted it (a 30-day session
  minted on the invite's last day would have made the countdown a lie);
* the code rides the URL **fragment**, which browsers never send — it is absent
  from the access log, from every Referer, and from anything in between. Unlike
  the device-link page, `/login` deliberately does **not** strip it from the
  address bar: this link is meant to be kept and re-opened.

Deleting a person kills their link: the URL will not silently re-create the
account you just removed. And a viewer's invite has exactly one route in
(`/auth/invite/enter`) — the passkey ceremony refuses its code outright, so no
stale client can make a second account from a link that already has one.

## A second device for the same person

An account is a person, not a device, and it holds as many passkeys as they have
devices. Two ways to add one:

**From a device you are already signed in on** — `/account` → **Link another
device** shows a QR. Scan it with the new device and it creates a passkey on
*that* device for *this* account. The code lives **60 seconds**, is single-use,
and minting a new one kills the old; when the countdown runs out the QR is
replaced by a button to show a fresh one. It rides the URL's **fragment**, which
browsers never send to a server, so it stays out of the access log and out of
any Referer. Every role can do this — managing your own devices is not an admin
power.

**From the new device itself** — sign in with the iCloud/Google-synced passkey
over the browser's own cross-device (QR + Bluetooth) flow, then `/account` →
**Add a passkey for this device**. No link code needed.

What NOT to do: issuing a second *invite* for the same person creates a second
account with the same name. Invites make people; links make devices.

## Who has actually been in, and what they did

Two questions the passkey timestamps could not answer, and now can.

**"Has anyone been in lately?"** Resolving a session cookie stamps `lastSeenAt`
on the session and its user (`auth/store.py`). Before that, the newest thing in
the state file was an ENROLMENT — a session row written at sign-in, a credential
row written when a passkey is used — so somebody holding a live cookie could
browse for a month and leave no trace at all. On 2026-08-24 "have my invited
users been in?" was answerable only by inference from a 30-day-old session row.
The stamp is throttled to one write per five minutes per session, because it
runs on every gated request and every write rewrites the whole account database
with an `fsync` and a dated snapshot.

**"Which machines get used, and by whom?"** `scripts/serve/usage.py` counts
clicks and keystrokes. Two planes, and the split is in the STORAGE, not in the
UI:

| | route | who may read it | what it holds |
|---|---|---|---|
| aggregate | `GET /usage/stations.json` | any session (open on LAN) | per-station totals, no identities |
| per person | `POST /auth/usage/report` | **admins only** | per-person totals + their per-station breakdown |

A viewer's session therefore has no route to anybody's per-person numbers,
including their own — a future careless render cannot leak what it never
received. The aggregate is what the fleet table's **Use** column shows, so
"most-used machine" is answerable without anyone's name being involved.

The counts come from the BROWSER, because that is the only place they exist: the
input plane is WebTransport straight from the tab to the station's QUIC listener,
it never passes through this server, and the ticket that gates it carries a
station and an expiry but no identity. So read the scoreboard as a scoreboard and
not as an audit trail — a visitor reports their own numbers. The per-report caps
in `usage.py` bound how far one forged report can move a total; nothing bounds a
patient liar, and for a private gallery's scoreboard nothing needs to.

What is deliberately NOT counted, because counting it would drown out what people
actually did:

* **Releases** — a press and its release are one click.
* **Modifiers** — holding Shift is not a keystroke, and the char path synthesises
  a Shift around every shifted character, so counting them would make a capital
  letter worth twice a lowercase one.
* **Software-generated input** — a type-in demo puts hundreds of key edges on the
  wire from one click, and the win9x boot-modal dismissal types Esc and Enter on
  every connect with nobody touching anything. Both run inside
  `withSyntheticInput` (`spa/src/three/usageStats.ts`); the click that STARTED a
  demo is the act, and it is counted where it happens.
* **Pointer motion and the wheel** — a scoreboard wants deliberate acts.

`usage-stats.json` is its own file beside `auth-state.json`, never inside it: the
account database is irreplaceable and a counter written every few seconds has no
business sharing a file with it. Deleting a person deletes their counters with
them; their contribution to a station's total stays, because that total is the
machine's, not theirs.

## Operating it

```bash
# Who is in, and what is outstanding
ssh lab 'python3 -c "import json;d=json.load(open(\"/data/vms/streamhost/serve/auth-state.json\"));\
print([(u[\"name\"],u[\"role\"]) for u in d[\"users\"]])"'

# The master token (only ever printed once, at the start that minted it)
ssh lab 'grep BOOTSTRAP /data/vms/streamhost/serve/https-server.log | tail -1'

# Locked out? RESTORE first — the state file is the account database, and the
# server keeps a dated snapshot before the first write of each day.
ssh lab '/data/vms/streamhost/serve/reset-auth.sh --list'
ssh lab '/data/vms/streamhost/serve/reset-auth.sh --restore <file>'

# Only if starting over is genuinely what you want. NEVER `rm auth-state.json`:
# passkeys cannot be regenerated, so deleting it locks every enrolled device out
# forever. reset-auth.sh refuses a populated gallery unless forced, backs up
# either way, and prints how to undo itself.
ssh lab '/data/vms/streamhost/serve/reset-auth.sh --force'

# Who has actually used the gallery lately. lastSeenAt is stamped by USE, not
# only by signing in, so this is the answer the passkey and session timestamps
# could not give (everyone reads "never" until they next load a page).
ssh lab 'jq -r ".users[] | \"\(.name) \(.role) \(.lastSeenAt // \"never\")\"" \
  /data/vms/streamhost/serve/auth-state.json'

# What everyone has clicked and typed, per machine. /admin draws the same two
# tables — the scoreboard and the most-used machines — without the JSON.
ssh lab 'cat /data/vms/streamhost/serve/usage-stats.json'

# Outstanding device-link codes (there is at most one per account, ~60s each)
ssh lab 'python3 -c "import json;d=json.load(open(\"/data/vms/streamhost/serve/auth-state.json\"));\
print(d[\"links\"])"'

# Rejected sign-ins, with the real reason (the browser only sees a generic one)
ssh lab 'grep "\[auth\]" /data/vms/streamhost/serve/https-server.log | tail'

# Refused streams
ssh lab 'journalctl -u "streamhost@*" --since "10 min ago" | grep SESSION_REJECTED'

# Would every station accept the ticket the gateway mints for it? Run this after
# ANY change to the ticket, the key, or a station's id — a mismatch is invisible
# until a visitor reconnects and the exhibit appears to freeze.
ssh lab 'python3 /data/vms/streamhost/serve/check-stream-tickets.py'
```

The auth state is read once at startup and held in memory, so **editing
`auth-state.json` under a running server does nothing** (and will be overwritten
on the next write). Stop the service, edit, start.

## Rotating the secrets

### Backups

The file lies in `/data/vms/streamhost/serve/state/`, the web server's own
directory; `serve/auth-state.json` is a link to it. `auth-state.json` is the account database and has no other copy. The server
writes a dated snapshot beside it before the first change of each day (14 kept),
and `reset-auth.sh` takes a timestamped one before anything destructive. Neither
holds a usable secret — invite codes and session tokens are stored as hashes,
and passkey public keys are public — so they need no special handling beyond the
0600 they inherit.

| Secret | Where | Rotate by |
|---|---|---|
| Stream-ticket key | `serve/pki/stream-ticket.key` + `/etc/osgallery/stream-ticket.env` | Write a new value to both, `systemctl restart osgallery-https` and the stations. Both sides must change together — a mismatch refuses every session. |
| Session cookies | `auth-state.json` | Delete the `sessions` array (server stopped) to sign everyone out. Passkeys survive. |
| A device you lost | `/account` | Remove its passkey there. The server refuses to remove your last one; an admin can remove the whole account from `/admin`. |
| Forwarder token | `/etc/forwarder-agent/agent.env` on labhost, `/etc/forwarder/forwarder.env` on the edge | See the forwarder repo; both ends share one token. |
| WireGuard keys | `/etc/wireguard/wg0.conf` both ends | `wg genkey`, update the peer's `PublicKey`, redeploy the edge. |

## Reproducing it

Labhost side, from a checkout:

```bash
scripts/serve-https-spa.sh deploy        # UI + server + auth plane + lockfile
ssh lab 'bash /data/vms/streamhost/serve/install-https-service.sh'
```

`install-https-service.sh` builds the Python virtualenv from
`scripts/serve/requirements.txt` (hash-pinned, Dependabot-tracked) before
enabling the unit, and the unit re-syncs it on every start. The public listener
exists only because `PUBLIC_PORT` is set in the unit; unset it and the whole
public plane is gone, LAN untouched.

Edge side is the forwarder's own deploy, and its config has two homes.
Non-secret keys — `UDP_RELAY_PORT_RANGE` above all — live in that repo's
`deploy/site.env`, tracked in git: change it with one commit on `main` and CI
redeploys, no shell on the edge (that is how the range was widened to 54200 on
2026-08-09, then to 54511 on 2026-09-10 to give the walk-in clone pool its own
window — `scripts/serve/walkin/naming.py`, `docs/lab/walkin/CONTRACT-LEDGER.md`
§5.4). Secrets and box-local values (`UDP_RELAY_PEER_IP`,
`UDP_RELAY_PEER_PUBKEY`, the WireGuard private key, the agent token) stay in
`/etc/forwarder/forwarder.env` on the edge; `site.env` is sourced after it and
wins for the keys it sets. The tunnel itself is one entry in
`FORWARDER_TUNNELS`, written by `scripts/cloud-agents/box-endpoint-setup.sh`
(`GALLERY_HOST=` to unpublish).

## Testing it

```bash
# The passkey ceremonies, for real. DESTRUCTIVE: it spends the master token, so
# it needs an EMPTY deployment and refuses to run against one that has accounts.
# Do not clear a live gallery to satisfy it — that is how a real admin account
# with two enrolled devices was destroyed on 2026-08-05.
cd tests/e2e-live
PUBLIC_BOOTSTRAP_TOKEN=XXXXX-XXXXX-XXXXX npx playwright test -c e2e/publicAuth.config.ts

# The decisions around the ceremony, offline
ssh lab 'cd /data/vms/streamhost/serve && .venv/bin/python -m unittest discover -s auth -t . -p "test_*.py"'
```

The Playwright suite drives a CDP virtual authenticator, so its passkeys are
genuine WebAuthn: a pass also proves the tunnel, Caddy's certificate, the cookie
flags over the real TLS hop, and — in its last test — a live stream across the
UDP relay.

## The hardware plane: `/mfp/<station>/…`

A station that is a piece of office equipment (the HP M477, `hpm477`) has a
second plane beside the stream: doors, trays, paper, jams, power, toner, the
phone line, printing, scanning and the output bin, served by the unit's own
loopback front end, which has no auth. The origin
exposes it through `scripts/serve/mfp_route.py` — an allowlist, not a proxy.

| Who | Endpoints |
|---|---|
| Signed-in visitor (`viewer`/`admin`, the same for both) | GET `api/state`, `api/pages`, `api/line`, `api/screen.png`, `pages/<name>.png`; POST `api/touch`, `key`, `door`, `tray`, `paper`, `remove`, `phone` (`cord`, `hangup`, `ring`, `cng`), `take`, `feeder`, `power`, `jam`, `supplies`, `snmp`, `scan`, `print` |
| Everybody, while the visitor sign-in switch is at *not required* | the same as a signed-in visitor, rate-limited by address |
| Nobody | `api/shutdown`, `api/pace`, `api/events`, `/device/`, anything else: 404 |

Every printer feature is open to every invited visitor (operator decision
2026-12-20); the only two unrouted controls belong to the emulator, not the
printer: `api/shutdown` ends the unit for everyone and `api/pace` retimes the
emulator and with it every other station's printing. Same session as `/signal`
(the public gate refuses walk-in and anonymous roles first; no session is 401).
On the LAN listener every routed endpoint is open like the rest of the LAN;
there is no operator-token tier.
Every POST body is validated key by key (types, ranges, enums from the front
end's own tables) and the unit receives a re-serialised copy; page file names
must match `[A-Za-z0-9][A-Za-z0-9._-]*.png`. Rate limits are per session and
per class: touch/key 10/s (burst 20), GETs 30/s (burst 60), other visitor
controls (including power, jam, supplies, snmp) 2/s (burst 8), print and scan
0.2/s (burst 3 and 2), print bodies capped at 4 MiB; beyond that, 429 with
`Retry-After`. The upstream is `127.0.0.1:<mfpPort>` from the station's row in
`tiles.json` (the file `/signal/<id>.json` reads); `hpm477` defaults to 31477
until its registry row carries the field. `api/print` on a station whose
registry `retronet.planes` lists `print` does not use the front end (it has no raw
forward there): the route opens TCP to `printAddr`:9100 (the retronet address, emitted
into `tiles.json` by the generator), sends the validated bytes, half-closes, and
answers 202. Tests: `scripts/test_mfp_route.py`.

## Known limits

- **Browser support** is whatever WebTransport + WebCodecs support is: Chrome
  and Chromium-family everywhere, Firefox desktop. Firefox-Android has no
  `VideoDecoder` and gets the existing banner. Safari 26 (iOS/iPadOS 18.7+)
  has WebTransport + WebCodecs and streams since 2026-09-08 — it implements
  only the spec's `datagrams.createWritable()`, not the legacy `writable`
  Chromium still carries (`STREAM-DEBUGGING.md` §5, "Safari 26"). Safari 17
  has WebCodecs but no WebTransport and takes the native WebRTC fallback
  (`WEBRTC-PLATFORM.md`), as does any browser lacking either API.
- **One relay hop** of added latency for public visitors (~4.5 ms labhost↔edge, plus
  the visitor's own path to Helsinki). LAN visitors are unaffected — they still
  talk to the station directly.
- **The relay range is a firewall hole** to one host's ports, bounded by
  nftables to `54080-54511` and the single WireGuard peer. It carries no auth of
  its own; the ticket gate behind it is what makes that acceptable. Since
  2026-09-10 the top of it (256-511, port 54256-54511) is the walk-in clone
  pool's own window, not the production lineup's —
  `scripts/serve/walkin/naming.py` — so the lineup's own effective cap is
  `54080-54255`, one slot below where the pool begins.
- **A station outside that range is invisible to the public gallery and looks
  healthy from labhost.** UDP port is `54000 + slot`, so the range is also a cap
  on the lineup. When the edge was capped at `54130`, slots 131-134
  (`oricatmos`, `kc854`, `sinclairql`, `nextstep`) streamed fine on the LAN while
  the daemon never saw a single session: service active, ticket accepted,
  `/signal/<id>.json` returning a valid path, and nothing in the journal.
  `check-stream-tickets.py` cannot see this — it validates the ticket, not the
  path the packets take. It bit one more on 2026-09-02: `reactos` was carrying a
  `legacyPortException` on the pre-slot port 4433 in the belief that "the edge
  carries its own rule for them". It does not — the hole is a RANGE — so every
  public visitor got `Opening handshake failed` against a station that looked
  perfect from labhost. It now sits on its slot port like everything else, and
  the exception (and with it the escape hatch) is gone.
  `stations-registry.py` now fails validation for any
  production station whose `udpPort` falls outside `ports.publicRelayLow..High` in
  `registry/registry-v1.json`, which is the source of truth these three places
  must agree on: that key, `UDP_RELAY_PORT_RANGE` in the forwarder repo's
  `deploy/site.env` (which renders the edge's nftables rule on every deploy —
  the rule itself is derived, not authoritative), and this document.
- **The ticket is signed over the identity the DAEMON publishes in its
  `signaling.json`, not the signalling endpoint's key.** Those were two
  different names while `solaris` ran as `solariscde` and `aros` as `amigaos`,
  and signing with the endpoint key locked both stations out of every session for
  four hours on 2026-08-05 — which presented as "the exhibit froze after I
  clicked", because the open session kept working and only the next reconnect
  was refused. Both stations were renamed on 2026-08-10 and the registry now
  refuses an id that differs from its `stationDir`, so the two names agree by
  construction. The gateway still reads the daemon's, and
  `check-stream-tickets.py` still proves the relationship holds: the daemon is
  the authority on the identity it verifies against, and a station.env edited on
  labhost does not pass through the registry's gate.
- **The interaction counters are self-reported.** They are what a browser said it
  sent, not what a station received — see the section above. They are also
  browser-side state in one more sense: a visitor who blocks the request, or
  whose tab is killed between flushes, is under-counted by up to ~20 s of play.
- **`openvms` is flaky across restarts** (`dual-VM stack did not become ready`)
  and needs a retry — unrelated to any of this, but it will stop a fleet-wide
  promotion, so stop that station before a `--promote` and start it after.
