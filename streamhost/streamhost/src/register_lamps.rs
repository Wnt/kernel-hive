//! The registers that a machine's console shows in lamps, one for each bit.
//!
//! An emulator with such a console writes them into a file that it has mapped, as a ring
//! of samples: a u32 `head`, a u32 that is not for us, then 64 samples of 16 words of 64 bits,
//! all of the youngest byte first. Sample `n` goes to place `n % 64`, and `head` is the
//! number of samples written (scripts/besm6/patches). The station says where the file is,
//! and which lamps each word lights, in the order of the words:
//!
//!   SH_REGISTER_LAMPS_FILE=/data/vms/streamhost/stations/besm6/work/lamps.bin
//!   SH_REGISTER_LAMPS=brz0:1-48,...,acc:1-48,rmr:1-48,grp:1-48,pc:1-16
//!
//! `acc:1-48` has the lamp `acc_1` for its youngest bit and `acc_48` for its oldest. DEC
//! counted from the oldest, so a register of the PDP-7 is `ac:17-0`. A name without
//! numbers is one lamp, of the youngest bit. A word may hold several, the youngest first:
//! `run+fetch+-+pc:17-3` has bit 0 for `run`, 1 for `fetch`, 2 for nobody and 15 more for
//! `pc`. `-` alone passes over the word.
//!
//! A register goes out as one number, `"bits":{"acc":10}`, in which bit `n` is the lamp
//! `acc_n`, whichever end the machine counts from: here `acc_1` and `acc_3` are lit.

use std::collections::BTreeMap;
use std::io::{Error, ErrorKind};
use std::os::unix::fs::FileExt;

use serde_json::json;

const PLACES: u64 = 64;
const WORDS: usize = 16;
const HEAD: u64 = 8;
const SAMPLE: usize = WORDS * 8;
/// JavaScript has whole numbers of 53 bits.
const HIGHEST: u32 = 52;

#[derive(Debug, PartialEq)]
enum Lamps {
    None,
    One(String),
    /// The numbers of the lamps of the youngest and the oldest bit.
    Row(String, u32, u32),
}

impl Lamps {
    fn parse(text: &str) -> Option<Self> {
        if text == "-" {
            return Some(Self::None);
        }
        let (name, ends) = match text.split_once(':') {
            Some((name, ends)) => (name, Some(ends)),
            None => (text, None),
        };
        let plain = |c: char| c.is_ascii_alphanumeric() || c == '_';
        if name.is_empty() || !name.chars().all(plain) {
            return None;
        }
        let Some(ends) = ends else {
            return Some(Self::One(name.to_string()));
        };
        let (youngest, oldest) = ends.split_once('-')?;
        let (youngest, oldest): (u32, u32) = (youngest.parse().ok()?, oldest.parse().ok()?);
        (youngest.max(oldest) <= HIGHEST).then(|| Self::Row(name.to_string(), youngest, oldest))
    }

    /// How many bits of the word they take.
    fn width(&self) -> u32 {
        match self {
            Self::None | Self::One(_) => 1,
            Self::Row(_, youngest, oldest) => youngest.abs_diff(*oldest) + 1,
        }
    }
}

/// The lamps of one word, the youngest first.
fn parse_word(text: &str) -> Option<Vec<Lamps>> {
    let lamps: Vec<_> = text.split('+').map(Lamps::parse).collect::<Option<_>>()?;
    (lamps.iter().map(Lamps::width).sum::<u32>() <= u64::BITS).then_some(lamps)
}

/// The word as a number whose bit `n` is lamp `n`.
fn by_lamp(word: u64, youngest: u32, oldest: u32) -> u64 {
    (0..=youngest.abs_diff(oldest))
        .filter(|place| word >> place & 1 == 1)
        .map(|place| match youngest <= oldest {
            true => 1 << (youngest + place),
            false => 1 << (youngest - place),
        })
        .sum()
}

#[derive(Debug, PartialEq)]
pub struct Registers {
    file: String,
    words: Vec<Vec<Lamps>>,
}

impl Registers {
    pub fn from_env() -> Option<Self> {
        let file = std::env::var("SH_REGISTER_LAMPS_FILE").ok()?;
        let text = std::env::var("SH_REGISTER_LAMPS").unwrap_or_default();
        let registers = Self::parse(file, &text);
        if registers.is_none() {
            eprintln!("[register-lamps] cannot read SH_REGISTER_LAMPS={text}");
        }
        registers
    }

    fn parse(file: String, text: &str) -> Option<Self> {
        let words: Vec<_> = text.split(',').map(parse_word).collect::<Option<_>>()?;
        (words.len() <= WORDS).then_some(Self { file, words })
    }

