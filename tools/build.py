"""Build data.js from the tables in data/.

  python3 tools/build.py

Reads places.csv, events.csv, flows.csv, people.csv, figures.csv, flights.csv, scans.csv, airports.csv and overture.csv; checks that every reference resolves, every date
parses and every source has a link; writes data.js. Exits with a message on the first problem, so a bad row
never reaches the page.
"""
import csv, json, re, sys, math
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'

KINDS = {'property', 'report', 'ruling', 'case', 'deal', 'custody', 'victims', 'office', 'press', 'probe', 'money',
         'files', 'abroad', 'people', 'travel'}
PEOPLE = {'convicted', 'fell', 'known', 'decided', 'spoke'}
PLACE_KINDS = {'property', 'state', 'court', 'jail', 'press', 'airport', 'bank', 'place', 'abroad', 'neighbor'}
FIELDS = {'politics', 'business', 'science', 'stars'}   # the public figures on the flights, by field
TIERS = {'record', 'reported', 'unverified'}
LINES = {'report', 'case', 'deal', 'custody', 'victims', 'oversight', 'money', 'abroad'}
STEP_DEG = 0.02              # the jet's track: a point about every 2 km
COORD_DP = 5                 # footprint coordinates: about 1 m


def fail(msg):
    sys.exit('build.py: ' + msg)


