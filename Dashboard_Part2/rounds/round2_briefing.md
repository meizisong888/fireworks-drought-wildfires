# Round 2 briefing: answers to your Round 1 requests

**Group:** Xiangxin Tang, Meizi Song, Ziliang Chen

Each request is marked **Answered**, **Partially answered**, **Not answerable with this data** or **Out of scope**, with the reason. New charts are in `figures/`.

## Answered

**R1. Day-by-day profile for a state (Dana).** See `R1_state_daily_profiles.png`, which shows average fires per day from June 25 to July 10 for SD, MT, CO, WY, WA and ND, 2015–2024. The dashboard will let you pick any state.

| State | Avg fires/yr, Jun 25–Jul 10 | Avg on July 4 | Window holding 80% of those fires | New Year (Dec 28–Jan 3), fires in 10 yrs |
|---|---|---|---|---|
| SD | 80.9 | 19.4 | Jun 29 – Jul 5 | 1 |
| MT | 56.1 | 22.7 | Jun 28 – Jul 5 | 2 |
| CO | 39.7 | 20.4 | Jul 3 – Jul 6 | 8 |
| WY | 41.8 | 23.7 | Jul 3 – Jul 5 | 1 |
| WA | 31.9 | 14.0 | Jul 1 – Jul 5 | 0 |
| ND | 27.7 | 7.7 | Jun 29 – Jul 5 | 1 |

New Year: 103 fires nationally in 10 years, concentrated in NC (32), FL (21) and SC (11). The northern Plains and Rockies states each have fewer than one per year.

**R3. The July 4 spike by state (Marcus).** See `R3_july4_small_multiples.png` (12 states, July 1–7 against the neighbouring weeks, per year). The spike repeats in every high-count state except WV. Among states with stable denominators, it is smallest in WI (3.9×) and ID (4.9×) and largest in KS (17.2×) and WY (13.6×). Ratios for NC, NV, MN and OR rest on fewer than 10 neighbour-week fires, so they are flagged as unstable.

**R4. West Virginia (both).** WV's 232 "fireworks" fires peak in March–April and October–November, with only 6 in July. Their median size is 4 acres, against 0.1 nationally. This pattern matches WV's debris-burning seasons, not fireworks. NY shows a similar problem: 66 of its 103 records come from 2016 alone, spread across all months. We believe both are cause-coding problems in state reporting feeds, but we cannot confirm that. Both states are flagged and shown with a warning. The share of fires falling in July 1–7 is 49.7% with them and 52.0% without them.

**R5. Where the acres come from (both).**

| | Fires | Acres burned | Share of acres | Median size | Fires ≥100 ac |
|---|---|---|---|---|---|
| July 1–7 | 3,710 | 12,768 | **7%** | 0.1 ac | 17 |
| Rest of year | 3,757 | 163,679 | **93%** | 0.2 ac | 71 |

Excluding the 10 fires of 1,000 acres or more, July 1–7 still holds only 21% of acres. The holiday week produces *many small fires*, while most of the acreage comes from a few large fires at other times. The largest July-window fires were in WA (Yakima County: 2,112 ac in 2024 and 1,800 ac in 2022) and ID (Ada County: 1,153 ac in 2024).

**R8i. Time zone (Marcus).** The discovery date is stored as a calendar date. We decode it so that July 4 stays July 4: a naive local-time conversion would move all 7,467 fires back one day. It is the date the fire was *discovered*, not the ignition time.

**R8j. Rounded sizes (Marcus).** Yes: 44% of fires are recorded as exactly 0.1 acre. These are estimates, and the chart now says so.

## Partially answered

**R2. County rankings (both).** See `R2_county_rankings_SD_MT.png`. Rankings use **2021–2024 only**, because that is the period in which every fire has a county code. Across 2015–2024, 51% of South Dakota's and 39% of Montana's July 1–7 records lack a reported county code. For 2015–2020 alone, the shares are 72% and 61%. This describes the original FIPS field before the post–Round 3 coordinate-based assignments.

