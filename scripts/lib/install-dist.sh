#!/usr/bin/env bash
# install-dist.sh STAGE WEBROOT LIVE_LIST [DAYS]: puts a built SPA (STAGE) in place.
#
# Every top-level entry of the build takes the place of the one in WEBROOT, but for
# assets/: those files are named after their content, and a page that was open during a
# deploy still asks for the ones of its own build (the 3D museum's code, a paper guide).
# So they stay for DAYS after the last deploy that found them in use, and only then go.
# LIVE_LIST names the files of the build in use, for the next deploy. A folder in assets/
# (generated/, without content hashes) goes with the build it came with.
#
# What is replaced is left in STAGE/.replaced, for the caller to remove with STAGE, which
# has to be on the same filesystem. The page itself comes last, after all it asks for.
#
# serve-https-spa.sh deploy runs this on labhost; scripts/test_install_dist.py tests it.
set -euo pipefail
stage="${1:?}" webroot="${2:?}" live="${3:?}" days="${4:-7}"
replaced="$stage/.replaced"
mkdir -p "$replaced/assets"

# put FROM NAME: NAME is a path in the webroot
put() {
  [ ! -e "$webroot/$2" ] || mv -- "$webroot/$2" "$replaced/$2"
  mv -- "$1" "$webroot/$2"
}

if [ -d "$stage/assets" ]; then
  mkdir -p "$webroot/assets"
  # In use until this moment, however long ago they were built.
  if [ -f "$live" ]; then
    while IFS= read -r name; do
      [ ! -f "$webroot/assets/$name" ] || touch -- "$webroot/assets/$name"
    done <"$live"
  else
    find "$webroot/assets" -maxdepth 1 -type f -exec touch {} +
  fi
  for src in "$stage"/assets/*; do
    name="${src##*/}"
    if [ -d "$src" ]; then
      put "$src" "assets/$name"
    else
      printf '%s\n' "$name"
      touch -- "$src"
      mv -f -- "$src" "$webroot/assets/$name"
    fi
  done >"$live.new"
  mv -f -- "$live.new" "$live"
  find "$webroot/assets" -maxdepth 1 -type f -mtime "+$((days - 1))" -delete
fi

for src in "$stage"/* "$stage"/.[!.]*; do
  name="${src##*/}"
  case "$name" in assets | .replaced | index.html) continue ;; esac
  [ -e "$src" ] || [ -L "$src" ] || continue
  put "$src" "$name"
done
[ ! -f "$stage/index.html" ] || mv -f -- "$stage/index.html" "$webroot/index.html"
