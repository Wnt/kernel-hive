#!/bin/bash
# =============================================================================
# stations/mvs38/x3270-session.sh — the visitor's 3270, INSIDE the container.
#
# This is KH_TERM_CLIENT_CMD for the shared heritage-terminal runtime: it is
# exec'd once the two-condition readiness gate has passed, it owns the window
# the museum publishes, and the container lives exactly as long as it does.
#
# It is a wrapper rather than a bare `exec x3270` because the exhibit's rest
# scene is not "a connected 3270" — it is the ISPF PRIMARY OPTION MENU, and
# MVS will not get there on its own. A 3270 is a block-mode terminal: Hercules
# paints its own device logo on the screen and VTAM says nothing at all until
# something is sent to it, so a station that only started a client would open
# on a static logo and answer nothing a visitor typed until they guessed both
# `TSO` and a TK5 userid. So this script starts x3270, drives the logon through
# x3270's OWN scripting interface, and then hands the session over.
#
# WHY x3270if AND NOT KEYSTROKES: every wait below is on the screen's actual
# text (`Ascii()`), never on a sleep. x3270if reads what the 3270 data stream
# put on the screen, which is the same content the framebuffer then shows, and
# it can distinguish `ENTER USERID` from `ENTER CURRENT PASSWORD` — a
# lit-pixel or "did it change" wait cannot, and this sequence has four
# consecutive screens that differ by one line. The script port is bound on the
# CONTAINER's loopback behind --private-network, so it claims nothing on the
# host and no visitor can reach it.
#
# The password is NOT in this file and not anywhere in the repository: it is
# read from $WORK/tso.pass, which the outer launcher copies from a box-local
# file (MVS38_TSO_PASS_FILE) that is never committed. With no such file the
# script still starts the terminal and simply leaves it at the VTAM screen —
# a degraded exhibit, not a broken one.
# =============================================================================
set -uo pipefail

WORK=/work
DISP="${SH_X11_DISPLAY:?}"
PORT="${MVS38_PORT:-3270}"
SPORT="${MVS38_SCRIPT_PORT:-4001}"
FONT="${MVS38_FONT:-3270-20}"
MODEL="${MVS38_MODEL:-3279-2-E}"
TITLE="${MVS38_WINTITLE:-MVS 3.8j}"
USER_ID="${MVS38_TSO_USER:-HERC01}"
# The whole logon, all steps and retries together. It must end before the outer
# launcher stops waiting for logon.ok (MVS38_PANEL_TRIES, 300 s), and both must
# fit in the unit's 600 s start limit after a slow IPL.
TIMEOUT="${MVS38_LOGON_TIMEOUT_S:-270}"
KEYMAP_RES="$(awk '!/^#/ && NF { printf "%s\\n", $0 }' "$WORK/kh.keymap")"

rm -f "$WORK/logon.ok"

x3270 -display "$DISP" -model "$MODEL" -efont "$FONT" -charset us \
  -keymap kh -xrm "*keymap.kh: $KEYMAP_RES" \
  -scriptport "$SPORT" \
  -xrm "*title: $TITLE" -xrm "*iconName: $TITLE" \
  -xrm '*menuBar: false' -xrm '*keypadOn: false' -xrm '*scrollBar: false' \
  -xrm '*font: fixed' -xrm '*labelFont: fixed' \
  -xrm '*visualBell: true' \
  "127.0.0.1:$PORT" &
XPID=$!
trap 'kill -TERM "$XPID" 2>/dev/null || true' EXIT TERM INT

xif() { timeout 15 x3270if -t "$SPORT" "$@" 2>/dev/null; }
screen() { xif 'Ascii()'; }

# the script port comes up a moment after the process does
for _ in $(seq 1 120); do
  kill -0 "$XPID" 2>/dev/null || {
    echo "mvs38-session: x3270 exited at startup" >&2
    exit 1
  }
  [ -n "$(xif 'Query(Model)')" ] && break
  sleep 0.25
done

# The step the screen is on, read from its LAST non-blank lines: TSO scrolls in
# line mode, so an answered prompt stays on the screen above the next one.
step() {
  local s tail
  s="$(screen)"
  case "$s" in *'ISPF primary option menu'*) echo menu && return ;; esac
  tail="$(grep -o '.*[^[:space:]]' <<<"$s" | tail -2)"
  case "$tail" in
    *'NOT RECOGNIZED'*) echo refused ;;
    *PASSWORD*) echo password ;;
    # REENTER follows a userid TSO does not know, such as a second, late `TSO`.
    *'ENTER USERID'* | *'REENTER -'*) echo userid ;;
    *[[:space:]]'***' | '***') echo more ;;
    *) echo other ;;
  esac
}

