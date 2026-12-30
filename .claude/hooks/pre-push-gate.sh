#!/usr/bin/env bash
# .claude/hooks/pre-push-gate.sh — local mirror of the CI quality gate.
#
# Blocks a push whose commits carry the repo's Claude-session trailer
# (Claude-Session: / Co-Authored-By: ... Claude) unless the gate is green, so
# agent branches never reach origin red. Human pushes pass through unless
# GATE_ALL=1. Emergency bypass: SKIP_GATE=1 (never for main).
#
# ---------------------------------------------------------------------------
# WHAT IT CHECKS: THE PUSHED RANGE, NOT THE DIRTY WORKING TREE
# ---------------------------------------------------------------------------
# The input is `<remote_sha>..<local_sha>` for each ref git hands us on stdin
# (falling back to @{push}..HEAD / origin/main..HEAD / HEAD when run by hand).
# Two consequences, both deliberate:
#
#   1. Only the language(s) that CHANGED in that range are linted. AGENTS.md:
#      "You owe the gate only for the language(s) your branch touches, plus the
#      two cross-cutting gates."
#   2. A sibling agent's untracked, half-written file is INVISIBLE here. It was
#      visible once, and it blocked a push that had nothing to do with it. A
#      gate must be satisfiable by the person it blocks — an unfixable gate
#      teaches SKIP_GATE=1, and then it protects nothing.
#
# That is the mirror image of the tracked-only blind spot fixed the same day:
# pre-COMMIT and direct invocation see tracked ∪ staged ∪ untracked-not-ignored
# (so a new file is budgeted before it is committed); pre-PUSH sees the
# committed state being pushed. Both matter; they are different questions.
# GATE_FULL=1 forces the full-tree, every-language run.
#
# EVERY SKIP IS LOUD. A silently skipped gate is the failure class this repo
# keeps paying for (`|| true` media fetches, an installer logging success it
# never earned). A stage that does not run says so, and says why.
#
# Plus one gate CI cannot run: box state — live labhost files must equal the
# commit the box checkout is at (scripts/host/box-install.sh dry-run; the box
# is installed from a commit by scripts/dev/box-deploy.sh). Probe-gated on
# `ssh lab` reachability. "Box behind main" is a note, not a failure.
#
# Enable once per clone (git allows only one pre-push hook, so pick one):
#   ln -sf ../../.claude/hooks/pre-push-gate.sh .git/hooks/pre-push
#   #  or:  git config core.hooksPath .claude/hooks   (then the file must be
#   #       named 'pre-push' — e.g. symlink pre-push -> pre-push-gate.sh)
# See docs/lab/AGENT-CI-EXIT-RULE.md for the canonical command list.

set -uo pipefail
gate_dir="$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")"
cd "$(git rev-parse --show-toplevel)" || exit 1

if [[ "${SKIP_GATE:-}" == "1" ]]; then
  echo "pre-push-gate: SKIP_GATE=1, bypassing"
  exit 0
fi

# This box serves the public museum. A gate with a worker on every core made the
# machines wait, and the load guard turned every visitor away (2026-12-26).
if [[ -d /data/vms ]]; then
  renice -n 19 -p $$ >/dev/null 2>&1 || true
  export VITEST_MAX_WORKERS="${VITEST_MAX_WORKERS:-2}" CARGO_BUILD_JOBS="${CARGO_BUILD_JOBS:-2}"
fi

have() { command -v "$1" >/dev/null 2>&1; }

