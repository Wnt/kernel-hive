use super::*;

const AT: &str = "APRFILE:0x24e0,wait_state:0x2664,cm:0x268c,R:0x26a0,MMR0:0x24dc,MMR3:0x24d0,\
                  sim_is_running:0x90a4";

/// The answers of a guest whose memory holds these words, and noughts besides.
fn answers(panel: &Panel, memory: &[(u64, u32)]) -> Vec<Value> {
    let word = |at: u64| memory.iter().find(|(a, _)| *a == at).map_or(0, |(_, v)| *v);
    panel
        .spans()
        .into_iter()
        .map(|(from, words)| {
            let line = |row: &[u64]| {
                let words: Vec<_> = row
                    .iter()
                    .map(|at| format!("{:#010x}", word(*at)))
                    .collect();
                format!("{:016x}: {}\r\n", row[0], words.join(" "))
            };
            let all: Vec<_> = (0..words).map(|i| from + i * WORD).collect();
            json!(all.chunks(4).map(line).collect::<String>())
        })
        .collect()
}

fn on(memory: &[(u64, u32)]) -> Vec<String> {
    let panel = Panel::parse(AT).unwrap();
    let words: Value = serde_json::from_str(&panel.words(&answers(&panel, memory))).unwrap();
    assert_eq!(words["by"], "simh");
    serde_json::from_value(words["on"].clone()).unwrap()
}

#[test]
fn what_lies_on_one_page_is_read_at_once() {
    let panel = Panel::parse(AT).unwrap();
    let asked: Vec<_> = panel
        .questions()
        .iter()
        .map(|q| q["arguments"]["command-line"].as_str().unwrap().to_string())
        .collect();
    assert_eq!(asked, ["xp /124xw 0x24d0", "xp /1xw 0x90a4"]);
}

#[test]
fn a_panel_needs_every_variable() {
    assert!(Panel::parse("R:0x10").is_none());
    assert!(Panel::parse(&AT.replace("0x2664", "2664")).is_none());
}

#[test]
fn the_lamps_show_the_processor() {
    // User mode at 020006, on page 1 of user space, which starts at 01000 blocks of 64.
    let memory = [
        (0x90a4, 1),
        (0x268c, 3),
        (0x24dc, 1),
        (0x24d0, 0o20),
        (0x24e0 + 4 * (0o60 + 1), 0o1000 << 16 | 6),
        (0x26a0 + 4 * 7, 0o20006),
        (0x26a0, 0o100_001),
    ];
    let expected = [
        "prog_phy",
        "data_paths",
        "run",
        "user",
        "master",
        "address_1",
        "address_2",
        "address_15",
        "data_0",
        "data_15",
    ];
    assert_eq!(on(&memory), expected);
}

#[test]
fn a_processor_that_waits_does_not_hold_the_bus() {
    assert_eq!(
        on(&[(0x90a4, 1), (0x2664, 1)]),
        ["prog_phy", "data_paths", "run", "kernel"]
    );
    assert_eq!(on(&[]), ["prog_phy", "data_paths"], "halted");
}

#[test]
fn memory_of_something_else_lights_nothing() {
    assert!(on(&[(0x268c, 2)]).is_empty());
    assert!(on(&[(0x26a0 + 4 * 7, 0x1_0000)]).is_empty());
    let panel = Panel::parse(AT).unwrap();
    let words: Value = serde_json::from_str(&panel.words(&[json!("nothing there")])).unwrap();
    assert_eq!(words["on"], json!([]));
}
