#!/usr/bin/env bash
# enable-exec.sh: put the exec channel (sh_tcp, port 7788 on em1) into the live
# pcbsd station. The Konsole belongs to "visitor", so root logs in on the second
# text console and the desktop is not touched.
# Contract: docs/lab/EXEC-CHANNEL-SPEC.md. How: ../common/bsd-exec/enable.sh.
STATION=pcbsd
HOST="${HOST:-10.99.0.29}"
PORT="${PORT:-7788}"
CDDEV=/dev/acd0
# shellcheck source=scripts/build-guests/common/bsd-exec/enable.sh
. "$(dirname "$0")/../common/bsd-exec/enable.sh"

# X runs on the fifth console, not the usual ninth: only four have a getty.
# HAL's watcher sleeps (signals 17 and 19 are STOP and CONT here) while the CD is
# in, or KDE opens "A new medium has been detected".
type_install() { vt_install alt-f5 'killall -17 hald-addon-storage' 'killall -19 hald-addon-storage'; }

enable_exec
