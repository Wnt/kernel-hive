//! A modifier the guest still holds after everybody let go of it.
//!
//! netbsd14 loses about one key release in a hundred when a mouse event reaches
//! its X server within some 6 ms (2026-12-29, measured on a clone with QMP alone;
//! the kernel read the scancode, so QEMU had delivered it). A lost Shift is one
//! nobody can see: twm answers no click with a modifier, so no window moves again
//! until the station is reset.
//!
//! The press already reads the pointer back, and that reply names the modifiers.
//! One that no session holds is tapped before the button goes down: pressed as well,
//! because QEMU drops the release of a key it does not know to be down.

use std::time::Duration;

use super::grab::RELATIVE;

/// X modifier bit -> the QEMU key numbers behind it, left and right. Lock and
/// Num Lock stay down by design and are left alone.
const MODIFIERS: [(u16, [u16; 2]); 3] = [
    (1 << 0, [0x2a, 0x36]), // Shift
    (1 << 2, [0x1d, 0x9d]), // Control
    (1 << 3, [0x38, 0xb8]), // Mod1: Alt
];
/// The release must not meet the button in the guest the way the first one did.
const APART: Duration = Duration::from_millis(30);

/// The keys to tap for the state `mask`, given who is `down` by our books.
fn stuck(mask: u16, down: impl Fn(u16) -> bool) -> Vec<u16> {
    MODIFIERS
        .iter()
        .filter(|(bit, keys)| mask & bit != 0 && !keys.iter().any(|&k| down(k)))
        .flat_map(|(_, keys)| *keys)
        .collect()
}

/// Called on the warp worker's thread with the state a press read back.
pub(super) fn release_stuck(mask: u16) {
    let keys = stuck(mask, crate::key_state::told_down);
    let Some((rt, conn)) = RELATIVE.get().filter(|_| !keys.is_empty()) else {
        return;
    };
    eprintln!("[x11warp] the guest holds a modifier nobody does (state=0x{mask:x}); releasing");
    for down in [true, false] {
        for &key in &keys {
            rt.block_on(crate::key_state::edge_on(conn, key, down));
        }
        std::thread::sleep(APART);
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn releases_only_what_nobody_holds() {
        assert_eq!(stuck(0x1, |_| false), vec![0x2a, 0x36]);
        assert_eq!(stuck(0x1, |k| k == 0x36), Vec::<u16>::new());
        assert_eq!(stuck(0x5, |k| k == 0x2a), vec![0x1d, 0x9d]);
        // Caps Lock, Num Lock and the buttons are no stuck modifiers.
        assert_eq!(stuck(0x2 | 0x10 | 0x100, |_| false), Vec::<u16>::new());
    }
}
