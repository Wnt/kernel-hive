import { describe, it, expect } from 'vitest';
import { closeContext, describeCleanClose, describeCloseError } from './closeReason';

describe('closeReason', () => {
  it('says what a bare WebTransportError hides', () => {
    expect(describeCloseError({ name: 'WebTransportError', message: 'Connection lost.', source: 'session', streamErrorCode: null }))
      .toBe('WebTransportError source=session code=- msg="Connection lost."');
    expect(describeCloseError(undefined)).toBe('error source=- code=- msg=""');
  });
  it('never repeats an address or a URL', () => {
    const line = describeCloseError(new Error('to https://example.com:4433/wt/1.2.3 at 192.0.2.10:4433 or [2001:db8:0:1::7]:443 failed'));
    expect(line).not.toMatch(/example|192\.0|2001|wt\//);
    expect(line).toContain('failed');
  });
  it('describes a clean close and the session around it', () => {
    expect(describeCleanClose({ closeCode: 0, reason: '' })).toBe('code=0 reason=""');
    expect(closeContext({ now: 5000.4, readyAt: 1000, lastDataAt: 4990, streams: 7, rttMs: null }))
      .toBe('ageMs=4000 silentMs=10 streams=7 rttMs=-');
  });
});
