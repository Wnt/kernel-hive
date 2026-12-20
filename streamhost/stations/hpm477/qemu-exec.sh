#!/bin/bash
# qemu-exec.sh — the `--qemu` the HP M477 front end runs instead of the bare
# binary (station hpm477). It is exec'd by the emulator project's live-unit
# supervisor (hw-emu/harness/live/liveunit.py, via lib/machine.py) with the
# whole hp-neptune command line, and adds what a streamhost station needs.
#
# WHY a wrapper and not --qemu-arg: lib/machine.py appends its own
# `-display none` AFTER the machine arguments (--qemu-arg lands among those),
# and QEMU keeps the last -display, so `--qemu-arg=-display ...` is silently
# overridden. It also refuses `-qmp` in the machine arguments (it owns the QMP
# it drives the unit with). Here we:
#   - turn its `-display none` into `-display dbus,p2p=on` (streamhost captures
#     the LCD — the machine's only graphic console, Console_0 — over D-Bus p2p);
#   - add a second QMP monitor for streamhost/labctl at $HPM477_RT/qmp.sock
#     (-chardev + -object monitor-qmp; the supervisor keeps its own socketpair QMP);
#   - add -pidfile $HPM477_RT/qemu.pid and the seccomp sandbox.
# Remove once the emulator side ships E1 (a station mode with these options).
set -euo pipefail
: "${HPM477_QEMU:?HPM477_QEMU (the real qemu-system-arm)}"
: "${HPM477_RT:?HPM477_RT (runtime dir for qmp.sock and qemu.pid)}"

args=()
prev=''
for a in "$@"; do
  if [ "$prev" = -display ] && [ "$a" = none ]; then
    a='dbus,p2p=on'
  fi
  args+=("$a")
  prev="$a"
done
rm -f "$HPM477_RT/qmp.sock"
exec "$HPM477_QEMU" "${args[@]}" \
  -name "streamhost-${HPM477_ID:-hpm477}" \
  -sandbox "${HPM477_SANDBOX:-on,obsolete=deny,elevateprivileges=deny,spawn=deny,resourcecontrol=deny}" \
  -chardev "socket,id=shqmp,path=$HPM477_RT/qmp.sock,server=on,wait=off" \
  -object monitor-qmp,id=shmon,chardev=shqmp \
  -pidfile "$HPM477_RT/qemu.pid"
