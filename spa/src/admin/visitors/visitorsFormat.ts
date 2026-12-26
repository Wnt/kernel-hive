import type { Way } from './visitorsApi';

/** The top of an axis of whole numbers, and even so that its half is one too. */
export function countTop(values: number[]): number {
  const most = Math.max(0, ...values);
  for (let unit = 1; ; unit *= 10) {
    for (const step of [2, 4, 10]) if (most <= step * unit) return step * unit;
  }
}

export const whole = (n: number): string => n.toLocaleString('en-GB');

/** 5 -> "+5" */
export const signed = (n: number): string => (n > 0 ? `+${whole(n)}` : n < 0 ? `−${whole(-n)}` : '0');

/** 3 of 4 -> "75 %" */
export const part = (n: number, of: number): string => `${Math.round((100 * n) / Math.max(1, of))} %`;

/** 90 -> "2 min", 5400 -> "1 h 30 min" */
export function span(seconds: number): string {
  if (seconds > 0 && seconds < 60) return '< 1 min';
  const minutes = Math.round(seconds / 60);
  const hours = Math.floor(minutes / 60);
  if (!hours) return `${minutes} min`;
  return minutes % 60 ? `${hours} h ${minutes % 60} min` : `${hours} h`;
}

const regions = new Intl.DisplayNames(['en'], { type: 'region' });
export function countryName(code: string): string {
  if (!code) return 'Unknown';
  try {
    return regions.of(code) ?? code;
  } catch {
    return code;
  }
}

/** Times to write under the bars: about six, on whole steps of the viewer's clock. */
export function timeTicks(from: number, to: number, hours: number): Array<{ t: number; label: string }> {
  const days = hours > 48;
  const every = days ? (hours > 200 ? 5 : 1) : hours / 6;
  const at = new Date(from * 1000);
  if (days) at.setHours(0, 0, 0, 0);
  else at.setMinutes(0, 0, 0);
  const ticks = [];
  for (let n = 0; at.getTime() <= to * 1000; n += 1) {
    const due = days ? n % every === 0 : at.getHours() % every === 0;
    if (due && at.getTime() >= from * 1000) {
      const label = days ? at.toLocaleDateString('en-GB', { day: 'numeric', month: 'short' }) : `${String(at.getHours()).padStart(2, '0')}:00`;
      ticks.push({ t: at.getTime() / 1000, label });
    }
    if (days) at.setDate(at.getDate() + 1);
    else at.setHours(at.getHours() + 1);
  }
  return ticks;
}

/** What a way in is called, on one line. */
export const wayName = ({ link, name, site }: Pick<Way, 'link' | 'name' | 'site'>): string => (
  link ? `/${link}${name ? `: ${name}` : ''}` : site || 'Directly, or not told');
