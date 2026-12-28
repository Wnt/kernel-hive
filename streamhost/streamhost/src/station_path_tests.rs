use super::*;
use std::os::unix::fs::symlink;
use std::os::unix::net::UnixListener;

struct Dir(PathBuf);

impl Dir {
    fn new(name: &str) -> Self {
        let p = std::env::temp_dir().join(format!("kh-station-path-{name}-{}", std::process::id()));
        let _ = std::fs::remove_dir_all(&p);
        std::fs::create_dir(&p).unwrap();
        // Writable by others: the directory itself vouches for nothing.
        std::fs::set_permissions(&p, std::os::unix::fs::PermissionsExt::from_mode(0o777)).unwrap();
        Self(p)
    }
    fn join(&self, name: &str) -> String {
        self.0.join(name).to_str().unwrap().to_owned()
    }
}

impl Drop for Dir {
    fn drop(&mut self) {
        let _ = std::fs::remove_dir_all(&self.0);
    }
}

#[test]
fn a_file_is_read_and_a_link_to_it_is_not() {
    let d = Dir::new("file");
    std::fs::write(d.join("fb"), b"x").unwrap();
    symlink(d.join("fb"), d.join("link")).unwrap();
    assert!(open_read(&d.join("fb"), 0).is_ok());
    let err = open_read(&d.join("link"), 0).unwrap_err();
    assert_eq!(err.raw_os_error(), Some(libc::ELOOP));
}

#[test]
fn a_socket_connects_and_a_link_to_it_does_not() {
    let d = Dir::new("sock");
    let _l = UnixListener::bind(d.join("ctl")).unwrap();
    symlink(d.join("ctl"), d.join("link")).unwrap();
    assert!(connect_blocking(&d.join("ctl")).is_ok());
    let err = connect_blocking(&d.join("link")).unwrap_err();
    assert_eq!(err.kind(), ErrorKind::PermissionDenied);
}

#[test]
fn the_listener_must_be_the_sockets_owner() {
    let d = Dir::new("owner");
    let _l = UnixListener::bind(d.join("ctl")).unwrap();
    let me = std::fs::metadata(d.join("ctl")).unwrap().uid();
    assert!(check_owner(Path::new(&d.join("ctl")), me).is_ok());
    assert!(!owner_passes(400_099, 400_098));
    assert!(!owner_passes(400_099, 0));
    assert!(owner_passes(0, 400_099), "kh-emu-run's own socket");
    std::fs::write(d.join("plain"), b"").unwrap();
    assert!(check_owner(Path::new(&d.join("plain")), me).is_err());
}

#[test]
fn only_a_local_display_has_a_socket_file() {
    let x = |s| x11_socket(s).map(|p| p.to_str().unwrap().to_owned());
    assert_eq!(x(":91").as_deref(), Some("/tmp/.X11-unix/X91"));
    assert_eq!(x(":91.0").as_deref(), Some("/tmp/.X11-unix/X91"));
    assert_eq!(x("unix:7").as_deref(), Some("/tmp/.X11-unix/X7"));
    assert_eq!(x("10.99.0.21:0"), None);
    assert_eq!(x(":../x"), None);
}

#[test]
fn only_a_display_on_another_host_has_a_tcp_address() {
    assert_eq!(x11_remote("10.0.0.5:0"), Some(("10.0.0.5", 6000, 0)));
    assert_eq!(x11_remote("127.0.0.1:80.0"), Some(("127.0.0.1", 6080, 0)));
    for local in [":7", "unix:7", "/tmp/x:0", "nonsense"] {
        assert_eq!(x11_remote(local), None, "{local}");
    }
}

#[test]
fn a_display_nobody_listens_on_fails_at_once() {
    let port = {
        let l = std::net::TcpListener::bind("127.0.0.1:0").unwrap();
        l.local_addr().unwrap().port()
    };
    if port < 6000 {
        return;
    }
    let t0 = std::time::Instant::now();
    assert!(connect_guest_display(&format!("127.0.0.1:{}", port - 6000)).is_err());
    assert!(t0.elapsed() < 2 * GUEST_CONNECT_LIMIT);
}
