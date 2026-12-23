//! Who is connected to this station, so that what a VANISHED visitor still held
//! can be let go before the next one points at anything.
//!
//! A browser that crashes says nothing: its session lives on until the transport
//! times out (15-30 s), and only then does its `KeyState` drop. Until 2026-12-23
//! whoever sat down in between, usually the same visitor, dragged a window with
//! no button down. So a pointer record from one session first takes what any
//! SILENT session still owes the guest.
//!
//! SILENT IS NOT STILL. A living WebTransport client is heard several times a
//! second (its RTT ping and its statistics; once a second in a background tab),
//! however quietly its visitor holds the button, so a drag is never cut by
//! somebody else's mouse. A WebRTC peer and an operator's drive have no such
//! pulse: their silence proves nothing, and only their own end releases.

use std::sync::{Arc, Mutex, Weak};
use std::time::{Duration, Instant};

use crate::key_state::{KeyState, Owed, SharedKeys};

/// How long a client with a pulse may be unheard before it counts as gone.
const SILENT: Duration = Duration::from_millis(1500);

/// When one session was last heard; `None` until its pulse has begun.
#[derive(Default)]
pub(crate) struct Heard(Option<Instant>);

impl Heard {
    /// A datagram arrived: the plane the ping keeps busy.
    pub(crate) fn pulse(&mut self, now: Instant) {
        self.0 = Some(now);
    }

    /// Input arrived, which alone does not promise that more will follow.
    pub(crate) fn input(&mut self, now: Instant) {
        if self.0.is_some() {
            self.0 = Some(now);
        }
    }

    pub(crate) fn silent(&self, now: Instant) -> bool {
        self.0
            .is_some_and(|at| now.saturating_duration_since(at) >= SILENT)
    }
}

type Session = Weak<tokio::sync::Mutex<KeyState>>;

#[derive(Default)]
pub struct Roster {
    sessions: Mutex<Vec<Session>>,
    /// Held from the look for a vanished visitor until the release has been
    /// sent, so that no other record, a press above all, slips in between.
    pub(crate) turn: tokio::sync::Mutex<()>,
}

impl Roster {
    pub(crate) fn join(&self, session: &SharedKeys) {
        let mut all = self.lock();
        all.retain(|s| s.strong_count() > 0);
        all.push(Arc::downgrade(session));
    }

    /// Nobody else is here: the common case, and nothing to look for.
    pub(crate) fn alone(&self) -> bool {
        self.lock().len() < 2
    }

    /// What every silent session but `me` still holds, taken off those sessions:
    /// their own end must not release it again, under somebody's new press.
    pub(crate) async fn take_silent(&self, me: &SharedKeys, now: Instant) -> Vec<Owed> {
        let others: Vec<SharedKeys> = self
            .lock()
            .iter()
            .filter_map(Weak::upgrade)
            .filter(|s| !Arc::ptr_eq(s, me))
            .collect();
        let mut owed = Vec::new();
        for other in others {
            owed.extend(other.lock().await.take_if_silent(now));
        }
        owed
    }

    fn lock(&self) -> std::sync::MutexGuard<'_, Vec<Session>> {
        self.sessions
            .lock()
            .unwrap_or_else(std::sync::PoisonError::into_inner)
    }
}

#[cfg(test)]
#[path = "key_roster_tests.rs"]
mod tests;
