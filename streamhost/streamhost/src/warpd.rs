// warpd client — drives the in-guest X pointer agent (warpd.py) over TCP.
//
// Some guests cap the QEMU absolute tablet below the screen size (Solaris 10: the
// usbms/VUID kernel path maps the tablet's full 0..0x7FFF range onto a fixed
// 1024x768 box, so the cursor can't reach a 1920x1200 desktop; relative motion is
// ignored too). For those guests we DON'T use the QEMU tablet at all — a tiny
// Python+ctypes agent inside the guest (warpd.py) positions the X pointer directly
// via XTEST/XWarpPointer, which is true full-screen absolute. The daemon reaches it
// through a QEMU hostfwd (host 127.0.0.1:<port> -> guest :7777) and streams
// newline-delimited commands: "M x y" move, "P n x y"/"R n x y" button press/release,
// "B n x y" wheel click. Video/audio/keyboard still go over dbus as usual.
//
// PROTOCOL FREEZE: M/P/R/B are the shared core, and the existing live per-agent
// verbs (for example Solaris exec and bake/diagnostic verbs) remain supported as
// historical contracts. Add no new per-agent verbs and do not expand this
// protocol; new Solaris/QNX device work belongs behind RealtimeInputSink. The
// guest-agents/solaris-galleryhid/warpd-to-ghid-bridge.py shim is transitional
// debt and should disappear once gallery-hid subsumes the stations that still need
// it. That migration is intentionally not imminent for the six baked agents.
//
// A background task owns the connection and reconnects on failure; callers just
// fire commands into an unbounded channel (never blocks the input path). A TCP
// agent is dialled when there is something to say to it, never before: a frozen
// guest answers nothing, its network card keeps every call that was made meanwhile,
// and on waking the guest refused the pointer for 20 s while it worked through two
// hours of them (win95, 2026-12-28). A restored guest does not know the connection
// either; it says so only when it is written to, so what it lost is sent again.

use std::sync::Arc;
use tokio::io::{AsyncReadExt, AsyncWriteExt};
use tokio::net::TcpStream;
use tokio::sync::mpsc;

trait AgentStream: tokio::io::AsyncRead + tokio::io::AsyncWrite + Unpin + Send {}
impl<T: tokio::io::AsyncRead + tokio::io::AsyncWrite + Unpin + Send> AgentStream for T {}

type Command = (String, Option<std::time::Instant>);

/// How long after a write a reset connection still means the guest never read it.
const LOST_WRITE: std::time::Duration = std::time::Duration::from_secs(2);

fn is_unix(addr: &str) -> bool {
    addr.starts_with('/') || addr.starts_with("unix:")
}

/// Connect to the in-guest agent. Two transports, chosen by the address shape:
///   - a filesystem path or "unix:<path>"  -> a UNIX socket that backs a QEMU
///     serial chardev (`-chardev socket,path=…,server=on -device isa-serial`).
///     Preferred for legacy guests (Win9x/OS2/DOS/Win3.x): no TCP stack needed,
///     the agent just reads COM1. QEMU owns the socket (server=on), the daemon
///     connects as client and writes M/P/R/B bytes straight to the guest UART.
///   - otherwise "host:port" -> a TCP socket via a QEMU hostfwd (Solaris/9front,
///     which have a real TCP stack).
///
/// Both yield a stream the same drain-coalesce loop writes to unchanged.
async fn connect_agent(addr: &str) -> std::io::Result<Box<dyn AgentStream>> {
    if is_unix(addr) {
        let path = addr.strip_prefix("unix:").unwrap_or(addr);
        let s = crate::station_path::connect(path).await?;
        Ok(Box::new(s))
    } else {
        // A paused guest answers nothing: see GUEST_CONNECT_LIMIT.
        let limit = crate::station_path::GUEST_CONNECT_LIMIT;
        let s = tokio::time::timeout(limit, TcpStream::connect(addr)).await??;
        let _ = s.set_nodelay(true);
        Ok(Box::new(s))
    }
}

/// Collapse runs of consecutive moves to the last one: under a burst only the final
/// position matters. Buttons and the wheel carry their own x,y, so their order
/// against the moves is kept.
fn coalesce(batch: &[Command]) -> String {
    let mut out = String::new();
    for (i, (line, _)) in batch.iter().enumerate() {
        let superseded = line.starts_with("M ")
            && batch
                .get(i + 1)
                .is_some_and(|(next, _)| next.starts_with("M "));
        if !superseded {
            out.push_str(line);
        }
    }
    out
}

async fn run(addr: String, pace_ms: u64, mut rx: mpsc::UnboundedReceiver<Command>) {
    // Commands taken from the channel that no agent has read yet.
    let mut held: Vec<Command> = Vec::new();
    loop {
        if held.is_empty() && !is_unix(&addr) {
            match rx.recv().await {
                Some(first) => held.push(first),
                None => return, // station shutting down
            }
        }
        match connect_agent(&addr).await {
            Ok(stream) => {
                eprintln!("[warpd] connected {addr}");
                if !serve(stream, &addr, pace_ms, &mut rx, &mut held).await {
                    return;
                }
            }
            Err(e) => {
                if rx.is_closed() {
                    return;
                }
                eprintln!("[warpd] connect {addr} failed: {e} (retry 1s)");
                tokio::time::sleep(std::time::Duration::from_secs(1)).await;
            }
        }
    }
}

