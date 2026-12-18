# Provenance

Where every input came from, how the output was made, and how to check it. Written December 18, 2026.

## Inputs

| File | What | Made or retrieved | SHA-256 |
|---|---|---|---|
| `data/events.csv` | 38 steps, 1990 – December 17, 2026, each with its sources (title and link) and media. Written from the sources linked in it, read December 18, 2026. The 2005–2009 steps follow the DOJ Office of Professional Responsibility's executive summary (November 2020) | Dec 18, 2026 | `ff19c5f3e5b76c85d3c258227f25965a0344c5b4e61d3965e66bde415a8691d7` |
| `data/flows.csv` | 19 lines: places, evidence tier, meaning, label and tag | Dec 18, 2026 | `63bb27b15d67145ceae51fbdc3e7e0bc9b292a8cea5090947d86df017a33449a` |
| `data/places.csv` | 33 places, geocoded with Nominatim (OpenStreetMap; ids in each note) and, for the county stockade, Overture Maps places (release `2026-11-18.0`). Offices the sources do not locate are placed approximately; the note says so | Dec 18, 2026 | `d0fc0a07fca2c6de6b604a3d81d6752b4a3fff4bf907c836acc8feefe2ebf075` |
| `data/overture.csv` | Overture Maps buildings, release `2026-11-18.0`, within about 250 m of 22 sites (see `tools/fetch_buildings.sql`); not the Palm Beach house (demolished 2021) or the stockade (located after the fetch) | Dec 18, 2026 | `1f903f301f210d025d97256da827a0f92d8cba5d54eaf6416ef3004fabdea8c6` |

Pictures are linked from Wikimedia Commons, not copied: Little Saint James (Navin75, CC BY-SA 2.0), 9 East 71st
Street (Jim.henderson, CC BY-SA 4.0), and the US Marshals Service booking photo of July 8, 2019 (public domain).
Credits are under each picture. No press photographs are used.

## Sources that could not be read or confirmed

- congress.gov (403) and the SDNY press releases (empty to automated readers): the Transparency Act's votes are
  taken from NPR and JURIST instead.
- The DOJ OIG report's web page returned 404; its PDF (report 23-085) is linked, with NPR's account.
- Wikipedia was read in part; facts used from it are attributed to it in the step text ("Wikipedia reports").
- The 1996 FBI form is cited through the Guardian's and KOMO's reporting on the December 2025 release.

## Steps

```
duckdb < tools/fetch_buildings.sql      # data/overture.csv (DuckDB; took 1 h 47 min on Dec 18, 2026)
python3 tools/build.py                   # data.js, with checks on places, dates, kinds, tiers and links
python3 tests/test_build.py              # the build refuses bad rows
```
