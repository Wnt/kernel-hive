#!/usr/bin/env bash
# serve-https-spa.sh  (SERVE agent — reproducible bring-up)
# ---------------------------------------------------------------------------
# Stand up the HTTPS serving plane for the Kernel Hive UI on the LAN so the
# page is a SECURE CONTEXT (required for WebTransport / WebCodecs), and expose
# SAME-ORIGIN signaling JSON for the registry's production streamhost stations.
#
# It deploys only the UI entries present in dist/ and leaves other webroot
# content in place and republishes boot/ (boot-replay videos, baked on the box —
# see publish_boot) from the box staging every time. It does not manage
# the streamhost station processes or any Proxmox guests.
#
# Runs from a workstation or the dev box (needs ssh to the host). Sub-commands:
#   build     npm run build in spa/
#   deploy    push built dist + server + ca script to the host
#   manifests publish generated tiles.json + gallery-manifest.json + boot/ (no UI build)
#   cert      mint/refresh the local-CA leaf on the host, pull rootCA.pem here
#   up        (cert + deploy-if-needed +) start the HTTPS server
#   down      stop the HTTPS server by pidfile
#   status    show the HTTPS server and signaling registry
#   trust     print the one-time macOS trust command for rootCA.pem
#   all       build + deploy + cert + up   (full reproducible bring-up)
#
# Endpoints when up:
#   UI      https://192.0.2.10:8443/
#   signal   https://192.0.2.10:8443/signal/<tile>.json
# ---------------------------------------------------------------------------
set -euo pipefail

# shellcheck disable=SC1091
. "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/lib/local-env.sh"

HOST="${HOST:-${SH_HOST_IP:-192.0.2.10}}"
LAN_IP="${LAN_IP:-${SH_HOST_IP:-192.0.2.10}}"
HTTPS_PORT="${HTTPS_PORT:-8443}"
# ssh transport, portable across machines:
#   * LAB_KEY set        -> explicit key + root@$HOST   (full override)
#   * ~/.ssh/lab_key     -> that key + root@$HOST       (default key location)
#   * otherwise          -> the 'lab' ssh_config alias  (Mac / dev box)
if [ -n "${LAB_KEY:-}" ]; then
  SSH="ssh -i $LAB_KEY -o StrictHostKeyChecking=no -o ConnectTimeout=10 root@$HOST"
elif [ -f "$HOME/.ssh/lab_key" ]; then
  SSH="ssh -i $HOME/.ssh/lab_key -o StrictHostKeyChecking=no -o ConnectTimeout=10 root@$HOST"
else
  SSH="ssh -o ConnectTimeout=10 lab"
fi

REPO="$(cd "$(dirname "$0")/.." && pwd)"
SPA_WEB="$REPO/spa"
DIST="$SPA_WEB/dist"
LOCAL_PKI="$REPO/scripts/serve/pki"
# All five published documents are RENDERED, never committed: resolved from
# registry/stations/*.json + registry/posters/*.md on the way out
# (stations-registry.py rendered()). publish_manifests re-renders before it reads.
TILES_SRC="$REPO/build/registry/tiles.json"
GALLERY_MANIFEST_SRC="$REPO/build/registry/gallery-manifest.json"
POSTER_DOCS_SRC="$REPO/build/registry/poster-docs.json"
GOLDEN_MANIFEST_SRC="$REPO/build/registry/golden-manifest.json"
FLEET_TABLE_SRC="$REPO/build/registry/fleet-table.json"

# host-side layout
SERVE_DIR="/data/vms/streamhost/serve"
BOX_REPO="${BOX_REPO:-/data/kernel-hive}" # the box checkout (scripts/dev/box-repo.sh)
WEBROOT="$SERVE_DIR/webroot"
ASSETS_LIVE="$SERVE_DIR/assets-live.txt" # the files of the build in use (lib/install-dist.sh)
HOST_PKI="$SERVE_DIR/pki"
TILES="$SERVE_DIR/tiles.json"
SRV_PY="$SERVE_DIR/osgallery-https-server.py"
CLIENTCMD_SH="$SERVE_DIR/clientcmd.sh"
CA_SH="$SERVE_DIR/gen-local-ca.sh"
RESET_SH="$SERVE_DIR/reset-tile.sh"
DARKLAUNCH_PY="$SERVE_DIR/darklaunch-station.py"
PIDFILE="/run/osgallery-https.pid"
LOGFILE="/var/log/osgallery-https.log"

