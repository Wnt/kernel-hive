#!/usr/bin/env bash
# enable-exec.sh: put the exec channel (sh_tcp, port 7788 on em0) into the live
# freebsd411 station. Root logs in on the second text console; the desktop and
# its Konsole are not touched.
# Contract: docs/lab/EXEC-CHANNEL-SPEC.md. How: ../common/bsd-exec/enable.sh.
STATION=freebsd411
HOST="${HOST:-10.99.0.35}"
PORT="${PORT:-7788}"
# QEMU adds no empty CD drive to a machine whose disk is a scsi-hd.
MEDIA=keyboard
# shellcheck source=scripts/build-guests/common/bsd-exec/enable.sh
. "$(dirname "$0")/../common/bsd-exec/enable.sh"

type_install() { vt_install alt-f9; }

enable_exec
