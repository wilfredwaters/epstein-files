"""The build refuses bad rows: a line to an unknown place, a step with no link, an unknown kind.

  python3 tests/test_build.py
"""
import shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(edit):
    # Copy the repo's tools and data, break one file, build.
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        shutil.copytree(ROOT / 'tools', t / 'tools')
        shutil.copytree(ROOT / 'data', t / 'data')
        edit(t / 'data')
        return subprocess.run([sys.executable, str(t / 'tools' / 'build.py')], capture_output=True, text=True)


def add_line(name, line):
    def edit(d):
        with open(d / name, 'a', encoding='utf-8') as f:
            f.write(line + '\n')
    return edit


ok = run(lambda d: None)
assert ok.returncode == 0, ok.stderr
assert '72 events' in ok.stdout, ok.stdout

bad = run(add_line('flows.csv', 'npa,usaomia>atlantis,record,deal,"nowhere",'))
assert bad.returncode != 0 and 'bad legs' in bad.stderr, bad.stderr

nolink = run(add_line('events.csv', 'zz,2026-12-31,,files,doj,T,X,a source without a link,,,'))
assert nolink.returncode != 0 and 'without a link' in nolink.stderr, nolink.stderr

kind = run(add_line('events.csv', 'zz,2026-12-31,,rumor,doj,T,X,A|https://example.org,,,'))
assert kind.returncode != 0 and 'unknown kind' in kind.stderr, kind.stderr

who = run(add_line('people.csv', 'guilty,A Name,Role,Record,npa'))
assert who.returncode != 0 and 'unknown group' in who.stderr, who.stderr

dates = run(add_line('events.csv', 'zz,2026-12-31,,files,doj,T,X,A|https://example.org,,,2020-01-02..2020-01-01'))
assert dates.returncode != 0 and 'bad log dates' in dates.stderr, dates.stderr

# No other passenger reaches the repo: the tables have these columns, and the last holds only keys of data/figures.csv.
head = (ROOT / 'data' / 'flights.csv').read_text(encoding='utf-8').splitlines()[0]
assert head == 'date,aircraft,flight,from,to,epstein,with', head

letter = run(add_line('flights.csv', '2001-01-01,N908JE,1,TEB,PBI,yes,somebody'))
assert letter.returncode != 0 and 'unexpected column or value' in letter.stderr, letter.stderr

answer = run(add_line('figures.csv', 'x,A Name,politics,Role,,,,,,A|https://example.org,,,,'))
assert answer.returncode != 0 and 'no answer' in answer.stderr, answer.stderr

page = run(add_line('scans.csv', '2001-01-01,1,TEB,PBI,79,2.4'))
assert page.returncode != 0 and 'no such flight' in page.stderr, page.stderr

print('build tests pass')