/// Feed one connection until it ends. False when the station is shutting down;
/// otherwise `held` has what the next connection must be given first.
async fn serve(
    mut stream: Box<dyn AgentStream>,
    addr: &str,
    pace_ms: u64,
    rx: &mut mpsc::UnboundedReceiver<Command>,
    held: &mut Vec<Command>,
) -> bool {
    let mut last: Option<(String, std::time::Instant)> = None;
    let mut answer = [0u8; 256];
    loop {
        if held.is_empty() {
            tokio::select! {
                biased;
                r = stream.read(&mut answer) => match r {
                    Ok(0) => {
                        eprintln!("[warpd] {addr} closed by the guest");
                        return true;
                    }
                    Ok(_) => continue, // agents have nothing to say that matters here
                    Err(e) => {
                        eprintln!("[warpd] {addr} lost: {e} -> reconnect");
                        if let Some((out, _)) = last.filter(|(_, at)| at.elapsed() < LOST_WRITE) {
                            held.push((out, None));
                        }
                        return true;
                    }
                },
                c = rx.recv() => match c {
                    Some(first) => held.push(first),
                    None => return false,
                },
            }
        }
        // Everything pending goes out in a single write: fewest syscalls, no backlog.
        while let Ok(m) = rx.try_recv() {
            held.push(m);
        }
        let (batch_len, oldest) = (held.len() as u64, held[0].1);
        let out = coalesce(held);
        let t0 = crate::input_telemetry::enabled().then(std::time::Instant::now);
        let write_res = stream.write_all(out.as_bytes()).await;
        if let Some(t0) = t0 {
            let age = oldest.map(|o| t0.saturating_duration_since(o).as_micros() as u64);
            let rtt = t0.elapsed().as_micros() as u64;
            crate::input_telemetry::record_inject("warpd", batch_len, rtt, age);
        }
        if write_res.is_err() {
            eprintln!("[warpd] {addr} write failed -> reconnect");
            return true; // `held` goes to the next connection
        }
        crate::warpd_nudge::note_sent(&out);
        held.clear();
        last = Some((out, std::time::Instant::now()));
        if pace_ms > 0 {
            tokio::time::sleep(std::time::Duration::from_millis(pace_ms)).await;
        }
    }
}

pub struct WarpdClient {
    // (command line, recv Instant). The Instant threads oldest-sample age into
    // input telemetry and is None (no syscall) whenever telemetry is off.
    tx: mpsc::UnboundedSender<Command>,
}

impl WarpdClient {
    /// `pace_ms` (SH_WARPD_PACE_MS, default 8): minimum interval between writes
    /// to the agent. Slow guest network stacks (Win95's Winsock-1.1 TCP over an
    /// emulated PCnet) can only absorb a limited segment rate; writing every
    /// browser pointer sample (60-250 Hz) builds an unbounded in-flight queue
    /// that the in-guest agent then replays position-by-position => seconds of
    /// rubber-band cursor lag that grows while the user moves. Pacing bounds the
    /// segment rate (~125/s at 8 ms) while the drain-coalesce below collapses
    /// everything that accumulated during the pause into ONE final position, so
    /// worst-case added latency is pace_ms but backlog becomes impossible.
    pub fn new_paced(addr: String, pace_ms: u64) -> Arc<Self> {
        let (tx, rx) = mpsc::unbounded_channel::<Command>();
        tokio::spawn(run(addr, pace_ms, rx));
        Arc::new(WarpdClient { tx })
    }

    /// Fire one command line (already newline-terminated). Never blocks; drops
    /// silently if the writer task is gone.
    pub fn send(&self, cmd: String) {
        let _ = self.tx.send((
            cmd,
            crate::input_telemetry::enabled().then(std::time::Instant::now),
        ));
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::time::Duration;
    use tokio::net::TcpListener;

    async fn line(s: &mut TcpStream) -> String {
        let mut buf = [0u8; 64];
        let n = tokio::time::timeout(Duration::from_secs(5), s.read(&mut buf))
            .await
            .expect("nothing came")
            .unwrap();
        String::from_utf8_lossy(&buf[..n]).into_owned()
    }

    #[test]
    fn a_burst_of_moves_becomes_the_last_one_and_buttons_keep_their_place() {
        let batch: Vec<Command> = ["M 1 1\n", "M 2 2\n", "P 1 2 2\n", "M 3 3\n", "M 4 4\n"]
            .map(|l| (l.to_string(), None))
            .into();
        assert_eq!(coalesce(&batch), "M 2 2\nP 1 2 2\nM 4 4\n");
    }

    #[tokio::test]
    async fn an_agent_is_not_called_before_there_is_something_to_say() {
        let l = TcpListener::bind("127.0.0.1:0").await.unwrap();
        let c = WarpdClient::new_paced(l.local_addr().unwrap().to_string(), 0);
        let early = tokio::time::timeout(Duration::from_millis(200), l.accept()).await;
        assert!(early.is_err());
        c.send("M 5 6\n".into());
        let (mut s, _) = l.accept().await.unwrap();
        assert_eq!(line(&mut s).await, "M 5 6\n");
    }

    #[tokio::test]
    async fn what_a_restored_guest_refused_is_sent_again_first() {
        let l = TcpListener::bind("127.0.0.1:0").await.unwrap();
        let c = WarpdClient::new_paced(l.local_addr().unwrap().to_string(), 0);
        c.send("M 1 1\n".into());
        let (s, _) = l.accept().await.unwrap();
        s.readable().await.unwrap();
        // Unread bytes at close make the kernel answer with a reset, as a guest does
        // that has never heard of the connection.
        drop(s);
        let (mut s, _) = l.accept().await.unwrap();
        assert_eq!(line(&mut s).await, "M 1 1\n");
        c.send("P 1 1 1\n".into());
        assert_eq!(line(&mut s).await, "P 1 1 1\n");
    }
}
