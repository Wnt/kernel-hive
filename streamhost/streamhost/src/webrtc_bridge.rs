//! Platform WebRTC bridge feed.
//!
//! Every instance of the shared streamhost binary automatically registers its
//! station id with one generic Pion bridge over a shared Unix socket. This mirrors
//! the already-encoded H.264 Annex-B AUs and Opus packets; it never captures or
//! encodes a second time and is independent of the WebTransport sink.
//!
//! The feed listens to the encoder only while the bridge holds a lease. A
//! subscriber counts as a viewer there, so one that never left kept every
//! station encoding round the clock for nobody.
//!
//! The socket path is platform configuration, not station configuration. The
//! optional environment override is useful for an isolated platform test; no
//! `SH_*` station environment is consulted.
//!
//! Wire protocol v1:
//!   streamhost -> bridge handshake: `OSGWB1` + `[tile_len u16 LE]` + UTF-8 station
//!   streamhost -> bridge records: `[record_len u32 LE][kind u8][payload]`
//!     V: `[capture_ts_us u32 LE][key u8][Annex-B AU]`
//!     A: `[ts_us u32 LE][seq u32 LE][Opus packet]`
//!   bridge -> streamhost: `K` keyframe, `S` session lease start, `E` lease end.

use std::path::PathBuf;
use std::sync::Arc;
use std::time::Duration;

use tokio::io::{AsyncReadExt, AsyncWriteExt};
use tokio::net::UnixStream;
use tokio::sync::{broadcast, watch};

use crate::audio::AudioOut;
use crate::encode::EncoderOut;
use crate::idle::IdlePauser;

const DEFAULT_SOCKET: &str = "/run/osgallery-webrtc/feeds.sock";
const MAGIC: &[u8; 6] = b"OSGWB1";
const RECONNECT_DELAY: Duration = Duration::from_millis(1_000);
const ABSENT_LOG_INTERVAL: Duration = Duration::from_secs(60);

pub fn spawn(
    tile: String,
    enc: Arc<EncoderOut>,
    audio: Option<AudioOut>,
    pauser: Option<Arc<IdlePauser>>,
) {
    let path = std::env::var_os("OSGALLERY_WEBRTC_FEED_SOCKET")
        .map(PathBuf::from)
        .filter(|p| !p.as_os_str().is_empty())
        .unwrap_or_else(|| PathBuf::from(DEFAULT_SOCKET));
    tokio::spawn(async move {
        let mut last_absent_log = tokio::time::Instant::now() - ABSENT_LOG_INTERVAL;
        loop {
            match UnixStream::connect(&path).await {
                Ok(stream) => {
                    eprintln!("[webrtc-bridge] platform feed connected tile={tile}");
                    if let Err(err) =
                        relay(stream, &tile, enc.clone(), audio.clone(), pauser.clone()).await
                    {
                        eprintln!("[webrtc-bridge] platform feed disconnected tile={tile}: {err}");
                    }
                }
                Err(err) => {
                    if last_absent_log.elapsed() >= ABSENT_LOG_INTERVAL {
                        eprintln!(
                            "[webrtc-bridge] platform bridge unavailable at {}: {err}",
                            path.display()
                        );
                        last_absent_log = tokio::time::Instant::now();
                    }
                }
            }
            tokio::time::sleep(RECONNECT_DELAY).await;
        }
    });
}

