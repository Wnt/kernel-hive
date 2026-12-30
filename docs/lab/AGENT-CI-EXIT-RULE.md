# Agent CI exit rule — green before done

Reusable brief snippet for any agent (Jules session **or** Claude subagent)
whose branch is intended to merge to `main`.

## The rule

**Make the full CI quality gate green before you report "done".** An agent that
cannot get the gate green reports **BLOCKED** (with the failing command and its
output) — never "done". "It builds on my machine" and "the change is small" do
not exempt a branch; red is not done.

You only owe the gate for the languages your branch **touches**, plus the two
cross-cutting gates, which every branch owes:

- **file-size budget** — `node scripts/check-file-size.mjs --strict`
- **generated-file drift** — `make station-registry-check`. Byte parity between
  each generated artifact and what its registry source produces right now, and
  nothing else. It deliberately asks **no question about the live box**: the
  live labctl comparison that used to be welded into this stage is
  `python3 scripts/stations-registry.py drift`, a report you can run any time
  and which gates nothing. A push gate may only test properties of the commit
  being pushed — see docs/lab/CONTINUOUS-DEPLOY-PROPOSAL.md §2 for the day that
  rule cost, and scripts/stations_registry/drift.py for the code. The same
  applies to `python3 scripts/lint/published-form-drift.py` (does the published
  QEMU fork still match `streamhost/qemu-patches/`?): a report you run on
  demand, never a gate — CONTINUOUS-DEPLOY-PROPOSAL.md §2.5.

Plus one gate CI cannot run, enforced by the pre-push hook whenever labhost is
reachable: **box state** — live labhost files nobody's commit accounts for, on
a row your push touches (see below).

The gate is strict on hygiene and debt (unused
code/deps, file growth, stale generated artifacts), pragmatic on style,
runtime-aware (Python-2.6 in-guest agents are held to their own reality, not the
modern budget).

## Canonical gate commands

Run from the repo root. These are exactly what `.github/workflows/quality.yml`
(`static` job) runs, in order.

```sh
# 1. per-language lint — only for the languages you touched
#    TS/JS (spa/):
( cd spa && npx eslint . --max-warnings=0 && npx knip )
#    TS/JS type-check — eslint parses but does not resolve types, and vitest
#    only type-checks what a test happens to import; this is what caught the
#    `applegs` keyboard-family union break at landing instead of at push.
#    `-b` reuses spa/tsconfig.tsbuildinfo, so a clean tree is a fast recheck:
( cd spa && npx tsc -b --noEmit )
#    Rust (streamhost/):
( cd streamhost && cargo fmt --all --check && cargo clippy --all-targets -- -D warnings )
#    Python (scripts/):
ruff check . scripts/labctl && ruff format --check scripts   # the gate finds or fetches CI's version: scripts/lint/ruff-pinned.sh
#    Bash (*.sh + scripts/labctl):
mapfile -t files < <(bash scripts/lint/shell-sources.sh) && shfmt -d "${files[@]}" && shellcheck "${files[@]}"

# 2. cross-cutting file-size budget (every branch)
node scripts/check-file-size.mjs --strict

# 3. generated-file drift (every branch)
make station-registry-check          # byte-parity, non-mutating
#   or the regenerate-and-diff form CI runs on a clean checkout:
scripts/check-generated-drift.sh --regen

# 4. tests for the language(s) you touched
( cd streamhost && cargo test --workspace )   # rust.yml
( cd spa && npm test && npm run build )       # spa.yml (vitest, then tsc + vite)
python3 -m unittest discover -s scripts -p 'test_*.py'   # quality.yml, beside ruff
```

## Box state — the one gate CI cannot run

Everything above is a property of the commit. This one is a property of the
**machine**, so GitHub Actions can never run it: it needs `ssh lab`. It lives in
`scripts/lib/pre-push-box-state.sh`, which `.claude/hooks/pre-push-gate.sh` runs,
probe-gated, and asks one question.

**Is there a live labhost file that no commit accounts for?** That is a hand
edit on the box, or an install left half done — the only box condition worth
blocking a push over. A live file is accounted for when it matches any of:

