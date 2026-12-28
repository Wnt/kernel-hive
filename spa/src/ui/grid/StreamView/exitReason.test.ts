import { describe, expect, it } from 'vitest';
import { exitReasonCopy } from './exitReason';

describe('exitReasonCopy', () => {
  it('maps every known structured exit reason to human copy', () => {
    expect(exitReasonCopy('user-exit')).toBe('You closed the connection');
    expect(exitReasonCopy('transport-down')).toBe('The connection was lost');
    expect(exitReasonCopy('ping-timeout')).toBe('The machine stopped answering');
    expect(exitReasonCopy('stream-stalled')).toBe('The picture stopped coming');
    expect(exitReasonCopy('device-sleep')).toBe('Paused while this device was asleep');
    expect(exitReasonCopy('server-finished')).toBe('The machine closed the connection');
  });

  it('returns null for null / undefined (no reason to show)', () => {
    expect(exitReasonCopy(null)).toBeNull();
    expect(exitReasonCopy(undefined)).toBeNull();
  });
});
