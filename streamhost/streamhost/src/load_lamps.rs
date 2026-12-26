//! The two columns of lamps on a BeBox: how hard each of its processors works.
//!
//! `SH_LOAD_LAMPS=1` on the station. QEMU says which thread is which processor, and the
//! kernel counts the time that a thread has run. `load0_0` is the lowest lamp of the
//! first processor, `load0_15` the highest.

use serde_json::Value;

/// Lamps in a column.
const STEPS: u32 = 16;
/// How much of the last look a column shows; the rest is what it showed before.
const FRESH: f64 = 0.3;
/// The kernel counts in hundredths of a second (USER_HZ).
const TICKS: f64 = 100.0;

#[derive(Default)]
pub struct Load {
    threads: Vec<Thread>,
}

struct Thread {
    stat: String,
    ran: Option<u64>,
    share: f64,
}

impl Load {
    /// Whether this station has such lamps.
    pub fn wanted() -> bool {
        std::env::var("SH_LOAD_LAMPS").is_ok_and(|v| v == "1")
    }

    /// Takes in QEMU's answer to `query-cpus-fast`.
    pub fn learn(&mut self, answer: &Value) {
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

    pub fn is_known(&self) -> bool {
        !self.threads.is_empty()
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

    pub fn has(&self) -> impl Iterator<Item = String> + '_ {
        (0..self.threads.len()).flat_map(|cpu| (0..STEPS).map(move |step| lamp(cpu, step)))
    }

    pub fn on(&self) -> impl Iterator<Item = String> + '_ {
        self.threads
            .iter()
            .enumerate()
            .flat_map(|(cpu, thread)| (0..lit(thread.share)).map(move |step| lamp(cpu, step)))
    }
}

fn lamp(cpu: usize, step: u32) -> String {
    format!("load{cpu}_{step}")
}

fn lit(share: f64) -> u32 {
    (share * f64::from(STEPS)).round() as u32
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
    use serde_json::json;

    #[test]
    fn a_thread_has_run_for_what_the_kernel_counts() {
        let line = "7 (CPU 0/TCG) R 1 7 7 0 -1 4194368 5 0 0 0 1200 34 0 0 20 0 7 0 99";
        assert_eq!(ran(line), Some(1234));
        assert_eq!(ran("7 (x"), None);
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