| accounted for by | meaning |
|---|---|
| **`.deployed-rev`** — the sha `box-install.sh` last actually wrote | the row is simply **not deployed yet**. This is the baseline, deliberately not the checkout's HEAD: moving the checkout installs nothing, so it must not be able to redden anyone's push |
| the **box checkout** (`/data/kernel-hive` HEAD) | live equals what a deploy would write |
| **the commit you push** | the gate hashes the live file and the committed one and compares them, from any checkout, a worktree under `/home` too. A file it cannot read is a failure with that reason, never a match. You installed your own station's file from your own branch before pushing it. Legitimate, and now silent — it used to force people to install from the box checkout at an identical commit purely to produce no drift row |

Anything left over is **named**: the pair label (usually the station), its
repo-side path, and why it was kept. And the failure is **scoped** — it fails
your push only if your push changes that row's repo-side file. Drift on
`macos753` is a visible WARNING to a commit that touches only `spa/` or `docs/`,
never a block.

That scoping is the same principle as the pushed-range rule above: **a gate must
be satisfiable by the person it blocks.** On 2026-08-23/24 a six-stream wave
proved the alternative — one station's byte-correct live install put the
fleet-wide check at `changed 1` and would have blocked five unrelated pushes, and
the remedy the check printed (`box-deploy.sh --apply`) is exactly what must NOT
be run mid-wave, because it reverts other streams' in-flight live edits. An
unfixable gate whose advice is a trap teaches `SKIP_GATE=1`, and then it protects
nothing.

| Environment | Behaviour |
|---|---|
| labhost reachable (`ssh lab` answers within 4 s) | Runs the check. Unaccounted-for drift on a row **this push touches** hard-fails; everything else is a named warning |
| labhost unreachable (public clone, offline laptop, cloud VM without the door) | `SKIPPED`, loudly; never a failure |
| GitHub Actions | Never runs it at all — the workflow has no box-state job |
| box checkout too old to have `box-install.sh` | falls back to `scripts/dev/verify-box-sync.sh`, whole-tree and blocking |

"Box behind `main`" is a **note**, not a failure: between a push and its deploy
it is the normal state.

### Reading the box, and fixing a real hand edit

```sh
scripts/dev/box-deploy.sh --status         # deployed rev vs origin/main, one screen
scripts/dev/box-deploy.sh                  # plan: which rows differ, and why
scripts/dev/box-deploy.sh --apply          # sync the checkout + install every row
scripts/dev/box-deploy.sh <LABEL> --apply  # one row (no .deployed-rev advance)
scripts/dev/verify-box-sync.sh [--all|--table]   # the deep per-row MD5 detector
```

**A plan reads; only `--apply` moves the checkout.** A bare `box-deploy.sh`
plans against the checkout as it stands and syncs nothing. Until 2026-08-24 it
fast-forwarded `/data/kernel-hive` first, so merely *inspecting* a deploy moved
the shared baseline and turned every not-yet-installed file into fleet-wide
"drift" — one agent's read-only look, everyone else's red gate, and the only
exit was to apply. Use `--sync` if you want the checkout moved on purpose.

**`--apply` is a wave-level decision.** It installs the whole checkout and
reverts any live edit another stream has in flight, so during parallel work it
belongs to the coordinator. To clear a row that is genuinely yours, install
**your** row from **your** tree, or re-run the install that half ran.

The check is placeholder-aware: `scrub` rows are deployed with the operator's
real address substituted in, and are compared in canonical form on labhost
inside the one batched session, so a placeholder is never written over a live
address and a scrubbed row never spuriously fails.

## Red `main` that no commit caused — check the environment before the commit

**When `main` goes red, find out whether the ENVIRONMENT moved before you go
looking for the commit that broke it.** The bisect instinct is wrong here by
construction: there may be no first bad commit to find, and you can burn an
afternoon proving that the hard way.

Measured 2026-08-31: the Rust job went red on
`streamhost/src/audio.rs` — `chunks_exact_to_as_chunks`, a lint that arrived
with clippy in `rust-1.98.0`. The offending lines had not changed since
2026-08-07 and the file was last touched 2026-08-11. **No commit introduced
it.** A toolchain moved under three-week-old code and every branch in flight
inherited a red `main`.

Check, in this order, before blaming a commit:

1. **Did the toolchain move?** Compare the failing job's reported compiler /
   linter version against a previously-green run of the same job. A lint name
   in the error that you have never seen before is the tell.
2. **Did something outside the repo move?** A published artifact, an upstream
   branch, a base image, a dependency resolved unpinned.
3. **Only then** look for a commit — and if you do bisect, expect to find that
   every commit fails, which is itself the answer.

