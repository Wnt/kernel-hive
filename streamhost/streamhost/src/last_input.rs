// When somebody last used this machine: the mtime of one empty file.
//
// The gallery's operations service (scripts/serve/idle_reset.py) puts a machine back
// on its golden an hour after its last input. The daemon only says when that was; the
// waiting, the order and the reset itself are the service's, so that 125 stations do
// not each decide on their own to restore at the same moment.
//
// The file is `<station>.input` beside the station's wake lease (idle.rs), on tmpfs:
// after a reboot of the host every guest starts from its golden and nothing is owed.
// For the same reason the daemon removes it at its own start, which starts the guest
// too. `reset-tile.sh` removes it after a reset. No file = nobody has used the machine
// since it was last put back.

use std::path::{Path, PathBuf};
use std::sync::atomic::{AtomicU64, Ordering};
use std::sync::OnceLock;
use std::time::{Instant, SystemTime};

/// At most one write in this long, however fast the pointer moves.
const EVERY_MS: u64 = 5_000;

static FILE: OnceLock<PathBuf> = OnceLock::new();
static START: OnceLock<Instant> = OnceLock::new();
/// Milliseconds since START of the last write, +1 so that 0 means "never".
static WRITTEN: AtomicU64 = AtomicU64::new(0);

/// Call once, from main, before the transports accept sessions.
pub fn install(station: &str) {
    let path = path_beside(&crate::idle::lease_path(station));
    if let Some(dir) = path.parent() {
        let _ = std::fs::create_dir_all(dir);
    }
    let _ = std::fs::remove_file(&path);
    let _ = START.set(Instant::now());
    let _ = FILE.set(path);
}

fn path_beside(lease: &str) -> PathBuf {
    Path::new(lease).with_extension("input")
}

/// The record types a person makes: pointer, button, key, relative motion, wheel and
/// touch. The page sends the others by itself (7, the re-home hint, on focus).
const fn by_hand(kind: u8) -> bool {
    matches!(kind, 1..=6)
}

/// Every input record on its way to the guest.
pub fn note(kind: u8) {
    let (Some(path), Some(start)) = (FILE.get(), START.get()) else {
        return;
    };
    if !by_hand(kind) {
        return;
    }
    let now = start.elapsed().as_millis() as u64 + 1;
    let last = WRITTEN.load(Ordering::Relaxed);
    if last != 0 && now - last.min(now) < EVERY_MS {
        return;
    }
    WRITTEN.store(now, Ordering::Relaxed);
    if let Err(e) = touch(path) {
        eprintln!("[last-input] {}: {e}", path.display());
    }
}

fn touch(path: &Path) -> std::io::Result<()> {
    std::fs::OpenOptions::new()
        .create(true)
        .append(true)
        .open(path)?
        .set_modified(SystemTime::now())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn it_is_beside_the_lease() {
        assert_eq!(
            path_beside("/run/streamhost/wake/win95.lease"),
            Path::new("/run/streamhost/wake/win95.input")
        );
    }

    #[test]
    fn only_what_a_person_does_counts() {
        assert!((1..=6).all(by_hand));
        assert!(![0, 7, 9, 10].into_iter().any(by_hand));
    }

    #[test]
    fn a_touch_makes_the_file_and_moves_its_time() {
        let path = std::env::temp_dir().join(format!("last-input-{}", std::process::id()));
        touch(&path).unwrap();
        let old = SystemTime::UNIX_EPOCH + std::time::Duration::from_secs(1_000);
        let file = std::fs::OpenOptions::new().append(true).open(&path);
        file.unwrap().set_modified(old).unwrap();
        touch(&path).unwrap();
        let now = std::fs::metadata(&path).unwrap().modified().unwrap();
        std::fs::remove_file(&path).unwrap();
        assert!(now > old + std::time::Duration::from_secs(1_000_000));
    }
}
