# Implementation notes

**Project:** Fireworks, Drought, and Wildfires · CS 5764  
**Team:** Xiangxin Tang, Meizi Song, Ziliang Chen

## Evidence read before implementation

The workspace initially contained only `Dashboard_Part2_submission(3).zip`. It was inspected and safely extracted without replacing an existing checkout. No applicable `AGENTS.md` was found in the workspace, its ancestor directories or the extracted project.

The implementation read the supplied [README](Dashboard_Part2/README.md), [notebook](Dashboard_Part2/Part2_cleaning_and_analysis.ipynb) including the final Part D responses and Part E, [personas](Dashboard_Part2/personas/personas.md), all three rounds’ briefings/transcripts and final response, [request register](Dashboard_Part2/clean/request_register.csv), [revision log](Dashboard_Part2/clean/revisions_round3.csv), [robustness matrix](Dashboard_Part2/clean/robustness_matrix.csv), relevant cleaning code and the downloaded-data manifest.

The README refers to a separate Step 3 requirements document in the group’s Claude document. That document is **not in the supplied archive**. The acceptance criteria below are **derived from the supplied records and the user’s implementation brief**. They are not presented as an exported or previously approved requirements document.

The personas were played by LLMs, as the supplied materials explicitly state. This implementation performed data checks and automated browser interaction; it did **not** conduct new human stakeholder interviews or human usability testing.

## Core question and defensible story

The dashboard asks: **When and where were fireworks-caused wildfires reported, and did the same county record more July 1–7 fires in dry years than in other years?**

The first-screen finding uses one fixed denominator: 3,707 / 7,132 = **52.0%** of reported fireworks fires discovered July 1–7, 2015–2024, contiguous 48 states + DC, WV/NY excluded. The sensitivity including those flagged states is 3,710 / 7,467 = 49.7%. The final ≥1-acre sensitivity on the same excluded-state base is 44.3%, not the 40.4% calculated on the all-record base. The hero is explicitly labelled full-study context and is not rewritten as a claim about every filter combination.

Several earlier statements are superseded:

| Earlier statement or gap | Final evidence used | Implementation response |
|---|---|---|
| Half the fires but “only 7% of acres” | Round 3 F2: a few large fires dominate acreage; the statement is fragile | No acre-share headline. Counts and acres are separate metrics; yearly counts/acres and named downloadable records remain available. |
| SD/MT/CO/WY raw counts imply greater danger | F3 size sensitivity and E1 reporting-agency evidence | Describe reported counts; add minimum size, denominator choices and agency labels. No risk score or implied ranking of danger. |
| County ranking unsafe because agency and location are missing | E1/E2 downloaded agency fields and persisted coordinate placements | County view enabled with agency context, placement toggle and explicit excluded/unplaced counts. Recent complete-county period is default. |
| Pooled dry county-weeks show more fires | R7 withdrawal; E4 warns that comparison choices change the interpretation | The current user-requested view compares one county across years. It is explicitly descriptive, does not adjust other differences between years, and makes no causal or significance claim. |
| SD’s earlier drought relationship was overstated | E4 showed the importance of differences between years | Keep the historical analysis intact. The replacement answers the narrower descriptive question and explicitly names weather, fireworks use, restrictions and reporting as alternative explanations. |
| Data missing for persona states and no normalization | E4/E5 supplement the early request register | Use the appended Phase 3 outcomes, not the stale earlier “not answerable” status. |
| Expert’s first-screen caveat says no population adjustment is available | E5 later added population and land area | Preserve reporting/cause/exposure cautions, but state the actual available population adjustments and still-missing fireworks-use denominator. |

E3’s all-cause context reduces the appeal of a simple relabelling-only story, but it does not prove cause labels are unbiased. The site retains “reported as fireworks-caused,” and does not adopt the stronger suggestion that the true spike must be understated.

## Design decisions and actual persona tasks

