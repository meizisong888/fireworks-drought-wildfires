#!/usr/bin/env python3
"""Dashboard Project Part 2 (CS 5764). Group: Xiangxin Tang, Meizi Song, Ziliang Chen.

Download the data that Part 2 could not reach (Python 3.8+, standard library only).

Fills the three gaps listed in the Part 2 requirements document:
  1. Fireworks records again, now with reporting agency/unit, fire name, coordinates, owner.
  2. Server-side all-cause counts (by state x year x general cause, and by state x year x day-of-year),
     so we get fireworks' share of all fires and the all-cause July 1-7 share.
  3. U.S. Drought Monitor county statistics for the focus states (default SD MT ND WY CO, 2015-2024).
  Plus Census county population (2020-2024 estimates), land area (2024 Gazetteer) and county
  boundaries (2024 cartographic boundary file).

Usage (run from the project folder):
    python3 fetch_phase3_data.py            # everything (about 10-20 minutes)
    python3 fetch_phase3_data.py --test     # one small request per source, to check connectivity
    python3 fetch_phase3_data.py --drought-states SD MT ND WY CO CA TX FL WA

Output: phase3_data/ (raw responses + manifest.json with URL, time, size, SHA-256 per file)
and phase3_data.zip, which is the file to send back.
"""
import argparse, csv, datetime as dt, hashlib, io, json, shutil, sys, time, urllib.parse, urllib.request
from pathlib import Path

ARGS = argparse.ArgumentParser()
ARGS.add_argument("--test", action="store_true", help="one small request per source, then stop")
ARGS.add_argument("--drought-states", nargs="+", default=["SD", "MT", "ND", "WY", "CO"])
ARGS.add_argument("--drought-years", nargs=2, type=int, default=[2015, 2024], metavar=("FIRST", "LAST"))
ARGS = ARGS.parse_args()

OUT = Path(__file__).resolve().parent / "phase3_data"
(OUT / "raw").mkdir(parents=True, exist_ok=True)
MANIFEST = OUT / "manifest.json"
LOG = json.loads(MANIFEST.read_text("utf-8")) if MANIFEST.exists() else []
UA = {"User-Agent": "University course project data download (Python urllib)"}

CONUS = ["AL","AZ","AR","CA","CO","CT","DE","DC","FL","GA","ID","IL","IN","IA","KS","KY","LA","ME","MD","MA","MI","MN",
         "MS","MO","MT","NE","NV","NH","NJ","NM","NY","NC","ND","OH","OK","OR","PA","RI","SC","SD","TN","TX","UT","VT",
         "VA","WA","WV","WI","WY"]
FS = "https://apps.fs.usda.gov/arcx/rest/services/EDW/EDW_FireOccurrenceCurrentEdition_01/MapServer/0"
WHERE = "fire_year >= 2015 AND fire_year <= 2024 AND state IN (" + ",".join(f"'{s}'" for s in CONUS) + ")"
FIREWORKS = WHERE + " AND nwcg_general_cause = 'Fireworks'"
FIELDS = ("objectid,fod_id,fpa_id,source_system_type,source_system,nwcg_reporting_agency,nwcg_reporting_unit_id,"
          "nwcg_reporting_unit_name,fire_name,fire_year,discovery_date,discovery_doy,nwcg_cause_classification,"
          "nwcg_general_cause,fire_size,fire_size_class,latitude,longitude,owner_descr,state,county,fips_code,fips_name")
USDM = "https://usdmdataservices.unl.edu/api/CountyStatistics/GetDroughtSeverityStatisticsByAreaPercent"
CENSUS_POP = "https://www2.census.gov/programs-surveys/popest/datasets/2020-2024/counties/totals/co-est2024-alldata.csv"
CENSUS_GAZ = "https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2024_Gazetteer/2024_Gaz_counties_national.zip"


