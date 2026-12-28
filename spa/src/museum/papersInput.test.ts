import { afterEach, expect, it, vi } from 'vitest';
import type { Hall } from './hall/engine';
import { listenAtPapers } from './papersInput';

afterEach(() => { vi.unstubAllGlobals(); });

function read({ enlarged = false, scrolls = false }) {
  vi.stubGlobal('window', new EventTarget());
  const canvas = Object.assign(new EventTarget(), { dataset: {}, setPointerCapture: () => {} }) as unknown as HTMLCanvasElement;
  const held = { open: true, at: 0, grab: vi.fn(), drag: vi.fn(), letGo: vi.fn(() => 1) };
  const zoom = vi.fn();
  const hall = { manuals: { held }, enlarged, zoom, sheetAt: () => 0, rayAt: () => null } as unknown as Hall;
  const asked = { onSheet: vi.fn(), onStep: vi.fn(), onBack: vi.fn() };
  listenAtPapers(canvas, hall, () => ({ ...asked, scrolls: () => scrolls }));
  const fire = (type: string, x: number, y: number) => canvas.dispatchEvent(Object.assign(new Event(type), { pointerId: 1, pointerType: 'touch', button: 0, clientX: x, clientY: y }));
  return { ...asked, held, zoom, fire };
}

it('a finger moves an enlarged page up and down, and no other page comes', () => {
  const { fire, zoom, held, onStep, onSheet } = read({ enlarged: true, scrolls: true });
  held.letGo.mockReturnValue(0 as never);
  fire('pointerdown', 200, 300);
  fire('pointermove', 230, 200);
  fire('pointerup', 230, 200);
  fire('click', 230, 200);
  expect(zoom.mock.calls).toEqual([[1, [200, 300], [200, 200]]]);
  expect([held.grab.mock.calls, onStep.mock.calls, onSheet.mock.calls]).toEqual([[], [], []]);
  fire('pointerdown', 200, 300);
  fire('pointerup', 200, 300);
  fire('click', 200, 300);
  expect(onSheet).toHaveBeenCalledTimes(1);
});

it('a finger draws a whole page aside', () => {
  const { fire, held, onStep } = read({});
  fire('pointerdown', 300, 300);
  fire('pointermove', 100, 300);
  fire('pointerup', 100, 300);
  expect(held.drag).toHaveBeenCalled();
  expect(onStep).toHaveBeenCalledWith(1);
});