msg() { echo "[serve-https] $*"; }

# ---------------------------------------------------------------------------
build() {
  command -v npm >/dev/null || {
    msg "ERROR: npm not on PATH (needed to build the SPA)"
    exit 1
  }
  msg "building SPA (npm run build) in $SPA_WEB"
  (cd "$SPA_WEB" && npm run build)
  [ -f "$DIST/index.html" ] || {
    msg "ERROR: build produced no dist/index.html"
    exit 1
  }
  msg "built -> $DIST"
}

# ---------------------------------------------------------------------------
# `deploy()` does NOT rebuild. It publishes whatever dist/ happens to be there,
# so it first refuses a dist that is older than the sources it was built from.
check_dist_is_publishable() {
  local newer
  # Deploying yesterday's bundle and reading today's behaviour into it is the
  # mistake this catches. Scoped to what vite actually consumes, so an
  # unrelated docs edit never blocks a deploy.
  newer="$(find "$SPA_WEB/src" "$SPA_WEB/index.html" "$SPA_WEB/package.json" \
    "$SPA_WEB/vite.config.ts" -newer "$DIST/index.html" -print -quit 2>/dev/null || true)"
  if [ -n "$newer" ]; then
    if [ -n "${ALLOW_STALE_DIST:-}" ]; then
      msg "WARNING: $DIST is older than the SPA sources (e.g. $newer)."
      msg "         Deploying anyway — ALLOW_STALE_DIST is set."
    else
      msg "ERROR: refusing to deploy — $DIST is older than the SPA sources."
      msg "       Newer than the build: $newer"
      msg "       Rebuild first:  $0 build"
      msg "       To publish an intentionally older bundle: ALLOW_STALE_DIST=1 $0 deploy"
      exit 1
    fi
  fi
}

