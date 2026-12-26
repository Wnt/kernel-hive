//! The display of a device that an emulator plays beside the machine, such as the
//! Roland MT-32 of the Atari ST.
//!
//! `SH_DISPLAY_TEXT=mt32:20:mt32.lcd` on the station: whose it is, how many characters it
//! has, and the file beside `qmp.sock` into which the emulator writes it. The characters
//! come first, then a newline and `1` or `0` for the lamp MIDI MESSAGE. Nothing but zeros
//! means that nothing has been shown yet.

use std::collections::BTreeSet;
use std::io::Read;
use std::path::Path;

use serde_json::json;

/// The full block of the character set; it says so with a control character.
const BLOCK: u8 = 1;

#[derive(Debug, PartialEq)]
pub struct DisplayText {
    by: String,
    length: usize,
    file: String,
}

impl DisplayText {
    pub fn from_env() -> Option<Self> {
        let text = std::env::var("SH_DISPLAY_TEXT").ok()?;
        let display = Self::parse(&text);
        if display.is_none() {
            eprintln!("[display-text] cannot read SH_DISPLAY_TEXT={text}");
        }
        display
    }

    fn parse(text: &str) -> Option<Self> {
        let mut fields = text.splitn(3, ':');
        let by = fields.next()?.to_string();
        let length = fields.next()?.parse().ok()?;
        let file = fields.next()?.to_string();
        (!file.is_empty() && !file.contains('/')).then_some(Self { by, length, file })
    }

    /// What the display shows now, in the words of the lamps; `dir` is the station's.
    pub fn look(&self, dir: &Path) -> anyhow::Result<String> {
        let path = dir.join(&self.file);
        let file = crate::station_path::open_read(&path.to_string_lossy(), 0)?;
        let mut held = Vec::new();
        file.take(self.length as u64 + 2).read_to_end(&mut held)?;
        Ok(self.words(&held))
    }

    fn words(&self, held: &[u8]) -> String {
        let shown = held.get(..self.length).unwrap_or_default();
        let text: String = match shown.iter().all(|&c| c == 0) {
            true => String::new(),
            false => shown.iter().map(|&c| character(c)).collect(),
        };
        let mut on = BTreeSet::from(["speaker_left", "speaker_right"]);
        if held.get(self.length + 1) == Some(&b'1') {
            on.insert("midi");
        }
        let has = ["midi", "speaker_left", "speaker_right"];
        json!({"by": self.by, "has": has, "on": on, "open": [], "text": text}).to_string()
    }
}

fn character(code: u8) -> char {
    match code {
        BLOCK => '\u{2588}',
        b' '..=b'~' => code.into(),
        _ => ' ',
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use serde_json::Value;

    fn mt32() -> DisplayText {
        DisplayText::parse("mt32:20:mt32.lcd").unwrap()
    }

    #[test]
    fn a_station_names_a_file_of_its_own() {
        for no in ["mt32:20", "mt32:x:mt32.lcd", "mt32:20:", "mt32:20:../other"] {
            assert_eq!(DisplayText::parse(no), None, "{no}");
        }
        assert_eq!(mt32().length, 20);
    }

    #[test]
    fn the_display_goes_out_with_the_lamps() {
        let words: Value =
            serde_json::from_str(&mt32().words(b"1 \x01 3 4 5 R |vol:100\n1\n")).unwrap();
        assert_eq!(words["text"], "1 \u{2588} 3 4 5 R |vol:100");
        assert_eq!(
            words["on"],
            json!(["midi", "speaker_left", "speaker_right"])
        );
        assert_eq!(words["by"], "mt32");
    }

    #[test]
    fn before_the_first_character_it_is_blank() {
        for held in [&[0u8; 22][..], &[]] {
            let words: Value = serde_json::from_str(&mt32().words(held)).unwrap();
            assert_eq!(words["text"], "");
            assert_eq!(words["on"], json!(["speaker_left", "speaker_right"]));
        }
    }
}
