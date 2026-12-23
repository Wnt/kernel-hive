//! Unit tests for `key_roster`: whose buttons may be let go, and when.
use super::*;
use crate::key_state::{new_session, ReapSender};
use tokio::sync::mpsc;

fn after(start: Instant, ms: u64) -> Instant {
    start + Duration::from_millis(ms)
}

#[tokio::test]
async fn a_vanished_visitors_button_is_released_once() {
    let (tx, mut rx) = mpsc::unbounded_channel();
    let reap = ReapSender::new(tx);
    let crashed = new_session(reap.clone());
    let next = new_session(reap.clone());
    let t0 = Instant::now();
    crashed.lock().await.pulse(t0);
    crashed.lock().await.note_button(0, true);

    let roster = reap.roster();
    assert!(roster.take_silent(&next, after(t0, 1000)).await.is_empty());
    let owed = roster.take_silent(&next, after(t0, 1600)).await;
    assert_eq!(owed.len(), 1);
    assert_eq!(owed[0].buttons, vec![0]);

    assert!(roster.take_silent(&next, after(t0, 1700)).await.is_empty());
    drop(crashed);
    assert!(rx.try_recv().is_err(), "its end owes nothing any more");
}

#[tokio::test]
async fn a_button_held_still_by_a_living_visitor_stays_down() {
    let (tx, _rx) = mpsc::unbounded_channel();
    let reap = ReapSender::new(tx);
    let dragging = new_session(reap.clone());
    let watching = new_session(reap.clone());
    let t0 = Instant::now();
    dragging.lock().await.note_button(0, true);
    for ms in (0..20_000).step_by(500) {
        dragging.lock().await.pulse(after(t0, ms)); // the ping alone
        let owed = reap
            .roster()
            .take_silent(&watching, after(t0, ms + 400))
            .await;
        assert!(owed.is_empty(), "cut at {ms} ms");
    }
}

#[tokio::test]
async fn a_session_never_releases_its_own() {
    let (tx, _rx) = mpsc::unbounded_channel();
    let reap = ReapSender::new(tx);
    let me = new_session(reap.clone());
    let _other = new_session(reap.clone());
    me.lock().await.pulse(Instant::now());
    me.lock().await.note_button(0, true);
    let late = after(Instant::now(), 60_000);
    assert!(reap.roster().take_silent(&me, late).await.is_empty());
}

#[test]
fn silence_means_nothing_from_a_client_without_a_pulse() {
    let t0 = Instant::now();
    let mut heard = Heard::default();
    heard.input(t0);
    assert!(!heard.silent(after(t0, 60_000)));
    heard.pulse(t0);
    heard.input(after(t0, 1000));
    assert!(!heard.silent(after(t0, 2000)));
    assert!(heard.silent(after(t0, 2500)));
}
