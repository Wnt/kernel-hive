// Per-SESSION held-key (and held mouse button) bookkeeping, dispatch of type=3 key records, and the
// release the daemon owes the guest when a session ends -- including an
// ABNORMAL end (client vanished, transport closed, task aborted), which is
// the entire point.
//
// THE GAP THIS CLOSES: a visitor's tab can crash mid-keystroke and never send
// the keyup it owes. Nothing upstream of this module tracked what a session
// had put DOWN, so a crashed tab left the guest holding whatever was down
// forever. The fix has to live in the
// DAEMON: it is the authority on what the guest believes, and a client that
// has crashed cannot clean up after itself.
//
// PER SESSION, NOT PER STATION. `MouseState` (input.rs) is deliberately
// DAEMON-WIDE -- the guest cursor is a property of the guest, and a
// reconnect must keep tracking it rather than corner-chase. Held keys are
// the opposite: a station can carry more than one client (two browser tabs
// open on the same exhibit), and releasing another session's keys on THIS
// session's teardown would be a new bug, worse than the one this module
// exists to fix -- a key vanishing out from under a visitor mid-chord because
// an unrelated tab reloaded. So `KeyState` is created fresh once per
// `handle_session` call (`transport::serve`) and shared only with the tasks
// that drain THAT session's input streams, never with another session's.
//
// TRACKS WHAT WAS ACTUALLY SENT, not what a client claims is held: `held`
// only ever gains a code from `key()` or the router dispatch below actually
// issuing the Press, and only ever loses one the same way for the matching
// Release. A client's own bookkeeping (or its absence, if it crashed) is
// never consulted.
//
// MOUSE BUTTONS ARE OWED THE SAME WAY. `MouseState::reset_for_session` only
// clears the daemon's own idea of what is down; until 2026-12-23 nothing told
// the GUEST, so a session that ended mid-press (the visitor got up, the link
// dropped) left it dragging whatever the next one pointed at.
//
// THE `Drop`/I-O CONSTRAINT, and why this is not `MouseState`'s shape
// verbatim. `Drop::drop` cannot `.await`, and the dbus keyboard Release is a
// zbus method call -- genuinely async. `MouseState`'s `Drop` (input.rs)
// answers the same constraint by doing no I/O itself: it only wakes an
// ALREADY-RUNNING task (the rel-bridge pacer) that does the real work. This
// module mirrors that shape exactly: `KeyState::drop` hands its held set to
// an unbounded channel -- `mpsc::UnboundedSender::send` is synchronous,
// never blocks, and cannot fail loudly (a closed receiver just means the
// reaper is already gone, i.e. the station is shutting down and nothing
// downstream cares) -- and a reaper task spawned ONCE per station in
// `transport::serve` (beside the rel-bridge pacer it mirrors) performs the
// actual release.

use std::collections::{BTreeSet, HashSet};
use std::sync::atomic::{AtomicU64, Ordering};
use std::sync::Arc;
use std::time::Instant;

use tokio::sync::{mpsc, Mutex};

use crate::capture::{Capture, CONSOLE, I_KBD};
use crate::config::Config;
use crate::key_quirks::{key_gate, key_qnum, pace_edge, remap_key, KeyPacing};
use crate::key_roster::{Heard, Roster};
use crate::realtime_input::InputRouter;

/// One session's held-key set: values already resolved to whatever was
/// actually handed to the sink (a router's own key numbering, or QEMU's dbus
/// `qnum`) -- teardown replays exactly that value, not the wire keycode.
pub struct KeyState {
    held: HashSet<u16>,
    buttons: BTreeSet<u8>,
    heard: Heard,
    /// The newest stamp (`cseq`) of this client whose position was applied.
    cseq: u32,
    reap: ReapSender,
}

/// What a session still had down when it ended.
#[derive(Debug, Default, PartialEq, Eq)]
pub struct Owed {
    keys: Vec<u16>,
    pub(crate) buttons: Vec<u8>,
}

/// The station's half of every session: where its debts go, and who else is here.
#[derive(Clone)]
pub struct ReapSender {
    tx: mpsc::UnboundedSender<Owed>,
    roster: Arc<Roster>,
}

impl ReapSender {
    pub fn new(tx: mpsc::UnboundedSender<Owed>) -> Self {
        Self {
            tx,
            roster: Arc::default(),
        }
    }

    pub(crate) fn roster(&self) -> &Arc<Roster> {
        &self.roster
    }
}

