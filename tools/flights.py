"""Reduce a transcription of Epstein's flight logs to one row per flight, with no passengers.

  python3 tools/flights.py path/to/flights.json path/to/ourairports.csv

flights.json: github.com/valinux/flight-logs-explorer, one row per passenger per flight.
ourairports.csv: ourairports.com/data (public domain).
Writes data/flights.csv and data/airports.csv. Epstein is kept as yes, no or blank (blank: no passenger list). The
others whose flights the story tells are kept as a key of data/figures.csv in the last column. Every other name is
dropped here and never reaches the repo.
"""
import csv, json, sys
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / 'data'
DATE, TAIL, FROM, TO, FROM_NAME, TO_NAME, FLIGHT, FIRST, LAST, SOURCE = 1, 4, 7, 8, 9, 10, 11, 14, 15, 21

# Those whose flights court records or major news reports already discuss: data/figures.csv gives each a key and the
# name or names the transcription uses, misspellings included.
# The transcription says aboard, the scanned logbook says not: page 96, flight 139, "same as above less Ron Burkle".
NOT_ABOARD = {('2002-09-24', '139', 'burkle')}
# The same airport under an old, mistyped or local code.
ALIAS = {'TEb': 'TEB', 'TPQF': 'TQPF', 'KVQQ': 'VQQ', 'PBI-OFF': 'PBI', 'TIST-LSJ': 'LSJ', 'FAJS': 'FAOR', 'WRRR': 'WADD', 'GVAL': 'GVAC'}
# Airports the list has under another code, or not at all: name, city, latitude, longitude, country.
BY_HAND = {'PBI': ('Palm Beach International Airport', 'West Palm Beach', 26.68569, -80.09289, 'US'),
           'LSJ': ('Little Saint James (helicopter)', 'Little Saint James', 18.30042, -64.8262, 'VI'),
           'ZORRO': ('Zorro Ranch airstrip', 'Stanley, New Mexico', 35.26726, -105.96947, 'US')}
# Cities by the name the story uses.
CITY = {'TIST': 'St. Thomas', 'SAF': 'Santa Fe', 'LPAZ': 'Azores', 'EBBR': 'Brussels', 'LSGG': 'Geneva', 'JFK': 'JFK', 'EGGW': 'London Luton', 'EGYM': 'RAF Marham',
        'RJTA': 'Atsugi, Japan', 'WBSB': 'Brunei', 'WADD': 'Bali', 'EGPH': 'Edinburgh', 'GVAC': 'Cape Verde', 'ISM': 'Kissimmee', 'YIP': 'Detroit', 'HTO': 'East Hampton', 'FOK': 'Westhampton Beach', 'MIA': 'Miami'}
# Codes that match no airport, or one that cannot be right. These flights are counted but not drawn.
UNPLACED = {'TED', 'TGB', 'SBGK', 'MPPV', 'W47'}


def airports(path, need, us):
    by = {}
    with open(path, newline='', encoding='utf-8') as f:
        for r in csv.DictReader(f):
            for col in ('icao_code', 'gps_code', 'ident', 'local_code', 'iata_code'):
                if r[col]:
                    by.setdefault((col, r[col]), []).append(r)
    out = {}
    for code in sorted(need):
        if code in BY_HAND:
            out[code] = BY_HAND[code]
            continue
        cols = ('local_code', 'iata_code') if len(code) == 3 else ('icao_code', 'gps_code', 'ident')
        hits = [r for c in cols for r in by.get((c, code), []) if code not in us or r['iso_country'] == 'US']
        if not hits:
            sys.exit(f'flights.py: no airport for {code}')
        r = hits[0]
        city = CITY.get(code) or r['municipality'].split(',')[0].split(' (')[0]
        out[code] = (r['name'], city, round(float(r['latitude_deg']), 5), round(float(r['longitude_deg']), 5), r['iso_country'])
    return out


def figures():
    out = {}
    for r in csv.DictReader(open(DATA / 'figures.csv', newline='', encoding='utf-8')):
        for name in filter(None, r['logged'].split(';')):
            out[tuple(name.split('|'))] = r['key']
    return out


def main(log, airport_list):
    flights, aboard, us, known_as = {}, {}, set(), figures()
    for r in json.load(open(log, encoding='utf-8'))['rows']:
        a, b = (ALIAS.get(str(r[c]), str(r[c])) for c in (FROM, TO))
        for code, name in ((a, r[FROM_NAME]), (b, r[TO_NAME])):
            if str(name).endswith(', United States'):
                us.add(code)
        key = (r[DATE], r[TAIL], str(r[FLIGHT]), a, b)
        listed = r[SOURCE] == 'Flight Log'
        him = r[LAST] == 'Epstein' and r[FIRST] == 'Jeff'
        was = flights.get(key, '')
        who = known_as.get((str(r[FIRST]).strip(), str(r[LAST]).strip()))
        aboard.setdefault(key, set()).update({who} if who and (key[0], key[2], who) not in NOT_ABOARD else ())
        flights[key] = 'yes' if him or was == 'yes' else 'no' if listed else was
    need = {c for k in flights for c in k[3:]} - UNPLACED | {'EGPH', 'POU', 'CYMX'}   # only in flights_added.csv
    known = airports(airport_list, need, us)
    with open(DATA / 'airports.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['code', 'name', 'city', 'lat', 'lon', 'country'])
        w.writerows((c, *known[c]) for c in sorted(known))
    with open(DATA / 'flights.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['date', 'aircraft', 'flight', 'from', 'to', 'epstein', 'with'])
        w.writerows((*k, flights[k], ' '.join(sorted(aboard[k]))) for k in sorted(flights))
    drawn = sum(k[3] in known and k[4] in known for k in flights)
    print(f'{len(flights)} flights, {drawn} with both airports placed, {len(known)} airports')


if __name__ == '__main__':
    main(*sys.argv[1:])
