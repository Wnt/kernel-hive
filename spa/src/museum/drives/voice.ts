// One disk drive that is heard: what the machine says it did, played from recordings of a
// real drive (docs/lab/DRIVE-SOUNDS.md). A drive that no one recorded is a relative of it, with its
// own speed of the platters, the head and the arm, in its own case.

import type { Box, Drive } from './machines';

/** Where a recording starts in the sound file of a kit, and how long it is; seconds. */
export type Cut = [from: number, length: number];
export interface Kit {
  source: string;
  /** The motor, or the platters: starting, going on, and coming to rest. */
  start: Cut;
  loop: Cut;
  stop: Cut;
  /** Turns a minute of the hard disk that was recorded. */
  rpm?: number;
  /** How loud the motor is beside the head, where the recording has it too loud. */
  hum?: number;
  /** A head that steps by itself: a recording for each track, or one for all. */
  step?: Cut[];
  /** Seconds between the steps when such a head crosses several tracks. */
  pace?: number;
  /** Whole seeks of a diskette drive, up and down, by the tracks they cross. */
  seek?: { tracks: number[]; up: Cut[]; down: Cut[] };
  /** Seeks of one track, or the shortest of a hard disk. */
  one?: Cut[];
  /** The tray of a CD drive. */
  open?: Cut;
  close?: Cut;
  /** The arm of a hard disk, setting off and landing. */
  go?: Cut;
  land?: Cut;
}

interface Sound { source: AudioBufferSourceNode; level: GainNode; gain: number; end: number }

/** The cylinders that the daemon divides a hard disk into. */
const CYLINDERS = 1024;
/** A hard disk that is asked for more than its arm can do lets the rest go. */
const BEHIND_S = 0.25;
const FADE_S = 0.06;
/** Steps that ring together: how loud each of them is. */
const RINGING = 0.6;
/** Where the arm lands, beside where it set off. */
const LANDING = 0.6;
/** What rings louder is as loud as before on the whole. */
const BODY_LEVEL = 0.7;
const USUAL_SEEK: [number, number] = [5, 15];

type Filter = readonly [type: 'peaking' | 'lowpass', hz: number, gain: number];

type Way = { box: Box | null } & Pick<Drive, 'body' | 'level'>;

/** The way from a drive to the room: its frame rings, the lid of the case dulls it, and the panels ring
 *  along, their second mode higher and weaker. */
export function wayOut(ctx: BaseAudioContext, { box, body, level = 1 }: Way, out: AudioNode): AudioNode {
  const filters: Filter[] = [];
  if (body) filters.push(['peaking', body, 12]);
  if (box) filters.push(['lowpass', box.lid, 0], ['peaking', box.ring, 9], ['peaking', 2.4 * box.ring, 5]);
  const last = ctx.createGain();
  last.gain.value = level * (box?.level ?? 1) * (body ? BODY_LEVEL : 1);
  last.connect(out);
  return filters.reduceRight((next: AudioNode, [type, hz, gain]) => {
    const filter = ctx.createBiquadFilter();
    filter.type = type;
    filter.frequency.value = hz;
    filter.gain.value = gain;
    if (type === 'peaking') filter.Q.value = 2.5;
    filter.connect(next);
    return filter;
  }, last);
}

export class Voice {
  private motor: { start: Sound | null; loop: Sound; from: number } | null = null;
  private head: Sound | null = null;
  private last = -1;
  private busy = 0;

  constructor(
    private ctx: BaseAudioContext,
    private out: AudioNode,
    private buffer: AudioBuffer,
    private kit: Kit,
    private own: Partial<Drive> = {},
    private random: () => number = Math.random,
  ) {}

  /** How much faster than the recorded one this drive turns. */
  private get speed() {
    const { rpm, turn = 1 } = this.own;
    return rpm && this.kit.rpm ? rpm / this.kit.rpm : turn;
  }

  private get pitch() {
    return this.own.head ?? 1;
  }

  private play([from, length]: Cut, at: number, gain = 1, speed = 1): Sound {
    const source = this.ctx.createBufferSource();
    const level = this.ctx.createGain();
    source.buffer = this.buffer;
    source.playbackRate.value = speed;
    level.gain.setValueAtTime(gain, at);
    source.connect(level).connect(this.out);
    source.start(at, from, length);
    return { source, level, gain, end: at + length / speed };
  }

  /** Lets a sound that still goes on give way. */
  private yieldAt(sound: Sound | null, at: number, seconds: number) {
    if (!sound || sound.end <= at) return;
    sound.level.gain.setValueAtTime(sound.gain, at);
    sound.level.gain.linearRampToValueAtTime(0, at + seconds);
    sound.source.stop(at + seconds);
    sound.end = at + seconds;
  }

