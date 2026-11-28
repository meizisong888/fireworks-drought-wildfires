#!/usr/bin/env python3
"""Verify the descriptive view against source CSVs, then exercise real Chromium.

Missing-data responses below are labelled TEST FIXTURES, never deployment data.
An optional --url runs the same checks against the deployed static site.
"""
import argparse
import copy
import csv
import datetime as dt
import json
import math
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright, expect
from browser_dashboard import server

ROOT=Path(__file__).resolve().parents[1]
ART=ROOT/'artifacts'


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--url');args=parser.parse_args()
    httpd,base=(None,args.url) if args.url else server()
    source=list(csv.DictReader((ROOT/'Dashboard_Part2/clean/fires_fireworks_clean.csv').open()))
    drought=json.loads((ROOT/'docs/assets/data/drought.json').read_text())
    raw_cache={};checks=[];verified=[];errors=[];bad=[]

    def passed(s):checks.append(s);print('PASS',s,flush=True)

    def expected(st,fips,years,threshold=0):
        annual=[]
        for year in years:
            key=(st,year)
            if key not in raw_cache:
                raw_cache[key]=list(csv.DictReader((ROOT/f'Dashboard_Part2/phase3_data/raw/usdm_{st}_{year}.csv').open(encoding='utf-8-sig')))
            july4=dt.date(year,7,4)
            eligible=[r for r in raw_cache[key] if r['FIPS']==fips and 0<=(july4-dt.datetime.strptime(r['MapDate'],'%Y%m%d').date()).days<=6]
            row=max(eligible,key=lambda r:r['MapDate'])
            d1=float(row['D1'])
            records=[r for r in source if r['state']==st and r['fips_best']==fips and int(r['fire_year'])==year and '07-01'<=r['date'][5:]<='07-07' and float(r['fire_size'])>=threshold]
            annual.append(dict(year=year,d1=d1,group='Dry' if d1>=50 else 'Other',n=len(records)))
        groups={}
        for group in ['Dry','Other']:
            rows=[r for r in annual if r['group']==group]
            groups[group]=dict(years=[r['year'] for r in rows],n=sum(r['n'] for r in rows),mean=sum(r['n'] for r in rows)/len(rows) if rows else None)
        return annual,groups

    def assert_view(page,st,fips,years,threshold=0):
        annual,groups=expected(st,fips,years,threshold)
        table=page.locator('#drought-year-table tbody tr').evaluate_all('(rs)=>rs.map(r=>[...r.cells].map(c=>c.textContent))')
        assert len(table)==len(annual)
        for actual,want in zip(table,annual):
            assert int(actual[0])==want['year'] and float(actual[1])==want['d1'] and actual[2]==want['group'] and int(actual[3])==want['n'],(actual,want)
        for group,g in groups.items():
            bar=page.locator(f'#drought-chart .drought-bar[data-group="{group}"]')
            if g['mean'] is None:assert bar.count()==0
            else:
                assert bar.count()==1
                assert math.isclose(float(bar.get_attribute('data-value')),g['mean'],rel_tol=1e-12,abs_tol=1e-12)
                # SVG rectangles must start at the same zero baseline.
                assert math.isclose(float(bar.get_attribute('y'))+float(bar.get_attribute('height')),269,abs_tol=1e-8)
            if g['years']:
                summary=page.locator('#drought-groups').inner_text()
                assert ', '.join(map(str,g['years'])) in summary
        verified.append(dict(state=st,county=fips,years=years,minimumSize=threshold,annual=annual,groups=groups))

    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True)
        context=browser.new_context(viewport={'width':1280,'height':900},permissions=['clipboard-read','clipboard-write'])
        page=context.new_page()
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('console',lambda e:errors.append(e.text) if e.type=='error' else None)
        page.on('response',lambda r:bad.append([r.status,r.url]) if r.status>=400 else None)
        page.goto(base,wait_until='networkidle')
        expect(page.locator('html')).to_have_attribute('data-ready','true')
        expect(page.locator('#drought-county')).to_have_value('46017')
        assert_view(page,'SD','46017',[2021,2022,2023,2024])
        assert page.locator('#drought-county option').count()==66
        passed('Stable SD default is Buffalo; all 66 covered counties, including zero-record counties, are selectable')

        before={i:page.locator('#'+i).inner_text() for i in ['time-stats','geo-chart','hero-chart']}
        page.select_option('#drought-county','46102')
        assert all(page.locator('#'+i).inner_text()==v for i,v in before.items())
        assert_view(page,'SD','46102',[2021,2022,2023,2024])
        expect(page.locator('#drought-status')).to_contain_text('Dry years: No comparison years')
        assert page.locator('#drought-chart .drought-bar').count()==1
        passed('Drought county selection is isolated; only-Other years show their mean and an absent Dry group')

        page.select_option('#period','full')
        expect(page.locator('#drought-county')).to_have_value('46102')
        assert_view(page,'SD','46102',list(range(2015,2025)))
        scope=page.locator('#drought-coverage').inner_text()
        assert '98 of 208' in scope and '1 reported fires have no usable county' in scope
        drought_values=page.locator('#drought-year-table').inner_text()
        page.uncheck('#include-placed');page.select_option('#county','46085');page.select_option('#geo-window','all')
        assert page.locator('#drought-year-table').inner_text()==drought_values
        passed('Full period retains valid county; 98 placed records and one unplaced state record accounted for; geography controls do not alter drought')

        page.select_option('#drought-county','46017')
        assert_view(page,'SD','46017',list(range(2015,2025)))
        for size,threshold in [('1',.25),('2',1),('3',10),('0',0)]:
            page.select_option('#size',size)
            expect(page.locator('#drought-county')).to_have_value('46017')
            assert_view(page,'SD','46017',list(range(2015,2025)),threshold)
        passed('Dry/Other means and annual counts match source for full period and all four minimum-size filters')

        page.select_option('#period','recent');page.select_option('#state','CA')
        expect(page.locator('#drought-county')).to_have_value('06025')
        assert page.locator('#drought-county option').count()==58
        assert_view(page,'CA','06025',[2021,2022,2023,2024])
        assert page.locator('#drought-chart .drought-bar').count()==2
        assert page.locator('#drought-chart .interval').count()==0
        content=page.locator('#drought').inner_text().lower()
        assert not any(t in content for t in ['not estimable','bootstrap','fixed effect','coefficient','confidence interval'])
        passed('California Imperial: D1+ 100/100/0/0, fires 0/1/0/1, both group means 0.5; no former model UI')

        hit=page.locator('#drought-chart .drought-hit').first
        hit.hover();expect(page.locator('#tooltip')).to_contain_text('2021, 2022')
        hit.focus();hit.press('ArrowRight');expect(page.locator('#tooltip')).to_contain_text('2023, 2024')
        page.keyboard.press('Escape');expect(page.locator('#tooltip')).to_be_hidden()
        page.locator('#share').click();assert page.evaluate('navigator.clipboard.readText()')==page.url
        assert 'droughtCounty=06025' in page.url
        page.reload(wait_until='networkidle');expect(page.locator('#drought-county')).to_have_value('06025')
        assert_view(page,'CA','06025',[2021,2022,2023,2024])
        passed('Drought bar hover/keyboard data and share-link reload restore the new independent county')

        # Capture actual canvas captions as well as the downloaded PNG bytes.
        page.evaluate('''()=>{window.drawnText=[];const old=CanvasRenderingContext2D.prototype.fillText;CanvasRenderingContext2D.prototype.fillText=function(t,...args){window.drawnText.push(t);return old.call(this,t,...args);};}''')
        with page.expect_download() as download:page.locator('[data-chart=drought-chart]').click()
        png=ART/('drought-live-export.png' if args.url else 'drought-descriptive-export.png')
        download.value.save_as(png);assert png.read_bytes()[:8]==b'\x89PNG\r\n\x1a\n'
        caption=' '.join(page.evaluate('window.drawnText'))
        for phrase in ['Imperial County','2021–2024','All reported sizes','descriptive comparison','not a causal estimate','not the entire year','2021, 2022']:assert phrase in caption,phrase
        passed('Actual drought PNG contains county, filters, group years and causal/seasonal caveats')

        page.select_option('#drought-county','06001')
        assert_view(page,'CA','06001',[2021,2022,2023,2024])
        expect(page.locator('#drought-takeaway')).to_contain_text('No matching reported fires in the selected county-years.')
        assert page.locator('#drought-chart .drought-zero').count()==2
        page.select_option('#drought-county','06025');page.select_option('#period','2021')
        assert_view(page,'CA','06025',[2021])
        expect(page.locator('#drought-status')).to_contain_text('Only one year is selected')
        assert page.locator('#drought-chart .drought-bar').count()==1
        page.select_option('#state','RI')
        expect(page.locator('#drought-county')).to_be_disabled()
        expect(page.locator('#drought-chart')).to_contain_text('No drought data for this state')
        assert page.locator('#drought-chart svg').count()==0
        passed('Two observed zero groups, one selected year, and uncovered state have distinct correct displays')

        # TEST FIXTURES: the supplied real snapshot has no missing July assessment.
        # Intercept responses only in isolated test pages, never change site files.
        for kind in ['missing-assessment','invalid-date','missing-fire-coverage','zero-groups-with-excluded-records']:
            fixture=copy.deepcopy(drought)
            if kind=='missing-fire-coverage':fixture['fireCoverage']=[r for r in fixture['fireCoverage'] if r!=['CA',2022]]
            else:
                for r in fixture['assessments']:
                    if r[0]=='06025' and (r[1]==2022 or kind=='zero-groups-with-excluded-records' and r[1]==2024):
                        if kind in ['missing-assessment','zero-groups-with-excluded-records']:r[2]=None;r[3]=None
                        else:r[2]='20220620' # too old and not Tuesday
            isolated=context.new_page()
            isolated.route('**/drought.json',lambda route:route.fulfill(status=200,content_type='application/json',body=json.dumps(fixture)))
            isolated.goto(base+'?state=CA&period=recent&droughtCounty=06025',wait_until='networkidle')
            expect(isolated.locator('#drought-status')).to_contain_text('Unavailable')
            second=isolated.locator('#drought-year-table tbody tr').nth(1).inner_text()
            assert 'Unavailable' in second
            dry=isolated.locator('.drought-bar[data-group=Dry]')
            assert dry.get_attribute('data-value')=='0' # valid 2021 only, n=0; excludes 2022
            if kind!='missing-fire-coverage':assert 'Unavailable\tUnavailable\t1' in second
            if kind=='zero-groups-with-excluded-records':
                assert isolated.locator('.drought-bar[data-group=Other]').get_attribute('data-value')=='0'
                expect(isolated.locator('#drought-takeaway')).to_contain_text('county-years used for these averages')
                expect(isolated.locator('#drought-takeaway')).not_to_contain_text('No matching reported fires in the selected county-years.')
            isolated.close()
        passed('Labelled missing-assessment, invalid-date and missing-fire-coverage test fixtures remain unavailable and are excluded from means')

        for width in [1280,768,390,320]:
            page.set_viewport_size({'width':width,'height':900})
            for query in ['state=CA&period=recent&droughtCounty=06025','state=SD&period=recent&droughtCounty=46102','state=CA&period=recent&droughtCounty=06001']:
                page.goto(base+'?'+query,wait_until='networkidle')
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
                overflow=page.locator('#drought svg text').evaluate_all('(els)=>els.filter(e=>{const r=e.getBoundingClientRect();return r.width&&(r.left<0||r.right>innerWidth+1)}).map(e=>e.textContent)')
                assert not overflow,(width,overflow)
            if width==390:page.goto(base+'?state=CA&period=recent&droughtCounty=06025',wait_until='networkidle');page.locator('#drought').screenshot(path=str(ART/'drought-descriptive-mobile.png'))
        passed('Comparison, one-group and zero-group layouts fit 1280/768/390/320 pixel widths')
        page.locator('#reset').click();expect(page.locator('#drought-county')).to_have_value('46017')
        assert page.locator('#time-stats .value').all_text_contents()[:3]==['310','178','48']
        assert page.locator('#hero-chart svg').count()==1
        expect(page.locator('#geo-chart')).to_contain_text('Oglala Lakota')
        passed('Reset restores documented default; original headline, timing totals and county chart remain intact')
        assert not errors,errors;assert not bad,bad
        passed('No browser console/page errors or failed ordinary resource requests')
        context.close();browser.close()
    if httpd:httpd.shutdown()
    report=dict(url=base if args.url else '/demo-repo/',checks=checks,verifiedSourceComparisons=verified,
                errors=errors,failedResources=bad,fixtures='Missing-data cases are isolated intercepted test responses; not deployed data.')
    target=ART/('drought-live-validation.json' if args.url else 'drought-validation.json')
    target.write_text(json.dumps(report,indent=2)+'\n')
    print(f'PASS: {len(checks)} drought validation groups. Report: {target}')


if __name__=='__main__':main()
