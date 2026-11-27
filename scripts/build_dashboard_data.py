#!/usr/bin/env python3
"""Build small static dashboard tables from the supplied Part 2 snapshot.

No network access; never writes into Dashboard_Part2. pandas + numpy required.
The county placement is the audited E2 result already persisted in clean/.
The E4 estimator below is the balanced-panel equivalent of notebook cell 70.
"""
from pathlib import Path
import hashlib
import json
import zipfile
import calendar
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'Dashboard_Part2'
OUT = ROOT / 'docs/assets/data'
YEARS = list(range(2015, 2025))
DSTATES = ['SD', 'MT', 'ND', 'WY', 'CO', 'CA', 'TX', 'FL', 'WA']
CHECKS = []


def check(condition, description):
    if not bool(condition):
        raise AssertionError(description)
    CHECKS.append(description)


def write(name, data):
    path = OUT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':'), allow_nan=False) + '\n')


def rows(frame):
    return json.loads(frame.to_json(orient='values', double_precision=8))


def drought_models(fires):
    parts = [pd.read_csv(SOURCE / f'phase3_data/raw/usdm_{s}_{y}.csv',
                         dtype={'FIPS': str, 'MapDate': str}) for s in DSTATES for y in YEARS]
    raw = pd.concat(parts, ignore_index=True)
    cols = ['None', 'D0', 'D1', 'D2', 'D3', 'D4']
    duplicate = raw[raw.duplicated(['FIPS', 'MapDate'], keep=False)]
    check((duplicate.groupby(['FIPS', 'MapDate'])[cols].nunique().max(axis=1) == 1).all(),
          'Repeated year-boundary drought rows have identical percentages')
    ud = raw.drop_duplicates(['FIPS', 'MapDate']).copy()
    check(len(ud) == 355640 and ud.FIPS.nunique() == 680, 'E4: 355,640 county-weeks, 680 counties')
    check(ud.FIPS.str.fullmatch(r'\d{5}').all(), 'Drought FIPS retain five characters')
    check(ud[cols].notna().all().all() and ud[cols].ge(0).all().all() and ud[cols].le(100).all().all(),
          'Drought percentages are present and within 0–100')
    bad = (ud[['D0', 'D1', 'D2', 'D3', 'D4']].diff(axis=1).iloc[:, 1:] > 0).any(axis=1)
    check(int(bad.sum()) == 1, 'One known Baca County cumulative-order anomaly; source retained')
    shape = ud.groupby('State').agg(counties=('FIPS', 'nunique'), dates=('MapDate', 'nunique'), n=('FIPS', 'size'))
    check((shape.counties * shape.dates == shape.n).all(), 'Complete county × assessment grid in every drought state')
    ud['map_date'] = pd.to_datetime(ud.MapDate, format='%Y%m%d')
    cy_parts = []
    for year in YEARS:
        july4 = pd.Timestamp(year, 7, 4)
        date = ud.loc[(ud.map_date <= july4) & (ud.map_date > july4 - pd.Timedelta(days=7)), 'map_date'].max()
        check(0 <= (july4 - date).days <= 6 and date.dayofweek == 1, f'{year}: July 4 matched to preceding Tuesday, 0–6 days')
        cy_parts.append(ud[ud.map_date == date][['FIPS', 'State', 'D1', 'MapDate']].assign(year=year))
    cy = pd.concat(cy_parts, ignore_index=True)
    check(len(cy) == 6800 and not cy.duplicated(['FIPS', 'year']).any(), 'E4: one observed assessment for each of 6,800 county-years')
    cy['dry'] = cy.D1 >= 50
    check(not cy.MapDate.eq('20180605').any(), 'Known Baca anomaly is outside the July 4 model assessments')

    def panel(key, period):
        fire = fires[fires.july & fires.fire_year.isin(period) & fires[key].notna()]
        counts = fire.groupby([key, 'fire_year']).size().rename('fires')
        t = cy[cy.year.isin(period)].merge(counts, left_on=['FIPS', 'year'], right_index=True, how='left')
        # Only observed county-year assessment cells receive a recorded-fire zero.
        t['fires'] = t.fires.fillna(0).astype(int)
        return t

    recent, full = panel('fips', YEARS[-4:]), panel('fips_best', YEARS)
    # Consume the same random draws as E4's two preceding within-county checks,
    # preserving the notebook's seeded bootstrap sequence exactly.
    rng = np.random.default_rng(11)
    for table in (recent, full):
        for _, g in table.groupby('State'):
            both = g.groupby('FIPS').dry.agg(['any', 'all'])
            n = int((both['any'] & ~both['all']).sum())
            if n:
                for _ in range(1000):
                    rng.choice(n, n)

    def coef(x, y):
        x = x - x.mean(axis=1, keepdims=True) - x.mean(axis=0, keepdims=True) + x.mean()
        y = y - y.mean(axis=1, keepdims=True) - y.mean(axis=0, keepdims=True) + y.mean()
        den = (x * x).sum()
        return float((x * y).sum() / den) if den > 1e-12 else None

    models = {}
    for label, table in [('full', full), ('recent', recent)]:
        models[label] = []
        for state, g in table.groupby('State'):
            # Preserve the notebook's county order when drawing seeded clusters.
            # Sorting FIPS leaves the coefficient unchanged but changes resamples.
            county_order = g.FIPS.unique()
            x = g.pivot(index='FIPS', columns='year', values='dry').reindex(county_order).to_numpy(dtype=float)
            y = g.pivot(index='FIPS', columns='year', values='fires').reindex(county_order).to_numpy(dtype=float)
            b = coef(x, y)
            lo = hi = None
            if b is not None:
                boots = []
                for _ in range(500):
                    pick = rng.choice(len(x), len(x))
                    v = coef(x[pick], y[pick])
                    if v is not None:
                        boots.append(v)
                lo, hi = [round(float(v), 2) for v in np.percentile(boots, [2.5, 97.5])]
            eligible = fires[(fires.state == state) & fires.july & fires.fire_year.isin(g.year.unique())]
            models[label].append(dict(state=state, counties=len(x), countyYears=len(g), fires=int(y.sum()),
                                      omittedFires=int(len(eligible) - y.sum()), dryCountyYears=int(x.sum()),
                                      otherCountyYears=int(x.size-x.sum()), estimate=round(b, 3) if b is not None else None,
                                      low=lo, high=hi))
    expected = {'CA': -.227, 'CO': .650, 'FL': -.032, 'MT': -.274, 'ND': .070,
                'SD': .679, 'TX': .016, 'WA': .082, 'WY': .937}
    check(all(r['estimate'] == expected[r['state']] for r in models['full']), 'All nine full-period model coefficients reproduce notebook E4')
    check(all(r['low'] <= 0 <= r['high'] for r in models['full']), 'E4 full period: all nine 95% intervals cross zero')
    check(next(r for r in models['recent'] if r['state'] == 'CA')['estimate'] is None,
          'California 2021–2024 is not estimable, never represented as zero')
    check(sum(r['low'] is not None and (r['low'] > 0 or r['high'] < 0) for r in models['recent']) == 2,
          'E4 recent sensitivity: two intervals exclude zero (CO and FL)')
    expected_intervals = {
        'full': [(-.54,.01),(-.11,1.76),(-.10,.04),(-.86,.15),(-.18,.40),(-.41,1.84),(0,.04),(-.40,.46),(-1,3.27)],
        'recent': [(None,None),(.22,3.74),(-.18,-.01),(-.63,.52),(-.63,.11),(-1.02,.66),(-.01,.02),(-.19,.84),(-.37,.85)]}
    for period, intervals in expected_intervals.items():
        check([(r['low'], r['high']) for r in models[period]] == intervals,
              f'{period}: all saved notebook bootstrap intervals reproduced to published precision')
    write('drought.json', dict(models=models, assessments=rows(cy[['FIPS', 'State', 'year', 'MapDate', 'D1']])))
    return models


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    fires = pd.read_csv(SOURCE / 'clean/fires_fireworks_clean.csv', dtype={c: str for c in ['fips', 'fips_best', 'fips_spatial']})
    original = pd.read_csv(SOURCE / 'phase3_data/fireworks_full_2015_2024.csv', dtype={'fips_code': str})
    check(len(fires) == 7467 and fires.fod_id.is_unique, '7,467 unique cleaned fire IDs')
    joined = fires.merge(original, on='fod_id', suffixes=('', '_raw'), validate='one_to_one')
    check(len(joined) == 7467 and joined.fire_size.eq(joined.fire_size_raw).all(), 'Cleaned IDs and acres equal the Phase 3 source')
    fires['dt'] = pd.to_datetime(fires.date, utc=True)
    check((pd.to_datetime(joined.discovery_date, unit='ms', utc=True).dt.strftime('%Y-%m-%d') == joined.date).all(),
          'Calendar discovery dates reproduce UTC source without local-time shift')
    check(fires.dt.dt.year.eq(fires.fire_year).all() and fires.fire_year.between(2015, 2024).all(), 'All dates agree with study year 2015–2024')
    check(fires.dt.dt.dayofyear.eq(fires.discovery_doy).all(), 'Day-of-year agrees with calendar date, including leap years')
    check(fires.fire_size.notna().all() and fires.fire_size.ge(0).all(), 'Fire sizes are present and nonnegative')
    check(fires.fips.fillna('').eq(joined.fips_code.fillna('')).all(), 'Reported county codes preserved from source')
    for col in ['fips', 'fips_best', 'fips_spatial']:
        check(fires[col].dropna().str.fullmatch(r'\d{5}').all(), f'{col}: five-character text, leading zeros retained')
    check(fires.fips.isna().sum() == 1490 and fires.fips_best.isna().sum() == 18, 'E2: 1,490 missing reported counties; 18 remain unplaced')
    check(fires.loc[fires.has_fips, 'fips_best'].eq(fires.loc[fires.has_fips, 'fips']).all(), 'Reported county takes precedence over spatial county')
    check(fires.loc[fires.fire_year >= 2021, 'fips'].notna().all(), 'All 2021–2024 fires have reported county codes')
    fires['md'] = fires.dt.dt.strftime('%m-%d')
    fires['july'] = fires.md.between('07-01', '07-07')
    fires['bin'] = np.select([fires.fire_size < .25, fires.fire_size < 1, fires.fire_size < 10], [0, 1, 2], default=3)
    fires['place'] = fires.fips_source.map({'reported': 'R', 'placed from coordinates': 'P', 'unplaced': 'U'})
    check(fires['place'].notna().all(), 'All placement provenance categories are understood')
    fires['county'] = fires.fips_best.fillna('')
    base = fires[~fires.cause_timing_anomaly]
    check(len(base) == 7132 and int(base.july.sum()) == 3707, 'Headline: 3,707 / 7,132 = 52.0%, excluding WV/NY')
    check(int(fires.july.sum()) == 3710, 'All-record July 1–7 count is 3,710')
    yearly_peak = base.groupby(['fire_year', 'md']).size().groupby(level=0).idxmax()
    check(all(k[1] == '07-04' for k in yearly_peak), 'July 4 is peak discovery day in all ten years on headline scope')
    for y in [2016, 2020, 2024]:
        d = fires[(fires.fire_year == y) & fires.md.eq('07-04')]
        check(d.days_from_july4.eq(0).all() and d.discovery_doy.eq(186).all(), f'{y}: leap-year July 4 correctly aligned')

    with zipfile.ZipFile(SOURCE / 'phase3_data/raw/2024_Gaz_counties_national.zip') as z:
        gaz = pd.read_csv(z.open(z.namelist()[0]), sep='\t', dtype={'GEOID': str})
    gaz.columns = gaz.columns.str.strip()
    pop = pd.read_csv(SOURCE / 'phase3_data/raw/co-est2024-alldata.csv', encoding='latin-1', dtype={'STATE': str, 'COUNTY': str})
    pop['pop'] = pop[[f'POPESTIMATE{y}' for y in range(2020, 2025)]].mean(axis=1)
    statepop = pop[pop.SUMLEV == 40].set_index('STATE')
    allow = sorted(set(pd.read_csv(SOURCE / 'phase3_data/allcause_by_state_year_cause.csv').state))
    gaz = gaz[gaz.USPS.isin(allow)]
    states = []
    for abbr, g in gaz.groupby('USPS'):
        prefix = g.GEOID.iloc[0][:2]
        states.append(dict(code=abbr, name=statepop.loc[prefix, 'STNAME'], population=float(statepop.loc[prefix, 'pop']),
                           area=float(g.ALAND_SQMI.sum()), fips=prefix))
    check(len(states) == 49, 'State denominator coverage: contiguous 48 states + DC')
    prefixes = {s['code']: s['fips'] for s in states}
    check((fires.fips_best.dropna().str[:2] == fires.loc[fires.fips_best.notna(), 'state'].map(prefixes)).all(),
          'All retained reported/spatial counties agree with reported state')
    counties = [[r.USPS, r.GEOID, r.NAME] for r in gaz.itertuples() if r.USPS != 'CT']
    # CT source reports historic counties, while Census 2024 uses planning regions.
    # Keep those historic codes and do not invent zero counts for the new regions.
    for fips, g in fires[fires.state == 'CT'].groupby('fips_best'):
        counties.append(['CT', fips, str(g.fips_name.dropna().iloc[0]) + ' (historic)'])
    check(set(fires.fips_best.dropna()) <= {c[1] for c in counties}, 'Every placed fire maps to an explicit current or historic county label')

    daily = fires.groupby(['state', 'fire_year', 'md', 'bin']).agg(n=('fod_id', 'size'), acres=('fire_size', 'sum')).reset_index()
    geo = fires.groupby(['state', 'fire_year', 'county', 'bin', 'july', 'place', 'agency']).agg(n=('fod_id', 'size'), acres=('fire_size', 'sum')).reset_index()
    check(daily.n.sum() == geo.n.sum() == len(fires), 'Daily and county aggregates conserve every fire, including unplaced records')
    check(np.isclose(daily.acres.sum(), fires.fire_size.sum()) and np.isclose(geo.acres.sum(), fires.fire_size.sum()), 'Daily and county aggregates conserve total acres')
    write('daily.json', rows(daily))
    write('geography.json', rows(geo))

    allc = pd.read_csv(SOURCE / 'phase3_data/allcause_by_state_year_cause.csv')
    alld = pd.read_csv(SOURCE / 'phase3_data/allcause_by_state_year_doy.csv')
    check(allc.n.sum() == alld.n.sum() == 803537, 'Both all-cause extracts reconcile to 803,537 reported fires')
    a_fw = allc[allc.nwcg_general_cause == 'Fireworks'].groupby(['state', 'fire_year']).n.sum()
    check(a_fw.equals(fires.groupby(['state', 'fire_year']).size().rename('n')), 'All-cause fireworks component reconciles by state and year')
    alld['md'] = (pd.to_datetime(alld.fire_year.astype(str) + '-01-01') + pd.to_timedelta(alld.discovery_doy-1, unit='D')).dt.strftime('%m-%d')
    all_rows = []
    for (s, y), g in alld.groupby(['state', 'fire_year']):
        all_rows.append([s, int(y), int(g.n.sum()), int(g.loc[g.md.between('07-01', '07-07'), 'n'].sum()),
                         int(g.loc[g.md.between('06-24', '06-30'), 'n'].sum()), int(g.loc[g.md.between('07-08', '07-14'), 'n'].sum())])
    write('all-cause.json', all_rows)
    county_names = {c[1]: c[2] for c in counties}
    for state in allow:
        g = fires[fires.state == state].copy()
        g['county_name'] = g.county.map(county_names).fillna('Unplaced')
        g['fire_name'] = g.fire_name.fillna('Unnamed')
        fields = ['fod_id', 'fire_name', 'date', 'fire_size', 'state', 'fips', 'county', 'county_name', 'fips_source', 'agency', 'nwcg_reporting_unit_name', 'possible_cross_system_dup']
        write(f'records/{state}.json', dict(columns=fields, rows=rows(g[fields])))

    models = drought_models(fires)
    headline = dict(n=len(base), july=int(base.july.sum()), july4=int(base.md.eq('07-04').sum()),
                    before=int(base.md.between('06-24', '06-30').sum()), after=int(base.md.between('07-08', '07-14').sum()),
                    largeN=int(base.fire_size.ge(1).sum()), largeJuly=int((base.fire_size.ge(1) & base.july).sum()))
    write('metadata.json', dict(states=states, counties=counties, years=YEARS, leapYears=[y for y in YEARS if calendar.isleap(y)],
         headline=headline, schema=dict(daily=list(daily.columns), geography=list(geo.columns),
         allCause=['state', 'year', 'all', 'july', 'before', 'after']),
         snapshot='November 11, 2026', edition='FPA-FOD, 7th edition (June 2026)', through=2024))

    # Selected independent raw-data checks are recorded for classroom reflection.
    examples = {}
    for state, lo, hi in [('SD', 2021, 2024), ('MT', 2015, 2024), ('WY', 2024, 2024), ('CA', 2020, 2020), ('RI', 2015, 2015)]:
        g = fires[(fires.state == state) & fires.fire_year.between(lo, hi)]
        examples[f'{state} {lo}–{hi}'] = dict(n=len(g), july=int(g.july.sum()), july4=int(g.md.eq('07-04').sum()), acres=round(float(g.fire_size.sum()), 5))
    g = fires[(fires.state == 'SD') & fires.july & fires.fire_year.ge(2021)]
    check(int(g.fips.eq('46102').sum()) == 53 and int(g.fips.eq('46085').sum()) == 39, 'County examples: Oglala Lakota 53, Lyman 39 in July 1–7, 2021–2024')
    checks = dict(checks=CHECKS, examples=examples, headline=headline, droughtModels=models,
                  inputHashes={str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                               for p in sorted(SOURCE.rglob('*')) if p.is_file()},
                  artifacts={str(p.relative_to(OUT)): p.stat().st_size for p in sorted(OUT.rglob('*.json'))})
    (ROOT / 'artifacts').mkdir(exist_ok=True)
    (ROOT / 'artifacts/data-validation.json').write_text(json.dumps(checks, indent=2) + '\n')
    print(f'PASS: {len(CHECKS)} assertions. {len(fires):,} fires; headline {headline["july"]:,}/{headline["n"]:,}.')
    print(json.dumps(examples, indent=2))
    print(f'Output: {OUT}')


if __name__ == '__main__':
    main()
