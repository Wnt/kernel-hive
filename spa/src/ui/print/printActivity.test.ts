import { describe, expect, it } from 'vitest';
import {
  applyEvents, noticeText, pageOutcome, pagesBaseline, pollUrl, type Notice, type PrintEvent,
} from './printActivity';
import { printerPath } from '../grid/printPlane';
import { isDeviceKeyActivation, isDeviceKeyTabNav, LOCAL_KEYS_ATTR } from '../grid/StreamView/keyboardLock';

const ev = (seq: number, phase: PrintEvent['phase'], job: string, station = 'solaris'): PrintEvent =>
  ({ seq, phase, job, station, proto: 'raw', started_at: 1000 * seq });

describe('applyEvents — one notice per job', () => {
  const none = new Set<string>();

  it('a start opens a printing notice, its done moves it to sent', () => {
    const n1 = applyEvents(null, [ev(1, 'started', 'j1')], 'solaris', none);
    expect(n1).toEqual({ job: 'j1', stage: 'printing', startedAt: 1000 });
    expect(applyEvents(n1, [ev(2, 'done', 'j1')], 'solaris', none)?.stage).toBe('sent');
  });

  it('start and done in one poll, out of order, still end at sent', () => {
    expect(applyEvents(null, [ev(2, 'done', 'j1'), ev(1, 'started', 'j1')], 'solaris', none)?.stage).toBe('sent');
  });

  it('ignores other stations and dismissed jobs', () => {
    expect(applyEvents(null, [ev(1, 'started', 'j1', 'nt4')], 'solaris', none)).toBeNull();
    expect(applyEvents(null, [ev(1, 'started', 'j1'), ev(2, 'done', 'j1')], 'solaris', new Set(['j1']))).toBeNull();
  });

  it('a repeated start of the same job does not reset the notice', () => {
    const printed: Notice = { job: 'j1', stage: 'printed', startedAt: 1 };
    expect(applyEvents(printed, [ev(5, 'started', 'j1')], 'solaris', none)).toBe(printed);
  });

  it('a newer job replaces the notice instead of stacking', () => {
    const n = applyEvents({ job: 'j1', stage: 'sent', startedAt: 1 }, [ev(3, 'started', 'j2')], 'solaris', none);
    expect(n).toEqual({ job: 'j2', stage: 'printing', startedAt: 3000 });
  });

  it('a done for a job whose start this page never saw still tells the visitor', () => {
    expect(applyEvents(null, [ev(9, 'done', 'j9')], 'solaris', none)?.stage).toBe('sent');
    const busy: Notice = { job: 'j1', stage: 'printing', startedAt: 1 };
    expect(applyEvents(busy, [ev(9, 'done', 'j9')], 'solaris', none)).toBe(busy); // never hides a live job
  });
});

describe('the output bin', () => {
  const pages = {
    tray: [{ serial: 1, state: 'delivered' }, { serial: 2, state: 'delivered' }],
    jammed: [] as { serial: number }[],
    in_printer: [{ serial: 3 }],
  };

  it('baseline is the highest serial anywhere in the printer', () => {
    expect(pagesBaseline(pages)).toBe(3);
    expect(pagesBaseline(null)).toBe(0);
    expect(pagesBaseline({})).toBe(0);
  });

  it('a delivered page above the baseline is printed; a jam needs attention', () => {
    expect(pageOutcome(pages, 2)).toBeNull(); // page 3 is still inside the printer
    expect(pageOutcome({ ...pages, tray: [...pages.tray, { serial: 3, state: 'delivered' }] }, 2)).toBe('printed');
    expect(pageOutcome({ ...pages, jammed: [{ serial: 4 }] }, 3)).toBe('attention');
  });
});

describe('copy and addresses', () => {
  it('says what is happening at each stage', () => {
    expect(noticeText('printing')).toBe('Printing on the HP M477 printer…');
    expect(noticeText('sent')).toBe('Printing on the HP M477 printer…');
    expect(noticeText('printed')).toBe('Printed: take your page');
    expect(noticeText('attention')).toMatch(/^The HP M477 printer needs attention/);
  });

  it('first poll has no cursor, later ones do', () => {
    expect(pollUrl('solaris', null)).toBe('/print-activity?station=solaris');
    expect(pollUrl('solaris', 42)).toBe('/print-activity?station=solaris&since=42');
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
