// The disk drives of a room, each heard from where it stands in its machine.
import type { LampWords } from '../../three/streamClient/lamps';
import type { DriveName, Motion } from '../../three/streamClient/drives';
import { heardFrom } from '../hall/roomSound';
import { DRIVES_OF, loadKit } from './kits';
import { MachineDrives } from './machine';
import { Voice } from './voice';

const PLACE_MS = 100;
/** So long most of a change takes when one walks past. */
const GLIDE_S = 0.1;
/** A drive is a small part of what one hears of a machine. */
const LEVEL = 0.5;

export type Place = (station: string, drive: DriveName) => { far: number; right: number } | null;

interface Drive { voice: Voice | null; gain: GainNode; panner: StereoPannerNode; level: number }

class Machine {
  private drives = new Map<DriveName, Drive>();
  readonly heard: MachineDrives;

  constructor(private ctx: AudioContext, private out: AudioNode, private station: string, private place: Place) {
    this.heard = new MachineDrives(() => ctx.currentTime, (drive) => this.voice(drive));
  }

  /** The first motion of a drive fetches its recordings and is not heard itself. */
  private voice(drive: DriveName): Voice | null {
    const made = this.drives.get(drive);
    if (made) return made.voice;
    const heard = DRIVES_OF[this.station]?.[drive];
    if (!heard) return null;
    const { ctx } = this;
    const [gain, panner] = [ctx.createGain(), ctx.createStereoPanner()];
    gain.gain.value = 0;
    gain.connect(panner).connect(this.out);
    let into: AudioNode = gain;
    if (heard.hz) {
      const lid = ctx.createBiquadFilter();
      Object.assign(lid, { type: 'lowpass' });
      lid.frequency.value = heard.hz;
      lid.connect(gain);
      into = lid;
    }
    const one: Drive = { voice: null, gain, panner, level: heard.level * LEVEL };
    this.drives.set(drive, one);
    loadKit(ctx, heard.kit).then(({ kit, buffer }) => {
      one.voice = new Voice(ctx, into, buffer, kit);
      this.heard.arrived(drive);
    }, () => this.drives.delete(drive));
    this.put();
    return null;
  }

  put() {
    for (const [name, { gain, panner, level }] of this.drives) {
      const at = this.place(this.station, name);
      const { level: near, side } = at ? heardFrom(at) : { level: 0, side: 0 };
      gain.gain.setTargetAtTime(near * level, this.ctx.currentTime, GLIDE_S);
      panner.pan.setTargetAtTime(side, this.ctx.currentTime, GLIDE_S);
    }
  }
}

export class RoomDrives {
  private ctx: AudioContext | null = null;
  private out: GainNode | null = null;
  private machines = new Map<string, Machine>();
  private placing = 0;
  /** Told before there could be sound. */
  private words = new Map<string, LampWords>();

  constructor(private place: Place) {}

  /** Browsers start sound only once something was pressed, and Safari only while it is. */
  press() {
    if (!this.ctx) {
      this.ctx = new AudioContext({ latencyHint: 'interactive' });
      this.out = this.ctx.createGain();
      this.out.connect(this.ctx.destination);
      this.ctx.onstatechange = () => this.words.forEach((words, station) => this.machine(station)?.heard.show(words));
      this.placing = window.setInterval(() => this.machines.forEach((machine) => machine.put()), PLACE_MS);
    }
    if (this.ctx.state !== 'running') void this.ctx.resume().catch(() => { /* not yet */ });
  }

  private machine(station: string) {
    const { ctx, out } = this;
    if (!ctx || !out || ctx.state !== 'running' || !DRIVES_OF[station]) return null;
    const machine = this.machines.get(station) ?? new Machine(ctx, out, station, this.place);
    this.machines.set(station, machine);
    return machine;
  }

  take(station: string, motions: Motion[]) { this.machine(station)?.heard.take(motions); }

  tell(station: string, words: LampWords | null) {
    if (words) this.words.set(station, words);
    else this.words.delete(station);
    (words ? this.machine(station) : this.machines.get(station))?.heard.show(words);
  }

  end() {
    window.clearInterval(this.placing);
    this.machines.forEach((machine) => machine.heard.end());
    this.machines.clear();
    if (this.ctx) this.ctx.onstatechange = null;
    void this.ctx?.close();
    this.ctx = null;
  }
}