def fetch(name, url, accept=None):
    """Download once; reuse a cached file whose hash matches the manifest."""
    p = OUT / name
    prev = next((x for x in reversed(LOG) if x["file"] == name and x["url"] == url), None)
    if p.exists() and prev and hashlib.sha256(p.read_bytes()).hexdigest() == prev["sha256"]:
        return p.read_bytes()
    headers = dict(UA)
    if accept:
        headers["Accept"] = accept
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=120) as r:
                b, status, ctype = r.read(), r.status, r.headers.get("Content-Type")
            break
        except Exception as e:  # network hiccup or rate limit: back off and retry
            if attempt == 3:
                sys.exit(f"\nFAILED after 4 attempts: {name}\n  {url[:200]}\n  {e}\n"
                         "Re-run the script later; files already downloaded are kept.")
            time.sleep(3 * (attempt + 1))
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(b)
    LOG.append({"file": name, "url": url, "retrieved_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
                "http_status": status, "content_type": ctype, "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()})
    MANIFEST.write_text(json.dumps(LOG, indent=1), encoding="utf-8")
    time.sleep(0.3)  # be polite to public servers
    return b


def fs_query(name, **params):
    d = json.loads(fetch(f"raw/{name}.json", FS + "/query?" + urllib.parse.urlencode({"f": "json", **params})))
    if "error" in d:
        sys.exit(f"Forest Service API error for {name}: {d['error']}")
    return d


def count_by(name, where, group_fields):
    stats = json.dumps([{"statisticType": "count", "onStatisticField": "objectid", "outStatisticFieldName": "n"}])
    d = fs_query(name, where=where, outStatistics=stats, groupByFieldsForStatistics=group_fields)
    if d.get("exceededTransferLimit"):
        sys.exit(f"{name}: result truncated by the server; split the query further")
    return [f["attributes"] for f in d["features"]]


def write_csv(name, rows):
    if not rows:
        return
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with (OUT / name).open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    print(f"  wrote {name}: {len(rows):,} rows")


# ---- check the live service is still the 7th edition -------------------------------------
layer = json.loads(fetch("raw/forest_layer.json", FS + "?f=pjson"))
assert "7th" in layer.get("name", ""), f"Live service is no longer the 7th edition ({layer.get('name')}); stop and review."
have = {f["name"] for f in layer["fields"]}
missing = [f for f in FIELDS.split(",") if f not in have]
assert not missing, f"Fields missing from the live layer: {missing}"

if ARGS.test:
    n = fs_query("test_count", where=FIREWORKS, returnCountOnly="true")["count"]
    print("Forest Service OK, fireworks records:", n)
    r = fetch("raw/test_usdm.csv", USDM + "?" + urllib.parse.urlencode(
        {"aoi": "SD", "startdate": "7/1/2024", "enddate": "7/7/2024", "statisticsType": 1}), "text/csv")
    print("Drought Monitor OK, bytes:", len(r))
    print("Census OK" if urllib.request.urlopen(urllib.request.Request(CENSUS_GAZ, headers=UA, method="HEAD"), timeout=60).status == 200 else "Census?")
    sys.exit(0)

# ---- 1. fireworks records with the extra fields -------------------------------------------
print("1/4 Fireworks records with reporting agency, fire name and coordinates")
total = fs_query("count_fireworks", where=FIREWORKS, returnCountOnly="true")["count"]
recs = []
for off in range(0, total, 2000):
    d = fs_query(f"fireworks_full_{off}", where=FIREWORKS, outFields=FIELDS, returnGeometry="false",
                 orderByFields="objectid ASC", resultOffset=off, resultRecordCount=2000)
    recs += [f["attributes"] for f in d["features"]]
assert len(recs) == total and len({r["fod_id"] for r in recs}) == total, "page overlap or gap"
write_csv("fireworks_full_2015_2024.csv", recs)

# ---- 2. all-cause counts, server side ----------------------------------------------------
print("2/4 All-cause counts by state (about 150 small queries)")
by_cause, by_day = [], []
for s in CONUS:
    w = f"fire_year >= 2015 AND fire_year <= 2024 AND state = '{s}'"
    for r in count_by(f"allcause_cause_{s}", w, "fire_year,nwcg_general_cause"):
        by_cause.append({"state": s, **r})
    for lo, hi in [(2015, 2019), (2020, 2024)]:
        w2 = f"fire_year >= {lo} AND fire_year <= {hi} AND state = '{s}'"
        for r in count_by(f"allcause_doy_{s}_{lo}", w2, "fire_year,discovery_doy"):
            by_day.append({"state": s, **r})
    print(f"  {s}", end="", flush=True)
print()
study = fs_query("count_study", where=WHERE, returnCountOnly="true")["count"]
got = sum(r["n"] for r in by_cause)
assert got == study, f"cause counts ({got}) do not add up to the study count ({study})"
write_csv("allcause_by_state_year_cause.csv", by_cause)
write_csv("allcause_by_state_year_doy.csv", by_day)

# ---- 3. drought ----------------------------------------------------------------------------
y0, y1 = ARGS.drought_years
print(f"3/4 Drought Monitor county statistics: {' '.join(ARGS.drought_states)}, {y0}-{y1}")
for s in ARGS.drought_states:
    for y in range(y0, y1 + 1):
        url = USDM + "?" + urllib.parse.urlencode({"aoi": s, "startdate": f"1/1/{y}", "enddate": f"12/31/{y}", "statisticsType": 1})
        raw = fetch(f"raw/usdm_{s}_{y}.csv", url, "text/csv").decode("utf-8-sig")
        rows = list(csv.DictReader(io.StringIO(raw)))
        assert rows and "FIPS" in rows[0], f"unexpected drought response for {s} {y}"
    print(f"  {s}", end="", flush=True)
print()

# ---- 4. Census population and land area ----------------------------------------------------
print("4/4 Census county population estimates and land area")
fetch("raw/co-est2024-alldata.csv", CENSUS_POP)
fetch("raw/2024_Gaz_counties_national.zip", CENSUS_GAZ)
# County polygons (2024 cartographic boundary, 1:500k), used to place fires that lack a county code
fetch("raw/cb_2024_us_county_500k.zip", "https://www2.census.gov/geo/tiger/GENZ2024/shp/cb_2024_us_county_500k.zip")

# ---- package for upload --------------------------------------------------------------------
zip_path = shutil.make_archive(str(OUT), "zip", root_dir=OUT.parent, base_dir=OUT.name)
print(f"\nDone. {len(LOG)} files listed in {MANIFEST.name}.\nSend back this file: {zip_path}")
