import { useLayoutEffect, useRef, type CSSProperties, type ReactNode } from 'react';
import { NO_ROOM, roomFor, type Room } from './roomFor';

// ---------------------------------------------------------------------------
//  PictureRoom — the box the picture is fitted into, clear of the page's
//  buttons (roomFor.ts). The room is written on the stage as custom
//  properties: the trackpad's crosshair is laid out in the same box, and a
//  window being resized costs no render of StreamView.
//
//  The box takes no pointer itself, so the bars around the picture are still
//  the bare stage, which is trackpad surface (useStreamInput).
// ---------------------------------------------------------------------------

/** Where the picture's box lies in the stage. */
export const ROOM_INSET = 'var(--room-top, 0px) var(--room-side, 0px) var(--room-bottom, 0px)';

const BOX: CSSProperties = {
  position: 'absolute', inset: ROOM_INSET, display: 'flex',
  alignItems: 'center', justifyContent: 'center', pointerEvents: 'none',
};

function apply(stage: HTMLElement, room: Room) {
  stage.style.setProperty('--room-top', `${room.top}px`);
  stage.style.setProperty('--room-bottom', `${room.bottom}px`);
  stage.style.setProperty('--room-side', `${room.side}px`);
  stage.toggleAttribute('data-menu-stacked', room.stacked);
}

export function PictureRoom({ aspect, scrolls, badges, children }: {
  /** Width by height of the picture; null where the buttons take no room from it. */
  aspect: number | null;
  /** A drawing as wide as the box, whatever its height (roomFor.ts). */
  scrolls: boolean;
  /** The touch badges are in the bottom corners (touchChromeGate.ts). */
  badges: boolean;
  children: ReactNode;
}) {
  const boxRef = useRef<HTMLDivElement>(null);
  useLayoutEffect(() => {
    const stage = boxRef.current?.parentElement;
    if (!stage) return undefined;
    const fit = () => {
      const back = stage.querySelector<HTMLElement>('[data-chrome="back"]');
      const menu = stage.querySelector<HTMLElement>('[data-chrome="menu"]');
      if (aspect == null || !back || !menu) { apply(stage, NO_ROOM); return; }
      const { offsetWidth: w, offsetHeight: h } = stage;
      apply(stage, roomFor({
        w, h, aspect, scrolls, badges,
        left: back.offsetLeft, top: back.offsetTop, right: w - menu.offsetLeft - menu.offsetWidth,
        // The badges keep the same distance from the bottom, or more above a home indicator.
        bottom: badges ? h - (badgeBottom(stage) ?? h - 10) : 0,
        buttons: menu.querySelectorAll(':scope > button').length,
      }));
    };
    fit();
    const seen = new ResizeObserver(fit);
    seen.observe(stage);
    return () => seen.disconnect();
  }, [aspect, scrolls, badges]);
  return <div ref={boxRef} className="sv-picture" style={BOX}>{children}</div>;
}

function badgeBottom(stage: HTMLElement): number | null {
  const badge = stage.querySelector<HTMLElement>('[data-touch-badge]');
  return badge ? badge.offsetTop + badge.offsetHeight : null;
}
