//! The lamps of a MAME machine, read from the machine itself: `SH_MAME_LAMPS`.
//!
//! mamectl's `ITEM <name>` answers with a value that the emulated machine holds, found by
//! the end of its name in MAME's own list. A station says which ones light which lamp:
//!
//!   SH_MAME_LAMPS=fd0=!:fdc:0:525ssdd/0/m_mon+m_system_port&1 hd=~/cur_lba
//!
//! Each lamp is lit while all of its terms, joined by `+`, hold. A term is a name, and
//! optionally `&<mask>` for the bits that count: it holds while they are not all zero.
//! `!` turns it round (a floppy drive's motor line is low while it turns), and `~` holds
//! while the value moves, for a drive that keeps its place but no lamp.
//!
//! The questions go over a connection of their own, and only while somebody watches.

use std::time::Duration;

use tokio::io::{AsyncBufReadExt, AsyncWriteExt, BufReader, Lines};
use tokio::net::unix::{OwnedReadHalf, OwnedWriteHalf};

use crate::lamps::{watched, Told};

/// As short as a lamp can flash and still be seen.
const LOOK: Duration = Duration::from_millis(100);
const RETRY: Duration = Duration::from_secs(5);
/// A machine that is asleep answers nothing, and wakes within a few seconds.
const PATIENCE: Duration = Duration::from_secs(15);

#[derive(Debug, PartialEq)]
struct Term {
    item: String,
    mask: u64,
    low: bool,
    moves: bool,
    last: Option<u64>,
}

#[derive(Debug, PartialEq)]
pub struct Lamp {
    word: String,
    terms: Vec<Term>,
    lit: Option<bool>,
}

impl Term {
    fn parse(text: &str) -> Option<Self> {
        let (low, rest) = text.strip_prefix('!').map_or((false, text), |t| (true, t));
        let (moves, rest) = rest.strip_prefix('~').map_or((false, rest), |t| (true, t));
        let (item, mask) = match rest.split_once('&') {
            Some((item, mask)) => (item, mask.parse().ok()?),
            None => (rest, u64::MAX),
        };
        (!item.is_empty()).then(|| Self {
            item: item.to_string(),
            mask,
            low,
            moves,
            last: None,
        })
    }

    fn holds(&mut self, value: u64) -> bool {
        let value = value & self.mask;
        let last = self.last.replace(value);
        let on = if self.moves {
            last.is_some_and(|last| last != value)
        } else {
            value != 0
        };
        on != self.low
    }
}

/// The lamps of the station, or nothing when it names none or one that cannot be read.
pub fn from_env() -> Vec<Lamp> {
    let text = std::env::var("SH_MAME_LAMPS").unwrap_or_default();
    parse(&text).unwrap_or_else(|| {
        eprintln!("[mame-lamps] cannot read SH_MAME_LAMPS={text}");
        Vec::new()
    })
}

fn parse(text: &str) -> Option<Vec<Lamp>> {
    text.split_whitespace()
        .map(|lamp| {
            let (word, terms) = lamp.split_once('=')?;
            Some(Lamp {
                word: word.to_string(),
                terms: terms.split('+').map(Term::parse).collect::<Option<_>>()?,
                lit: None,
            })
        })
        .collect()
}

pub async fn run(sock: &str, mut lamps: Vec<Lamp>, told: &Told) {
    loop {
        watched().await;
        if let Err(error) = look(sock, &mut lamps, told).await {
            eprintln!("[mame-lamps] {error}");
        }
        told.forget();
        for lamp in &mut lamps {
            lamp.lit = None;
            lamp.terms.iter_mut().for_each(|term| term.last = None);
        }
        tokio::time::sleep(RETRY).await;
    }
}

/// Reads the lamps until nobody watches or the emulator is gone.
async fn look(sock: &str, lamps: &mut [Lamp], told: &Told) -> anyhow::Result<()> {
    let mut machine = Machine::open(sock).await?;
    while crate::lamps::is_watched() {
        for lamp in lamps.iter_mut() {
            let mut lit = true;
            for term in &mut lamp.terms {
                // Every term is asked, lit or not: one that moves has to be followed.
                lit &= term.holds(machine.item(&term.item).await?);
            }
            if lamp.lit.replace(lit) != Some(lit) {
                told.hear(&format!("EV LAMP {} {}", lamp.word, u8::from(lit)));
            }
        }
        tokio::time::sleep(LOOK).await;
    }
    Ok(())
}

struct Machine {
    lines: Lines<BufReader<OwnedReadHalf>>,
    out: OwnedWriteHalf,
    asked: u64,
}

impl Machine {
    async fn open(sock: &str) -> anyhow::Result<Self> {
        let (read, out) = crate::station_path::connect(sock).await?.into_split();
        let lines = BufReader::new(read).lines();
        Ok(Self {
            lines,
            out,
            asked: 0,
        })
    }

    async fn item(&mut self, name: &str) -> anyhow::Result<u64> {
        self.asked += 1;
        let ours = format!("{} ", self.asked);
        tokio::time::timeout(PATIENCE, async {
            let line = format!("{ours}ITEM {name}\n");
            self.out.write_all(line.as_bytes()).await?;
            // The greeting and the events come on the same line and answer nothing.
            while let Some(line) = self.lines.next_line().await? {
                let Some(answer) = line.strip_prefix(&ours) else {
                    continue;
                };
                let value = answer
                    .strip_prefix("OK v=")
                    .and_then(|rest| rest.split(' ').next()?.parse::<i64>().ok());
                return value
                    .map(i64::cast_unsigned)
                    .ok_or_else(|| anyhow::anyhow!("{name}: {answer}"));
            }
            anyhow::bail!("the emulator is gone")
        })
        .await?
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_lamp_needs_all_of_its_terms() {
        let mut lamps = parse("fd0=!:fdc:0/0/m_mon+m_port&2").unwrap();
        let [motor, port] = lamps[0].terms.as_mut_slice() else {
            panic!("two terms");
        };
        assert_eq!(
            (motor.item.as_str(), port.item.as_str()),
            (":fdc:0/0/m_mon", "m_port")
        );
        assert!(motor.holds(0) && !motor.holds(1));
        assert!(port.holds(3) && !port.holds(5));
    }

    #[test]
    fn a_drive_that_only_keeps_its_place_is_lit_while_it_moves() {
        let mut lamps = parse("hd=~/cur_lba").unwrap();
        let term = &mut lamps[0].terms[0];
        assert_eq!(
            [7, 7, 8, 8].map(|v| term.holds(v)),
            [false, false, true, false]
        );
    }

    #[test]
    fn what_cannot_be_read_is_refused_whole() {
        assert_eq!(parse(""), Some(Vec::new()));
        for bad in ["fd0", "fd0=", "fd0=a&x", "fd0=a+"] {
            assert_eq!(parse(bad), None, "{bad}");
        }
    }
}
