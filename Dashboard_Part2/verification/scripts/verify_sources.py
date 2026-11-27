"""Download official evidence and reproduce the proposal's data feasibility audit.
Python 3 standard library only. Run from any directory; --offline reuses saved inputs.
"""
import argparse, calendar, collections, csv, datetime as dt, hashlib, io, json
from pathlib import Path
import re, time, urllib.parse, urllib.request

ROOT = Path(__file__).resolve().parents[1]
OFFLINE = argparse.ArgumentParser()
OFFLINE.add_argument('--offline', action='store_true')
ARGS = OFFLINE.parse_args()
MANIFEST = ROOT / 'manifest.json'
LOG = json.loads(MANIFEST.read_text('utf-8')) if MANIFEST.exists() else []
CONUS = 'AL AZ AR CA CO CT DE DC FL GA ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY'.split()
BASE = 'https://apps.fs.usda.gov/arcx/rest/services/EDW/EDW_FireOccurrenceCurrentEdition_01/MapServer/0'
WHERE = "fire_year >= 2015 AND fire_year <= 2024 AND state IN (" + ','.join("'"+s+"'" for s in CONUS) + ')'
FIREWORKS = WHERE + " AND nwcg_general_cause = 'Fireworks'"
FIELDS = 'objectid,fod_id,fpa_id,fire_year,discovery_date,discovery_doy,nwcg_cause_classification,nwcg_general_cause,fire_size,state,county,fips_code,fips_name'

