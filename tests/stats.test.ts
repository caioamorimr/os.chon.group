import { test } from 'node:test';
import assert from 'node:assert/strict';
import { fillDaily, aggregate, niceScale, topN, sum, lastDays, toUTC, iso } from '../src/lib/stats.ts';

test('toUTC / iso round-trip', () => {
  assert.equal(iso(toUTC('2026-12-03')), '2026-12-03');
  assert.equal(iso(toUTC('2026-12-03T23:59:59Z')), '2026-12-03');
});

test('fillDaily fills gaps with zeros and merges duplicate days', () => {
  const out = fillDaily([['2026-01-01', 2], ['2026-01-01T10:00', 3], ['2026-01-03', 1]], '2026-01-01', '2026-01-04');
  assert.deepEqual(out, [['2026-01-01', 5], ['2026-01-02', 0], ['2026-01-03', 1], ['2026-01-04', 0]]);
});

test('aggregate weekly starts on Monday', () => {
  // 2026-12-03 is a Thursday; its week starts on Monday 2026-11-30
  const bars = aggregate([['2026-12-03', 4], ['2026-12-06', 1], ['2026-12-07', 2]], 'weekly');
  assert.deepEqual(bars.map((b) => [b.start, b.value]), [['2026-11-30', 5], ['2026-12-07', 2]]);
});

test('aggregate monthly groups by month', () => {
  const bars = aggregate([['2026-11-30', 1], ['2026-12-01', 2], ['2026-12-31', 3]], 'monthly');
  assert.deepEqual(bars.map((b) => [b.key, b.value]), [['2026-11', 1], ['2026-12', 5]]);
});

test('niceScale returns a top that covers the max', () => {
  for (const max of [0, 1, 7, 99, 1234, 50000]) {
    const { top, step } = niceScale(max);
    assert.ok(top >= max && step > 0, `max=${max} top=${top} step=${step}`);
  }
});

test('topN sorts descending and limits', () => {
  assert.deepEqual(topN([['a', 1], ['b', 3], ['c', 2]], 2), [['b', 3], ['c', 2]]);
});

test('sum / lastDays', () => {
  const pts: [string, number][] = [['2026-01-01', 1], ['2026-01-02', 2], ['2026-01-03', 3]];
  assert.equal(sum(pts), 6);
  assert.equal(sum(lastDays(pts, 2)), 5);
  assert.equal(lastDays(pts, null).length, 3);
});
