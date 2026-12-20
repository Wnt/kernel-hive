import { describe, expect, it } from 'vitest';
import type { ActivityEvent, ActivityKind } from './activity';
import { FAN_ON, PLAYOUT, playAt, RUN_ON, SoundModel, STALE, WATCHDOG } from './schedule';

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

// One A4 page as the live station logged it (host times from 2026-12-20, rebased to 0).
const ONE_PAGE = () => [
  ev('wake', 0.0), ev('reserve', 0.9, { slot: 3 }), ev('pick', 0.9, { slot: 3 }), ev('top', 2.25, { slot: 3 }),
  ev('image-end', 5.28, { slot: 3 }), ev('deliver', 8.36, { slot: 3, sides: 1 }), ev('release', 8.36, { slot: 3 }),
];

describe('playAt', () => {
  it('plays every event PLAYOUT after it happened, keeping the spacing', () => {
    expect(playAt({ t: 100 }, 100.4, 10)).toBeCloseTo(10 + PLAYOUT - 0.4);
    expect(playAt({ t: 99 }, 100.4, 10) - playAt({ t: 100 }, 100.4, 10)).toBeCloseTo(-1);
  });
});

describe('SoundModel', () => {
  it('one page: spin-up, pick, register, delivery, run-on, fan run-down', () => {
    const m = new SoundModel();
    live(m, ONE_PAGE());
    const at0 = A + PLAYOUT;
    const got = m.take(200).map((c) => [c.cue, +(c.at - at0).toFixed(2)]);
    expect(got).toEqual([
      ['relay', 0], ['fan-start', 0], ['polygon-start', 0.1], ['motor-start', 0.35],
      ['pick', 0.9], ['register', 2.25], ['deliver', 8.36],
      ['motor-stop', 8.36 + RUN_ON], ['polygon-stop', 8.36 + RUN_ON], ['fan-stop', 8.36 + RUN_ON + FAN_ON],
    ]);
  });

  it('a second job inside the run-on keeps the motors turning', () => {
    const m = new SoundModel();
    live(m, ONE_PAGE());
    m.take(A + PLAYOUT + 9);  // everything up to the delivery has played
    live(m, [ev('wake', 10), ev('pick', 10.5, { slot: 1 })]);
    const got = m.take(A + PLAYOUT + 11).map((c) => c.cue);
    expect(got).toEqual(['pick']);  // no relay, no second spin-up, no stop
    expect(m.motor).toBe(true);
  });

  it('a jam or an open door stops the drive with a clunk; the fan runs on', () => {
    const m = new SoundModel();
    live(m, [ev('wake', 0), ev('pick', 1, { slot: 1 }), ev('door', 2, { door: 'front', open: true })]);
    const c = cues(m, 1000).map(([cue]) => cue);
    expect(c.slice(-5)).toEqual(['jam-stop', 'motor-stop', 'polygon-stop', 'door-open', 'fan-stop']);
    const m2 = new SoundModel();
    live(m2, [ev('door', 0, { door: 'front', open: true }), ev('door', 3, { door: 'front', open: false })]);
    expect(cues(m2, 1000).map(([cue]) => cue)).toEqual(['door-open', 'door-close']);
  });

  it('drops stale one-shots but keeps the state they imply', () => {
    const m = new SoundModel();
    // answered 10 s after the events: far past the playout
    feed(m, [ev('wake', 0), ev('pick', 0.5, { slot: 1 }), ev('top', 1.5, { slot: 1 })], 10, 20);
    const got = m.take(20.3);
    expect(got.map((c) => c.cue)).toEqual(['fan-start', 'polygon-start', 'motor-start']);
    expect(got.every((c) => c.at === 20)).toBe(true);
    expect(STALE).toBeGreaterThan(0);
  });

  it('the watchdog stops a drive whose release never came', () => {
    const m = new SoundModel();
    feed(m, [ev('wake', 0), ev('pick', 1, { slot: 1 })], 1, 10);
    const got = m.take(10 + WATCHDOG + 1).map((c) => c.cue);
    expect(got.slice(-2)).toEqual(['motor-stop', 'polygon-stop']);
  });

  it('power-off cuts everything at once', () => {
    const m = new SoundModel();
    feed(m, [ev('wake', 0), ev('power-off', 1)], 1, 10);
    expect(m.take(100).map((c) => c.cue).slice(-3)).toEqual(['motor-stop', 'polygon-stop', 'fan-stop']);
    expect(m.fan || m.motor || m.polygon).toBe(false);
  });

  it('scanner: the carriage sweeps for a glass scan, the feeder feeds sheets', () => {
    const m = new SoundModel();
    live(m, [ev('scan-start', 0, { source: 'glass' }), ev('scan-end', 6)]);
    expect(cues(m, 1000).map(([c]) => c)).toEqual(['carriage-start', 'carriage-stop']);
    live(m, [ev('scan-start', 7, { source: 'feeder' }), ev('adf-feed', 8), ev('adf-feed', 11), ev('scan-end', 13)]);
    expect(cues(m, 1000).map(([c]) => c)).toEqual(['adf-feed', 'adf-feed']);
  });

  it('keeps event order even when host times step back, and reset forgets', () => {
    const m = new SoundModel();
    feed(m, [ev('tray', 5, { out: true }), ev('tray', 4.9, { out: false })], 5, 10);
    const got = m.take(100);
    expect(got.map((c) => c.cue)).toEqual(['tray-out', 'tray-in']);
    expect(got[1].at).toBeGreaterThanOrEqual(got[0].at);
    feed(m, [ev('wake', 6)], 6, 11);
    m.reset();
    expect(m.take(1000)).toEqual([]);
  });
});
