#!/usr/bin/env bash
# enable-exec.sh: put the exec channel (sh_tcp) into the live openbsd station.
# Its only card is a restrict=on SLIRP one, so the launcher forwards
# 127.0.0.1:5877 to the guest's 7788: start the station with that launcher first.
# The visitor's root xterm is used, cleared, and its ksh replaced: no text and no
# history stay. The pointer must be in it, as it is in the golden. The text
# consoles are no way in: the vesa server comes back from one with a black screen.
# Contract: docs/lab/EXEC-CHANNEL-SPEC.md. How: ../common/bsd-exec/enable.sh.
STATION=openbsd
HOST="${HOST:-127.0.0.1}"
PORT="${PORT:-5877}"
# shellcheck source=scripts/build-guests/common/bsd-exec/enable.sh
. "$(dirname "$0")/../common/bsd-exec/enable.sh"

type_install() {
  insert_cd
  # The first mount after a change of disc fails here, and the second works.
  type_text "mount -rt cd9660 /dev/cd0a /mnt;$INSTALL;exec ksh -l\n"
  eject_cd
}

enable_exec
