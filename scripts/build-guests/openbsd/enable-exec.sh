#!/usr/bin/env bash
# enable-exec.sh: put the exec channel (sh_tcp) into the live openbsd station.
# Its only card is a restrict=on SLIRP one, so the launcher forwards
# 127.0.0.1:5877 to the guest's 7788: start the station with that launcher first.
# The visitor's root xterm is used, cleared, and its ksh replaced: no text and no
# history stay. The keyboard follows the pointer, which the golden keeps in xedit:
# it goes to the xterm for the typing, and back to the same pixel. The text
# consoles are no way in: the vesa server comes back from one with a black screen.
# Contract: docs/lab/EXEC-CHANNEL-SPEC.md. How: ../common/bsd-exec/enable.sh.
STATION=openbsd
HOST="${HOST:-127.0.0.1}"
PORT="${PORT:-5877}"
# shellcheck source=scripts/build-guests/common/bsd-exec/enable.sh
. "$(dirname "$0")/../common/bsd-exec/enable.sh"

# A rehearsal away from the lab puts its own tool here.
POINT="${POINT:-$(dirname "$0")/../../dev/station-click.py}"
BACK="${BACK:-300 650}"

type_install() {
  "$POINT" "$STATION" 300 250 --move >/dev/null
  insert_cd
  # The first mount after a change of disc fails here, and the second works.
  type_text "mount -rt cd9660 /dev/cd0a /mnt;$INSTALL;exec ksh -l\n"
  eject_cd
  # shellcheck disable=SC2086 # x and y
  "$POINT" "$STATION" $BACK --move >/dev/null
}

enable_exec
