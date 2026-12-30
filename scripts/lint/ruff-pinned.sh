#!/usr/bin/env bash
# Print the path of the ruff that CI uses (the pin in .github/workflows/quality.yml).
#
# The push gate may run without ~/.local/bin in its PATH, and another version of
# ruff finds other things. So: a ruff of the right version wherever it usually is,
# or a private copy in ~/.cache/kh-gate, fetched once. Exit 1 when there is none.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
pin="${KH_RUFF_PIN:-$(sed -n 's/.*pipx install ruff==\([0-9.]*\).*/\1/p' "$root/.github/workflows/quality.yml" | head -1)}"
[[ -n "$pin" ]] || {
  echo "ruff-pinned: no pin (pipx install ruff==…) in .github/workflows/quality.yml" >&2
  exit 1
}
own="${XDG_CACHE_HOME:-$HOME/.cache}/kh-gate/ruff-$pin"

for ruff in "$(command -v ruff || true)" "$HOME/.local/bin/ruff" "$HOME/.cargo/bin/ruff" "$own/bin/ruff"; do
  if [[ -x "$ruff" && "$("$ruff" --version 2>/dev/null)" == "ruff $pin" ]]; then
    echo "$ruff"
    exit 0
  fi
done

mkdir -p "$(dirname "$own")"
tmp="$(mktemp -d "$own.XXXXXX")"
trap 'rm -rf "$tmp"' EXIT
echo "ruff-pinned: fetching ruff $pin into $own" >&2
if command -v uv >/dev/null 2>&1; then
  timeout 120 uv pip install --quiet --target "$tmp" "ruff==$pin" >&2 || true
fi
[[ -x "$tmp/bin/ruff" ]] || timeout 120 python3 -m pip install --quiet --target "$tmp" "ruff==$pin" >&2 || true
[[ -x "$tmp/bin/ruff" ]] || {
  echo "ruff-pinned: could not get ruff $pin; install it: uv tool install ruff==$pin (or pipx install ruff==$pin)" >&2
  exit 1
}
rm -rf "$own"
mv "$tmp" "$own"
echo "$own/bin/ruff"
