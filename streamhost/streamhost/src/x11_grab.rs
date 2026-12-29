//! `SH_X11WARP_GRAB=relative`: keep a drag moving while the guest's window
//! manager holds an `XGrabServer`.
//!
//! olwm (sunos414) grabs the whole X server for as long as it rubber-bands a
//! window move or resize, and while a menu is held open with the button down.
//! A grabbed server reads no request from any other client, so this sink's
//! `WarpPointer`s pile up unread until the button comes up: the pointer stands
//! still, the window drops where it was, and then the pointer jumps. The
//! grabbing client is still driven by the DEVICE, so the only motion that can
//! reach such a drag is mouse motion.
//!
//! So the press warps and reads the pointer back, and from there until the
//! release motion goes out as relative D-Bus motion from that known position.
//! Button and relative motion then share ONE channel, so the release cannot
//! overtake the motion before it. Waiting for the grab to show itself instead
//! would race it: a warp that ran just before the grab but was not reported yet
//! would be counted twice.
//!
//! With no button held every warp carries a `QueryPointer`, because olwm's menu
//! items Move and Resize keep the grab until the next click. No answer within
//! `ANSWER_WAIT` means the server is grabbed, and motion is relative until the
//! answer comes.
//!
//! **This is not a second live mover** (the single-injector rule in the parent
//! module). Both paths are owned by the one worker thread, which uses exactly
//! one of them at a time: relative motion only while a button is held or a query
//! is unanswered.
//! The warp that met the grab is still queued in the server and runs when the
//! grab ends; the reply arrives right behind it and is what re-enables warping,
//! with a restate of the current target. The same happens, harmlessly, when a
//! busy guest was merely slow. The edge exclusion window is armed for a relative
//! edge too.
//!
//! Relative motion is exact only at gain 1, so pointer acceleration is set to
//! 1/1 through X on connect and with every edge (a `loadvm` drops the connection
//! and puts the guest's own value back). Steps stay under the 127 counts QEMU's
//! Sun mouse sends per event, so nothing is left in its accumulator.

use std::sync::atomic::Ordering;
use std::sync::mpsc::{Receiver, RecvTimeoutError, Sender, TryRecvError};
use std::sync::{Arc, OnceLock};
use std::time::{Duration, Instant};

use super::{trace_on, Shared, Warp, X11Conn};
use super::{READBACK_CONFIRMED, READBACK_RELATIVE, READBACK_UNCONFIRMED, VERIFY_TRIES};

/// A free server answers in a few ms, one repainting a raised window in up to
/// ~70; a grabbed one not until the grab ends. Too short is worse than too long:
/// a late warp then adds to the relative step sent in its place.
const ANSWER_WAIT: Duration = Duration::from_millis(120);
/// The same for a button edge, where no later motion can correct the position.
const EDGE_ANSWER_WAIT: Duration = Duration::from_millis(300);
/// How long the server may stay silent once every button is up. Long, because
/// olwm's menu items Move and Resize grab it until the next click.
const SILENT_MAX: Duration = Duration::from_secs(30);
/// While silent, write something this often: a guest reset under a grab leaves
/// a dead connection that only a write can notice.
const PING: Duration = Duration::from_secs(1);
const MAX_STEP: i32 = 100;
const STEP_PACE: Duration = Duration::from_millis(4);
/// A drag of at most this many motions gets a nudge, one count out and back,
/// before its release: olwm spends the first motion on starting the drag and
/// places the window by the next one, so a flick would drop it where it was.
const NUDGE_MOVES: u32 = 3;
/// Around the nudge, so that the guest sees separate motions: a Sun mouse
/// report takes ~40 ms at 1200 baud, and closer ones cancel out.
const NUDGE_PACE: Duration = Duration::from_millis(60);

/// The relative channel, taken from the capture at the first button edge.
pub(super) static RELATIVE: OnceLock<(tokio::runtime::Handle, zbus::Connection)> = OnceLock::new();

pub(super) fn offer_relative(conn: Option<&zbus::Connection>) {
    if let (None, Some(conn)) = (RELATIVE.get(), conn) {
        let _ = RELATIVE.set((tokio::runtime::Handle::current(), conn.clone()));
    }
}

fn enabled(value: Option<&str>) -> bool {
    match value {
        None | Some("" | "off") => false,
        Some("relative") => true,
        Some(v) => panic!("invalid SH_X11WARP_GRAB={v:?}; expected off|relative"),
    }
}

/// Split a move into steps of at most `MAX_STEP` per axis that sum exactly.
fn steps(dx: i32, dy: i32) -> Vec<(i32, i32)> {
    let n = (dx.abs().max(dy.abs()) + MAX_STEP - 1) / MAX_STEP;
    let at = |i: i32| (dx * i / n, dy * i / n);
    (1..=n)
        .map(|i| (at(i).0 - at(i - 1).0, at(i).1 - at(i - 1).1))
        .collect()
}