pub type SharedKeys = Arc<Mutex<KeyState>>;

/// A fresh per-session tracker, paired with the station's reaper channel
/// (`run_reaper` below). Never reused across a reconnect -- unlike
/// `MouseState`, a new session owes nothing its predecessor held; the
/// predecessor's own teardown already queued that release.
pub fn new_session(reap: ReapSender) -> SharedKeys {
    let roster = reap.roster().clone();
    let session = Arc::new(Mutex::new(KeyState {
        held: HashSet::new(),
        buttons: BTreeSet::new(),
        heard: Heard::default(),
        cseq: 0,
        reap,
    }));
    roster.join(&session);
    session
}

impl KeyState {
    /// Record what was just actually sent. IDEMPOTENT and honest: a repeat
    /// `down` for a code already held, or an `up` for one not held, changes
    /// nothing -- so a double keyup (or a teardown racing a late real one)
    /// never queues a release for a key the guest does not have down.
    fn note_sent(&mut self, value: u16, down: bool) {
        if down {
            self.held.insert(value);
        } else {
            self.held.remove(&value);
        }
    }

    /// The same for a mouse button.
    pub(crate) fn note_button(&mut self, button: u8, down: bool) {
        if down {
            self.buttons.insert(button);
        } else {
            self.buttons.remove(&button);
        }
    }

    /// Take the client stamp `cseq` as applied. `false` when it is stale: this
    /// client has already said where the pointer went after it, and applying it
    /// would rewind the cursor. Another client's stamps say nothing about it.
    pub(crate) fn advance(&mut self, cseq: u32) -> bool {
        let fresh = crate::input::newer(cseq, self.cseq);
        if fresh {
            self.cseq = cseq;
        }
        fresh
    }

    /// This session's datagram plane is alive (key_roster.rs).
    pub(crate) fn pulse(&mut self, now: Instant) {
        self.heard.pulse(now);
    }

    /// What a client that went silent still holds, no longer this session's to
    /// release.
    pub(crate) fn take_if_silent(&mut self, now: Instant) -> Option<Owed> {
        if self.heard.silent(now) {
            self.take_owed()
        } else {
            None
        }
    }

    fn take_owed(&mut self) -> Option<Owed> {
        if self.held.is_empty() && self.buttons.is_empty() {
            return None;
        }
        Some(Owed {
            keys: self.held.drain().collect(),
            buttons: std::mem::take(&mut self.buttons).into_iter().collect(),
        })
    }

    #[cfg(test)]
    pub(crate) fn held_for_test(&self) -> &HashSet<u16> {
        &self.held
    }
}

impl Drop for KeyState {
    /// Session end. No I/O here -- see the module doc. `drain()` empties
    /// `held` before handing it off, so a `KeyState` that somehow drops
    /// twice (it cannot, `Drop` runs once, but the invariant is what makes
    /// the design safe) or races its own last `note_sent` never double-queues.
    fn drop(&mut self) {
        if let Some(owed) = self.take_owed() {
            let _ = self.reap.tx.send(owed);
        }
    }
}

