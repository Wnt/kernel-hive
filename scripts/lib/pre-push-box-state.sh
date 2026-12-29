#!/usr/bin/env bash
# shellcheck disable=SC2034  # fail and FAILED_STAGES are the caller's
# pre-push-box-state.sh — the box-state stage of .claude/hooks/pre-push-gate.sh.
# Sourced from the top of the repository, with CHANGED (the pushed files), fail
# and FAILED_STAGES set; not a CLI.

# --- box state (ONLY when the box is actually reachable) ---
# A public clone, an offline laptop and GitHub Actions have no `ssh lab`, so
# this is probe-gated: unreachable box => SKIP with a message, never a failure.
#
# WHAT THIS ASKS — and the two questions it refuses to ask
# Since 2026-08-17 the box is INSTALLED FROM A COMMIT (scripts/dev/box-deploy.sh
# -> scripts/host/box-install.sh from /data/kernel-hive). The only live file
# worth blocking a push over is one that NOBODY's commit accounts for: a hand
# edit on labhost, or an install left half done.
#
# It is NOT "does live equal the box CHECKOUT". That has two false alarms, and a
# six-stream wave on 2026-08-23/24 paid for both:
#   * the checkout moves without anything being installed. `.deployed-rev` is
#     what was actually written to the live paths; rows that changed between
#     .deployed-rev and the checkout HEAD are simply NOT DEPLOYED YET. Reading
#     `box-deploy.sh`'s plan used to fast-forward the checkout (fixed in the
#     same change), so one agent's read-only inspection reddened every other
#     agent's push. Comparing against .deployed-rev makes that impossible.
#   * a station agent installing ITS OWN station's file, byte-correct, from its
#     own branch is a legitimate mid-wave act. If live equals the
#     commit being pushed, the row is accounted for.
# It is also NOT "does live equal the commit I am pushing" — that would newly
# block the most ordinary push there is: fix, push, deploy afterwards.
#
# And what is left over is SCOPED: it fails the push only if the push touches
# that row's repo-side file. Everything else is a NAMED warning. A gate must be
# satisfiable by the person it blocks (see the header): holding a docs commit
# hostage to macos753's live drift teaches SKIP_GATE=1 — and the remedy the old
# message printed, `box-deploy.sh --apply`, reverts other streams' in-flight
# live edits, so the advice itself was a trap during parallel work.

boxlab="${LAB:-lab}"
boxrepo="${BOX_GATE_CHECKOUT:-/data/kernel-hive}"

# label -> repo-relative path, scrub mode and live path, from the ONE pair table the box itself reads.
# Empty output (ssh gone, table unreadable) => every row stays blocking, i.e.
# exactly the old behaviour; this can only ever remove failures, never add one.
box_pair_map() {
  local tmp
  tmp="$(mktemp -d)" || return 1
  (
    # shellcheck disable=SC1091
    . scripts/lib/box-sync-pairs.sh || exit 1
    box_sync_load_pairs "$PWD" "${BOX_SYNC_BOX_ROOT:-/data/vms/streamhost}" \
      "$boxlab" "$tmp" >/dev/null 2>&1
    local i
    for i in "${!BOX_SYNC_LABELS[@]}"; do
      printf '%s\t%s\t%s\t%s\n' "${BOX_SYNC_LABELS[$i]}" "${BOX_SYNC_REPO_FILES[$i]}" \
        "${BOX_SYNC_MODES[$i]}" "${BOX_SYNC_BOX_FILES[$i]}"
    done
  ) </dev/null 2>/dev/null
  rm -rf "$tmp"
}

# md5 of a pushed file, committed bytes only, in the repo's (placeholder) form.
box_pushed_md5() { # <mode> <repo path>
  local canon=""
  git cat-file -e "HEAD:$2" 2>/dev/null || return 1
  if [[ "$1" == scrub ]]; then
    # shellcheck disable=SC1091
    canon="$(. scripts/lib/box-sync-pairs.sh && box_sync_scrub_init "$PWD" >/dev/null 2>&1 &&
      printf '%s' "$BOX_SYNC_CANON_PROG")"
    [[ -n "$canon" ]] || return 1
  fi
  git cat-file blob "HEAD:$2" | sed -e "$canon" | md5sum | cut -d' ' -f1
}

# The live files' md5, one line per `mode<TAB>path` on stdin: MISSING, NOMAP (a
# scrubbed row and no values to scrub with) or the hash. The real values are
# read on the box and stay there.
# shellcheck disable=SC2016  # expanded on the box
BOX_LIVE_MD5='
. "$repo/scripts/lib/box-sync-pairs.sh" && box_sync_scrub_init "$repo" >/dev/null 2>&1
while IFS="	" read -r mode path; do
  if [ ! -f "$path" ]; then echo MISSING
  elif [ "$mode" != scrub ]; then md5sum <"$path" | cut -d" " -f1
  elif [ "$BOX_SYNC_SCRUB_READY" != 1 ]; then echo NOMAP
  else sed -e "$BOX_SYNC_REVERSE_PROG" <"$path" | md5sum | cut -d" " -f1
  fi
