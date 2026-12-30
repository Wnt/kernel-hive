// Mouse and keys of the hall: what a visitor holds down, and what it must not leave behind.
import { afterEach, describe, expect, it, vi } from 'vitest';
import type { Hall } from './hall/engine';
import type { Unit } from './hall/place';
import { byItself, listenToHall, type Asked } from './input';

function enter() {
  const page = Object.assign(new EventTarget(), { matchMedia: () => ({ matches: false }) });
  const canvas = Object.assign(new EventTarget(), { setPointerCapture: () => {} }) as unknown as HTMLCanvasElement;
  vi.stubGlobal('window', page);
  vi.stubGlobal('HTMLElement', class {});
  const document = Object.assign(new EventTarget(), { pointerLockElement: null as unknown });
  vi.stubGlobal('document', document);
  const machine = { kind: 'machine', part: 1, station: 'its' };
  const hall = { pointer: null, away: false, aim: vi.fn(), push: vi.fn(), thingAt: () => machine, aimed: () => machine };
  const asked = {
    reading: false, apart: false, seated: false, open: vi.fn(), escape: vi.fn(), onCapture: vi.fn(),
    takeApart: vi.fn(() => { asked.apart = true; }),
  };
  listenToHall(canvas, hall as unknown as Hall, () => asked as unknown as Asked);
  const mouse = (type: string, x: number, button: number, buttons: number) => {
    const event = Object.assign(new Event(type, { cancelable: true }), {
      pointerId: 1, pointerType: 'mouse', clientX: x, clientY: 0, button, buttons,
    });
    canvas.dispatchEvent(event);
    return event;
  };
  const key = (code: string, name: string, repeat = false) => (
    page.dispatchEvent(Object.assign(new Event('keydown', { cancelable: true }), { code, key: name, repeat })));
  return { asked, canvas, document, hall, key, mouse };
}

describe('walking in the hall', () => {
  afterEach(() => { vi.unstubAllGlobals(); });

  it('the browser menu does not leave the view hanging on the mouse', () => {
    const { asked, hall, mouse } = enter();
    mouse('pointerdown', 0, 2, 2); // its release goes to the menu
    mouse('pointermove', 50, -1, 0);
    expect(hall.aim).not.toHaveBeenCalled();
    // On a Mac it opens with Ctrl and the first button too.
    mouse('pointerdown', 50, 0, 1);
    mouse('pointermove', 100, -1, 0);
    expect(hall.aim).not.toHaveBeenCalled();
    expect(asked.open).not.toHaveBeenCalled();
    mouse('pointerdown', 100, 0, 1);
    mouse('pointermove', 150, -1, 1);
    expect(hall.aim).toHaveBeenCalledOnce();
  });

  it('that menu stays away while the mouse is captured', () => {
    const { canvas, document, mouse } = enter();
    expect(mouse('contextmenu', 0, 2, 2).defaultPrevented).toBe(false);
    document.pointerLockElement = canvas;
    expect(mouse('contextmenu', 0, 2, 2).defaultPrevented).toBe(true);
  });

  it('holding O takes a machine apart, and leaves it so', () => {
    const { asked, key } = enter();
    key('KeyO', 'o');
    key('KeyO', 'o', true);
    expect(asked.takeApart).toHaveBeenCalledOnce();
    expect(asked.escape).not.toHaveBeenCalled();
    key('KeyO', 'o');
    expect(asked.escape).toHaveBeenCalledOnce();
  });

  it('in full screen, where Escape comes to the page, it lets go of the mouse', () => {
    const { asked, canvas, document, key } = enter();
    const exitPointerLock = vi.fn(() => {
      document.pointerLockElement = null;
      document.dispatchEvent(new Event('pointerlockchange'));
    });
    Object.assign(document, { pointerLockElement: canvas, exitPointerLock });
    key('Escape', 'Escape');
    expect(exitPointerLock).toHaveBeenCalledOnce();
    expect(asked.onCapture).toHaveBeenLastCalledWith(false);
    expect(asked.escape).not.toHaveBeenCalled();
  });

  it('F fills the screen with the museum, and gives it back', () => {
    const { canvas, document, key } = enter();
    const museum = { requestFullscreen: vi.fn(() => Promise.resolve()) };
    Object.assign(canvas, { closest: () => museum });
    key('KeyF', 'f'); // a browser that cannot
    expect(museum.requestFullscreen).not.toHaveBeenCalled();
    const exitFullscreen = vi.fn(() => Promise.resolve());
    Object.assign(document, { fullscreenEnabled: true, exitFullscreen });
    key('KeyF', 'f');
    expect(museum.requestFullscreen).toHaveBeenCalledOnce();
    Object.assign(document, { fullscreenElement: museum });
    key('KeyF', 'f');
    expect(exitFullscreen).toHaveBeenCalledOnce();
  });

  it('Escape gives up on a page that did not come', () => {
    const { asked, key } = enter();
    asked.reading = true;
    key('KeyW', 'w');
    expect(asked.escape).not.toHaveBeenCalled();
    key('Escape', 'Escape');
    expect(asked.escape).toHaveBeenCalledOnce();
  });
});

describe('a tap', () => {
  const machine = { kind: 'machine', part: 1, station: 'macsys1' } as const;
  const unit: Unit = { unit: 'mac128k', name: 'Computer', open: 1 };
  const body = { kind: 'apart', part: 1, station: 'macsys1', unit, body: true } as const;

  it('on the screen or the case of the machine one aims at is for that', () => {
    expect(byItself(machine, body)).toBe(true);
    expect(byItself(body, machine)).toBe(true);
  });

  it('beside it, or on another machine, is for what one aims at', () => {
    expect(byItself({ ...machine, beside: true }, body)).toBe(false);
    expect(byItself({ ...machine, station: 'its' }, body)).toBe(false);
    expect(byItself(machine, null)).toBe(false);
  });

  it('on the button of a card is for the button', () => {
    expect(byItself({ kind: 'apart', part: 1, station: 'macsys1', unit }, { ...machine, station: 'its' })).toBe(true);
  });
});
