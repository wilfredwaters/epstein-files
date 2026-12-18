"""Cut the campaign's three flights of August 10, 2024 out of N550GP's position reports.

  python3 tools/jet.py <folder>

The folder holds adsb.lol's trace_full_a7000f.json for August 10 and 11, 2024 (UTC), as 10.json and 11.json. They come
from the daily archives at github.com/adsblol/globe_history_2024 (traces/0f/). a7000f is the plane's transponder address.
Writes data/jet.csv (every airborne report, with the two airports as ends) and data/jet_airports.csv.
"""
import csv, gzip, json, sys
from datetime import datetime, timezone
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / 'data'
HEX = 'a7000f'
AIRPORTS = {'BZN': ('Bozeman', 45.7775, -111.153, 4473), 'JAC': ('Jackson Hole', 43.6073, -110.7377, 6451),
            'ASE': ('Aspen', 39.2232, -106.869, 7820), 'DEN': ('Denver', 39.8617, -104.6731, 5434)}
# From, to, and the window (UTC) that holds the leg. All three are August 10 in Mountain time.
LEGS = [('BZN', 'JAC', '2024-08-10T06:00', '2024-08-10T07:00'), ('JAC', 'ASE', '2024-08-10T21:00', '2024-08-10T23:30'),
        ('ASE', 'DEN', '2024-08-11T01:00', '2024-08-11T02:30')]


def utc(s):
    return datetime.fromisoformat(s).replace(tzinfo=timezone.utc).timestamp()


def reports(folder):
    out = []
    for name in ('10.json', '11.json'):
        raw = (Path(folder) / name).read_bytes()
        j = json.loads(gzip.decompress(raw) if raw[:2] == b'\x1f\x8b' else raw)
        if j['icao'] != HEX:
            sys.exit(f"{name}: plane {j['icao']}, not {HEX}")
        out += [(j['timestamp'] + p[0], p[1], p[2], p[3]) for p in j['trace'] if isinstance(p[3], (int, float))]
    return sorted(out)


def main(folder):
    pts, out = reports(folder), []
    for n, (a, b, t0, t1) in enumerate(LEGS, 1):
        mine = [p for p in pts if utc(t0) <= p[0] <= utc(t1)]
        if not mine:
            sys.exit(f'{a}-{b}: no reports')
        row = lambda time, lat, lon, alt: [n, '2024-08-10', a, b, time, f'{lat:.4f}', f'{lon:.4f}', int(alt)]
        out.append(row('', *AIRPORTS[a][1:]))
        out += [row(datetime.fromtimestamp(t, timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), lat, lon, alt) for t, lat, lon, alt in mine]
        out.append(row('', *AIRPORTS[b][1:]))
        gap = max(q[0] - p[0] for p, q in zip(mine, mine[1:])) / 60
        print(f'{a}-{b}: {len(mine)} reports, longest gap {gap:.0f} min')
    for name, head, rows in (('jet.csv', ['leg', 'date', 'from', 'to', 'time', 'lat', 'lon', 'alt_ft'], out),
                             ('jet_airports.csv', ['code', 'city', 'lat', 'lon'], [[k, *v[:3]] for k, v in AIRPORTS.items()])):
        with open(DATA / name, 'w', newline='', encoding='utf-8') as f:
            w = csv.writer(f, lineterminator='\n')
            w.writerow(head)
            w.writerows(rows)


if __name__ == '__main__':
    main(*sys.argv[1:])
