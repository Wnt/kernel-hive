//! The drives of an emulator that says nothing of them: `SH_DISK_LAMPS`.
//!
//! Such an emulator still keeps the files of its disks open, and the kernel knows at which
//! byte each of them is read next (`pos` in /proc/<pid>/fdinfo). That place moves with
//! every read and write, and it is the place of the drive's arm as well:
//!
//!   SH_DISK_LAMPS=hd=disk.dd cd=tru64os.iso
//!
//! names the files by the end of their path, for the lamps `hd`, `cd`, `fd0`, `fd1`. The
//! process is the one of `SH_IDLE_PAUSE_PIDFILE`. An emulator that reads with `pread`
//! (MAME, QEMU) never moves the place; those have other ways (`mame_lamps.rs`, `lamps.rs`).
//!
//! Nothing is looked at while nobody watches.

use std::fs::File;
use std::os::unix::fs::FileExt;
use std::path::{Path, PathBuf};
use std::time::{Duration, Instant};

use crate::lamps::{is_watched, watched, Told};

/// Short enough that most ways of the arm are seen one by one.
const LOOK: Duration = Duration::from_millis(20);
/// How long a lamp stays lit after the last move.
const HOLD: Duration = Duration::from_millis(100);
/// How long to leave an emulator alone that is not there or has no such file.
const RETRY: Duration = Duration::from_secs(5);
/// The places that a hard disk's arm has (`drives.rs`).
const PLACES: u64 = 1024;

#[derive(Debug, PartialEq)]
struct Named {
    word: String,
    file: String,
}

struct Disk {
    word: String,
    /// Kept open: every look reads it anew.
    fdinfo: File,
    bytes: u64,
    pos: Option<u64>,
    lit_until: Option<Instant>,
}

fn parse(text: &str) -> Option<Vec<Named>> {
    text.split_whitespace()
        .map(|part| {
            let (word, file) = part.split_once('=')?;
            (!word.is_empty() && !file.is_empty()).then(|| Named {
                word: word.to_string(),
                file: file.to_string(),
            })
        })
        .collect()
}

/// Start watching the disk files of this station's emulator, if it names any.
pub fn install() {
    let text = std::env::var("SH_DISK_LAMPS").unwrap_or_default();
    let Some(names) = parse(&text) else {
        eprintln!("[disk-lamps] cannot read SH_DISK_LAMPS={text}");
        return;
    };
    let Ok(pidfile) = std::env::var("SH_IDLE_PAUSE_PIDFILE") else {
        return;
    };
    if !names.is_empty() {
        tokio::spawn(run(names, PathBuf::from(pidfile), Told::new("disk")));
    }
}

async fn run(names: Vec<Named>, pidfile: PathBuf, told: Told) {
    let started = Instant::now();
    let mut said = String::new();
    loop {
        watched().await;
        match open(&names, &pidfile) {
            Ok(mut disks) => {
                said.clear();
                for disk in &disks {
                    told.hear(&format!("EV LAMP {} 0", disk.word));
                }
                while is_watched() && look(&mut disks, started, &told) {
                    tokio::time::sleep(LOOK).await;
                }
                told.forget();
            }
            // Once for each reason: an emulator may be away for long.
            Err(error) => {
                let error = error.to_string();
                if error != said {
                    eprintln!("[disk-lamps] {error}");
                    said = error;
                }
            }
        }
        if is_watched() {
            tokio::time::sleep(RETRY).await;
        }
    }
}

/// Finds the named files among those that the emulator has open.
fn open(names: &[Named], pidfile: &Path) -> anyhow::Result<Vec<Disk>> {
    let pid: u32 = std::fs::read_to_string(pidfile)?.trim().parse()?;
    let proc = PathBuf::from(format!("/proc/{pid}"));
    let mut disks = Vec::new();
    for entry in std::fs::read_dir(proc.join("fd"))? {
        let fd = entry?;
        let Ok(path) = std::fs::read_link(fd.path()) else {
            continue;
        };
        let path = path.to_string_lossy();
        let Some(named) = names.iter().find(|n| path.ends_with(&n.file)) else {
            continue;
        };
        disks.push(Disk {
            word: named.word.clone(),
            fdinfo: File::open(proc.join("fdinfo").join(fd.file_name()))?,
            // Through the descriptor: the path may be one that only the emulator sees.
            bytes: std::fs::metadata(fd.path())?.len(),
            pos: None,
            lit_until: None,
        });
    }
    anyhow::ensure!(
        !disks.is_empty(),
        "process {pid} has none of the disks open"
    );
    Ok(disks)
}

