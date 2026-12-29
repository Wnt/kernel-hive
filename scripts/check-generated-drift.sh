#!/usr/bin/env bash
# scripts/check-generated-drift.sh — the generated-file drift gate.
#
# Every generated artifact (see generated() in scripts/stations-registry.py) must be
# byte-identical to what its typed registry source + templates produce right now.
# The RENDERED artifacts (rendered(): the serve JSONs, the public lineup, the
# registry aggregate) are deliberately absent — they are never committed, so
# there is no second copy to drift. `make station-registry-check` proves they still
# render.
# This catches a generated file that has gone stale vs its source/template — the
# exact failure that bites during re-bakes and station edits.
#
# Authoritative check: `make station-registry-check` renders every output in memory
# and byte-compares it against the tree (non-mutating — safe in a pre-push hook).
#
# With --regen it additionally regenerates on disk and asserts
# `git diff --exit-code` over the generated paths — the literal
# "regenerate leaves the tree byte-clean" form CI runs on a clean checkout.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"

# Generated artifacts, kept in lockstep with generated() in scripts/stations-registry.py.
GENERATED_PATHS=(
  streamhost/stations-manifest.sh
  streamhost/bring-up-all.sh
  scripts/build-guests/build-all.sh
  spa/src/three/archetypeRegistry.ts
  spa/src/data/posterIndex.ts
  spa/src/data/demoPrograms.ts
  spa/src/data/keyboards.ts
  spa/src/data/threeButtonMice.ts
  spa/src/data/keywordKeys.ts
  registry/generated/labctl-declarations.json
)

echo "== generated-file drift: make station-registry-check (byte parity) =="
make station-registry-check

if [[ "${1:-}" == "--regen" ]]; then
  echo "== generated-file drift: regenerate + git diff --exit-code =="
  make station-registry-generate >/dev/null
  if ! git diff --exit-code -- "${GENERATED_PATHS[@]}"; then
    echo "DRIFT: generated artifacts changed after 'make station-registry-generate'." >&2
    echo "       Run 'make station-registry-generate' and commit the result." >&2
    exit 1
  fi
fi

# The VICE wave's shared browser-scancode -> X11-keysym table
# (streamhost/stations/vice-native/us-layout.keysyms). Generated from ONE
# hand-written source, scripts/dev/vice-keymap.py, and cross-checked against the
# SPA's own CODE_TO_SCANCODE — so a new key in the browser's vocabulary that has
# no keysym fails HERE rather than as a dead key on an exhibit.
echo "== generated-file drift: vice keysym table =="
python3 scripts/dev/vice-keymap.py --check

echo "generated-file drift gate: OK"
