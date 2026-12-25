// TELLING THE CLIENT ITS INPUT ARRIVES. In one Safari 27.2 visit (2026-12-25) not
// one of the browser's input streams reached this daemon in 14 connections, while
// moves (datagrams) and the picture were fine, and the browser could not know. So
// the session says which class streams it has: once at the start with none, which
// tells the client that this daemon acknowledges, then again for each arrival. The
// client leaves for WebRTC when they do not come (spa streamClient/inputAck.ts).

use std::sync::atomic::{AtomicU8, Ordering};
use std::sync::Arc;

use super::egress::send_params_input;

#[derive(Default)]
struct Arrived(AtomicU8);

impl Arrived {
    /// All bits so far, this one included. A tag no bit can hold changes nothing.
    fn add(&self, tag: u8) -> u8 {
        let bit = 1u8.checked_shl(u32::from(tag)).unwrap_or(0);
        self.0.fetch_or(bit, Ordering::Relaxed) | bit
    }

    fn count(&self) -> u32 {
        self.0.load(Ordering::Relaxed).count_ones()
    }
}

pub(super) struct InputAck {
    conn: Arc<wtransport::Connection>,
    arrived: Arrived,
}

impl InputAck {
    pub(super) fn new(conn: Arc<wtransport::Connection>) -> Arc<Self> {
        Arc::new(Self {
            conn,
            arrived: Arrived::default(),
        })
    }

    pub(super) fn announce(&self) {
        self.send(0);
    }

    pub(super) fn arrived(&self, tag: u8) {
        self.send(self.arrived.add(tag));
    }

    /// Distinct input streams seen in this session, for SESSION_ENDED.
    pub(super) fn count(&self) -> u32 {
        self.arrived.count()
    }

    /// Spawned: an acknowledgement never holds up the input it is about.
    fn send(&self, bits: u8) {
        let conn = self.conn.clone();
        tokio::spawn(async move {
            let _ = send_params_input(&conn, bits).await;
        });
    }
}

#[cfg(test)]
mod tests {
    use super::Arrived;

    #[test]
    fn each_class_adds_its_bit_once() {
        let seen = Arrived::default();
        assert_eq!(seen.add(1), 0b0010);
        assert_eq!(seen.add(3), 0b1010);
        assert_eq!(seen.add(3), 0b1010);
        assert_eq!(seen.add(200), 0b1010);
        assert_eq!(seen.count(), 2);
    }
}