- SD, 2021–2024, July 1–7 (avg per year): Oglala Lakota 13.3 (n=53), Todd 11.3 (n=45), Lyman 9.8 (n=39), Dewey 4.5 (n=18). Every other county has fewer than 10 fires in four years, so it is shown but not ranked.
- MT: Flathead 11.8 (n=47), Missoula 5.5 (n=22), Big Horn 4.3 (n=17), Yellowstone 3.8 (n=15), Glacier 3.3 (n=13).

A county's 10-year average is biased low before 2021. A fair state-median comparison needs the full county list, including counties with zero fires; we will add it from the Census county list.

**R6. 2017 high, 2019 low (Marcus).** Of the 585-fire drop, 458 come from SD, MT and WY, and 425 fall in the July 1–7 week. That is consistent with a real holiday-week difference, but it is not proof of one. However, the reporting systems behind the records switch abruptly: state/federal legacy systems (SFO/W) in 2015–2019, a mix in 2020, and a single new system (INF) from 2021 onward. 2021 is also the year county codes become complete. We will therefore show year-to-year changes as "reported fires", mark the 2020/2021 system change on the timeline, and not claim a trend.

**R7. Dry vs. not dry within the same state and weeks (both).** See `R7_drought_within_state.png`. Within each state, Chart 6's pooled gap does not hold up:

| June–July, fires per 1,000 county-weeks (n fires) | No D1 | Partial D1 | Majority D1 |
|---|---|---|---|
| CA | 70.0 (44) | 0.0 (0) | 24.6 (22) |
| FL | 7.4 (11) | 13.3 (2) | 5.5 (1) |
| TX | 0.7 (4) | 1.7 (1) | 7.9 (7) |
| WA | 45.2 (18) | 75.9 (17) | 109.0 (47) |

The pooled 9.8 vs 32.2 was mostly a mix effect between states: TX contributes most of the no-drought county-weeks and has very few fires. In CA the direction reverses. **We are withdrawing Chart 6 as a finding.** Fire size barely differs by drought band (median 0.30 / 0.25 / 0.23 acres). We have no drought extract yet for SD, MT, CO, WY or ND, so we cannot answer "in my state" today. That needs the Drought Monitor data for all states and years, which is the same API at a much larger download.

**R8a. Share of all fires that are fireworks (Marcus).** Nationally, fireworks account for 7,467 of 803,537 reported fires (0.93%), 2015–2024. State-level shares need per-state all-cause counts, which we have not downloaded yet.

**R8e. Record table (Marcus).** We can provide record ID, date, acres, state, county and reporting system now. Fire name and the specific agency were left out of our download; both are public fields that we can request.

**R8g. Definition changes (Marcus).** We can show that the reporting-system mix and the size rounding change over time. A formal change in the definition has to be confirmed with the dataset's author at the U.S. Forest Service Rocky Mountain Research Station.

## Not answerable with this data

- **R8b. Per-capita / per-area rates (both).** Our data has no population or land area. We plan to add Census population estimates and land area by FIPS and name the source year on the chart. *Question for you: which yardstick should be the default?*
- **R8c. Placing the missing-county fires (Dana).** Our download did not include coordinates. The source does have them, so a re-download plus county boundaries could place most of these fires. It is not done yet.
- **R8d. Data after 2024 (both).** The current edition (released June 2026) ends at 2024. We do not know when 2025 will be added. Live incident feeds exist but use different definitions.

## Out of scope

- **R8f. "Did the ban work?" (Marcus).** Neither source records bans, restrictions or sales, and a before/after comparison would be confounded by drought and reporting changes. The dashboard will say explicitly that it cannot answer this.
- **R8h. Permalinks / export (Marcus).** This is not an analysis question. It is recorded as a dashboard requirement.
