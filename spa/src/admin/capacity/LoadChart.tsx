import { useId, useRef, type KeyboardEvent, type PointerEvent } from 'react';
import type { History } from './capacityApi';
import { axisTop, clock, hourTicks, nearest, percent, runs, values, type Series } from './chartScale';

const W = 680;
const H = 168;
const LEFT = 60;
const RIGHT = 8;
const TOP = 14;
const BOTTOM = 34;

/**
 * One resource over time. All charts on the page share the time that is pointed at,
 * so that a wait for the disk can be held against the CPU of the same minute.
 */
export function LoadChart({ title, note, series, history, at, onAt }: {
  title: string;
  note: string;
  series: Series[];
  history: History;
  at: number | null;
  onAt: (t: number | null) => void;
}) {
  const svg = useRef<SVGSVGElement>(null);
  const heading = useId();
  const { from, to, points, stepSeconds, hours } = history;
  const top = axisTop(series.flatMap(({ key }) => values(points, key).map(({ v }) => v)));
  const x = (t: number) => LEFT + ((t - from) / (to - from)) * (W - LEFT - RIGHT);
  const y = (v: number) => TOP + (1 - Math.min(v, top) / top) * (H - TOP - BOTTOM);
  const here = at === null ? null : nearest(points, at, stepSeconds);
  const shown = here ?? points[points.length - 1] ?? null;

  const point = (event: PointerEvent) => {
    const box = svg.current?.getBoundingClientRect();
    if (!box) return;
    const px = ((event.clientX - box.left) / box.width) * W;
    onAt(from + ((px - LEFT) / (W - LEFT - RIGHT)) * (to - from));
  };
  const step = (event: KeyboardEvent) => {
    const by = event.key === 'ArrowLeft' ? -1 : event.key === 'ArrowRight' ? 1 : 0;
    if (event.key === 'Escape') onAt(null);
    if (!by || !points.length) return;
    event.preventDefault();
    const index = shown ? points.indexOf(shown) : points.length - 1;
    onAt(points[Math.min(points.length - 1, Math.max(0, index + by))].t);
  };

  return (
    <section className="wa-card cap-chart" aria-labelledby={heading}>
      <header>
        <h2 id={heading}>{title}</h2>
        <ul className="cap-legend">
          {series.map(({ key, label }, i) => (
            <li key={key}><i className={`cap-key is-${i + 1}`} />{label} <b>{shown ? percent(shown[key]) : '–'}</b></li>
          ))}
          <li className="cap-when">{shown ? clock(shown.t, true) : ''}</li>
        </ul>
      </header>
      <svg
        ref={svg}
        viewBox={`0 0 ${W} ${H}`}
        role="img"
        tabIndex={0}
        aria-label={`${title}, last ${hours} hours. Arrow keys move through the readings.`}
        onPointerMove={point}
        onPointerDown={point}
        onPointerLeave={() => onAt(null)}
        onKeyDown={step}
        onBlur={() => onAt(null)}
      >
        {[0, top / 2, top].map((v) => (
          <g key={v}>
            <line className={v ? 'cap-grid' : 'cap-base'} x1={LEFT} x2={W - RIGHT} y1={y(v)} y2={y(v)} />
            <text x={LEFT - 6} y={y(v) + 4} textAnchor="end">{v} %</text>
          </g>
        ))}
        {hourTicks(from, to, hours).map((t) => (
          <text key={t} x={x(t)} y={H - 5} textAnchor="middle">{clock(t)}</text>
        ))}
        {series.map(({ key }, i) => runs(values(points, key), stepSeconds).map((run) => {
          const line = run.map((p) => `${x(p.t).toFixed(1)},${y(p.v).toFixed(1)}`).join(' L');
          const [first, last] = [x(run[0].t).toFixed(1), x(run[run.length - 1].t).toFixed(1)];
          return (
            <g key={`${key}${run[0].t}`}>
              {series.length === 1 && run.length > 1 && <path className={`cap-area is-${i + 1}`} d={`M${line} L${last},${y(0)} L${first},${y(0)}Z`} />}
              {run.length > 1 ? <path className={`cap-line is-${i + 1}`} d={`M${line}`} />
                : <circle className={`cap-dot is-${i + 1}`} cx={first} cy={y(run[0].v)} r={2} />}
            </g>
          );
        }))}
        {here && <line className="cap-cross" x1={x(here.t)} x2={x(here.t)} y1={TOP} y2={H - BOTTOM} />}
        {here && series.map(({ key }, i) => values([here], key).map(({ v }) => <circle key={key} className={`cap-dot is-${i + 1} is-here`} cx={x(here.t)} cy={y(v)} r={4} />))}
        {!points.length && <text x={W / 2} y={H / 2} textAnchor="middle">No readings yet</text>}
      </svg>
      <p className="wa-note">{note}</p>
    </section>
  );
}
