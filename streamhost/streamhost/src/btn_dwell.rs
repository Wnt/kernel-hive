//! The button dwell `SH_BTN_MIN_HOLD_MS` asks for, for the mamesock sink.
//!
//! An emulator that samples its mouse buttons once per emulated frame (FS-UAE,
//! Iris) never sees a press whose release arrives a few milliseconds later: a
//! touchpad tap or a fast click is lost. The writer therefore holds an edge
//! back until its button has been in the opposite state for the dwell, in both
//! directions, exactly like the x11test pacer (`x11_keys::Pacer`). Edges are
//! delayed, never dropped, and everything queued behind a held edge stays
//! behind it, so a click still lands where it was aimed.

use std::time::Duration;

use tokio::time::Instant;

/// Same cap as every other dwell knob: a typo must not wedge the pointer.
const MAX_MS: u64 = 250;

pub(crate) struct BtnDwell {
    hold: Duration,
    /// When each button's (wire numbers 1..=3) last edge was sent.
    last: [Option<Instant>; 3],
}

impl BtnDwell {
    pub(crate) fn new(hold: Duration) -> Self {
        Self {
            hold,
            last: [None; 3],
        }
    }

    /// `SH_BTN_MIN_HOLD_MS`; unset means no dwell on this sink.
    pub(crate) fn hold_from_env() -> Duration {
        let ms = std::env::var("SH_BTN_MIN_HOLD_MS")
            .ok()
            .and_then(|v| v.parse::<u64>().ok())
            .unwrap_or(0);
        Duration::from_millis(ms.min(MAX_MS))
    }

    /// Index of the button a `DOWNn` / `UPn` line drives; `None` for any other
    /// verb.
    fn button(line: &str) -> Option<usize> {
        match line {
            "DOWN1" | "UP1" => Some(0),
            "DOWN2" | "UP2" => Some(1),
            "DOWN3" | "UP3" => Some(2),
            _ => None,
        }
    }

    /// When `line` may be sent, or `None` if it may be sent at `now`.
    pub(crate) fn wait_until(&self, line: &str, now: Instant) -> Option<Instant> {
        let last = self.last[Self::button(line)?]?;
        Some(last + self.hold).filter(|ready| *ready > now)
    }

    /// Record that `line` was sent at `now`.
    pub(crate) fn sent(&mut self, line: &str, now: Instant) {
        if let Some(b) = Self::button(line) {
            self.last[b] = Some(now);
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    const HOLD: Duration = Duration::from_millis(150);

    #[test]
    fn an_instant_click_is_stretched_and_a_long_one_is_not() {
        let t0 = Instant::now();
        let mut d = BtnDwell::new(HOLD);
        assert_eq!(d.wait_until("DOWN1", t0), None);
        d.sent("DOWN1", t0);
        assert_eq!(d.wait_until("UP1", t0), Some(t0 + HOLD));
        assert_eq!(d.wait_until("UP1", t0 + HOLD), None);
    }

    #[test]
    fn the_second_press_of_a_double_click_waits_for_the_gap() {
        let t0 = Instant::now();
        let mut d = BtnDwell::new(HOLD);
        d.sent("UP1", t0);
        assert_eq!(d.wait_until("DOWN1", t0), Some(t0 + HOLD));
    }

    #[test]
    fn buttons_are_independent_and_other_verbs_never_wait() {
        let t0 = Instant::now();
        let mut d = BtnDwell::new(HOLD);
        d.sent("DOWN1", t0);
        assert_eq!(d.wait_until("DOWN2", t0), None);
        assert_eq!(d.wait_until("MOVEA 10 20", t0), None);
        assert_eq!(d.wait_until("KEY 1 :a b", t0), None);
    }

    #[test]
    fn no_dwell_means_no_wait() {
        let t0 = Instant::now();
        let mut d = BtnDwell::new(Duration::ZERO);
        d.sent("DOWN1", t0);
        assert_eq!(d.wait_until("UP1", t0), None);
    }
}
