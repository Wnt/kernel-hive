import type { Mark } from './boardTypes';

/** Signs that only computer keyboards have, from -1 to 1 both ways. */
const LINES: Partial<Record<NonNullable<Mark['sign']>, string>> = {
  menu: 'M-.7 -.95H.7V.95H-.7ZM-.35 -.5H.35M-.35 0H.35M-.35 .5H.35',
  upLeft: 'M.6 .6L-.6 -.6M-.6 .1V-.6H.1',
  upRight: 'M-.6 .6L.6 -.6M.6 .1V-.6H-.1',
  downLeft: 'M.6 -.6L-.6 .6M-.6 -.1V.6H.1',
  // The letter of the Amiga keys, hollow on the right one.
  amigaOpen: 'M-1 .85H-.35M.1 .85H.95M-.85 .85L.3 -.85H.5L.75 .85M-.62 .85L.36 -.55L.45 .85M-.2 .25H.4',
  appleOpen: 'M.1 -.45C.5 -.75 .95 -.4 .85 -.2C.4 0 .45 .45 .9 .55C.7 1 .4 1.1 .1 .9C-.05 .85 -.15 .85 -.3 .9C-.8 1.15 -1.3 -.7 -.3 -.6C-.15 -.55 -.05 -.45 .1 -.45M.1 -.7Q.05 -1.05 .45 -1.15Q.45 -.75 .1 -.7',
  command: 'M-.3 -.3V-.6A.3 .3 0 1 0 -.6 -.3H.6A.3 .3 0 1 0 .3 -.6V.6A.3 .3 0 1 0 .6 .3H-.6A.3 .3 0 1 0 -.3 .6Z',
  downRight: 'M-.6 -.6L.6 .6M.6 -.1V.6H-.1',
};
const FILLED: Partial<Record<NonNullable<Mark['sign']>, string>> = {
  // Four panes in the wind.
  win: 'M-.9 -.62Q-.5 -.85 -.08 -.62V-.08Q-.5 -.3 -.9 -.08ZM.08 -.55Q.5 -.35 .95 -.6V-.05Q.5 .18 .08 -.02ZM-.9 .1Q-.5 -.12 -.08 .1V.66Q-.5 .44 -.9 .66ZM.08 .16Q.5 .36 .95 .12V.68Q.5 .92 .08 .72Z',
  amiga: 'M-1 .75H-.75L.25 -.9H.6L.85 .75H1V.95H.2V.75H.38L.34 .4H-.2L-.4 .75H-.2V.95H-1ZM-.05 .15H.3L.2 -.4Z',
  apple: 'M.1 -.45C.5 -.75 .95 -.4 .85 -.2C.4 0 .45 .45 .9 .55C.7 1 .4 1.1 .1 .9C-.05 .85 -.15 .85 -.3 .9C-.8 1.15 -1.3 -.7 -.3 -.6C-.15 -.55 -.05 -.45 .1 -.45ZM.1 -.7Q.05 -1.05 .45 -1.15Q.45 -.75 .1 -.7Z',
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