def fetch(name, url, accept=None):
    p = ROOT/name
    p.parent.mkdir(parents=True, exist_ok=True)
    previous = next((x for x in reversed(LOG) if x['file'] == name and x['url'] == url), None)
    if p.exists() and previous:
        b=p.read_bytes()
        assert hashlib.sha256(b).hexdigest() == previous['sha256'], name
        return b
    if ARGS.offline:
        raise FileNotFoundError('Missing cached evidence: '+name)
    headers={'User-Agent':'University course data feasibility audit (Python urllib)'}
    if accept: headers['Accept']=accept
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers=headers),timeout=60) as r:
                b=r.read(); status=r.status; ctype=r.headers.get('Content-Type'); final=r.url
            break
        except Exception:
            if attempt==2: raise
            time.sleep(2*(attempt+1))
    p.write_bytes(b)
    now=dt.datetime.now(dt.timezone.utc)
    LOG.append({'file':name,'url':url,'final_url':final,'retrieved_utc':now.isoformat(),
                'retrieved_new_york':now.astimezone(dt.timezone(dt.timedelta(hours=-4))).isoformat(),
                'http_status':status,'content_type':ctype,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
    MANIFEST.write_text(json.dumps(LOG,indent=2),encoding='utf-8')
    print('Saved',name,len(b),'bytes',flush=True)
    return b

def query(name, **params):
    d=json.loads(fetch('raw/'+name+'.json',BASE+'/query?'+urllib.parse.urlencode({'f':'json',**params})))
    if 'error' in d: raise RuntimeError(d['error'])
    return d

def write_json(name,obj):
    (ROOT/'derived'/name).write_text(json.dumps(obj,indent=2,ensure_ascii=False),encoding='utf-8')

def write_csv(name,rows,fields=None):
    if not rows: return
    with (ROOT/'derived'/name).open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=fields or list(rows[0]));w.writeheader();w.writerows(rows)

SOURCES={
 'forest_catalog.html':'https://www.fs.usda.gov/rds/archive/catalog/RDS-2013-0009.7',
 'forest_metadata.html':'https://www.fs.usda.gov/rds/archive/products/RDS-2013-0009.7/_metadata_RDS-2013-0009.7.html',
 'forest_service.json':BASE.rsplit('/',1)[0]+'?f=pjson',
 'forest_layer.json':BASE+'?f=pjson',
 'usdm_api.html':'https://droughtmonitor.unl.edu/DmData/DataDownload/WebServiceInfo.aspx',
 'usdm_dsci.html':'https://droughtmonitor.unl.edu/About/AbouttheData/DSCI.aspx',
 'usdm_permission.html':'https://droughtmonitor.unl.edu/About/Permission.aspx',
 'ndmc_web_policy.html':'https://drought.unl.edu/WebPolicy.aspx',
 'usdm_about.html':'https://droughtmonitor.unl.edu/About/WhatistheUSDM.aspx',
 'noaa_product.html':'https://www.ncei.noaa.gov/products/land-based-station/global-historical-climatology-network-daily',
 'noaa_readme.txt':'https://www.ncei.noaa.gov/pub/data/ghcn/daily/readme.txt',
 'noaa_version.txt':'https://www.ncei.noaa.gov/pub/data/ghcn/daily/ghcnd-version.txt',
}
# NOAA's reuse policy was verified through web browsing; this host returns HTTP 403
# to urllib for that page. See sources/noaa_policy_review.json for the record.
for name,url in SOURCES.items(): fetch('sources/'+name,url)
layer=json.loads((ROOT/'sources/forest_layer.json').read_text('utf-8'))
assert '7th' in layer['name'], 'Live service edition changed; review before using!'

counts={}
for name,where in [('study',WHERE),('fireworks',FIREWORKS),('fireworks_missing_fips',FIREWORKS+" AND (fips_code IS NULL OR fips_code = '')")]:
    counts[name]=query('count_'+name,where=where,returnCountOnly='true')['count']

fire=[]
for offset in range(0,counts['fireworks'],2000):
    d=query('fireworks_'+str(offset),where=FIREWORKS,outFields=FIELDS,returnGeometry='false',orderByFields='objectid ASC',resultOffset=offset,resultRecordCount=2000)
    fire += [x['attributes'] for x in d['features']]
assert len(fire)==counts['fireworks']
assert len({r['objectid'] for r in fire})==len(fire)
ca=[x['attributes'] for x in query('california_100',where=WHERE+" AND state = 'CA'",outFields=FIELDS,returnGeometry='false',orderByFields='objectid ASC',resultRecordCount=100)['features']]
write_csv('fireworks_2015_2024.csv',fire)
write_csv('california_100.csv',ca)

def fips_ok(v): return bool(re.fullmatch(r'\d{5}',str(v or '')))
def fire_date(r): return dt.datetime.fromtimestamp(r['discovery_date']/1000,dt.timezone.utc).date()
def profile(records):
    return {'rows':len(records),'unique_fod_ids':len({x['fod_id'] for x in records}),
            'missing_dates':sum(x['discovery_date'] is None for x in records),
            'missing_sizes':sum(x['fire_size'] is None for x in records),
            'nonpositive_sizes':sum(x['fire_size'] is not None and x['fire_size']<=0 for x in records),
            'missing_fips':sum(not x['fips_code'] for x in records),
            'invalid_nonblank_fips':sum(bool(x['fips_code']) and not fips_ok(x['fips_code']) for x in records)}

def breakdown(key):
    output=[]
    for value in sorted({r[key] for r in fire}):
        rr=[r for r in fire if r[key]==value];missing=sum(not fips_ok(r['fips_code']) for r in rr)
        output.append({key:value,'records':len(rr),'missing_or_invalid_fips':missing,'excluded_pct':round(100*missing/len(rr),2)})
    return output
write_csv('fireworks_missingness_by_state.csv',breakdown('state'))
write_csv('fireworks_missingness_by_year.csv',breakdown('fire_year'))

DROUGHT='https://usdmdataservices.unl.edu/api/CountyStatistics/GetDroughtSeverityStatisticsByAreaPercent'
def drought(aoi,start,end,name):
    url=DROUGHT+'?'+urllib.parse.urlencode({'aoi':aoi,'startdate':start,'enddate':end,'statisticsType':1})
    raw=fetch('raw/'+name+'.csv',url,'text/csv').decode('utf-8-sig')
    return list(csv.DictReader(io.StringIO(raw)))

ca_drought=drought('CA','6/1/2024','7/31/2024','usdm_ca_jun_jul_2024')
modoc=drought('06049','1/1/2015','12/31/2024','usdm_modoc_2015_2024')
print('USDM sample fields',list(ca_drought[0]),flush=True)

def mapdate(r):
    s=str(r['MapDate'])
    for fmt in ('%Y%m%d','%Y-%m-%d','%m/%d/%Y','%Y-%m-%dT%H:%M:%S'):
        try: return dt.datetime.strptime(s,fmt).date()
        except ValueError: pass
    return dt.date.fromisoformat(s[:10])
def drought_profile(rows):
    dates=sorted({mapdate(x) for x in rows})
    keys=[(x['FIPS'],mapdate(x)) for x in rows]
    expected=len({x['FIPS'] for x in rows})*len(dates)
    return {'rows':len(rows),'counties':len({x['FIPS'] for x in rows}),'assessments':len(dates),
            'first_date':str(min(dates)),'last_date':str(max(dates)),
            'duplicate_keys':len(keys)-len(set(keys)),
            'missing_county_assessment_keys':expected-len(set(keys)),
            'missing_cells':sum(v is None or v=='' for x in rows for v in x.values()),
            'invalid_percent_rows':sum(any(not 0<=float(x['D'+str(i)])<=100 for i in range(5)) for x in rows),
            'nonmonotonic_rows':sum(any(float(x['D'+str(i)])<float(x['D'+str(i+1)]) for i in range(4)) for x in rows),
            'nonweekly_intervals':sum((b-a).days!=7 for a,b in zip(dates,dates[1:]))}

# A deliberately broad feasibility panel, not a probability sample.
# Use ALL fireworks in four prespecified states and three prespecified years.
STATES=['CA','TX','FL','WA'];YEARS=[2015,2020,2024]
panel=[r for r in fire if r['state'] in STATES and r['fire_year'] in YEARS]
all_drought=[];dprofiles=[]
for state in STATES:
    for year in YEARS:
        rows=drought(state,'1/1/'+str(year),'12/31/'+str(year),'usdm_'+state+'_'+str(year))
        all_drought+=rows
        dprofiles.append({'state':state,'year':year,**drought_profile(rows)})
lookup={}
for r in all_drought:
    k=(r['FIPS'].zfill(5),mapdate(r))
    if k in lookup: assert lookup[k]==r,'Conflicting drought duplicate'
    lookup[k]=r
joined=[]
for r in panel:
    date=fire_date(r);assessment=date-dt.timedelta(days=(date.weekday()-1)%7)
    out={**r,'discovery_date_iso':str(date),'assessment_date':str(assessment),'age_days':(date-assessment).days}
    out['join_status']='missing_fips' if not r['fips_code'] else ('invalid_fips' if not fips_ok(r['fips_code']) else 'no_matching_assessment')
    m=lookup.get((r['fips_code'],assessment)) if fips_ok(r['fips_code']) else None
    if m:
        out['join_status']='matched'
    for i in range(5): out['D'+str(i)]=float(m['D'+str(i)]) if m else None
    out['DSCI']=round(sum(out['D'+str(i)] for i in range(5)),2) if m else None
    joined.append(out)
write_csv('fireworks_join_panel.csv',joined)
join_summary=[]
for state in STATES:
    for year in YEARS:
        rr=[x for x in joined if x['state']==state and x['fire_year']==year]
        c=collections.Counter(x['join_status'] for x in rr)
        eligible=sum(fips_ok(x['fips_code']) for x in rr)
        join_summary.append({'state':state,'year':year,'fires':len(rr),'missing_or_invalid_fips':len(rr)-eligible,'eligible':eligible,'matched':c['matched'],
                             'unmatched_valid_fips':eligible-c['matched'],'matched_pct_all':round(c['matched']/len(rr)*100,2) if rr else None,
                             'matched_pct_eligible':round(c['matched']/eligible*100,2) if eligible else None})
write_csv('join_summary.csv',join_summary)
write_csv('drought_sample_profiles.csv',dprofiles)

raw=fetch('raw/USW00023232.dly','https://www.ncei.noaa.gov/pub/data/ghcn/daily/all/USW00023232.dly').decode('ascii')
station_list=fetch('raw/ghcnd-stations.txt','https://www.ncei.noaa.gov/pub/data/ghcn/daily/ghcnd-stations.txt').decode('ascii')
station=next(x for x in station_list.splitlines() if x.startswith('USW00023232'))
daily={};raw_lines=0;missing=collections.Counter();qflag=collections.Counter();trace=0
for line in raw.splitlines():
    year=int(line[11:15]);month=int(line[15:17]);element=line[17:21]
    if not 2015<=year<=2024 or element not in ['TMAX','TMIN','PRCP','AWND']: continue
    raw_lines+=1
    for day in range(1,calendar.monthrange(year,month)[1]+1):
        cell=line[21+(day-1)*8:21+day*8];value=int(cell[:5]);mf,qf,sf=cell[5:8]
        date=str(dt.date(year,month,day));row=daily.setdefault(date,{'date':date,'station':'USW00023232'})
        row[element]=None if value==-9999 or qf!=' ' else value/10
        row[element+'_mflag']=mf.strip();row[element+'_qflag']=qf.strip();row[element+'_sflag']=sf.strip()
        if value==-9999:missing[element]+=1
        if qf!=' ':qflag[element]+=1
        if element=='PRCP' and mf=='T':trace+=1
write_csv('noaa_station_days.csv',[daily[k] for k in sorted(daily)])

summary={'study_where':WHERE,'fireworks_where':FIREWORKS,'fields':FIELDS,'counts':counts,
 'fireworks_profile':profile(fire),'ca_profile':profile(ca),'fireworks_first100_profile':profile(fire[:100]),
 'fireworks_states':len({r['state'] for r in fire}),'fireworks_valid_counties':len({r['fips_code'] for r in fire if fips_ok(r['fips_code'])}),
 'fireworks_by_year':breakdown('fire_year'),'fireworks_by_state':breakdown('state'),
 'ca_drought':drought_profile(ca_drought),'modoc_drought':drought_profile(modoc),
 'drought_panel':drought_profile(list(lookup.values())),
 'drought_panel_note':'The two nonweekly intervals are intentional gaps between the selected years 2015, 2020 and 2024; each state-year extract is also checked separately.',
 'join_panel':{'states':STATES,'years':YEARS,'records':len(joined),'counties':len({x['fips_code'] for x in joined if fips_ok(x['fips_code'])}),
               'statuses':dict(collections.Counter(x['join_status'] for x in joined)),'by_state_year':join_summary},
 'noaa':{'station_metadata':station,'selected_raw_lines':raw_lines,'station_days':len(daily),
         'missing_by_variable':{k:missing[k] for k in ['TMAX','TMIN','PRCP','AWND']},
         'quality_flagged_by_variable':{k:qflag[k] for k in ['TMAX','TMIN','PRCP','AWND']},'trace_precipitation':trace,
         'version':(ROOT/'sources/noaa_version.txt').read_text().strip()}}
write_json('audit_summary.json',summary)
print(json.dumps(summary,indent=2),flush=True)
