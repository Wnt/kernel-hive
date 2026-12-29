// Guest-loss watch: when the station's emulator goes away, so do we.
//
// WHY. The capture, audio and dbus-input connections all belong to ONE QEMU
// process and cannot be re-attached from here. Until 2026-12-23 nothing noticed
// that process ending: the RSS guard returned, the input sink retried its socket
// for ever, and the daemon kept serving the last frame. systemd saw a healthy
// unit, so an emulator abort (macos753) or a guest that powered itself off left
// the station dead until somebody restarted it by hand.
//
// WHAT. We hold our end of the p2p socket whose other end lives in QEMU, so the
// kernel tells us the moment that process is gone, whatever ended it: no
// pidfile to go stale, no QMP connection to compete for. A paused guest or a busy
// monitor keeps the socket open and never looks like a loss. On a hang-up we
// exit EXIT_CODE; the unit's Restart=on-failure runs ensure-station-qemu.sh,
// which starts QEMU from its golden again.
//
// OTHER EMULATORS (`watch_process`). A station without QEMU gives us no socket to
// hold: its frames are a mapping that simply stops changing. There we look once a
// second at the process of SH_IDLE_PAUSE_PIDFILE, with the same cmdline check the
// idle pauser uses. A stopped (paused) process is alive. The pidfile is read again
// every time, so an emulator that is started again within the wait is followed.
// This watch is opt-in, by SH_GUEST_LOST_SECS in station.env: some launchers run
// their emulator in a loop and bring it back themselves. The SGI stations have it
// since 2026-12-29, when the Fuel's emulator ran out of memory and the station
// showed its last frame for half an hour.
//
// WHO ELSE STOPS QEMU. `systemctl stop` and `restart` end us with SIGTERM within
// the wait below, and systemd does not restart a unit it was asked to stop, even
// if we lose the race. Resets that restart the unit (`restart`, `relaunch`,
// `pve-rollback`) are the same case. `loadvm` keeps the process.
//
// CRASH LOOP. A guest that dies within SHORT_RUN of our start counts as one more
// failure in a row, and the wait before the exit doubles from the base up to
// MAX_WAIT. The count lives in /run because every failure is a new daemon.
// systemd's own RestartSteps= is no use here: its counter is never cleared by a
// good run, so a station that crashes once a week would end up at the maximum.
//
// Config: SH_GUEST_LOST_SECS (base wait, default 5; 0 = never exit; no default
// without QEMU, see above);
// PVE stations default to 60, because `qm rollback` replaces the QEMU process
// before reset-tile.sh restarts the unit.

use std::os::fd::{AsRawFd, OwnedFd};
use std::path::Path;
use std::time::{Duration, Instant};

pub(super) const EXIT_CODE: i32 = 87;
const POLL: Duration = Duration::from_secs(1);
const SHORT_RUN: Duration = Duration::from_secs(300);
const MAX_WAIT: Duration = Duration::from_secs(300);
const LEDGER_DIR: &str = "/run/streamhost/guest-lost";

/// Has the process at the other end of this stream socket closed it?
fn peer_gone(fd: &OwnedFd) -> bool {
    let mut p = libc::pollfd {
        fd: fd.as_raw_fd(),
        events: 0, // POLLHUP and POLLERR are always reported
        revents: 0,
    };
    // SAFETY: one valid pollfd for an fd we own, zero timeout.
    let n = unsafe { libc::poll(&mut p, 1, 0) };
    n > 0 && p.revents & (libc::POLLHUP | libc::POLLERR) != 0
}

/// Failures in a row, this one included.
fn next_count(previous: u32, ran: Duration) -> u32 {
    if ran < SHORT_RUN {
        previous.saturating_add(1)
    } else {
        1
    }
}

/// base, 2*base, 4*base ... never above MAX_WAIT (or the base, if that is longer).
fn wait_before_exit(count: u32, base: Duration) -> Duration {
    let factor = 1u32 << count.saturating_sub(1).min(16);
    base.saturating_mul(factor).min(MAX_WAIT.max(base))
}

fn base_wait(configured: Option<&str>, pve: bool) -> Duration {
    let default = if pve { 60 } else { 5 };
    Duration::from_secs(configured.and_then(|v| v.parse().ok()).unwrap_or(default))
}

fn read_count(ledger: &Path) -> u32 {
    std::fs::read_to_string(ledger)
        .ok()
        .and_then(|s| s.trim().parse().ok())
        .unwrap_or(0)
}

