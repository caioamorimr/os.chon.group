export type Point = [string, number];
export type Period = 'daily' | 'weekly' | 'monthly';
export type Bar = { key: string; start: string; value: number };

const DAY = 86400000;

// All dates are UTC, as in the SourceForge API.
export const toUTC = (s: string): number => {
  const [y, m, d] = s.slice(0, 10).split('-').map(Number);
  return Date.UTC(y, m - 1, d);
};
export const iso = (ms: number): string => new Date(ms).toISOString().slice(0, 10);

/** One entry per day between start and end, with zeros where there were no downloads. */
export function fillDaily(points: Point[], start: string, end: string): Point[] {
  const map = new Map<string, number>();
  for (const [d, n] of points) {
    const k = d.slice(0, 10);
    map.set(k, (map.get(k) ?? 0) + n);
  }
  const out: Point[] = [];
  for (let t = toUTC(start); t <= toUTC(end); t += DAY) {
    const k = iso(t);
    out.push([k, map.get(k) ?? 0]);
  }
  return out;
}

export const lastDays = (daily: Point[], days: number | null): Point[] => (days ? daily.slice(-days) : daily);
export const sum = (pts: Point[]): number => pts.reduce((a, [, n]) => a + n, 0);

export function aggregate(daily: Point[], period: Period): Bar[] {
  if (period === 'daily') return daily.map(([d, n]) => ({ key: d, start: d, value: n }));
  const out = new Map<string, Bar>();
  for (const [d, n] of daily) {
    let key: string;
    let start: string;
    if (period === 'monthly') {
      key = d.slice(0, 7);
      start = key + '-01';
    } else {
      const t = toUTC(d);
      const dow = (new Date(t).getUTCDay() + 6) % 7; // Monday = 0
      start = iso(t - dow * DAY);
      key = start;
    }
    const b = out.get(key);
    if (b) b.value += n;
    else out.set(key, { key, start, value: n });
  }
  return [...out.values()];
}

/** Round the axis maximum up to a "nice" number with about four steps. */
export function niceScale(max: number): { top: number; step: number } {
  if (max <= 0) return { top: 4, step: 1 };
  const rough = max / 4;
  const pow = 10 ** Math.floor(Math.log10(rough));
  const f = rough / pow;
  const step = (f <= 1 ? 1 : f <= 2 ? 2 : f <= 5 ? 5 : 10) * pow;
  return { top: Math.ceil(max / step) * step, step };
}

export const topN = (pairs: [string, number][], n: number): [string, number][] =>
  [...pairs].sort((a, b) => b[1] - a[1]).slice(0, n);
