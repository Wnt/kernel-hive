// The graphic signs on the keys of the Commodores, one or two to a key: what comes with
// Shift, and before it what comes with the Commodore key. The same table draws them on the model
// (FRONTS in blender/hq/machines/c64/art.py); a sign is a square of side 1, y down.
const CORNERS: Record<string, [number, number]> = { SE: [1, 1], SW: [0, 1], NE: [1, 0], NW: [0, 0] };
const LINES: Record<string, string> = {
  teeR: 'M.5 0V1M.5 .5H1', teeL: 'M.5 0V1M.5 .5H0', teeU: 'M0 .5H1M.5 .5V0', teeD: 'M0 .5H1M.5 .5V1', plus: 'M0 .5H1M.5 0V1',
  x: 'M0 0L1 1M0 1L1 0', up: 'M0 1L1 0', dn: 'M0 0L1 1', pi: 'M0 .2H1M.3 .2V1M.7 .2V1',
};
const SHAPES: Record<string, string> = {
  heart: 'M.5 .92L.13 .42A.2 .2 0 0 1 .5 .25A.2 .2 0 0 1 .87 .42Z',
  spade: 'M.5 .08L.86 .52A.2 .2 0 0 1 .55 .68L.63 .92H.37L.45 .68A.2 .2 0 0 1 .14 .52Z',
  diam: 'M.5 .1L.84 .5L.5 .9L.16 .5Z',
  club: 'M.4 .42A.19 .19 0 1 1 .6 .42A.19 .19 0 1 1 .56 .68L.62 .92H.38L.44 .68A.19 .19 0 1 1 .4 .42Z',
  disc: 'M.1 .5A.4 .4 0 1 1 .9 .5A.4 .4 0 1 1 .1 .5Z',
  triUR: 'M0 0H1V1Z', triUL: 'M0 0H1L0 1Z',
};
const box = (x: number, y: number, w: number, h: number) => `M${x} ${y}h${w}v${h}h${-w}Z`;

/** A sign as paths: one to fill, one to draw as a line. */
function part(name: string): { fill?: string; line?: string } {
  const [kind, digits] = name.split('.');
  const share = digits ? Number(`0.${digits}`) : 0.5;
  if (kind === 'top') return { fill: box(0, 0, 1, share) };
  if (kind === 'bot') return { fill: box(0, 1 - share, 1, share) };
  if (kind === 'left') return { fill: box(0, 0, share, 1) };
  if (kind === 'right') return { fill: box(1 - share, 0, share, 1) };
  if (kind === 'h') return { line: `M0 ${share}H1` };
  if (kind === 'v') return { line: `M${share} 0V1` };
  if (LINES[name]) return { line: LINES[name] };
  if (SHAPES[name]) return { fill: SHAPES[name] };
  if (name === 'ring') return { line: 'M.14 .5A.36 .36 0 1 1 .86 .5A.36 .36 0 1 1 .14 .5Z' };
  if (name.startsWith('chk')) {
    const dots = Array.from({ length: 36 }, (_, i) => [i % 6, Math.floor(i / 6)])
      .filter(([x, y]) => (x + y) % 2 === 0 && !(name === 'chkL' && x > 2) && !(name === 'chkD' && y < 3));
    return { fill: dots.map(([x, y]) => box(x / 6, y / 6, 1 / 6, 1 / 6)).join('') };
  }
  const [x, y] = CORNERS[name.slice(1)];
  if (name[0] === 'c') return { line: `M${x} .5H.5V${y}` };
  if (name[0] === 'q') return { fill: box(x / 2, y / 2, 0.5, 0.5) };
  // A quarter of a circle round the corner.
  return { line: `M${Math.abs(x - 0.52)} ${y}A.52 .52 0 0 ${x === y ? 0 : 1} ${x} ${Math.abs(y - 0.52)}` };
}

export function Petscii({ signs, x, y, size, ink }: { signs: string; x: number; y: number; size: number; ink: string }) {
  const all = signs.split(' ');
  return all.map((sign, i) => {
    const parts = sign.split('+').map(part);
    return (
      <g key={sign} transform={`translate(${x + (all.length === 1 ? -0.5 : i ? 0.18 : -1.18) * size} ${y - size / 2}) scale(${size})`} stroke={ink} strokeWidth={0.1}>
        <path d={parts.map(({ fill }) => fill ?? '').join('')} fill={ink} stroke="none" />
        <path d={`${sign === 'pi' ? '' : box(0, 0, 1, 1)}${parts.map(({ line }) => line ?? '').join('')}`} fill="none" />
      </g>
    );
  });
}
