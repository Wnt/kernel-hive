use super::*;

fn block(tray_open: bool, disc: bool) -> Value {
    let mut cd = json!({"device": "ide1-cd0", "removable": true, "tray_open": tray_open});
    if disc {
        cd["inserted"] = json!({"file": "x.iso"});
    }
    json!([
        {"device": "ide0-hd0", "removable": false, "inserted": {}},
        {"device": "pflash0", "removable": false},
        cd,
    ])
}

fn stats(reads: u64, writes: u64) -> Value {
    json!([
        {"device": "ide0-hd0", "stats": {"rd_operations": reads, "wr_operations": writes}},
        {"device": "pflash0", "stats": {"rd_operations": reads, "wr_operations": 0}},
        {"device": "ide1-cd0", "stats": {"rd_operations": 0, "wr_operations": 0}},
    ])
}

#[test]
fn drives_have_the_words_of_the_models() {
    for (name, removable, expected) in [
        ("ide0-hd0", false, Some("hd")),
        ("drive-scsi0", false, Some("hd")),
        ("scsi0-cd2", true, Some("cd")),
        ("cdrom", true, Some("cd")),
        ("floppy0", true, Some("fd0")),
        ("floppy1", true, Some("fd1")),
        ("jaz", true, Some("jaz")),
        ("pflash0", false, None),
        ("sd0", true, None),
    ] {
        assert_eq!(word(name, removable), expected, "{name}");
    }
}

#[test]
fn a_lamp_is_lit_while_its_count_moves() {
    let mut drives = Drives::default();
    drives.trays(&block(false, true));
    drives.activity(&stats(500, 2));
    assert!(drives.busy.is_empty(), "what was read before nobody saw");
    drives.activity(&stats(501, 2));
    assert_eq!(drives.busy, BTreeSet::from(["hd"]));
    drives.activity(&stats(501, 2));
    assert!(drives.busy.is_empty());
    assert_eq!(
        words(&drives, &Load::default(), Some(true), Some(6)),
        r#"{"by":"qemu","has":["caps","cd","hd","net","num","scroll"],"on":["caps","net","num"],"open":[]}"#
    );
}

#[test]
fn an_empty_drive_is_shut_until_the_guest_opens_it() {
    let mut drives = Drives::default();
    drives.trays(&block(true, false));
    assert!(drives.open.is_empty(), "QEMU calls an empty drive open");
    drives.trays(&block(false, false));
    drives.trays(&block(true, false));
    assert_eq!(drives.open, BTreeSet::from(["cd"]));

    let mut ejected = Drives::default();
    ejected.trays(&block(true, true));
    assert_eq!(ejected.open, BTreeSet::from(["cd"]));
}

/// The monitor is asked while somebody watches, and left alone when they have gone.
#[tokio::test]
async fn asks_only_while_watched() {
    let dir = std::env::temp_dir().join(format!("kh-lamps-{}", std::process::id()));
    std::fs::create_dir_all(&dir).unwrap();
    let sock = dir.join("lamps.sock");
    let _ = std::fs::remove_file(&sock);
    let listener = tokio::net::UnixListener::bind(&sock).unwrap();
    let shared: &'static Shared = Box::leak(Box::new(Shared {
        tx: watch::channel(String::new()).0,
        asked: Notify::new(),
    }));
    let path = sock.to_string_lossy().into_owned();
    let task = tokio::spawn(async move { run(shared, &path, None).await });
    let quiet = tokio::time::timeout(Duration::from_millis(150), listener.accept()).await;
    assert!(quiet.is_err(), "nobody watches yet");

    let mut rx = shared.tx.subscribe();
    shared.asked.notify_one();
    let (peer, _) = listener.accept().await.unwrap();
    let (read, mut write) = peer.into_split();
    write.write_all(b"{\"QMP\": {}}\r\n").await.unwrap();
    let mut asked = BufReader::new(read).lines();
    let served = tokio::spawn(async move {
        let mut reads = 0;
        while let Ok(Some(line)) = asked.next_line().await {
            let answer = if line.contains("query-blockstats") {
                reads += 1;
                stats(reads, 0)
            } else if line.contains("query-block") {
                block(false, true)
            } else {
                json!({})
            };
            let event = "{\"event\": \"RESUME\"}\r\n";
            let line = format!("{event}{}\r\n", json!({ "return": answer }));
            write.write_all(line.as_bytes()).await.unwrap();
        }
    });
    let lit = rx.wait_for(|words| words.contains(r#""on":["hd"]"#));
    tokio::time::timeout(Duration::from_secs(3), lit)
        .await
        .unwrap()
        .unwrap();
    drop(rx);
    // The connection ends with the last watcher.
    tokio::time::timeout(Duration::from_secs(3), served)
        .await
        .unwrap()
        .unwrap();
    task.abort();
    let _ = std::fs::remove_dir_all(&dir);
}

#[test]
fn an_emulator_tells_of_its_own_lamps() {
    let vice = Told::new("vice");
    assert!(vice.hear("EV LAMP fd0 1"));
    assert!(vice.hear("EV LAMP fd1 0"));
    assert!(!vice.hear("7 OK"));
    assert!(!vice.hear("EV MOVEA done"));
    let words = told(vice.by, &vice.lit.lock().unwrap());
    let words: Value = serde_json::from_str(&words).unwrap();
    assert_eq!(
        words,
        json!({"by": "vice", "has": ["fd0", "fd1"], "on": ["fd0"], "open": []})
    );
    vice.forget();
    assert!(vice.lit.lock().unwrap().is_empty());
}
