"""Hämta öppna tidsserier och kontrollera täckning innan publicering."""
import csv
import json
import time
from datetime import date, timedelta
from pathlib import Path
from urllib.request import urlopen
from concurrent.futures import ThreadPoolExecutor

DATA = Path('data')
START = '2021-01-01'
DAILY = 'DEXSDUS DEXUSEU DTWEXBGS DGS2 DGS10'.split()
MONTH = 'NBSEBIS NBUSBIS IR3TIB01SEM156N IR3TIB01USM156N IRLTLT01SEM156N GS10'.split()
SE = ['SEGVB2YC', 'SEGVB10YC']


def fetch(series):
    for attempt in range(3):
        try:
            if series in SE:
                url = f'https://api.riksbank.se/swea/v1/Observations/{series}/{START}/{date.today()}'
                with urlopen(url, timeout=40) as f:
                    values = [(r['date'][:10], r['value']) for r in json.load(f)]
            else:
                url = f'https://fred.stlouisfed.org/graph/fredgraph.csv?id={series}&cosd={START}'
                with urlopen(url, timeout=40) as f:
                    rows = csv.reader(f.read().decode('utf-8-sig').splitlines())
                    assert next(rows)[1] == series
                    values = list(rows)
            out = {k:float(v) for k,v in values if k >= START and v not in (None,'','.')}
            age = (date.today()-date.fromisoformat(max(out))).days
            limit = 100 if series in MONTH else 16
            if age > limit or age < 0 or min(out) > '2021-01-15':
                raise ValueError(f'{series} täckning {min(out)} till {max(out)}')
            if not all(-10 < v < 500 for v in out.values()):
                raise ValueError('Ogiltiga tal')
            return out
        except Exception as exc:
            if attempt == 2:
                raise RuntimeError(f'{series}: {exc}') from exc
            time.sleep(3*(attempt+1))


def save(name, ids, cols):
    path = DATA / name
    if path.exists():
        with path.open() as f:
            old = list(csv.DictReader(f))
        for key in ids:
            before = [r['date'] for r in old if r[key]]
            if before and (max(cols[key]) < max(before) or len(cols[key]) < .99*len(before)):
                raise ValueError(f'Förlust av data för {key}')
    dates = sorted(set().union(*(cols[k] for k in ids)))
    temp = path.with_suffix('.tmp')
    with temp.open('w',newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(['date',*ids])
        for day in dates:
            w.writerow([day,*(cols[k].get(day,'') for k in ids)])
    temp.replace(path)


def update():
    errors = []
    for name,ids in [('daily.csv',DAILY),('monthly.csv',MONTH),('sweden.csv',SE)]:
        try:
            with ThreadPoolExecutor(max_workers=2) as pool:
                cols = dict(zip(ids,pool.map(fetch,ids)))
            save(name,ids,cols)
        except Exception as exc:
            if ids == DAILY:
                raise
            errors.append(str(exc))
            print('::warning::',exc)
    (DATA/'status.json').write_text(json.dumps(errors,ensure_ascii=False))


if __name__ == '__main__':
    update()