# Is the keyboard waiting for the host (the X clock)? x3270 QUEUES actions sent
# in that state and plays them into whatever screen comes next, so a retry then
# would clear or mistype the very prompt it is waiting for.
busy() { [ "$(xif -s 1)" = L ]; }

# Hercules paints its logo on every new connection: the first write to a screen.
wait_paint() { # $1 seconds
  local end=$((SECONDS + $1))
  while [ -z "$(screen | tr -d ' \n')" ]; do
    [ "$SECONDS" -lt "$end" ] || return 1
    sleep 1
  done
}

# Ask VTAM for a TSO logon. MEASURED 2026-12-23 on a clone: input sent before
# VTAM owns the terminal is not refused but LOST, and VTAM then ignores that
# connection for good, also after it is up. Only a new connection cures it, so
# every silent attempt starts with one. Clear is not decoration either: the
# logo's fields are PROTECTED, so typing into them only locks the keyboard
# (X SYSTEM); Clear blanks the screen locally and unlocks it.
ask_vtam() { # $1 attempt, $2 step on the screen
  echo "mvs38-session: asking VTAM for TSO, attempt $1 (screen: $2)"
  if [ "$1" -gt 1 ] && [ "$2" != refused ]; then
    xif 'Reset()' >/dev/null
    xif 'Disconnect()' >/dev/null
    xif "Connect(127.0.0.1:$PORT)" >/dev/null
    wait_paint 15 || return 0
  fi
  xif 'Clear()' >/dev/null
  xif 'String("TSO")' >/dev/null
  xif 'Enter()' >/dev/null
}

# One loop, one deadline. Each pass reads the screen and answers the step it
# finds; the next screen is the only proof an answer arrived. The same step still
# showing after `wait` seconds is answered again, and TSO is asked for until
# ENTER USERID is on the screen: TCAS says it is initialized before VTAM routes
# logons, and on a loaded box a `TSO` sent at once met INPUT NOT RECOGNIZED,
# which was then a visitor's first screen (2026-12-23): the keyboard was still
# locked, so VTAM got the Enter without the text.
RETRY="${MVS38_LOGON_RETRY_S:-15}"
logon() {
  local end s last='' sent=0 wait="$RETRY" tries=0 asked=0
  end=$((SECONDS + TIMEOUT))
  wait_paint "$TIMEOUT" || return 1
  while [ "$SECONDS" -lt "$end" ]; do
    s="$(step)"
    [ "$s" = menu ] && return 0
    # Answered and not yet moved on, or past ENTER USERID and TSO is working.
    if { [ "$s" = "$last" ] && [ $((SECONDS - sent)) -lt "$wait" ]; } ||
      { [ "$s" = other ] && [ "$asked" = 1 ]; }; then
      sleep 1
      continue
    fi
    wait="$RETRY"
    case "$s" in
      userid | password)
        # Still the host's turn: the answer is on its way, a second one would
        # land in the next prompt.
        if busy; then
          sleep 1
          continue
        fi
        asked=1
        if [ "$s" = userid ]; then
          xif "String(\"$USER_ID\")" >/dev/null
        else
          xif "String(\"$(cat "$WORK/tso.pass")\")" >/dev/null
        fi
        xif 'Enter()' >/dev/null
        ;;
      # The site welcome and a TK5 fortune each end in a `***` "press Enter"
      # page before ISPLOGON starts ISPF. How many is a TK5 customisation.
      more)
        busy || xif 'Enter()' >/dev/null
        wait=1
        ;;
      *)
        asked=0
        tries=$((tries + 1))
        ask_vtam "$tries" "$s"
        # Wait longer each time: a new connection must not cut off a slow answer.
        [ "$s" = refused ] && wait=2 || wait=$((RETRY * tries))
        s=other
        ;;
    esac
    last="$s"
    sent=$SECONDS
    sleep 1
  done
  return 1
}

if [ -s "$WORK/tso.pass" ]; then
  if logon; then
    : >"$WORK/logon.ok"
    echo "mvs38-session: logged on as $USER_ID, ISPF primary option menu is on screen"
  else
    echo "mvs38-session: WARNING — the scripted TSO logon did not reach ISPF;" \
      "the terminal is live but the rest scene is wrong" >&2
    screen >&2
  fi
else
  echo "mvs38-session: no $WORK/tso.pass — leaving the terminal at the VTAM screen" >&2
fi

wait "$XPID"
