//! A connection to a guest's own X server that never waits forever.
//!
//! x11rb waits for a reply without a limit, and a restored guest does not know
//! the connection the daemon opened before the restore. When nothing tells the
//! daemon so (the guest's network drops the packets instead of refusing them),
//! the thread that asked waits until the kernel gives up, or for good, and with
//! it the pointer, its statistics and its reconnect. Here the wait has a limit.
//!
//! The limit counts only the time the guest RUNS: a paused guest answers
//! nothing, and its connection is still good when it goes on.

use std::io::{Error, ErrorKind, IoSlice, Result};
use std::os::fd::AsRawFd as _;
use std::sync::atomic::{AtomicBool, Ordering};
use std::time::{Duration, Instant};

use x11rb::rust_connection::{DefaultStream, PollMode, RustConnection, Stream};
use x11rb::utils::RawFdContainer;

/// How long a running guest may leave a request unanswered. A window manager
/// that grabs the server is silent too, but only until the button edge that
/// ends its grab, and the edge hold lets that one through after 600 ms.
pub const REPLY_LIMIT: Duration = Duration::from_secs(3);

/// The wait looks this often at whether the guest runs.
const SLICE: Duration = Duration::from_millis(100);

pub type GuestX11 = RustConnection<GuestStream>;

pub struct GuestStream {
    inner: DefaultStream,
    limit: Duration,
    /// Off for a connection whose owner bounds its waits itself.
    limited: AtomicBool,
    paused: fn() -> bool,
}

impl GuestStream {
    /// Let replies take their time: the caller watches the clock (`x11_grab`).
    pub fn unlimited(&self) {
        self.limited.store(false, Ordering::Relaxed);
    }

    /// Close the connection under a thread that still waits on it.
    pub fn close(&self) {
        // SAFETY: shutdown(2) on a descriptor this object owns.
        unsafe { libc::shutdown(self.inner.as_raw_fd(), libc::SHUT_RDWR) };
    }
}

impl Stream for GuestStream {
    fn poll(&self, mode: PollMode) -> Result<()> {
        let mut events = 0;
        if mode.readable() {
            events |= libc::POLLIN;
        }
        if mode.writable() {
            events |= libc::POLLOUT;
        }
        let mut silent = Duration::ZERO;
        loop {
            let mut fd = libc::pollfd {
                fd: self.inner.as_raw_fd(),
                events,
                revents: 0,
            };
            let asked = Instant::now();
            // SAFETY: one valid pollfd, and its count.
            match unsafe { libc::poll(&mut fd, 1, SLICE.as_millis() as libc::c_int) } {
                0 => {}
                n if n > 0 => return Ok(()),
                _ => {
                    let e = Error::last_os_error();
                    if e.kind() != ErrorKind::Interrupted {
                        return Err(e);
                    }
                }
            }
            if (self.paused)() {
                silent = Duration::ZERO;
                continue;
            }
            silent += asked.elapsed();
            if silent >= self.limit && self.limited.load(Ordering::Relaxed) {
                return Err(Error::new(
                    ErrorKind::TimedOut,
                    format!("the guest's X server did not answer in {:?}", self.limit),
                ));
            }
        }
    }

    fn read(&self, buf: &mut [u8], fds: &mut Vec<RawFdContainer>) -> Result<usize> {
        self.inner.read(buf, fds)
    }

    fn write(&self, buf: &[u8], fds: &mut Vec<RawFdContainer>) -> Result<usize> {
        self.inner.write(buf, fds)
    }

    fn write_vectored(&self, bufs: &[IoSlice<'_>], fds: &mut Vec<RawFdContainer>) -> Result<usize> {
        self.inner.write_vectored(bufs, fds)
    }
}

/// Connect to `display` (`host:n`) and PROVE the round trip (one QueryPointer)
/// before anything is allowed to believe in this server. Returns its root.
pub fn connect(
    display: &str,
    limit: Duration,
    paused: fn() -> bool,
) -> anyhow::Result<(GuestX11, u32)> {
    use anyhow::Context as _;
    use x11rb::connection::Connection as _;
    let (tcp, screen) = crate::station_path::connect_guest_display(display).context("connect")?;
    let _ = tcp.set_nodelay(true);
    let stream = GuestStream {
        inner: DefaultStream::from_tcp_stream(tcp)?.0,
        limit,
        limited: AtomicBool::new(true),
        paused,
    };
    let conn = GuestX11::connect_to_stream(stream, screen).context("X11 setup")?;
    let root = conn.setup().roots[screen].root;
    round_trip(&conn, root)?;
    Ok((conn, root))
}

pub fn round_trip(conn: &GuestX11, root: u32) -> anyhow::Result<()> {
    use anyhow::Context as _;
    use x11rb::protocol::xproto::ConnectionExt as _;
    conn.query_pointer(root)
        .context("QueryPointer probe")?
        .reply()
        .context("QueryPointer probe reply")?;
    Ok(())
}

pub fn warp_to(conn: &GuestX11, root: u32, x: u32, y: u32) -> anyhow::Result<()> {
    use anyhow::Context as _;
    use x11rb::connection::Connection as _;
    use x11rb::protocol::xproto::ConnectionExt as _;
    conn.warp_pointer(x11rb::NONE, root, 0, 0, 0, 0, x as i16, y as i16)
        .context("WarpPointer")?;
    conn.flush().context("flush")?;
    Ok(())
}
