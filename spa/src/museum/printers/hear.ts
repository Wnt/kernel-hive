// The machines' own printers in a room, each heard from where it stands while its paper moves.
import type { PrinterSound } from '../hall/machinePrinters';
import type { LampWords } from '../../three/streamClient/lamps';
import { goesOn, loadSound } from './kits';
import { Spot, type Whereabouts } from './spot';
import { Typewriter, TYPEWRITERS } from './typewriter';

const LOOK_MS = 100;
const STOP_S = 0.08;

/** Where a printer is that prints now; null when it is at rest. */
export type Printing = (station: string) => Whereabouts | null;

class Printer {
  private spot: Spot;
  private works = false;
  private playing: { source: AudioBufferSourceNode; level: GainNode } | null = null;

  constructor(private ctx: AudioContext, private sound: PrinterSound) { this.spot = new Spot(ctx, sound); }

  look(at: ReturnType<Printing>) {
    const { ctx, sound } = this;
    // What runs down after the last sheet stays where it was heard.
    if (at) this.spot.put(at, this.playing !== null);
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
    source.connect(level).connect(this.spot.into);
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
  private typewriters = new Map<string, Typewriter>();
  private looking = 0;

  constructor(private here: { station: string; sound: PrinterSound }[], private printing: Printing, private standing: Printing) {}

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

  /** What a machine says of itself: some count the strokes of their typewriter. */
  tell(station: string, words: LampWords | null) {
    const { ctx } = this;
    const sound = TYPEWRITERS[station];
    if (!sound || ctx?.state !== 'running') return;
    const typewriter = this.typewriters.get(station) ?? new Typewriter(ctx, sound);
    this.typewriters.set(station, typewriter);
    typewriter.count(words?.bits?.strikes ?? null, this.standing(station));
  }

  end() {
    window.clearInterval(this.looking);
    this.printers.clear();
    this.typewriters.clear();
    void this.ctx?.close();
    this.ctx = null;
  }
}
