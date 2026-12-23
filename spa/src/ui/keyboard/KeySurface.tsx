import { useRef, type ReactNode } from 'react';
import { hapticTap } from './haptics';

// iPhones and iPads know no Vibration API. What Safari does have since iOS 17.4 is a
// switch that ticks when a finger flips it, so there one lies over the keys, unseen.
// It ticks as the finger lifts, and only for a real tap: a script cannot make it.
const SWITCH = typeof navigator !== 'undefined' && !('vibrate' in navigator)
  && typeof window !== 'undefined' && window.matchMedia?.('(pointer: coarse)').matches;

/**
 * Drawn keys that fingers press: any number at a time, each finger its own key until
 * it lifts, wherever it slides. `keyAt` finds the key for a point in pixels from the
 * upper left corner, so it can also be generous and take the nearest one.
 */
export function KeySurface({ keyAt, onPress, onRelease, isModifier, label, children }: {
  keyAt: (at: [number, number]) => string | null;
  onPress: (id: string) => void;
  onRelease: (id: string) => void;
  /** Those tick a little longer. */
  isModifier?: (id: string) => boolean;
  label: string;
  children: ReactNode;
}) {
  const held = useRef(new Map<number, string>());
  const lift = (event: React.PointerEvent) => {
    const id = held.current.get(event.pointerId);
    if (id === undefined) return;
    held.current.delete(event.pointerId);
    // Two fingers on one key: it comes up with the last of them.
    if (![...held.current.values()].includes(id)) onRelease(id);
  };
  return (
    <div
      role="group"
      aria-label={label}
      style={{
        position: 'relative', touchAction: 'none', userSelect: 'none', WebkitUserSelect: 'none', WebkitTouchCallout: 'none', cursor: 'pointer',
      }}
      onPointerDown={(event) => {
        if (event.button !== 0) return;
        const box = event.currentTarget.getBoundingClientRect();
        const id = keyAt([event.clientX - box.left, event.clientY - box.top]);
        if (!id) return;
        // A finger has the surface to itself anyway; a mouse may leave it.
        if (event.pointerType === 'mouse') {
          event.preventDefault();
          event.currentTarget.setPointerCapture(event.pointerId);
        }
        hapticTap(isModifier?.(id) ? 15 : 10);
        held.current.set(event.pointerId, id);
        onPress(id);
      }}
      onPointerUp={lift}
      onPointerCancel={lift}
      onLostPointerCapture={lift}
      onContextMenu={(event) => event.preventDefault()}
    >
      {children}
      {SWITCH && (
        <label aria-hidden="true" style={{ position: 'absolute', inset: 0, opacity: 0, touchAction: 'none' }}>
          <input type="checkbox" tabIndex={-1} {...{ switch: '' }} style={{ position: 'absolute', pointerEvents: 'none' }} />
        </label>
      )}
    </div>
  );
}