def rows(name):
    with open(DATA / name, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def sources(text, where):
    # "label|url ;; label|url" -> [[label, url], ...]
    out = []
    for part in text.split(';;'):
        bits = part.strip().rsplit('|', 1)
        if len(bits) != 2 or not bits[1].startswith('http'):
            fail(f'{where}: a source without a link: {part!r}')
        out.append([bits[0].strip(), bits[1].strip()])
    return out


def places():
    out = {}
    for r in rows('places.csv'):
        if r['kind'] not in PLACE_KINDS:
            fail(f"place {r['key']}: unknown kind {r['kind']}")
        lat, lon = float(r['lat']), float(r['lon'])
        if not (-90 <= lat <= 90 and -180 <= lon <= 180):
            fail(f"place {r['key']}: coordinates out of range")
        out[r['key']] = {'name': r['name'], 'lat': lat, 'lon': lon, 'kind': r['kind'], 'note': r['note']}
    return out


def media(text, where):
    """Videos and pictures under a step's text, joined by ' ;; ':
    'video|YouTube id|label' (the id may end '?start=seconds') or 'image|url|caption|link'."""
    out = []
    for item in filter(None, (x.strip() for x in text.split(';;'))):
        f = [x.strip() for x in item.split('|')]
        if f[0] == 'video' and len(f) == 3 and (m := re.fullmatch(r'([\w-]{11})(?:\?start=(\d+))?', f[1])):
            out.append({'video': m[1], 'label': f[2], **({'start': int(m[2])} if m[2] else {})})
        elif f[0] == 'image' and len(f) == 4 and f[1].startswith('https://') and f[3].startswith('https://'):
            out.append({'image': f[1], 'label': f[2], 'link': f[3]})
        else:
            fail(f'{where}: bad media item {item!r}')
    return out


def figures():
    out = []
    for r in rows('figures.csv'):
        where = f"figure {r['key']}"
        if r['field'] not in FIELDS | {''}:
            fail(f"{where}: unknown field {r['field']}")
        f = {k: r[k] for k in ('key', 'name', 'field', 'role', 'note', 'after', 'step', 'photo', 'credit')}
        f['page'] = r['photo_page']
        f['sources'] = sources(r['sources'], where) if r['field'] else []
        if r['after']:
            f['afterSrc'] = sources(r['after_source'], where)[0]
            f['afterDate'] = r['after_date'] and date.fromisoformat(r['after_date']).isoformat()
        if r['field'] and not (r['role'] and r['note']):
            fail(f'{where}: no role or no answer')
        out.append(f)
    return out


def events(pl, only):
    out, last = [], ''
    for r in rows('events.csv'):
        where = 'event ' + r['id']
        date.fromisoformat(r['date'])
        if r['date'] < last:
            fail(f'{where}: out of date order')
        last = r['date']
        if r['kind'] not in KINDS:
            fail(f"{where}: unknown kind {r['kind']}")
        if r['place'] not in pl:
            fail(f"{where}: unknown place {r['place']}")
        e = {k: r[k] for k in ('id', 'date', 'shown', 'kind', 'place', 'title', 'text')}
        e['sources'] = sources(r['sources'], where)
        e['media'] = media(r.get('media', ''), where)
        e['also'] = (r.get('also') or '').split()
        bad = [k for k in e['also'] if k not in pl]
        if bad:
            fail(f'{where}: unknown also places {bad}')
        if r['logs'] == 'jet':
            e['jet'] = True
        elif r['logs']:
            span, _, who = r['logs'].partition(' +')
            e['logs'] = span.split('..')
            if who:
                if who not in only:
                    fail(f'{where}: unknown flight filter {who}')
                e['only'] = who
            if len(e['logs']) != 2 or not date.fromisoformat(e['logs'][0]) <= date.fromisoformat(e['logs'][1]):
                fail(f"{where}: bad log dates {r['logs']}")
        out.append(e)
    ids = [e['id'] for e in out]
    if len(set(ids)) != len(ids):
        fail('event ids repeat')
    return out


def flows(pl, ev):
    ids, out = {e['id'] for e in ev}, []
    for n, r in enumerate(rows('flows.csv'), 2):
        where = f'flows.csv line {n}'
        if r['event'] not in ids:
            fail(f"{where}: unknown event {r['event']}")
        legs = r['legs'].split('>')
        bad = [k for k in legs if k not in pl]
        if bad or len(legs) < 2:
            fail(f'{where}: bad legs {r["legs"]}')
        if r['tier'] not in TIERS or r['line'] not in LINES:
            fail(f'{where}: unknown tier or line')
        out.append({'event': r['event'], 'legs': legs, 'tier': r['tier'], 'line': r['line'], 'label': r['label'],
                    'tag': r.get('tag', ''), 'route': ''})
    return out


def people(ev):
    ids, out = {e['id'] for e in ev}, []
    for r in rows('people.csv'):
        if r['group'] not in PEOPLE or r['step'] not in ids:
            fail(f"person {r['name']}: unknown group or step")
        out.append(r)
    return out


def logs(fig):
    # Every logged flight: [date, from, to, Epstein listed (1 yes, 0 no, -1 no passenger list), the figures aboard (their
    # places in figures.csv), 1 if added from the scans or the press, 0 (no track), flight number, page of the scanned
    # logbook (0: none), hours in that logbook (null: not read)]. The last three only where a figure is aboard.
    ap, home = {}, {'US', 'VI', 'PR'}
    for r in rows('airports.csv') + rows('jet_airports.csv'):
        ap[r['code']] = [r['city'], float(r['lat']), float(r['lon']), int(r.get('country', 'US') not in home)]
    at = {f['key']: n for n, f in enumerate(fig)}
    scan = {(r['date'], r['flight'], r['from'], r['to']): (int(r['page']), float(r['hours']) if r['hours'] else None) for r in rows('scans.csv')}
    listed = {'yes': 1, 'no': 0, '': -1}
    legs, used = [], set()
    cols = {'date', 'aircraft', 'flight', 'from', 'to', 'epstein', 'with'}
    for r in rows('flights.csv') + rows('flights_added.csv'):
        date.fromisoformat(r['date'])
        who = r['with'].split()
        if set(r) - {'source'} != cols or set(who) - set(at) or r['epstein'] not in listed:
            fail(f'flights.csv: unexpected column or value in {r}')
        leg = [r['date'], r['from'], r['to'], listed[r['epstein']], [at[w] for w in who], int('source' in r)]
        if set(who) - {'maxwell'}:
            key = (r['date'], r['flight'], r['from'], r['to'])
            used.add(key)
            leg += [0, r['flight'], *scan.get(key, (0, None))]
        legs.append(leg)
    if set(scan) - used:
        fail(f'scans.csv: no such flight {sorted(set(scan) - used)[0]}')
    legs.sort(key=lambda l: l[0])
    return {'airports': ap, 'legs': legs}


def jet():
    # The campaign's day on Epstein's former jet: [date, from, to, -1, [], 0, [[lat, lon, meters above the airports], ...]].
    # The plane's own reports, evened out to a point every STEP_DEG so it moves steadily; gaps are joined straight.
    legs = {}
    for r in rows('jet.csv'):
        legs.setdefault((r['leg'], r['date'], r['from'], r['to']), []).append((float(r['lat']), float(r['lon']), int(r['alt_ft']) * 0.3048))
    out = []
    for (_, day, a, b), p in sorted(legs.items()):
        run = [0]
        for u, v in zip(p, p[1:]):
            run.append(run[-1] + math.hypot(v[0] - u[0], (v[1] - u[1]) * math.cos(math.radians(u[0]))))
        n, track, i = round(run[-1] / STEP_DEG), [], 0
        for k in range(n + 1):
            at = run[-1] * k / n
            while i < len(p) - 2 and run[i + 1] < at:
                i += 1
            f = (at - run[i]) / ((run[i + 1] - run[i]) or 1)
            lat, lon, alt = (u + (v - u) * f for u, v in zip(p[i], p[i + 1]))
            field = p[0][2] + (p[-1][2] - p[0][2]) * k / n
            track.append([round(lat, 4), round(lon, 4), max(0, round(alt - field))])
        out.append([day, a, b, -1, [], 0, track])
    return out


def footprints():
    # Overture footprints around the buildings the story stops at: outer rings, rounded; height where Overture has one.
    f = DATA / 'overture.csv'
    if not f.exists():
        return []
    out = []
    for r in rows('overture.csv'):
        g = json.loads(r['g'])
        polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        for p in polys:
            ring = [[round(x, COORD_DP), round(y, COORD_DP)] for x, y in p[0]]
            out.append({'r': ring, 'h': float(r['height']) if r['height'] else None})
    return out


def main():
    pl = places()
    fig = figures()
    ev = events(pl, FIELDS | {'commute'} | {f['key'] for f in fig})
    bad = [f['key'] for f in fig if f['step'] and f['step'] not in {e['id'] for e in ev}]
    if bad:
        fail(f'figures.csv: unknown step for {bad}')
    fl = flows(pl, ev)
    fp = footprints()
    lg = logs(fig)
    who = people(ev)
    jt = jet()
    body = json.dumps({'places': pl, 'events': ev, 'flows': fl, 'people': who, 'figures': fig, 'logs': lg, 'jet': jt, 'buildings': fp},
                      ensure_ascii=False, separators=(',', ':'))
    (ROOT / 'data.js').write_text('// Built by tools/build.py from data/. Do not edit.\nwindow.DATA = ' + body + ';\n', encoding='utf-8')
    print(f'{len(ev)} events, {len(fl)} flows, {sum(not l[5] for l in lg['legs'])} flights, {len(fp)} footprints, {len(body)//1024} KB')


if __name__ == '__main__':
    main()