deploy() {
  [ -f "$DIST/index.html" ] || {
    msg "ERROR: no built dist; run '$0 build' first"
    exit 1
  }
  check_dist_is_publishable
  # scripts/dev/stage.sh builds a preview into this SAME dist/ with
  # vite base=/staging/<name>/, so a deploy that follows a stage ships a bundle
  # whose asset paths AND router basename point at the staging path — the live
  # gallery then renders NOTHING. (Done exactly that on 2026-08-23.) The
  # production build is the only one whose entry script is rooted at /assets/.
  if ! grep -q 'src="/assets/' "$DIST/index.html"; then
    msg "ERROR: $DIST was not built for the production base."
    msg "       Its entry script is: $(grep -o 'src="[^\"]*"' "$DIST/index.html" | head -1)"
    msg "       A stage.sh preview leaves a staged dist behind. Rebuild first:"
    msg "         (cd spa && npm run build)"
    exit 1
  fi
  # The 3D museum's models are not in dist/: the bundle names a release of them.
  python3 "$REPO/scripts/dev/publish-hall.py" check --ssh "$SSH" || exit 1
  msg "deploying dist + server to $HOST:$SERVE_DIR"
  $SSH "mkdir -p $WEBROOT $HOST_PKI"
  # Timestamped safety tar of what this deploy replaces: the top-level entries of
  # dist/. The rest of the webroot (hall/, staging/, boot/) is left as it is, so a copy
  # of it would only fill the pool. Keep the newest 3. The way back is
  #   tar xzf webroot-ui-<epoch>.tar.gz -C webroot
  # and the bundle in it finds its models, because a hall/<release> is never overwritten.
  msg "backing up what is replaced -> $SERVE_DIR/webroot-ui-<epoch>.tar.gz (keep 3)"
  (cd "$DIST" && find . -mindepth 1 -maxdepth 1 -print0) | $SSH "set -e; cd $WEBROOT; \
    old=\$(mktemp); trap 'rm -f \"\$old\"' EXIT; \
    while IFS= read -r -d '' name; do \
      if [ \"\$name\" = ./assets ] && [ -f $ASSETS_LIVE ]; then \
        while IFS= read -r one; do [ ! -f \"assets/\$one\" ] || printf './assets/%s\\0' \"\$one\"; done <$ASSETS_LIVE; \
        [ ! -d assets/generated ] || printf './assets/generated\\0'; \
      elif [ -e \"\$name\" ]; then printf '%s\\0' \"\$name\"; fi; \
    done >\"\$old\"; \
    if [ -s \"\$old\" ]; then \
      tar czf $SERVE_DIR/webroot-ui-\$(date +%s).tar.gz --null -T \"\$old\"; \
      ls -1t $SERVE_DIR/webroot-ui-*.tar.gz | tail -n +4 | xargs -r rm -f; \
    else echo '[serve-https] nothing to back up'; fi"
  # Extract to a staging dir, then replace only top-level entries shipped by
  # dist/; the hashed files of earlier builds stay a while for the pages that are
  # open (lib/install-dist.sh). Unrelated webroot content (notably boot/) remains
  # untouched.
  #
  # .map files ARE shipped here (no --exclude). vite.config.ts's
  # `sourcemap: true` writes a `//# sourceMappingURL=` comment into the
  # shipped JS, and it needs a map to actually resolve at that URL. This is
  # deliberate, not an oversight: the built bundle already serves
  # unauthenticated (only the app shell at '/' is passkey-gated — verified:
  # `/assets/index-*.js` returns 200 with no session, `/` returns 401 — see
  # docs/PUBLIC-GALLERY.md), and the source is the openly-public kernel-hive
  # GitHub repo, so a map reveals nothing the repo doesn't already. A browser
  # only fetches a .map when its devtools is open, so this costs an ordinary
  # visitor nothing.
  tar czf - -C "$DIST" . | $SSH "set -e; \
    stage=\$(mktemp -d '$SERVE_DIR/.spa-deploy.XXXXXX'); \
    trap 'rm -rf \"\$stage\"' EXIT; \
    tar xzf - -C \"\$stage\"; \
    bash -c $(printf '%q' "$(cat "$REPO/scripts/lib/install-dist.sh")") install-dist \"\$stage\" $WEBROOT $ASSETS_LIVE"
  # ship the serving plane and operator helper
  $SSH "cat > $SRV_PY" <"$REPO/scripts/serve/osgallery-https-server.py"
  # The route modules the server IMPORTS, shipped from the same tree as the
  # server itself. box-deploy carries them too (they are tracked pairs), but a
  # deploy that ships a new server against an older signal_route.py/config.py
  # fails at IMPORT — and a serving unit that will not start takes the LAN
  # gallery down with the public one. That is the B1 failure shape from
  # docs/lab/walkin/PREFLIGHT.md, one level along: ship them together.
  for _mod in config.py hosts.py loadtest.py capacity.py links.py search_pages.py station_access.py turns.py visits.py visit_report.py visit_feeds.py deeds.py outside.py lab_events.py hostload.py http_guard.py signal_route.py restore.py tracing.py probes.py deploy_hint.py ops_client.py ops_protocol.py ops_server.py station_docs.py walkin_plane.py mfp_route.py mfp_activity.py print_activity_route.py station_prints.py station_sounds.py; do
    $SSH "cat > $SERVE_DIR/$_mod" <"$REPO/scripts/serve/$_mod"
  done
  $SSH "cat > $CLIENTCMD_SH && chmod +x $CLIENTCMD_SH" <"$REPO/scripts/serve/clientcmd.sh"
  $SSH "cat > $CA_SH && chmod +x $CA_SH" <"$REPO/scripts/serve/gen-local-ca.sh"
  # The server shells out to this for POST /restore/<osId>, so it has to travel
  # with the server that calls it — it is a tracked box-sync pair, and leaving it
  # out of deploy meant a fix in the repo silently never reached labhost.
  $SSH "cat > $RESET_SH && chmod +x $RESET_SH" <"$REPO/scripts/serve/reset-tile.sh"
  # The public gallery's plane: the auth package the server imports, the
  # sign-in/people pages it serves, the walk-in broker package, and the
  # lockfile + venv builder its unit runs as ExecStartPre. These travel WITH
  # the server for the same reason reset-tile.sh does — the server fails to
  # import half a deploy.
  # Replaced wholesale, not merged: a module dropped from the repo must not
  # linger on labhost, where the package would happily keep importing it.
  #
  # THE THREE NAMES IN THIS rm -rf ARE CODE DIRECTORIES, AND THE LIST MUST NOT
  # GROW TOWARDS ITS SIBLINGS. `$SERVE_DIR` also holds `auth-state.json` — every
  # account, every passkey credential, every walk-in handle, and the walk-in
  # access switch — plus its dated rotations. It is state of record, not a
  # deploy artifact: a golden can be recaptured, but a passkey cannot be
  # regenerated and a walk-in handle IS the account. Nothing in this script may
  # delete, materialize or overwrite it, and anything that treats $SERVE_DIR as
  # a replaceable tree (a future content-addressed release layout, say) has to
  # enumerate what in it is NOT part of the deploy first — or the swap is a
  # delete. Same for `darklaunch.d/`. See docs/PUBLIC-GALLERY.md and the guarded
  # reset-auth.sh, which exists because the reflex it prevents is `rm` here.
  msg "shipping the auth plane"
  tar czf - -C "$REPO/scripts/serve" --exclude __pycache__ auth authui walkin |
    $SSH "set -e; rm -rf $SERVE_DIR/auth $SERVE_DIR/authui $SERVE_DIR/walkin; tar xzf - -C $SERVE_DIR"
  $SSH "cat > $SERVE_DIR/requirements.txt" <"$REPO/scripts/serve/requirements.txt"
  $SSH "cat > $SERVE_DIR/requirements.in" <"$REPO/scripts/serve/requirements.in"
  $SSH "cat > $SERVE_DIR/sync-venv.sh && chmod +x $SERVE_DIR/sync-venv.sh" <"$REPO/scripts/serve/sync-venv.sh"
  # The guarded account reset. It must live ON labhost, because the failure mode
  # it exists to prevent is someone reaching for `rm auth-state.json` there.
  $SSH "cat > $SERVE_DIR/reset-auth.sh && chmod +x $SERVE_DIR/reset-auth.sh" <"$REPO/scripts/serve/reset-auth.sh"
  $SSH "cat > $SERVE_DIR/check-stream-tickets.py" <"$REPO/scripts/serve/check-stream-tickets.py"
  # The dark-launch tool travels WITH the serving plane because publish_manifests
  # calls it on every publish (see reapply_darklaunch). Its docstring has always
  # said "run ON THE BOX"; until now nothing put it there.
  $SSH "cat > $DARKLAUNCH_PY" <"$REPO/scripts/dev/darklaunch-station.py"
  $SSH "cat > $SERVE_DIR/pen-trace.py" <"$REPO/scripts/serve/pen-trace.py"
  $SSH "cat > $SERVE_DIR/key-trace.py" <"$REPO/scripts/serve/key-trace.py"
  publish_manifests
  publish_boot
  msg "deployed."
}

# Republish the boot-replay assets (/boot/<id>/boot.mp4 … + /boot/index.json).
# They are baked ON labhost (scripts/coldboot/, staging /data/vms/streamhost/
# boot-rec/) and never enter git or the Vite bundle, so nothing off-box can
# restore them — and a wholesale webroot swap once dropped the whole tree,
# leaving every boot-video station 404ing for a week. gen-boot-manifest.sh is an
# idempotent rsync + index merge, so running it on every deploy costs nothing
# and makes the published tree a function of the staging dir again. No staging
# on this box (fresh install) is not an error; a failing publish is.
publish_boot() {
  msg "republishing boot-replay assets from the box staging -> $WEBROOT/boot/"
  $SSH "set -e; \
    staging=/data/vms/streamhost/boot-rec; gen=$BOX_REPO/scripts/coldboot/gen-boot-manifest.sh; \
    ls \"\$staging\"/*/boot.json >/dev/null 2>&1 || { echo '[serve-https] no staged boot recordings on this box; boot/ left as is'; exit 0; }; \
    test -x \"\$gen\" || { echo \"[serve-https] ERROR: \$gen missing — sync the box checkout (scripts/dev/box-repo.sh)\" >&2; exit 1; }; \
    WEBROOT=$WEBROOT \"\$gen\""
}

# Publish the two registry-generated runtime JSON documents with atomic per-file
# replacement. This is independent of deploy(): ordinary new stations need no Vite build.
# Re-overlay every declared dark launch onto the two documents publish_manifests
# has just rewritten from the registry.
#
# THE INCIDENT. Both documents are rendered whole from the registry, so
# publishing them dropped every row a dark launch had added — and a dark launch
# is how a wave shows the operator an install at /os/<id> before the station is
# a registry row. Every landing therefore took down every OTHER wave in flight
# (seven of them, on pcbsd's landing, 2026-09-03), silently, and each of those
# waves had to notice and re-run `publish` itself. The workaround was a line in
# the landing checklist; this is the fix, and it is here rather than in the
# landing tool because ANY publish wipes them, not only a landing's.
#
# The declarations in serve/darklaunch.d/ now carry the rows they added, so the
# re-overlay needs no rig and no wave session. Never fatal: a gallery that is
# published but missing an overlay is a degraded dark launch, not a broken
# gallery, and the message says which station to re-publish.
reapply_darklaunch() {
  $SSH "set -e; \
    [ -d $SERVE_DIR/darklaunch.d ] || exit 0; \
    tool=$DARKLAUNCH_PY; \
    [ -f \"\$tool\" ] || tool=$BOX_REPO/scripts/dev/darklaunch-station.py; \
    [ -f \"\$tool\" ] || { echo '[serve-https] WARNING: no darklaunch-station.py on the box; overlays NOT restored' >&2; exit 0; }; \
    python3 \"\$tool\" reapply --serve-root $SERVE_DIR" ||
    msg "WARNING: dark-launch re-overlay failed — /os/<id> views of in-flight waves may be gone" >&2
}

# A checkout that does not contain what the box runs re-publishes OLDER
# declarations over newer ones. 2026-10-04: a sibling wave's worktree,
# branched before amstradcpc went host-native, republished all five documents
# two minutes after the cutover; golden-manifest.json said resetMode=loadvm
# again and the station's Restore button failed on a qmp.sock that no longer
# exists. So publish only from a checkout whose history contains the box's
# deployed main commit (box-deploy.sh writes it to .deployed-rev).
# PUBLISH_STALE_OK=1 overrides, for the day that is really what you want.
assert_not_behind_box() {
  [ "${PUBLISH_STALE_OK:-0}" = 1 ] && return 0
  local rev branch
  rev="$($SSH "cat /data/vms/streamhost/.deployed-rev 2>/dev/null" || true)"
  branch="$(sed -n 's/^branch=//p' <<<"$rev")"
  rev="$(sed -n 's/^sha=//p' <<<"$rev")"
  if [ -z "$rev" ] || [ "$branch" != main ]; then
    msg "note: the box's .deployed-rev names no main commit — publishing without the staleness check"
    return 0
  fi
  if ! git -C "$REPO" merge-base --is-ancestor "$rev" HEAD 2>/dev/null; then
    msg "ERROR: this checkout does not contain the box's deployed main ${rev:0:8}: its runtime documents would"
    msg "       revert newer station declarations. Merge origin/main first (PUBLISH_STALE_OK=1 overrides)."
    exit 1
  fi
}

publish_manifests() {
  # None of these has a committed copy to go stale: render them now, from the
  # registry, and publish those bytes. A registry that no longer validates fails
  # HERE, with the live serving plane untouched.
  assert_not_behind_box
  msg "rendering the runtime documents from the registry"
  python3 "$REPO/scripts/stations-registry.py" render >/dev/null || {
    msg "ERROR: render failed (registry does not validate) — nothing published"
    exit 1
  }
  for src in "$TILES_SRC" "$GALLERY_MANIFEST_SRC" "$POSTER_DOCS_SRC" "$GOLDEN_MANIFEST_SRC" "$FLEET_TABLE_SRC"; do
    [ -f "$src" ] || {
      msg "ERROR: render produced no $src"
      exit 1
    }
  done
  msg "publishing runtime manifests -> $SERVE_DIR"
  $SSH "mkdir -p $WEBROOT"
  $SSH "set -e; tmp=$TILES.tmp; cat > \"\$tmp\"; mv \"\$tmp\" $TILES" <"$TILES_SRC"
  $SSH "set -e; tmp=$WEBROOT/gallery-manifest.json.tmp; cat > \"\$tmp\"; mv \"\$tmp\" $WEBROOT/gallery-manifest.json" <"$GALLERY_MANIFEST_SRC"
  # Poster prose is runtime data too: the UI fetches /poster-docs.json before
  # falling back to its bundled copy, so publishing here is what makes a poster
  # edit live without a Vite build.
  $SSH "set -e; tmp=$WEBROOT/poster-docs.json.tmp; cat > \"\$tmp\"; mv \"\$tmp\" $WEBROOT/poster-docs.json" <"$POSTER_DOCS_SRC"
  # The /fleet table (tier, emulator, kiosk, I/O paths per station) is rendered
  # from the same registry; publish it beside the gallery manifest.
  $SSH "set -e; tmp=$WEBROOT/fleet-table.json.tmp; cat > \"\$tmp\"; mv \"\$tmp\" $WEBROOT/fleet-table.json" <"$FLEET_TABLE_SRC"
  # reset-tile.sh reads this to find each station's resetMode, so a station missing
  # here has a dead "Restore to golden" button. It went stale for irix and the
  # box copy simply had no entry, which reads as `unknown osId` at reset time.
  $SSH "set -e; tmp=$SERVE_DIR/golden-manifest.json.tmp; cat > \"\$tmp\"; mv \"\$tmp\" $SERVE_DIR/golden-manifest.json" <"$GOLDEN_MANIFEST_SRC"
  msg "published tiles.json + webroot/gallery-manifest.json + webroot/poster-docs.json + webroot/fleet-table.json + golden-manifest.json"
  reapply_darklaunch
}

cert() {
  msg "minting/refreshing local-CA leaf on the host"
  $SSH "mkdir -p $HOST_PKI; test -x $CA_SH || { mkdir -p $SERVE_DIR; }"
  # make sure the generator is present even if deploy() wasn't run yet
  $SSH "cat > $CA_SH && chmod +x $CA_SH" <"$REPO/scripts/serve/gen-local-ca.sh"
  $SSH "PKI=$HOST_PKI LAN_IP=$LAN_IP bash $CA_SH"
  mkdir -p "$LOCAL_PKI"
  $SSH "cat $HOST_PKI/rootCA.pem" >"$LOCAL_PKI/rootCA.pem"
  msg "root CA pulled -> $LOCAL_PKI/rootCA.pem"
  trust
}

trust() {
  cat <<EOF

  ── TRUST THE LOCAL CA (one time, on this Mac) ─────────────────────────────
  sudo security add-trusted-cert -d -r trustRoot \\
    -k /Library/Keychains/System.keychain "$LOCAL_PKI/rootCA.pem"

  Chrome reads the macOS System keychain, so this trusts the HTTPS SPA:
    https://$LAN_IP:$HTTPS_PORT/
  Then fully quit + reopen Chrome. (To undo: 'sudo security delete-certificate
  -c "KernelHive Local CA" /Library/Keychains/System.keychain'.)
  ───────────────────────────────────────────────────────────────────────────
EOF
}

up() {
  # ensure cert + files exist on host
  $SSH "test -f $HOST_PKI/leaf.crt && test -f $SRV_PY && test -f $WEBROOT/index.html" ||
    {
      msg "host not fully provisioned; running cert + deploy first"
      cert
      deploy
    }
  $SSH "test -f $TILES && test -f $WEBROOT/gallery-manifest.json" || publish_manifests

  msg "starting HTTPS SPA server on $LAN_IP:$HTTPS_PORT (systemd if installed, else pidfile $PIDFILE)"
  $SSH bash -s <<EOF
set -e
# Prefer the reboot-surviving systemd supervisor when it is installed; the
# detached pidfile path below is the fallback for boxes without the unit.
if systemctl cat osgallery-https.service >/dev/null 2>&1; then
  systemctl restart osgallery-https.service
  for _ in \$(seq 20); do ss -ltnH "sport = :$HTTPS_PORT" | grep -q . && break; sleep 1; done
  if ss -ltnp 2>/dev/null | grep -q ":$HTTPS_PORT "; then
    echo "[serve-https] up via systemd osgallery-https.service"; exit 0
  fi
  echo "[serve-https] systemd start FAILED; journal tail:"
  journalctl -u osgallery-https.service --no-pager --lines 8; exit 1
fi
if [ -f "$PIDFILE" ] && kill -0 "\$(cat $PIDFILE)" 2>/dev/null; then
  echo "[serve-https] already running (pid \$(cat $PIDFILE))"; exit 0
fi
WEBROOT=$WEBROOT SIGNAL_CONFIG=$TILES BIND_IP=0.0.0.0 PORT=$HTTPS_PORT \
  CERT=$HOST_PKI/leaf.crt KEY=$HOST_PKI/leaf.key SIGNAL_HOST=$LAN_IP \
  nohup python3 $SRV_PY >$LOGFILE 2>&1 &
echo \$! > $PIDFILE
sleep 1
if kill -0 "\$(cat $PIDFILE)" 2>/dev/null; then
  echo "[serve-https] up (pid \$(cat $PIDFILE))"
else
  echo "[serve-https] FAILED; log tail:"; tail -8 $LOGFILE; exit 1
fi
EOF

  echo
  msg "READY:"
  msg "  SPA     https://$LAN_IP:$HTTPS_PORT/"
  msg "  signal  https://$LAN_IP:$HTTPS_PORT/signal/<tile>.json  (tiles: /signal/index.json)"
}

down() {
  msg "stopping HTTPS server (systemd if installed, else pidfile)"
  $SSH bash -s <<EOF
if systemctl cat osgallery-https.service >/dev/null 2>&1; then
  systemctl stop osgallery-https.service && echo "[serve-https] stopped systemd osgallery-https.service (still enabled for boot)"
  exit 0
fi
if [ -f "$PIDFILE" ] && kill -0 "\$(cat $PIDFILE)" 2>/dev/null; then
  kill "\$(cat $PIDFILE)" && echo "[serve-https] stopped (pid \$(cat $PIDFILE))"
else echo "[serve-https] not running"; fi
rm -f $PIDFILE
EOF
}

status() {
  $SSH bash -s <<EOF
if systemctl cat osgallery-https.service >/dev/null 2>&1; then
  systemctl --no-pager --lines 0 status osgallery-https.service || true
  ss -ltnp 2>/dev/null | grep ":$HTTPS_PORT" || true
elif [ -f "$PIDFILE" ] && kill -0 "\$(cat $PIDFILE)" 2>/dev/null; then
  echo "[serve-https] HTTPS RUNNING pid \$(cat $PIDFILE)  https://$LAN_IP:$HTTPS_PORT/"
  ss -ltnp 2>/dev/null | grep ":$HTTPS_PORT" || true
else echo "[serve-https] HTTPS STOPPED"; fi
echo "--- signal tiles ---"; cat $TILES 2>/dev/null || echo "(no tiles.json)"
EOF
}

case "${1:-up}" in
  build) build ;;
  deploy) deploy ;;
  manifests)
    publish_manifests
    publish_boot
    ;;
  cert) cert ;;
  trust) trust ;;
  up) up ;;
  down) down ;;
  status) status ;;
  all)
    build
    deploy
    cert
    up
    ;;
  *)
    echo "Usage: $0 {build|deploy|manifests|cert|trust|up|down|status|all}"
    exit 2
    ;;
esac
