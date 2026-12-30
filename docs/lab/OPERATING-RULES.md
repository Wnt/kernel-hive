# Operating rules — the long form

[`AGENTS.md`](../../AGENTS.md) at the repo root is the summary every agent loads
into context. It is deliberately terse: each rule there costs tokens once per
agent, forever. **This file is where the same rules keep their reasoning, their
exceptions and the incident that bought each one.** Read it before your first
write to the box; re-read a section when a rule in `AGENTS.md` looks arbitrary.

---

## 1. Addresses are scrubbed placeholders

Every IP, hostname and domain in this repo is a **placeholder**: `192.0.2.10`,
`labhost`, `example.com`, MAC `02:00:00:00:00:01`, serial `EXAMPLE0000000000`.
Do not `ssh`/`curl` one expecting it to resolve, and **do not "fix" one** — an
agent that "corrects" a placeholder to the real value commits a leak to a public
repo. Real values live only in gitignored `registry/local.env`.

**The one exception** is the museum's public domains: `kernelhive.fi`, its first address
`kernelhive.madekivi.fi`, `kernelhive.net` and `kernelhive.org`. They are
not a secret and are committed on purpose: the release notes link every
machine to `https://kernelhive.fi/os/<id>`, and inside the SPA the same
link is the relative `/os/<id>`. Do not "scrub" those links.

Also gitignored, for the same reason: SSH keys, PKI, `uptoken`, `unifitoken`,
`spa/src/data/credentials.ts`, `docs/gallery-credentials.md`. Never echo or log
`~/Downloads/humanify-token`.

## 2. Labhost: one door

`ssh lab '<cmd>'` is the one door, as root, from a LAN workstation and a cloud VM
alike. stdout/stderr stay separate and the guest's exit code is yours.

CT950 (`ssh lab 'pct exec 950 -- <cmd>'`) is the dev container this session runs
in. Since 2026-08-17 it has `/data/vms`, `/data/kernel-hive`, `/data/gallery-guests`,
`/data/isos` and `/data/media-archive` bind-mounted — **read, Edit and grep those
files directly**, do not tunnel file access through ssh.