fn write_count(ledger: &Path, count: u32) {
    let r = std::fs::create_dir_all(LEDGER_DIR)
        .and_then(|()| std::fs::write(ledger, format!("{count}\n")));
    if let Err(e) = r {
        eprintln!(
            "[guest] cannot record the failure count in {}: {e}",
            ledger.display()
        );
    }
}

/// The station directory's name: unique per station, and per rig.
fn station_dir_name(qmp_path: &str) -> String {
    Path::new(qmp_path)
        .parent()
        .and_then(Path::file_name)
        .map_or_else(|| "unknown".into(), |n| n.to_string_lossy().into_owned())
}

/// Resolves when the peer of `fd` is gone.
async fn wait_for_loss(fd: &OwnedFd) {
    while !peer_gone(fd) {
        tokio::time::sleep(POLL).await;
    }
}

/// Watch `fd` (a dup of our end of QEMU's dbus-display socket) for the life of
/// the daemon, and end the daemon when QEMU has gone.
pub(super) async fn watch(fd: OwnedFd, qmp_path: String) {
    let base = base_wait(
        std::env::var("SH_GUEST_LOST_SECS").ok().as_deref(),
        std::env::var("SH_QEMU_MODE").as_deref() == Ok("pve"),
    );
    if base.is_zero() {
        eprintln!("[guest] loss watch OFF (SH_GUEST_LOST_SECS=0)");
        return;
    }
    let started = Instant::now();
    wait_for_loss(&fd).await;
    let name = station_dir_name(&qmp_path);
    let what = format!("QEMU is GONE (its log: qemu.log beside {qmp_path})");
    end_daemon(
        &what,
        &Path::new(LEDGER_DIR).join(name),
        started.elapsed(),
        base,
    )
    .await;
}

/// Count the failure, wait, and exit so that systemd starts the station again.
async fn end_daemon(what: &str, ledger: &Path, ran: Duration, base: Duration) {
    let count = next_count(read_count(ledger), ran);
    let wait = wait_before_exit(count, base);
    eprintln!(
        "[guest] {what} after {}s; failure {count} in a row, exiting {EXIT_CODE} in {}s so that systemd starts the station again",
        ran.as_secs(),
        wait.as_secs()
    );
    tokio::time::sleep(wait).await;
    // Only now: a unit being stopped has ended us by here, and that is no failure.
    write_count(ledger, count);
    std::process::exit(EXIT_CODE);
}

/// Is the process of `pidfile` there, and still the one we mean? A zombie has an
/// empty cmdline and is not.
fn process_alive(pidfile: &str, proc_match: Option<&str>) -> bool {
    let Some(pid) = std::fs::read_to_string(pidfile)
        .ok()
        .and_then(|s| s.trim().parse::<u32>().ok())
    else {
        return false;
    };
    std::fs::read(format!("/proc/{pid}/cmdline")).is_ok_and(|c| {
        !c.is_empty()
            && proc_match.is_none_or(|want| {
                String::from_utf8_lossy(&c)
                    .replace('\0', " ")
                    .contains(want)
            })
    })
}

/// Resolves when the process has been seen, and has then been away for `grace`.
async fn wait_for_process_loss(
    pidfile: &str,
    proc_match: Option<&str>,
    poll: Duration,
    grace: Duration,
) {
    let mut last_seen = None;
    loop {
        if process_alive(pidfile, proc_match) {
            last_seen = Some(Instant::now());
        } else if last_seen.is_some_and(|t| t.elapsed() >= grace) {
            return;
        }
        tokio::time::sleep(poll).await;
    }
}

