import { createElement } from 'react';
import { act, create, type ReactTestRenderer } from 'react-test-renderer';
import { afterEach, beforeEach, expect, it, vi } from 'vitest';
import { useFirstPress } from './useFirstPress';

const sendKey = vi.fn();
const control = { sendKey };
const AWAY = { live: false, blocked: false, control: null };
const THERE = { live: true, blocked: false, control };
const PRESSED = [[0xffc3, true], [0xffc3, false]];
let page: ReactTestRenderer;

function Probe({ part, now }: { part?: string; now: Parameters<typeof useFirstPress>[2] }) {
  useFirstPress('decos', part, now);
  return null;
}
const show = (now: Parameters<typeof useFirstPress>[2], part: string | undefined = 'button_pack_rsx11m') => {
  const element = createElement(Probe, { part, now });
  act(() => { if (page) page.update(element); else page = create(element); });
  act(() => { vi.advanceTimersByTime(2000); });
};

beforeEach(() => { vi.useFakeTimers(); sendKey.mockClear(); });
afterEach(() => {
  act(() => page.unmount());
  page = undefined as unknown as ReactTestRenderer;
  vi.useRealTimers();
});

it('presses once, when the machine is there', () => {
  show(AWAY);
  expect(sendKey).not.toHaveBeenCalled();
  show(THERE);
  expect(sendKey.mock.calls).toEqual(PRESSED);
  show(AWAY);
  show(THERE);
  expect(sendKey.mock.calls).toEqual(PRESSED);
});

it('presses nothing in a machine that somebody else uses, nor when the turn comes', () => {
  show({ ...AWAY, blocked: true });
  show(THERE);
  expect(sendKey).not.toHaveBeenCalled();
});

it('waits for the word on whose turn it is', () => {
  act(() => { page = create(createElement(Probe, { part: 'button_pack_rt11', now: THERE })); });
  act(() => { vi.advanceTimersByTime(200); });
  show({ ...AWAY, blocked: true }, 'button_pack_rt11');
  expect(sendKey).not.toHaveBeenCalled();
});

it('presses nothing for whoever just sat down', () => {
  act(() => { page = create(createElement(Probe, { now: THERE })); });
  act(() => { vi.advanceTimersByTime(2000); });
  expect(sendKey).not.toHaveBeenCalled();
});