**Dana Whitcomb** needs a quick state daily profile, county context, reporting agencies and a drought comparison in her region. Round 2 explicitly prioritizes the state profile and 2021–2024 county coverage, prefers counts with sample sizes at county level, and prefers per-capita rates for state comparisons. The dashboard starts in South Dakota, a documented focus state, in 2021–2024. It does not claim Dana is employed by South Dakota or translate discovery dates into patrol recommendations.

**Marcus Reyes** needs quotable definitions, sample sizes, reporting agency/fire-name records, CSV export, permalinks and sensitivity controls. Every state/period/control choice is encoded in the URL. Records are loaded for one selected state and exported with their IDs and county provenance. PNG export includes the current scope, takeaway and caveats. State comparison defaults to the per-capita metric when opened.

**Dr. Helen Okafor** challenges cause labelling, reporting changes, small samples, silent join loss and confounding. The first screen carries reporting limitations. Calendar dates are correctly aligned; year tables/history mark InFORM’s 2021 boundary. County placement and drought exclusions remain visible. Missing assessments and absent comparison groups are never plotted as zero. The annual table makes classification, denominators and recorded zeros inspectable. This redesign follows the latest user request; no new persona approval or validation of a causal claim is implied.

Three analytic sections plus a methods section form the main route. A sorted bar chart was chosen over a map because it makes exact comparisons and agency labels easier to read and avoids loading large geometry. Orange identifies July 4 or the selected place, navy indicates reported counts, teal identifies coordinate placements in count bars, and shading identifies the July-week window. Labels, direct values and tooltip text carry the meaning in addition to color.

The full-year calendar and New Year tabs answer timing follow-ups without expanding the page into unrelated charts. New Year explicitly pools December 28–31 and January 1–3 within selected calendar years; it does not pretend those dates form consecutive complete holiday seasons at the study boundaries.

## Data and implementation contract

- Buildless HTML/CSS/ES modules; local D3 7.9.0; no backend, API keys, live data requests or web fonts. All deployed assets live under `docs/`, with relative paths and `.nojekyll`.
- The pandas/NumPy script reads existing files and writes only website data and validation artifacts. The original archive and its 343 extracted files are unchanged, verified byte-for-byte.
- Daily cells retain state, year, month-day, size band, count and acres. Geographic cells additionally retain county, July-window membership, placement provenance and reporting agency. Unknown counties have an explicit empty key, not an invented county or a zero.
- Count = unique FOD records retained by the project. Acres = sum of final reported size. Candidate cross-system duplicates stay flagged, as in the main source analysis. No silent deduplication or cause recoding was added.
- Calendar alignment uses month-day strings and a leap reference calendar. February 29 is divided by the number of selected leap years, not every selected year; no selected leap year means no calendar exposure.
- Both neighbouring windows have seven days. The July ratio divides `July count / (7 × years)` by `(before + after) / (14 × years)`. It is undefined with a zero comparison denominator and flagged when that denominator has fewer than ten records.
- County FIPS is text throughout. Existing reported FIPS wins over spatial placement. The site reuses E2’s audited `fips_best` and `fips_source`; it does not rerun spatial overlay in the browser or overwrite reported locations.
- County medians use the full Census county list, including recorded zeros. Connecticut is an explicit exception: historic reported counties do not match the 2024 planning-region geography, so only the historical records are shown and no comparable state county median is claimed.
- State rates divide selected fires by selected year count and the fixed Census 2020–2024 average population, or 2024 land area. They are not annually matched population rates, burned-area fractions, or exposure to fireworks.
- USDM covers nine states, 680 counties and 355,640 unique weekly cells. Repeated boundary assessments are compared before deduplication. The July 4 assessment is the latest Tuesday dated on or before July 4, no more than six days earlier. The 6,800 full-period county-year outcomes include observed-assessment cells with zero recorded fires; missing geography remains excluded and counted.
- The drought JSON contains all 680 covered counties, one explicit assessment row per county-year, and observed fire-extract coverage for all 90 drought-state/year combinations. It contains no regression coefficients. Counts use the existing geography aggregate and its size bands, so the bar, annual table and descriptive text use the same records.
- Dry means D1+ ≥50% around July 4; Other means D1+ <50%, not “no drought.” Each mean is group fire total divided by the number of years with both a valid assessment and known fire coverage. Missing assessments are Unavailable; observed no-record county-years are zero. One selected year remains inspectable, with an explicit explanation that both classes are needed to compare across years.
- State, period and minimum fire size are shared. The local drought county is encoded as `droughtCounty` in the URL and is independent of the geography county, window and placement toggle. Valid county selections persist. Otherwise the default is alphabetical: first with both groups and at least one record, then both groups, then any available assessment, then the first covered county. It never ranks by the dry–other difference.
- All drought counts include original reported FIPS first and the existing validated coordinate placements when needed. State-level unplaced counts are disclosed. Fire coverage refers to the complete retrieved report extract, not a guarantee that every real fire was reported.
- The initial JSON payload is approximately 676 KB; all deployable assets, including lazy record files, total approximately 2.1 MB uncompressed. Raw geometry and large original data are excluded from `docs/`.