/// Dispatch one type=3 record (moved out of `input::handle`'s match arm,
/// which is at its own file-size cap, and a natural seam: everything about a
/// key record's life -- routing, pacing/hold, per-session held-state, and
/// its eventual teardown release below -- now lives in one place instead of
/// being split across the dispatch table and a free function).
///
/// `code` is the WIRE keycode after the per-station `SH_KEY_REMAP` rewrite
/// (`remap_key`, still applied by the caller's context via `cfg.key_remap` --
/// done here so callers do not have to import `remap_key` themselves).
pub(crate) async fn handle_key(
    cap: &Capture,
    cfg: &Config,
    router: Option<&Arc<InputRouter>>,
    keys: &SharedKeys,
    raw_code: u16,
    down: bool,
) {
    // The per-station remap rewrites the WIRE code first, so every backend
    // below (and key_qnum's legacy-kbd quirk) sees the key the emulated
    // hardware actually has.
    let code = remap_key(raw_code as u32, &cfg.key_remap);
    // Keyboard-lag evidence chain, first daemon-side link: when this edge
    // ARRIVED, on the wall clock CTLTRACE and the sink tx/ack lines share
    // (SH_INPUT_TELEMETRY >= 1, else free). The backend named is where the
    // edge is ROUTED below: the matrix sinks by name, everything else lands
    // on the QEMU/dbus keyboard path.
    crate::input_telemetry::key_recv(
        router
            .filter(|r| r.routes_keys(cfg))
            .map(|r| r.backend())
            .unwrap_or("dbus"),
        code,
        down,
    );
    // mamecmd/mamesock (the IRIX station) have no D-Bus connection at all --
    // Capture.main_conn is None for every non-QEMU backend, which is exactly
    // why browser keys had never reached that guest. Route it to the key
    // matrix instead (the Lua agent's command file, or the same KEY verbs
    // over the ctlsock control socket); every other backend keeps the
    // classic path byte for byte.
    //
    // gallery-hid is NOT routed here even though its sink implements
    // try_key: it is scoped to Solaris/QNX pointer drivers and has no
    // keyboard minor, so keys stay on QEMU's normal keyboard path. The stock
    // guest keyboard driver consumes this D-Bus injection. x11test joins
    // only when SH_X11TEST_KEYS is set (routes_keys).
    //
    // `key` WAITS for a full sink to make room rather than dropping the edge
    // (a pasted line used to lose everything past the sink's queue), and a
    // refusal it cannot wait out is LOUD: before, the result was discarded and
    // a lost keystroke left no trace on the router's side at all.
    if let Some(router) = router.filter(|r| r.routes_keys(cfg)) {
        let value = code as u16;
        match router.key(value, down, false).await {
            Ok(_) => {}
            // Unmapped scancodes are counted and named by the sink itself.
            Err(crate::realtime_input::Reject::Unsupported) => {}
            Err(e) => {
                crate::input_telemetry::record_router_drop(router.backend());
                eprintln!(
                    "[input] key edge REJECTED code=0x{value:04x} down={down} backend={} err={e:?}",
                    router.backend()
                );
            }
        }
        keys.lock().await.note_sent(value, down);
        return;
    }
    key(cap, code, down, cfg, keys).await;
}

/// What the guest was last told of every key on the dbus path, by all sessions.
static TOLD: [AtomicU64; 4] = [const { AtomicU64::new(0) }; 4];

fn tell(qnum: u16, down: bool) {
    if let Some(word) = TOLD.get(usize::from(qnum / 64)) {
        let bit = 1 << (qnum % 64);
        if down {
            word.fetch_or(bit, Ordering::Relaxed);
        } else {
            word.fetch_and(!bit, Ordering::Relaxed);
        }
    }
}

pub(crate) fn told_down(qnum: u16) -> bool {
    TOLD.get(usize::from(qnum / 64))
        .is_some_and(|word| word.load(Ordering::Relaxed) >> (qnum % 64) & 1 == 1)
}

async fn send_key(conn: &zbus::Connection, code: u32, qnum: u32, down: bool) {
    let m = if down { "Press" } else { "Release" };
    tell(qnum as u16, down);
    if let Err(e) = conn
        .call_method(None::<&str>, CONSOLE, Some(I_KBD), m, &(qnum,))
        .await
    {
        eprintln!("[input] key {m} code=0x{code:x} qnum=0x{qnum:x} ERR: {e}");
    }
    crate::input_telemetry::key_sent(code, down);
}

/// The classic QEMU/dbus keyboard path (moved from `input.rs`, plus the
/// held-key bookkeeping: recorded right after the value that was actually
/// sent, gated or not, so `held` always matches what the guest was last told).
///
/// The three knobs share ONE gate (`key_quirks::pace_edge`), so a whole pasted
/// line is paced in arrival order: press -> (hold) -> release -> (gap) -> next
/// press, and a key's press -> (lead) after the Shift/Ctrl/Alt edge in front of
/// it. Events queue behind the mutex when the client types faster than the
/// pacing allows; nothing is reordered and nothing is dropped.
pub(crate) async fn key(cap: &Capture, code: u32, down: bool, cfg: &Config, keys: &SharedKeys) {
    let Some(conn) = cap.main_conn.as_ref() else {
        return;
    };
    let qnum = key_qnum(code, cfg.legacy_kbd);
    let pacing = KeyPacing::from_ms(cfg.key_min_hold_ms, cfg.key_min_gap_ms, cfg.key_mod_lead_ms);
    let send = async {
        send_key(conn, code, qnum, down).await;
        keys.lock().await.note_sent(qnum as u16, down);
    };
    pace_edge(key_gate(), pacing, qnum, down, send).await;
}

