// What a session may be sent before its first keyframe: nothing. Used at the
// start, after a backlog skip and after a refused stream (session_end.rs).

/// Per-session join gate: a freshly-joined session must start its broadcast
/// relay on a KEYFRAME. The broadcast channel resumes mid-GOP for a joiner on a
/// busy station, and mid-GOP deltas reference frames the session never received
/// (the gap between the primed cached key and the subscription point), so they
/// must be discarded until the first key AU arrives. After that everything is
/// admitted unconditionally — steady-state relay is unchanged. The B1 backlog
/// policy (transport/backlog.rs) RE-ARMS this gate whenever a skip/Lagged
/// episode ends on a delta, so a resume can never relay broken references.
pub(super) struct JoinGate {
    seen_key: bool,
}

impl JoinGate {
    pub(super) fn new() -> Self {
        JoinGate { seen_key: false }
    }
    /// True = relay this AU; false = discard (pre-key delta).
    pub(super) fn admit(&mut self, is_key: bool) -> bool {
        if !self.seen_key {
            if !is_key {
                return false;
            }
            self.seen_key = true;
        }
        true
    }
}

#[cfg(test)]
mod tests {
    use super::JoinGate;

    /// Busy-station join (the 2026-07-11 freedos bug): the broadcast resumes
    /// mid-GOP, so every delta before the first key must be discarded, then
    /// everything relays.
    #[test]
    fn join_gate_discards_pre_key_deltas() {
        let mut g = JoinGate::new();
        assert!(!g.admit(false)); // mid-GOP delta -> discard
        assert!(!g.admit(false)); // still pre-key -> discard
        assert!(g.admit(true)); // first keyframe -> relay
        assert!(g.admit(false)); // chained delta -> relay
        assert!(g.admit(true)); // later keyframes -> relay
        assert!(g.admit(false));
    }

    /// Idle-station join: the keyframe-on-connect IDR is the first broadcast AU,
    /// so the gate must be transparent from the very first frame.
    #[test]
    fn join_gate_transparent_when_stream_starts_on_key() {
        let mut g = JoinGate::new();
        assert!(g.admit(true));
        assert!(g.admit(false));
        assert!(g.admit(false));
    }
}
