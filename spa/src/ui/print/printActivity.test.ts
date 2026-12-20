import { describe, expect, it } from 'vitest';
import {
  finishedKeys, noticeFrom, noticeText, pollUrl, stageOf, type PrintActivityAnswer, type PrintJob,
} from './printActivity';
import { printerPath } from '../grid/printPlane';
import { isDeviceKeyActivation, isDeviceKeyTabNav, LOCAL_KEYS_ATTR } from '../grid/StreamView/keyboardLock';

const job = (n: number, state: PrintJob['state'], pages = 0): PrintJob =>
  ({ key: `t#${n}`, state, proto: 'lpd', sides: pages, pages, opened: 't' });
const ans = (jobs: PrintJob[], jammed = false): PrintActivityAnswer => ({ printer: 'hpm477', jobs, jammed });

describe('a job, from the printer front end (E6)', () => {
  it('open states print, done with pages is printed, nothing printed shows nothing', () => {
    for (const st of ['receiving', 'waiting', 'printing'] as const) expect(stageOf(job(1, st), false)).toBe('printing');
    expect(stageOf(job(1, 'printing'), true)).toBe('attention');
    expect(stageOf(job(1, 'done', 2), false)).toBe('printed');
    expect(stageOf(job(1, 'done', 0), false)).toBeNull();
    expect(stageOf(job(1, 'no-pages'), false)).toBeNull();
    expect(stageOf(job(1, 'lost'), false)).toBeNull();
  });

  it('the newest showable job wins; a newer job that printed nothing does not hide an older one', () => {
    expect(noticeFrom(ans([job(1, 'done', 1), job(2, 'waiting')]), new Set())).toEqual({ job: 't#2', stage: 'printing' });
    expect(noticeFrom(ans([job(1, 'printing'), job(2, 'no-pages')]), new Set())).toEqual({ job: 't#1', stage: 'printing' });
    expect(noticeFrom(ans([]), new Set())).toBeNull();
  });

  it('jobs finished before the page opened, and dismissed ones, never show', () => {
    const first = ans([job(1, 'done', 1), job(2, 'no-pages'), job(3, 'printing')]);
    const ignore = new Set(finishedKeys(first));
    expect([...ignore]).toEqual(['t#1', 't#2']);
    expect(noticeFrom(first, ignore)).toEqual({ job: 't#3', stage: 'printing' });
    expect(noticeFrom(ans([job(1, 'done', 1), job(3, 'done', 2)]), ignore)).toEqual({ job: 't#3', stage: 'printed' });
    ignore.add('t#3');
    expect(noticeFrom(ans([job(1, 'done', 1), job(3, 'done', 2)]), ignore)).toBeNull();
  });

  it('a jam while the job is open needs attention', () => {
    expect(noticeFrom(ans([job(1, 'printing')], true), new Set())?.stage).toBe('attention');
  });
});

describe('copy and addresses', () => {
  it('says what is happening at each stage', () => {
    expect(noticeText('printing')).toBe('Printing on the HP M477 printer…');
    expect(noticeText('printed')).toBe('Printed: take your page');
    expect(noticeText('attention')).toMatch(/^The HP M477 printer needs attention/);
  });

  it('asks for one station', () => {
    expect(pollUrl('solaris')).toBe('/print-activity?station=solaris');
  });

  it('a client chip goes to the printer, the printer chip goes nowhere', () => {
    expect(printerPath({ print: 'client' })).toBe('/os/hpm477');
    expect(printerPath({ print: 'printer' })).toBeNull();
    expect(printerPath({})).toBeNull();
  });
});

describe('notice buttons and the guest keyboard', () => {
  it('Enter/Space/Tab belong to a local-keys control; letters still go to the guest', () => {
    const b = { hasAttribute: (a: string) => a === LOCAL_KEYS_ATTR, classList: { contains: () => false } };
    expect(isDeviceKeyActivation(b as unknown as EventTarget, 'Enter')).toBe(true);
    expect(isDeviceKeyActivation(b as unknown as EventTarget, ' ')).toBe(true);
    expect(isDeviceKeyActivation(b as unknown as EventTarget, 'a')).toBe(false);
    expect(isDeviceKeyTabNav(b as unknown as EventTarget, 'Tab')).toBe(true);
    const plain = { hasAttribute: () => false, classList: { contains: () => false } };
    expect(isDeviceKeyActivation(plain as unknown as EventTarget, 'Enter')).toBe(false);
  });
});