**Process control still goes through `ssh lab` / `scripts/dev/labrun`**:
`systemctl`, `qm`, `pct`, the guards and any kill act on guests only over that
door. Multi-line remote work goes through `scripts/dev/labrun <<'EOF' … EOF` —
no quoting to get wrong, `ssh -n`, and it forwards `KH_SESSION`. Never nest
`ssh lab` inside `ssh lab`, and loops call `ssh -n` (otherwise the loop body eats
the loop's own stdin).

Other guests on this hardware belong to unrelated projects — **leave them alone**.

## 3. Every task runs in its own full stack

`scripts/dev/wt.sh new <name>` makes a worktree of `/data/kernel-hive` on branch
`<name>` at `/data/vms/sandbox/<name>/repo` (the same path on CT950 and on
labhost) plus its own sandbox dir, build dir, staging slot and claim. Do ALL
edits, builds and tests there — and fix problems at the right location **in your
own stack**, never as a workaround on someone else's.

A subagent whose job is repo-only edits (docs, rows, a script with tests) may work
in Claude Code's built-in worktree (`isolation: worktree`) instead. Anything that
builds, clones a guest or touches the box needs the full stack.

**Every new task starts with `wt.sh new`, including a follow-up after `wt.sh rm`.**
The shared clone (`/home/wnt/kernel-hive`, or wherever `here.sh` says "shared
clone") holds NO uncommitted edits, ever: it is where merges land and nothing
else. An Edit/Write there is refused by a harness hook.

The operator's phrase **"use shared clone"** lifts that for this clone —
`touch .claude/shared-clone-ok` and work in place; **"back to sandboxes"** removes
it. `here.sh` shows the flag while it is set.

**`/clear` also removes it** (`.claude/hooks/shared-clone-flag-sessionstart.sh`,
a SessionStart hook on `source=clear`, which announces the removal). The grant is
spoken to a conversation, so it does not outlive one: clearing the context ends
it. It survives `--continue`, a fork, a compaction and an ordinary relaunch —
only an explicit clear revokes. Before this hook the flag was a file and nothing
else, so a grant given on 2026-08-20 was still lifting the guard six days later
in sessions that had never heard the phrase. Note the revocation is per CLONE,
not per session: a background job editing in place is stopped too.

Land from the sandbox: commit, `git push origin <name>`, then either the
orchestrator merges, or you do `git fetch origin && git merge --ff-only origin/main`
(or a `--no-ff` merge) in the sandbox and `git push origin HEAD:main`, then
`scripts/dev/box-deploy.sh --apply`. `wt.sh gc` prunes merged sandboxes.
Only when the operator asks for a preview: `scripts/dev/stage.sh` shows a
UI/registry change at `/staging/<session>/` on the live origin. Otherwise deploy live.

## 4. Never experiment on a live station

Clone under `/data/vms/sandbox/` (`wt.sh new` does this for you), keep the SAME
device set (`loadvm golden` requires it), and namespace every dir, VMID, socket
and port so concurrent agents cannot collide.

**There is no exception.** Until 28 December 2026 agents could work on the live
station while the operator followed along. That day an agent typed into FreeBSD 4.11's
terminal while the operator was drawing in it. The live station now only receives a
finished disk and state, and only when nobody is using it.

**`kh-viewers <station>` answers whether somebody is.** Its old version read the last
session line of the journal; a browser had opened two connections and closed one, so it
said `free` with the visitor still there. It now pairs every end with a start
(`scripts/labctl.d/viewers.py`, shared with the fleet rollout), and says `BUSY` for a
visitor who left less than ten minutes ago and for anything it cannot tell. Ask again
right before each step that changes the live station, not once at the beginning.
`checkpoint-guard` does not ask.

**A guest is driven by strangers, so its network is contained.** A station
launcher never gives its guest an open user-mode network: write `restrict=on` on
every `user` backend, and name the network even when the guest needs none,
because QEMU adds an open one to a command line that is silent. QEMU's own
default NIC is `-net nic -net user,restrict=on` (same device, so a golden still
loads); `hostfwd=` works through it. `stations-registry.py validate` refuses a
launcher that breaks this, and `smoke-rig.sh` refuses to publish such a rig. A
guest that must dial one thing gets one `kh-emu-run --reach PORT`, listed with its reason in
`scripts/stations_registry/validate_net.py`. Firewall rules for a bridge match on
the interface, never on the guest's address, which is the guest's to change.

## 5. A new station: source your own media, land it host-native

Fetch install media and ROMs yourself from the lab's archival sources — see
[`docs/catalog/os-media-catalog.md`](../catalog/os-media-catalog.md). The
operator supplies only Windows licensing.

Before any recon, read [`research/vom-reference.md`](research/vom-reference.md):
the Virtual OS Museum's 1703 installations already answer "which emulator, which
settings" for most candidates. It is **CC BY-NC-SA against our MIT public repo —
read the facts, never copy its files, configs or argument strings.**

The end state of every station is **host-native**: direct framebuffer capture and
input forwarding, no kiosk. A Debian/trixie kiosk bridge is allowed only as a
throwaway proof-of-concept while an emulator is still being proven; it is never
what ships. The surviving Tier-2 bridges are legacy to be converted, not a
template to copy — [`../GUEST-TIERS.md`](../GUEST-TIERS.md),
[`DEBRIDGE-CONVERSION-BRIEF.md`](DEBRIDGE-CONVERSION-BRIEF.md).

## 6. Kill and mount through the guards

Every clone kill/stop goes through `clone-guard`; every chroot mount through
`chroot-guard`, and ad-hoc chroot work inside `chroot-guard run-private bash`.
The host's `/dev` is `shared:2`, so a hand-rolled teardown unmounts the host's own
mounts — it has broken ssh logins once and `pct start` fleet-wide once.

Never `pkill -f` from `ssh lab`: the pattern matches your own ssh command line and
kills your session. Resolve processes through `/proc/<pid>/exe`, never a cmdline
grep, which also matches the shell running it.

This is enforced: `.claude/hooks/kill_guard.py` (PreToolUse on Bash) refuses bare
`pkill`, `killall`, `kill $(pgrep -f …)` and `pgrep -f … | xargs kill` — locally,
through `ssh lab '…'`, `bash -c`, `labrun -c` and `labrun` heredocs — because two
agents of the 2026-12-20 hpm477 print wave still ran `pkill` over `ssh lab` with
the rule in their brief. Plain `kill <pid>`, `pgrep` for looking, `clone-guard` and
commands typed into a guest (`labctl exec`, `pct exec`) pass. The absolute path
(`/usr/bin/pkill`) is the deliberate escape; the operator's is
`touch .claude/kill-guard-ok` (gitignored, per clone).

## 7. Recapture a golden through `checkpoint-guard`

**Never retire a golden before its replacement is proven.** A checkpoint, the
emulator binary that reads it and the device set it was captured on are ONE
combination: the new one must be **fully captured and restore-verified** before
anything of the old one is deleted or overwritten.

`ssh lab 'checkpoint-guard recapture <station>'` is the whole safe sequence as one
crash-safe operation — byte-copy backup SHA256-verified with the guest STOPPED,
capture under a different label, **restore-proven on the framebuffer**, and only
then the old one retired. A failed run deletes nothing, and `checkpoint-guard
resume` finishes an interrupted one
([`checkpoint-guard.md`](checkpoint-guard.md)).

Do NOT hand-roll it. `delvm golden` before its replacement `savevm` succeeds is
the exact window that has already left a live station with **no golden at all**
when the agent died inside it — and a hand-written `savevm golden-new` makes it
worse: every launcher probes with `grep -qw golden`, which matches `golden-new`,
so the station then refuses to start instead of cold-booting.

The guard refuses the runtimes it cannot cover safely (es40 `.axp`, MAME `.sta`)
rather than half-covering them. The same rule governs a binary or device-set
change: prove the combination on a clone, keep the old binary for rollback, and
re-prove the restore per station rather than carrying a clone's result across.

## 8. Claim shared things atomically, and make the claim the proof

Displays, taps, labhost IPs, iptables chains, core pairs, ports, VMIDs. Never
check-then-create; namespace per rig; **fail loudly instead of falling back —
"it exists" is not "it is mine".**

`$KH_SESSION` (`scripts/lib/kh-session.sh`) tags every rig and claim; claims live
under `/run/kh-claims/` via `kh-claim` / `labctl claims`; `ssh lab 'labctl who'`
answers "whose is this?" instead of `/proc` forensics.

## 9. Teardown is part of "done"

State it in the report: what you released, and the check that proved it.

## 10. The framebuffer is the only proof

It is the only evidence a guest reacted. Never infer from logs.

## 11. Green before done

Make the quality gate green for the language(s) you touched, or report **BLOCKED**
with the failing command and its output. Red is not done. Never hand-edit a
generated file. Never add a `size-exclusions.json` entry to silence a breach you
caused — it is a bidirectional ledger and a stale entry fails too.

- TS/JS — `cd spa && npx eslint . --max-warnings=0 && npx knip` (+ `npm run build`)
- Rust — `cd streamhost && cargo fmt --all --check && cargo clippy --all-targets -- -D warnings`
- Python — `ruff check . scripts/labctl && ruff format --check scripts`
- Bash — `mapfile -t files < <(bash scripts/lint/shell-sources.sh) && shfmt -d "${files[@]}" && shellcheck "${files[@]}"`
- All — `node scripts/check-file-size.mjs --strict` and `make station-registry-check`

Why the gate is shaped this way: [`AGENT-CI-EXIT-RULE.md`](AGENT-CI-EXIT-RULE.md).

## 12. Integrate continuously; a push is not a deploy

Merge to `main` early and always `git push origin main`. After any push that
touches deployed files, put it on the box: `scripts/dev/box-deploy.sh --apply`
installs from the commit. Restarts are a separate decision —
`build-deploy.sh` / `systemctl restart streamhost@<x>` /
`serve-https-spa.sh deploy`.

## 13. A wall is raced, and nothing waits on a guess

Two sinks ate the netbsd14 bring-up (2026-09-03) and every install before it:
an agent that **sleeps a guessed number of seconds** before looking (too short:
look again; too long: the 5-second boot prompt has passed, or 40 s were spent
staring at a hang recognisable after 5), and an agent that meets a wall with
several plausible causes and **bisects them serially** — reboot, wait, look,
change one thing, repeat — at a full boot plus a guessed wait per theory.

- **Wait on the framebuffer, never on the clock.** `scripts/dev/fb-wait.py
  --settle S` returns the moment the screen has stopped changing (a menu is up,
  a hang is a hang, X finished painting); `--change` the moment it moved (the
  key landed, the prompt appeared). Cursor blink is ignored. On the box, unix
  socket; `labctl wait-for` for units, files and commands.
- **Race a wall; do not bisect it.** When a step fails for an unknown reason
  with more than one plausible cause, the coordinator writes the theories down
  (one line each: what to change, what the framebuffer must show), and starts
  one **cheap** agent per theory (`sonnet-low`, `qwen-low`), each on its own
  clone of the rig: `scripts/dev/rig-clone.sh new <id> <theory> [-- qemu args]`
  (0.6 s, a sparse copy, no claims, no publish). Each agent has a 3-minute
  stop and reports a frame. The first framebuffer proof wins:
  `rig-clone.sh keep <id> <winner>` kills the others through `clone-guard`;
  `down <id> --all --rm` is the teardown (rule 9). The winner's change goes
  into the ledger; the losers' frames go into the guest doc as ruled-out causes.
- **Escalate, don't grind.** If every theory loses, the next round is one
  capable agent (Opus/Fable) given ALL the losing frames — not the same cheap
  agents with new guesses, and never the original agent continuing serially.
  Capable models are for writing the theory list and for the round after the
  race fails; cheap ones are for running it.
- **This is not only for speedruns.** Every install, every debugging session
  and every unknown failure in this project runs this way: measured waits,
  parallel theories on clones, a kill for every loser. Serial trial-and-error
  on the one rig is the pitfall, not a fallback.

## 14. Parallel waves

The 2026-09-03 nine-station run (`docs/lab/ADD-NEW-OS-PLAYBOOK.md` §0
"Several waves at once") proved parallel new-station waves work, and also
that a human coordinator relaying shared state does not scale past a handful
of waves: ~150 messages over ~9 hours for allocation, landing serialisation
and status sweeps, most of it mechanical. `scripts/dev/wave.sh` and
`scripts/dev/station-land.sh` turn the mechanical part into tools; this
section is the reasoning a wave session needs to trust them instead of
falling back to a person.

### The load rule

**Saturating the cores is fine; 1-min load above 50 means scale down.**
Measured 2026-09-03: fleet baseline is ~8 cores, and each concurrent install
adds one full vCPU — load in the 30s–50s range across nine simultaneous
waves was never an I/O-wait problem, it was arithmetic. The rule exists
because a box at load 50+ starts queueing everyone's QMP round-trips and
`fb-wait.py` polls, which turns "wait on the framebuffer" (rule 14 above)
into "wait on the scheduler" — the exact failure mode rule 14 exists to
avoid. **Each wave holds at most three guests.** A theory race under rule 14
is three runners; the losers die on the first frame rather than idling.
Nothing hung is left spinning — a forgotten smoke rig at 91% of a core for
55 minutes (netbsd14, 2026-09-03) is not "using capacity", it is a guest
nobody is looking at; kill it the minute its verdict is in.

### The landing lock

**One wave lands `main` at a time.** `box-deploy.sh --apply` installs the
whole checkout, so a wave running it while another wave has uncommitted live
edits on the box reverts that wave's work — an incident that happened more
than once before the lock existed. `scripts/dev/wave.sh land begin <id>`
claims the window as a `kh-claim` resource with a FIFO queue file on the
box: it blocks with a bounded poll (never a guessed sleep) until the window
is free, and prints who holds it and since when so a stuck window gets a
chase instead of silence. `land end <id>` releases it; `land status` lists
the holder and the queue. `station-land.sh` wraps `begin`/`end` around the
whole landing sequence, so the lock is automatic for any wave that uses it —
the manual "ready to land" → "go" → "landed" relay is what this replaces,
not an alternative to it.

Two things the lock does not remove, because they are not mechanical:
**before "ready", not inside the window**, a wave still owes its own
pre-push gate run (merge main, `stations-registry.py validate && generate`,
the language stages the branch touches) — a window spent re-running the gate
is a window nobody else can land in, and ten of slackware's fifteen window
minutes were exactly that. And **every landing wipes every other wave's
dark-launch overlay** (`darklaunch.d`) because an SPA deploy publishes one
bundle for the whole fleet; `station-land.sh` re-arms the others
automatically until the root fix (preserving `darklaunch.d` across a bundle
publish) lands, but a wave watching `/os/<id>` mid-development should expect
to see it drop after a sibling's landing and know why.

### Commit a station's `rn-tapnet.sh` only with a proven station

`scripts/lib/box-sync-pairs-retronet.sh` deploys every committed
`rn-tapnet.sh` fleet-wide with one glob loop — there is no per-station
opt-in once the file is in the repo. A tap script for a station that has
not proven its retronet plane (no golden, no `rn-verify.sh` pass) is
therefore not a draft sitting harmlessly in the tree: the next `box-deploy
--apply`, run by any wave, wires it into the live network. openbsd
(2026-09-03) hit this: its wave closed with findings and an OPEN retronet
plane, and `rn-onboard.sh`'s dry-run-by-default plus this rule are why its
`rn-tapnet.sh` was written to the wave's own worktree and never committed.
The same reasoning applies one level up: don't commit the registry
`retronet` block with `onboarded:true`, or an ICQ account server-side,
before the station that owns them is proven — `rn-onboard.sh --apply`
writes `onboarded:false` for exactly this reason, and only `rn-verify.sh`
flips it.

## 15. Commands in a guest go through its exec channel

`labctl exec <station> "<cmd>"` gives the real output and the exit code, needs no screenshot, and
no window can take the keyboard from it. `labctl facts <station>` says whether a guest has one
([`LABCTL.md`](LABCTL.md)). A command that only prepares, starts or checks something goes there.

Type on the desktop only when

- the guest has no exec channel, or
- the test is about the keyboard, the pointer or a program a visitor sees.

Then make sure of the window first: quit the chat program, and look at a picture before you type.
On 2026-12-28 a fax test typed a command into Ubuntu's terminal. A chat window came to the front
halfway, and two pieces of the command went to the BeOS machine as ICQ messages, where the operator
found them.
