// ============================================================================
//  hpm477/sound/synth — the printer's sounds, synthesised (no recordings)
//  ---------------------------------------------------------------------------
//  Every sound is made here from filtered noise, oscillators and envelopes on
//  any BaseAudioContext: the page's AudioContext, or an OfflineAudioContext
//  that renders the same cue list to a buffer (the proof's WAV). Levels are
//  kept low and dark: a laser printer across the room, not a cartoon.
//
//  Continuous voices (one each): the main motor/fuser drive, the polygon
//  motor, the fan, the scanner carriage. Everything else is a one-shot.
// ============================================================================

import type { Cue } from './schedule';

type Ctx = BaseAudioContext;
type Voice = { stop: (at: number) => void };

/** The fan sits under the motors: air you notice when the motors stop. */
const FAN = 0.05;

/** Two seconds of white noise from a fixed seed: renders are repeatable. */
function noiseBuffer(ctx: Ctx): AudioBuffer {
  const n = Math.floor(ctx.sampleRate * 2);
  const buf = ctx.createBuffer(1, n, ctx.sampleRate);
  const d = buf.getChannelData(0);
  let s = 0x2545f491;
  for (let i = 0; i < n; i++) {
    s ^= s << 13; s ^= s >>> 17; s ^= s << 5;
    d[i] = ((s >>> 0) / 0xffffffff) * 2 - 1;
  }
  return buf;
}

export class PrinterSynth {
  readonly out: GainNode;
  private noise: AudioBuffer;
  private voices = new Map<string, Voice>();
  private offset = 0;

  constructor(private ctx: Ctx, dest: AudioNode = ctx.destination) {
    const comp = ctx.createDynamicsCompressor();
    comp.threshold.value = -12;
    comp.ratio.value = 4;
    this.out = ctx.createGain();
    this.out.connect(comp).connect(dest);
    this.noise = noiseBuffer(ctx);
  }

  setVolume(v: number, at = this.ctx.currentTime) {
    this.out.gain.setTargetAtTime(Math.max(0, Math.min(1, v)), at, 0.05);
  }

  /** Cut every running voice now (the page was hidden or the sound turned off). */
  silence(at = this.ctx.currentTime) {
    for (const v of this.voices.values()) v.stop(at);
    this.voices.clear();
  }

  play(cue: Cue, at: number) {
    const t = Math.max(at, this.ctx.currentTime);
    switch (cue) {
      case 'motor-start': return this.voice('motor', () => this.motor(t));
      case 'polygon-start': return this.voice('polygon', () => this.polygon(t));
      case 'fan-start': return this.voice('fan', () => this.fan(t));
      case 'carriage-start': return this.voice('carriage', () => this.carriage(t));
      case 'motor-stop': return this.end('motor', t);
      case 'polygon-stop': return this.end('polygon', t);
      case 'fan-stop': return this.end('fan', t);
      case 'carriage-stop': this.end('carriage', t); return this.carriageReturn(t);
      case 'relay': return this.click(t, 2600, 0.12, 0.006);
      case 'pick': return this.pick(t);
      case 'register': this.click(t, 3200, 0.06, 0.005); return this.thud(t, 230, 0.03, 0.035);
      case 'duplex': return this.whirr(t, 900, 0.07, 0.8);
      case 'deliver': return this.deliver(t);
      case 'jam-stop': this.thud(t, 70, 0.32, 0.16); return this.burst(t, 900, 'lowpass', 0.14, 0.05);
      case 'door-open': this.click(t, 2800, 0.2, 0.008); return this.thud(t + 0.22, 85, 0.2, 0.12);
      case 'door-close': this.thud(t, 65, 0.32, 0.14); return this.click(t + 0.05, 2400, 0.2, 0.008);
      case 'tray-out': this.whirr(t, 650, 0.09, 0.55); return this.thud(t + 0.55, 95, 0.2, 0.1);
      case 'tray-in': this.whirr(t, 600, 0.09, 0.45); return this.thud(t + 0.45, 75, 0.3, 0.12);
      case 'adf-feed': return this.adfFeed(t);
      case 'adf-load': return this.burst(t, 3500, 'highpass', 0.05, 0.25);
    }
  }

  // ---- voices -----------------------------------------------------------------------------
  private voice(name: string, make: () => Voice) {
    if (!this.voices.has(name)) this.voices.set(name, make());
  }

  private end(name: string, at: number) {
    this.voices.get(name)?.stop(at);
    this.voices.delete(name);
  }

