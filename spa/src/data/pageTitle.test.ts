import { describe, expect, it } from 'vitest';
import { pageTitle } from './pageTitle';

describe('pageTitle', () => {
  const machines = [{ id: 'win95', displayName: 'Windows 95', year: 1995 }];

  it('names the machine, the page, or the museum', () => {
    expect(pageTitle('/os/win95', machines)).toBe('Windows 95 (1995) · The Kernel Hive');
    expect(pageTitle('/grid', machines)).toBe('All machines · The Kernel Hive');
    expect(pageTitle('/os/win95', [])).toBe('The Kernel Hive');
  });
});
