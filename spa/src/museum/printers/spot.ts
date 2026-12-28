import type { PrinterSound } from '../hall/machinePrinters';
import { heardFrom } from '../hall/roomSound';

/** So long most of a change takes when one walks past. */
const GLIDE_S = 0.1;
/** Beside the machines' own sound, which it must not drown. */
const LEVEL = 0.6;

export interface Whereabouts { far: number; right: number }

/** The way from one printer to the ear: its cover, the distance and the side. */
export class Spot {
  readonly into: AudioNode;
  private gain: GainNode;
  private panner: StereoPannerNode;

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

  /** `heard`: it sounds already, and may not jump. */
  put(at: Whereabouts, heard: boolean) {
    const { level, side } = heardFrom(at);
    const now = this.ctx.currentTime;
    const ways: [AudioParam, number][] = [[this.gain.gain, level * LEVEL * (this.sound.level ?? 1)], [this.panner.pan, side]];
    for (const [way, value] of ways) {
      if (heard) way.setTargetAtTime(value, now, GLIDE_S);
      else way.setValueAtTime(value, now);
    }
  }
}
