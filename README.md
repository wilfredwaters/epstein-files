# Told in 1996: Jeffrey Epstein, the Deal and the Files

How police, prosecutors, jailers and the Justice Department handled reports about Jeffrey Epstein: an FBI
complaint in September 1996, the Palm Beach police case of 2005, the federal case and its 60-count draft
indictment, the 2007 non-prosecution agreement made without telling victims, less than 13 months in a county
jail with work release, the 2019 arrest and death in federal custody, Ghislaine Maxwell's conviction, the
victims' court fight, and the fight over the Epstein files to December 2026. On a 3D globe and a timeline,
71 steps, every one with its sources.

It also draws every flight in the released flight logs, 1,490 of them from 1995 to 2015, as arcs between airports.
The Trump campaign's three flights of August 10, 2024 on Epstein's former jet (N550GP) are drawn from the plane's own
position reports (adsb.lol, ODbL; `tools/jet.py`).
Passenger names were dropped before the data reached this repo, except Epstein, Ghislaine Maxwell, Virginia Giuffre
and 24 public figures (`data/figures.csv`) whose flights court records or news reports already discuss. For each the map
gives flights, hours aboard with Epstein, the scanned log page (`data/scans.csv`), press sources and their answer. The People tab names only people whom a court, a
regulator, an official record or major news reports already discuss in this connection, with their answer. Being
named, or being on a plane, is not evidence of a crime. Survivors are named only where they went to court or the press under their own names.

Open `index.html` through a local server: `python3 -m http.server 8783 --bind 127.0.0.1`.
Data: edit `data/*.csv`, then `python3 tools/build.py`. See `PROVENANCE.md`.
Phone layout check: `tests/phone.html#<step id>`.

Content warning: sexual abuse of minors, suicide.