done'

# box_row_line <marker> <row: kind TAB label TAB note>
box_row_line() {
  printf '    %s %-8s %-44s %s\n' "$1" \
    "$(printf '%s' "$2" | cut -f1)" "$(printf '%s' "$2" | cut -f2)" \
    "$(printf '%s' "$2" | cut -f3)"
}

echo "== box state (live labhost files vs what was installed) =="
if ssh -n -o ConnectTimeout=4 -o BatchMode=yes "$boxlab" true 2>/dev/null; then
  bs_txt="$(ssh -n -o ConnectTimeout=25 "$boxlab" '
    cat /data/vms/streamhost/.deployed-rev 2>/dev/null
    echo "@@plan@@"
    '"$boxrepo/scripts/host/box-install.sh --repo $boxrepo"' 2>/dev/null')"
  bs_plan="$(printf '%s\n' "$bs_txt" | sed -n '/^@@plan@@$/,$p' | tail -n +2)"
  deployed_sha="$(printf '%s\n' "$bs_txt" | sed -n 's/^sha=\([0-9a-f]\{7,\}\)$/\1/p' | head -1)"
  if [[ "$bs_plan" == box-install:* ]]; then
    boxsha="$(printf '%s\n' "$bs_plan" | sed -n '1s/.*@\([0-9a-f]\{7,\}\) from .*/\1/p')"
    mapfile -t BOX_ROWS < <(printf '%s\n' "$bs_plan" |
      awk '$1=="changed"||$1=="new"||$1=="REFUSED"{print $1"\t"$2}')
    # Cross-check the rows against box-install's own totals. Scoping is only
    # safe while we can NAME what drifted; counted-but-unnamed drift means the
    # output shape moved under us, and a check that cannot read its input must
    # say so rather than pass. (Unparseable totals read as 0, exactly as the
    # old --json path did, so this can never invent a failure either.)
    n_drift="$(printf '%s\n' "$bs_plan" | sed -n '/^ *same /{p;q;}' |
      awk '{for (i = 1; i < NF; i++) if ($i == "changed" || $i == "new" || $i == "refused") s += $(i + 1)} END {print s + 0}')"

    declare -A PAIRPATH=() PAIRMODE=() PAIRLIVE=()
    BLOCK=() WARN_ROWS=() UNDEPLOYED=""
    if [[ "${#BOX_ROWS[@]}" -gt 0 ]]; then
      while IFS=$'\t' read -r pl pp pm pf; do
        [[ -n "${pl:-}" ]] && PAIRPATH["$pl"]="$pp" PAIRMODE["$pl"]="$pm" PAIRLIVE["$pl"]="$pf"
      done < <(box_pair_map)
      # Files the checkout carries that the last INSTALL never wrote: pending
      # deployment, not drift. Unknown shas (unfetched) => no excuse granted.
      if [[ -n "$deployed_sha" && -n "$boxsha" && "$deployed_sha" != "$boxsha" ]] &&
        git cat-file -e "$deployed_sha^{commit}" 2>/dev/null &&
        git cat-file -e "$boxsha^{commit}" 2>/dev/null; then
        UNDEPLOYED="$(git diff --name-only "$deployed_sha" "$boxsha" 2>/dev/null)"
      fi
    fi

    for row in ${BOX_ROWS[@]+"${BOX_ROWS[@]}"}; do
      label="${row#*$'\t'}"
      path="${PAIRPATH[$label]:-}"
      why=""
      if [[ -n "$path" ]] && printf '%s\n' "$UNDEPLOYED" | grep -qFx -- "$path"; then
        why="pending deploy (changed since .deployed-rev ${deployed_sha:0:7})"
      elif [[ -z "$path" || "${GATE_FULL:-0}" == "1" ]]; then
        why=""
      elif ! printf '%s\n' "$CHANGED" | grep -qFx -- "$path"; then
        why="not in this push ($path)"
      fi
      if [[ -n "$why" ]]; then
        WARN_ROWS+=("$row"$'\t'"$why")
      else
        BLOCK+=("$row"$'\t'"${path:-(row absent from the pair table here)}")
      fi
    done

    # Last accounting step: does live already carry the bytes being pushed? Both
    # sides are hashed and compared here. It used to be box-install's word on this
    # tree, run on labhost: git cannot open a worktree there whose .git names a
    # path of the workstation, so the row was in no table, no difference was
    # named, and that passed (2026-12-29). No answer is now a failure of its own.
    UNREAD=()
    if [[ "${#BLOCK[@]}" -gt 0 ]]; then
      ask=""
      for row in "${BLOCK[@]}"; do
        label="$(printf '%s' "$row" | cut -f2)"
        ask+="${PAIRMODE[$label]:-exact}"$'\t'"${PAIRLIVE[$label]:-/nonexistent}"$'\n'
      done
      mapfile -t LIVE_MD5 < <(printf '%s' "$ask" |
        ssh -o ConnectTimeout=25 "$boxlab" "repo=$(printf '%q' "$boxrepo")$BOX_LIVE_MD5" 2>/dev/null)
      KEEP=()
      for i in "${!BLOCK[@]}"; do
        row="${BLOCK[$i]}"
        label="$(printf '%s' "$row" | cut -f2)"
        live="${LIVE_MD5[$i]:-}"
        [[ "${#LIVE_MD5[@]}" -eq "${#BLOCK[@]}" ]] || live=""
        if [[ "$live" =~ ^[0-9a-f]{32}$ ]]; then
          if [[ "$live" == "$(box_pushed_md5 "${PAIRMODE[$label]:-exact}" "${PAIRPATH[$label]:-}")" ]]; then
            WARN_ROWS+=("$(printf '%s' "$row" | cut -f1,2)"$'\t'"live already carries the bytes of this commit")
            continue
          fi
        elif [[ "$live" != MISSING ]]; then
          UNREAD+=("$label")
        fi
        KEEP+=("$row")
      done
      BLOCK=(${KEEP[@]+"${KEEP[@]}"})
    fi

    n_same="$(printf '%s\n' "$bs_plan" | sed -n 's/^ *same \([0-9]*\) .*/\1/p' | head -1)"
    if [[ -z "$boxsha" || "${n_same:-0}" -eq 0 && "${#BOX_ROWS[@]}" -eq 0 ]]; then
      echo "  FAIL — box-install compared nothing: it named no commit or no equal row."
      echo "         Can git open the checkout on labhost?"
      echo "         → ssh lab 'git -C $boxrepo log -1; $boxrepo/scripts/host/box-install.sh --repo $boxrepo'"
      FAILED_STAGES+=("box state")
      fail=1
    elif [[ "${#BOX_ROWS[@]}" -eq 0 && "${n_drift:-0}" -gt 0 ]]; then
      echo "  FAIL — box-install counts $n_drift drifted row(s) but named none."
      echo "         Refusing to interpret that: run it yourself and read the rows."
      echo "         → ssh lab '/data/kernel-hive/scripts/host/box-install.sh --repo /data/kernel-hive'"
      FAILED_STAGES+=("box state")
      fail=1
    elif [[ "${#BOX_ROWS[@]}" -eq 0 ]]; then
      echo "  ok — live files match the box checkout ($boxsha)"
    else
      if [[ "${#WARN_ROWS[@]}" -gt 0 ]]; then
        echo "  warn — ${#WARN_ROWS[@]} live row(s) differ from the box checkout ($boxsha), accounted for:"
        for row in "${WARN_ROWS[@]:0:12}"; do box_row_line warn "$row"; done
        [[ "${#WARN_ROWS[@]}" -gt 12 ]] && echo "    … and $((${#WARN_ROWS[@]} - 12)) more"
        echo "    not blocking. Whoever owns those rows deploys them — do NOT run"
        echo "    box-deploy.sh --apply to clear this while other streams are live."
      fi
      if [[ "${#BLOCK[@]}" -gt 0 ]]; then
        echo "  FAIL — ${#BLOCK[@]} live file(s) THIS PUSH touches match neither the box"
        echo "         checkout ($boxsha) nor this commit — hand-edited on labhost,"
        echo "         or an install left half done:"
        for row in "${BLOCK[@]:0:12}"; do box_row_line FAIL "$row"; done
        [[ "${#BLOCK[@]}" -gt 12 ]] && echo "    … and $((${#BLOCK[@]} - 12)) more"
        if [[ "${#UNREAD[@]}" -gt 0 ]]; then
          echo "         ${#UNREAD[@]} of them could not be read on labhost, so nobody knows if they match:"
          printf '           %s\n' "${UNREAD[@]:0:12}"
          echo "         → push again; if it stays, open the live file over ssh lab"
        fi
        echo "         → ssh lab '/data/kernel-hive/scripts/host/box-install.sh --repo /data/kernel-hive <label>'"
        echo "           names the row; scripts/lib/box-sync-pairs.sh gives its live path"
        echo "         → install YOUR row from YOUR tree, or re-run the install that half ran"
        echo "         → scripts/dev/box-deploy.sh --apply   (whole checkout; safe only when no"
        echo "           other stream has live edits in flight — it reverts them)"
        FAILED_STAGES+=("box state")
        fail=1
      fi
    fi
    if ! git merge-base --is-ancestor "$(git rev-parse HEAD)" "$boxsha" 2>/dev/null; then
      echo "  note: after this push, deploy it: scripts/dev/box-deploy.sh --apply"
    fi
  else
    # old-style fallback: the box checkout has no box-install.sh yet
    if bash scripts/dev/verify-box-sync.sh; then echo "  ok"; else
      echo "  FAIL — repo and box have drifted; scripts/dev/box-deploy.sh --apply"
      FAILED_STAGES+=("box state")
      fail=1
    fi
  fi
else
  echo "  SKIPPED: ssh $boxlab unreachable (public clone, offline, or CI)"
fi

# The caller reads a failing source as "this file is missing".
return 0
