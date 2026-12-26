//! The console lamps of a PDP-11/70 that Open SIMH simulates on a Linux in QEMU.
//!
//! The simulator tells nobody what its processor does, but its variables lie in the
//! guest's memory, and `loadvm golden` puts them at the same physical address every time.
//! The station says where, as `scripts/dev/simh-panel.py` prints it after a new golden:
//!
//!   SH_SIMH_PANEL=APRFILE:0xdf8c4e0,wait_state:0xdf8c664,cm:0xdf8c68c,...
//!
//! They are read over the monitor that `lamps.rs` holds, and only while somebody watches.
//! The two selector switches stand at PROG PHY and DATA PATHS: the lamps show the address
//! of the instruction in physical memory, and R0, as the real one does in a WAIT.

use std::collections::BTreeMap;

use serde_json::{json, Value};

const WORD: u64 = 4;
const APRS: usize = 64;
const REGISTERS: usize = 8;
const PC: usize = 7;
/// Each variable, and how many words of it are read.
const NAMES: [(&str, usize); 7] = [
    ("APRFILE", APRS),
    ("R", REGISTERS),
    ("cm", 1),
    ("wait_state", 1),
    ("MMR0", 1),
    ("MMR3", 1),
    ("sim_is_running", 1),
];
/// What lies this close together is read at once.
const PAGE: u64 = 4096;
const MODES: [Option<&str>; 4] = [Some("kernel"), Some("super"), None, Some("user")];

pub struct Panel {
    at: BTreeMap<String, u64>,
}

/// What the processor held at one moment.
#[derive(Default)]
struct Cpu {
    words: BTreeMap<&'static str, Vec<u32>>,
}

impl Panel {
    /// The panel of this station, or nothing when it has none or one that cannot be read.
    pub fn from_env() -> Option<Self> {
        let text = std::env::var("SH_SIMH_PANEL").ok()?;
        let panel = Self::parse(&text);
        if panel.is_none() {
            eprintln!("[simh-panel] cannot read SH_SIMH_PANEL={text}");
        }
        panel
    }

    fn parse(text: &str) -> Option<Self> {
        let at: BTreeMap<_, _> = text
            .split(',')
            .map(|one| {
                let (name, at) = one.split_once(":0x")?;
                Some((name.to_string(), u64::from_str_radix(at, 16).ok()?))
            })
            .collect::<Option<_>>()?;
        NAMES
            .iter()
            .all(|(name, _)| at.contains_key(*name))
            .then_some(Self { at })
    }

    /// The stretches of memory to read: where each starts, and its words.
    fn spans(&self) -> Vec<(u64, u64)> {
        let mut parts: Vec<_> = NAMES
            .iter()
            .map(|(name, words)| (self.at[*name], self.at[*name] + *words as u64 * WORD))
            .collect();
        parts.sort_unstable();
        let mut spans: Vec<(u64, u64)> = Vec::new();
        for (from, to) in parts {
            match spans.last_mut() {
                Some(span) if from / PAGE == span.0 / PAGE => span.1 = span.1.max(to),
                _ => spans.push((from, to)),
            }
        }
        spans
            .into_iter()
            .map(|(from, to)| (from, (to - from) / WORD))
            .collect()
    }

    /// The questions to the monitor, in the order in which `words` takes the answers.
    pub fn questions(&self) -> Vec<Value> {
        self.spans()
            .into_iter()
            .map(|(from, words)| {
                let line = format!("xp /{words}xw {from:#x}");
                json!({"execute": "human-monitor-command", "arguments": {"command-line": line}})
            })
            .collect()
    }

    pub fn words(&self, answers: &[Value]) -> String {
        let read: BTreeMap<u64, u32> = answers
            .iter()
            .zip(self.spans())
            .flat_map(|(answer, (from, _))| {
                let words = dump(answer.as_str().unwrap_or_default());
                (0..).map(move |i| from + i * WORD).zip(words)
            })
            .collect();
        let words = NAMES
            .iter()
            .filter_map(|(name, count)| {
                let words = (0..*count as u64).map(|i| read.get(&(self.at[*name] + i * WORD)));
                Some((
                    *name,
                    words.map(Option::<&u32>::copied).collect::<Option<_>>()?,
                ))
            })
            .collect();
        let on = Cpu { words }.lit().unwrap_or_default();
        json!({"by": "simh", "has": has(), "on": on, "open": []}).to_string()
    }
}

/// The numbers of `000000000df8c4c0: 0x00000001 0x00000000`, line after line.
fn dump(text: &str) -> Vec<u32> {
    text.lines()
        .filter_map(|line| line.split_once(':'))
        .flat_map(|(_, words)| words.split_whitespace())
        .filter_map(|word| u32::from_str_radix(word.strip_prefix("0x")?, 16).ok())
        .collect()
}

fn has() -> Vec<String> {
    let bits = (0..22)
        .map(|n| format!("address_{n}"))
        .chain((0..16).map(|n| format!("data_{n}")));
    [
        "run",
        "master",
        "kernel",
        "super",
        "user",
        "prog_phy",
        "data_paths",
    ]
    .map(String::from)
    .into_iter()
    .chain(bits)
    .collect()
}

impl Cpu {
    fn one(&self, name: &str) -> Option<u32> {
        self.words.get(name)?.first().copied()
    }

    /// The lamps that are lit; none when this is not the memory of a PDP-11.
    fn lit(&self) -> Option<Vec<String>> {
        let registers = self.words.get("R")?;
        let (pc, r0) = (*registers.get(PC)?, *registers.first()?);
        let mode = MODES.get(self.one("cm")? as usize)?.as_ref()?;
        let waits = self.one("wait_state")?;
        if pc > 0o177_777 || waits > 1 || self.one("MMR3")? > 0o77 {
            return None;
        }
        let mut on = vec!["prog_phy".to_string(), "data_paths".to_string()];
        if self.one("sim_is_running")? != 0 {
            on.extend(["run".to_string(), (*mode).to_string()]);
            if waits == 0 {
                on.push("master".to_string());
            }
        }
        on.extend(bits("address", self.physical(pc)?, 22));
        on.extend(bits("data", r0, 16));
        Some(on)
    }

    /// Where the memory management of the PDP-11 puts an address of the instructions.
    fn physical(&self, address: u32) -> Option<u32> {
        const IO: u32 = 0o160_000;
        if self.one("MMR0")? & 1 == 0 {
            return Some(if address >= IO {
                address | 0o17_600_000
            } else {
                address
            });
        }
        let page = (self.one("cm")? << 4 | address >> 13) as usize;
        let start = self.words.get("APRFILE")?.get(page)? >> 10 & 0o17_777_700;
        let at = (start + (address & 0o17_777)) & 0o17_777_777;
        let wide = self.one("MMR3")? & 0o20 != 0;
        Some(if wide { at } else { at & 0o777_777 })
    }
}

fn bits(name: &str, value: u32, count: u32) -> impl Iterator<Item = String> + '_ {
    (0..count)
        .filter(move |n| value >> n & 1 == 1)
        .map(move |n| format!("{name}_{n}"))
}

#[cfg(test)]
#[path = "simh_panel_tests.rs"]
mod tests;