/// Send a bare Release straight to the guest keyboard, bypassing BOTH the
/// `SH_KEY_MIN_HOLD_MS`/`_GAP_MS`/`SH_KEY_MOD_LEAD_MS` pacing gate (there is no longer a
/// session to pace fairly against; nothing queues behind one that no longer
/// exists) and the keyboard-lag CTLTRACE evidence chain
/// (`input_telemetry::key_sent`, docs/lab/keyboard-lag-investigation): this
/// is a synthetic release the daemon owes the guest at TEARDOWN, not a
/// keystroke a visitor made, and counting it as one would corrupt that
/// chain's "when did this edge arrive" story. For the same reason it never
/// goes near `input_trace.rs`'s sampled per-input spans -- this function is
/// reached only from the reaper below, never from `input::handle`'s dispatch
/// table, so a teardown release cannot be mistaken for a visitor action.
async fn force_release_dbus(cap: &Capture, qnum: u16) {
    if let Some(conn) = cap.main_conn.as_ref() {
        edge_on(conn, qnum, false).await;
    }
}

/// The bare edge itself; also for a modifier the guest kept (x11_mods.rs).
pub(crate) async fn edge_on(conn: &zbus::Connection, qnum: u16, down: bool) {
    let m = if down { "Press" } else { "Release" };
    tell(qnum, down);
    if let Err(e) = conn
        .call_method(None::<&str>, CONSOLE, Some(I_KBD), m, &(qnum as u32,))
        .await
    {
        eprintln!("[input] {m} qnum=0x{qnum:x} ERR: {e}");
    }
}

/// Count one forced release. Split out of `run_reaper`'s loop body to the
/// smallest possible unit so the counting behaviour -- "the probe counts
/// what it claims" -- is testable without a live `Capture`/router (the
/// codebase's tests never construct either; see `capture/mod.rs`).
fn count_forced_release() {
    crate::probes::probe!(KEY_FORCE_RELEASE_TEARDOWN);
}

/// Release everything in `owed` the same way it was sent: through the router
/// when this station routes that kind of edge, otherwise straight down the dbus
/// path, exactly as `handle_key` and `input::handle` decided for the live edge.
async fn release(cap: &Capture, cfg: &Config, router: Option<&Arc<InputRouter>>, owed: Owed) {
    let pointer = router.filter(|r| r.routes_buttons(cfg));
    let routed = router.filter(|r| r.routes_keys(cfg));
    for button in owed.buttons {
        crate::probes::probe!(BUTTON_FORCE_RELEASE_TEARDOWN);
        eprintln!("[input] teardown release btn={button}");
        // Where the guest's cursor is: nobody points any more.
        match pointer {
            Some(r) => {
                if let Err(e) = r.try_button(button, false) {
                    eprintln!("[input] teardown release btn={button} REJECTED err={e:?}");
                }
            }
            None => crate::input::button(cap, button as u32, false).await,
        }
    }
    for value in owed.keys {
        count_forced_release();
        match routed {
            Some(r) => {
                let _ = r.key(value, false, false).await;
            }
            None => force_release_dbus(cap, value).await,
        }
    }
}

/// A pointer record of session `me` is about to be applied: first let go of what
/// a visitor who vanished still holds (key_roster.rs). Awaited here, not queued
/// to the reaper, so the release cannot land behind this session's own press.
/// Returns the buttons it released.
pub(crate) async fn release_vanished(
    cap: &Capture,
    cfg: &Config,
    router: Option<&Arc<InputRouter>>,
    me: &SharedKeys,
) -> Vec<u8> {
    let now = Instant::now();
    let roster = {
        let mut st = me.lock().await;
        st.heard.input(now);
        st.reap.roster.clone()
    };
    if roster.alone() {
        return Vec::new();
    }
    let _turn = roster.turn.lock().await;
    let mut buttons = Vec::new();
    for owed in roster.take_silent(me, now).await {
        buttons.extend(&owed.buttons);
        release(cap, cfg, router, owed).await;
    }
    buttons
}

/// The reaper: one per station, spawned once in `transport::serve` beside the
/// rel-bridge pacer it mirrors. Drains every session's held batch as sessions end.
pub async fn run_reaper(
    cap: Capture,
    cfg: Arc<Config>,
    router: Option<Arc<InputRouter>>,
    mut rx: mpsc::UnboundedReceiver<Owed>,
) {
    while let Some(owed) = rx.recv().await {
        release(&cap, &cfg, router.as_ref(), owed).await;
    }
}

#[cfg(test)]
#[path = "key_state_tests.rs"]
mod tests;
