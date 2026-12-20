// ============================================================================
//  hpm477/sound/schedule — from mechanism events to sound cues (pure)
//  ---------------------------------------------------------------------------
//  Two steps, both free of WebAudio so Vitest can hold them:
//
//  1. playAt: an event's HOST time -> a time on the page's audio clock. Every
//     event is played a fixed PLAYOUT after it happened, so the spacing the
//     printer had survives the poll's jitter (a jitter buffer, ~1 s).
//  2. SoundModel: a small state machine of the mechanism — main motor and
//     fuser drive, polygon (laser scanner) motor, fan, scanner carriage — that
//     turns events into cues. Continuous sounds are start/stop pairs; the run-on
//     after a job (the motors turn ~4 s past the last sheet, the fan runs down
//     ~14 s later) are timers, cancelled when the next job comes first, and
//     emitted only once due (take()).
//
//  What drives what (docs/guests/hpm477.md "Printer sounds"):
//    wake (formatter command 0x5029)  relay click, fan, polygon spin-up, main motor
//    pick (print command accepted)    pick solenoid + roller whirr
//    top (sheet at the drum)          registration clutch tick
//    duplex                           the sheet reversing into the duplexer
//    deliver (sheet left the printer) paper slide + drop into the bin
//    release with no sheet left       motors run on, then wind down; fan later
//    jam / a door opened while running  the drive stops with a clunk
//    door / tray                      latch, thud, slide
//    adf-feed / scan-start(glass)     feeder roller / carriage sweep and return
// ============================================================================

import type { ActivityEvent } from './activity';

export type Cue =
  | 'relay' | 'motor-start' | 'motor-stop' | 'polygon-start' | 'polygon-stop' | 'fan-start' | 'fan-stop'
  | 'pick' | 'register' | 'duplex' | 'deliver' | 'jam-stop'
  | 'door-open' | 'door-close' | 'tray-out' | 'tray-in'
  | 'adf-feed' | 'adf-load' | 'carriage-start' | 'carriage-stop';

export interface ScheduledCue { at: number; cue: Cue; kind?: string; seq?: number }

/** Seconds between the printer doing something and the page sounding it. */
export const PLAYOUT = 1.0;
/** Older than this (after the playout) and a one-shot sound is dropped; state still follows. */
export const STALE = 1.5;
/** The motors keep turning after the last sheet (post-rotation, cleaning). */
export const RUN_ON = 4.0;
/** The fan cools the fuser down after the motors stop. */
export const FAN_ON = 14.0;
/** A motor left running with no event this long is stopped (a lost release). */
export const WATCHDOG = 90;
/** After power-on the engine turns over once (initial rotation). */
const POWER_ON_RUN = 6.0;

/** Event host time -> audio-clock time. `answeredAt` is the audio clock when the answer arrived. */
export const playAt = (e: Pick<ActivityEvent, 't'>, hostNow: number, answeredAt: number, playout = PLAYOUT) =>
  answeredAt + playout - (hostNow - e.t);

type Timer = 'run-on' | 'fan' | 'watchdog' | 'carriage';

export class SoundModel {
  motor = false;
  polygon = false;
  fan = false;
  carriage = false;
  private busy = new Set<number>();
  private timers = new Map<Timer, number>();
  private out: ScheduledCue[] = [];
  private last = -Infinity;

  /** Feed events (in order) with their audio-clock times; `now` is the audio clock. */
  feed(events: { at: number; e: ActivityEvent }[], now: number) {
    for (const { at: raw, e } of events) {
      const at = Math.max(raw, this.last);
      this.fire(at);
      this.last = at;
      this.apply(e, at, now);
    }
  }

  /** The cues due by `until` (event cues and due timers), in time order; removes them. */
  take(until: number): ScheduledCue[] {
    this.fire(until);
    const due = this.out.filter((c) => c.at <= until).sort((a, b) => a.at - b.at);
    this.out = this.out.filter((c) => c.at > until);
    return due;
  }

  /** Forget everything (the page was hidden: its sounds were cut). */
  reset() {
    this.motor = this.polygon = this.fan = this.carriage = false;
    this.busy.clear();
    this.timers.clear();
    this.out = [];
    this.last = -Infinity;
  }

