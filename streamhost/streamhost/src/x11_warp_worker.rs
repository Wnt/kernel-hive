//! `x11_warp`'s worker: connect to the guest's X server, warp and read back,
//! print the statistics, and start again when the connection stops answering.
//! Every wait in here has a limit (`guest_x11`).

use super::*;
use crate::guest_x11::{round_trip, warp_to};

/// A visitor who only moves the pointer asks the guest nothing, so a connection
/// a restore cut would look good until the first click. Ask this often.
const ALIVE_EVERY: Duration = Duration::from_secs(2);
const STAT_EVERY: Duration = Duration::from_secs(10);

/// Prints the statistics when they are due, connected or not: a station whose
/// pointer is down must say so, not fall silent.
struct StatClock(Instant);

impl StatClock {
    fn tick(&mut self, shared: &Shared) {
        if self.0.elapsed() >= STAT_EVERY {
            self.0 = Instant::now();
            eprintln!("[input-router] x11warp {}", shared.stat_line());
        }
    }
}

pub(super) fn run(
    display: String,
    shared: Arc<Shared>,
    reply_limit: Duration,
    paused: fn() -> bool,
) {
    let mut backoff_ms = 50u64;
    let mut stats = StatClock(Instant::now());
    while !shared.closed.load(Ordering::Acquire) {
        stats.tick(&shared);
        // Nobody answers in a paused guest. Asking on would only leave it a heap
        // of dead connections; it is reached the moment it goes on.
        if paused() {
            backoff_ms = 50;
            std::thread::sleep(Duration::from_millis(100));
            continue;
        }
        shared.health.store(HEALTH_STARTING, Ordering::Release);
        match crate::guest_x11::connect(&display, reply_limit, paused) {
            Ok((conn, root)) => {
                eprintln!("[x11warp] connected, round trip proven display={display} root={root}");
                shared
                    .last_err
                    .lock()
                    .unwrap_or_else(std::sync::PoisonError::into_inner)
                    .clear();
                backoff_ms = 50;
                if let Err(e) = run_connection(&shared, &Arc::new(conn), root, &mut stats, paused) {
                    shared.set_err(&format!("connection lost: {e:#}; reconnecting"));
                }
            }
            Err(e) => {
                shared.set_err(&format!(
                    "connect {display} failed: {e:#}; retry {backoff_ms}ms"
                ));
            }
        }
        // Down between connections; disarm, drop the queues and release any
        // held edges as GIVE-UPS — never as successes.
        shared.health.store(HEALTH_DOWN, Ordering::Release);
        shared.armed.store(false, Ordering::Release);
        {
            let mut p = shared
                .pending
                .lock()
                .unwrap_or_else(std::sync::PoisonError::into_inner);
            p.ordered.clear();
            p.latest_move = None;
        }
        let held = shared.edge_pending.swap(0, Ordering::AcqRel);
        if held > 0 {
            shared.counters.gaveup.fetch_add(held, Ordering::Relaxed);
            shared
                .readback
                .store(READBACK_UNCONFIRMED, Ordering::Release);
        }
        shared.settled.notify_waiters();
        let guard = shared
            .pending
            .lock()
            .unwrap_or_else(std::sync::PoisonError::into_inner);
        let _ = shared
            .cv
            .wait_timeout(guard, Duration::from_millis(backoff_ms));
        backoff_ms = (backoff_ms * 2).min(1000);
    }
}