# --- the base every range is measured from: merge-base with CURRENT main -----
# `git diff A..B` diffs the two ENDPOINTS. So when A is a main this clone has
# not fetched, every file main moved since — an unrelated wave's Rust, say —
# lands in "the pushed range" and this push is billed for its lint. Observed
# 2026-08-30 on a rebased branch that touched no Rust at all: the gate demanded
# `cargo clippy` for somebody else's commits, and an unsatisfiable gate is how
# SKIP_GATE=1 gets taught. The cut point is not the base; the merge-base with
# CURRENT origin/main is, and "current" needs a fetch — a branch rebased onto,
# or merged with, a main this clone last saw an hour ago has a merge-base one
# hour of other people's work too early.
#
# The fetch goes to a PRIVATE ref, and it fetches BY URL rather than by remote
# name. That is not fussiness: `git fetch origin <refspec>` still performs an
# "opportunistic update" of refs/remotes/origin/*, so naming the remote would
# silently advance your origin/main as a side effect of running a gate —
# a read path that writes, which is the exact shape of the incident that made
# a dry-run plan move everyone's drift baseline. Measured, not assumed: by name
# origin/main moves, by URL it does not. refs/kh-gate/main is ours, forced and
# disposable. Fetch failure is not fatal: fall back to origin/main and say so.
# GATE_NO_FETCH=1 skips it (offline, or a hot loop).
gate_main=""
if git rev-parse --verify --quiet origin/main >/dev/null; then gate_main="origin/main"; fi
if [[ "${GATE_NO_FETCH:-0}" != "1" ]] && have timeout; then
  if timeout 25 git fetch --quiet --no-tags "$(git config remote.origin.url)" \
    "+refs/heads/main:refs/kh-gate/main" >/dev/null 2>&1; then
    gate_main="refs/kh-gate/main"
  elif [[ -n "$gate_main" ]]; then
    echo "pre-push-gate: could not fetch origin/main; measuring the range from the"
    echo "               local origin/main ($(git rev-parse --short origin/main)) — if it is"
    echo "               stale this may over-scope the range (GATE_NO_FETCH=1 to silence)"
  fi
fi

# range_base <tip> [<pushed_remote_sha>] — the LATEST ancestor of <tip> among
# the candidate bases, so the range stays as narrow as is still correct:
#   * merge-base(current main, tip)  — never sweeps in main's own commits;
#   * the ref's remote sha           — narrower still on a re-push, and used
#                                      only when it really is an ancestor of
#                                      the tip (a force-push after a rebase is
#                                      not, and must not be trusted as a base).
# Prints nothing when no base is known; the caller then falls back to a bounded
# slice of the tip's own history, exactly as before.
range_base() {
  local tip="$1" remote="${2:-}" mb="" cand=""
  [[ -n "$gate_main" ]] && mb=$(git merge-base "$gate_main" "$tip" 2>/dev/null)
  if [[ -n "$remote" && "$remote" != "$zero" ]] &&
    git merge-base --is-ancestor "$remote" "$tip" 2>/dev/null; then
    cand=$(git rev-parse "$remote" 2>/dev/null)
  fi
  # Whichever candidate is the DESCENDANT of the other is the later base.
  if [[ -n "$cand" && -n "$mb" ]]; then
    if git merge-base --is-ancestor "$mb" "$cand" 2>/dev/null; then printf '%s' "$cand"; else printf '%s' "$mb"; fi
  else
    printf '%s' "${cand:-$mb}"
  fi
}

# --- read git's ref list, derive the pushed ranges and whether we owe the gate -
zero="0000000000000000000000000000000000000000"
gate_needed="${GATE_ALL:-0}"
examined=0
ranges=()
while read -r _local_ref local_sha _remote_ref remote_sha; do
  [[ -z "${local_sha:-}" ]] && continue
  [[ "$local_sha" == "$zero" ]] && continue # branch deletion
  base=$(range_base "$local_sha" "$remote_sha")
  if [[ -n "$base" ]]; then
    ranges+=("$base..$local_sha")
    revs=$(git rev-list "$base..$local_sha" 2>/dev/null)
  else
    # No main to measure against and no usable remote sha: a bounded slice of
    # this branch's own history is all there is.
    ranges+=("$local_sha")
    revs=$(git rev-list --max-count=200 "$local_sha" 2>/dev/null)
  fi
  while IFS= read -r c; do
    [[ -z "$c" ]] && continue
    examined=$((${examined:-0} + 1))
    if git show -s --format='%B' "$c" | grep -qiE 'Claude-Session:|Co-Authored-By: .*Claude'; then
      gate_needed=1
      break
    fi
  done <<<"$revs"
done