  private emit(cue: Cue, at: number, now: number, e?: ActivityEvent, oneShot = true) {
    if (oneShot && at < now - STALE) return;  // too late to be the printer's sound
    this.out.push({ at: Math.max(at, now), cue, kind: e?.kind, seq: e?.seq });
  }

  private fire(until: number) {
    for (;;) {
      let next: [Timer, number] | null = null;
      for (const [k, t] of this.timers) if (t <= until && (!next || t < next[1])) next = [k, t];
      if (!next) return;
      const [k, t] = next;
      this.timers.delete(k);
      if (k === 'run-on' || k === 'watchdog') this.stopDrive(t, t, false);
      else if (k === 'fan' && this.fan) { this.fan = false; this.out.push({ at: t, cue: 'fan-stop' }); }
      else if (k === 'carriage' && this.carriage) { this.carriage = false; this.out.push({ at: t, cue: 'carriage-stop' }); }
    }
  }

  private run(at: number, now: number, e: ActivityEvent, relay: boolean) {
    this.timers.delete('run-on');
    this.timers.delete('fan');
    this.timers.set('watchdog', at + WATCHDOG);
    if (relay && !this.motor) this.emit('relay', at, now, e);
    if (!this.fan) { this.fan = true; this.emit('fan-start', at, now, e, false); }
    if (!this.polygon) { this.polygon = true; this.emit('polygon-start', at + 0.1, now, e, false); }
    if (!this.motor) { this.motor = true; this.emit('motor-start', at + 0.35, now, e, false); }
  }

  private stopDrive(at: number, now: number, clunk: boolean, e?: ActivityEvent) {
    this.timers.delete('run-on');
    this.timers.delete('watchdog');
    if (clunk && this.motor) this.emit('jam-stop', at, now, e);
    if (this.motor) { this.motor = false; this.emit('motor-stop', at, now, e, false); }
    if (this.polygon) { this.polygon = false; this.emit('polygon-stop', at, now, e, false); }
    this.busy.clear();
    if (this.fan) this.timers.set('fan', at + FAN_ON);
  }

  private apply(e: ActivityEvent, at: number, now: number) {
    switch (e.kind) {
      case 'wake': this.run(at, now, e, true); break;
      case 'reserve': this.run(at, now, e, false); break;
      case 'pick':
        this.run(at, now, e, false);
        if (e.slot != null) this.busy.add(e.slot);
        this.emit('pick', at, now, e);
        break;
      case 'top': this.emit('register', at, now, e); break;
      case 'duplex': this.emit('duplex', at, now, e); break;
      case 'deliver':
        this.emit('deliver', at, now, e);
        if (e.slot != null) this.busy.delete(e.slot);
        break;
      case 'release':
        if (e.slot != null) this.busy.delete(e.slot);
        if (this.busy.size === 0 && this.motor) this.timers.set('run-on', at + RUN_ON);
        break;
      case 'jam': this.stopDrive(at, now, true, e); break;
      case 'door':
        if (e.open && this.motor) this.stopDrive(at, now, true, e);  // the interlock cuts the drive
        this.emit(e.open ? 'door-open' : 'door-close', at, now, e);
        break;
      case 'tray': this.emit(e.out ? 'tray-out' : 'tray-in', at, now, e); break;
      case 'power-on':
        this.run(at, now, e, true);
        this.timers.set('run-on', at + POWER_ON_RUN);
        break;
      case 'power-off':
        this.stopDrive(at, now, false, e);
        this.timers.delete('fan');
        if (this.fan) { this.fan = false; this.emit('fan-stop', at, now, e, false); }
        if (this.carriage) { this.carriage = false; this.emit('carriage-stop', at, now, e, false); }
        break;
      case 'adf-feed': this.emit('adf-feed', at, now, e); break;
      case 'adf-load': this.emit('adf-load', at, now, e); break;
      case 'scan-start':
        if (e.source !== 'feeder' && !this.carriage) {
          this.carriage = true;
          this.emit('carriage-start', at, now, e, false);
          this.timers.set('carriage', at + 120);
        }
        break;
      case 'scan-end':
        this.timers.delete('carriage');
        if (this.carriage) { this.carriage = false; this.emit('carriage-stop', at, now, e, false); }
        break;
      default: break;  // image-end, jam-clear: no sound of their own
    }
  }
}