## Derived acceptance criteria and completion

These are derived implementation criteria, not a claim to have read the missing Step 3 document.

| Criterion | Source in supplied materials / brief | Status and evidence |
|---|---|---|
| First screen states the finding, scope and caveat before interaction | Final F1/F3; Okafor’s first-screen condition; user section IV | Complete: fixed 52% headline, denominator, three-window plot and reporting caveat |
| State daily profile and clear July 4/July-week distinction | R1, R3, Dana Round 2; user A | Complete: three calendar modes, annual comparison table and exact tooltips |
| Recent county default and optional full decade | Dana/Marcus Round 2, R2; E2 | Complete: 2021–2024 default, full-period dropdown, placement rule and loss accounting |
| County agency, per-year history, zero-inclusive comparison | R2/R10/R12; E1/E2 | Complete, except CT median intentionally unavailable; observed county counts and agencies checked in browser |
| State normalized rates with denominator source/year | R8b+; E5 | Complete: per 100k people/year and per 1,000 land sq mi/year, tested against E5 |
| Distinct count, acres, cause-share and rate concepts | R5, R8a+, F2/F3; user data requirements | Complete: separate metric labels, annual counts/acres, selected-fire share of all-cause context, no acre-share headline |
| Minimum-size sensitivity and WV/NY toggle | F3 and R13 | Complete: four size thresholds, explicit exclusion toggle, flagged-state warning |
| Descriptive same-county drought comparison, coverage, sample size and limits | Latest user redesign request; R11+ and expert F5 motivate transparency; E4 supplies the assessment rule | Complete: two annual means, group years/totals, annual table, valid zero/absent/unavailable states, California recent comparison and explicit descriptive limits |
| Share links, CSV records, PNG chart exports | R8e+/R8h; Marcus Round 2 | Complete: actual clipboard, reload, CSV download and PNG generation tested |
| Relative paths, local dependencies, GitHub Pages readiness | User technical brief | Complete locally and online: `/demo-repo/` prefix tested; public GitHub Pages deployment verified November 27, 2026, from `main` → `/docs` |
| Reproducible preparation and source validation | User VI | Complete: 55 build assertions, input hashes, source-to-screen checks and unchanged-source archive comparison |
| Accessible controls, keyboard values, responsive layout and error states | User V/VII | Complete for implemented keyboard interactions and Chromium widths 1440/1280/768/390/320; no screen-reader audit or other-engine test claimed |
| English timed demonstration and reflection materials | User VIII | Complete: DEMO_SCRIPT.md, these notes, README; actual captioned silent browser video generated separately |

## What was actually run

The revised data build passed **55 assertions**. Representative values are saved in `artifacts/data-validation.json`: SD recent (310 total / 178 July-week / 48 July 4), MT full (845 / 441 / 227), WY 2024 (32 / 24 / 11), CA 2020 (28 / 11 / 4) and RI 2015 (zero matching records). Two known county values were checked: Oglala Lakota 53 and Lyman 39 recent-period July-week records.

