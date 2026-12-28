// Typewriters whose paper is a part of the machine's picture: the machine counts their strokes among its lamps.
import type { PrinterSound } from '../hall/machinePrinters';
import { loadSound } from './kits';
import { Spot, type Whereabouts } from './spot';

export const TYPEWRITERS: Record<string, PrinterSound | undefined> = {
  pdp1: { kit: 'strokes', level: 2 },
  // The type cylinder of a Teletype, heavier than the bars.
  pdp7: { kit: 'strokes', rate: 0.8, lid: 6000 },
};

/** The machine's count has four bits, and is sent ten times a second. */
const [COUNT, SENT_S] = [16, 0.1];
/** More than a typewriter strikes between two counts: the machine was started anew. */
const MOST = 10;
/** How long each stroke of the recording is; one begins right after the other. */
const STROKE_S = 0.14;

export class Typewriter {
  private spot: Spot;
  private counted: number | null = null;
  private buffer: AudioBuffer | null = null;

  constructor(private ctx: AudioContext, private sound: PrinterSound, private random: () => number = Math.random) {
    this.spot = new Spot(ctx, sound);
    // What is struck before it has come is not heard.
    loadSound(ctx, sound.kit).then((buffer) => { this.buffer = buffer; }, () => { /* silent */ });
  }

  /** `strikes`: how many the machine has counted; null when it tells nothing any more. */
  count(strikes: number | null, at: Whereabouts | null) {
    const { counted, ctx, buffer } = this;
    this.counted = strikes;
    if (strikes === null || counted === null || strikes === counted || !at || !buffer) return;
    const many = (strikes - counted + COUNT) % COUNT;
    if (many > MOST) return;
    this.spot.put(at, false);
    const kinds = Math.max(1, Math.floor(buffer.duration / STROKE_S));
    for (let i = 0; i < many; i += 1) {
      const source = ctx.createBufferSource();
      source.buffer = buffer;
      source.playbackRate.value = this.sound.rate ?? 1;
      source.connect(this.spot.into);
      source.start(ctx.currentTime + (i * SENT_S) / many, Math.floor(this.random() * kinds) * STROKE_S, STROKE_S);
    }
  }
}
