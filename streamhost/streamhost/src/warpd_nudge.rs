//! `SH_WARPD_NUDGE=on`: during a drag, a mouse packet of the real device after each
//! position that went to the warpd agent.
//!
//! On a station with `SH_WARPD_BUTTONS=qemu` the agent sets the pointer and QEMU's
//! PS/2 mouse has the buttons. OS/2's Presentation Manager draws the pointer where
//! the agent puts it, but its loop for moving and sizing a window hardly looks at
//! a position that came without a mouse interrupt: under a steady motion the
//! outline stood still for 300 to 500 ms at a time while the pointer went on
//! (2026-12-29, the same under TCG and KVM). With one real packet per position the
//! outline follows. Numbers: docs/guests/os2warp.md.
//!
//! The packets are +1 and -1, so the pointer ends where the agent put it.

use std::sync::atomic::{AtomicU8, Ordering};

use tokio::sync::Notify;

use crate::capture::Capture;
use crate::config::{Config, InputBackend};

static DOWN: AtomicU8 = AtomicU8::new(0);
static MOVED: Notify = Notify::const_new();

pub(crate) fn enabled(value: Option<&str>) -> bool {
    match value {
        None | Some("" | "off") => false,
        Some("on") => true,
        Some(v) => panic!("invalid SH_WARPD_NUDGE={v:?}; expected off|on"),
    }
}

/// The mask of held buttons after this edge.
fn after(mask: u8, btn: u32, down: bool) -> u8 {
    let bit = 1u8.checked_shl(btn).unwrap_or(0);
    if down {
        mask | bit
    } else {
        mask & !bit
    }
}

/// QEMU's mouse was told about a button.
pub(crate) fn note_button(btn: u32, down: bool) {
    let _ = DOWN.fetch_update(Ordering::Relaxed, Ordering::Relaxed, |m| {
        Some(after(m, btn, down))
    });
}

/// The agent was sent `lines`.
pub(crate) fn note_sent(lines: &str) {
    if DOWN.load(Ordering::Relaxed) != 0 && lines.lines().any(|l| l.starts_with("M ")) {
        MOVED.notify_one();
    }
}

/// Once per station. Without it nothing listens, and a note costs an atomic.
pub(crate) fn spawn(cap: &Capture, cfg: &Config) {
    let wanted = enabled(std::env::var("SH_WARPD_NUDGE").ok().as_deref());
    if wanted && cfg.input_backend == InputBackend::Warpd && cfg.warpd_buttons_qemu {
        eprintln!("[warpd] nudge: the real mouse moves with every position of a drag");
        tokio::spawn(run(cap.clone()));
    }
}

async fn run(cap: Capture) {
    loop {
        MOVED.notified().await;
        if DOWN.load(Ordering::Relaxed) != 0 {
            crate::input::rel_motion(&cap, 1, 0).await;
            crate::input::rel_motion(&cap, -1, 0).await;
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_button_is_held_until_its_own_release() {
        let m = after(after(0, 0, true), 2, true);
        assert_eq!(after(m, 0, false), 1 << 2);
        assert_eq!(after(after(m, 0, false), 2, false), 0);
        assert_eq!(after(0, 40, true), 0);
    }

    #[test]
    fn off_unless_asked_for() {
        assert!(!enabled(None));
        assert!(!enabled(Some("off")));
        assert!(enabled(Some("on")));
    }
}
