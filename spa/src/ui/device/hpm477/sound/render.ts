// hpm477/sound/render — a cue list rendered offline to a WAV (base64), through
// the same synthesiser the page plays live. It is how a proof records what the
// page scheduled without a speaker: window.__khM477Sound.render(trace).
import type { ScheduledCue } from './schedule';
import { PrinterSynth } from './synth';

const RATE = 22050;

/** 16-bit mono PCM WAV of one channel. */
function wavBytes(samples: Float32Array, rate: number): Uint8Array {
  const out = new Uint8Array(44 + samples.length * 2);
  const v = new DataView(out.buffer);
  const str = (at: number, s: string) => { for (let i = 0; i < s.length; i++) v.setUint8(at + i, s.charCodeAt(i)); };
  str(0, 'RIFF'); v.setUint32(4, 36 + samples.length * 2, true); str(8, 'WAVE');
  str(12, 'fmt '); v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, 1, true);
  v.setUint32(24, rate, true); v.setUint32(28, rate * 2, true); v.setUint16(32, 2, true); v.setUint16(34, 16, true);
  str(36, 'data'); v.setUint32(40, samples.length * 2, true);
  for (let i = 0; i < samples.length; i++) {
    v.setInt16(44 + i * 2, Math.round(Math.max(-1, Math.min(1, samples[i])) * 32767), true);
  }
  return out;
}

/** Render the cues (their own times, shifted so the first plays at 0.5 s) at full volume. */
export async function renderCues(cues: ScheduledCue[], seconds?: number): Promise<string> {
  const t0 = cues.length ? Math.min(...cues.map((c) => c.at)) - 0.5 : 0;
  const len = seconds ?? (cues.length ? Math.max(...cues.map((c) => c.at)) - t0 + 9 : 1);
  const ctx = new OfflineAudioContext(1, Math.ceil(len * RATE), RATE);
  const synth = new PrinterSynth(ctx);
  synth.setVolume(1, 0);
  for (const c of cues) synth.play(c.cue, c.at - t0);
  const buf = await ctx.startRendering();
  const bytes = wavBytes(buf.getChannelData(0), RATE);
  let bin = '';
  for (let i = 0; i < bytes.length; i += 0x8000) bin += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
  return btoa(bin);
}
