import { expect, it, vi } from 'vitest';
import { pressButton } from './buttonKeys';

it('presses the key that stands for a button, and lets go of it', () => {
  vi.useFakeTimers();
  const sendKey = vi.fn();
  pressButton('besm6', 'button_request', { sendKey });
  expect(sendKey.mock.calls).toEqual([[0xffc4, true]]);
  vi.runAllTimers();
  expect(sendKey.mock.calls[1]).toEqual([0xffc4, false]);
  pressButton('besm6', 'door_uu', { sendKey });
  pressButton('win95', 'button_request', { sendKey });
  pressButton('besm6', 'button_reset', null);
  expect(sendKey).toHaveBeenCalledTimes(2);
  vi.useRealTimers();
});
