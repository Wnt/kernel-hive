import { useEffect, useRef, type RefObject } from 'react';
import type { StreamControlHandle } from '../three/useStreamControl';
import { Crosshair } from '../ui/grid/StreamView/Crosshair';
import type { Hall } from './hall/engine';

/** The pointer keeps this far from the edge of an enlarged picture, in pixels. */
const EDGE = 28;
const inside = (at: number, low: number, high: number) => Math.min(Math.max(at, low + EDGE), high - EDGE);

/** The pointer a finger moves, on the glass of the machine in use. When it comes to
 *  the edge of the enlarged picture, the picture moves with it. */
export default function SeatCursor({ hall, control, cursorRef, heldRef }: {
  hall: Hall;
  control: StreamControlHandle | null;
  /** Where it is, in the machine's own pixels. */
  cursorRef: RefObject<{ x: number; y: number } | null>;
  /** A finger drags with the button down. */
  heldRef: RefObject<boolean>;
}) {
  const dot = useRef<HTMLDivElement>(null);
  const heldDot = useRef<HTMLDivElement>(null);
  useEffect(() => {
    let next = 0;
    let last: { x: number; y: number } | null = null;
    const look = () => {
      next = requestAnimationFrame(look);
      if (!dot.current || !heldDot.current) return;
      const cursor = cursorRef.current;
      const size = control?.getResolution();
      const at = cursor && size && hall.seat.settled
        ? hall.pageOf([cursor.x / Math.max(1, size.w - 1), cursor.y / Math.max(1, size.h - 1)]) : null;
      dot.current.style.opacity = at ? '1' : '0';
      if (!cursor || !at) return;
      dot.current.style.transform = `translate(${at[0]}px, ${at[1]}px)`;
      heldDot.current.style.opacity = heldRef.current ? '1' : '0';
      // Only after the pointer: two fingers may well move the picture away from it.
      const moved = cursor.x !== last?.x || cursor.y !== last.y;
      last = cursor;
      if (!moved || !hall.enlarged) return;
      const to: [number, number] = [inside(at[0], 0, window.innerWidth), inside(at[1], 0, window.innerHeight - hall.seat.covered)];
      if (to[0] !== at[0] || to[1] !== at[1]) hall.zoom(1, at, to);
    };
    look();
    return () => cancelAnimationFrame(next);
  }, [control, cursorRef, hall, heldRef]);
  return <div className="museum-cursor"><Crosshair ref={dot} heldDotRef={heldDot} /></div>;
}