# Run by hand (no ref list on stdin): fall back to what a push would send.
if [[ "${#ranges[@]}" -eq 0 ]]; then
  # Same merge-base discipline as the push path: whatever upstream this branch
  # has is only a CANDIDATE base, and it counts only if it is an ancestor.
  hand_remote=""
  for r in '@{push}' '@{upstream}'; do
    if git rev-parse --verify --quiet "$r" >/dev/null 2>&1; then
      hand_remote=$(git rev-parse "$r")
      break
    fi
  done
  base=$(range_base HEAD "$hand_remote")
  if [[ -n "$base" ]]; then ranges+=("$base..HEAD"); else ranges+=('HEAD'); fi
  echo "pre-push-gate: no ref list on stdin; using ${ranges[*]}"
  # ...and SCAN THAT RANGE, exactly as the stdin path does. Without this the
  # fallback never set gate_needed, so it skipped and then blamed the commits
  # for it — printing "no Claude-session commits in this push" having examined
  # no commits at all. A message that is true-sounding and wrong about its own
  # reason is the failure class this gate exists to prevent, and it converts an
  # unexamined push into a reassuring line in a log.
  if [[ "$base" == "" ]]; then
    hand_revs=$(git rev-list --max-count=200 HEAD 2>/dev/null)
  else
    hand_revs=$(git rev-list "$base..HEAD" 2>/dev/null)
  fi
  hand_n=0
  while IFS= read -r c; do
    [[ -z "$c" ]] && continue
    hand_n=$((hand_n + 1))
    if git show -s --format='%B' "$c" | grep -qiE 'Claude-Session:|Co-Authored-By: .*Claude'; then
      gate_needed=1
      break
    fi
  done <<<"$hand_revs"
  examined="$hand_n"
fi

# --- private values: every push, whoever wrote the commits --------------------
# Before the trailer check below, on purpose: the repo is public, and a value of
# this installation is just as published in a hand-written commit.
if have python3; then
  if [[ "${#ranges[@]}" -gt 0 ]] && ! python3 scripts/lint/private-values.py "${ranges[@]}"; then
    echo "pre-push-gate: BLOCKED — the pushed range carries a value from registry/local.env"
    exit 1
  fi
else
  echo "pre-push-gate: SKIPPED private-values, no python3"
fi

if [[ "$gate_needed" != "1" && "${GATE_FULL:-0}" != "1" ]]; then
  # Say what actually happened. "No Claude-session commits" is only honest when
  # commits were READ; if the range could not be determined, the skip is an
  # admission of ignorance and must read as one.
  # ZERO EXAMINED IS NOT "NONE MATCHED". The range may be empty (nothing new to
  # push), or unresolvable, or rev-list may have failed — in every one of those
  # cases the gate learned nothing, and saying "no Claude-session commits" would
  # be asserting a fact about commits it never read.
  if [[ "${examined:-0}" -eq 0 ]]; then
    echo "pre-push-gate: examined NO commits in ${ranges[*]-<no range>} — the range is empty or"
    echo "               could not be resolved, so nothing was checked. This is not a green gate;"
    echo "               it is the gate saying it had nothing to look at. GATE_ALL=1 to force."
  else
    echo "pre-push-gate: examined ${examined:-0} commit(s) in ${ranges[*]-<none>} — none carry the"
    echo "               Claude-session trailer; skipping (GATE_ALL=1 to force)"
  fi
  exit 0
fi

# --- the pushed range's changed files ----------------------------------------
CHANGED=""
if [[ "${GATE_FULL:-0}" == "1" ]]; then
  echo "pre-push-gate: GATE_FULL=1 — full-tree run, every language stage"
else
  for r in "${ranges[@]}"; do
    if [[ "$r" == *".."* ]]; then
      CHANGED+=$(git diff --name-only "$r" 2>/dev/null)$'\n'
    else
      CHANGED+=$(git show --pretty=format: --name-only "$r" 2>/dev/null)$'\n'
    fi
  done
  CHANGED=$(printf '%s' "$CHANGED" | grep -v '^$' | sort -u)
  n_changed=$(printf '%s' "$CHANGED" | grep -c . || true)
  echo "pre-push-gate: range ${ranges[*]} — $n_changed changed file(s)"
fi

# touches <extended-regex> — does the pushed range contain such a file?
touches() {
  [[ "${GATE_FULL:-0}" == "1" ]] && return 0
  printf '%s\n' "$CHANGED" | grep -qE "$1"
}

echo "pre-push-gate: running quality gate (SKIP_GATE=1 to bypass; GATE_VERBOSE=1 for full stage output)"
fail=0
FAILED_STAGES=()
GATE_TMP="$(mktemp -d)"
trap 'rm -rf "$GATE_TMP"' EXIT

