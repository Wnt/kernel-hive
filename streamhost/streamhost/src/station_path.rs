// Opening what a station's emulator publishes: its framebuffer file, its audio
// FIFO, its control socket, its X socket.
//
// An emulator that runs as its own user owns the directory it publishes from, so
// the names in there are its own to change, while this daemon opens them as root.
// These helpers make sure the daemon ends up at something that user made, in that
// place, or not at all:
//   * files and FIFOs are opened with O_NOFOLLOW;
//   * a connected socket must be the socket AT the path (not a link to another
//     one), and its listener must run as the user who owns that socket. Root's
//     own socket passes whoever listens: kh-emu-run makes it and hands it over.

use std::io::{Error, ErrorKind, Result};
use std::os::fd::{AsRawFd, BorrowedFd};
use std::os::unix::fs::{FileTypeExt, MetadataExt, OpenOptionsExt};
use std::path::{Path, PathBuf};

fn refused(path: &Path, why: &str) -> Error {
    Error::new(
        ErrorKind::PermissionDenied,
        format!("{}: {why}", path.display()),
    )
}

/// Open for reading; a symbolic link at `path` is an error. `flags` are extra
/// `open(2)` flags.
pub fn open_read(path: &str, flags: i32) -> Result<std::fs::File> {
    std::fs::OpenOptions::new()
        .read(true)
        .custom_flags(libc::O_NOFOLLOW | libc::O_CLOEXEC | flags)
        .open(path)
}

/// `getsockopt` for a fixed-size answer.
fn sockopt<T: Copy>(fd: BorrowedFd<'_>, opt: i32, init: T) -> Result<T> {
    let mut val = init;
    let mut len = std::mem::size_of::<T>() as libc::socklen_t;
    let rc = unsafe {
        libc::getsockopt(
            fd.as_raw_fd(),
            libc::SOL_SOCKET,
            opt,
            std::ptr::from_mut(&mut val).cast(),
            &raw mut len,
        )
    };
    if rc == 0 {
        Ok(val)
    } else {
        Err(Error::last_os_error())
    }
}

/// The uid that called `listen` on the other end of a connected unix socket.
fn listener_uid(fd: BorrowedFd<'_>) -> Result<u32> {
    let none = libc::ucred {
        pid: 0,
        uid: u32::MAX,
        gid: u32::MAX,
    };
    Ok(sockopt(fd, libc::SO_PEERCRED, none)?.uid)
}

fn owner_passes(owner: u32, listener: u32) -> bool {
    owner == listener || owner == 0
}

/// The socket at `path` itself must exist, be a socket and belong to `listener`,
/// or to root: no emulator can make one of those, nor link to one
/// (`fs.protected_hardlinks`).
fn check_owner(path: &Path, listener: u32) -> Result<()> {
    let meta = std::fs::symlink_metadata(path)?;
    if !meta.file_type().is_socket() {
        return Err(refused(path, "is not a socket"));
    }
    if !owner_passes(meta.uid(), listener) {
        return Err(refused(
            path,
            &format!("listener uid {listener}, socket owner {}", meta.uid()),
        ));
    }
    Ok(())
}

/// Check a connection made to `path`. A directory only root can write holds only
/// what root put there, whoever listens (a restored process's listener is root's
/// while the socket is the emulator's), so there the path is trusted as it is.
fn check_connected(path: &str, fd: BorrowedFd<'_>) -> Result<()> {
    let path = Path::new(path);
    let dir = path.parent().unwrap_or(Path::new("/"));
    let meta = std::fs::metadata(dir)?;
    if meta.uid() == 0 && meta.mode() & 0o022 == 0 {
        return Ok(());
    }
    check_owner(path, listener_uid(fd)?)
}

/// Connect to a station's control or QMP socket.
pub async fn connect(path: &str) -> Result<tokio::net::UnixStream> {
    use std::os::fd::AsFd as _;
    let stream = tokio::net::UnixStream::connect(path).await?;
    check_connected(path, stream.as_fd())?;
    Ok(stream)
}

