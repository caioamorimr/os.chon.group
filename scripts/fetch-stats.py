#!/usr/bin/env python3
"""Fetch chonOS download statistics from the SourceForge Download Stats API.

Writes one stats.json that the /stats/ page reads. Python 3 standard library only.

Usage:
  python3 scripts/fetch-stats.py --out /var/www/os.chon.group/stats.json
  python3 scripts/fetch-stats.py --out stats.json --debug   # also saves the first raw response

Run it once a day, for example with cron:
  17 4 * * * /usr/bin/python3 /opt/os-chon-group/scripts/fetch-stats.py --out /var/www/os.chon.group/stats.json

API (all dates UTC): https://sourceforge.net/p/forge/documentation/Download%20Stats%20API/
  optional params used here: period=daily (otherwise auto-selected from the range size),
  country_codes=true (2-letter codes, so the page can translate country names), os_by_country=false
  project:  /projects/<name>/files/stats/json?start_date=YYYY-MM-DD&end_date=YYYY-MM-DD
  one file: /projects/<name>/files/<path>/stats/json?...

If a request fails, or nothing could be parsed (--allow-empty overrides that), the existing stats.json is left untouched.
"""
import argparse, datetime as dt, json, os, sys, time, urllib.error, urllib.parse, urllib.request

PROJECT = 'chonos'
START = '2022-07-29'      # first day with downloads on the project
CHUNK_DAYS = 365          # one request per year; period=daily is requested explicitly
HERE = os.path.dirname(os.path.abspath(__file__))
MANIFEST = os.path.join(HERE, '..', 'src', 'data', 'manifest.json')


def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'os.chon.group-stats/1.0'})
    last = None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
            last = e
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(f'{url}: {last}')


def pairs(obj, *keys):
    """First matching key as a list of (name, count). Accepts [[name, n]] or [{name, count}]."""
    for k in keys:
        v = obj.get(k)
        if not isinstance(v, list):
            continue
        out = []
        for e in v:
            if isinstance(e, (list, tuple)) and len(e) >= 2:
                out.append((str(e[0]), int(e[1] or 0)))
            elif isinstance(e, dict):
                name = e.get('name') or e.get('label') or e.get('key') or e.get('date') or ''
                n = e.get('count', e.get('value', e.get('downloads', 0)))
                out.append((str(name), int(n or 0)))
        return out
    return []


def windows(start, end):
    s = dt.date.fromisoformat(start)
    e = dt.date.fromisoformat(end)
    while s <= e:
        w_end = min(s + dt.timedelta(days=CHUNK_DAYS - 1), e)
        yield s.isoformat(), w_end.isoformat()
        s = w_end + dt.timedelta(days=1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--start', default=START)
    ap.add_argument('--debug', action='store_true')
    ap.add_argument('--allow-empty', action='store_true', help='write the file even if no data was parsed')
    a = ap.parse_args()

    end = dt.datetime.now(dt.timezone.utc).date().isoformat()
    base = f'https://sourceforge.net/projects/{PROJECT}/files'
    daily, countries, oses = {}, {}, {}
    total, updated, first = 0, None, True

    for ws, we in windows(a.start, end):
        q = urllib.parse.urlencode({'start_date': ws, 'end_date': we, 'period': 'daily', 'os_by_country': 'false', 'country_codes': 'true'})
        data = get(f'{base}/stats/json?{q}')
        if first and a.debug:
            with open(a.out + '.raw-sample.json', 'w') as f:
                json.dump(data, f, indent=2)
            first = False
        for m in data.get('messages') or []:
            print('note:', m, file=sys.stderr)
        got = pairs(data, 'downloads', 'daily')
        for d, n in got:
            daily[d[:10]] = daily.get(d[:10], 0) + n
        for k, n in pairs(data, 'countries'):
            countries[k] = countries.get(k, 0) + n
        for k, n in pairs(data, 'oses', 'operating_systems'):
            oses[k] = oses.get(k, 0) + n
        total += int(data.get('total') or sum(n for _, n in got))
        updated = data.get('stats_updated') or updated
        time.sleep(1)

    # per image file, whole range
    files = {}
    try:
        manifest = json.load(open(MANIFEST))
        folder = manifest['base_url'].rstrip('/').split('/files/')[-1]
        q = urllib.parse.urlencode({'start_date': a.start, 'end_date': end})
        for img in manifest['images'].values():
            d = get(f"{base}/{folder}/{urllib.parse.quote(img['file'])}/stats/json?{q}")
            files[img['file']] = {'total': int(d.get('total') or 0)}
            time.sleep(1)
    except Exception as e:  # the page works without the per-file table
        print('warning: per-file stats skipped:', e, file=sys.stderr)

    if not daily and total == 0 and not a.allow_empty:
        # Most likely the API changed shape or failed softly. Do not replace a good file with an empty one.
        print('error: no daily data parsed; keeping the existing stats.json. '
              'Re-run with --debug and check the raw sample (or pass --allow-empty).', file=sys.stderr)
        sys.exit(2)

    out = {
        'generated': dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        'stats_updated': str(updated) if updated else None,
        'start_date': a.start,
        'end_date': end,
        'total': total,
        'daily': sorted([d, n] for d, n in daily.items()),
        'countries': sorted([[k, n] for k, n in countries.items()], key=lambda x: -x[1]),
        'oses': sorted([[k, n] for k, n in oses.items()], key=lambda x: -x[1]),
        'files': files,
    }
    tmp = a.out + '.tmp'
    with open(tmp, 'w') as f:
        json.dump(out, f, indent=1)
    os.replace(tmp, a.out)
    print(f'wrote {a.out}: total={total}, days={len(daily)}, countries={len(countries)}, oses={len(oses)}')


if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print('error:', e, file=sys.stderr)
        sys.exit(1)