# stage <name> <remedy> <cmd...> — run a stage QUIETLY. A green stage is one
# line; a red one shows its last 40 lines (GATE_VERBOSE=1: all) and the remedy.
# On 2026-08-17 a green push printed 217 lines (100 of them the size-exclusion
# ledger, 95 the registry's BYTE-IDENTICAL roll call) and the FAIL sat at line
# 211 — three greps to find it. Output is for the failure, not the ceremony.
stage() {
  local name="$1" remedy="$2" log="$GATE_TMP/stage.log" rc
  shift 2
  ("$@") >"$log" 2>&1
  rc=$?
  if [[ "$rc" -eq 0 ]]; then
    if [[ "${GATE_VERBOSE:-0}" == "1" ]]; then
      echo "== $name =="
      sed 's/^/    /' "$log"
    fi
    echo "== $name == ok"
  else
    echo "== $name == FAIL"
    if [[ "${GATE_VERBOSE:-0}" == "1" ]]; then sed 's/^/    /' "$log"; else
      grep -v '^  excl \|^BYTE-IDENTICAL \|^RENDERED \|^  ~ ' "$log" | tail -40 | sed 's/^/    /'
    fi
    [[ -z "$remedy" ]] || echo "    → $remedy"
    FAILED_STAGES+=("$name")
    fail=1
  fi
}

# --- per-language lint: owed only when that language changed in the range -----
if ! touches '^spa/|\.(ts|tsx|js|jsx|mjs|cjs)$'; then
  echo "== TS/JS lint == not owed (no TS/JS in the pushed range)"
elif ! have npx; then
  echo "== TS/JS lint == SKIPPED: npx not found (CI covers this)"
else
  stage "TS/JS lint (eslint + knip)" "cd spa && npx eslint . --max-warnings=0 && npx knip" \
    bash -c 'cd spa && npx eslint . --max-warnings=0 && npx knip'
  # eslint does not type-check (it parses, it does not resolve types), and
  # vitest only type-checks the files it imports through a running test — an
  # `applegs` keyboard family missing from the ExoticFamily/Family unions
  # passed both and only broke at landing, inside `serve-https-spa.sh build`'s
  # `tsc -b`. `-b` reuses spa's composite build info (tsconfig*.tsbuildinfo),
  # so a clean tree is a fast no-op recheck, not a cold compile.
  stage "TS type-check (tsc -b)" "cd spa && npx tsc -b --noEmit" \
    bash -c 'cd spa && npx tsc -b --noEmit'
  # spa.yml runs vitest too, and this hook did not: on 2026-09-03 nine station
  # waves each pushed a scene row copied from a sibling, main went red twice on
  # machines.test.ts (duplicate hardware signatures, lineup order) and
  # stationSearch.test.ts, and nobody saw it until a wave ran vitest by hand.
  stage "TS unit tests (vitest)" "cd spa && npx vitest run" \
    bash -c 'cd spa && npx vitest run'
fi

