import type { Mark } from './boardTypes';

/** Signs that only computer keyboards have, from -1 to 1 both ways. */
const LINES: Partial<Record<NonNullable<Mark['sign']>, string>> = {
  menu: 'M-.7 -.95H.7V.95H-.7ZM-.35 -.5H.35M-.35 0H.35M-.35 .5H.35',
  upLeft: 'M.6 .6L-.6 -.6M-.6 .1V-.6H.1',
  upRight: 'M-.6 .6L.6 -.6M.6 .1V-.6H-.1',
  downLeft: 'M.6 -.6L-.6 .6M-.6 -.1V.6H.1',
  downRight: 'M-.6 -.6L.6 .6M.6 -.1V.6H-.1',
};
const FILLED: Partial<Record<NonNullable<Mark['sign']>, string>> = {
  // Four panes in the wind.
  win: 'M-.9 -.62Q-.5 -.85 -.08 -.62V-.08Q-.5 -.3 -.9 -.08ZM.08 -.55Q.5 -.35 .95 -.6V-.05Q.5 .18 .08 -.02ZM-.9 .1Q-.5 -.12 -.08 .1V.66Q-.5 .44 -.9 .66ZM.08 .16Q.5 .36 .95 .12V.68Q.5 .92 .08 .72Z',
  cbm: 'M.15 -.9V-.42A.45 .45 0 1 0 .15 .42V.9A.9 .9 0 1 1 .15 -.9ZM.25 -.4H.95L.6 -.06H.25ZM.25 .4H.95L.6 .06H.25Z',
};

export function Sign({ sign, x, y, size, ink }: { sign: NonNullable<Mark['sign']>; x: number; y: number; size: number; ink: string }) {
  return (
    <g transform={`translate(${x} ${y}) scale(${size})`}>
      {FILLED[sign] ? <path d={FILLED[sign]} fill={ink} /> : (
        <path d={LINES[sign]} fill="none" stroke={ink} strokeWidth={0.16} strokeLinecap="round" strokeLinejoin="round" />
      )}
    </g>
  );
}
