# Provenance

Where every input came from, how the output was made, and how to check it. Written December 18, 2026.

## Inputs

| File | What | Made or retrieved | SHA-256 |
|---|---|---|---|
| `data/events.csv` | 50 steps, 1990 – December 17, 2026, each with its sources (title and link), media and, for flight steps, a span of log dates. The 2005–2009 steps follow the DOJ Office of Professional Responsibility's executive summary (November 2020). Steps on people were written from search summaries of the linked reports, not all read in full | Dec 18, 2026 | `511610dae403c7f1d33dc4dc76f2acf55629802fd055bf8dfb933d733c9f4ef7` |
| `data/flows.csv` | 20 lines: places, evidence tier, meaning, label and tag | Dec 18, 2026 | `4aac9bccd06a1680bd039ea2bf6f485898dffa01c2cf82971d252d29dc031824` |
| `data/places.csv` | 42 places, geocoded with Nominatim (OpenStreetMap; ids in each note) and, for the county stockade, Overture Maps places (release `2026-11-18.0`). Offices the sources do not locate are placed approximately; the note says so | Dec 18, 2026 | `4daee20ffaccaab95aa682e674849603cf770bf62ba5ad87fd1b2bae49259096` |
| `data/people.csv` | 15 people: role, what is on the record, their answer, and the step with the sources | Dec 18, 2026 | `a7035dbfa070344cecb5c4bbfa76f489fb56092ff013526eea1c5f9e94d9b58c` |
| `data/flights.csv` | 1,490 flights, one row each: date, aircraft, flight number, airports, and whether Epstein was listed (blank: no passenger list). Made by `tools/flights.py` from `flights.json` in github.com/valinux/flight-logs-explorer, commit fad8620 (no license stated; only facts are taken). Every other passenger is dropped | Dec 18, 2026 | `3316d45d6c9864c7602ab2bab364edd3dd05691b690ff221d2d7dddfab3413c2` |
| `data/airports.csv` | 172 airports from OurAirports (public domain); three placed by hand, listed in `tools/flights.py` | Dec 18, 2026 | `b7ccde4f2ea6fd8ddcc16035abd4a3a2fe07559356574b06ff15144b9a56d5ec` |
| `data/overture.csv` | Overture Maps buildings, release `2026-11-18.0`, within about 250 m of 22 sites (see `tools/fetch_buildings.sql`); not the Palm Beach house (demolished 2021) or the stockade (located after the fetch) | Dec 18, 2026 | `1f903f301f210d025d97256da827a0f92d8cba5d54eaf6416ef3004fabdea8c6` |

Pictures are linked from Wikimedia Commons, not copied: Little Saint James (Navin75, CC BY-SA 2.0), 9 East 71st
Street (Jim.henderson, CC BY-SA 4.0), and the US Marshals Service booking photo of July 8, 2019 (public domain).
Credits are under each picture. No press photographs are used.

## Checks on the flights

- A second transcription, github.com/colinB890/Epstein_Flights, has 1,508 flights and near-equal counts in every year.
  The two may share an origin, so this is a weak check. Nothing was compared with the scanned pages.
- The log matches the trip to Africa in September 2002 that Bill Clinton's spokesman confirmed.
- 13 flights use a code that matches no airport, or one that cannot be right (`UNPLACED`); they are counted, not drawn.
- Two flights of January 13, 2001 and 2002 share a number and route: one is probably a misdated copy. Both are kept.

## Sources that could not be read or confirmed

- congress.gov (403) and the SDNY press releases (empty to automated readers): the Transparency Act's votes are
  taken from NPR and JURIST instead.
- The DOJ OIG report's web page returned 404; its PDF (report 23-085) is linked, with NPR's account.
- Wikipedia was read in part; facts used from it are attributed to it in the step text ("Wikipedia reports").
- The 1996 FBI form is cited through the Guardian's and KOMO's reporting on the December 2025 release.

## Steps

```
duckdb < tools/fetch_buildings.sql      # data/overture.csv (DuckDB; took 1 h 47 min on Dec 18, 2026)
python3 tools/flights.py flights.json airports.csv   # data/flights.csv, data/airports.csv, no passengers
python3 tools/build.py                   # data.js, with checks on places, dates, kinds, tiers and links
python3 tests/test_build.py              # the build refuses bad rows
```