/// [`connect`] for the blocking callers.
pub fn connect_blocking(path: &str) -> Result<std::os::unix::net::UnixStream> {
    use std::os::fd::AsFd as _;
    let stream = std::os::unix::net::UnixStream::connect(path)?;
    check_connected(path, stream.as_fd())?;
    Ok(stream)
}

/// The filesystem socket of a local display (`:91`, `:91.0`), else `None`.
fn x11_socket(display: &str) -> Option<PathBuf> {
    let number = display
        .strip_prefix("unix")
        .unwrap_or(display)
        .strip_prefix(':')?
        .split('.')
        .next()?;
    number.parse::<u32>().ok()?;
    Some(PathBuf::from(format!("/tmp/.X11-unix/X{number}")))
}

/// A sandboxed station's `/tmp/.X11-unix/X<n>` is a link root made to the socket
/// inside the container's own directory. That one hop is followed; any other link
/// is left in place for `check_owner` to refuse.
fn x11_real_socket(path: PathBuf) -> Result<PathBuf> {
    let meta = std::fs::symlink_metadata(&path)?;
    if meta.file_type().is_symlink() && meta.uid() == 0 {
        return std::fs::read_link(&path);
    }
    Ok(path)
}

/// How long one attempt to reach a guest over the network may take. A paused guest
/// answers nothing, and the kernel spaces its own retries up to a minute apart: with
/// no limit, a visitor who wakes the machine has a dead pointer until the next one.
pub const GUEST_CONNECT_LIMIT: std::time::Duration = std::time::Duration::from_secs(1);

/// The TCP address and screen of a display on another host (`10.0.0.5:0` is
/// port 6000, screen 0).
fn x11_remote(display: &str) -> Option<(&str, u16, usize)> {
    let (host, rest) = display.rsplit_once(':')?;
    if host.is_empty() || host.contains('/') || host == "unix" {
        return None;
    }
    let (number, screen) = rest.split_once('.').unwrap_or((rest, "0"));
    let port = 6000u16.checked_add(number.parse().ok()?)?;
    Some((host, port, screen.parse().ok()?))
}

/// Reach a guest's own X server within `GUEST_CONNECT_LIMIT`, or fail so that the
/// caller tries again. Returns the screen the display names, too.
pub fn connect_guest_display(display: &str) -> Result<(std::net::TcpStream, usize)> {
    use std::net::ToSocketAddrs as _;
    let (host, port, screen) = x11_remote(display).ok_or_else(|| {
        Error::new(
            ErrorKind::InvalidInput,
            format!("{display} is not a host:display"),
        )
    })?;
    let mut last = Error::new(ErrorKind::NotFound, "display host has no address");
    for addr in (host, port).to_socket_addrs()? {
        match std::net::TcpStream::connect_timeout(&addr, GUEST_CONNECT_LIMIT) {
            Ok(stream) => return Ok((stream, screen)),
            Err(e) => last = e,
        }
    }
    Err(last)
}

/// `x11rb::connect`, then the same check on the X server behind the display.
/// For displays of this host; a guest's own X server is `guest_x11::connect`'s.
pub fn connect_x11(
    display: &str,
) -> anyhow::Result<(x11rb::rust_connection::RustConnection, usize)> {
    use anyhow::Context as _;
    use std::os::fd::AsFd as _;
    let (conn, screen) = x11rb::connect(Some(display))?;
    let fd = conn.stream().as_fd();
    if sockopt(fd, libc::SO_DOMAIN, 0i32)? == libc::AF_UNIX {
        let path = x11_socket(display).context("local X display without a number")?;
        check_owner(&x11_real_socket(path)?, listener_uid(fd)?)?;
    }
    Ok((conn, screen))
}

#[cfg(test)]
#[path = "station_path_tests.rs"]
mod tests;
