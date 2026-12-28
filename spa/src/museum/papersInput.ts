import type { Hall } from './hall/engine';
import { pinch, wheelZoom } from './input';

const CLICK_PX = 7;

export interface Asked {
  /** A press on a sheet: how many further on it lies than the one on top. */
  onSheet: (on: number) => void;
  /** Sheets further on, or back. */
  onStep: (by: number) => void;
  /** A press beside the papers, or Escape. */
  onBack: (byKey: boolean) => void;
  /** The page is as wide as it should be, and is only moved up and down. */
  scrolls: () => boolean;
}

/** Mouse, touch and keys of a paper guide in hand: the papers part of printerInput.ts. */
export function listenAtPapers(canvas: HTMLCanvasElement, hall: Hall, ask: () => Asked): () => void {
  const ending = new AbortController();
  const { signal } = ending;
  const { held } = hall.manuals;
  const fingers = new Map<number, [number, number]>();
  let pinching = false;
  let grip: { id: number; from: [number, number]; at: [number, number]; far: number; draws: boolean } | null = null;
  /** What a click was on, until the click itself has gone by; NaN for beside. */
  let clicked: number | null = null;
  const letGo = () => {
    held.letGo();
    [grip, pinching] = [null, false];
    fingers.clear();
  };

  canvas.addEventListener('pointerdown', (event) => {
    event.preventDefault();
    clicked = null;
    if (event.button !== 0 || !held.open) return;
    const at: [number, number] = [event.clientX, event.clientY];
    canvas.setPointerCapture(event.pointerId);
    fingers.set(event.pointerId, at);
    if (fingers.size > 1) {
      held.letGo();
      [grip, pinching] = [null, true];
    } else grip = { id: event.pointerId, from: at, at, far: 0, draws: false };
  }, { signal });
  canvas.addEventListener('pointermove', (event) => {
    const to: [number, number] = [event.clientX, event.clientY];
    if (pinching) {
      if (fingers.size !== 2 || !fingers.has(event.pointerId)) return;
      const { by, from, to: middle } = pinch(fingers, event);
      hall.zoom(by, from, middle);
      return;
    }
    if (!grip) {
      if (event.pointerType === 'mouse') canvas.dataset.over = hall.sheetAt(to) === null ? 'room' : 'part';
      return;
    }
    if (grip.id !== event.pointerId) return;
    fingers.set(event.pointerId, to);
    const { at } = grip;
    grip.at = to;
    grip.far = Math.max(grip.far, Math.hypot(to[0] - grip.from[0], to[1] - grip.from[1]));
    if (grip.far <= CLICK_PX) return;
    // An enlarged page is moved about to be read; a whole one is drawn aside.
    if (hall.enlarged) { hall.zoom(1, at, ask().scrolls() ? [at[0], to[1]] : to); return; }
    if (!grip.draws) held.grab(hall.rayAt(grip.from));
    grip.draws = true;
    held.drag(hall.rayAt(to));
  }, { signal });
  const lift = (event: PointerEvent) => {
    fingers.delete(event.pointerId);
    if (pinching) {
      pinching = fingers.size > 0;
      return;
    }
    if (grip?.id !== event.pointerId) return;
    const { far, at } = grip;
    grip = null;
    const by = held.letGo();
    if (event.type !== 'pointerup') return;
    if (far <= CLICK_PX) clicked = hall.sheetAt(at) ?? NaN;
    else if (by) ask().onStep(by);
  };
  canvas.addEventListener('pointerup', lift, { signal });
  canvas.addEventListener('pointercancel', lift, { signal });
  // Not before the click is over, or it would press what lies under the papers.
  canvas.addEventListener('click', () => {
    const on = clicked;
    clicked = null;
    if (on === null) return;
    if (Number.isNaN(on)) ask().onBack(false);
    else ask().onSheet(on - held.at);
  }, { signal });
  canvas.addEventListener('wheel', (event) => {
    event.preventDefault();
    const { clientX: x, clientY: y, ctrlKey, deltaY } = event;
    if (!ctrlKey && ask().scrolls()) hall.zoom(1, [x, y], [x, y - deltaY]);
    else hall.zoom(wheelZoom(event), [x, y]);
  }, { passive: false, signal });
  canvas.addEventListener('contextmenu', (event) => event.preventDefault(), { signal });

  window.addEventListener('keydown', (event) => {
    if (event.altKey || event.ctrlKey || event.metaKey) return;
    if (event.key === 'Escape') { if (!event.repeat) ask().onBack(true); }
    else if (['ArrowRight', 'ArrowDown', 'PageDown', ' '].includes(event.key)) ask().onStep(1);
    else if (['ArrowLeft', 'ArrowUp', 'PageUp'].includes(event.key)) ask().onStep(-1);
    else return;
    event.preventDefault();
    event.stopImmediatePropagation();
  }, { capture: true, signal });
  window.addEventListener('blur', letGo, { signal });

  return () => {
    letGo();
    ending.abort();
    delete canvas.dataset.over;
  };
}