### Why the pre-push gate did not catch it, and why that is correct

It said `Rust lint == not owed` throughout, because those pushes contained no
Rust. **That is the range-scoping working, not a miss.** "Does this compile
under today's clippy" is a property of the commit **× the toolchain**, and the
gate only has the commit.

So do not "fix" this by making the gate run every stage on every push. That
recreates exactly the unsatisfiable gate that had to be removed: a check nobody
can satisfy is a check that teaches `SKIP_GATE=1`, and then it protects
nothing. **A gate that cannot catch this is not defective; it is correctly
scoped.**

The rule that follows, and it is the general form:

> **A push gate answers what the commit alone can answer. Checks whose answer
> depends on the box, the network, a published artifact, a running process or a
> toolchain belong where re-running is cheap and redness is a report about the
> world *now* — CI and the drift reports — never where they hold an unrelated
> author's push hostage.**

`docs/lab/CONTINUOUS-DEPLOY-PROPOSAL.md` §2.8 has the full family (live box,
published fork, deployed-vs-loaded, toolchain) and the option of pinning the
environment to make it a commit property again — with its cost, which is that
somebody then owns the bump.

## File-size budget

`scripts/check-file-size.mjs` enforces per-dialect line-count caps. Soft cap = a
`~` warning that still passes; hard cap = fails under `--strict` (CI).

| Dialect | Scope | soft | hard |
|---|---|---|---|
| TS/JS source | `spa/src/**` (not `*.test.*`) | 400 | 600 |
| TS/JS test | `**/*.test.*`, `spa/scripts/**`, `tests/**` | 800 | 1200 |
| Rust | `streamhost/**/src/**/*.rs` | 500 | 800 |
| Python | `scripts/**/*.py` (py2.6 guest agents excluded) | 400 | 600 |
| Bash | `**/*.sh` + `scripts/labctl` | 400 | 600 |

Generated artifacts and vendored trees are never budgeted.

### Which files a gate sees — it depends on when it runs

`check-file-size.mjs` and `scripts/lint/shell-sources.sh` (the shfmt/shellcheck
file list) share one rule and one flag. Do **not** substitute a bare
`git ls-files '*.sh'` for `shell-sources.sh`.

| context | file set | how |
|---|---|---|
| pre-commit, direct invocation, CI | tracked ∪ staged ∪ (untracked ∧ not-ignored) | `git ls-files --cached --others --exclude-standard` |
| pre-push hook | tracked ∪ staged (shell narrowed to the pushed range) | `--committed` → `git ls-files --cached` |

**Why the default includes untracked files.** Scanning only tracked files meant
*a brand-new file always passed its own pre-commit check*. On 2026-08-10 a
606-line bash script was gated green while untracked, committed, and pushed a
red `main` the instant it became tracked — the same silent-success class as a
`|| true` fetch. `--exclude-standard` honours `.gitignore`, `.git/info/exclude`
and the global excludes, so `node_modules/`, build output and scratch dirs stay
invisible; on a clean CI checkout the union is exactly the tracked set, so CI
behaviour is unchanged.

**Why pre-push excludes them.** A pre-push hook validates the commits being
pushed, not the working tree. With untracked files in scope it failed `shfmt` on
a file another agent was actively writing — a failure the pusher could not fix.
An unfixable gate teaches `SKIP_GATE=1`, and then it protects nothing. By push
time your own new file is tracked, so a genuine breach still blocks (verified:
staged 621-line script → `--committed` exits 1).

### The pre-push hook runs only what you owe

`.claude/hooks/pre-push-gate.sh` derives the pushed range from git's own ref
list and runs a language stage only when that language changed in it — the same
"you owe the gate only for the language(s) your branch touches" rule stated
above. The two cross-cutting gates always run. `GATE_FULL=1` forces the
full-tree, every-language run.

**The range is measured from the merge-base with a freshly fetched `main`,
not from wherever the branch was cut.** `git diff A..B` diffs the two
*endpoints*, so if `A` is a `main` this clone has not fetched, every file `main`
has moved since lands in "your range" and your push is billed for lint on
somebody else's commits. On 2026-08-30 that demanded `cargo clippy` from a
rebased branch that touched no Rust at all. The hook therefore fetches
`refs/heads/main` into a private ref (`refs/kh-gate/main`) and takes
`merge-base(that, tip)`, preferring the ref's own remote sha when that is both
known and a genuine ancestor, which keeps a re-push narrow. A failed fetch falls
back to the local `origin/main` **and says so**; `GATE_NO_FETCH=1` skips the
fetch deliberately.

