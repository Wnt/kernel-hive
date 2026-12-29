// ============================================================================
//  roomFor — how much of the stage the picture leaves to the page's buttons
//  ---------------------------------------------------------------------------
//  The buttons float in the stage's corners. Most pictures leave bars there that
//  are wide enough. Where a picture is nearly the shape of the stage (the O2's
//  1600x1024 in a 1280x800 window) the back button lay on the guest's own menu,
//  and a press meant for the menu left the machine. Then the picture gives way:
//  a strip along the top or bottom, or a column on both sides, whichever leaves
//  it largest. A picture that is clear of the buttons already stays as it is.
//
//  Pure, CSS px in and out; PictureRoom.tsx measures and applies it.
// ============================================================================

/** The buttons' own size (styles.ts menuBtn) and the air between one and the picture. */
const BUTTON = 44;
const BETWEEN = 6;
const AIR = 6;
/** The touch badges in the bottom corners, as wide as the wider of them. */
const BADGE = 134;

interface RoomInput {
  /** The stage, CSS px. */
  w: number;
  h: number;
  /** Width by height of the picture as it is shown. */
  aspect: number;
  /** A device drawing wider than high: as wide as its box, and scrolled where that is too high (DeviceStage). */
  scrolls?: boolean;
  /** How far from the edge the buttons sit: 10, or more beside a notch. */
  left: number;
  right: number;
  top: number;
  bottom: number;
  /** Buttons in the top right corner. */
  buttons: number;
  /** The touch badges are in the bottom corners. */
  badges: boolean;
}

export interface Room {
  top: number;
  bottom: number;
  side: number;
  /** The buttons at the top right stand under one another. */
  stacked: boolean;
}

export const NO_ROOM: Room = { top: 0, bottom: 0, side: 0, stacked: false };

/** The rect of a picture of this shape, centred in what the room leaves. */
export function pictureRect(i: RoomInput, room: Room): { x: number; y: number; w: number; h: number } {
  const w = Math.max(0, i.w - 2 * room.side);
  const h = Math.max(0, i.h - room.top - room.bottom);
  const pw = i.scrolls ? w : Math.min(w, h * i.aspect);
  const ph = Math.min(h, w / i.aspect);
  return { x: room.side + (w - pw) / 2, y: room.top + (h - ph) / 2, w: pw, h: ph };
}

function isClear(i: RoomInput, room: Room): boolean {
  const p = pictureRect(i, room);
  const row = i.buttons * BUTTON + (i.buttons - 1) * BETWEEN;
  const corners: readonly (readonly [atRight: boolean, atBottom: boolean, w: number, h: number])[] = [
    [false, false, i.left + BUTTON, i.top + BUTTON],
    [true, false, i.right + (room.stacked ? BUTTON : row), i.top + (room.stacked ? row : BUTTON)],
    ...(i.badges ? [
      [false, true, i.left + BADGE, i.bottom + BUTTON],
      [true, true, i.right + BADGE, i.bottom + BUTTON],
    ] as const : []),
  ];
  // Half a pixel of rounding is no overlap.
  return corners.every(([atRight, atBottom, w, h]) => {
    const besides = (atRight ? i.w - p.x - p.w : p.x) + 0.5 >= w + AIR;
    const above = (atBottom ? i.h - p.y - p.h : p.y) + 0.5 >= h + AIR;
    return besides || above;
  });
}

/** The room that keeps the buttons off the picture and leaves it largest. */
export function roomFor(i: RoomInput): Room {
  if (!(i.w > 0 && i.h > 0 && i.aspect > 0) || !Number.isFinite(i.aspect)) return NO_ROOM;
  const edge = Math.max(i.left, i.right) + AIR;
  const row = i.buttons * BUTTON + (i.buttons - 1) * BETWEEN;
  const sides = [0, edge + BUTTON, edge + row, ...(i.badges ? [edge + BADGE] : [])];
  const tops = [0, i.top + BUTTON + AIR];
  const bottoms = i.badges ? [0, i.bottom + BUTTON + AIR] : [0];
  let best = NO_ROOM;
  let area = -1;
  // The plainest arrangement comes first and wins a tie.
  for (const stacked of [false, true]) {
    for (const side of sides) for (const top of tops) for (const bottom of bottoms) {
      const room = { top, bottom, side, stacked };
      const { w, h } = pictureRect(i, room);
      // Of a drawing cut off below, only the part in sight counts: whole and a little smaller is better.
      const seen = w * h * Math.min(1, (h * i.aspect) / w);
      if (seen > area + 1 && isClear(i, room)) { best = room; area = seen; }
    }
  }
  return best;
}
