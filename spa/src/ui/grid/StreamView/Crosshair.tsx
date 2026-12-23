import type { CSSProperties, RefObject } from 'react';

// The trackpad's pointer as it is drawn, on the station page (OnScreenCursor) and
// on a machine's glass in the 3D museum (museum/SeatCursor). Whoever owns it moves
// `ref` with a transform and shows `heldDotRef` while a drag holds the button.

// A CROSSHAIR, not a filled ring: this sprite marks the exact pixel a tap will
// click, and a 22 px disc covered that pixel along with everything around it —
// on a 1288×1024 exhibit scaled to a phone, the old dot hid ~70 guest px of
// whatever it was being aimed at. Sized like a desktop crosshair cursor, with
// the centre left open so the target stays visible while you glide onto it.
const DOT: CSSProperties = {
  position: 'absolute', top: 0, left: 0, width: 0, height: 0,
  pointerEvents: 'none', willChange: 'transform',
};
// One arm. Rides ON the guest picture, whose pixels can be any colour: terracotta
// inside a white halo stays findable over both a dark console and a light GUI —
// the same trick a desktop crosshair cursor uses (black line, white outline).
const ARM: CSSProperties = {
  position: 'absolute', background: 'rgba(156,79,53,0.95)',
  boxShadow: '0 0 0 1px rgba(255,255,255,0.85)',
};
// Desktop-crosshair proportions: 15 px across, 1 px lines, a 5 px hole at the
// centre. The half-pixel offsets put the 1 px line exactly on the point.
const H_ARM: CSSProperties = { ...ARM, top: -0.5, left: -7.5, width: 5, height: 1 };
const V_ARM: CSSProperties = { ...ARM, top: -7.5, left: -0.5, width: 1, height: 5 };
// Filled centre while a DRAG holds the button down. Touch gives no other
// feedback that the drag took: without this, a re-press that came too late to
// inherit the click looks identical to one that did — the finger moves either
// way, and only one of them drags anything.
const HELD_DOT: CSSProperties = {
  position: 'absolute', top: -2.5, left: -2.5, width: 5, height: 5, borderRadius: '50%',
  background: 'rgba(156,79,53,0.95)', boxShadow: '0 0 0 1px rgba(255,255,255,0.85)',
};

export function Crosshair({ ref, heldDotRef }: {
  ref: RefObject<HTMLDivElement | null>;
  heldDotRef: RefObject<HTMLDivElement | null>;
}) {
  return (
    <div ref={ref} className="sv-cursor__dot" style={{ ...DOT, opacity: 0 }}>
      <div style={H_ARM} />
      <div style={{ ...H_ARM, left: 2.5 }} />
      <div style={V_ARM} />
      <div style={{ ...V_ARM, top: 2.5 }} />
      <div ref={heldDotRef} style={{ ...HELD_DOT, opacity: 0 }} />
    </div>
  );
}