It fetches **by URL, not by remote name.** `git fetch origin <refspec>` also
performs an *opportunistic update* of `refs/remotes/origin/*`, so naming the
remote would make running the gate silently advance your `origin/main` — a read
path that writes, the same shape as the dry-run plan that used to move everyone's
drift baseline. Measured both ways rather than assumed: by name `origin/main`
moves, by URL it does not.

**Every skip is loud.** In particular the Rust stage: `streamhost/.cargo/config.toml`
pins `target-dir` to `/data/vms/streamhost/build/target`, labhost's shared
target tree, so on a workstation cargo dies with `failed to create directory …
Permission denied` before compiling anything. The hook detects the unwritable
target dir and prints `SKIPPED: target-dir unavailable locally (CI covers this)`
rather than failing a push nobody can make green — or, worse, skipping quietly.
Run it locally with `CARGO_TARGET_DIR=/tmp/kh-target GATE_FULL=1`.

### Gates that still read the working tree

Known and accepted, listed so nobody rediscovers them as bugs:
`check-generated-drift.sh` / `make station-registry-check` renders from
`registry/` on disk (so an *uncommitted* registry edit is what gets checked —
self-consistent, and a stale generated file is worth surfacing either way), and
the box-state check reads your **working tree** — deliberately, since "live
already carries the bytes of this tree" is the thing it is trying to recognise —
and enumerates its source/registry/launcher unions with plain `git ls-files`, so
a brand-new untracked launcher has no mirror row yet. The first would need the
pushed tree materialised to fix properly; the second is a property of the pair
table, not of the gate.

`size-exclusions.json` (repo root) is a **bidirectional** ledger — `path` →
one-line reason. Rules:

- An excluded file **must still be over its hard cap.** If your change drops an
  excluded file to/under the cap, its exclusion goes **STALE** and `--strict`
  fails — delete the stale entry so the budget re-arms. (This is deliberate: it
  forces the cleanup to be recorded, not left rotting.)
- Do **not** add a file to the ledger just to dodge a split. Add it only with a
  real reason and a plan (usually a tech-debt inventory item).
- Splitting an over-cap file below its hard cap? Remove its exclusion in the
  same change.

## Generated-file drift

Every file emitted by `generated()` in `scripts/stations-registry.py` (the manifest,
bring-up list, the UI registry data, the serve JSONs, …) must be byte-identical
to what the typed registry + templates produce now. Edit the **source**
(`registry/stations/*`, templates) and run `make station-registry-generate`, then
commit the regenerated artifacts. Never hand-edit a generated file. `make
station-registry-check` (and the CI `static` job) fail on any drift.

What `rendered()` emits — `gallery-manifest.json` and `index.json` — has no
committed copy to drift, by design; the check proves those still RENDER, and
`stations-registry.py render` / `emit` produces them where they are needed.

**Regenerate after every MERGE, not just after every edit.** Generated artifacts
are the worst case for a three-way merge: they auto-merge *cleanly* and are then
*wrong*, because git resolves them line-by-line with no idea they are a
projection of the sources. Observed 2026-08-10 merging a tile branch —
`registry/generated/labctl-declarations.json` came out carrying
`nextstep.pointer_mode: "rel"` while `registry/stations/nextstep.json` said `abs`,
a hybrid neither branch ever contained. No conflict was reported; only
`make station-registry-check` caught it.

So in a multi-branch wave, run `make station-registry-generate` **after each branch
lands**, not once at the end — otherwise a later merge resolves against
already-wrong generated content and the mess compounds.

## Pre-push hook

`.claude/hooks/pre-push-gate.sh` runs this whole suite locally and blocks a push
that carries the repo's Claude-session commit trailer while the gate is red.
Enable it once per clone (git allows a single `pre-push` hook):

```sh
ln -sf ../../.claude/hooks/pre-push-gate.sh .git/hooks/pre-push
#  or:  git config core.hooksPath .claude/hooks   (name the file 'pre-push')
```

Overrides: `GATE_ALL=1` gates every push (not only Claude-session ones);
`SKIP_GATE=1` bypasses in an emergency — **never** for a push to `main`.
