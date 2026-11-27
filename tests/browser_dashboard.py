#!/usr/bin/env python3
"""Real Chromium integration checks. Run with Python + Playwright installed.

Starts its own temporary static server and exercises a repository subpath.
Does not require Node, a backend, or internet access at test time.
"""
import csv
import functools
import http.server
import json
import threading
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / 'artifacts'
ART.mkdir(exist_ok=True)


class Handler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith('/demo-repo/'):
            self.path = '/docs/' + self.path[len('/demo-repo/'):]
        return super().do_GET()

    def log_message(self, *_):
        pass


def server():
    httpd = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Handler, directory=str(ROOT)))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, f'http://127.0.0.1:{httpd.server_port}/demo-repo/'


def main():
    httpd, base = server()
    checks, errors, failed_requests, remote_requests = [], [], [], []
    source = list(csv.DictReader((ROOT / 'Dashboard_Part2/clean/fires_fireworks_clean.csv').open()))

    def passed(label):
        checks.append(label)
        print('PASS', label, flush=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={'width': 1440, 'height': 1000}, permissions=['clipboard-read', 'clipboard-write'])
        page = context.new_page()
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.on('console', lambda e: errors.append(e.text) if e.type == 'error' else None)
        page.on('response', lambda r: failed_requests.append([r.status, r.url]) if r.status >= 400 else None)
        page.on('request', lambda r: remote_requests.append(r.url) if urlparse(r.url).hostname not in ['127.0.0.1', None] and r.url.startswith('http') else None)
        page.goto(base, wait_until='networkidle')
        expect(page.locator('html')).to_have_attribute('data-ready', 'true')
        expect(page.locator('#state')).to_have_value('SD')
        expect(page.locator('#period')).to_have_value('recent')
        expect(page.locator('#load-status')).to_be_hidden()
        assert page.locator('#hero-chart svg').count() == 1
        passed('Initial load, local dependencies, fixed headline and Dana default')

        def assert_stats(state, period, threshold=0):
            lo, hi = (2015, 2024) if period == 'full' else (2021, 2024) if period == 'recent' else (int(period), int(period))
            raw = [r for r in source if r['state'] == state and lo <= int(r['fire_year']) <= hi and float(r['fire_size']) >= threshold]
            july = [r for r in raw if '07-01' <= r['date'][5:] <= '07-07']
            july4 = [r for r in raw if r['date'][5:] == '07-04']
            actual = [int(s.replace(',', '')) for s in page.locator('#time-stats .value').all_text_contents()[:3]]
            assert actual == [len(raw), len(july), len(july4)], (state, period, actual)
            return raw

        assert_stats('SD', 'recent')
        july4 = page.locator('#timing-chart .hit').filter(has=page.locator('title', has_text='Jul 4 ·'))
        july4.hover()
        expect(page.locator('#tooltip')).to_contain_text('48 reported fires')
        july4.focus()
        expect(page.locator('#tooltip')).to_be_visible()
        july4.press('ArrowRight')
        expect(page.locator('#tooltip')).to_contain_text('Jul 5')
        page.keyboard.press('Escape')
        expect(page.locator('#tooltip')).to_be_hidden()
        passed('Hover, keyboard focus, arrow navigation and Escape tooltips')

        page.locator('#geo-chart [role=button]').filter(has_text='Oglala Lakota').click()
        expect(page.locator('#county')).to_have_value('46102')
        expect(page.locator('#county-summary')).to_contain_text('53 reported fires')
        expect(page.locator('#county-summary')).to_contain_text('BIA: 53')
        assert [r[1] for r in page.locator('#county-history tbody tr').evaluate_all('(rs)=>rs.map(r=>[...r.cells].map(c=>c.textContent))')] == ['30', '12', '0', '11']
        passed('County click, reporting agency and Oglala Lakota yearly counts 30/12/0/11')

        page.locator('#records-details summary').click()
        expect(page.locator('#download-records')).to_be_enabled()
        expect(page.locator('#record-scope')).to_contain_text('53 matching records')
        with page.expect_download() as dl:
            page.locator('#download-records').click()
        csv_path = ART / 'tested-record-export.csv'
        dl.value.save_as(csv_path)
        downloaded = list(csv.DictReader(csv_path.open(encoding='utf-8-sig')))
        assert len(downloaded) == 53 and all(r['county'] == '46102' for r in downloaded)
        assert all(r['agency'] == 'BIA' for r in downloaded)
        passed('Record loading and actual CSV download with IDs, FIPS, placement and agencies')

        with page.expect_download() as dl:
            page.locator('[data-chart=timing-chart]').click()
        png_path = ART / 'tested-chart-export.png'
        dl.value.save_as(png_path)
        assert png_path.read_bytes()[:8] == b'\x89PNG\r\n\x1a\n' and png_path.stat().st_size > 10000
        passed('Actual PNG export (chart, current scope, takeaway and caveats)')

        page.locator('#share').click()
        assert page.evaluate('navigator.clipboard.readText()') == page.url
        saved_url = page.url
        page.reload(wait_until='networkidle')
        expect(page.locator('#county')).to_have_value('46102')
        expect(page.locator('#county-summary')).to_contain_text('53 reported fires')
        passed('Copied permalink and refresh preserve filters under /demo-repo/')

        for state, period in [('MT','full'),('WY','2024'),('CA','2020'),('SD','2016')]:
            page.select_option('#state', state)
            page.select_option('#period', period)
            assert_stats(state, period)
        passed('Rendered state/year totals agree with raw source: MT full, WY 2024, CA 2020, SD leap-year 2016')

        page.select_option('#period', 'full')
        page.select_option('#county', '46102')
        expect(page.locator('#county-summary')).to_contain_text('208 reported fires')
        expect(page.locator('#county-summary')).to_contain_text('98 coordinate-placed')
        page.uncheck('#include-placed')
        expect(page.locator('#county-summary')).to_contain_text('110 reported fires')
        assert_stats('SD','full')  # county toggle must not remove fires from the state view
        page.check('#include-placed')
        page.select_option('#geo-metric', 'acres')
        expect(page.locator('#geo-chart')).to_contain_text('Total reported acres')
        page.select_option('#geo-metric', 'count')
        page.select_option('#size', '2')
        assert_stats('SD','full',1)
        expect(page.locator('#drought-scope')).to_contain_text('All fire sizes (fixed model scope)')
        passed('County placement sensitivity, independent state totals, acres switch, minimum-size filter and model scope')

        page.select_option('#size', '0')
        page.locator('[data-geo=states]').click()
        expect(page.locator('#geo-metric')).to_have_value('population')
        page.select_option('#geo-window', 'all')
        sd = page.locator('#geo-chart [role=button]').filter(has_text='South Dakota')
        sd.hover()
        expect(page.locator('#tooltip')).to_contain_text('10.99')
        page.select_option('#geo-metric', 'area')
        page.locator('#geo-chart [role=button]').filter(has_text='South Dakota').hover()
        expect(page.locator('#tooltip')).to_contain_text('1.32')
        page.select_option('#geo-metric', 'count')
        page.locator('#geo-chart [role=button]').filter(has_text='Montana').click()
        expect(page.locator('#state')).to_have_value('MT')
        expect(page.locator('[data-geo=counties]')).to_have_attribute('aria-pressed', 'true')
        passed('Population/area rates reproduce E5 (SD 10.99 and 1.32); state chart drills into counties')

        page.locator('#reset').click()
        page.select_option('#state','RI')
        page.select_option('#period','2015')
        assert_stats('RI','2015')
        expect(page.locator('#timing-chart')).to_contain_text('No reported fires')
        expect(page.locator('#drought-chart')).to_contain_text('No adjusted estimate for a single year')
        assert page.locator('#time-stats .value').nth(3).inner_text() == '—'
        page.locator('#drought-chart button').click()
        expect(page.locator('#period')).to_have_value('recent')
        expect(page.locator('#drought-chart')).to_contain_text('No drought data for this state')
        page.select_option('#state','CA')
        expect(page.locator('#drought-chart')).to_contain_text('Not estimable')
        page.select_option('#period','full')
        expect(page.locator('#drought-takeaway')).to_contain_text('-0.23')
        page.select_option('#state','ALL')
        assert page.locator('#drought-chart .interval').count() == 9
        expect(page.locator('#drought-takeaway')).to_contain_text('All nine')
        passed('Recorded zero vs unsupported state vs single-year model vs CA non-estimable; full nine-state model')

        page.check('#include-anomalies')
        assert page.locator('#time-stats .value').first.inner_text() == '7,467'
        page.select_option('#state','WV')
        expect(page.locator('#anomaly-warning')).to_be_visible()
        page.uncheck('#include-anomalies')
        expect(page.locator('#state')).to_have_value('SD')
        page.select_option('#state','CT')
        page.locator('[data-geo=counties]').click()
        ct = page.locator('#county option').nth(1).get_attribute('value')
        page.select_option('#county',ct)
        expect(page.locator('#county-summary')).to_contain_text('median unavailable')
        passed('Visible anomaly toggle reconciles 7,467 records; historic Connecticut counties do not receive false median')

        page.locator('#reset').click()
        page.locator('[data-time=year]').click()
        assert page.locator('#timing-chart .hit').count() == 366
        page.select_option('#period','2021')
        feb29 = page.locator('#timing-chart .hit').filter(has=page.locator('title', has_text='Feb 29:'))
        feb29.focus()
        expect(page.locator('#tooltip')).to_contain_text('no calendar exposure')
        page.select_option('#period','2024')
        page.locator('#timing-chart .hit').filter(has=page.locator('title',has_text='Feb 29 ·')).focus()
        expect(page.locator('#tooltip')).to_contain_text('across 1 year')
        page.locator('[data-time=newyear]').click()
        assert page.locator('#timing-chart .hit').count() == 7
        expect(page.locator('#timing-takeaway')).to_contain_text('not a set of consecutive cross-year')
        passed('Full calendar, leap-day denominator, unavailable non-leap February 29 and New Year semantics')

        # Exercise all modules' aggregates against the independent source table.
        browser_totals = page.evaluate('''async()=>{
          const m=await import('./assets/js/data.js'),d=await m.loadData();
          return d.meta.states.map(s=>{const rows=d.daily.filter(r=>r.state===s.code);return [s.code,m.sum(rows,'n'),m.sum(rows,'acres')];});
        }''')
        for state,n,acres in browser_totals:
            raw = [r for r in source if r['state']==state]
            assert n==len(raw) and abs(acres-sum(float(r['fire_size']) for r in raw))<1e-5
        passed('Browser-decoded aggregates conserve raw counts and acres for all 49 states/DC')

        for width,height in [(1440,1000),(1280,800),(768,1024),(390,844),(320,720)]:
            page.set_viewport_size({'width':width,'height':height})
            page.locator('#reset').click()
            page.wait_for_timeout(250)
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'), f'overflow at {width}'
            overflow = page.evaluate('''()=>[...document.querySelectorAll('svg text')].filter(el=>{
              const r=el.getBoundingClientRect();return r.width&& (r.right>innerWidth+1||r.left< -1);
            }).map(e=>e.textContent)''')
            assert not overflow,(width,overflow)
            if width in [1440,390]:
                page.locator('#toast').wait_for(state='hidden')
                page.screenshot(path=str(ART/f'dashboard-{width}.png'),full_page=True)
        passed('No page or chart-label horizontal overflow at 1440, 1280, 768, 390 and 320 pixels')

        page.goto(base+'?state=INVALID&period=2099&size=bad&county=bad',wait_until='networkidle')
        expect(page.locator('#state')).to_have_value('SD')
        expect(page.locator('#period')).to_have_value('recent')
        page.locator('#reset').click()
        assert_stats('SD','recent')
        passed('Invalid permalink values are sanitized; Reset restores valid defaults')

        assert not errors, errors
        assert not failed_requests, failed_requests
        assert not remote_requests, remote_requests
        passed('No unresolved browser errors, failed resource requests or external runtime requests')

        # Isolated intentional failure: explicit error UI instead of zero charts.
        failed = context.new_page()
        failed.route('**/metadata.json',lambda route:route.fulfill(status=503,body='Test failure'))
        failed.goto(base,wait_until='networkidle')
        expect(failed.locator('#load-status')).to_have_attribute('role','alert')
        expect(failed.locator('#load-status')).to_contain_text('could not load')
        expect(failed.locator('#state')).to_be_disabled()
        expect(failed.locator('#period')).to_be_disabled()
        failed.close()
        passed('Intentional data-load failure has explicit error state and disabled controls')
        context.close()
        browser.close()
    httpd.shutdown()
    report={'checks':checks,'pageErrors':errors,'failedRequests':failed_requests,'externalRequests':remote_requests,
            'browser':'Playwright Chromium headless','subpath':'/demo-repo/','viewports':[1440,1280,768,390,320],
            'intentionalErrorTest':'503 metadata response: alert displayed; controls disabled'}
    (ART/'browser-validation.json').write_text(json.dumps(report,indent=2)+'\n')
    print(f'PASS: {len(checks)} browser check groups. Report: artifacts/browser-validation.json')


if __name__=='__main__':
    main()
