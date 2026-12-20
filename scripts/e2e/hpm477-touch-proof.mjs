// hpm477-touch-proof.mjs — the HP M477 panel through the REAL streamhost daemon,
// and a touch changing it.
//
// The printer's panel is an ordinary QEMU console captured by streamhost. This
// probe decodes the daemon's H.264 over WebTransport (the same framing as
// direct-stream-proof.mjs — catalog-free, for a rig), saves the frame, touches
// the panel, and polls the decoded stream until the picture changes. It reports
// the touch-to-frame latency measured in the browser, which is what a visitor
// waits. Two ways to touch:
//   - STREAM_TAP=x,y (env): a tap through the STREAM's own pointer — one press
//     and one release record (button 0, carrying the point) on the reliable
//     button stream, as the SPA sends them; STREAM_TAP=x,y,x2,y2 is a drag (12
//     datagram moves 30 ms apart between them); the daemon's dbus-abs backend makes
//     them Mouse.SetAbsPosition/Press/Release on the panel (emulator patch 0139,
//     -global hp-neptune-panel.abs-input=on);
//   - '<touch command>': any shell command (e.g. `ssh lab curl -X POST
//     127.0.0.1:<ui-port>/api/touch ...`, the hardware plane).
// IDLE_S=n (env) first measures n seconds of the idle stream: frames/s and
// bytes/s of video (with -global hp-neptune-lcd.dirty-rows=on an idle panel
// should send next to nothing).
//
// Usage (CT950, playwright resolved from ~/e2e/node_modules):
//   [STREAM_TAP=x,y] [IDLE_S=n] node hpm477-touch-proof.mjs <signaling.json> <out-prefix> ['<touch command>'] [timeout-s]
import { chromium } from 'playwright';
import { execSync } from 'node:child_process';
import fs from 'node:fs';

const [signalPath, outPrefix, touchCmd = '', timeoutArg = '15'] = process.argv.slice(2);
if (!signalPath || !outPrefix) {
  console.error("usage: hpm477-touch-proof.mjs <signaling.json> <out-prefix> ['<touch command>'] [timeout-s]");
  process.exit(2);
}
const sig = JSON.parse(fs.readFileSync(signalPath, 'utf8'));
const browser = await chromium.launch({
  headless: true, channel: 'chrome', args: ['--no-sandbox', '--ignore-certificate-errors'],
});
const page = await browser.newPage({ ignoreHTTPSErrors: true });
await page.goto(process.env.GALLERY_URL || 'https://192.0.2.10:8443/', {
  waitUntil: 'domcontentloaded', timeout: 30000,
});

