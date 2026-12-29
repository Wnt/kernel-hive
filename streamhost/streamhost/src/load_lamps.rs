//! The two columns of lamps on a BeBox: how hard each of its processors works.
//!
//! `SH_LOAD_LAMPS=1` on the station. QEMU says which thread is which processor, and the
//! kernel counts the time that a thread has run. `load0_0` is the lowest lamp of the
//! first processor, `load0_15` the highest.
//!
//! `SH_LOAD_LAMPS=bebox` where the guest is an emulated BeBox. BeOS writes the height of both
//! columns to the front panel itself, and one thread runs both processors, so the kernel's count
//! would say the same of each. The byte at `PANEL` has the first column in its upper half and the
//! second in its lower; 0 is dark and 15 is full.
//!
//! `SH_LOAD_LAMPS=host_a:23,host_b:23` names the columns of another machine and how many lamps each
//! has. With fewer processors than columns they take turns: one processor shows in both.

use serde_json::{json, Value};

/// Lamps in a column of the BeBox.
const STEPS: u32 = 16;
/// How much of the last look a column shows; the rest is what it showed before.
const FRESH: f64 = 0.3;
/// The kernel counts in hundredths of a second (USER_HZ).
const TICKS: f64 = 100.0;
/// The front panel's port, 0xc00 on the ISA bus, as the processor addresses it.
const PANEL: &str = "xp /1bx 0x80000c00";

#[derive(Default)]
pub struct Load {
    threads: Vec<Thread>,
    panel: Option<u8>,
    /// The named columns; none on a BeBox.
    named: Vec<Column>,
}

/// The name of a column and how many lamps it has.
type Column = (String, u32);

/// Where a station's load is to be read.
#[derive(Debug, PartialEq)]
pub enum Source {
    Threads,
    Named(Vec<Column>),
    Panel,
}

impl Source {
    /// `None` where the station has no such lamps.
    pub fn from_env() -> Option<Self> {
        Self::parse(&std::env::var("SH_LOAD_LAMPS").ok()?)
    }

    fn parse(text: &str) -> Option<Self> {
        match text {
            "1" => Some(Self::Threads),
            "bebox" => Some(Self::Panel),
            named => named
                .split(',')
                .map(|column| {
                    let (name, lamps) = column.split_once(':')?;
                    Some((name.to_owned(), lamps.parse().ok()?))
                })
                .collect::<Option<_>>()
                .map(Self::Named),
        }
    }

    /// Lamps of which nothing is known yet.
    pub fn load(&self) -> Load {
        let mut load = Load::default();
        if let Self::Named(columns) = self {
            load.named.clone_from(columns);
        }
        load
    }

    /// What to ask QEMU: of threads once, of the panel at every look.
    pub fn question(&self, load: &Load) -> Option<Value> {
        match self {
            Self::Threads | Self::Named(_) => load
                .threads
                .is_empty()
                .then(|| json!({"execute": "query-cpus-fast"})),
            Self::Panel => Some(json!({
                "execute": "human-monitor-command",
                "arguments": {"command-line": PANEL},
            })),
        }
    }
}

struct Thread {
    stat: String,
    ran: Option<u64>,
    share: f64,
}

impl Load {
    /// Takes in QEMU's answer to the question of the source.
    pub fn learn(&mut self, answer: &Value) {
        if let Some(line) = answer.as_str() {
            self.panel = panel(line);
            return;
        }
        self.threads = answer
            .as_array()
            .into_iter()
            .flatten()
            .filter_map(|cpu| cpu["thread-id"].as_u64())
            .map(|id| Thread {
                stat: format!("/proc/{id}/stat"),
                ran: None,
                share: 0.0,
            })
            .collect();
    }

    /// `secs` have gone by since the last look.
    pub fn look(&mut self, secs: f64) {
        for thread in &mut self.threads {
            let now = std::fs::read_to_string(&thread.stat)
                .ok()
                .and_then(|line| ran(&line));
            if let (Some(now), Some(last)) = (now, thread.ran) {
                let share = (now.saturating_sub(last) as f64 / TICKS / secs).min(1.0);
                thread.share += FRESH * (share - thread.share);
            }
            thread.ran = now;
        }
    }

    /// Each column with how many of its lamps are lit.
    fn columns(&self) -> Vec<(Column, u32)> {
        let bebox = |(cpu, lit): (usize, u32)| ((format!("load{cpu}"), STEPS), lit);
        if let Some(byte) = self.panel {
            let halves = [byte >> 4, byte & 15].map(height);
            return halves.into_iter().enumerate().map(bebox).collect();
        }
        if self.named.is_empty() {
            let lit = self.threads.iter().map(|t| lit(t.share, STEPS));
            return lit.enumerate().map(bebox).collect();
        }
        let shares = self.threads.iter().map(|t| t.share).cycle();
        let named = self.named.iter().zip(shares);
        named
            .map(|(column, share)| (column.clone(), lit(share, column.1)))
            .collect()
    }

