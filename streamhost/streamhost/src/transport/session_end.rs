// WHY A SESSION ENDED, and whether it had to. The relay loop used to break on any
// send error and print a bare SESSION_ENDED, so nine drops in 75 s of one Safari
// 27 visit (2026-12-25) left nothing here to read. Two things live in this file:
// the reason for the journal, and the one send error that is not an end at all.

use std::time::Duration;

use wtransport::error::{ConnectionError, StreamWriteError};

/// Refusals in a row before a client is taken at its word.
const MAX_REFUSED_IN_ROW: u32 = 8;
const MAX_TEXT: usize = 120;

/// Counts video streams the client refused (STOP_SENDING) one after another.
/// A refusal is about ONE stream: the connection, its input and its audio are
/// alive, so the relay drops that picture and starts again from a keyframe.
#[derive(Default)]
pub(super) struct Refusals {
    in_row: u32,
    pub(super) total: u32,
}

impl Refusals {
    pub(super) fn sent(&mut self) {
        self.in_row = 0;
    }

    /// True when the session goes on without this access unit.
    pub(super) fn survives(&mut self, error: &anyhow::Error) -> bool {
        if !matches!(
            error.downcast_ref::<StreamWriteError>(),
            Some(StreamWriteError::Stopped(_))
        ) {
            return false;
        }
        self.in_row += 1;
        self.total += 1;
        self.in_row < MAX_REFUSED_IN_ROW
    }
}

/// The text after SESSION_ENDED. `closed` is None while the connection still
/// stands, i.e. when it is this daemon that ends the session. Never an address.
pub(super) fn describe(
    error: Option<&anyhow::Error>,
    closed: Option<&ConnectionError>,
    age: Duration,
    sent: u32,
    refused: u32,
    input_streams: u32,
) -> String {
    let text = |t: Option<String>| t.map_or_else(|| "-".to_string(), |t| tidy(&t));
    format!(
        "age_ms={} aus={sent} refused={refused} input_streams={input_streams} send=\"{}\" close=\"{}\"",
        age.as_millis(),
        text(error.map(|e| format!("{e:#}"))),
        text(closed.map(ToString::to_string)),
    )
}

/// The peer writes part of a close reason: one line, plain characters, short.
fn tidy(text: &str) -> String {
    text.chars()
        .filter(|c| c.is_ascii_graphic() && *c != '"' || *c == ' ')
        .take(MAX_TEXT)
        .collect()
}

#[cfg(test)]
mod tests {
    use super::*;
    use wtransport::VarInt;

    fn stopped() -> anyhow::Error {
        StreamWriteError::Stopped(VarInt::from_u32(7)).into()
    }

    #[test]
    fn a_refused_stream_is_not_the_end_until_it_is_every_stream() {
        let mut refusals = Refusals::default();
        for _ in 1..MAX_REFUSED_IN_ROW {
            assert!(refusals.survives(&stopped()));
        }
        assert!(!refusals.survives(&stopped()));
        refusals.sent();
        assert!(refusals.survives(&stopped()));
    }

    #[test]
    fn a_lost_connection_is_the_end() {
        let mut refusals = Refusals::default();
        assert!(!refusals.survives(&StreamWriteError::NotConnected.into()));
        assert!(!refusals.survives(&ConnectionError::TimedOut.into()));
        assert_eq!(refusals.total, 0);
    }

    #[test]
    fn the_line_names_both_causes_and_stays_one_line() {
        let line = describe(
            Some(&StreamWriteError::NotConnected.into()),
            Some(&ConnectionError::TimedOut),
            Duration::from_millis(1500),
            12,
            0,
            3,
        );
        assert!(line.starts_with("age_ms=1500 aus=12 refused=0 input_streams=3 send=\""));
        assert!(line.ends_with("close=\"connection timed out\""));
        assert_eq!(tidy("a\n\"b\" \u{1b}[1mc"), "ab [1mc");
        assert_eq!(tidy(&"x".repeat(500)).len(), MAX_TEXT);
    }
}
