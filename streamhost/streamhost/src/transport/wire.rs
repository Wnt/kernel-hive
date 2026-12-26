// HOW A RECORD LEAVES FOR THE CLIENT: a stream of its own, or one stream for all.
//
// Normally every record (picture, sound packet, parameters) has its own stream, so
// a lost packet holds up only itself. Safari cannot take that for long: it stops
// extending the CONNECTION's receive window at 16 MiB when the data came in many
// streams, and everything the server opens after that waits for ever, while moves
// and pings go on (WebKit bug 317084, moved to an Apple framework with no fix).
// Measured here on win311: 15.1-15.3 MiB of video sent, four stalls out of four. One long stream does
// not have the fault, so a WebKit client asks for that with `streams=one` in the
// session path, and gets
//
//     [KIND_ONE | len u32 LE | record | len u32 LE | record | ...]
//
// where a record is exactly what its own stream would have carried.

use std::sync::atomic::{AtomicU64, Ordering};
use std::sync::Arc;

use anyhow::Result;
use tokio::sync::Mutex;
use wtransport::{Connection, SendStream};

const KIND_ONE: u8 = 5;

pub(super) struct Wire {
    conn: Arc<Connection>,
    one: Option<Mutex<Option<SendStream>>>,
    bytes: AtomicU64,
}

impl Wire {
    pub(super) fn new(conn: Arc<Connection>, path: &str) -> Arc<Self> {
        Arc::new(Self {
            conn,
            one: wants_one(path).then(Mutex::default),
            bytes: AtomicU64::new(0),
        })
    }

    pub(super) async fn send(&self, record: &[u8]) -> Result<()> {
        match &self.one {
            None => {
                let mut stream = self.conn.open_uni().await?.await?;
                stream.write_all(record).await?;
                stream.finish().await?;
            }
            Some(one) => {
                // Held across the write: records never interleave.
                let mut one = one.lock().await;
                if one.is_none() {
                    let mut stream = self.conn.open_uni().await?.await?;
                    stream.write_all(&[KIND_ONE]).await?;
                    *one = Some(stream);
                }
                if let Some(stream) = one.as_mut() {
                    stream.write_all(&framed(record)).await?;
                }
            }
        }
        self.bytes.fetch_add(record.len() as u64, Ordering::Relaxed);
        Ok(())
    }

    pub(super) async fn closed(&self) {
        self.conn.closed().await;
    }

    /// For SESSION_ENDED: which way the records went and how much they were.
    pub(super) fn describe(&self) -> String {
        let way = if self.one.is_some() { "one" } else { "many" };
        format!("streams={way} bytes={}", self.bytes.load(Ordering::Relaxed))
    }
}

fn framed(record: &[u8]) -> Vec<u8> {
    let mut out = Vec::with_capacity(4 + record.len());
    out.extend_from_slice(&(record.len() as u32).to_le_bytes());
    out.extend_from_slice(record);
    out
}

fn wants_one(path: &str) -> bool {
    path.split_once('?')
        .is_some_and(|(_, query)| query.split('&').any(|pair| pair == "streams=one"))
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::time::Duration;
    use wtransport::{ClientConfig, Endpoint, Identity, ServerConfig};

    #[test]
    fn only_the_query_asks_for_one_stream() {
        assert!(wants_one("/wt/a.b.c?streams=one"));
        assert!(wants_one("/wt/a.b.c?traceparent=00-1-2-01&streams=one"));
        for path in [
            "/wt/a.b.c",
            "/wt/streams=one",
            "/wt/a?streams=many",
            "/wt/a?xstreams=one",
        ] {
            assert!(!wants_one(path), "{path}");
        }
    }

    /// Two records over a real QUIC session; returns what each stream carried.
    async fn carried(path: &str, streams: usize) -> Vec<Vec<u8>> {
        let bundle = crate::cert::generate().unwrap();
        let hash = bundle.identity.certificate_chain().as_slice()[0].hash();
        let identity: Identity = bundle.identity;
        let config = ServerConfig::builder()
            .with_bind_address("127.0.0.1:0".parse().unwrap())
            .with_identity(identity)
            .build();
        let server = Endpoint::server(config).unwrap();
        let port = server.local_addr().unwrap().port();
        let serving = tokio::spawn(async move {
            let request = server.accept().await.await.unwrap();
            let path = request.path().to_string();
            let conn = Arc::new(request.accept().await.unwrap());
            let wire = Wire::new(conn.clone(), &path);
            wire.send(&[1, 10, 11]).await.unwrap();
            wire.send(&[3, 2]).await.unwrap();
            assert!(wire.describe().ends_with("bytes=5"));
            drop(wire);
            conn.closed().await;
        });
        let client = Endpoint::client(
            ClientConfig::builder()
                .with_bind_address("127.0.0.1:0".parse().unwrap())
                .with_server_certificate_hashes([hash])
                .build(),
        )
        .unwrap();
        let conn = client
            .connect(format!("https://127.0.0.1:{port}{path}"))
            .await
            .unwrap();
        let mut out = Vec::new();
        for _ in 0..streams {
            let mut stream = conn.accept_uni().await.unwrap();
            let mut got = Vec::new();
            let mut buf = [0u8; 64];
            while let Ok(Some(n)) = stream.read(&mut buf).await {
                got.extend_from_slice(&buf[..n]);
            }
            out.push(got);
        }
        drop(conn);
        serving.abort();
        out.sort();
        out
    }

    #[tokio::test]
    async fn records_go_as_the_client_asked() {
        let both = async {
            assert_eq!(carried("/wt/x", 2).await, vec![vec![1, 10, 11], vec![3, 2]]);
            assert_eq!(
                carried("/wt/x?streams=one", 1).await,
                vec![vec![KIND_ONE, 3, 0, 0, 0, 1, 10, 11, 2, 0, 0, 0, 3, 2]]
            );
        };
        tokio::time::timeout(Duration::from_secs(10), both)
            .await
            .expect("a record never arrived");
    }
}
