#!/usr/bin/env python3
"""Daily data build for The Economic Rhythm.

Pulls every series fresh from FRED (keyed API if FRED_API_KEY is set, keyless CSV otherwise)
plus the long-run monthly S&P 500 / earnings file, computes the transforms the page uses,
and writes data.json and a standalone copy of the page with the data inlined.

Pulling whole series each run (about 40 calls) is cheap and picks up every revision
(payroll revisions, GDP updates, seasonal-factor changes) without extra bookkeeping.
"""
import io, json, os, sys, time, datetime as dt
import numpy as np, pandas as pd, requests

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from content import IND, EVENTS, RHYMES, SETUP, TAGS, CHAPTERS, SIGNALS, TOPIC_SIGNAL, NOTE_DATE

KEY = os.environ.get('FRED_API_KEY', '').strip()
SHILLER = 'https://raw.githubusercontent.com/datasets/s-and-p-500/main/data/data.csv'
S = requests.Session()

def fred(sid):
    for attempt in range(4):
        try:
            if KEY and attempt < 2:  # keyed API first; fall back to the keyless download if it keeps failing
                r = S.get('https://api.stlouisfed.org/fred/series/observations',
                          params={'series_id': sid, 'api_key': KEY, 'file_type': 'json'}, timeout=30)
                r.raise_for_status()
                obs = r.json()['observations']
                s = pd.Series({pd.Timestamp(o['date']): (np.nan if o['value'] == '.' else float(o['value'])) for o in obs})
            else:
                r = S.get('https://fred.stlouisfed.org/graph/fredgraph.csv', params={'id': sid}, timeout=30)
                r.raise_for_status()
                d = pd.read_csv(io.StringIO(r.text)); d.columns = ['date', 'v']
                s = pd.Series(pd.to_numeric(d['v'], errors='coerce').values, index=pd.to_datetime(d['date']))
            if s.dropna().empty: raise ValueError('empty series ' + sid)
            return s.sort_index()
        except Exception as e:
            if attempt == 3: raise
            print(f'retry {sid}: {e}', flush=True); time.sleep(3 * (attempt + 1))

