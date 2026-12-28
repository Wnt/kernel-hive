// Transport egress: SERVER->CLIENT record framing. One access unit / packet /
// params record per `Wire::send` (wire.rs), each led by the 1-byte KIND prefix the client routes on (see the module doc in `mod.rs`).

use anyhow::Result;

use crate::encode::PublishedParams;
use crate::trace::Ctx;

use super::wire::Wire;

const KIND_VIDEO: u8 = 1;
const KIND_AUDIO: u8 = 2;
// SERVER->CLIENT encoder-params / server-stats push (SECTION 3.2). Subtype byte
// selects the payload: 1 = encoder-params (on tier change / at connect),
// 2 = server-stats for the HUD (1 Hz per session), 3 = sampled-input
// frame-trace mark (return-path tracing, see `spawn_frame_mark` below).
const KIND_PARAMS: u8 = 3;

/// Relay one access unit to ONE session.
///
/// `wire_id` is the SESSION-LOCAL frame id (transport/mod.rs `out_id`), NOT the
/// encoder's `au.frame_id`. The encoder id is shared by every viewer of the
/// station and restarts at 0 on every reopen (ABR tier change / geometry change,
/// encode/worker.rs), and the relay legitimately withholds AUs from an individual
/// session (join gate, backlog skip, ring overrun) — so the encoder id arrives at
/// a client with holes and rewinds that are indistinguishable from packet loss.
/// The session-local id has neither: it counts the AUs THIS session was actually
/// sent, so a gap the client sees is a gap the wire made.
/// The kind=1 wire record, pure: `[1 | frame_id u32 | au_type u8 | capture_ts u32
/// | AnnexB]`. Split out so the one field the client's loss accounting depends on
/// is testable without a Connection.
fn frame_video_au(au: &crate::encode::Au, wire_id: u32) -> Vec<u8> {
    let mut buf = Vec::with_capacity(10 + au.data.len());
    buf.push(KIND_VIDEO);
    buf.extend_from_slice(&wire_id.to_le_bytes());
    buf.push(if au.is_key { 1 } else { 0 });
    buf.extend_from_slice(&au.capture_ts_us.to_le_bytes());
    buf.extend_from_slice(&au.data);
    buf
}

pub(super) async fn send_au(wire: &Wire, au: &crate::encode::Au, wire_id: u32) -> Result<()> {
    let vt = super::video_trace();
    let buf = frame_video_au(au, wire_id);
    if vt {
        eprintln!(
            "[vtrace] send_au f={wire_id} (enc {}) writing {}",
            au.frame_id,
            buf.len()
        );
    }
    wire.send(&buf).await?;
    if vt {
        eprintln!("[vtrace] send_au f={wire_id} finished");
    }
    Ok(())
}

pub(super) async fn send_audio(wire: &Wire, pkt: &crate::audio::AudioPacket) -> Result<()> {
    let mut buf = Vec::with_capacity(9 + pkt.data.len());
    buf.push(KIND_AUDIO);
    buf.extend_from_slice(&pkt.seq.to_le_bytes());
    buf.extend_from_slice(&pkt.ts_us.to_le_bytes());
    buf.extend_from_slice(&pkt.data);
    wire.send(&buf).await
}

/// KIND_PARAMS subtype 1 — encoder-params (SECTION 3.2), 22 bytes, little-endian
/// (the original 18-byte record + a 4-byte native-geometry tail). Pushed at connect
/// and on every tier change / first-SPS refinement.
pub(super) async fn send_params_encoder(wire: &Wire, p: &PublishedParams) -> Result<()> {
    let mut buf = Vec::with_capacity(22);
    buf.push(KIND_PARAMS);
    buf.push(1u8); // subtype
    buf.push(p.tier);
    buf.extend_from_slice(&p.width.to_le_bytes());
    buf.extend_from_slice(&p.height.to_le_bytes());
    buf.extend_from_slice(&p.target_kbps.to_le_bytes());
    buf.push(p.crf);
    buf.push(p.fps_cap.min(255) as u8);
    buf.extend_from_slice(&p.keyframe_ms.to_le_bytes());
    buf.push(p.profile_idc);
    buf.push(p.level_idc);
    buf.push(p.preset_enum);
    // NATIVE-geometry tail: the real capture geometry BEFORE any ABR tier-3
    // downscale (`width`/`height` above are the EFFECTIVE encoded size). The HUD
    // uses it to show a genuine "native → stepped" indicator instead of trusting
    // the hardcoded signaling.json 1280×800. Appended after the 18-byte core so an
    // older UI that reads only the fixed record ignores the tail harmlessly.
    buf.extend_from_slice(&p.native_width.to_le_bytes());
    buf.extend_from_slice(&p.native_height.to_le_bytes());
    wire.send(&buf).await
}