fn run_connection(
    shared: &Shared,
    conn: &Arc<X11Conn>,
    root: u32,
    stats: &mut StatClock,
    paused: fn() -> bool,
) -> anyhow::Result<()> {
    use x11rb::protocol::xproto::ConnectionExt as _;
    // Restate the current browser-truth target once, then go Healthy.
    let (cx, cy) = {
        let p = shared
            .pending
            .lock()
            .unwrap_or_else(std::sync::PoisonError::into_inner);
        (p.cur_x, p.cur_y)
    };
    warp_to(conn, root, cx, cy)?;
    shared.health.store(HEALTH_HEALTHY, Ordering::Release);
    let mut answered = Instant::now();
    let mut held = false;
    // When the worker itself armed the window (set on confirm, below).
    let mut armed_since: Option<Instant> = None;
    let mut grabs = grab::Grabs::from_env(conn, root)?;

    loop {
        stats.tick(shared);
        if shared.closed.load(Ordering::Acquire) {
            return Ok(());
        }
        // ARMED: apply nothing until edge_done() or the counted expiry.
        if shared.armed.load(Ordering::Acquire) {
            let since = *armed_since.get_or_insert_with(Instant::now);
            if shared.expire_arm_if_due(since) {
                armed_since = None;
                continue;
            }
            let remaining = EDGE_HOLD_MAX
                .saturating_sub(since.elapsed())
                .max(Duration::from_millis(1));
            let guard = shared
                .pending
                .lock()
                .unwrap_or_else(std::sync::PoisonError::into_inner);
            let _ = shared.cv.wait_timeout(guard, remaining);
            continue;
        }
        armed_since = None;
        let idle = match grabs.as_mut() {
            Some(g) => g.poll(shared)?,
            None => Duration::from_secs(1),
        };

        let Some(w) = shared.take_next() else {
            // Not with a button down: a window manager may hold the server
            // grabbed, and silent, for as long as the drag lasts.
            if grabs.is_none() && !held && !paused() && answered.elapsed() >= ALIVE_EVERY {
                round_trip(conn, root)?;
                answered = Instant::now();
                continue;
            }
            let guard = shared
                .pending
                .lock()
                .unwrap_or_else(std::sync::PoisonError::into_inner);
            let _ = shared.cv.wait_timeout(guard, idle);
            continue;
        };

        if let Some(g) = grabs.as_mut() {
            g.take(shared, &w)?;
            continue;
        }

        let started = Instant::now();
        warp_to(conn, root, w.x, w.y)?;
        shared.counters.warps.fetch_add(1, Ordering::Relaxed);
        if trace_on() {
            eprintln!("[x11warp-trace] warp {},{} verify={}", w.x, w.y, w.verify);
        }
        if !w.verify {
            continue;
        }
        held = w.buttons != 0;
        // VERIFIED RESTATE: the edge held behind this target is released only
        // once the guest's own server reports the pointer AT the target — and
        // the exclusion window is armed FIRST, so no motion can slip between
        // the confirmation and the injection.
        let mut ok = false;
        let mut state = 0;
        for _try in 0..VERIFY_TRIES {
            let r = conn.query_pointer(root)?.reply()?;
            state = u16::from(r.mask);
            if (r.root_x as i32, r.root_y as i32) == (w.x as i32, w.y as i32) {
                ok = true;
                break;
            }
            shared.counters.retries.fetch_add(1, Ordering::Relaxed);
            if trace_on() {
                eprintln!(
                    "[x11warp-trace] readback {},{} != target {},{}; re-warp",
                    r.root_x, r.root_y, w.x, w.y
                );
            }
            warp_to(conn, root, w.x, w.y)?;
            shared.counters.warps.fetch_add(1, Ordering::Relaxed);
        }
        answered = Instant::now();
        if ok {
            if held {
                mods::release_stuck(state);
            }
            shared.counters.confirmed.fetch_add(1, Ordering::Relaxed);
            shared.armed.store(true, Ordering::Release);
            armed_since = Some(Instant::now());
            shared.release_edge(READBACK_CONFIRMED);
            crate::input_telemetry::record_inject(
                "x11warp",
                1,
                started.elapsed().as_micros() as u64,
                None,
            );
        } else {
            // Do NOT claim success: count the give-up, release the held edge
            // as one, and go unhealthy — the reconnect must re-prove the
            // round trip before this sink is believed again.
            shared.counters.gaveup.fetch_add(1, Ordering::Relaxed);
            shared.release_edge(READBACK_UNCONFIRMED);
            anyhow::bail!(
                "readback disagrees after {VERIFY_TRIES} tries: target {},{}",
                w.x,
                w.y
            );
        }
    }
}