    /// The newest sample, in the words of the lamps. The file is opened anew each time: a
    /// restarted emulator makes another one.
    pub fn look(&self) -> std::io::Result<String> {
        let file = crate::station_path::open_read(&self.file, libc::O_NONBLOCK)?;
        let mut head = [0; 4];
        file.read_exact_at(&mut head, 0)?;
        let newest = u32::from_le_bytes(head).wrapping_sub(1);
        if newest == u32::MAX {
            return Err(Error::new(ErrorKind::WouldBlock, "no sample yet"));
        }
        let mut sample = [0; SAMPLE];
        let place = u64::from(newest) % PLACES;
        file.read_exact_at(&mut sample, HEAD + place * SAMPLE as u64)?;
        Ok(self.words(&sample))
    }

    fn words(&self, sample: &[u8; SAMPLE]) -> String {
        let (mut has, mut on, mut bits) = (vec![], vec![], BTreeMap::new());
        for (word, bytes) in self.words.iter().zip(sample.as_chunks::<8>().0) {
            let mut rest = u64::from_le_bytes(*bytes);
            for lamps in word {
                match lamps {
                    Lamps::None => {}
                    Lamps::One(name) => {
                        has.push(name);
                        if rest & 1 == 1 {
                            on.push(name);
                        }
                    }
                    Lamps::Row(name, youngest, oldest) => {
                        bits.insert(name, by_lamp(rest, *youngest, *oldest));
                    }
                }
                rest = rest.checked_shr(lamps.width()).unwrap_or(0);
            }
        }
        json!({"by": "registers", "has": has, "on": on, "open": [], "bits": bits}).to_string()
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use serde_json::Value;

    fn registers(text: &str) -> Option<Registers> {
        Registers::parse("lamps.bin".into(), text)
    }

    #[test]
    fn a_bit_has_the_number_of_its_lamp() {
        assert_eq!(by_lamp(0b101, 1, 48), 0b1010);
        assert_eq!(by_lamp(1 << 47, 1, 48), 1 << 48);
        assert_eq!(by_lamp(1 << 48, 1, 48), 0, "past the oldest");
        // The PDP-7's lamp 17 is the youngest bit, 0 the oldest.
        assert_eq!(by_lamp(1, 17, 0), 1 << 17);
        assert_eq!(by_lamp(1 << 17, 17, 0), 1);
    }

    #[test]
    fn a_station_that_makes_no_sense_has_no_lamps() {
        for no in ["", "acc:", "acc:1", "acc:1-60", "a b:1-2", "acc:1-48,"] {
            assert_eq!(registers(no), None, "{no}");
        }
        assert_eq!(registers("a:1-48+b:1-17"), None, "65 bits");
        assert_eq!(registers(&["pc:1-16"; 17].join(",")), None);
    }

    #[test]
    fn the_words_go_out_in_the_order_of_the_station() {
        let mut sample = [0; SAMPLE];
        for (place, word) in [(0, 0b11u64), (1, 7), (2, 1), (3, 0), (4, 1)] {
            sample[place * 8..][..8].copy_from_slice(&word.to_le_bytes());
        }
        let told = registers("acc:1-48,-,run,halt,ac:17-0")
            .unwrap()
            .words(&sample);
        let told: Value = serde_json::from_str(&told).unwrap();
        assert_eq!(told["bits"], json!({"acc": 6, "ac": 1 << 17}));
        assert_eq!(told["on"], json!(["run"]));
        assert_eq!(told["has"], json!(["run", "halt"]));
    }

    #[test]
    fn a_word_may_hold_several() {
        let mut sample = [0; SAMPLE];
        sample[..8].copy_from_slice(&(1u64 << 1 | 1 << 3 | 1 << 5 | 1 << 18).to_le_bytes());
        let told = registers("run+fetch+-+pc:17-3+last")
            .unwrap()
            .words(&sample);
        let told: Value = serde_json::from_str(&told).unwrap();
        assert_eq!(told["on"], json!(["fetch", "last"]));
        assert_eq!(told["bits"], json!({"pc": 1 << 17 | 1 << 15}));
    }

    #[test]
    fn the_newest_sample_counts_and_none_is_no_lamps() {
        let path = std::env::temp_dir().join(format!("kh-register-lamps-{}", std::process::id()));
        let mut ring = vec![0; HEAD as usize + PLACES as usize * SAMPLE];
        std::fs::write(&path, &ring).unwrap();
        let registers = Registers::parse(path.to_string_lossy().into(), "acc:0-47").unwrap();
        assert!(registers.look().is_err());
        ring[..4].copy_from_slice(&66u32.to_le_bytes());
        ring[HEAD as usize + SAMPLE] = 5;
        std::fs::write(&path, &ring).unwrap();
        let told: Value = serde_json::from_str(&registers.look().unwrap()).unwrap();
        std::fs::remove_file(&path).unwrap();
        assert_eq!(told["bits"], json!({"acc": 5}));
    }
}
