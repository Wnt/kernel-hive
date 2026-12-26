import { useId, useRef, type KeyboardEvent, type PointerEvent } from 'react';
import { clock } from '../capacity/chartScale';
import type { Bar, VisitorReport } from './visitorsApi';
import { countTop, timeTicks, whole } from './visitorsFormat';

const W = 680;
const H = 168;
const LEFT = 60;
const RIGHT = 8;
const TOP = 14;
const BOTTOM = 34;

/** What the charts of the page share: the report, and the bar pointed at. */
export interface ChartState { report: VisitorReport; at: number | null; onAt: (index: number | null) => void }

/** One count over time. The bar pointed at is shared by the charts of the page. */
export function BarChart({ title, unit, value, report, total, at, onAt }: ChartState & {
  title: string;
  /** What is counted, after its number. */
  unit: string;
  value: (bar: Bar) => number;
  total: string;
}) {
  const svg = useRef<SVGSVGElement>(null);
  const heading = useId();
  const { points, stepSeconds, from, hours } = report;
  const top = countTop(points.map(value));
  const wide = (W - LEFT - RIGHT) / points.length;
  const x = (t: number) => LEFT + ((t - from) / stepSeconds) * wide;
  const y = (v: number) => TOP + (1 - v / top) * (H - TOP - BOTTOM);
  const here = at === null ? null : points[at];
  const day = hours > 24;

  const point = (event: PointerEvent) => {
    const box = svg.current?.getBoundingClientRect();
    if (!box) return;
    const index = Math.floor((((event.clientX - box.left) / box.width) * W - LEFT) / wide);
    onAt(index >= 0 && index < points.length ? index : null);
  };
  const step = (event: KeyboardEvent) => {
    const by = event.key === 'ArrowLeft' ? -1 : event.key === 'ArrowRight' ? 1 : 0;
    if (event.key === 'Escape') onAt(null);
    if (!by) return;
    event.preventDefault();
    onAt(Math.min(points.length - 1, Math.max(0, (at ?? points.length) + by)));
  };

  return (
    <section className="wa-card cap-chart" aria-labelledby={heading}>
      <header>
        <h2 id={heading}>{title}</h2>
        <p className="vis-read">
          {here ? <><b>{whole(value(here))}</b> {unit}, {clock(here.t, day)} to {clock(here.t + stepSeconds)}</> : total}
        </p>
      </header>
      <svg
        ref={svg}
        viewBox={`0 0 ${W} ${H}`}
        role="img"
        tabIndex={0}
        aria-label={`${title}: ${total}. Arrow keys move through the bars.`}
        onPointerMove={point}
        onPointerDown={point}
        onPointerLeave={() => onAt(null)}
        onKeyDown={step}
        onBlur={() => onAt(null)}
      >
        {[0, top / 2, top].map((v) => (
          <g key={v}>
            <line className={v ? 'cap-grid' : 'cap-base'} x1={LEFT} x2={W - RIGHT} y1={y(v)} y2={y(v)} />
            <text x={LEFT - 6} y={y(v) + 4} textAnchor="end">{v >= 10000 ? `${v / 1000}k` : v}</text>
          </g>
        ))}
        {timeTicks(from, report.to, hours).map(({ t, label }) => <text key={t} x={x(t)} y={H - 5} textAnchor="middle">{label}</text>)}
        {points.map((bar, i) => {
          const v = value(bar);
          if (!v) return null;
          const [left, high, across] = [x(bar.t) + 1, y(v), Math.max(1, wide - 2)];
          const round = Math.min(4, across / 2, y(0) - high);
          return (
            <path
              key={bar.t}
              className={`vis-bar${at === i ? ' is-here' : ''}`}
              d={`M${left},${y(0)} V${high + round} q0,${-round} ${round},${-round} H${left + across - round} q${round},0 ${round},${round} V${y(0)}Z`}
            />
          );
        })}
      </svg>
    </section>
  );
}
