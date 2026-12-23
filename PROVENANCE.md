# Provenance

Where every input came from, how the output was made, and how to check it. Written December 18, 2026.

## Inputs

| File | What | Made or retrieved | SHA-256 |
|---|---|---|---|
| `data/events.csv` | 71 steps, 1990 – December 17, 2026, each with its sources (title and link), media and, for flight steps, a span of log dates. The 2005–2009 steps follow the DOJ Office of Professional Responsibility's executive summary (November 2020). Steps on people were written from search summaries of the linked reports, not all read in full | Dec 18, 2026 | `ec1d65971199b251f14d399154b8f4683b5ac4f578ed3ae5740d14c524ff6744` |
| `data/flows.csv` | 20 lines: places, evidence tier, meaning, label and tag | Dec 18, 2026 | `4aac9bccd06a1680bd039ea2bf6f485898dffa01c2cf82971d252d29dc031824` |
| `data/places.csv` | 57 places, geocoded with Nominatim (OpenStreetMap; ids in each note) and, for the county stockade, Overture Maps places (release `2026-11-18.0`) and, for airports, OurAirports. Offices the sources do not locate are placed approximately; the note says so | Dec 18, 2026 | `98ac939f2f4116b204958ffa2910fe7b622caed72e65fa31dd6385c46fd4297e` |
| `data/people.csv` | 20 people: role, what is on the record, their answer, and the step with the sources | Dec 18, 2026 | `4cf3ef3667352c2391d9197c4c96455ea01059a3b246aef38a99b27057fceee3` |
| `data/jet.csv` | N550GP's 382 airborne position reports on the three campaign flights of August 10, 2024, plus each end's airport, from adsb.lol's daily archives (ODbL), releases `v2024.08.10-planes-readsb-prod-0` and `v2024.08.11-planes-readsb-prod-0`, file `traces/0f/trace_full_a7000f.json` (SHA-256 `bcee98c48db54405939fb9ae117ee9758ea08dd0935537ff62654a03c0d4f7fe` and `e5dbcc0304f88c70c1a371d91325425d1da3ca07b4c1f02359ba75831c35e12c`). Made by `tools/jet.py`. Longest gap: 19 minutes, Jackson Hole to Aspen | Dec 18, 2026 | `913541189d82a554f919147b0ccc32db66ed8b4708ab75808ecc8ca431a2481a` |
| `data/jet_airports.csv` | Those flights' four airports | Dec 18, 2026 | `373624dd56903c955493aa48346d159fdd8f02fab98413cdb7f639a53fb848d4` |
| `data/flights.csv` | 1,490 flights, one row each: date, aircraft, flight number, airports, and whether Epstein was listed (blank: no passenger list). Made by `tools/flights.py` from `flights.json` in github.com/valinux/flight-logs-explorer, commit fad8620 (no license stated; only facts are taken). `with` holds keys of `figures.csv`; every other passenger is dropped. Corrected from the scans: Ron Burkle is not on flight 139, and GVAL is GVAC, Cape Verde | Dec 18, 2026 | `730f8eab6f56c7eb072cbc1af8e46a14dcbf48f656049c74d974e711b8d3c143` |
| `data/figures.csv` | 26 people on the flights: 24 public figures by field, with role, their answer, what is reported after the 2008 conviction, sources, the spelling the transcription uses, and a portrait from Wikimedia Commons with its credit; and Maxwell and Giuffre | Dec 18, 2026 | `0a194af4f7f26be3d9c01021bcad554e8b71ee5b5c247d8a3863940d1c969944` |
| `data/scans.csv` | For each of their flights, the page of trial exhibit 662-RR and the hours the pilot logged, read by eye from the scans. The links open that page at archive.org (item `epstein-flight-logs-released-in-usa-vs-maxwell`, the same file). Hours not read for 16 of Virginia Giuffre's flights | Dec 18, 2026 | `74304e9a91398543f5274ba5e2dcc73e2cb1332e20dd6febebaaac99060ac783` |
| `data/flights_added.csv` | 26 flights missing from, or incomplete in, that transcription, each with its source: 25 read from the scanned logbook, most from before the transcription starts, and one (Luton to Edinburgh, September 1, 2006) from press reports only. Drawn in the steps about people, not counted in the 1,490 | Dec 18, 2026 | `ab63df9db9d01e8574b3eab900afd1599ffd49552fcb256934735595bfa2c0a0` |
| `data/airports.csv` | 176 airports from OurAirports (public domain); three placed by hand, listed in `tools/flights.py` | Dec 18, 2026 | `7015301f6e1056148eff38f0ead2fd40f5283a3e5892774aa98fd5ecc20117c1` |
| `data/overture.csv` | Overture Maps buildings, release `2026-11-18.0`, within about 250 m of 22 sites (see `tools/fetch_buildings.sql`); not the Palm Beach house (demolished 2021) or the stockade (located after the fetch) | Dec 18, 2026 | `1f903f301f210d025d97256da827a0f92d8cba5d54eaf6416ef3004fabdea8c6` |

