const EDGE = 12;
/** Room for the sign in the corner. */
const TOP = 64;
const AWAY = 64;

/** Where a label of a size stands beside a point of the picture: above it, or below where there is no room. */
export function labelAt([x, y]: [number, number], [w, h]: [number, number], [wide, high]: [number, number]) {
  const left = Math.max(EDGE, Math.min(wide - w - EDGE, x - w / 2));
  const above = y - AWAY - h >= TOP;
  const top = Math.max(TOP, Math.min(high - h - EDGE, above ? y - AWAY - h : y + AWAY));
  return { left, top, end: [Math.max(left + EDGE, Math.min(left + w - EDGE, x)), above ? top + h : top] };
}