const connected = await page.evaluate(async (sig) => {
  const delay = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
  const hash = Uint8Array.from(atob(sig.certHashB64), (c) => c.charCodeAt(0));
  const url = sig.url || `https://${sig.host}:${sig.udpPort}${sig.path || '/wt'}`;
  const canvas = document.createElement('canvas');
  const ctx = canvas.getContext('2d', { willReadFrequently: true });
  const st = { frames: 0, bytes: 0, decodeError: '', lastFrameAt: 0 };
  let configured = false;
  const decoder = new VideoDecoder({
    output(frame) {
      if (canvas.width !== frame.displayWidth || canvas.height !== frame.displayHeight) {
        canvas.width = frame.displayWidth; canvas.height = frame.displayHeight;
      }
      ctx.drawImage(frame, 0, 0);
      st.frames++;
      st.lastFrameAt = performance.now();
      frame.close();
    },
    error(error) { st.decodeError = String(error); },
  });
  const readAll = async (stream) => {
    const reader = stream.getReader();
    const chunks = []; let length = 0;
    for (;;) {
      const { value, done } = await reader.read();
      if (done) break;
      if (value?.length) { chunks.push(value); length += value.length; }
    }
    const out = new Uint8Array(length); let offset = 0;
    for (const chunk of chunks) { out.set(chunk, offset); offset += chunk.length; }
    return out;
  };
  const wt = new WebTransport(url, { serverCertificateHashes: [{ algorithm: 'sha-256', value: hash.buffer }] });
  const incoming = wt.incomingUnidirectionalStreams.getReader();
  (async () => {
    for (;;) {
      const { value, done } = await incoming.read();
      if (done) return;
      void (async () => {
        const buf = await readAll(value);
        if (buf.length < 11 || buf[0] !== 1) return;
        st.bytes += buf.length;
        const dv = new DataView(buf.buffer, buf.byteOffset + 1, 9);
        const isKey = dv.getUint8(4) === 1;
        const timestamp = dv.getUint32(5, true);
        if (isKey && !configured) {
          decoder.configure({ codec: sig.video?.codec || 'avc1.640028', optimizeForLatency: true });
          configured = true;
        }
        if (!configured) return;
        decoder.decode(new EncodedVideoChunk({ type: isKey ? 'key' : 'delta', timestamp, data: buf.subarray(10) }));
      })();
    }
  })();
  await wt.ready;
  // The daemon starts a session's video on its first input stream (as direct-stream-proof does).
  const keyStream = await wt.createUnidirectionalStream();
  const keyWriter = keyStream.getWriter();
  await keyWriter.write(new Uint8Array([1]));
  const deadline = performance.now() + 30000;
  while (st.frames < 2 && !st.decodeError && performance.now() < deadline) await delay(50);
  let buttons = null;
  let cseq = 1;
  window.__p = {
    st, wt, keyWriter,
    // One tap as the SPA sends it: button records (type 2, button 0) that carry
    // their point, on the per-type BUTTON class stream (tag 2), each framed u16 len.
    // `moves`: points of a drag, as datagram moves (type 1) 30 ms apart while pressed.
    async tap(x, y, moves = []) {
      const dgram = wt.datagrams.writable.getWriter();
      const move = (mx, my) => {
        const b = new Uint8Array(9); const dv = new DataView(b.buffer);
        b[0] = 1; dv.setUint16(1, mx, true); dv.setUint16(3, my, true); dv.setUint32(5, cseq++, true);
        return b;
      };
      if (!buttons) {
        buttons = (await wt.createUnidirectionalStream()).getWriter();
        await buttons.write(new Uint8Array([2]));
      }
      const rec = (down, x, y) => {
        const b = new Uint8Array(13); const dv = new DataView(b.buffer);
        dv.setUint16(0, 11, true); b[2] = 2; b[3] = 0; b[4] = down ? 1 : 0;
        dv.setUint16(5, x, true); dv.setUint16(7, y, true); dv.setUint32(9, cseq++, true);
        return b;
      };
      await buttons.write(rec(true, x, y));
      for (const [mx, my] of moves) {
        await delay(30);
        await dgram.write(move(mx, my));
      }
      if (moves.length) await delay(30);
      const [ex, ey] = moves.length ? moves[moves.length - 1] : [x, y];
      await buttons.write(rec(false, ex, ey));
      dgram.releaseLock();
    },
    snap() {
      const image = ctx.getImageData(0, 0, canvas.width, canvas.height).data;
      const sample = [];
      let nonBlack = 0;
      for (let y = 0; y < canvas.height; y += 2) {
        for (let x = 0; x < canvas.width; x += 2) {
          const i = (y * canvas.width + x) * 4;
          const v = (image[i] + image[i + 1] + image[i + 2]) / 3;
          sample.push(v);
          if (v > 12) nonBlack++;
        }
      }
      return { sample, nonBlackPct: 100 * nonBlack / sample.length, frames: st.frames,
        png: canvas.toDataURL('image/png').split(',')[1], w: canvas.width, h: canvas.height };
    },
  };
  return { url, frames: st.frames, decodeError: st.decodeError, w: canvas.width, h: canvas.height };
}, sig);
if (connected.frames < 1) {
  console.log(JSON.stringify(connected));
  await browser.close();
  process.exit(1);
}
await page.waitForTimeout(500);
const idleS = Number(process.env.IDLE_S || 0);
let idle = null;
if (idleS > 0) {
  const a = await page.evaluate(() => ({ f: window.__p.st.frames, b: window.__p.st.bytes, t: performance.now() }));
  await page.waitForTimeout(idleS * 1000);
  const b = await page.evaluate(() => ({ f: window.__p.st.frames, b: window.__p.st.bytes, t: performance.now() }));
  const s = (b.t - a.t) / 1000;
  idle = { seconds: +s.toFixed(1), fps: +((b.f - a.f) / s).toFixed(2), bytesPerS: Math.round((b.b - a.b) / s) };
}
const before = await page.evaluate(() => {
  const s = window.__p.snap();
  window.__p.before = s.sample;
  return { nonBlackPct: s.nonBlackPct, frames: s.frames, png: s.png, w: s.w, h: s.h };
});
fs.writeFileSync(`${outPrefix}-before.png`, Buffer.from(before.png, 'base64'));
const result = { ...connected, idle, before: { nonBlackPct: before.nonBlackPct, frames: before.frames } };
// STREAM_TAP=x,y is a tap; STREAM_TAP=x,y,x2,y2 a drag from the first point to the second (12 moves).
const streamTap = process.env.STREAM_TAP ? process.env.STREAM_TAP.split(',').map(Number) : null;
const touching = !!touchCmd || !!streamTap;

if (touching) {
  const t0 = await page.evaluate(() => performance.now());
  if (streamTap) {
    await page.evaluate(([x, y, x2, y2]) => {
      const moves = x2 == null ? [] : Array.from({ length: 12 }, (_, i) =>
        [Math.round(x + (x2 - x) * (i + 1) / 12), Math.round(y + (y2 - y) * (i + 1) / 12)]);
      return window.__p.tap(x, y, moves);
    }, streamTap);
    result.touch = { stream: streamTap };
  } else {
    const out = execSync(touchCmd, { encoding: 'utf8', timeout: 30000 });
    const t1 = await page.evaluate(() => performance.now());
    result.touch = { cmd: touchCmd, reply: out.trim().slice(0, 300), cmdMs: Math.round(t1 - t0) };
  }
  const after = await page.evaluate(async ({ t0, timeoutS }) => {
    const delay = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
    const deadline = performance.now() + timeoutS * 1000;
    let changed = 0; let s;
    let changedAt = null;
    while (performance.now() < deadline) {
      s = window.__p.snap();
      changed = s.sample.reduce((n, v, i) => n + (Math.abs(v - window.__p.before[i]) > 15 ? 1 : 0), 0);
      if (changed >= 20 && changedAt === null) changedAt = performance.now();
      // settle: keep polling 1.5 s after the first change so the PNG shows the finished redraw
      if (changedAt !== null && performance.now() - changedAt > 1500) break;
      await delay(40);
    }
    return { changed, frames: s.frames, png: s.png,
      touchToFrameMs: changedAt === null ? null : Math.round(changedAt - t0) };
  }, { t0, timeoutS: Number(timeoutArg) });
  fs.writeFileSync(`${outPrefix}-after.png`, Buffer.from(after.png, 'base64'));
  result.after = { changedSamples: after.changed, frames: after.frames, touchToFrameMs: after.touchToFrameMs };
}
await page.evaluate(() => { try { window.__p.wt.close(); } catch { /* teardown */ } });
console.log(JSON.stringify(result, null, 2));
await browser.close();
process.exit(before.nonBlackPct > 0.05 && (!touching || result.after.touchToFrameMs !== null) ? 0 : 1);