# The Rust target dir is an ABSOLUTE BOX PATH (streamhost/.cargo/config.toml:
# every box-side worktree reuses one target tree). On a workstation that path is
# unwritable, so cargo dies with "failed to create directory … Permission
# denied" before it compiles a line — the Rust stage could never pass here, on
# any commit, for anyone. Say so out loud and continue; CI builds it for real.
rust_target_dir() {
  local d="${CARGO_TARGET_DIR:-}"
  if [[ -z "$d" && -f streamhost/.cargo/config.toml ]]; then
    d=$(sed -n 's/^[[:space:]]*target-dir[[:space:]]*=[[:space:]]*"\(.*\)".*/\1/p' \
      streamhost/.cargo/config.toml | head -1)
  fi
  printf '%s' "${d:-streamhost/target}"
}
# Writable if the dir itself, or its nearest existing ancestor, is writable.
path_writable() {
  local p="$1"
  [[ "$p" != /* ]] && p="$PWD/$p"
  while [[ -n "$p" && ! -e "$p" ]]; do p="${p%/*}"; done
  [[ -n "$p" && -w "$p" ]]
}

if ! touches '\.rs$|(^|/)Cargo\.(toml|lock)$'; then
  echo "== Rust lint == not owed (no Rust in the pushed range)"
elif ! have cargo; then
  echo "== Rust lint == SKIPPED: cargo not found (CI covers this)"
elif ! path_writable "$(rust_target_dir)"; then
  echo "== Rust lint == SKIPPED: target-dir unavailable locally (CI covers this)"
  echo "     $(rust_target_dir) is not writable from this workstation;"
  echo "     it is the box's shared target tree (streamhost/.cargo/config.toml)."
  echo "     To run it here anyway: CARGO_TARGET_DIR=/tmp/kh-target GATE_FULL=1 …"
else
  stage "Rust lint (fmt + clippy)" "cd streamhost && cargo fmt --all && cargo clippy --all-targets -- -D warnings" \
    bash -c 'cd streamhost && cargo fmt --all --check && cargo clippy --all-targets -- -D warnings'
fi

# A missing ruff is a failure, not a skip: a lint error reached main that way
# (2026-12-30). Found beside this file, like the box state below.
# shellcheck disable=SC2317 # stage calls it
python_lint() { "$RUFF" check . scripts/labctl && "$RUFF" format --check scripts; }
if ! touches '\.py$|^scripts/labctl$|^ruff\.toml$'; then
  echo "== Python lint == not owed (no Python in the pushed range)"
elif ! RUFF="$("$gate_dir/../../scripts/lint/ruff-pinned.sh")"; then
  echo "== Python lint == FAIL: CI's version of ruff is not here and could not be fetched (see above)"
  FAILED_STAGES+=("Python lint (no ruff)")
  fail=1
else
  # what CI runs in lint.yml and quality.yml
  stage "Python lint (ruff)" "$RUFF check --fix . scripts/labctl && $RUFF format scripts" \
    python_lint
fi

# Shell: the eligible list is committed-only (no sibling's untracked file), and
# outside GATE_FULL it is narrowed to the scripts this push actually changed.
shell_targets() {
  local eligible
  eligible=$(bash scripts/lint/shell-sources.sh --committed)
  if [[ "${GATE_FULL:-0}" == "1" ]]; then
    printf '%s\n' "$eligible"
    return
  fi
  printf '%s\n' "$eligible" | grep -Fxf <(printf '%s\n' "$CHANGED") || true
}

if ! touches '\.sh$|^scripts/labctl$'; then
  echo "== Bash lint == not owed (no shell in the pushed range)"
elif ! have shfmt || ! have shellcheck; then
  echo "== Bash lint == FAIL: shfmt or shellcheck is not in the PATH ($PATH)"
  echo "     apt install shfmt shellcheck   (macOS: brew install shfmt shellcheck)"
  FAILED_STAGES+=("Bash lint (no shfmt or shellcheck)")
  fail=1
else
  mapfile -t SH_FILES < <(shell_targets)
  # A range can change only DELETED or generated-and-excluded scripts.
  SH_LIVE=()
  for f in "${SH_FILES[@]}"; do [[ -f "$f" ]] && SH_LIVE+=("$f"); done
  if [[ "${#SH_LIVE[@]}" -eq 0 ]]; then
    echo "== Bash lint == not owed (the range's shell files are deleted or generated)"
  else
    stage "Bash lint (shfmt + shellcheck, ${#SH_LIVE[@]} file(s))" "shfmt -w <files> && shellcheck <files>" \
      bash -c 'shfmt -d "$@" && shellcheck "$@"' _ "${SH_LIVE[@]}"
  fi
fi

# --- cross-cutting gates: owed by EVERY branch, regardless of language --------
# --committed, not the default union: by push time your own new file is tracked,
# so a real breach is still caught (proven), while a sibling's untracked
# in-flight file cannot block a push its author has nothing to do with.
stage "file-size budget (--strict --committed)" \
  "split the file, or (never to hide a breach you caused) size-exclusions.json; stale entries must be deleted" \
  node scripts/check-file-size.mjs --strict --committed

stage "generated-file drift" \
  "python3 scripts/stations-registry.py generate && make station-registry-check   (never hand-edit generated files)" \
  bash scripts/check-generated-drift.sh

# --- box state (ONLY when the box is actually reachable) ---
# Its own file, so scripts/test_gate_box_state.py can run it against a box made
# of a temporary directory. It sets fail and FAILED_STAGES. Found beside this file,
# because a pushed branch may be older than the gate that checks it.
# shellcheck source=scripts/lib/pre-push-box-state.sh
. "$gate_dir/../../scripts/lib/pre-push-box-state.sh" || {
  echo "  FAIL — scripts/lib/pre-push-box-state.sh is missing beside this gate; the box was not compared"
  FAILED_STAGES+=("box state")
  fail=1
}

if [[ "$fail" != "0" ]]; then
  echo "pre-push-gate: BLOCKED — failed: ${FAILED_STAGES[*]}"
  echo "               fix per the → lines above, then push again (report BLOCKED, not done)."
  echo "               Emergency bypass: SKIP_GATE=1 git push  (never for main)."
  exit 1
fi

echo "pre-push-gate: OK — gate green"
exit 0
