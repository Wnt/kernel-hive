#!/bin/bash
# streamhost/stations/hpm477/qemu-streamhost.sh — PLACEHOLDER, fails closed.
#
# The real launcher is written on branch hpm477-rig (H3/H5 of
# docs/lab/HPM477-STATION-BRIEF.md): the emulator project's box-local QEMU
# (qemu-system-arm, machine hp-neptune, TCG) under its live front end, as an
# unprivileged user, -sandbox on, presenting qmp.sock + qemu.pid in the station
# dir. This file exists only because the registry entry names a verbatim
# launcher; the merge replaces it. It starts nothing.
#
# Device ledger the real launcher must carry (registry runtime.qemu):
#   -machine hp-neptune -accel tcg -smp 1
#   -device usb-bcm43143,port=1 -global hp-neptune-faxspi.gpio-in=2
#   -display dbus,p2p=on  -sandbox on
#   -qmp unix:$D/qmp.sock,server=on,wait=off  -pidfile $D/qemu.pid
echo "hpm477: placeholder launcher — the real one lands from branch hpm477-rig" >&2
exit 1
