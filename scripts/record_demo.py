#!/usr/bin/env python3
"""Record a real ~3-minute Chromium walkthrough, with captions and no audio.

Requires Playwright + Chromium. This drives the built site, not still images.
The caption layer exists only in the recording browser, never in docs/.
"""
from pathlib import Path
import sys
import time
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tests'))
from browser_dashboard import server


def main():
    httpd, base = server()
    target = ROOT / 'artifacts/demo-backup.webm'
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={'width':1280,'height':800},
                    record_video_dir=str(ROOT/'artifacts/recording-tmp'), record_video_size={'width':1280,'height':800})
        page = context.new_page()
        page.goto(base, wait_until='networkidle')
        page.wait_for_selector('html[data-ready=true]')
        page.evaluate('''()=>{
          const caption=document.createElement('div');caption.id='demo-caption';
          Object.assign(caption.style,{position:'fixed',bottom:'12px',left:'24px',right:'24px',zIndex:1000,
            background:'#172e38f2',color:'white',borderRadius:'8px',padding:'13px 20px',font:'16px/1.5 Arial',
            boxShadow:'0 3px 12px #0003',pointerEvents:'none'});document.body.append(caption);
        }''')
        start = time.monotonic()

        def until(seconds):
            remaining = start + seconds - time.monotonic()
            if remaining>0:page.wait_for_timeout(remaining*1000)

        def caption(message):
            page.locator('#demo-caption').evaluate('(el,t)=>el.textContent=t', 'BACKUP DEMO · SILENT RECORDING  |  '+message)
            print(f'{time.monotonic()-start:.0f}s {message}',flush=True)

        def scroll(selector,offset=20):
            page.locator(selector).evaluate('(el,offset)=>window.scrollTo({top:el.getBoundingClientRect().top+scrollY-offset,behavior:"smooth"})',offset)
            page.wait_for_timeout(700)

        caption('Full study: 3,707 of 7,132 reported fireworks fires (52%) were discovered July 1–7. WV/NY excluded; 2015–2024.')
        until(25)
        scroll('#timing')
        caption('Dana’s task: inspect South Dakota, 2021–2024. July 1–7 has 178 of 310 records; July 4 alone has 48.')
        page.locator('#timing-chart .hit').filter(has=page.locator('title',has_text='Jul 4 ·')).hover()
        until(42)
        page.mouse.move(20,20)
        page.locator('#timing .data-details summary').click()
        scroll('#year-table',170)
        caption('The neighbouring comparison uses equal seven-day windows. These are reported discovery dates, not verified ignition times.')
        until(55)
        page.locator('#timing .data-details summary').click()
        scroll('#places')
        caption('County totals include reporting context. Oglala Lakota: 53 July-week records, all reported by BIA in this period.')
        page.locator('#geo-chart [role=button]').filter(has_text='Oglala Lakota').click()
        until(66)
        scroll('#county-detail')
        caption('Its four yearly counts are 30, 12, 0 and 11. A four-year total alone would hide that concentration in 2021.')
        until(80)
        page.locator('#records-details summary').click()
        scroll('#records-details')
        page.wait_for_selector('#record-table tbody')
        caption('Inspect actual IDs, names, dates, acres and reporting agencies. The CSV contains all 53 matching records.')
        with page.expect_download() as dl:page.locator('#download-records').click()
        dl.value.save_as(ROOT/'artifacts/demo-records.csv')
        until(90)
        scroll('#explore')
        page.select_option('#period','full')
        caption('Switch all linked views to 2015–2024. The older records need explicit county-placement provenance.')
        until(97)
        scroll('#places')
        page.select_option('#county','46102')
        caption('Oglala Lakota now has 208 July-week records; 98 were placed from coordinates. Toggle placements to see 110 reported-county records.')
        until(103)
        page.uncheck('#include-placed')
        until(109)
        page.check('#include-placed')
        until(115)
        scroll('#drought')
        page.select_option('#drought-county','46017')
        caption('Within Buffalo County, the full decade has 3 dry years with 20 records and 7 other years with 12: averages 6.67 versus 1.71 per July 1–7 week.')
        page.locator('#drought-chart .drought-hit').first.hover()
        until(127)
        page.mouse.move(20,20)
        scroll('#drought-annual',180)
        caption('The annual table exposes each drought classification and recorded count, including zeros. This is descriptive: weather, fireworks use, restrictions and reporting can also differ.')
        until(140)
        scroll('#places')
        page.locator('[data-geo=states]').click()
        page.select_option('#geo-window','all')
        caption('For state comparisons, use a named denominator: Census 2020–2024 average population. Full-period South Dakota: 10.99 reported fires per 100,000 residents per year.')
        page.locator('#geo-chart [role=button]').filter(has_text='South Dakota').hover()
        until(152)
        page.mouse.move(20,20)
        page.select_option('#geo-metric','area')
        caption('Change to land area: South Dakota has 1.32 reported fires per 1,000 land square miles per year. Neither rate measures risk per firework.')
        until(165)
        scroll('#methods')
        caption('Methods keep source links, missingness and causal limits visible. Filters are preserved in the page URL; chart exports include caveats.')
        until(176)
        scroll('#explore')
        page.locator('#reset').click()
        caption('Reset returns to the documented Dana default: South Dakota, 2021–2024, all reported sizes.')
        until(180)
        video = page.video
        context.close()
        video.save_as(target)
        video.delete()
        browser.close()
    httpd.shutdown()
    print(f'Recorded actual browser video: {target} ({target.stat().st_size:,} bytes)',flush=True)


if __name__=='__main__':main()
