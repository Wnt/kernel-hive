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

it('sends a switch of the PDP-1 as two keys, and the next one after them', () => {
  vi.useFakeTimers();
  const sendKey = vi.fn();
  pressButton('pdp1', 'lever_sense_6', { sendKey });
  pressButton('pdp1', 'button_stop', { sendKey });
  pressButton('pdp1', 'button_reader', { sendKey });
  vi.runAllTimers();
  const [F5, F10] = [0xffc2, 0xffc7];
  // 43 is 53 to the base of 8, 45 is 55.
  expect(sendKey.mock.calls).toEqual([[F10, true], [F10, false], [F5 + 3, true], [F5 + 3, false], [F10, true], [F10, false], [F10, true], [F10, false]]);
  vi.useRealTimers();
});
