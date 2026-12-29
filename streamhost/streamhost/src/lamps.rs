//! What the lamps of the machine show: which drives are being read or written, which
//! trays the guest has opened, which lock lamps it has lit on the keyboard. The 3D
//! museum lights the lamps of its models by it (docs/lab/HQ-LIVE-PARTS.md).
//!
//! The words are those of the models: `hd`, `cd`, `fd0`, `fd1`, `jaz`, `net`, `caps`, `num`, `scroll`.
//! One JSON object goes out at the start of a session and again on every change:
//!
//!   {"by":"qemu","has":["caps","cd","hd","net","num","scroll"],"on":["hd"],"open":[]}
//!
//! `has` is what this source can tell of at all; `by` is there because on some stations
//! QEMU runs a Linux that runs the machine's real emulator, and then these are the
//! drives of that Linux: the client drops them (spa museum/hall/live).
//! `net` is there when the guest is on a tap (`net_lamp.rs`).
//!
//! QEMU counts the operations of each drive, so a lamp is lit when a count has moved
//! since the last look. The counts come over a monitor of their own, `lamps.sock`
//! beside `qmp.sock` (kh-emu-run adds it): a monitor serves one client, and `qmp.sock`
//! is taken by whoever drives the station. Nothing is asked while nobody watches.
//!
//! An emulator with a control socket of ours says it itself instead, one line per
//! change: `EV LAMP fd0 1` (vicectl's `LAMPS` verb). Its input backend hands the lines
//! to `Told`. One whose machine shows registers in lamps writes them to a file
//! (`register_lamps.rs`).

use std::collections::{BTreeMap, BTreeSet};
use std::sync::{Mutex, OnceLock};
use std::time::Duration;

use serde_json::{json, Value};
use tokio::io::{AsyncBufReadExt, AsyncWriteExt, BufReader, Lines};
use tokio::net::unix::{OwnedReadHalf, OwnedWriteHalf};
use tokio::sync::{watch, Notify};

use crate::capture::{CONSOLE, I_KBD};
use crate::display_text::DisplayText;
use crate::load_lamps::{Load, Source};
use crate::net_lamp::Net;
use crate::register_lamps::Registers;
use crate::simh_panel::Panel;

/// As short as a lamp can flash and still be seen.
const LOOK: Duration = Duration::from_millis(100);
/// Trays move seldom, and asking after them costs more. In looks.
const TRAY_EVERY: u32 = 10;
/// How long to leave a monitor alone that is not there. In looks.
const RETRY_EVERY: u32 = 100;
const PATIENCE: Duration = Duration::from_secs(2);
const LOCKS: [(&str, u32); 3] = [("scroll", 1), ("num", 2), ("caps", 4)];

struct Shared {
    tx: watch::Sender<String>,
    asked: Notify,
}

impl Shared {
    async fn watched(&self) {
        while self.tx.receiver_count() == 0 {
            self.asked.notified().await;
        }
    }

    fn send(&self, words: String) {
        self.tx.send_if_modified(|last| {
            let new = *last != words;
            *last = words;
            new
        });
    }
}

static SHARED: OnceLock<Shared> = OnceLock::new();

fn shared() -> &'static Shared {
    SHARED.get_or_init(|| Shared {
        tx: watch::channel(String::new()).0,
        asked: Notify::new(),
    })
}

/// Start watching this station's QEMU. `conn` is its display connection.
pub fn install(qmp_sock: &str, conn: Option<zbus::Connection>) {
    let shared = shared();
    let sock = std::path::Path::new(qmp_sock).with_file_name("lamps.sock");
    tokio::spawn(async move {
        run(shared, &sock.to_string_lossy(), conn).await;
    });
}

/// Start watching the registers that the station's emulator writes to a file, if it does.
pub fn install_registers() {
    if let Some(registers) = Registers::from_env() {
        tokio::spawn(show_registers(shared(), registers));
    }
}

/// The words, from now until the receiver is dropped; `None` where nobody can tell.
pub fn subscribe() -> Option<watch::Receiver<String>> {
    let shared = SHARED.get()?;
    let mut rx = shared.tx.subscribe();
    rx.mark_changed();
    shared.asked.notify_one();
    Some(rx)
}

/// Returns when somebody watches the lamps.
pub async fn watched() {
    shared().watched().await;
}

pub fn is_watched() -> bool {
    shared().tx.receiver_count() > 0
}

/// The lamps of an emulator that tells of them itself.
pub struct Told {
    by: &'static str,
    lit: Mutex<BTreeMap<String, bool>>,
}

impl Told {
    pub fn new(by: &'static str) -> Self {
        shared();
        Self {
            by,
            lit: Mutex::default(),
        }
    }

    /// Takes in a line of the control socket; false when it is not about a lamp or a drive.
    pub fn hear(&self, line: &str) -> bool {
        if crate::drives::hear(line) {
            return true;
        }
        let Some((word, state)) = line
            .strip_prefix("EV LAMP ")
            .and_then(|rest| rest.split_once(' '))
        else {
            return false;
        };
        let mut lit = self.lit.lock().unwrap();
        lit.insert(word.to_string(), state == "1");
        shared().tx.send_replace(told(self.by, &lit));
        true
    }

