#!/bin/sh
# irix-print-hpm477-bake.sh — the IN-GUEST half of making irix a print client of
# hpm477 (the HP Color LaserJet Pro MFP M477fdw on the retronet, 10.99.0.50).
#
# Runs IN THE GUEST as root, on top of the v13 seed; idempotent. IRIX 6.5's own
# System V lp, with its own BSD remote-printing interface (model `netface`,
# NETTYPE=bsd): `lputil addnet` is what /usr/sbin/mkbsdnetpr runs, minus the
# prompts and the ping. The queue converts every job to PostScript on the IRIX
# side (CONVTYPE=PostScriptFile -> /usr/lib/print/lptops for text), so the
# printer only ever sees PostScript over LPD (515), remote queue name `raw`.
#
# Bake sequence (docs/guests/irix.md "Printing to hpm477"):
#   1. irix-serial-rig.sh boot <name> --chd irix65-apps-v13.chd
#   2. irix-serial-rig.sh exec <name> "<this file's body>"
#   3. irix-serial-rig.sh halt <name>; promote disk.chd as the next seed
#   4. capture-checkpoint.sh (the golden is a savestate paired with its disk)

# The printer is on-link (10.99.0.0/24): a hosts entry, no route.
grep -s '^10\.99\.0\.50[ 	]' /etc/hosts >/dev/null ||
  echo '10.99.0.50	hpm477	# HP Color LaserJet Pro MFP M477fdw, retronet print plane (LPD 515)' >>/etc/hosts

# The queue: local name hpm477 -> remote queue `raw` on host hpm477, BSD (LPD).
test -f /usr/spool/lp/interface/hpm477 || /usr/lib/lputil addnet hpm477 raw hpm477 bsd

# SYNC=0: hand the job off once the printer has it, instead of polling its LPD
# queue until the page is out. The printer is shared by the whole fleet and
# takes one job at a time; a synchronous queue holds every later job here
# behind that poll. A failed connect is still retried (MAXRETRY, every 2 min).
sed 's/^SYNC=1$/SYNC=0/' /usr/spool/lp/interface/hpm477 >/var/tmp/hpm477.if &&
  cat /var/tmp/hpm477.if >/usr/spool/lp/interface/hpm477 && rm -f /var/tmp/hpm477.if

# The system default destination, so `lp`/`lpr` with no -d and every desktop
# Print dialog land on it.
/usr/lib/lpadmin -dhpm477
/usr/bin/enable hpm477 >/dev/null 2>&1
/usr/lib/accept hpm477 >/dev/null 2>&1

# Read every piece of state back. IRIX 6.5's /usr/bin/grep has no -E.
# shellcheck disable=SC2196
egrep '^(HOSTNAME|HOSTPRINTER|NETTYPE|CONVTYPE|SYNC)=' /usr/spool/lp/interface/hpm477
grep hpm477 /etc/hosts
lpstat -d -a -p hpm477