/// KIND_PARAMS subtype 2 — server-stats for the HUD (SECTION 3.2), 32 bytes,
/// little-endian (the 28-byte core + a 4-byte skip-counter tail). Emitted 1 Hz per
/// session. TODO: `qp` is still hardcoded 0xFF — the in-process encoder could
/// surface a real per-frame QP (x264 pic_out) but it has never been wired; the HUD
/// treats 0xFF as "unknown".
///
/// L-1 TAIL: `skipped_frames` (cumulative per-session egress skips) is appended
/// AFTER the 26-byte core body so an older UI that reads only the fixed record
/// ignores it harmlessly (same additive-tail contract as subtype-1's native
/// geometry). The client subtracts its delta from its gap-derived loss so a
/// backlog skip stops masquerading as network loss in the banner and the report.
#[allow(clippy::too_many_arguments)]
pub(super) async fn send_params_stats(
    wire: &Wire,
    p: &PublishedParams,
    measured_send_kbps: u32,
    path_rtt_us: u32,
    path_cwnd: u32,
    path_lost: u32,
    latency_score: u8,
    loss_score: u8,
    bandwidth_score: u8,
    overall_score: u8,
    skipped_frames: u32,
) -> Result<()> {
    let mut buf = Vec::with_capacity(32);
    buf.push(KIND_PARAMS);
    buf.push(2u8); // subtype
    buf.push(p.tier);
    buf.extend_from_slice(&p.target_kbps.to_le_bytes());
    buf.extend_from_slice(&measured_send_kbps.to_le_bytes());
    buf.extend_from_slice(&path_rtt_us.to_le_bytes());
    buf.extend_from_slice(&path_cwnd.to_le_bytes());
    buf.extend_from_slice(&path_lost.to_le_bytes());
    buf.push(latency_score);
    buf.push(loss_score);
    buf.push(bandwidth_score);
    buf.push(overall_score);
    buf.push(0xFFu8); // qp — never wired; 0xFF = "unknown" to the HUD (see fn doc)
    buf.extend_from_slice(&skipped_frames.to_le_bytes()); // L-1 tail (append-only)
    wire.send(&buf).await
}

/// KIND_PARAMS subtype 4 — which of the client's input streams have arrived, one
/// bit per ICLASS_* tag (input_ack.rs). An older client drains the subtype.
pub(super) async fn send_params_input(wire: &Wire, bits: u8) -> Result<()> {
    wire.send(&[KIND_PARAMS, 4u8, bits]).await
}

/// KIND_PARAMS subtype 5 — the machine's lamps, as JSON (lamps.rs), at the start and
/// on every change. Records may overtake each other, so each says how many came before.
pub(super) fn spawn_lamps(wire: std::sync::Arc<Wire>) {
    let Some(mut rx) = crate::lamps::subscribe() else {
        return;
    };
    tokio::spawn(async move {
        let mut count = 0u32;
        loop {
            tokio::select! {
                changed = rx.changed() => if changed.is_err() { break },
                // Without a change nothing would be sent that could fail.
                () = wire.closed() => break,
            }
            let words = rx.borrow_and_update().clone();
            if words.is_empty() {
                continue;
            }
            let mut buf = vec![KIND_PARAMS, 5u8];
            buf.extend_from_slice(&count.to_le_bytes());
            buf.extend_from_slice(words.as_bytes());
            if wire.send(&buf).await.is_err() {
                break;
            }
            count = count.wrapping_add(1);
        }
    });
}

/// Motions of the drives go out together, so many at a time.
const DRIVES_EVERY: std::time::Duration = std::time::Duration::from_millis(50);

/// KIND_PARAMS subtype 6 — what the disk drives do (drives.rs), `drives::BYTES` for each motion
/// after the number of the record. The first one says which motors turn already.
pub(super) fn spawn_drives(wire: std::sync::Arc<Wire>) {
    use tokio::sync::broadcast::error::{RecvError, TryRecvError};
    let (turning, mut rx) = crate::drives::subscribe();
    tokio::spawn(async move {
        let mut count = 0u32;
        let mut motions = turning;
        loop {
            if motions.is_empty() {
                tokio::select! {
                    next = rx.recv() => match next {
                        Ok(motion) => motions.push(motion),
                        Err(RecvError::Lagged(_)) => continue,
                        Err(RecvError::Closed) => break,
                    },
                    () = wire.closed() => break,
                }
                tokio::time::sleep(DRIVES_EVERY).await;
            }
            loop {
                match rx.try_recv() {
                    Ok(motion) => motions.push(motion),
                    Err(TryRecvError::Lagged(_)) => {}
                    Err(_) => break,
                }
            }
            let mut buf = Vec::with_capacity(6 + motions.len() * crate::drives::BYTES);
            buf.extend_from_slice(&[KIND_PARAMS, 6u8]);
            buf.extend_from_slice(&count.to_le_bytes());
            for motion in motions.drain(..) {
                motion.write(&mut buf);
            }
            if wire.send(&buf).await.is_err() {
                break;
            }
            count = count.wrapping_add(1);
        }
    });
}