    /// The emulator is gone, and with it what it said.
    pub fn forget(&self) {
        crate::drives::forget();
        let mut lit = self.lit.lock().unwrap();
        if !lit.is_empty() {
            lit.clear();
            shared().tx.send_replace(told(self.by, &lit));
        }
    }
}

fn told(by: &str, lit: &BTreeMap<String, bool>) -> String {
    let has: Vec<_> = lit.keys().collect();
    let on: Vec<_> = lit.iter().filter(|(_, on)| **on).map(|(w, _)| w).collect();
    json!({"by": by, "has": has, "on": on, "open": []}).to_string()
}

async fn run(shared: &Shared, sock: &str, conn: Option<zbus::Connection>) {
    if let Some(panel) = Panel::from_env() {
        return show_panel(shared, sock, &panel).await;
    }
    if let Some(display) = DisplayText::from_env() {
        return show_text(shared, sock, &display).await;
    }
    let load_from = Source::from_env();
    loop {
        shared.watched().await;
        let mut drives = Drives::default();
        let mut load = load_from.as_ref().map(Source::load).unwrap_or_default();
        let mut net = Net::default();
        let mut monitor = None;
        let mut look = 0u32;
        let mut last = std::time::Instant::now();
        while shared.tx.receiver_count() > 0 {
            if monitor.is_none() && look.is_multiple_of(RETRY_EVERY) {
                monitor = Monitor::open(sock).await.ok();
                net = Net::of(sock);
            }
            let question = load_from.as_ref().and_then(|source| source.question(&load));
            if let (Some(m), Some(question)) = (&mut monitor, question) {
                if let Ok(answer) = m.request(&question).await {
                    load.learn(&answer);
                }
            }
            load.look(last.elapsed().as_secs_f64());
            last = std::time::Instant::now();
            if let Some(m) = &mut monitor {
                if drives
                    .look(m, look.is_multiple_of(TRAY_EVERY))
                    .await
                    .is_err()
                {
                    monitor = None;
                    drives = Drives::default();
                    load = load_from.as_ref().map(Source::load).unwrap_or_default();
                }
            }
            let traffic = net.is_there().then(|| net.look());
            let words = words(&drives, &load, traffic, locks(conn.as_ref()).await);
            shared.send(words);
            look = look.wrapping_add(1);
            tokio::time::sleep(LOOK).await;
        }
        // The next visitor starts with nothing lit, not with what this one saw last.
        shared.tx.send_replace(String::new());
    }
}

/// For a station with a device of its own beside the machine, whose display is in a file.
async fn show_text(shared: &Shared, sock: &str, display: &DisplayText) {
    let dir = std::path::Path::new(sock).parent().unwrap_or("".as_ref());
    loop {
        shared.watched().await;
        while shared.tx.receiver_count() > 0 {
            // Without the file, as before the emulator has started, nothing is lit.
            shared.send(display.look(dir).unwrap_or_default());
            tokio::time::sleep(LOOK).await;
        }
        shared.tx.send_replace(String::new());
    }
}

async fn show_registers(shared: &Shared, registers: Registers) {
    loop {
        shared.watched().await;
        while shared.tx.receiver_count() > 0 {
            // Without the file, as while the emulator starts, nothing is lit.
            shared.send(registers.look().unwrap_or_default());
            tokio::time::sleep(LOOK).await;
        }
        shared.tx.send_replace(String::new());
    }
}

/// For a station whose QEMU runs a simulator, whose console the lamps are.
async fn show_panel(shared: &Shared, sock: &str, panel: &Panel) {
    loop {
        shared.watched().await;
        if let Err(error) = follow_panel(shared, sock, panel).await {
            eprintln!("[simh-panel] {error}");
            tokio::time::sleep(LOOK * RETRY_EVERY).await;
        }
        shared.tx.send_replace(String::new());
    }
}

async fn follow_panel(shared: &Shared, sock: &str, panel: &Panel) -> anyhow::Result<()> {
    let mut monitor = Monitor::open(sock).await?;
    let questions = panel.questions();
    while shared.tx.receiver_count() > 0 {
        let mut answers = Vec::new();
        for question in &questions {
            answers.push(monitor.request(question).await?);
        }
        shared.send(panel.words(&answers));
        tokio::time::sleep(LOOK).await;
    }
    Ok(())
}

fn words(drives: &Drives, load: &Load, traffic: Option<bool>, locks: Option<u32>) -> String {
    let mut has: BTreeSet<String> = drives
        .has
        .iter()
        .map(ToString::to_string)
        .chain(load.has())
        .collect();
    let mut on: BTreeSet<String> = drives
        .busy
        .iter()
        .map(ToString::to_string)
        .chain(load.on())
        .collect();
    if let Some(lit) = traffic {
        has.insert("net".to_string());
        if lit {
            on.insert("net".to_string());
        }
    }
    if let Some(bits) = locks {
        for (name, bit) in LOCKS {
            has.insert(name.to_string());
            if bits & bit != 0 {
                on.insert(name.to_string());
            }
        }
    }
    json!({"by": "qemu", "has": has, "on": on, "open": drives.open}).to_string()
}

