use super::*;

#[test]
fn reads_a_line() {
    let motion = parse("EV DRIVE 4294967297 hd seek 12 614").unwrap();
    assert_eq!(
        motion,
        Motion {
            ms: 1,
            drive: 8,
            what: 3,
            a: 12,
            b: 614
        }
    );
    let mut bytes = Vec::new();
    motion.write(&mut bytes);
    assert_eq!(bytes, [1, 0, 0, 0, 8, 3, 12, 0, 102, 2]);
    assert_eq!(bytes.len(), BYTES);
}

#[test]
fn leaves_what_it_does_not_know() {
    for odd in [
        "EV DRIVE",
        "EV DRIVE x fd0 motor 1 0",
        "EV DRIVE 1 tape motor 1 0",
        "EV DRIVE 1 fd0 jump 1 0",
        "EV DRIVE 1 fd0 step 1",
        "EV DRIVE 1 fd0 step 1 1 1",
        "EV DRIVE 1 hd seek 0 99999",
    ] {
        assert_eq!(parse(odd), None, "{odd}");
    }
    assert!(!hear("EV LAMP fd0 1"));
    assert!(!hear("12 OK"));
}

/// One test, for the drives are those of the whole process.
#[test]
fn tells_a_newcomer_which_motors_turn() {
    assert!(hear("EV DRIVE 10 fd0 motor 1 0"));
    assert!(hear("EV DRIVE 20 fd0 step 36 1"));
    let (turning, mut rx) = subscribe();
    assert_eq!(turning, [parse("EV DRIVE 10 fd0 motor 1 0").unwrap()]);
    assert!(rx.try_recv().is_err());
    forget();
    assert_eq!(
        rx.try_recv().unwrap(),
        parse("EV DRIVE 10 fd0 motor 0 0").unwrap()
    );
    assert!(subscribe().0.is_empty());
}