The real Chromium integration run passed **17 check groups**, logged in `artifacts/browser-validation.json`. It starts its own HTTP server and exercises the `/demo-repo/` deployment prefix. It checks source-to-screen totals, count/acre conservation for all 49 states/DC, hover and keyboard navigation, county agency/history, placement and size sensitivity, CSV/PNG downloads, clipboard/permalink/reload, rate tooltips, leap dates, uncovered and absent-group states, Reset and invalid-URL recovery. A separate page intentionally returns HTTP 503 for metadata to check the visible error state. The successful ordinary run has no page/console errors, failed resources or external runtime requests. Twelve additional alternate-view combinations at 390/320 pixels also passed overflow checks (`artifacts/extended-layout-validation.json`).

The descriptive drought suite passed **12 check groups** (`artifacts/drought-validation.json`). Its expected values are computed independently from the original cleaned fire CSV and raw USDM county CSVs, not from the browser aggregate. It verifies every annual row and both means for representative CA/SD selections, all size thresholds, full/recent periods, independent county choices, share/reload, real PNG captions, single-year and zero cases, unsupported states, and 1280/768/390/320 layouts. Missing assessment, invalid assessment date and missing fire coverage are explicitly labelled intercepted test fixtures; the supplied actual panel has no missing July assessment. These fixtures never modify published data.

A repeated build produced byte-identical output for all 54 JSON files, and all 53 non-drought JSON files are unchanged from the previous site (`artifacts/rebuild-validation.json`). Static checks validate local paths, imports, anchor targets, unique IDs and the 343-file original archive comparison (`artifacts/static-validation.json`). The demo route and actual captioned recording were updated to show the new bars and annual table.

The public repository and GitHub Pages publication were authorized by the user. Pages uses `main` and `/docs`, with HTTPS enforced. `artifacts/live-deployment-validation.json` records the original deployment and predates this replacement; it is historical evidence, not a check of the new drought UI. The new suite also ran against the live URL and passed all 12 check groups with no console errors or failed ordinary resources (`artifacts/drought-live-validation.json`). Seven deployed files matched local SHA-256 values (`artifacts/drought-deployment-assets.json`); the final implementation deployment succeeded in GitHub Actions run 46088949042. The updated actual backup video is 181.2 seconds at 1280×800; Chromium decoded the drought segment and completed playback.

### Independently checked county examples

Imperial County, California (FIPS **06025**), all sizes, July 1–7:

| Year | Assessment | D1+ (%) | Group | Reported fires |
|---|---|---:|---|---:|
| 2021 | June 29, 2021 | 100 | Dry | 0 |
| 2022 | June 28, 2022 | 100 | Dry | 1 |
| 2023 | July 4, 2023 | 0 | Other | 0 |
| 2024 | July 2, 2024 | 0 | Other | 1 |

Dry: 1 record / 2 years = **0.5**. Other: 1 / 2 = **0.5**. These are descriptive averages, even though the former adjusted model could not produce a recent-period California result.

Buffalo County, South Dakota (FIPS **46017**): recent Dry years 2021/2023 have 3 records / 2 = **1.5**; Other years 2022/2024 have 1 / 2 = **0.5**. Full-period Dry years 2017/2021/2023 have 20 / 3 = **6.67**; seven Other years have 12 / 7 = **1.71**. Oglala Lakota’s recent years are all Other (53 / 4 = **13.25**), so no Dry mean is plotted. Alameda has both groups with zero matching records, so both means are correctly zero.

Desktop/mobile screenshots and the exported PNG were actually opened for visual inspection. The initial mobile review found overly dense date labels and a unit-label problem; these were corrected and the browser suite rerun. These checks are automated interaction and visual inspection by the implementing agent, not a user study.

## Problems encountered and fixed during this implementation