/// The lock lamps as the guest set them last.
async fn locks(conn: Option<&zbus::Connection>) -> Option<u32> {
    let get = conn?.call_method(
        None::<&str>,
        CONSOLE,
        Some("org.freedesktop.DBus.Properties"),
        "Get",
        &(I_KBD, "Modifiers"),
    );
    let reply = tokio::time::timeout(PATIENCE, get).await.ok()?.ok()?;
    let value: zbus::zvariant::OwnedValue = reply.body().deserialize().ok()?;
    u32::try_from(value).ok()
}

/// The word for one of QEMU's drives; `None` for flash chips and memory cards.
fn word(name: &str, removable: bool) -> Option<&'static str> {
    let name = name.to_ascii_lowercase();
    if ["pflash", "mtd", "sd"]
        .iter()
        .any(|no| name.starts_with(no))
    {
        return None;
    }
    if !removable {
        return Some("hd");
    }
    if name.contains("jaz") {
        return Some("jaz");
    }
    if name.contains("floppy") || name.contains("fd") {
        return Some(if name.ends_with('1') { "fd1" } else { "fd0" });
    }
    Some("cd")
}

#[derive(Default)]
struct Drives {
    /// QEMU's name of each drive, and ours.
    known: BTreeMap<String, &'static str>,
    counts: BTreeMap<String, u64>,
    /// Drives whose tray counts as open only because there was no disc in them.
    empty: BTreeSet<String>,
    has: BTreeSet<&'static str>,
    busy: BTreeSet<&'static str>,
    open: BTreeSet<&'static str>,
}

fn name_of(entry: &Value) -> String {
    ["device", "qdev"]
        .iter()
        .filter_map(|key| entry[key].as_str())
        .find(|name| !name.is_empty())
        .unwrap_or_default()
        .to_string()
}

impl Drives {
    async fn look(&mut self, monitor: &mut Monitor, trays: bool) -> anyhow::Result<()> {
        if trays {
            self.trays(&monitor.ask("query-block").await?);
        }
        self.activity(&monitor.ask("query-blockstats").await?);
        Ok(())
    }

    fn trays(&mut self, answer: &Value) {
        let first = self.known.is_empty();
        self.open.clear();
        for drive in answer.as_array().into_iter().flatten() {
            let name = name_of(drive);
            let Some(word) = word(&name, drive["removable"] == true) else {
                continue;
            };
            self.has.insert(word);
            if word == "cd" {
                if drive["tray_open"] != true {
                    self.empty.remove(&name);
                } else if first && drive["inserted"].is_null() {
                    self.empty.insert(name.clone());
                } else if !self.empty.contains(&name) {
                    self.open.insert(word);
                }
            }
            self.known.insert(name, word);
        }
    }

    fn activity(&mut self, answer: &Value) {
        self.busy.clear();
        for drive in answer.as_array().into_iter().flatten() {
            let name = name_of(drive);
            let Some(word) = self.known.get(&name) else {
                continue;
            };
            let stats = &drive["stats"];
            let count = ["rd_operations", "wr_operations"]
                .iter()
                .filter_map(|key| stats[key].as_u64())
                .sum();
            if self
                .counts
                .insert(name, count)
                .is_some_and(|last| last != count)
            {
                self.busy.insert(word);
            }
        }
    }
}

struct Monitor {
    lines: Lines<BufReader<OwnedReadHalf>>,
    out: OwnedWriteHalf,
}

impl Monitor {
    async fn open(sock: &str) -> anyhow::Result<Self> {
        let (read, out) = crate::station_path::connect(sock).await?.into_split();
        let lines = BufReader::new(read).lines();
        let mut monitor = Self { lines, out };
        // The greeting is passed over like an event: it answers nothing.
        monitor.ask("qmp_capabilities").await?;
        Ok(monitor)
    }

    async fn ask(&mut self, command: &str) -> anyhow::Result<Value> {
        self.request(&json!({ "execute": command })).await
    }

    async fn request(&mut self, command: &Value) -> anyhow::Result<Value> {
        tokio::time::timeout(PATIENCE, async {
            let line = format!("{command}\n");
            self.out.write_all(line.as_bytes()).await?;
            while let Some(line) = self.lines.next_line().await? {
                let mut answer: Value = serde_json::from_str(&line)?;
                if answer.get("error").is_some() {
                    anyhow::bail!("{command}: {line}");
                }
                if let Some(value) = answer.get_mut("return") {
                    return Ok(value.take());
                }
            }
            anyhow::bail!("{command}: the monitor is gone")
        })
        .await?
    }
}

#[cfg(test)]
#[path = "lamps_tests.rs"]
mod tests;