def main():
    ids = ['T10Y2Y','T10Y3M','UNRATE','U6RATE','SAHMREALTIME','ICSA','CCSA','CPIAUCSL','CPILFESL','PCEPILFE','PPIFIS',
           'FEDFUNDS','DFEDTARU','DFEDTARL','BAA10Y','BAMLH0A0HYM2','PAYEMS','A191RL1Q225SBEA','DGS10','DGS2','DFII10',
           'WTISPLC','VIXCLS','USREC','MORTGAGE30US']
    raw = {}
    for sid in ids:
        raw[sid] = fred(sid); print(f'{sid}: through {raw[sid].dropna().index[-1].date()}'); time.sleep(0.6)
    sh = pd.read_csv(io.StringIO(S.get(SHILLER, timeout=40).text), parse_dates=['Date']).set_index('Date')

    last_m = max(raw['DGS10'].dropna().index[-1], raw['UNRATE'].dropna().index[-1]).to_period('M').to_timestamp()
    idx = pd.date_range('1970-01-01', last_m, freq='MS')
    M = lambda sid: raw[sid].resample('MS').mean()
    yoy = lambda s: (s / s.shift(12) - 1) * 100
    def fill_gap(s):  # BLS never collected Oct 2025 (shutdown): geometric midpoint, flagged as an estimate
        s = s.copy(); est = []
        for i in range(1, len(s) - 1):
            if pd.isna(s.iloc[i]) and pd.notna(s.iloc[i-1]) and pd.notna(s.iloc[i+1]) and s.index[i] > pd.Timestamp('2000-01-01'):
                s.iloc[i] = np.sqrt(s.iloc[i-1] * s.iloc[i+1]); est.append(s.index[i])
        return s, est
    cpi, est1 = fill_gap(raw['CPIAUCSL']); core, _ = fill_gap(raw['CPILFESL'])
    est_months = set()
    for d in est1: est_months.update([d, d + pd.DateOffset(years=1)])

    df = pd.DataFrame(index=idx)
    spx = sh['SP500']; eps = sh['Earnings']
    df['spx'] = spx; df['eps'] = eps; df['pe'] = df['spx'] / df['eps']
    df['curve'] = M('T10Y2Y'); df['curve3m'] = M('T10Y3M')
    df['unrate'] = raw['UNRATE']; df['u6'] = raw['U6RATE']; df['gap'] = df['u6'] - df['unrate']
    df['sahm'] = raw['SAHMREALTIME']; df['claims'] = M('ICSA') / 1000
    df['cpi'] = yoy(cpi); df['corecpi'] = yoy(core); df['corepce'] = yoy(raw['PCEPILFE']); df['ppi'] = yoy(raw['PPIFIS'])
    df['ff'] = raw['FEDFUNDS']; df['realff'] = df['ff'] - df['corepce']
    df['baa'] = M('BAA10Y'); df['oil'] = raw['WTISPLC']; df['oilyoy'] = yoy(raw['WTISPLC'])
    df['gdp'] = raw['A191RL1Q225SBEA'].reindex(idx).ffill(limit=2)
    df['jobs'] = raw['PAYEMS'] - raw['PAYEMS'].shift(1)
    df['vix'] = M('VIXCLS'); df['y10'] = M('DGS10'); df['y2'] = M('DGS2'); df['usrec'] = raw['USREC']
    df = df.reindex(idx)

    dp = {'spx': 1, 'claims': 0, 'oil': 1, 'jobs': 0, 'pe': 1, 'cpi': 4, 'corecpi': 4, 'corepce': 4, 'ppi': 4}
    keys = ['spx','eps','pe','curve','curve3m','unrate','u6','gap','sahm','claims','cpi','corecpi','corepce','ppi','ff','realff',
            'baa','oil','oilyoy','gdp','jobs','vix','y10','y2','usrec']
    ser = {k: [None if pd.isna(v) else (round(float(v), dp.get(k, 2)) if dp.get(k, 2) else int(round(v))) for v in df[k]] for k in keys}
    months = [d.strftime('%Y-%m') for d in idx]; mi = {m: i for i, m in enumerate(months)}
    rec = df['usrec'].fillna(0).tolist(); recs = []; st = None
    for i, v in enumerate(rec):
        if v == 1 and st is None: st = i
        if v == 0 and st is not None: recs.append([st, i - 1]); st = None
    if st is not None: recs.append([st, len(rec) - 1])

    def last(sid):
        s = raw[sid].dropna(); return s.index[-1], float(s.iloc[-1])
    def since(sid, cmp):  # last earlier date at least as extreme as today, only if today is the extreme of the past 6 months
        s = raw[sid].dropna(); v = s.iloc[-1]; prior = s.iloc[:-1]
        recent = prior[prior.index > s.index[-1] - pd.DateOffset(months=6)]
        if len(recent) and ((recent.max() >= v) if cmp == 'high' else (recent.min() <= v)): return None
        hit = prior[(prior >= v) if cmp == 'high' else (prior <= v)]
        return hit.index[-1].strftime('%b %Y') if len(hit) else None
    lat = {}
    for k, sid in [('curve','T10Y2Y'),('curve3m','T10Y3M'),('y10','DGS10'),('y2','DGS2'),('baa','BAA10Y'),('hy','BAMLH0A0HYM2'),
                   ('ffU','DFEDTARU'),('ffL','DFEDTARL'),('vix','VIXCLS'),('mort','MORTGAGE30US'),('ccsa','CCSA'),('dfii10','DFII10')]:
        d, v = last(sid); lat[k] = {'v': round(v, 3), 'date': d.strftime('%Y-%m-%d')}
    c = raw['DGS10'].dropna(); yr = c[c.index > c.index[-1] - pd.DateOffset(years=1)]
    lat['y10'].update({'hi': round(float(yr.max()), 2), 'hiDate': yr.idxmax().strftime('%Y-%m-%d'), 'lo': round(float(yr.min()), 2)})
    cv = raw['T10Y2Y'].dropna(); prev = cv[cv.index <= cv.index[-1] - pd.DateOffset(months=3)].iloc[-1]
    lat['curve']['since'] = since('T10Y2Y', 'low' if cv.iloc[-1] < prev else 'high'); lat['curve']['dir'] = 'narrowing' if cv.iloc[-1] < prev else 'widening'
    tu = raw['DFEDTARU'].dropna(); chg = tu[tu.diff() != 0]
    lat['ffU']['changed'] = chg.index[-1].strftime('%Y-%m-%d')
    lat['ffU']['prev6'] = round(float(tu[tu.index <= tu.index[-1] - pd.DateOffset(months=6)].iloc[-1]), 2)
    ic = raw['ICSA'].dropna(); lat['claims'] = {'v': int(ic.iloc[-1]), 'date': ic.index[-1].strftime('%Y-%m-%d'),
        'avg4': int(round(ic.iloc[-4:].mean())), 'low52': int(ic.iloc[-52:].min()), 'since': since('ICSA', 'low'), 'sinceHigh': since('ICSA', 'high')}
    g = raw['A191RL1Q225SBEA'].dropna(); q = g.index[-1]
    lat['gdp'] = {'v': float(g.iloc[-1]), 'q': f'Q{(q.month - 1) // 3 + 1} {q.year}'}
    lat['cpiEst'] = [mi[d.strftime('%Y-%m')] for d in sorted(est_months) if d.strftime('%Y-%m') in mi]
    lat['dataThrough'] = max(raw[s].dropna().index[-1] for s in ['DGS10', 'T10Y2Y', 'BAA10Y']).strftime('%Y-%m-%d')

    ind = []
    for x in IND:
        y = dict(x); y['series'] = [{'k': a, 'label': b, 'color': c} for a, b, c in x['series']]
        y['chapters'] = [{'a': mi[f], 'b': min(mi.get(t, len(months) - 1), len(months) - 1), 't': ti, 'stat': s_, 'd': dd}
                         for f, t, ti, s_, dd in CHAPTERS.get(x['id'], []) if f in mi]
        y['signal'] = TOPIC_SIGNAL.get(x['id']); ind.append(y)
    ev = [{'i': mi[m], 'm': m, 't': t, 'cat': c, 'd': d, 'tags': TAGS.get(m, '').split()} for m, t, c, d in EVENTS if m in mi]
    rh = []
    for r in RHYMES:
        y = dict(r); y['eps'] = [{'i': mi[a], 'label': b, 'out': c, 'from': mi[f], 'to': mi.get(t, len(months) - 1)} for a, b, c, f, t in r['eps'] if a in mi]; rh.append(y)
    sig = [dict(g, items=[{'label': a, 'v': v} for a, v in g['items']]) for g in SIGNALS]
    built = dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%d %H:%M UTC')
    out = dict(built=built, noteDate=NOTE_DATE, months=months, s=ser, recs=recs, latest=lat, ind=ind, events=ev,
               rhymes=rh, setup=SETUP, signals=sig)
    js = json.dumps(out, separators=(',', ':'), ensure_ascii=False)
    with open(os.path.join(ROOT, 'data.json'), 'w', encoding='utf-8') as f: f.write(js)
    page = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    a = page.index('<script id="snap" type="application/json">') + len('<script id="snap" type="application/json">'); b = page.index('</script>', a)
    safe = js.replace('</', '<\\/')
    with open(os.path.join(ROOT, 'economic-rhythm-standalone.html'), 'w', encoding='utf-8') as f: f.write(page[:a] + safe + page[b:])
    print(f'built {built}: {len(months)} months, data through {lat["dataThrough"]}, {len(js)//1024} KB')

if __name__ == '__main__':
    main()