/// The first line of a descriptor's fdinfo: `pos:` and the byte.
fn pos(fdinfo: &File) -> Option<u64> {
    let mut start = [0; 64];
    let read = fdinfo.read_at(&mut start, 0).ok()?;
    let line = std::str::from_utf8(&start[..read]).ok()?.lines().next()?;
    line.strip_prefix("pos:")?.trim().parse().ok()
}

/// One look at every disk; false when the emulator is gone.
fn look(disks: &mut [Disk], started: Instant, told: &Told) -> bool {
    for disk in disks {
        let Some(at) = pos(&disk.fdinfo) else {
            return false;
        };
        let now = Instant::now();
        for line in disk.moved(at, now, now.duration_since(started)) {
            told.hear(&line);
        }
    }
    true
}

impl Disk {
    /// The disk is read at byte `at` now: what there is to tell of it.
    fn moved(&mut self, at: u64, now: Instant, clock: Duration) -> Vec<String> {
        let mut lines = Vec::new();
        let last = self.pos.replace(at);
        if last.is_some_and(|last| last != at) {
            if self.lit_until.replace(now + HOLD).is_none() {
                lines.push(format!("EV LAMP {} 1", self.word));
            }
            let (from, to) = (self.place(last.unwrap_or(at)), self.place(at));
            if self.word == "hd" && from != to {
                lines.push(format!(
                    "EV DRIVE {} hd seek {from} {to}",
                    clock.as_millis()
                ));
            }
        } else if self.lit_until.is_some_and(|until| until <= now) {
            self.lit_until = None;
            lines.push(format!("EV LAMP {} 0", self.word));
        }
        lines
    }

    fn place(&self, at: u64) -> u64 {
        (u128::from(at) * u128::from(PLACES) / u128::from(self.bytes.max(1)))
            .min(u128::from(PLACES - 1)) as u64
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::io::{Read, Seek, SeekFrom, Write};

    #[test]
    fn the_files_are_named_for_their_lamps() {
        let names = parse("hd=disk.dd cd=img/os.iso").unwrap();
        assert_eq!(
            (names[1].word.as_str(), names[1].file.as_str()),
            ("cd", "img/os.iso")
        );
        assert_eq!(parse(""), Some(Vec::new()));
        for bad in ["hd", "hd=", "=disk"] {
            assert_eq!(parse(bad), None, "{bad}");
        }
    }

    #[test]
    fn the_place_in_an_open_file_is_the_arm() {
        let dir = std::env::temp_dir().join(format!("disk-lamps-{}", std::process::id()));
        std::fs::create_dir_all(&dir).unwrap();
        let (image, pidfile) = (dir.join("museum.dd"), dir.join("pid"));
        std::fs::File::create(&image)
            .unwrap()
            .write_all(&[0; 4096])
            .unwrap();
        std::fs::write(&pidfile, format!("{}\n", std::process::id())).unwrap();
        let mut file = std::fs::File::open(&image).unwrap();
        let mut disks = open(&parse("hd=museum.dd").unwrap(), &pidfile).unwrap();
        assert!(open(&parse("hd=other.dd").unwrap(), &pidfile).is_err());
        let disk = &mut disks[0];
        let t = Instant::now();
        let ms = Duration::from_millis;
        let read = |disk: &Disk| pos(&disk.fdinfo).unwrap();
        let at = read(disk);
        assert!(
            disk.moved(at, t, ms(0)).is_empty(),
            "the first look tells nothing"
        );
        file.seek(SeekFrom::Start(2040)).unwrap();
        file.read_exact(&mut [0; 8]).unwrap();
        let at = read(disk);
        assert_eq!(
            disk.moved(at, t, ms(7)),
            ["EV LAMP hd 1", "EV DRIVE 7 hd seek 0 512"]
        );
        assert!(disk.moved(at, t + ms(50), ms(57)).is_empty());
        assert_eq!(disk.moved(at, t + ms(100), ms(107)), ["EV LAMP hd 0"]);
        std::fs::remove_dir_all(&dir).unwrap();
    }
}
