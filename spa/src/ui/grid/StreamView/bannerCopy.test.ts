import { describe, expect, it } from 'vitest';
import { bannerCopy, slowRestoreCopy } from './bannerCopy';

const base = {
  restoreReconnect: false,
  restoring: false,
  decoderUnsupported: false,
  deviceUnderLoad: false,
  exitReason: null,
};

describe('bannerCopy — the words a visitor actually reads', () => {
  it('says "This device is busy" for the client-measured device verdict', () => {
    // The 2026-09-02 reading this exists for: six decoders on one Intel Mac,
    // loss 0.0 and RTT 8 ms, and the banner blamed the CONNECTION.
    // PressureObserver is Chrome-desktop-only, so `deviceUnderLoad` is false on
    // most machines that struggle — the banner state has to carry it itself.
    const c = bannerCopy({ ...base, bannerState: 'device-load' });
    expect(c.bannerText).toBe('This device is busy');
    expect(c.bannerIsDevice).toBe(true);
  });

  it('still says "Poor connection" for a real network verdict', () => {
    const c = bannerCopy({ ...base, bannerState: 'spotty' });
    expect(c.bannerText).toBe('Poor connection');
    expect(c.bannerIsDevice).toBe(false);
  });

  it('keeps the PressureObserver relabel when it IS available', () => {
    const c = bannerCopy({ ...base, bannerState: 'spotty', deviceUnderLoad: true });
    expect(c.bannerText).toBe('This device is busy');
    expect(c.bannerIsDevice).toBe(true);
  });

  it('never lets device wording outrank a reconnect', () => {
    const c = bannerCopy({ ...base, bannerState: 'reconnecting', deviceUnderLoad: true });
    expect(c.bannerText).not.toBe('This device is busy');
    expect(c.bannerIsDevice).toBe(false);
  });

  it('shows the restore words while a restore is in flight', () => {
    expect(bannerCopy({ ...base, restoreReconnect: true, restoring: true, bannerState: 'good' }).bannerText)
      .toBe('Restoring…');
    expect(bannerCopy({ ...base, restoreReconnect: true, restoring: false, bannerState: 'good' }).bannerText)
      .toBe('Reconnecting…');
  });

  it('explains a restore only when it takes long, and counts', () => {
    expect(slowRestoreCopy(2000)).toBe('');
    expect(slowRestoreCopy(12_400)).toBe('The machine is starting (12 s)');
  });
});