async fn relay(
    mut stream: UnixStream,
    tile: &str,
    enc: Arc<EncoderOut>,
    audio: Option<AudioOut>,
    pauser: Option<Arc<IdlePauser>>,
) -> anyhow::Result<()> {
    let tile_bytes = tile.as_bytes();
    let tile_len = u16::try_from(tile_bytes.len())?;
    stream.write_all(MAGIC).await?;
    stream.write_all(&tile_len.to_le_bytes()).await?;
    stream.write_all(tile_bytes).await?;

    let (mut read, mut write) = stream.into_split();
    let key_enc = enc.clone();
    let (watching, mut watched) = watch::channel(false);
    let mut key_requests = tokio::spawn(async move {
        let mut command = [0u8; 1];
        let mut leases = 0usize;
        loop {
            let Err(err) = read.read_exact(&mut command).await else {
                if command[0] == b'K' {
                    key_enc.request_keyframe();
                    eprintln!("[webrtc-bridge] keyframe requested by RTCP PLI/FIR");
                } else if command[0] == b'S' {
                    // A lease start is a REAL viewer on the fallback, not the
                    // bridge merely being reachable: the feed connects on every
                    // station boot whether or not anyone ever uses WebRTC.
                    crate::probes::probe!(TRANSPORT_WEBRTC_SESSION);
                    // The fallback being TAKEN is a transition worth a span: it
                    // means a visitor's browser had no VideoDecoder and this
                    // station is now paying for a second egress and a sidecar
                    // process. A ROOT span — the bridge relays the browser's
                    // session and hands this daemon no trace context, so there
                    // is nothing to be a child of and nothing is invented
                    // (contract §7). `guest.resume` hangs under it, because the
                    // wake question is the same one on either transport.
                    let mut span = crate::trace::Span::root(
                        "transport.webrtc_fallback",
                        crate::trace::Kind::Server,
                    );
                    span.attr("kh.transport", "webrtc").ok();
                    if let Some(p) = &pauser {
                        crate::trace_session::guest_resume(
                            span.ctx(),
                            crate::idle::guest_believed_paused(),
                            // This task holds only the station name, not the
                            // Config, so the freezer mechanism is genuinely
                            // unknown here. Saying so beats guessing "qmp" and
                            // being wrong on every x11/shm station.
                            "unknown",
                            p.session_started(),
                        )
                        .await;
                    }
                    span.end();
                    leases = leases.saturating_add(1);
                    // The relay subscribes on this and asks for the keyframe itself.
                    watching.send_replace(true);
                    key_enc.request_keyframe();
                    eprintln!("[webrtc-bridge] WebRTC session lease started");
                } else if command[0] == b'E' && leases > 0 {
                    if let Some(p) = &pauser {
                        p.session_ended().await;
                    }
                    leases -= 1;
                    watching.send_replace(leases > 0);
                    eprintln!("[webrtc-bridge] WebRTC session lease ended");
                }
                continue;
            };
            // A bridge crash cannot leak active viewer leases and keep a guest
            // running forever. Release every lease learned on this feed before
            // the outer loop reconnects and the new bridge replays live peers.
            if let Some(p) = &pauser {
                for _ in 0..leases {
                    p.session_ended().await;
                }
            }
            if leases > 0 {
                eprintln!("[webrtc-bridge] released {leases} leases after bridge disconnect");
            }
            return Err(err);
        }
    });

    let mut video_rx = None;
    let mut audio_rx = None;
    loop {
        tokio::select! {
            Ok(()) = watched.changed() => {
                let on = *watched.borrow_and_update();
                if on && video_rx.is_none() {
                    // Subscribe first: the encoder feeds nobody but its receivers.
                    video_rx = Some(enc.tx.subscribe());
                    audio_rx = audio.as_ref().map(|a| a.tx.subscribe());
                    enc.request_keyframe();
                } else if !on {
                    video_rx = None;
                    audio_rx = None;
                }
            },
            video = recv(&mut video_rx) => match video {
                Ok(au) => {
                    let record_len = u32::try_from(6usize.saturating_add(au.data.len()))?;
                    write.write_all(&record_len.to_le_bytes()).await?;
                    write.write_all(b"V").await?;
                    write.write_all(&au.capture_ts_us.to_le_bytes()).await?;
                    write.write_all(&[u8::from(au.is_key)]).await?;
                    write.write_all(au.data.as_slice()).await?;
                }
                Err(broadcast::error::RecvError::Lagged(n)) => {
                    eprintln!("[webrtc-bridge] video feed lagged by {n}; requesting keyframe");
                    enc.request_keyframe();
                }
                Err(broadcast::error::RecvError::Closed) => break,
            },
            packet = recv(&mut audio_rx) => match packet {
                Ok(packet) => {
                    let record_len = u32::try_from(9usize.saturating_add(packet.data.len()))?;
                    write.write_all(&record_len.to_le_bytes()).await?;
                    write.write_all(b"A").await?;
                    write.write_all(&packet.ts_us.to_le_bytes()).await?;
                    write.write_all(&packet.seq.to_le_bytes()).await?;
                    write.write_all(packet.data.as_slice()).await?;
                }
                Err(broadcast::error::RecvError::Lagged(n)) => {
                    eprintln!("[webrtc-bridge] audio feed lagged by {n}");
                }
                Err(broadcast::error::RecvError::Closed) => audio_rx = None,
            },
            commands = &mut key_requests => {
                match commands {
                    Ok(Ok(())) => anyhow::bail!("bridge command stream ended"),
                    Ok(Err(err)) => return Err(err.into()),
                    Err(err) => return Err(err.into()),
                }
            },
        }
    }
    key_requests.abort();
    Ok(())
}

/// The next item, or never while nobody watches.
async fn recv<T: Clone>(
    rx: &mut Option<broadcast::Receiver<T>>,
) -> Result<T, broadcast::error::RecvError> {
    match rx {
        Some(rx) => rx.recv().await,
        None => std::future::pending().await,
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::encode::EncodeParams;

    async fn viewers(enc: &EncoderOut, wanted: usize) -> bool {
        for _ in 0..200 {
            if enc.tx.receiver_count() == wanted {
                return true;
            }
            tokio::time::sleep(Duration::from_millis(5)).await;
        }
        false
    }

    /// A feed that is merely connected is no viewer: the encoder must rest.
    #[tokio::test]
    async fn listens_only_under_a_lease() {
        let (tx, rx) = broadcast::channel(4);
        drop(rx);
        let enc = Arc::new(EncoderOut::new(tx, 30, 2500, &EncodeParams::default()));
        let (ours, mut bridge) = UnixStream::pair().unwrap();
        let feed = tokio::spawn(relay(ours, "c64", enc.clone(), None, None));
        let mut hello = [0u8; 11];
        bridge.read_exact(&mut hello).await.unwrap();
        bridge.write_all(b"K").await.unwrap();
        tokio::time::sleep(Duration::from_millis(50)).await;
        assert_eq!(enc.tx.receiver_count(), 0);

        bridge.write_all(b"SS").await.unwrap();
        assert!(viewers(&enc, 1).await);
        bridge.write_all(b"E").await.unwrap();
        tokio::time::sleep(Duration::from_millis(50)).await;
        assert_eq!(enc.tx.receiver_count(), 1, "one of the two still watches");
        bridge.write_all(b"E").await.unwrap();
        assert!(viewers(&enc, 0).await);
        feed.abort();
    }
}
