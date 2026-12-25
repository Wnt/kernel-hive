//! A listener can join at any packet and hear it at the level it was recorded.

use super::{new_encoder, OUT_RATE, SAMPLES_PER_CH};

const GAP: usize = 30; // packets from one sound to the next

/// Sounds that die away, with silence between them, as a desktop makes them.
fn packets() -> Vec<Vec<u8>> {
    let mut enc = new_encoder(96_000).unwrap();
    let mut out = vec![0u8; 4000];
    (0..4 * GAP)
        .map(|packet| {
            let mut pcm = Vec::with_capacity(SAMPLES_PER_CH * 2);
            for i in 0..SAMPLES_PER_CH {
                let at = ((packet % GAP) * SAMPLES_PER_CH + i) as f32;
                let tone = (at * 300.0 * std::f32::consts::TAU / OUT_RATE as f32).sin();
                let level = if at < 6000.0 {
                    0.8 * (-at / 2000.0).exp()
                } else {
                    0.0
                };
                pcm.extend([(tone * level * 32767.0) as i16; 2]);
            }
            let len = enc.encode(&pcm, &mut out).unwrap();
            out[..len].to_vec()
        })
        .collect()
}

fn peak(packets: &[Vec<u8>]) -> f32 {
    let mut dec = opus::Decoder::new(OUT_RATE, opus::Channels::Stereo).unwrap();
    let mut pcm = vec![0f32; SAMPLES_PER_CH * 2];
    packets.iter().fold(0.0, |peak, packet| {
        dec.decode_float(packet, &mut pcm, false).unwrap();
        pcm.iter().fold(peak, |peak, x| peak.max(x.abs()))
    })
}

#[test]
fn a_fresh_decoder_is_never_louder_than_the_sound() {
    let packets = packets();
    let sound = peak(&packets);
    for join in 1..2 * GAP {
        let heard = peak(&packets[join..]);
        assert!(heard < sound * 1.2, "joined at {join}: {heard} for {sound}");
    }
}
