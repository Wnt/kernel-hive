import { describe, expect, it } from 'vitest';
import type { ActivityEvent, ActivityKind } from './activity';
import { FAN_ON, PLAYOUT, playAt, SoundModel, STALE, WATCHDOG } from './schedule';

let seq = 0;
const ev = (kind: ActivityKind, t: number, more: Partial<ActivityEvent> = {}): ActivityEvent =>
  ({ seq: ++seq, t, kind, ...more });

/** Feed host-time events as one answer arriving at host time `hostNow` = audio time `audioNow`. */
function feed(m: SoundModel, events: ActivityEvent[], hostNow: number, audioNow: number) {
  m.feed(events.map((e) => ({ at: playAt(e, hostNow, audioNow), e })), audioNow);
}
/** The live case: each event answered 0.4 s after it happened; the audio clock runs 100 s ahead of the host's. */
const A = 100;
function live(m: SoundModel, events: ActivityEvent[]) {
  for (const e of events) feed(m, [e], e.t + 0.4, e.t + 0.4 + A);
}
const cues = (m: SoundModel, until: number) => m.take(until).map((c) => [c.cue, +c.at.toFixed(2)]);

// One A4 page from a 9100 job on the station-7 front end (rig, 2026-12-20, host times rebased to 0):
// engine-start with the pick, the delivery 6.4 s later, engine-stop 4 s after it.
const ONE_PAGE = () => [
  ev('engine-start', 0.0), ev('pick', 0.0, { slot: 3 }), ev('top', 1.0, { slot: 3 }),
  ev('image-end', 4.0, { slot: 3 }), ev('deliver', 6.4, { slot: 3, sides: 1 }), ev('release', 6.5, { slot: 3 }),
  ev('engine-stop', 10.4, { why: 'idle' }),
];

describe('playAt', () => {
  it('plays every event PLAYOUT after it happened, keeping the spacing', () => {
    expect(playAt({ t: 100 }, 100.4, 10)).toBeCloseTo(10 + PLAYOUT - 0.4);
    expect(playAt({ t: 99 }, 100.4, 10) - playAt({ t: 100 }, 100.4, 10)).toBeCloseTo(-1);
  });
});

