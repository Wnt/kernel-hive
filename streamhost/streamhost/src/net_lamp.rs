//! The network lamp of a machine in QEMU: lit while packets go over its cable.
//!
//! QEMU counts no packets, but the kernel does, for each tap that a guest is plugged
//! into. Which ones they are QEMU's open files say. A guest on QEMU's own closed network
//! has no tap, and no such lamp.

use std::path::Path;

#[derive(Default)]
pub struct Net {
    counters: Vec<String>,
    last: Option<u64>,
}

impl Net {
    /// The taps of the QEMU whose `qemu.pid` lies beside `sock`.
    pub fn of(sock: &str) -> Self {
        let counters = taps(&Path::new(sock).with_file_name("qemu.pid"))
            .unwrap_or_default()
            .iter()
            .flat_map(|tap| {
                ["rx", "tx"].map(|way| format!("/sys/class/net/{tap}/statistics/{way}_packets"))
            })
            .filter(|path| Path::new(path).exists())
            .collect();
        Self {
            counters,
            last: None,
        }
    }

    pub fn is_there(&self) -> bool {
        !self.counters.is_empty()
    }

    /// Whether a packet has gone by since the last look.
    pub fn look(&mut self) -> bool {
        let count = self
            .counters
            .iter()
            .filter_map(|path| {
                std::fs::read_to_string(path)
                    .ok()?
                    .trim()
                    .parse::<u64>()
                    .ok()
            })
            .sum();
        self.last.replace(count).is_some_and(|last| last != count)
    }
}

fn taps(pid_file: &Path) -> Option<Vec<String>> {
    let pid: u32 = std::fs::read_to_string(pid_file)
        .ok()?
        .trim()
        .parse()
        .ok()?;
    let files = std::fs::read_dir(format!("/proc/{pid}/fdinfo")).ok()?;
    let taps = files
        .flatten()
        .filter_map(|file| tap(&std::fs::read_to_string(file.path()).ok()?))
        .collect();
    Some(taps)
}

/// The interface that an open file of a tap belongs to.
fn tap(info: &str) -> Option<String> {
    let name = info.lines().find_map(|line| line.strip_prefix("iff:"))?;
    let name = name.trim();
    (!name.is_empty() && !name.contains('/')).then(|| name.to_string())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn the_open_file_of_a_tap_names_it() {
        assert_eq!(
            tap("pos:\t0\niff:\twin95rn0\n").as_deref(),
            Some("win95rn0")
        );
        assert_eq!(tap("pos:\t0\nflags:\t02\n"), None);
        assert_eq!(tap("iff:\t\n"), None);
    }

    #[test]
    fn the_lamp_is_lit_while_packets_go_by() {
        let file = std::env::temp_dir().join(format!("kh-net-{}", std::process::id()));
        std::fs::write(&file, "7\n").unwrap();
        let mut net = Net {
            counters: vec![file.to_string_lossy().into_owned()],
            last: None,
        };
        assert!(!net.look(), "what went by before nobody saw");
        std::fs::write(&file, "9\n").unwrap();
        assert!(net.look());
        assert!(!net.look());
        std::fs::remove_file(&file).unwrap();
    }

    #[test]
    fn a_machine_without_a_tap_has_no_lamp() {
        assert!(!Net::of("/nowhere/lamps.sock").is_there());
    }
}
