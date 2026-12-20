// hpm477-touch-proof.mjs — the HP M477 panel through the REAL streamhost daemon,
// and a touch through the printer's front end changing it.
//
// The printer's panel is an ordinary QEMU console captured by streamhost; its
// touch input does not go through the stream yet (no absolute-pointer handler in
// the panel model, emulator request E3) but through the front end's
// POST /api/touch. So the proof has two halves on two paths, and this probe
// checks they meet: it decodes the daemon's H.264 over WebTransport (the same
// framing as direct-stream-proof.mjs — catalog-free, for a rig), saves the
// frame, runs a TOUCH COMMAND (any shell command; normally `ssh lab curl -X POST
// 127.0.0.1:<ui-port>/api/touch ...`), and polls the decoded stream until the
// picture changes. It reports the touch-to-frame latency measured in the
// browser, which is what a visitor waits.
//
// Usage (CT950, playwright resolved from ~/e2e/node_modules):
//   node hpm477-touch-proof.mjs <signaling.json> <out-prefix> ['<touch command>'] [timeout-s]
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
  const st = { frames: 0, decodeError: '', lastFrameAt: 0 };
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
  window.__p = {
    st, wt, keyWriter,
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
const before = await page.evaluate(() => {
  const s = window.__p.snap();
  window.__p.before = s.sample;
  return { nonBlackPct: s.nonBlackPct, frames: s.frames, png: s.png, w: s.w, h: s.h };
});
fs.writeFileSync(`${outPrefix}-before.png`, Buffer.from(before.png, 'base64'));
const result = { ...connected, before: { nonBlackPct: before.nonBlackPct, frames: before.frames } };

if (touchCmd) {
  const t0 = await page.evaluate(() => performance.now());
  const out = execSync(touchCmd, { encoding: 'utf8', timeout: 30000 });
  const t1 = await page.evaluate(() => performance.now());
  result.touch = { cmd: touchCmd, reply: out.trim().slice(0, 300), cmdMs: Math.round(t1 - t0) };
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
process.exit(before.nonBlackPct > 0.05 && (!touchCmd || result.after.touchToFrameMs !== null) ? 0 : 1);
