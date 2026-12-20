#!/bin/bash
# hpm477 checkpoint recapture: `qemu-streamhost.sh checkpoint` sources this file
# and calls recapture(). Not run on its own: it uses the launcher's variables
# (ID, CKPT, STATE, UI_PORT, PACE, PKG, RUN_USER, BINDS_TO, COLD_NEXT, SELF).
# shellcheck disable=SC2154  # all set by qemu-streamhost.sh before sourcing
# RECAPTURE: `qemu-streamhost.sh checkpoint` (as root, on labhost, the station's
# own env: a rig sets its HPM477_* as for `start`). Redo it after EVERY re-pin
# (binary, firmware, seed) and whenever --pace or a --qemu-arg device changes:
# the launcher then cold-boots until it is done (it says so in the journal).
#   1. cold-boots the station (COLD_NEXT; restarts $BINDS_TO, or `start` on a rig);
#   2. waits for /api/state.responsive, then WARMS THE SCANNER (station-5): a
#      cold-booted scanner answers no scan job for ~40 s after Ready and says
#      nothing about it, while a checkpoint made after one delivered scan to the
#      browser answers the first job at once. So: a library document on the
#      glass, one scan to the browser (75 dpi grey) until it is delivered and its
#      JPEG checked, the glass emptied again and checked empty, the feeder checked
#      empty. Then it presses Home, waits until the panel holds still, and
#      REFUSES unless: power on, phase ready, responsive, no firmware
#      reset, every door closed, tray 2 in, no jam, nothing in the paper path or
#      being converted, the launcher's pace, and the panel equal to the home-screen
#      reference "$CKPT.home.png" (box-local; on the first recapture the script
#      saves the panel as "$CKPT.candidate.png" and stops: look at it, rename it);
#   3. `live.py checkpoint` into the state dir (the unit pauses ~4.5 s), installs
#      it as $CKPT (root:$RUN_USER, not world-readable) keeping the old one as
#      $CKPT.prev, and restarts again to PROVE the resume (resumed_from = $CKPT,
#      responsive). Not proven: the new one goes to $CKPT.failed and the old one
#      comes back. Proven: $CKPT.prev is removed (rule 6: retire after proof).
api() { curl -fsS -m 10 "http://127.0.0.1:$UI_PORT/api/$1" "${@:2}"; }
restart_station() {
  if [ -n "$BINDS_TO" ]; then
    systemctl restart "$BINDS_TO"
  else
    "$SELF" start
  fi
}
# One delivered scan to the browser, then an empty glass: the scanner's power-on
# work done before the checkpoint is taken. Verified, or the recapture stops.
warm_scanner() {
  local t0 r
  t0="$(date +%s)"
  api glass -X POST -H 'Content-Type: application/json' -d '{"original":"chart"}' >/dev/null || {
    echo "checkpoint: REFUSED: cannot put a document on the glass (POST /api/glass)" >&2
    return 1
  }
  api scan -X POST -H 'Content-Type: application/json' \
    -d '{"dest":"browser","source":"glass","color":"grey","res":75,"duplex":false}' >/dev/null || {
    echo "checkpoint: REFUSED: the scan to the browser was not accepted (POST /api/scan)" >&2
    return 1
  }
  r=""
  # the first scan of a cold unit took 45-61 s (NOTES station-5 C.2)
  for _ in $(seq 1 150); do
    sleep 2
    r="$(api state 2>/dev/null | python3 -c 'import json,sys; print((json.load(sys.stdin).get("scan") or {}).get("state") or "")' 2>/dev/null || true)"
    [ "$r" = running ] || break
  done
  api state >"$STATE/ck-scan.json"
  api scans >"$STATE/ck-scans.json"
  api glass -X POST -H 'Content-Type: application/json' -d '{"original":null}' >/dev/null || {
    echo "checkpoint: REFUSED: cannot take the document off the glass" >&2
    return 1
  }
  api originals >"$STATE/ck-originals.json"
  python3 - "$STATE/ck-scan.json" "$STATE/ck-scans.json" "$STATE/ck-originals.json" "$UI_PORT" "$(($(date +%s) - t0))" <<'PYSCAN' || return 1
import json, sys, urllib.request
st, scans, orig = (json.load(open(p)) for p in sys.argv[1:4])
port, took = sys.argv[4], sys.argv[5]
scan, bad = st.get('scan') or {}, []
if scan.get('state') != 'done' or not scan.get('files'):
    bad.append('the warm-up scan did not deliver: %s' % scan)
else:
    f = scan['files'][0]
    data = urllib.request.urlopen('http://127.0.0.1:%s%s' % (port, f), timeout=10).read()
    if data[:2] != b'\xff\xd8' or len(data) < 2000:
        bad.append('the warm-up scan %s is not a JPEG of a page (%d bytes)' % (f, len(data)))
    rec = (scans.get('scans') or [{}])[-1]
    if rec.get('original') != 'chart':
        bad.append('the warm-up scan is of %r, not the document put on the glass' % rec.get('original'))
if (orig.get('glass') or {}).get('original') is not None:
    bad.append('the glass is not empty: %s' % orig.get('glass'))
if orig.get('feeder'):
    bad.append('the feeder is not empty: %s' % orig.get('feeder'))
if orig.get('runtime') is not True:
    bad.append('the scanner does not take originals while it runs (runtime %s): not the E4 binary?' % orig.get('runtime'))
for b in bad:
    print('checkpoint: REFUSED: ' + b, file=sys.stderr)
if not bad:
    print('checkpoint: scanner warmed: %s delivered in %s s (%s jobs), %s s with the glass steps; glass and feeder empty'
          % (scan['files'][0], scan.get('s'), scan.get('jobs'), took), file=sys.stderr)
sys.exit(1 if bad else 0)
PYSCAN
}
# Responsive, or the firmware HALTED on one of its own checks (station-7:
# /api/state firmware.error.halted; a "49 Service Error" that waits for the power
# switch): then at once, with its evidence kept (watchdog.sh keep_evidence). The
# timeout stays as the backstop for a start that is only slow.
# READY_VCLOCK: the guest time (s) at the first poll that saw phase ready. The
# front end names no field for Ready's guest time, and its clock sample is at
# most ~2 s old, so this is Ready's guest time to within a poll.
READY_VCLOCK=""
wait_responsive() { # $1 = timeout s
  local r err
  READY_VCLOCK=""
  for _ in $(seq 1 $(($1 / 2))); do
    r="$(api state 2>/dev/null | python3 -c 'import json,sys; d=json.load(sys.stdin); print("%s %s %s" % (d.get("phase"), d.get("responsive"), (d.get("clock") or {}).get("vclock_s")))' 2>/dev/null || true)"
    case "$r" in ready\ *\ [0-9]*) [ -n "$READY_VCLOCK" ] || READY_VCLOCK="${r##* }" ;; esac
    [ "${r% *}" = "ready True" ] && return 0
    err="$(halted_error)"
    if [ -n "$err" ]; then
      echo "checkpoint: the firmware halted (a service error; evidence $(keep_evidence "$err"))" >&2
      return 1
    fi
    sleep 2
  done
  echo "checkpoint: not responsive after $1 s (phase/responsive: ${r:-none})" >&2
  return 1
}
# The firmware's one risky moment of a boot is the Wi-Fi access point's start,
# ~85-100 s of guest time after Ready: a good boot creates two WPS threads
# there, a bad one asserts ("49 Service Error"), depending on leftover memory,
# traffic and load (emulator project, 2026-12-20). A checkpoint taken before it
# hands that risk to EVERY resume; one taken after it never meets it again. So:
# wait until the guest clock is Ready + HPM477_CK_AFTER_READY_S (180), with the
# phase ready, no firmware reset and no firmware.error all the way (an error,
# halted or not, fails at once: the caller power-cycles). The front end shows
# no sign of the access-point start itself (no state field, event or debug-port
# string: docs/guests/hpm477.md "Reset"), so guest time is the measure.
# Bounded by HPM477_CK_PAST_AP_WALL_S (600) of wall time for a slow guest.
CK_AFTER_READY_S=""
wait_past_ap() { # $1 = Ready's guest time (s)
  local want="${HPM477_CK_AFTER_READY_S:-180}" t0 r err
  t0="$(date +%s)"
  CK_AFTER_READY_S=""
  echo "checkpoint: waiting for guest time $1 + $want s (past the Wi-Fi access point's start), firmware.error absent" >&2
  while [ $(($(date +%s) - t0)) -lt "${HPM477_CK_PAST_AP_WALL_S:-600}" ]; do
    r="$(api state 2>/dev/null | python3 -c '
import json, sys
d = json.load(sys.stdin)
err = (d.get("firmware") or {}).get("error")
if err:
    print("ERR " + json.dumps(err, sort_keys=True))
elif d.get("reboots"):
    print("ERR " + json.dumps({"class": "reset", "reboots": d.get("reboots")}))
elif d.get("phase") != "ready":
    print("ERR " + json.dumps({"class": "phase", "phase": d.get("phase")}))
else:
    print("OK %s" % (d.get("clock") or {}).get("vclock_s"))' 2>/dev/null || true)"
    case "$r" in
      ERR\ *)
        err="${r#ERR }"
        echo "checkpoint: the firmware failed $(($(date +%s) - t0)) s into the wait: $err (evidence $(keep_evidence "$err"))" >&2
        return 1
        ;;
      OK\ [0-9]*)
        if python3 -c 'import sys; sys.exit(0 if float(sys.argv[1]) >= float(sys.argv[2]) + float(sys.argv[3]) else 1)' "${r#OK }" "$1" "$want"; then
          CK_AFTER_READY_S="$(python3 -c 'import sys; print(round(float(sys.argv[1]) - float(sys.argv[2]), 1))' "${r#OK }" "$1")"
          echo "checkpoint: past the access point's start: guest time ${r#OK } s, $CK_AFTER_READY_S s after Ready ($1 s), no firmware error; waited $(($(date +%s) - t0)) s" >&2
          return 0
        fi
        ;;
    esac
    sleep 2
  done
  echo "checkpoint: guest time not at Ready + $want s within ${HPM477_CK_PAST_AP_WALL_S:-600} s (last: ${r:-none})" >&2
  return 1
}
recapture() {
  local ck_tmp="$STATE/ck.new" prev a b t
  [ -n "$CKPT" ] || {
    echo "checkpoint: HPM477_CHECKPOINT is empty for $ID" >&2
    return 2
  }
  # A cold boot under a loaded box can end in the firmware's "49 Service Error /
  # Turn off then on" (live, 2026-12-20, load ~26: Ready, then the guest at 0.014
  # of real time and never responsive). The cure is the one on the panel: power
  # it off and on, i.e. cold-boot again. Never capture that scene (the home-screen
  # check below refuses it as well).
  local try ok=""
  for try in $(seq 1 "${HPM477_CK_TRIES:-3}"); do
    echo "checkpoint: cold-booting $ID (try $try)" >&2
    touch "$COLD_NEXT"
    restart_station
    if ! wait_responsive "${HPM477_CK_RESPONSIVE_S:-240}"; then
      api screen.png >"/run/kh-$ID.ck-not-responsive-$try.png" 2>/dev/null || true
      echo "checkpoint: try $try: halted or not responsive (the panel: /run/kh-$ID.ck-not-responsive-$try.png, kept: the next launch replaces the unit dir); power-cycling" >&2
      continue
    fi
    if [ -n "$(python3 -c 'import json,sys
d=json.load(open(sys.argv[1])); print(1 if d.get("resumed_from") else "")' "$STATE/unit/live/state.json")" ]; then
      echo "checkpoint: the unit resumed instead of cold-booting; refusing" >&2
      return 1
    fi
    [ -n "$READY_VCLOCK" ] || {
      echo "checkpoint: REFUSED: no guest time seen at Ready (/api/state clock.vclock_s)" >&2
      return 1
    }
    warm_scanner || return 1
    if wait_past_ap "$READY_VCLOCK"; then
      ok=1
      break
    fi
    echo "checkpoint: try $try: the firmware failed before Ready + ${HPM477_CK_AFTER_READY_S:-180} s guest time; power-cycling" >&2
  done
  [ -n "$ok" ] || {
    echo "checkpoint: REFUSED: no cold boot got past Ready + ${HPM477_CK_AFTER_READY_S:-180} s guest time without a firmware error in ${HPM477_CK_TRIES:-3} tries; the station keeps its old checkpoint" >&2
    return 1
  }
  api key -X POST -H 'Content-Type: application/json' -d '{"key":"home"}' >/dev/null
  # Condition wait: two pictures of the panel 1 s apart are the same.
  a=""
  for _ in $(seq 1 30); do
    sleep 1
    b="$(api screen.png | sha256sum)"
    [ "$a" = "$b" ] && break
    a="$b"
  done
  api screen.png >"$STATE/ck-screen.png"
  api state >"$STATE/ck-state.json"
  python3 - "$STATE/ck-state.json" "$STATE/ck-screen.png" "$CKPT.home.png" "$PACE" <<'PYCHECK' || return 1
import json, os, shutil, struct, sys, zlib

def png_rgb(path):
    """Decode an 8-bit RGB/RGBA PNG (what the front end and QEMU write) to rows of bytes."""
    data = open(path, 'rb').read()
    pos, idat, w = 8, b'', None
    while pos < len(data):
        n, typ = struct.unpack('>I4s', data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + n]
        if typ == b'IHDR':
            w, h, depth, ctype = struct.unpack('>IIBB', body[:10])
            assert depth == 8 and ctype in (2, 6), 'PNG %s: depth %d colour type %d' % (path, depth, ctype)
            bpp = 3 if ctype == 2 else 4
        elif typ == b'IDAT':
            idat += body
        pos += 12 + n
    raw, stride, rows, prev = zlib.decompress(idat), w * bpp, [], bytearray(w * bpp)
    for y in range(h):
        f, line = raw[y * (stride + 1)], bytearray(raw[y * (stride + 1) + 1:(y + 1) * (stride + 1)])
        for i in range(stride):
            a = line[i - bpp] if i >= bpp else 0
            b, c = prev[i], (prev[i - bpp] if i >= bpp else 0)
            if f == 1: line[i] = (line[i] + a) & 255
            elif f == 2: line[i] = (line[i] + b) & 255
            elif f == 3: line[i] = (line[i] + (a + b) // 2) & 255
            elif f == 4:
                p = a + b - c; pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                line[i] = (line[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        rows.append(bytes(line[j] for j in range(stride) if j % bpp < 3))
        prev = line
    return w, h, rows

state_p, screen_p, ref_p, pace = sys.argv[1:5]
d = json.load(open(state_p))
hw, eng, pages, speed = d.get('hw') or {}, d.get('engine') or {}, d.get('pages') or {}, d.get('speed') or {}
bad = []
if d.get('power') != 'on' or d.get('phase') != 'ready' or d.get('responsive') is not True:
    bad.append('power %s, phase %s, responsive %s' % (d.get('power'), d.get('phase'), d.get('responsive')))
if d.get('reboots'):
    bad.append('%s firmware resets in this power cycle' % d.get('reboots'))
if any((hw.get('doors') or {}).values()) or hw.get('tray2_out'):
    bad.append('a door is open or tray 2 is out: %s' % hw)
if eng.get('jammed') or eng.get('stopped') or eng.get('stuck'):
    bad.append('engine jammed/stopped/sheets stuck: %s' % {k: eng.get(k) for k in ('jammed', 'stopped', 'stuck')})
if (eng.get('last') or [{}])[-1].get('event') == 'sheet-picked':
    bad.append('a sheet is in the paper path (last engine event sheet-picked)')
if pages.get('captured', 0) != pages.get('converted', 0) + pages.get('failed', 0):
    bad.append('pages being converted: %s' % pages)
if hw.get('pace') is not None or str(speed.get('pace')) != pace:
    bad.append('pace %s (page %s), the launcher pins %s' % (speed.get('pace'), hw.get('pace'), pace))
if not os.path.exists(ref_p):
    cand = ref_p[:-len('.png')] + '.candidate.png'
    shutil.copyfile(screen_p, cand)
    bad.append('no home-screen reference %s: the panel now is saved as %s; look at it, and if it is the home '
               'screen rename it to %s and run this again' % (ref_p, cand, ref_p))
else:
    w1, h1, r1 = png_rgb(screen_p)
    w2, h2, r2 = png_rgb(ref_p)
    if (w1, h1) != (w2, h2):
        bad.append('panel %dx%d, reference %dx%d' % (w1, h1, w2, h2))
    else:
        diff = sum(1 for y in range(h1) for x in range(0, w1 * 3, 3) if r1[y][x:x + 3] != r2[y][x:x + 3])
        if diff > w1 * h1 // 100:                  # 1 %: the status line may change, the screen may not
            bad.append('the panel is not the home screen: %d of %d pixels differ from %s (now: %s)' % (
                diff, w1 * h1, ref_p, screen_p))
for b in bad:
    print('checkpoint: REFUSED: ' + b, file=sys.stderr)
sys.exit(1 if bad else 0)
PYCHECK
  rm -rf "$ck_tmp"
  python3 -I "$PKG/hw-emu/harness/live/live.py" checkpoint --unit "$STATE/unit" --dir "$ck_tmp" || return 1
  rm -rf "$CKPT.new"
  cp -a "$ck_tmp" "$CKPT.new"
  rm -rf "$ck_tmp"
  chown -R "root:$RUN_USER" "$CKPT.new"
  chmod -R u=rwX,g=rX,o= "$CKPT.new"
  cp "$STATE/ck-screen.png" "$CKPT.new/screen-at-checkpoint.png"
  # Box-local sidecar: Ready's guest time and how far past it the capture was
  # (checkpoint.json vclock_ns is the capture's guest time).
  printf '{"ready_vclock_s": %s, "after_ready_s_at_wait": %s, "after_ready_wanted_s": %s}\n' \
    "$READY_VCLOCK" "$CK_AFTER_READY_S" "${HPM477_CK_AFTER_READY_S:-180}" >"$CKPT.new/kh-ready.json"
  chmod 0640 "$CKPT.new/kh-ready.json"
  chown "root:$RUN_USER" "$CKPT.new/kh-ready.json"
  prev=""
  if [ -d "$CKPT" ]; then
    rm -rf "$CKPT.prev"
    mv "$CKPT" "$CKPT.prev"
    prev="$CKPT.prev"
  fi
  mv "$CKPT.new" "$CKPT"
  echo "checkpoint: installed $CKPT; proving the resume" >&2
  t="$(date +%s)"
  restart_station
  if [ "$(python3 -c 'import json,sys
d=json.load(open(sys.argv[1])); print((d.get("resumed_from") or {}).get("dir") or "")' "$STATE/unit/live/state.json" 2>/dev/null)" = "$CKPT" ] &&
    wait_responsive 120; then
    echo "checkpoint: PROVEN: resumed from $CKPT, responsive $(($(date +%s) - t)) s after the restart" >&2
    rm -rf "$CKPT.prev"
    return 0
  fi
  echo "checkpoint: the new checkpoint did NOT resume; it is kept as $CKPT.failed" >&2
  rm -rf "$CKPT.failed"
  mv "$CKPT" "$CKPT.failed"
  [ -n "$prev" ] && mv "$prev" "$CKPT"
  restart_station
  return 1
}
