// The machines' own printers in a room, each heard from where it stands while its paper moves.
import type { PrinterSound } from '../hall/machinePrinters';
import { heardFrom } from '../hall/roomSound';
import { goesOn, loadSound } from './kits';

const LOOK_MS = 100;
/** So long most of a change takes when one walks past. */
const GLIDE_S = 0.1;
const STOP_S = 0.08;
/** Beside the machines' own sound, which it must not drown. */
const LEVEL = 0.6;

/** Where a printer is that prints now; null when it is at rest. */
export type Printing = (station: string) => { far: number; right: number } | null;

class Printer {
  private gain: GainNode;
  private panner: StereoPannerNode;
  private into: AudioNode;
  private works = false;
  private playing: { source: AudioBufferSourceNode; level: GainNode } | null = null;

  constructor(private ctx: AudioContext, private sound: PrinterSound) {
    [this.gain, this.panner] = [ctx.createGain(), ctx.createStereoPanner()];
    this.gain.gain.value = 0;
    this.gain.connect(this.panner).connect(ctx.destination);
    this.into = this.gain;
    if (!sound.lid) return;
    const cover = ctx.createBiquadFilter();
    cover.type = 'lowpass';
    cover.frequency.value = sound.lid;
    cover.connect(this.gain);
    this.into = cover;
  }

  look(at: ReturnType<Printing>) {
    const { ctx, sound } = this;
    // What runs down after the last sheet stays where it was heard.
    if (at) {
      const { level, side } = heardFrom(at);
      const loud = level * LEVEL * (sound.level ?? 1);
      if (this.playing) {
        this.gain.gain.setTargetAtTime(loud, ctx.currentTime, GLIDE_S);
        this.panner.pan.setTargetAtTime(side, ctx.currentTime, GLIDE_S);
      } else {
        this.gain.gain.setValueAtTime(loud, ctx.currentTime);
        this.panner.pan.setValueAtTime(side, ctx.currentTime);
      }
    }
    if (Boolean(at) === this.works) return;
    this.works = Boolean(at);
    if (!this.works) {
      if (goesOn(sound.kit)) this.stop();
      return;
    }
    loadSound(ctx, sound.kit).then((buffer) => {
      // It may be through before its recording has come.
      if (ctx.state !== 'closed' && (this.works || !goesOn(sound.kit))) this.play(buffer);
    }, () => { /* silent this time */ });
  }

  private play(buffer: AudioBuffer) {
    this.stop();
    const { ctx, sound } = this;
    const [source, level] = [ctx.createBufferSource(), ctx.createGain()];
    Object.assign(source, { buffer, loop: goesOn(sound.kit) });
    source.playbackRate.value = sound.rate ?? 1;
    source.connect(level).connect(this.into);
    source.start();
    const playing = { source, level };
    source.onended = () => { if (this.playing === playing) this.playing = null; };
    this.playing = playing;
  }

  private stop() {
    if (!this.playing) return;
    const { source, level } = this.playing;
    const now = this.ctx.currentTime;
    level.gain.setValueAtTime(1, now);
    level.gain.linearRampToValueAtTime(0, now + STOP_S);
    source.stop(now + STOP_S);
    this.playing = null;
  }
}

export class RoomPrinters {
  private ctx: AudioContext | null = null;
  private printers = new Map<string, Printer>();
  private looking = 0;

  constructor(private here: { station: string; sound: PrinterSound }[], private printing: Printing) {}

  /** Browsers start sound only once something was pressed, and Safari only while it is. */
  press() {
    if (!this.ctx) {
      this.ctx = new AudioContext({ latencyHint: 'interactive' });
      this.looking = window.setInterval(() => this.look(), LOOK_MS);
    }
    if (this.ctx.state !== 'running') void this.ctx.resume().catch(() => { /* not yet */ });
  }

  private look() {
    const { ctx } = this;
    if (ctx?.state !== 'running') return;
    for (const { station, sound } of this.here) {
      const at = this.printing(station);
      if (at && !this.printers.has(station)) this.printers.set(station, new Printer(ctx, sound));
      this.printers.get(station)?.look(at);
    }
  }

  end() {
    window.clearInterval(this.looking);
    this.printers.clear();
    void this.ctx?.close();
    this.ctx = null;
  }
}