  private src(at: number): AudioBufferSourceNode {
    const s = this.ctx.createBufferSource();
    s.buffer = this.noise;
    s.loop = true;
    this.offset = (this.offset + 0.37) % 1.5;  // a different stretch of the noise per voice, repeatably
    s.loopStart = this.offset;
    s.start(at, s.loopStart);
    return s;
  }

  private filter(type: BiquadFilterType, f: number, q = 0.7): BiquadFilterNode {
    const b = this.ctx.createBiquadFilter();
    b.type = type;
    b.frequency.value = f;
    b.Q.value = q;
    return b;
  }

  private gain(at: number, v = 0): GainNode {
    const g = this.ctx.createGain();
    g.gain.setValueAtTime(v, at);
    g.connect(this.out);
    return g;
  }

  private osc(type: OscillatorType, f: number, at: number): OscillatorNode {
    const o = this.ctx.createOscillator();
    o.type = type;
    o.frequency.setValueAtTime(f, at);
    o.start(at);
    return o;
  }

  /** Main motor, gear train and fuser drive: a low rumble, a hum and a faint gear whine. */
  private motor(at: number): Voice {
    const g = this.gain(at);
    g.gain.linearRampToValueAtTime(1, at + 0.7);
    const rumble = this.src(at);
    const rg = this.ctx.createGain();
    rg.gain.value = 0.2;
    rumble.connect(this.filter('bandpass', 140, 1.2)).connect(rg).connect(g);
    const hum = this.osc('triangle', 60, at);
    hum.frequency.exponentialRampToValueAtTime(100, at + 0.8);
    const hg = this.ctx.createGain();
    hg.gain.value = 0.06;
    hum.connect(this.filter('lowpass', 400)).connect(hg).connect(g);
    const whine = this.osc('sine', 280, at);
    whine.frequency.exponentialRampToValueAtTime(640, at + 0.8);
    const wg = this.ctx.createGain();
    wg.gain.value = 0.01;
    whine.connect(wg).connect(g);
    return {
      stop: (t) => {
        const end = Math.max(t, this.ctx.currentTime);
        g.gain.cancelScheduledValues(end);
        g.gain.setValueAtTime(1, end);
        g.gain.linearRampToValueAtTime(0, end + 1.4);
        hum.frequency.cancelScheduledValues(end);
        hum.frequency.setValueAtTime(100, end);
        hum.frequency.exponentialRampToValueAtTime(40, end + 1.4);
        whine.frequency.cancelScheduledValues(end);
        whine.frequency.setValueAtTime(640, end);
        whine.frequency.exponentialRampToValueAtTime(200, end + 1.4);
        for (const n of [rumble, hum, whine]) n.stop(end + 1.5);
      },
    };
  }

  /** The polygon mirror of the laser scanner: a thin whine that climbs as it spins up. */
  private polygon(at: number): Voice {
    const g = this.gain(at);
    g.gain.linearRampToValueAtTime(0.006, at + 1.5);
    const a = this.osc('sine', 300, at);
    a.frequency.exponentialRampToValueAtTime(1960, at + 2.5);
    const b = this.osc('sine', 600, at);
    b.frequency.exponentialRampToValueAtTime(3920, at + 2.5);
    const bg = this.ctx.createGain();
    bg.gain.value = 0.3;
    a.connect(g);
    b.connect(bg).connect(g);
    return {
      stop: (t) => {
        const end = Math.max(t, this.ctx.currentTime);
        for (const [o, f] of [[a, 1960], [b, 3920]] as const) {
          o.frequency.cancelScheduledValues(end);
          o.frequency.setValueAtTime(f, end);
          o.frequency.exponentialRampToValueAtTime(f / 6, end + 4);
          o.stop(end + 4.1);
        }
        g.gain.cancelScheduledValues(end);
        g.gain.setValueAtTime(0.006, end);
        g.gain.linearRampToValueAtTime(0, end + 4);
      },
    };
  }

  /** The cooling fan: soft broadband air that darkens as it runs down. */
  private fan(at: number): Voice {
    const g = this.gain(at);
    g.gain.linearRampToValueAtTime(FAN, at + 1.5);
    const lp = this.filter('lowpass', 500);
    lp.frequency.linearRampToValueAtTime(900, at + 1.5);
    const n = this.src(at);
    n.connect(this.filter('highpass', 120)).connect(this.filter('lowpass', 1400)).connect(lp).connect(g);
    return {
      stop: (t) => {
        const end = Math.max(t, this.ctx.currentTime);
        g.gain.cancelScheduledValues(end);
        g.gain.setValueAtTime(FAN, end);
        g.gain.linearRampToValueAtTime(0, end + 7);
        lp.frequency.cancelScheduledValues(end);
        lp.frequency.setValueAtTime(900, end);
        lp.frequency.exponentialRampToValueAtTime(200, end + 7);
        n.stop(end + 7.1);
      },
    };
  }

