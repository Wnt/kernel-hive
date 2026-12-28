//! What the disk drives of the machine do, for the sound of them: the 3D museum plays a
//! recording of such a drive for each motion (docs/lab/DRIVE-SOUNDS.md).
//!
//! An emulator with a control socket of ours tells of each motion in a line beside those of
//! its lamps (`lamps.rs`), to whoever asked for them with `LAMPS`:
//!
//!   EV DRIVE <ms> <fd0|fd1|hd|hd1> <motor|step|seek> <a> <b>
//!
//! `ms` is the machine's own time, so that the rhythm survives the way to the browser.
//! `motor` has 1 or 0 in `a`; `step` the half track it leaves and the way (-1 or 1), and
//! `seek` the cylinders from and to. No sound is sent, only this: a step weighs ten bytes.

use std::collections::BTreeMap;
use std::sync::{Mutex, OnceLock};

use tokio::sync::broadcast;

/// A visitor who falls behind by so many motions misses some.
const KEPT: usize = 2048;
pub const BYTES: usize = 10;

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Motion {
    ms: u32,
    drive: u8,
    what: u8,
    a: i16,
    b: i16,
}

const DRIVES: [(&str, u8); 4] = [("fd0", 0), ("fd1", 1), ("hd", 8), ("hd1", 9)];
const MOTOR: u8 = 1;
const WHATS: [(&str, u8); 3] = [("motor", MOTOR), ("step", 2), ("seek", 3)];

fn code(of: &[(&str, u8)], word: &str) -> Option<u8> {
    of.iter().find(|(w, _)| *w == word).map(|(_, code)| *code)
}

/// The motion that a line of the control socket tells of. The clock may wrap.
fn parse(line: &str) -> Option<Motion> {
    let mut words = line.strip_prefix("EV DRIVE ")?.split_ascii_whitespace();
    let motion = Motion {
        ms: words.next()?.parse::<u64>().ok()? as u32,
        drive: code(&DRIVES, words.next()?)?,
        what: code(&WHATS, words.next()?)?,
        a: words.next()?.parse().ok()?,
        b: words.next()?.parse().ok()?,
    };
    words.next().is_none().then_some(motion)
}

impl Motion {
    pub fn write(self, into: &mut Vec<u8>) {
        into.extend_from_slice(&self.ms.to_le_bytes());
        into.extend_from_slice(&[self.drive, self.what]);
        into.extend_from_slice(&self.a.to_le_bytes());
        into.extend_from_slice(&self.b.to_le_bytes());
    }
}

struct Shared {
    tx: broadcast::Sender<Motion>,
    /// The motors that turn, each as it was started.
    turning: Mutex<BTreeMap<u8, Motion>>,
}

static SHARED: OnceLock<Shared> = OnceLock::new();

fn shared() -> &'static Shared {
    SHARED.get_or_init(|| Shared {
        tx: broadcast::channel(KEPT).0,
        turning: Mutex::default(),
    })
}

/// Takes in a line of the control socket; false when it is not about a drive.
pub fn hear(line: &str) -> bool {
    if !line.starts_with("EV DRIVE ") {
        return false;
    }
    if let Some(motion) = parse(line) {
        let shared = shared();
        // Under the lock, so that who comes now hears of each motor once.
        let mut turning = shared.turning.lock().unwrap();
        if motion.what == MOTOR {
            if motion.a == 0 {
                turning.remove(&motion.drive);
            } else {
                turning.insert(motion.drive, motion);
            }
        }
        let _ = shared.tx.send(motion);
    }
    true
}

/// The emulator is gone, and its motors have stopped.
pub fn forget() {
    let shared = shared();
    let mut turning = shared.turning.lock().unwrap();
    for (_, motion) in std::mem::take(&mut *turning) {
        let _ = shared.tx.send(Motion { a: 0, ..motion });
    }
}

/// The motors that turn already, and every motion from now on.
pub fn subscribe() -> (Vec<Motion>, broadcast::Receiver<Motion>) {
    let shared = shared();
    let turning = shared.turning.lock().unwrap();
    (turning.values().copied().collect(), shared.tx.subscribe())
}

#[cfg(test)]
#[path = "drives_tests.rs"]
mod tests;