Pictures are linked from Wikimedia Commons, not copied: Little Saint James (Navin75, CC BY-SA 2.0), 9 East 71st
Street (Jim.henderson, CC BY-SA 4.0), and the US Marshals Service booking photo of July 8, 2019 (public domain).
Portraits are in `figures.csv`. Credits are under each picture. The photograph of Prince Andrew, Virginia Giuffre and
Ghislaine Maxwell is under copyright, not freely licensed: it is linked, unedited, from Wikipedia, which shows it as fair use.
No freely licensed portrait was found for Thomas Pritzker or Ron Burkle.

## Checks on the flights

- A second transcription, github.com/colinB890/Epstein_Flights, has 1,508 flights and near-equal counts in every year.
  The two may share an origin, so this is a weak check. The scanned pages were compared only for the trips below.
- The log matches the trip to Africa in September 2002 that Bill Clinton's spokesman confirmed.
- Trips with their own step were read against the scanned pilot's logbook, trial exhibit 662-RR
  (https://www.epsteinarchive.org/docs/flight-logs/), pages 18, 24, 27, 37, 43, 45, 59, 62, 74, 78, 80, 93 to 96, 100, 105, 108 and 117. The other flights were not.
- Donald Trump's eight flights match ABC News's list of July 2025, leg by leg. The prosecutor's email dates eight to 1993–96;
  in the logbook seven fall in 1993–95 and the eighth is January 5, 1997.
- Larry Summers's flight of December 21, 2005 is past the end of that logbook: transcription and Harvard Crimson only.
- John Glenn: the logbook gives only the name. Law & Crime's identification and the 1992 donation were read in search results;
  the page itself refuses automated readers (403).
- Counts by person and by weekday are this map's own, from the transcription. A name in a log shows who the pilot wrote down.
- 11 flights use a code that matches no airport, or one that cannot be right (`UNPLACED`); they are counted, not drawn.
- Two flights of January 13, 2001 and 2002 share a number and route: one is probably a misdated copy. Both are kept.

## Checks on the people

- Each public figure's flights were read on the scanned page, except four flights of late 2005 (past its end) and the 2006 one (press).
- Hours: page 96's entries add up to the pilot's own page total, 62.5. Hours with Epstein add only flights that list him.
- Days to the law count from September 3, 1996 (FBI form), March 30, 2005 (a detective was investigating, per a Justice
  Department report quoted in the press; read in search results), July 19, 2006 (indictment) and June 30, 2008 (plea).
- Contact after 2008 is as the linked source reports it. "None reported" means none in the sources used here, not none.
- Left out, because nothing found confirms who the name is or why it matters: "Chuck Schumi", Sandy Berger, Oliver "Sachs",
  Paul Mellon, Jerry Goldsmith, Henry Rosovsky, Henry Jarecki, Tom McMillen, Leslie Gelb, Lynn Forester, Alan Greenberg and
  Clinton's aides. Sarah Ferguson is left out because the pilot wrote that she was met on the ground in Nassau, not aboard.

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

## Tom McMillen (December 23, 2026)

- Flights 278 (DCA–FTY) and 279 (FTY–PBI), January 29, 1993, N908JE, read by eye from trial exhibit 662-RR, page 17 (archive.org page n16): remarks "Jeffrey, Tommy Quinn, Tom McMillan (Congressman), J.L. ..." (the last name is hard to read and not used). Hours 1.6 and 1.2. Missing from the valinux transcription; added to `flights_added.csv` and `scans.csv`.
- FTY (Fulton County Airport-Brown Field) added by hand to `airports.csv` from Nominatim (OSM way 1008838834); a rerun of tools/flights.py would drop it.
- Portrait: Wikimedia Commons, Charles_Thomas_McMillen.jpg, U.S. House of Representatives, public domain.
- His answer and the 2010s email: Pablo Torre's reporting only (episode of Dec 2, 2025; HoopsHype). The email is not seen for this map.