  /** The flatbed carriage: a stepper's buzz moving slowly under the glass. */
  private carriage(at: number): Voice {
    const g = this.gain(at);
    g.gain.linearRampToValueAtTime(0.035, at + 0.2);
    const o = this.osc('sawtooth', 180, at);
    const lfo = this.osc('square', 45, at);
    const depth = this.ctx.createGain();
    depth.gain.value = 0.4;
    const am = this.ctx.createGain();
    am.gain.value = 0.6;
    lfo.connect(depth).connect(am.gain);
    o.connect(this.filter('bandpass', 600, 4)).connect(am).connect(g);
    return {
      stop: (t) => {
        const end = Math.max(t, this.ctx.currentTime);
        g.gain.cancelScheduledValues(end);
        g.gain.setValueAtTime(0.035, end);
        g.gain.linearRampToValueAtTime(0, end + 0.1);
        o.stop(end + 0.2);
        lfo.stop(end + 0.2);
      },
    };
  }

  // ---- one-shots --------------------------------------------------------------------------
  /** A short band-limited tick: solenoids, clutches, latches. */
  private click(at: number, f: number, v: number, len: number) {
    this.burst(at, f, 'bandpass', v, len, 3);
  }

  private burst(at: number, f: number, type: BiquadFilterType, v: number, len: number, q = 0.7) {
    const g = this.gain(at, v);
    g.gain.exponentialRampToValueAtTime(0.0001, at + len);
    const n = this.src(at);
    n.connect(this.filter(type, f, q)).connect(g);
    n.stop(at + len + 0.02);
  }

  /** A low, damped body knock. */
  private thud(at: number, f: number, v: number, len: number) {
    const g = this.gain(at, v);
    g.gain.exponentialRampToValueAtTime(0.0001, at + len);
    const o = this.osc('sine', f * 1.6, at);
    o.frequency.exponentialRampToValueAtTime(f, at + len * 0.5);
    o.connect(g);
    o.stop(at + len + 0.02);
  }

  /** Rubber rollers on paper. */
  private whirr(at: number, f: number, v: number, len: number) {
    const g = this.gain(at);
    g.gain.linearRampToValueAtTime(v, at + len * 0.2);
    g.gain.linearRampToValueAtTime(0, at + len);
    const n = this.src(at);
    n.connect(this.filter('bandpass', f, 2)).connect(g);
    n.stop(at + len + 0.02);
  }

  /** Pick solenoid clack, then the pick roller drawing the sheet. */
  private pick(at: number) {
    this.click(at, 2400, 0.22, 0.012);
    this.thud(at, 160, 0.12, 0.06);
    this.whirr(at + 0.03, 1100, 0.09, 0.55);
  }

  /** The sheet slides out of the exit rollers and drops onto the stack. */
  private deliver(at: number) {
    this.whirr(at, 3800, 0.08, 0.45);
    this.thud(at + 0.42, 95, 0.18, 0.09);
    this.burst(at + 0.42, 600, 'lowpass', 0.08, 0.03);
  }

  private adfFeed(at: number) {
    this.click(at, 2200, 0.15, 0.01);
    this.whirr(at + 0.02, 1300, 0.08, 0.9);
    const g = this.gain(at);
    g.gain.linearRampToValueAtTime(0.012, at + 0.15);
    g.gain.linearRampToValueAtTime(0, at + 0.9);
    const o = this.osc('sine', 520, at);
    o.connect(g);
    o.stop(at + 0.95);
    this.click(at + 0.9, 3000, 0.08, 0.006);
  }

  /** The carriage runs home faster than it scanned, and stops at the wall. */
  private carriageReturn(at: number) {
    const g = this.gain(at);
    g.gain.linearRampToValueAtTime(0.03, at + 0.1);
    g.gain.linearRampToValueAtTime(0.02, at + 1.1);
    g.gain.linearRampToValueAtTime(0, at + 1.2);
    const o = this.osc('sawtooth', 260, at);
    o.frequency.linearRampToValueAtTime(300, at + 1.1);
    o.connect(this.filter('bandpass', 800, 3)).connect(g);
    o.stop(at + 1.25);
    this.thud(at + 1.2, 110, 0.12, 0.06);
  }
}
