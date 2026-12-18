"""Build data.js from the tables in data/.

  python3 tools/build.py

Reads places.csv, events.csv, flows.csv, people.csv, flights.csv, airports.csv and overture.csv; checks that every reference resolves, every date
parses and every source has a link; writes data.js. Exits with a message on the first problem, so a bad row
never reaches the page.
"""
import csv, json, re, sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'

KINDS = {'property', 'report', 'ruling', 'case', 'deal', 'custody', 'victims', 'office', 'press', 'probe', 'money',
         'files', 'abroad', 'people', 'travel'}
PEOPLE = {'convicted', 'fell', 'known', 'decided', 'spoke'}
PLACE_KINDS = {'property', 'state', 'court', 'jail', 'press', 'airport', 'bank', 'place', 'abroad'}
TIERS = {'record', 'reported', 'unverified'}
LINES = {'report', 'case', 'deal', 'custody', 'victims', 'oversight', 'money', 'abroad'}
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
    'video|YouTube id|label' or 'image|url|caption|link'."""
    out = []
    for item in filter(None, (x.strip() for x in text.split(';;'))):
        f = [x.strip() for x in item.split('|')]
        if f[0] == 'video' and len(f) == 3 and re.fullmatch(r'[\w-]{11}', f[1]):
            out.append({'video': f[1], 'label': f[2]})
        elif f[0] == 'image' and len(f) == 4 and f[1].startswith('https://') and f[3].startswith('https://'):
            out.append({'image': f[1], 'label': f[2], 'link': f[3]})
        else:
            fail(f'{where}: bad media item {item!r}')
    return out


def events(pl):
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
        if r['logs']:
            e['logs'] = r['logs'].split('..')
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


def logs():
    # Every logged flight: [date, from, to, Epstein listed (1 yes, 0 no, -1 no passenger list)]. No one else is named.
    ap = {r['code']: [r['city'], float(r['lat']), float(r['lon'])] for r in rows('airports.csv')}
    listed = {'yes': 1, 'no': 0, '': -1}
    legs = []
    for r in rows('flights.csv'):
        date.fromisoformat(r['date'])
        if set(r) != {'date', 'aircraft', 'flight', 'from', 'to', 'epstein'} or r['epstein'] not in listed:
            fail(f'flights.csv: unexpected column or value in {r}')
        legs.append([r['date'], r['from'], r['to'], listed[r['epstein']]])
    return {'airports': ap, 'legs': legs}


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
    ev = events(pl)
    fl = flows(pl, ev)
    fp = footprints()
    lg = logs()
    who = people(ev)
    body = json.dumps({'places': pl, 'events': ev, 'flows': fl, 'people': who, 'logs': lg, 'buildings': fp},
                      ensure_ascii=False, separators=(',', ':'))
    (ROOT / 'data.js').write_text('// Built by tools/build.py from data/. Do not edit.\nwindow.DATA = ' + body + ';\n', encoding='utf-8')
    print(f'{len(ev)} events, {len(fl)} flows, {len(lg['legs'])} flights, {len(fp)} footprints, {len(body)//1024} KB')


if __name__ == '__main__':
    main()
