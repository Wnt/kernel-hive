// The drives of one machine, heard: brings what its session tells of them into the time of
// the sound card. A daemon or an emulator that tells no motions still tells of the lamps, and
// then the drive is heard for as long as its lamp is lit.
import type { LampWords } from '../../three/streamClient/lamps';
import type { DriveName, Motion } from '../../three/streamClient/drives';
import type { Voice } from './voice';

/** A record that was overtaken has so long to arrive, and the sound card so long to take it in. */
const [WAIT_MS, SOON_S] = [40, 0.03];
/** Motions that would be heard so much later than they came belong to another run of the machine. */
const LATE_S = 0.6;
/** A disc or diskette goes on turning so long after the last sector, and a working drive moves its head about so often. */
const [REST_S, DISC_REST_S, HEAD_S] = [1.5, 8, 0.09];

export class MachineDrives {
  private queue: Motion[] = [];
  private timer = 0;
  /** Seconds from the machine's time to that of the sound card. */
  private ahead: number | null = null;
  /** Drives whose motions are told; the lamps say nothing new about these. */
  private told = new Set<DriveName>();
  private lit = new Map<DriveName, { head: number; rest: number }>();
  /** Drives whose motor turns. */
  private spins = new Set<DriveName>();
  private at = 0;
  /** Whether the tray of the CD drive is out; null until one is told of it. */
  private out: boolean | null = null;

  constructor(private now: () => number, private voice: (drive: DriveName) => Voice | null, private random: () => number = Math.random) {}

  take(motions: Motion[]) {
    this.queue.push(...motions);
    this.timer ||= window.setTimeout(() => this.play(), WAIT_MS);
  }

  private play() {
    this.timer = 0;
    const motions = this.queue.sort((a, b) => a.ms - b.ms);
    this.queue = [];
    const soon = this.now() + SOON_S;
    for (const motion of motions) {
      const { drive, ms } = motion;
      let at = ms / 1000 + (this.ahead ?? Infinity);
      if (!(at >= soon && at < soon + LATE_S)) {
        this.ahead = soon - ms / 1000;
        at = soon;
      }
      if (!this.told.has(drive)) this.unlit(drive);
      this.told.add(drive);
      const voice = this.voice(drive);
      if (motion.what === 'motor') this.turn(drive, at, motion.on);
      else if (motion.what === 'step') voice?.step(at, motion.half, motion.way);
      else voice?.seek(at, motion.from, motion.to);
    }
  }

  /** The recordings of a drive are there: what turns already is heard from now on. */
  arrived(drive: DriveName) {
    if (this.spins.has(drive)) this.voice(drive)?.turn(this.now() + SOON_S, true, true);
  }

  private turn(drive: DriveName, at: number, on: boolean, already = false) {
    if (on) this.spins.add(drive);
    else this.spins.delete(drive);
    this.voice(drive)?.turn(at, on, already);
  }

  /** What the lamps show now; null when nobody tells any more. */
  show(words: LampWords | null) {
    if (!words) { this.end(); return; }
    const out = words.open.includes('cd');
    if (this.out !== null && out !== this.out) this.voice('cd')?.tray(this.now() + SOON_S, out);
    // The tray moves so seldom that its recording is fetched beforehand.
    if (this.out === null && words.has.includes('cd')) this.voice('cd');
    this.out = words.has.includes('cd') ? out : null;
    for (const drive of ['hd', 'cd', 'fd0', 'fd1'] as const) {
      if (!words.has.includes(drive)) continue;
      if (drive === 'hd' && !this.spins.has(drive)) this.turn(drive, this.now() + SOON_S, true, true);
      if (this.told.has(drive)) continue;
      const lit = this.lit.get(drive);
      const on = words.on.includes(drive);
      if (on && !lit?.head) this.work(drive);
      else if (!on && lit?.head) {
        window.clearInterval(lit.head);
        lit.head = 0;
        if (drive !== 'hd') lit.rest = window.setTimeout(() => this.turn(drive, this.now() + SOON_S, false), (drive === 'cd' ? DISC_REST_S : REST_S) * 1000);
      }
    }
  }

  private work(drive: DriveName) {
    window.clearTimeout(this.lit.get(drive)?.rest);
    const head = () => {
      const [voice, at] = [this.voice(drive), this.now() + SOON_S];
      if (drive === 'cd') {
        // A disc is read in long runs, and its head moves seldom.
        const far = this.random();
        if (far < 0.12) voice?.seek(at, 0, far < 0.03 ? 60 : 1);
      } else if (drive === 'hd') {
        const to = Math.floor(1024 * this.random() ** 2);
        voice?.seek(at, this.at, to);
        this.at = to;
      } else if (this.random() < 0.4) voice?.step(at, 40, 1);
    };
    if (drive !== 'hd') this.turn(drive, this.now() + SOON_S, true);
    this.lit.set(drive, { head: window.setInterval(head, HEAD_S * 1000), rest: 0 });
    head();
  }

  private unlit(drive: DriveName) {
    const lit = this.lit.get(drive);
    window.clearInterval(lit?.head);
    window.clearTimeout(lit?.rest);
    this.lit.delete(drive);
  }

  /** The session is over, or the visitor has left: everything comes to rest. */
  end() {
    window.clearTimeout(this.timer);
    this.timer = 0;
    this.queue = [];
    [...this.lit.keys()].forEach((drive) => this.unlit(drive));
    [...this.spins].forEach((drive) => this.turn(drive, this.now() + SOON_S, false));
    this.told.clear();
    this.out = null;
    this.ahead = null;
  }
}
