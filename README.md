# Fireworks, Drought, and Wildfires

CS 5764 final dashboard · **Xiangxin Tang, Meizi Song, Ziliang Chen**

**Live dashboard:** [meizisong888.github.io/fireworks-drought-wildfires](https://meizisong888.github.io/fireworks-drought-wildfires/)  
**Public repository:** [meizisong888/fireworks-drought-wildfires](https://github.com/meizisong888/fireworks-drought-wildfires)

A static, English-language dashboard grounded in the supplied final Part 2 notebook and its stakeholder revisions. It opens with the verified full-study finding: **3,707 of 7,132 reported fireworks fires (52.0%) were discovered July 1–7, 2015–2024, excluding WV/NY.** The interactive default is **South Dakota, 2021–2024**, following Dana Whitcomb’s preference for a state daily profile and complete reported county codes.

## Open the website

From this repository root:

```bash
python -m http.server 8000 --bind 127.0.0.1 --directory docs
```

Open **http://127.0.0.1:8000/**. Do not double-click `index.html`: ES modules and local JSON fetches need HTTP. Stop the server with Ctrl+C. If the port is busy, choose another port and use that number in the URL. The server runs on the machine where the command is executed; for a remote workspace, forward that port to your laptop.

Entry point: [docs/index.html](docs/index.html). There is no npm build, backend, database, API key, or external runtime data request. D3 7.9.0 and its license are bundled locally. An internet connection is needed only if you follow a source link.

## What is implemented

- **Timing:** June 25–July 10, full calendar, and New Year profiles; July 4 versus July 1–7; equally sized comparison weeks; yearly counts and acres; leap-day exposure handled separately.
- **Places:** county bars, reporting agencies, original versus coordinate-placed counties, unknown-county accounting, selected-county yearly history and zero-inclusive state county median. State comparison supports counts, acres, fires per 100,000 residents per year, and fires per 1,000 land square miles per year.
- **Drought:** select any covered county in nine states and compare its average July 1–7 reported fireworks fires in Dry versus Other years. Two bars show annual means, group totals and year counts; the annual table exposes every classification and count. Single years, absent groups, unavailable coverage and recorded zeros have distinct displays. California 2021–2024 works when both groups are present.
- **Methods and evidence:** source links, coverage, definitions, reporting changes, missingness, cause-coding concerns and causal limits.
- **Interaction:** shared state/period, minimum fire size, WV/NY sensitivity, calendar and geographic view controls, county selection, keyboard/hover tooltips, Reset, filtered URL, CSV records and PNG chart export with caveats.

The first-screen headline is explicitly fixed full-study context. Interactive figures and descriptions update with their stated scope. The drought view shares state, years and minimum fire size. Its separate county selection does not change the geography view. Reported county codes take priority, with the existing validated coordinate assignments included; that rule is stated beside the chart.

## Rebuild the website data

The supplied archive has been extracted into `Dashboard_Part2/`; its 343 original files and the ZIP are preserved unchanged. No redownload is needed.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dashboard.txt
python scripts/build_dashboard_data.py
```

The script uses pandas, NumPy and the Python standard library. It reads the existing cleaned records, the Phase 3 all-cause aggregates, the downloaded USDM CSVs, and the Census population/Gazetteer files. It reuses the audited county assignments persisted by notebook E2; it does not overwrite or rerun the notebook, cleaning logs, downloads or figures.

Outputs:

- `docs/assets/data/`: compact daily/county aggregates, coverage/denominators, drought county-year assessments, and state-specific record files loaded only when requested.
- `artifacts/data-validation.json`: assertion results, independently checked example totals, annual drought examples with group means and SHA-256 hashes of every supplied source file.

The initial five JSON files total about **676 KB** uncompressed. The entire deployable site is about **2.1 MB**, including the lazy record files and D3. No shapefile, full all-cause record table, raw download folder or notebook is sent to the browser.

The data script runs **55 assertions**, including count/acre conservation, raw-ID/date checks, FIPS strings, leap years, drought grid completeness, same-state placement, fixed denominators, July 4 assessment matching, fire-extract coverage and independently specified California/South Dakota county examples. It fails rather than silently accepting a changed source snapshot.

## Browser verification

Optional separate environment:

```bash
python -m venv .venv-browser
source .venv-browser/bin/activate
python -m pip install -r requirements-browser.txt
python -m playwright install chromium
python tests/browser_dashboard.py
python tests/drought_dashboard.py
python tests/check_static.py
```

On Linux, Playwright may report missing browser system libraries; install the listed packages before rerunning. The tests start and stop their own static server, including a simulated GitHub Pages `/demo-repo/` path. They do not require the preview server to be running.

The completed Chromium run covers 17 groups of checks: source-to-screen values, links/reload, hover and keyboard interaction, county click-through, CSV and PNG downloads, state-normalized rates, missing and zero states, anomaly/placement/size switches, drought coverage, leap days, Reset, responsive widths and intentional HTTP failure handling. See [artifacts/browser-validation.json](artifacts/browser-validation.json), [desktop capture](artifacts/dashboard-1440.png), and [mobile capture](artifacts/dashboard-390.png).

The additional drought suite passed **12 check groups**, including source-CSV comparisons, California and South Dakota, full/recent periods, all four size thresholds, independent county selection, URL restoration, PNG captions, zero/one-group cases and missing-data fixtures. The supplied 6,800 July assessments are all available; missing-data fixtures are intercepted responses on isolated test pages, not fabricated deployment data. See [artifacts/drought-validation.json](artifacts/drought-validation.json). To test the deployed site, run `python tests/drought_dashboard.py --url https://meizisong888.github.io/fireworks-drought-wildfires/`.

The updated public GitHub Pages site also passed all 12 drought check groups on November 27, 2026. Seven deployed HTML/CSS/JS/data files matched the local version byte-for-byte. See [live browser results](artifacts/drought-live-validation.json) and [deployed asset hashes](artifacts/drought-deployment-assets.json).

Chromium was actually exercised at widths 1440, 1280, 768, 390 and 320 pixels, with no unresolved console errors or failed ordinary resources. The original deployment check is retained as historical evidence in [artifacts/live-deployment-validation.json](artifacts/live-deployment-validation.json); it predates the descriptive drought replacement. Firefox, Safari, assistive technology with a screen reader, and an actual classroom projector have not been tested.

## Publish `docs/` with GitHub Pages

The public repository is configured to publish **`main` → `/docs`**, with HTTPS enforced. The initial Pages workflow completed successfully on November 27, 2026. To update the site, regenerate data if needed, commit the changes and push to `main`; GitHub Pages deploys automatically. The repository's website link points to the live dashboard above.

For a new fork or another repository:

1. Place this project in your intended GitHub repository with `docs/` at the repository root. Commit `docs/` including `docs/.nojekyll`, the scripts, requirements and documentation. The supplied analytical source can remain in the repository for reproducibility, but only `docs/` is published. Keep videos/screenshots in `artifacts/`, outside the publishing folder.
2. Push to the branch you intend to publish, commonly `main`.
3. In the repository, open **Settings → Pages → Build and deployment**. Choose **Deploy from a branch**, select the branch and **`/docs`**, then **Save**. These are the supported branch-source steps in [GitHub’s official Pages documentation](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site).
4. Wait for the Pages deployment workflow to succeed. Open the exact URL reported by GitHub. Refresh a filtered view, test a download and confirm that the data files load.

All CSS, JavaScript, data and favicon paths are relative. No repository name or domain is hard-coded. A custom domain or GitHub Actions build is unnecessary for this buildless site. Do not publish the parent folder as the site root: the entry point is inside `docs/`.

## Three-minute demo and backup recording

Use [DEMO_SCRIPT.md](DEMO_SCRIPT.md) for the English 180-second route. It follows Dana’s task from the headline to South Dakota timing, county reporting context, drought interpretation and defensible state comparisons. The surrounding five minutes of an eight-minute presentation can cover the question, stakeholder revisions and implementation reflection; no slides were created.

The optional recorder drives the actual site in Chromium and saves a silent, captioned WebM:

```bash
source .venv-browser/bin/activate
python scripts/record_demo.py
```

An actual recording is included at [artifacts/demo-backup.webm](artifacts/demo-backup.webm). Recording again takes about three minutes. The captions are added only to the recording browser; the published site has no demo overlay. This is actual browser interaction, not an image slideshow. Keep the video locally before class; it is deliberately not a runtime website asset.

For a narrated backup: open the local site at 1280×800 or 1440×900, press Reset, start your OS screen recorder with microphone capture, follow the timed script, and save a local video. Watch the entire result, verify that July 4 tooltips and county labels are readable, and keep a second copy on the presentation laptop. Test local playback before class; the generated WebM has captions but no recorded voice.

## Project files and limitations

| Path | Purpose |
|---|---|
| `Dashboard_Part2/` | Unmodified supplied analysis, personas, rounds and data |
| `docs/` | Complete GitHub Pages publishing folder |
| `scripts/build_dashboard_data.py` | Deterministic data preparation and validation |
| `tests/browser_dashboard.py` | Real Chromium integration checks |
| `tests/drought_dashboard.py` | Source-to-screen drought checks, edge cases and optional live-site verification |
| `scripts/record_demo.py` | Real three-minute browser recording |
| `DEMO_SCRIPT.md` | Timed English live demo |
| `IMPLEMENTATION_NOTES.md` | Evidence, derived acceptance criteria, design and reflection |
| `artifacts/` | Actual validation outputs, screenshots, exports and backup video |

This is descriptive historical analysis, not a current-risk forecast. Fires are as reported; drought is not fire weather; population denominators are fixed to the 2020–2024 average. The supplied Step 3 requirements document is absent. Acceptance criteria were derived explicitly from the provided logs and transcripts, not from an unavailable document. See the implementation notes for the full evidence-to-feature mapping.