    pub fn has(&self) -> impl Iterator<Item = String> + '_ {
        let all = self.columns().into_iter();
        all.flat_map(|((name, lamps), _)| (0..lamps).map(move |step| format!("{name}_{step}")))
    }

    pub fn on(&self) -> impl Iterator<Item = String> + '_ {
        let all = self.columns().into_iter();
        all.flat_map(|((name, _), lit)| (0..lit).map(move |step| format!("{name}_{step}")))
    }
}

/// The lamps for a half of the panel's byte. Sixteen steps on sixteen lamps leave one out; that 0 is
/// dark and 15 the whole column is an ESTIMATE.
fn height(half: u8) -> u32 {
    (u32::from(half) * STEPS + 7) / 15
}

/// The byte in a line like `0000000080000c00: 0x2f`.
fn panel(line: &str) -> Option<u8> {
    let byte = line.split_once(':')?.1.trim().strip_prefix("0x")?;
    u8::from_str_radix(byte, 16).ok()
}

fn lit(share: f64, lamps: u32) -> u32 {
    (share * f64::from(lamps)).round() as u32
}

/// The ticks a thread has run, from its line in /proc: `utime` and `stime`, the 14th and
/// 15th field. The name in brackets may hold blanks.
fn ran(line: &str) -> Option<u64> {
    let mut fields = line.rsplit_once(')')?.1.split_whitespace().skip(11);
    Some(fields.next()?.parse::<u64>().ok()? + fields.next()?.parse::<u64>().ok()?)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_thread_has_run_for_what_the_kernel_counts() {
        let line = "7 (CPU 0/TCG) R 1 7 7 0 -1 4194368 5 0 0 0 1200 34 0 0 20 0 7 0 99";
        assert_eq!(ran(line), Some(1234));
        assert_eq!(ran("7 (x"), None);
    }

    #[test]
    fn a_station_says_where_its_load_is() {
        assert_eq!(Source::parse("1"), Some(Source::Threads));
        assert_eq!(Source::parse("bebox"), Some(Source::Panel));
        assert_eq!(Source::parse("0"), None);
        let mut load = Load::default();
        assert!(Source::Threads.question(&load).is_some());
        load.learn(&json!([{"thread-id": 4_000_000_001_u64}]));
        assert!(Source::Threads.question(&load).is_none(), "once is enough");
        assert!(Source::Panel.question(&load).is_some());
    }

    #[test]
    fn the_panel_of_a_bebox_has_both_columns_in_a_byte() {
        let mut load = Load::default();
        load.learn(&json!("0000000080000c00: 0x30\r\n"));
        assert_eq!(load.has().count(), 32);
        assert_eq!(
            load.on().collect::<Vec<_>>(),
            ["load0_0", "load0_1", "load0_2"]
        );
        load.learn(&json!("0000000080000c00: 0x0f\r\n"));
        assert_eq!(load.on().count(), 16);
        assert!(load.on().all(|lamp| lamp.starts_with("load1_")));
        load.learn(&json!("Cannot access memory\r\n"));
        assert_eq!(load.has().count(), 0);
        assert_eq!((height(0), height(1), height(14)), (0, 1, 15));
    }

    #[test]
    fn named_columns_share_one_processor() {
        let source = Source::parse("host_a:23,host_b:23").unwrap();
        let mut load = source.load();
        assert!(source.question(&load).is_some());
        assert_eq!(load.has().count(), 0, "no processor known yet");
        load.learn(&json!([{"thread-id": 4_000_000_001_u64}]));
        assert_eq!(load.has().count(), 46);
        load.threads[0].share = 0.05;
        assert_eq!(load.on().collect::<Vec<_>>(), ["host_a_0", "host_b_0"]);
        assert_eq!(
            Source::parse("host_a"),
            None,
            "a column without its number of lamps"
        );
    }

    #[test]
    fn a_column_fills_from_below() {
        let mut load = Load::default();
        load.learn(&json!([{"thread-id": 4_000_000_001_u64}, {"thread-id": 4_000_000_002_u64}]));
        assert_eq!(load.has().count(), 32);
        load.look(0.1);
        assert_eq!(
            load.on().count(),
            0,
            "a thread that is not there does nothing"
        );
        load.threads[1].share = 0.13;
        assert_eq!(load.on().collect::<Vec<_>>(), ["load1_0", "load1_1"]);
        load.threads[1].share = 1.0;
        assert_eq!(load.on().count(), 16);
    }
}