describe('SoundModel', () => {
  it('one page: spin-up at engine-start, pick, register, delivery, wind-down at engine-stop, fan run-down', () => {
    const m = new SoundModel();
    live(m, ONE_PAGE());
    const at0 = A + PLAYOUT;
    const got = m.take(200).map((c) => [c.cue, +(c.at - at0).toFixed(2)]);
    expect(got).toEqual([
      ['relay', 0], ['fan-start', 0], ['pick', 0], ['polygon-start', 0.1], ['motor-start', 0.35],
      ['register', 1], ['deliver', 6.4],
      ['motor-stop', 10.4], ['polygon-stop', 10.4], ['fan-stop', 10.4 + FAN_ON],
    ]);
  });

  it('the motors turn until engine-stop, however long the job', () => {
    const m = new SoundModel();
    live(m, [ev('engine-start', 0), ev('pick', 0, { slot: 1 }), ev('deliver', 6, { slot: 1 }), ev('release', 6, { slot: 1 })]);
    m.take(A + PLAYOUT + 30);
    expect(m.motor).toBe(true);  // no guessed run-on any more
    live(m, [ev('engine-stop', 31, { why: 'idle' })]);
    m.take(A + PLAYOUT + 32);
    expect(m.motor).toBe(false);
  });

  it('a second job right after engine-stop spins up again, the fan still running', () => {
    const m = new SoundModel();
    live(m, ONE_PAGE());
    m.take(A + PLAYOUT + 11);  // everything up to the engine-stop has played
    live(m, [ev('engine-start', 12), ev('pick', 12, { slot: 1 })]);
    const got = m.take(A + PLAYOUT + 13).map((c) => c.cue);
    expect(got).toEqual(['relay', 'pick', 'polygon-start', 'motor-start']);  // no fan-start: it never stopped
    expect(m.motor && m.fan).toBe(true);
  });

  it('a jam or an open door stops the drive with a clunk; the fan runs on', () => {
    const m = new SoundModel();
    live(m, [ev('engine-start', 0), ev('pick', 1, { slot: 1 }), ev('door', 2, { door: 'front', open: true })]);
    const c = cues(m, 1000).map(([cue]) => cue);
    expect(c.slice(-5)).toEqual(['jam-stop', 'motor-stop', 'polygon-stop', 'door-open', 'fan-stop']);
    const m2 = new SoundModel();
    live(m2, [ev('door', 0, { door: 'front', open: true }), ev('door', 3, { door: 'front', open: false })]);
    expect(cues(m2, 1000).map(([cue]) => cue)).toEqual(['door-open', 'door-close']);
  });

  it('drops stale one-shots but keeps the state they imply', () => {
    const m = new SoundModel();
    // answered 10 s after the events: far past the playout
    feed(m, [ev('engine-start', 0), ev('pick', 0.5, { slot: 1 }), ev('top', 1.5, { slot: 1 })], 10, 20);
    const got = m.take(20.3);
    expect(got.map((c) => c.cue)).toEqual(['fan-start', 'polygon-start', 'motor-start']);
    expect(got.every((c) => c.at === 20)).toBe(true);
    expect(STALE).toBeGreaterThan(0);
  });

  it('the watchdog stops a drive whose release never came', () => {
    const m = new SoundModel();
    feed(m, [ev('engine-start', 0), ev('pick', 1, { slot: 1 })], 1, 10);
    const got = m.take(10 + WATCHDOG + 1).map((c) => c.cue);
    expect(got.slice(-2)).toEqual(['motor-stop', 'polygon-stop']);
  });

  it('engine-stop for power stops the drive at once; the fan runs down', () => {
    const m = new SoundModel();
    feed(m, [ev('engine-start', 0), ev('engine-stop', 1, { why: 'power' })], 1, 10);
    expect(m.take(100).map((c) => c.cue).slice(-3)).toEqual(['motor-stop', 'polygon-stop', 'fan-stop']);
    expect(m.fan || m.motor || m.polygon).toBe(false);
  });

  it('scanner: the carriage moves as the scanner model says (a panel copy too), the feeder feeds sheets', () => {
    const m = new SoundModel();
    // the rig's feed for a copy from the glass (2026-12-20, seconds from the reserve)
    live(m, [ev('reserve', 0, { slot: 1 }), ev('carriage-start', 1.12), ev('carriage-stop', 7.57),
      ev('engine-start', 12.81), ev('pick', 12.81, { slot: 1 }), ev('top', 13.81, { slot: 1 }),
      ev('carriage-start', 16.37), ev('deliver', 20.02, { slot: 1 }), ev('release', 20.02, { slot: 1 }),
      ev('carriage-stop', 20.3), ev('engine-stop', 24.02, { why: 'idle' })]);
    const c = cues(m, 1000).map(([x]) => x);
    expect(c.slice(0, 4)).toEqual(['carriage-start', 'carriage-stop', 'relay', 'fan-start']);  // the reserve moves nothing
    expect(c.filter((x) => String(x).startsWith('carriage'))).toEqual(['carriage-start', 'carriage-stop', 'carriage-start', 'carriage-stop']);
    expect(c).toContain('motor-start');
    live(m, [ev('feeder-start', 30), ev('adf-feed', 31, { sheet: 1 }), ev('adf-feed', 34, { sheet: 2 }), ev('feeder-stop', 36)]);
    expect(cues(m, 1000).map(([x]) => x)).toEqual(['adf-feed', 'adf-feed']);
  });

  it('keeps event order even when host times step back, and reset forgets', () => {
    const m = new SoundModel();
    feed(m, [ev('tray', 5, { out: true }), ev('tray', 4.9, { out: false })], 5, 10);
    const got = m.take(100);
    expect(got.map((c) => c.cue)).toEqual(['tray-out', 'tray-in']);
    expect(got[1].at).toBeGreaterThanOrEqual(got[0].at);
    feed(m, [ev('engine-start', 6)], 6, 11);
    m.reset();
    expect(m.take(1000)).toEqual([]);
  });
});