  private hum(from: number): Sound {
    const [start, length] = this.kit.loop;
    const source = this.ctx.createBufferSource();
    const level = this.ctx.createGain();
    const gain = this.kit.hum ?? 1;
    Object.assign(source, { buffer: this.buffer, loop: true, loopStart: start, loopEnd: start + length });
    source.playbackRate.value = this.speed;
    level.gain.setValueAtTime(0, from);
    level.gain.linearRampToValueAtTime(gain, from + FADE_S);
    source.connect(level).connect(this.out);
    source.start(from, start);
    return { source, level, gain, end: Infinity };
  }

  /** `already`: it was turning when one came. */
  turn(at: number, on: boolean, already = false) {
    const { kit, motor } = this;
    if (on === Boolean(motor)) return;
    if (on) {
      const start = already ? null : this.play(kit.start, at, kit.hum, this.speed);
      const from = already ? at : at + Math.max(0, kit.start[1] / this.speed - FADE_S);
      this.motor = { start, loop: this.hum(from), from };
      return;
    }
    this.motor = null;
    if (at < motor!.from + FADE_S) {
      // Stopped while it still started: there is no hum yet.
      this.yieldAt(motor!.start, at, FADE_S);
      motor!.loop.level.gain.cancelScheduledValues(0);
      motor!.loop.level.gain.setValueAtTime(0, 0);
      motor!.loop.source.stop(Math.max(at, motor!.from));
    } else this.yieldAt(motor!.loop, at, FADE_S);
    this.play(kit.stop, at, kit.hum, this.speed);
  }

  tray(at: number, out: boolean) {
    const cut = this.kit[out ? 'open' : 'close'];
    if (cut && !this.own.trayless) this.play(cut, at, 1, this.pitch);
  }

  /** One of several recordings of the same, and never the one just heard. */
  private oneOf(cuts: Cut[]) {
    let i = Math.floor(this.random() * cuts.length);
    if (i === this.last && cuts.length > 1) i = (i + 1) % cuts.length;
    this.last = i;
    return cuts[i];
  }

  step(at: number, half: number, way: number) {
    const { step, one } = this.kit;
    const cut = step ? step[Math.min(step.length, Math.max(1, (half + way) >> 1)) - 1] : one && this.oneOf(one);
    if (!cut) return;
    this.yieldAt(this.head, at, 0.03);
    this.head = this.play(cut, at, 1, this.pitch);
  }

  seek(at: number, from: number, to: number) {
    const { kit } = this;
    const far = Math.abs(to - from);
    if (!far) return;
    if (kit.go || !(kit.seek || kit.step)) this.arm(at, far / CYLINDERS);
    else if (kit.step) this.steps(at, from, to);
    else if (far > 1 && kit.seek) {
      const { tracks } = kit.seek;
      const nearest = tracks.reduce((best, n, i) => (Math.abs(n - far) < Math.abs(tracks[best] - far) ? i : best), 0);
      this.yieldAt(this.head, at, 0.004);
      this.head = this.play(kit.seek[to > from ? 'up' : 'down'][nearest], at, 1, this.pitch);
    } else this.step(at, 2 * from, Math.sign(to - from));
  }

  /** Every step rings on under the next one, as in the drive itself. */
  private steps(at: number, from: number, to: number) {
    const { step } = this.kit;
    const pace = this.own.step ? this.own.step / 1000 : this.kit.pace ?? 0.006;
    const way = Math.sign(to - from);
    this.yieldAt(this.head, at, 0.03);
    for (let i = 1; i <= Math.min(80, Math.abs(to - from)); i += 1) {
      const track = Math.min(step!.length, Math.max(1, from + way * i + 1));
      this.head = this.play(step![track - 1], at + (i - 1) * pace, i > 1 ? RINGING : 1, this.pitch);
    }
  }

  /** A hard disk: the arm sets off and lands, and the way between takes longer the farther it goes. */
  private arm(wanted: number, far: number) {
    const { go, land, one } = this.kit;
    const at = Math.max(wanted, this.busy);
    if (at - wanted > BEHIND_S) return;
    const gain = 0.7 + 0.3 * this.random();
    this.yieldAt(this.head, at, 0.004);
    const [near, average] = this.own.seek ?? USUAL_SEEK;
    // The average seek crosses a third of the disk.
    const arrives = at + (near + (average - near) * Math.sqrt(3 * far)) / 1000;
    if (one && (far < 0.02 || !go || !land)) {
      this.head = this.play(this.oneOf(one), at, 0.8 * gain, this.pitch);
      if (far >= 0.02 && arrives - at > 0.004) {
        this.yieldAt(this.head, arrives, 0.004);
        this.head = this.play(this.oneOf(one), arrives, LANDING * gain, this.pitch);
      }
      this.busy = arrives + 0.006;
      return;
    }
    if (!go || !land) return;
    this.play(go, at, gain, this.pitch);
    this.head = this.play(land, arrives, gain, this.pitch);
    this.busy = arrives + 0.008;
  }
}