/// The same watch for a station without QEMU; returns at once unless
/// SH_GUEST_LOST_SECS asks for it.
pub async fn watch_process(station: String, pidfile: String, proc_match: Option<String>) {
    let base = std::env::var("SH_GUEST_LOST_SECS")
        .ok()
        .and_then(|v| v.parse().ok())
        .map_or(Duration::ZERO, Duration::from_secs);
    if base.is_zero() {
        return;
    }
    eprintln!("[guest] loss watch ON: the process of {pidfile}");
    let started = Instant::now();
    wait_for_process_loss(&pidfile, proc_match.as_deref(), POLL, base).await;
    let what = format!("the emulator of {pidfile} is GONE");
    end_daemon(
        &what,
        &Path::new(LEDGER_DIR).join(station),
        started.elapsed(),
        base,
    )
    .await;
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::os::unix::net::UnixStream;

    const BASE: Duration = Duration::from_secs(5);

    #[tokio::test]
    async fn loss_is_the_peer_closing_and_nothing_less() {
        use std::io::Write;
        let (ours, mut qemu) = UnixStream::pair().unwrap();
        let ours: OwnedFd = ours.into();
        assert!(!peer_gone(&ours));
        // A silent (paused) or a talking guest is not a lost one.
        qemu.write_all(b"unread frame").unwrap();
        assert!(!peer_gone(&ours));
        drop(qemu);
        // Not at once: a child that another test is just forking may hold a copy.
        tokio::time::timeout(Duration::from_secs(2), wait_for_loss(&ours))
            .await
            .expect("the watch resolves once the peer is gone");
    }

    #[test]
    fn a_killed_process_counts_as_gone() {
        let (ours, theirs) = UnixStream::pair().unwrap();
        let mut child = std::process::Command::new("sleep")
            .arg("60")
            .stdin(OwnedFd::from(theirs))
            .spawn()
            .unwrap();
        let ours: OwnedFd = ours.into();
        assert!(!peer_gone(&ours));
        child.kill().unwrap();
        child.wait().unwrap();
        let deadline = Instant::now() + Duration::from_secs(2);
        while !peer_gone(&ours) {
            assert!(Instant::now() < deadline);
            std::thread::sleep(Duration::from_millis(10));
        }
    }

    #[test]
    fn a_crash_loop_backs_off_and_a_good_run_clears_it() {
        let short = Duration::from_secs(10);
        let mut count = 0;
        let mut waits = Vec::new();
        for _ in 0..9 {
            count = next_count(count, short);
            waits.push(wait_before_exit(count, BASE).as_secs());
        }
        assert_eq!(waits, [5, 10, 20, 40, 80, 160, 300, 300, 300]);
        assert_eq!(next_count(count, SHORT_RUN), 1);
        assert_eq!(wait_before_exit(u32::MAX, BASE), MAX_WAIT);
    }

    #[test]
    fn the_base_wait_is_configurable_and_longer_for_pve() {
        assert_eq!(base_wait(None, false), BASE);
        assert_eq!(base_wait(None, true).as_secs(), 60);
        assert_eq!(base_wait(Some("0"), true), Duration::ZERO);
        assert_eq!(base_wait(Some("nonsense"), false), BASE);
    }

    #[test]
    fn the_ledger_is_named_after_the_station_directory() {
        assert_eq!(
            station_dir_name("/data/vms/streamhost/stations/macos753/qmp.sock"),
            "macos753"
        );
    }

    #[tokio::test]
    async fn a_dead_emulator_is_lost_and_a_paused_or_restarted_one_is_not() {
        let sleeper = || {
            std::process::Command::new("sleep")
                .arg("61.5")
                .spawn()
                .unwrap()
        };
        let pidfile = std::env::temp_dir().join(format!("guest-lost-{}", std::process::id()));
        let path = pidfile.to_str().unwrap();
        let (tick, grace) = (Duration::from_millis(20), Duration::from_millis(400));
        let lost = |m| wait_for_process_loss(path, m, tick, grace);
        let within = |ms| Duration::from_millis(ms);

        let mut first = sleeper();
        std::fs::write(&pidfile, format!("{}\n", first.id())).unwrap();
        // The exec of the child may come a moment after spawn returns.
        tokio::time::sleep(within(100)).await;
        assert!(process_alive(path, Some("sleep 61.5")));
        assert!(!process_alive(path, Some("assets/fuel/iris")));
        // SAFETY: signalling our own child.
        unsafe { libc::kill(first.id() as i32, libc::SIGSTOP) };
        assert!(process_alive(path, Some("sleep 61.5")));

        let watch = lost(Some("sleep 61.5"));
        tokio::pin!(watch);
        assert!(tokio::time::timeout(within(600), &mut watch).await.is_err());
        // Killed but not reaped (a zombie), and started again within the grace.
        first.kill().unwrap();
        assert!(tokio::time::timeout(within(100), &mut watch).await.is_err());
        let mut second = sleeper();
        std::fs::write(&pidfile, format!("{}\n", second.id())).unwrap();
        assert!(tokio::time::timeout(within(700), &mut watch).await.is_err());
        second.kill().unwrap();
        second.wait().unwrap();
        tokio::time::timeout(within(3000), &mut watch)
            .await
            .expect("the watch resolves once the emulator stays away");
        first.wait().unwrap();
        // An emulator that never came is the launcher's business, not a loss.
        assert!(tokio::time::timeout(within(700), lost(None)).await.is_err());
        std::fs::remove_file(&pidfile).unwrap();
    }
}
