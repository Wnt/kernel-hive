import type { Load, Point } from './capacityApi';

// The arithmetic of the load charts, apart from the drawing (LoadChart.tsx).

/** The top of a percent axis: a round number the highest value fits under. */
export function axisTop(values: number[]): number {
  const most = Math.max(0, ...values);
  return [2, 5, 10, 20, 50].find((top) => most <= top) ?? 100;
}

/** Runs of points without a hole between them: a time without readings is not a line. */
export function runs<T extends { t: number }>(points: T[], stepSeconds: number): T[][] {
  const out: T[][] = [];
  for (const point of points) {
    const run = out[out.length - 1];
    const last = run?.[run.length - 1];
    if (run && last && point.t - last.t <= stepSeconds * 2.5) run.push(point);
    else out.push([point]);
  }
  return out;
}

/** The reading nearest to a time, if there is one near. */
export function nearest(points: Point[], t: number, stepSeconds: number): Point | null {
  let best: Point | null = null;
  for (const point of points) if (!best || Math.abs(point.t - t) < Math.abs(best.t - t)) best = point;
  return best && Math.abs(best.t - t) <= stepSeconds * 2.5 ? best : null;
}

/** Whole hours of the viewer's own clock, about six of them. */
export function hourTicks(from: number, to: number, hours: number): number[] {
  const every = hours / 6;
  const first = new Date(from * 1000);
  first.setMinutes(0, 0, 0);
  const ticks: number[] = [];
  for (const at = first; at.getTime() <= to * 1000; at.setHours(at.getHours() + 1)) {
    if (at.getTime() >= from * 1000 && at.getHours() % every === 0) ticks.push(at.getTime() / 1000);
  }
  return ticks;
}

export const percent = (value: number | null): string => value === null ? '–' : `${value < 10 ? value.toFixed(1) : Math.round(value)} %`;

const two = (n: number) => String(n).padStart(2, '0');
export function clock(t: number, withDay = false): string {
  const at = new Date(t * 1000);
  const time = `${two(at.getHours())}:${two(at.getMinutes())}`;
  return withDay ? `${at.toLocaleDateString('en-GB', { weekday: 'short', day: 'numeric', month: 'short' })} ${time}` : time;
}

/** One series' readings: those that were made. */
export const values = (points: Point[], key: keyof Load) =>
  points.flatMap((p) => { const v = p[key]; return v === null ? [] : [{ t: p.t, v }]; });

export interface Series { key: keyof Load; label: string }