/// Where the pointer is, and the state of buttons and modifiers.
type Answer = Result<((i32, i32), u16), String>;

pub(super) struct Grabs {
    conn: Arc<X11Conn>,
    /// Targets for the asker thread to warp to and read back.
    ask: Sender<(u32, u32)>,
    answers: Receiver<Answer>,
    /// Where the guest's pointer is: its own readback, plus what was sent
    /// relatively since.
    pos: (i32, i32),
    /// The state that came with the last answer.
    state: u16,
    held: bool,
    /// Motions sent since the press.
    moves: u32,
    /// `Some` while a query is unanswered, i.e. the server is grabbed.
    silent_since: Option<Instant>,
    pinged: Instant,
}

/// The asker may still wait for a reply that will never come.
impl Drop for Grabs {
    fn drop(&mut self) {
        self.conn.stream().close();
    }
}

impl Grabs {
    pub(super) fn from_env(conn: &Arc<X11Conn>, root: u32) -> anyhow::Result<Option<Self>> {
        if !enabled(std::env::var("SH_X11WARP_GRAB").ok().as_deref()) {
            return Ok(None);
        }
        conn.stream().unlimited();
        let grabs = Self::new(conn, root);
        grabs.unit_gain()?;
        Ok(Some(grabs))
    }

    /// The reply is awaited on its own thread: a grab may outlast any limit.
    fn new(conn: &Arc<X11Conn>, root: u32) -> Self {
        use x11rb::protocol::xproto::ConnectionExt as _;
        let (ask, asked) = std::sync::mpsc::channel::<(u32, u32)>();
        let (answer, answers) = std::sync::mpsc::channel::<Answer>();
        let asker = conn.clone();
        std::thread::spawn(move || {
            while let Ok((x, y)) = asked.recv() {
                // One write for both: a grab landing between them would leave
                // the warp applied but unreported, and the first relative step
                // would then count it twice (seen as a 14 px offset).
                let got = asker
                    .warp_pointer(x11rb::NONE, root, 0, 0, 0, 0, x as i16, y as i16)
                    .and_then(|_| asker.query_pointer(root))
                    .map_err(|e| e.to_string())
                    .and_then(|c| c.reply().map_err(|e| e.to_string()))
                    .map(|r| {
                        (
                            (i32::from(r.root_x), i32::from(r.root_y)),
                            u16::from(r.mask),
                        )
                    });
                if answer.send(got).is_err() {
                    return;
                }
            }
        });
        Self {
            conn: conn.clone(),
            ask,
            answers,
            pos: (0, 0),
            state: 0,
            held: false,
            moves: 0,
            silent_since: None,
            pinged: Instant::now(),
        }
    }

    /// Between events: has the grab ended? Returns how long the worker may
    /// sleep. Fails when the server is gone.
    pub(super) fn poll(&mut self, shared: &Shared) -> anyhow::Result<Duration> {
        use x11rb::connection::Connection as _;
        use x11rb::protocol::xproto::ConnectionExt as _;
        let Some(since) = self.silent_since else {
            return Ok(Duration::from_secs(1));
        };
        match self.answers.try_recv() {
            Ok(got) => self.answered(shared, got)?,
            Err(TryRecvError::Disconnected) => anyhow::bail!("query thread gone"),
            Err(TryRecvError::Empty) => {
                if self.held {
                    // The clock runs from the release, not from the grab.
                    self.silent_since = Some(Instant::now());
                }
                anyhow::ensure!(
                    since.elapsed() < SILENT_MAX,
                    "X server silent for {SILENT_MAX:?} with no button held"
                );
                if self.pinged.elapsed() > PING {
                    self.pinged = Instant::now();
                    self.conn.no_operation()?;
                    self.conn.flush()?;
                }
            }
        }
        Ok(Duration::from_millis(5))
    }

    /// The outstanding query was answered: the grab is over and the warp that
    /// met it has just run, so state the current target again. olwm grabs
    /// twice per drag (once at the press, once at the first motion), so that
    /// restate may meet a grab too; `pos` is then still the guest's own answer.
    fn answered(&mut self, shared: &Shared, got: Answer) -> anyhow::Result<()> {
        (self.pos, self.state) = got.map_err(anyhow::Error::msg)?;
        self.silent_since = None;
        let (x, y) = {
            let p = shared
                .pending
                .lock()
                .unwrap_or_else(std::sync::PoisonError::into_inner);
            (p.cur_x, p.cur_y)
        };
        if trace_on() {
            eprintln!(
                "[x11warp-trace] grab over at {:?}; restate {x},{y}",
                self.pos
            );
        }
        if self.held || self.warp(shared, x, y, ANSWER_WAIT)?.is_none() {
            self.relative(x, y);
        }
        Ok(())
    }

