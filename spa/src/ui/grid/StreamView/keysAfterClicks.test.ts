// A click leaves the focus on what it pressed, and Enter, Space and Tab would then stay on the page:
// Jonni's guide button in the hall opened and shut the guide instead of answering the machine. Both
// listeners that send keys to a machine are driven here, the hall's and the station page's.
import { createElement } from 'react';
import { act, create } from 'react-test-renderer';
import { afterEach, describe, expect, it, vi } from 'vitest';
import type { StreamControlHandle } from '../../../three/useStreamControl';
import type { Hall } from '../../../museum/hall/engine';
import { listenAtSeat } from '../../../museum/seatInput';
import { DEVICE_KEY_INPUT_CLASS } from '../../device/deviceTypes';
import { givesKeysBack, LOCAL_KEYS_ATTR } from './keyboardLock';
import { useStreamInput } from './useStreamInput';

/** As much of an element as the listeners look at. `within` is what it lies in. */
function el(tag: string, { type = '', local = false, className = '', within = '' } = {}) {
  const one = {
    tagName: tag.toUpperCase(), type, isContentEditable: false,
    classList: { contains: (name: string) => name === className },
    hasAttribute: (name: string) => local && name === LOCAL_KEYS_ATTR,
    closest: (selector: string) => (within !== '' && selector === within ? one : null),
    blur: () => { page().activeElement = page().body; },
  };
  return one as unknown as HTMLElement;
}
const page = () => document as unknown as { activeElement: unknown; body: unknown };

function world() {
  const body = el('body');
  vi.stubGlobal('window', Object.assign(new EventTarget(), { setTimeout, clearTimeout }));
  vi.stubGlobal('document', Object.assign(new EventTarget(), { hidden: false, fullscreenElement: null, body, activeElement: body }));
  const sent: string[] = [];
  const control = {
    sendKeyEvent: ({ code }: KeyboardEvent, down: boolean) => { if (down) sent.push(code); },
    releaseAllKeys: () => {}, releaseControl: () => {}, setAudioEnabled: () => {}, sendMouseButton: () => {},
  } as unknown as StreamControlHandle;
  return { sent, control };
}

function hall() {
  const { sent, control } = world();
  const canvas = Object.assign(new EventTarget(), { dataset: {}, setPointerCapture: () => {} }) as unknown as HTMLCanvasElement;
  const touch = { controller: { cancel: () => {} }, trackpadRef: { current: false } };
  const stop = listenAtSeat(canvas, { seat: { settled: true } } as unknown as Hall,
    { touch, pressed: new Set(), spot: { current: null } } as unknown as Parameters<typeof listenAtSeat>[2],
    () => ({ control, paused: false, onInput: () => {}, keys: null, guide: { drop: () => {} } }) as unknown as ReturnType<Parameters<typeof listenAtSeat>[3]>);
  return { sent, stop };
}

function stationPage() {
  const { sent, control } = world();
  const ref = <T,>(current: T) => ({ current });
  function Probe() {
    useStreamInput({
      streamable: true, inputSuspended: false, releaseHeldButtons: () => {}, control, live: false,
      touchExhibit: false, mouseCapture: false, acquireLock: () => {}, directCanvas: false, revealChrome: () => {}, setDebug: () => {},
      touch: {} as never, pointerRel: false, presentFill: false, controlRef: ref(control), fsRef: ref(false), lockedRef: ref(false),
      vcursorRef: ref(null), lastGuestRef: ref(null), pressedButtonsRef: ref(new Set<number>()), penHoverRef: ref(0),
      videoRef: ref(null), canvasRef: ref(null), trackpadRef: ref(false), stageRef: ref(null),
    });
    return null;
  }
  let root!: ReturnType<typeof create>;
  act(() => { root = create(createElement(Probe)); });
  return { sent, stop: () => act(() => root.unmount()) };
}

/** Focus comes with the press. `detail` counts the clicks of a mouse or finger, and is 0 for Enter and Space. */
function click(on: HTMLElement, detail = 1) {
  page().activeElement = on;
  window.dispatchEvent(Object.assign(new Event('click'), { detail }));
}
/** Goes to what has the focus, as a browser sends it; says whether the page's own use of the key was stopped. */
function type(key: string) {
  const event = Object.assign(new Event('keydown', { cancelable: true }), { key, code: key });
  Object.defineProperty(event, 'target', { value: page().activeElement });
  window.dispatchEvent(event);
  return event.defaultPrevented;
}

describe.each([['in the hall', hall], ['on the station page', stationPage]])('keys after a click %s', (_, open) => {
  afterEach(() => { vi.unstubAllGlobals(); });

  it.each([
    ['a button', () => el('button', { local: true })],
    ['a drawn key', () => el('input', { type: 'button', className: DEVICE_KEY_INPUT_CLASS })],
    ['a slider', () => el('input', { type: 'range' })],
    ['a tab of the views', () => el('button', { within: '[data-key-owner]' })],
  ])('go to the machine after %s', (_name, make) => {
    const { sent, stop } = open();
    click(make());
    expect([type('Enter'), type('Tab')]).toEqual([true, true]);
    expect(sent).toEqual(['Enter', 'Tab']);
    stop();
  });

  it('stay with a button that was reached and pressed with the keyboard', () => {
    const { sent, stop } = open();
    click(el('button', { local: true }), 0);
    expect([type('Enter'), type('Tab')]).toEqual([false, false]);
    expect(sent).toEqual(['Tab']);
    stop();
  });

  it('stay with a field one types into', () => {
    const { sent, stop } = open();
    click(el('input', { type: 'text' }));
    expect([type('Enter'), type('Tab'), type('a')]).toEqual([false, false, false]);
    expect(sent).toEqual([]);
    stop();
  });

  it('are no longer looked after once the machine is left', () => {
    const { stop } = open();
    stop();
    const button = el('button', { local: true });
    click(button);
    expect(page().activeElement).toBe(button);
  });
});

describe('givesKeysBack', () => {
  it('leaves the focus in a dialog, a text area, a list of choices and a search', () => {
    expect(givesKeysBack(el('button', { within: '[role="dialog"]' }))).toBe(false);
    for (const one of [el('textarea'), el('select'), el('input', { type: 'search' }), null]) expect(givesKeysBack(one)).toBe(false);
  });
});
