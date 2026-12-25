#!/bin/bash
# kh-gallery-prepare.sh — what has to stand before the gallery's web server
# starts: its user, the directory it may write to, and its packet rule. RUNS ON
# labhost, AS ROOT, before every start of kh-gallery-ops.service, which starts
# before osgallery-https.service.
#
# The web server writes in ONE directory, serve/state/. Its files used to lie
# beside the code; one still found there is newer than the copy in state/ (an
# older server wrote it) and is moved in, and a link stays at the old path for
# the tools that read it. auth-state.json is the account database: it is moved,
# never copied, never deleted.
set -euo pipefail

SERVE="${SERVE:-/data/vms/streamhost/serve}"
STATE="$SERVE/state"
WEB_USER=kh-gallery
READERS_GID="${READERS_GID:-1000}" # the development container's operator reads the telemetry
RETRONET=10.99.0.0/16              # the museum network; printers there take raw jobs on 9100

getent passwd "$WEB_USER" >/dev/null || systemd-sysusers /etc/sysusers.d/kh-gallery.conf

install -d -o "$WEB_USER" -g "$READERS_GID" -m 2750 "$STATE"

shopt -s nullglob
move_in() {
  local old="$1" name="${1##*/}"
  [ -f "$old" ] && [ ! -L "$old" ] || return 0
  mv -fT -- "$old" "$STATE/$name"
  chown -h "$WEB_USER:$READERS_GID" "$STATE/$name"
}

# A database and its journal travel together, the journal first: an interrupted
# move must never leave a journal beside a link.
for db in analytics coverage traces logs vitals; do
  for part in db-wal db-shm db; do move_in "$SERVE/$db.$part"; done
  [ -e "$SERVE/$db.db" ] || [ ! -e "$STATE/$db.db" ] || ln -s "state/$db.db" "$SERVE/$db.db"
done
for file in "$SERVE"/auth-state.*.json "$SERVE"/clientlog.jsonl.1; do move_in "$file"; done
for name in auth-state.json usage-stats.json clientlog.jsonl clientcmd.json clientcmd-audit.jsonl; do
  move_in "$SERVE/$name"
  [ -e "$SERVE/$name" ] || [ ! -e "$STATE/$name" ] || ln -s "state/$name" "$SERVE/$name"
done

# Previews are unpacked by root; the web server has to be able to enter.
[ ! -d "$SERVE/webroot/staging" ] || chmod a+rx "$SERVE/webroot/staging"

# Shared helper code the walk-in package imports. The installer's umask can leave
# the directory closed to everyone but root, and the server then cannot start.
[ ! -d /usr/local/lib/labctl ] || chmod a+rx /usr/local/lib/labctl

# Out of this process: answers to whoever called, this machine's own services,
# and print jobs. Nothing else is a call it has any reason to make.
nft -f - <<RULES
table inet kh_gallery_egress
delete table inet kh_gallery_egress
table inet kh_gallery_egress {
  chain output {
    type filter hook output priority filter; policy accept;
    meta skuid $(id -u "$WEB_USER") jump web
  }
  chain web {
    ct direction reply accept
    oifname "lo" accept
    ip daddr $RETRONET tcp dport 9100 accept
    counter reject
  }
}
RULES