    /// Warp and ask where the pointer is; `None` when the server is silent.
    fn warp(
        &mut self,
        shared: &Shared,
        x: u32,
        y: u32,
        wait: Duration,
    ) -> anyhow::Result<Option<(i32, i32)>> {
        shared.counters.warps.fetch_add(1, Ordering::Relaxed);
        self.ask.send((x, y))?;
        match self.answers.recv_timeout(wait) {
            Ok(got) => {
                (self.pos, self.state) = got.map_err(anyhow::Error::msg)?;
                Ok(Some(self.pos))
            }
            Err(RecvTimeoutError::Timeout) => {
                self.silent_since = Some(Instant::now());
                shared.counters.grabs.fetch_add(1, Ordering::Relaxed);
                if trace_on() {
                    eprintln!(
                        "[x11warp-trace] server grabbed; relative from {:?}",
                        self.pos
                    );
                }
                Ok(None)
            }
            Err(RecvTimeoutError::Disconnected) => anyhow::bail!("query thread gone"),
        }
    }

    fn relative(&mut self, x: u32, y: u32) -> bool {
        let Some((rt, conn)) = RELATIVE.get() else {
            return false;
        };
        let to = (x as i32, y as i32);
        for (i, step) in steps(to.0 - self.pos.0, to.1 - self.pos.1)
            .into_iter()
            .enumerate()
        {
            if i > 0 {
                std::thread::sleep(STEP_PACE);
            }
            rt.block_on(crate::input::rel_motion_on(conn, step.0, step.1));
        }
        self.pos = to;
        true
    }

    fn nudge(&self) {
        if let Some((rt, conn)) = RELATIVE.get() {
            for dx in [1, -1] {
                std::thread::sleep(NUDGE_PACE);
                rt.block_on(crate::input::rel_motion_on(conn, dx, 0));
            }
            std::thread::sleep(NUDGE_PACE);
        }
    }

    /// Gain 1, or relative motion would not be the distance asked for.
    fn unit_gain(&self) -> anyhow::Result<()> {
        use x11rb::protocol::xproto::ConnectionExt as _;
        self.conn.change_pointer_control(1, 1, 1, true, true)?;
        Ok(())
    }

    /// Apply one target; an ordered one also releases the edge held behind it.
    pub(super) fn take(&mut self, shared: &Shared, w: &Warp) -> anyhow::Result<()> {
        let started = Instant::now();
        let target = (w.x as i32, w.y as i32);
        let dragging = self.held;
        if w.verify {
            self.held = w.buttons != 0;
            self.unit_gain()?;
        }
        if !dragging {
            self.moves = 0;
        } else if target != self.pos {
            self.moves += 1;
        }
        let wait = if w.verify {
            EDGE_ANSWER_WAIT
        } else {
            ANSWER_WAIT
        };
        let mut verdict = READBACK_UNCONFIRMED;
        if !dragging && self.silent_since.is_none() {
            for _ in 0..if w.verify { VERIFY_TRIES } else { 1 } {
                match self.warp(shared, w.x, w.y, wait)? {
                    Some(at) if at == target => verdict = READBACK_CONFIRMED,
                    Some(_) => continue,
                    None => {}
                }
                break;
            }
            if self.held && verdict == READBACK_CONFIRMED {
                super::mods::release_stuck(self.state);
            }
        }
        if (dragging || self.silent_since.is_some()) && self.relative(w.x, w.y) {
            verdict = READBACK_RELATIVE;
            if dragging && !self.held && (1..=NUDGE_MOVES).contains(&self.moves) {
                self.nudge();
            }
        }
        if w.verify {
            match verdict {
                READBACK_UNCONFIRMED => &shared.counters.gaveup,
                _ => &shared.counters.confirmed,
            }
            .fetch_add(1, Ordering::Relaxed);
            shared
                .armed
                .store(verdict != READBACK_UNCONFIRMED, Ordering::Release);
            shared.release_edge(verdict);
            crate::input_telemetry::record_inject(
                "x11warp",
                1,
                started.elapsed().as_micros() as u64,
                None,
            );
        }
        Ok(())
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn steps_sum_exactly_and_stay_under_the_sun_mouse_clamp() {
        for (dx, dy) in [(0, 0), (1, -1), (10, 7), (100, 0), (101, -3), (-1151, 899)] {
            let s = steps(dx, dy);
            assert!(s.iter().all(|(x, y)| x.abs() <= 127 && y.abs() <= 127));
            assert_eq!(
                s.iter().fold((0, 0), |a, b| (a.0 + b.0, a.1 + b.1)),
                (dx, dy)
            );
        }
        assert!(steps(0, 0).is_empty());
        assert_eq!(steps(10, 7), vec![(10, 7)]);
    }

    #[test]
    fn off_unless_asked_for() {
        assert!(!enabled(None));
        assert!(!enabled(Some("off")));
        assert!(enabled(Some("relative")));
    }
}