/// KIND_PARAMS subtype 3 — sampled-input frame-trace mark (the return-path
/// extension, `docs/lab/TRACE-CONTEXT.md` §3.2/§8.1; `trace_session.rs`'s
/// "RETURN LEG" doc comment). Sent ONLY for the one AU that answers a
/// sampled input edge — `effect_sent` returns `Some` at most once per
/// pending edge, so this stream opens roughly once per `SAMPLE_N` input
/// edges, never per frame.
///
/// 30 bytes: KIND(1) + subtype(1) + frame_id (u32 LE, matching every other
/// frame_id field on this wire) + trace-id (16 BE) + span-id (8 BE). The
/// trace/span halves are BIG-endian, matching `input_trace.rs`'s own suffix
/// encoding rather than this file's LE convention for numeric fields — both
/// exist so a byte range can be read straight into the hex string a
/// `traceparent` already uses, which is worth more than one file being
/// internally uniform.
///
/// WHY A SEPARATE STREAM AND NOT A LONGER VIDEO-AU HEADER. The AU header
/// (`send_au` above) is followed immediately by an arbitrary-length Annex-B
/// payload with no length prefix — the uni-stream's own close IS the
/// end-of-payload marker. Inserting a variable-length suffix between a fixed
/// header and that payload would need a NEW length field on every AU, which
/// is not additive (an old client reading the old fixed offsets would decode
/// the marker bytes as bitstream and could corrupt or crash that one frame's
/// decode). KIND_PARAMS is additive on purpose: an old client's `handleStream`
/// routes on the KIND byte and its `handleParamsStream` drains an unrecognised
/// SUBTYPE (`else { await br.readToEnd(); }`, `videoDecode.ts`) — this is the
/// same extensibility point subtypes 1 and 2 already use for encoder-params
/// and HUD stats, not a new mechanism.
///
/// WHY SPAWNED rather than awaited inline in the egress loop: this stream is
/// allowed to be slow or to fail without slowing or failing the video AU it
/// describes — the mark is a bonus fact about a frame that is already on its
/// way, never a gate on sending it. `wire` is owned (cloned by the caller)
/// so the task outlives the call that spawned it.
pub(super) fn spawn_frame_mark(wire: std::sync::Arc<Wire>, ctx: Ctx, frame_id: u32) {
    tokio::spawn(async move {
        let mut buf = Vec::with_capacity(30);
        buf.push(KIND_PARAMS);
        buf.push(3u8); // subtype
        buf.extend_from_slice(&frame_id.to_le_bytes());
        buf.extend_from_slice(&ctx.trace.to_be_bytes());
        buf.extend_from_slice(&ctx.span.to_be_bytes());
        let _ = wire.send(&buf).await;
    });
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::sync::Arc;

    fn au(frame_id: u32, is_key: bool) -> crate::encode::Au {
        crate::encode::Au {
            data: Arc::new(vec![0u8, 0, 0, 1, 0x65]),
            is_key,
            capture_ts_us: 7,
            frame_id,
            encode_us: 0,
        }
    }

    /// THE WIRE CONTRACT the client's loss accounting rests on: the frame id in
    /// the record is the SESSION's id, never the encoder's. The encoder id is
    /// shared across viewers and restarts at 0 on every reopen; if it reached the
    /// client, every join gap, backlog skip and ABR tier step would read as
    /// packet loss (spa videoDecode.ts feedVideoAU counts frame_id holes).
    #[test]
    fn the_wire_carries_the_session_id_not_the_encoder_id() {
        let b = frame_video_au(&au(453, true), 1);
        assert_eq!(b[0], KIND_VIDEO);
        assert_eq!(u32::from_le_bytes([b[1], b[2], b[3], b[4]]), 1);
        assert_eq!(b[5], 1, "key flag");
        assert_eq!(u32::from_le_bytes([b[6], b[7], b[8], b[9]]), 7);
        assert_eq!(&b[10..], &[0u8, 0, 0, 1, 0x65]);
    }

    /// A session that is relayed AUs 423 then 453 (the freedos join measurement:
    /// a primed cached key, then the first broadcast key after the join gate
    /// discarded the mid-GOP deltas) puts 0 then 1 on the wire — no hole for the
    /// client to read as a 29-frame loss.
    #[test]
    fn a_join_gap_in_encoder_ids_is_contiguous_on_the_wire() {
        let ids: Vec<u32> = [(423u32, 0u32), (453, 1)]
            .iter()
            .map(|(enc, wire)| {
                let b = frame_video_au(&au(*enc, true), *wire);
                u32::from_le_bytes([b[1], b[2], b[3], b[4]])
            })
            .collect();
        assert_eq!(ids, vec![0, 1]);
    }
}
