import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { forgetSpot, keepOnLeaving, keepSpot, keptSpot, searchAt, sitsIn } from './address';

describe('the address of a visit', () => {
  it('names the stop, and whether the machine there is in use', () => {
    expect(searchAt('?picture=light&at=room%3A3', 'amiga', true)).toBe('?picture=light&at=amiga&sit=1');
    expect(searchAt('?at=amiga&sit=1', 'aula:c64')).toBe('?at=aula%3Ac64');
    expect(searchAt('?at=amiga&sit=1', null)).toBe('?at=amiga');
    expect(searchAt('?sit=1', null)).toBe('');
  });

  it('takes a link from before there were seats for one that only leads there', () => {
    expect(sitsIn('?at=amiga')).toBe(false);
    expect(sitsIn('?at=amiga&sit=1')).toBe(true);
  });
});

describe('the spot a page was left at', () => {
  const history = { state: null as unknown, replaceState(state: unknown) { this.state = state; } };
  const kept = new Map<string, string>();
  const ground = { near: () => 7, part: () => 3 };
  const visitor = { at: [4, -5] as [number, number], yaw: 1, pitch: 0.1, fov: 68, trip: null };
  beforeEach(() => {
    history.state = { key: 'router', idx: 2 };
    kept.clear();
    vi.stubGlobal('sessionStorage', {
      getItem: (key: string) => kept.get(key) ?? null,
      setItem: (key: string, value: string) => { kept.set(key, value); },
      removeItem: (key: string) => { kept.delete(key); },
    });
    vi.stubGlobal('window', Object.assign(new EventTarget(), { history }));
  });
  afterEach(() => vi.unstubAllGlobals());

  it('is where the hall opens again', () => {
    keepSpot(visitor, 3);
    expect(keptSpot(ground)).toEqual({ key: '', part: 3, station: null, at: [4, -5], view: { yaw: 1, pitch: 0.1, fov: 68 } });
    forgetSpot();
    expect(keptSpot(ground)).toBeNull();
  });

  it('is not where a link leads that is opened in the same tab, even the same link', () => {
    history.state = { idx: 0 };
    keptSpot(ground); // the hall opens
    keepSpot(visitor, 3);
    expect(keptSpot(ground)).not.toBeNull();
    expect(history.state).toMatchObject({ idx: 0 });
    history.state = { idx: 0 };
    expect(keptSpot(ground)).toBeNull();
    history.state = { key: 'another', idx: 3 };
    expect(keptSpot(ground)).toBeNull();
  });

  it('is not used where a new hall has something else', () => {
    keepSpot(visitor, 3);
    expect(keptSpot({ ...ground, near: () => -1 })).toBeNull();
    expect(keptSpot({ ...ground, part: () => 4 })).toBeNull();
  });

  it('is not kept on the way to a stop, which the address names', () => {
    keepSpot(visitor, 3);
    keepSpot({ ...visitor, trip: { own: false } as never }, 3);
    expect(keptSpot(ground)).toBeNull();
    keepSpot({ ...visitor, trip: { own: true } as never }, 3);
    expect(keptSpot(ground)).not.toBeNull();
  });

  it('is nothing that somebody else put there', () => {
    for (const spot of ['x', '3', '{}', '{"entry":"router","at":[1]}', '{"entry":"router","at":[1,2],"yaw":"a"}']) {
      kept.set('kernel-hive.hall.spot', spot);
      expect(keptSpot(ground)).toBeNull();
    }
  });

  it('is kept when the page goes or is hidden, not when it is shown', () => {
    const page = Object.assign(new EventTarget(), { hidden: false });
    vi.stubGlobal('document', page);
    const keep = vi.fn();
    const end = keepOnLeaving(keep);
    page.dispatchEvent(new Event('visibilitychange'));
    expect(keep).not.toHaveBeenCalled();
    page.hidden = true;
    page.dispatchEvent(new Event('visibilitychange'));
    window.dispatchEvent(new Event('pagehide'));
    expect(keep).toHaveBeenCalledTimes(2);
    end();
    window.dispatchEvent(new Event('pagehide'));
    expect(keep).toHaveBeenCalledTimes(2);
  });
});
