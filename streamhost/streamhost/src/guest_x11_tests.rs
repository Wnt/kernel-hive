use super::*;
use std::net::{SocketAddr, TcpListener, TcpStream};
use std::sync::atomic::AtomicBool;

const LIMIT: Duration = Duration::from_millis(300);

/// A guest that stands still: its queue is full, so the kernel drops requests.
fn silent_guest() -> (TcpListener, SocketAddr, Vec<TcpStream>) {
    let l = TcpListener::bind("127.0.0.1:0").unwrap();
    // SAFETY: listen(2) again on a listening socket only changes its queue.
    assert_eq!(unsafe { libc::listen(l.as_raw_fd(), 0) }, 0);
    let addr = l.local_addr().unwrap();
    let mut queued = Vec::new();
    while let Ok(s) = TcpStream::connect_timeout(&addr, Duration::from_millis(200)) {
        queued.push(s);
        assert!(queued.len() < 16, "the queue never fills");
    }
    (l, addr, queued)
}

#[test]
fn a_port_nobody_listens_on_fails_at_once() {
    let addr = TcpListener::bind("127.0.0.1:0")
        .unwrap()
        .local_addr()
        .unwrap();
    let t0 = Instant::now();
    let e = connect_tcp(addr, CONNECT_LIMIT, || false).unwrap_err();
    assert_eq!(e.kind(), ErrorKind::ConnectionRefused);
    assert!(t0.elapsed() < Duration::from_secs(1));
}

#[test]
fn a_running_guest_that_never_answers_is_given_up() {
    let (_l, addr, _queued) = silent_guest();
    let e = connect_tcp(addr, LIMIT, || false).unwrap_err();
    assert_eq!(e.kind(), ErrorKind::TimedOut);
}

/// The station `drsnx`, 2026-12-30: an attempt given up while the machine stood
/// still left its X server deaf to everybody.
#[test]
fn a_paused_guest_is_not_given_up() {
    static PAUSED: AtomicBool = AtomicBool::new(true);
    let (l, addr, _queued) = silent_guest();
    let t = std::thread::spawn(move || {
        connect_tcp(addr, CONNECT_LIMIT, || PAUSED.load(Ordering::Acquire)).map(|_| ())
    });
    std::thread::sleep(LIMIT * 2);
    assert!(!t.is_finished());
    l.set_nonblocking(true).unwrap();
    let t0 = Instant::now();
    while !t.is_finished() {
        let _ = l.accept();
        assert!(t0.elapsed() < Duration::from_secs(9), "never connected");
        std::thread::sleep(Duration::from_millis(5));
    }
    t.join().unwrap().unwrap();
}
