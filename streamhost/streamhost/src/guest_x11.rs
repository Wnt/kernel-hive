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
//!
//! Connecting is the same. The guest's network card keeps a request that arrives
//! while the guest stands still, and the guest answers it as soon as it goes on.
//! If the daemon has given up by then, the X server of DRS/NX (`drsnx`) never
//! accepts anybody again and runs in a circle: a restore takes longer than a
//! second, and one attempt that had given up during it froze the station.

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

/// How long a running guest may take to accept a connection. It has to be longer
/// than a restore, which the daemon does not see as a pause. The kernel repeats
/// the request after 1, 3 and 7 s, so a lost one does not use this up.
pub const CONNECT_LIMIT: Duration = Duration::from_secs(10);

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
        wait_ready(self.inner.as_raw_fd(), events, self.paused, || {
            self.limited.load(Ordering::Relaxed).then_some(self.limit)
        })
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

/// Wait until `fd` is ready, for at most `limit` of the time the guest runs.
fn wait_ready(
    fd: std::os::fd::RawFd,
    events: libc::c_short,
    paused: fn() -> bool,
    limit: impl Fn() -> Option<Duration>,
) -> Result<()> {
    let mut silent = Duration::ZERO;
    loop {
        let mut fd = libc::pollfd {
            fd,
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
        if paused() {
            silent = Duration::ZERO;
            continue;
        }
        silent += asked.elapsed();
        if let Some(limit) = limit().filter(|l| silent >= *l) {
            return Err(Error::new(
                ErrorKind::TimedOut,
                format!("the guest's X server did not answer in {limit:?}"),
            ));
        }
    }
}

/// `TcpStream::connect` that gives up only on a guest that runs.
fn connect_tcp(
    addr: std::net::SocketAddr,
    limit: Duration,
    paused: fn() -> bool,
) -> Result<std::net::TcpStream> {
    use nix::sys::socket::{connect, socket, AddressFamily, SockFlag, SockType, SockaddrStorage};
    let family = if addr.is_ipv4() {
        AddressFamily::Inet
    } else {
        AddressFamily::Inet6
    };
    let flags = SockFlag::SOCK_CLOEXEC | SockFlag::SOCK_NONBLOCK;
    let fd = socket(family, SockType::Stream, flags, None)?;
    // The kernel must not give up on a paused guest either; by itself it does
    // after two minutes.
    let tries: libc::c_int = 127;
    // SAFETY: an int option on a socket this function owns, and its size.
    let set = unsafe {
        libc::setsockopt(
            fd.as_raw_fd(),
            libc::IPPROTO_TCP,
            libc::TCP_SYNCNT,
            std::ptr::from_ref(&tries).cast(),
            std::mem::size_of_val(&tries) as libc::socklen_t,
        )
    };
    if set != 0 {
        return Err(Error::last_os_error());
    }
    match connect(fd.as_raw_fd(), &SockaddrStorage::from(addr)) {
        Ok(()) => {}
        Err(nix::errno::Errno::EINPROGRESS) => {
            wait_ready(fd.as_raw_fd(), libc::POLLOUT, paused, || Some(limit))?;
        }
        Err(e) => return Err(e.into()),
    }
    let stream = std::net::TcpStream::from(fd);
    match stream.take_error()? {
        Some(e) => Err(e),
        None => Ok(stream),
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
    let (addr, screen) = crate::station_path::guest_display_addr(display).context("connect")?;
    let tcp = connect_tcp(addr, CONNECT_LIMIT, paused).context("connect")?;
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

#[cfg(test)]
#[path = "guest_x11_tests.rs"]
mod tests;