1. **Archive-only workspace.** The expected project directory was not initially present. The ZIP was inspected, paths were checked before extraction, and the original was retained. No source data download was repeated.
2. **Historical Connecticut codes.** The 2024 Gazetteer lacked eight historical FIPS codes used by source records. Treating that as a failed join or giving modern regions zeros would have misrepresented coverage. Historical labels are retained and the non-comparable county median is explicitly unavailable.
3. **Historical model replication.** During the original implementation, preserving notebook county order resolved a seeded-resampling mismatch. That estimator and its associated website assertions have now been removed as requested; the original notebook remains unchanged. This is a past implementation issue, not part of the current descriptive calculation.
4. **Narrow-screen chart labels.** A real 390-pixel browser test detected a timing-axis title extending beyond the viewport. Units were shortened only in the narrow chart, with the full definition retained in scope/notes. Manual screenshot review also found cramped date ticks and the hero bar label near its unit title; tick density and spacing were corrected.
5. **Browser test assertion semantics.** Playwright’s generic disabled assertion treated a disabled fieldset itself as enabled even while its native child controls were disabled. The test was changed to inspect the actual state/year controls. No application defect was claimed for that failed test.
6. **A preview process expired between tools.** A later browser launch received connection refused after the earlier standalone server ended. The reproducible integration and recording scripts now own their own temporary server for their entire run and shut it down afterward.

7. **Coverage assumption during this revision.** An initial check expected an observed all-cause row for every national state-year. The source actually has 485 of 490 such rows. The drought coverage file therefore uses the observed rows for the nine covered states only (all 90 are present), and unknown fire coverage remains unavailable instead of being inferred as zero.
8. **Zero-marker and fixture checks.** A new browser assertion caught a missing CSS class on the chart’s zero baseline markers; the class was added and the suite passed. A separate test fixture callback incorrectly received Playwright’s Request argument as its JSON body; the callback was corrected. This was test code, not a failure of the deployed source data.

9. **Zeros after exclusions.** An additional missing-assessment fixture keeps fire records in excluded years while both valid groups average zero. The takeaway now says “county-years used for these averages” in that case, so it cannot imply that every selected year had no records. The ordinary complete-coverage zero case retains its original wording.

## Known limits and next improvements

- No causal identification, current danger forecast, ban-effect estimate, staffing recommendation, or adjustment for fireworks consumption is supported. The two means do not control other differences between years, and no significance test or uncertainty interval is claimed.
- Agency practices, cause assignment, rounded acreage and the 2020–2021 reporting-system transition remain major limitations. Recorded zeros do not establish true absence.
- The source’s Sawmill record remains in acre totals and is identified as an exploding-target event. There is no separate Sawmill-exclusion toggle or acreage-share claim.
- Counties use the project’s reported-preferred placement and 2024 boundaries; the approximately 98% validation agreement does not guarantee every spatial placement. No new point-in-polygon audit was claimed here.
- No drought acreage outcome, policy layer, live incident feed or data after 2024 is invented. The drought view supports the full decade, recent four years and individual years; a cross-year comparison requires at least one valid year in each group. Small groups should not be treated as stable estimates of future conditions.
- The shortest-80%-window analysis and its year-block bootstrap are not added as another dashboard view. The site shows the observed daily profile and yearly counts without implying a tested staffing threshold.
- County-normalized rates are intentionally omitted, consistent with the personas’ small-sample concerns. State rate comparisons remain descriptive; a future study could use annual denominators and a documented reporting-coverage model.
- Browser checks cover Chromium and keyboard controls, including live GitHub Pages delivery. Firefox/Safari, screen-reader behavior, physical mobile touch and classroom projection remain unverified. The mobile layout is long because methods and caveats remain accessible rather than being removed.
- The actual backup WebM has captions and no microphone audio. It is outside `docs/` so it does not increase website payload. A presenter should rehearse the narration and test playback on the classroom machine.
- The initial implementation was local only. The later user-authorized public repository and GitHub Pages publication are now complete; README includes the live links and update instructions. No slides were produced.
