# Round 3, Part 2: analysts' answers to Dr. Okafor's challenges

**Group:** Xiangxin Tang, Meizi Song, Ziliang Chen
All numbers below come from the notebook (Part D). The figure referred to is `figures/D2_size_classes.png`.

## F1: Holiday concentration
1. **Labelling circularity.** Agreed; we cannot test this with what we downloaded. The all-cause July 1–7 count would need a server-side count query, which we were not able to run in this round. We have reworded the finding to "reported as fireworks-caused" and listed the all-cause July share as the first Phase 3 download. *This is unresolved.*
2. **Denominator.** Share of fires discovered July 1–7:

   | Records included | Share |
   |---|---|
   | All 7,467 | 49.7% |
   | Excluding WV/NY | 52.0% |
   | Excluding cross-system duplicate groups | 49.5% |
   | Excluding both | 51.8% |
   | Fires of 0.25 ac or more only | 42.0% |
   | Fires of 1 ac or more only | 40.4% |
   | 2015–2020 only | 48.5% |
   | 2021–2024 only | 51.7% |

3. **Yearly counts behind the ratio** (Jun 24–30 / Jul 1–7 / Jul 8–14):

   | Year | Jun 24–30 | Jul 1–7 | Jul 8–14 | Ratio |
   |---|---|---|---|---|
   | 2015 | 52 | 279 | 42 | 5.9 |
   | 2016 | 70 | 425 | 35 | 8.1 |
   | 2017 | 98 | 605 | 53 | 8.0 |
   | 2018 | 42 | 344 | 70 | 6.1 |
   | 2019 | 26 | 180 | 26 | 6.9 |
   | 2020 | 62 | 453 | 47 | 8.3 |
   | 2021 | 34 | 291 | 30 | 9.1 |
   | 2022 | 44 | 275 | 33 | 7.1 |
   | 2023 | 29 | 343 | 26 | 12.5 |
   | 2024 | 61 | 515 | 65 | 8.2 |

   We will write "roughly 6 to 12 times".
4. **Busiest day.** July 4 is the busiest day in all 10 years, with 82 to 255 fires a year. The runner-up is July 5 in 7 years (40–153 fires) and July 2 or 3 in 2021–2023 (38–60). Because discovery lags ignition, the dashboard will name "July 4" as the peak day and use July 1–7 as the window.
5. **IRWIN → InFORM.** The July share barely moves between eras (48.5% vs 51.7%), and the share of fires under 0.25 ac is 57.9% vs 59.2%. We cannot rule out other capture changes, so the yearly bars will carry a marked 2020/2021 system-change line and no trend claim.

**Revised F1:** "About half (50–52%) of fires *reported as fireworks-caused* were discovered July 1–7. July 4 was the busiest discovery day in every year from 2015 to 2024, and the July 1–7 week held roughly 6 to 12 times as many fires as the weeks on either side."

## F2: Many but small
1. **Your arithmetic is confirmed.** Excluding the two largest records, the July 1–7 share of acres is **15.8%**. By year it ranges from **0.9% (2020) to 67.5% (2024)**. It is 3.3% for 2015–2020 and 45.1% for 2021–2024. The "7% of acres" line does not hold up, so **we are dropping it.** The Sawmill record is now labelled as an exploding target on every acres view and excluded from acre-share statistics by default (cleaning log F7b).
2. **Size classes** (Fig D2), Jul 1–7 vs rest of year: <0.25 ac 64.9% vs 52.0%; 0.25–9.9 ac 32.9% vs 40.8%; 10–99 ac 1.8% vs 5.3%; 100–999 ac 0.4% vs 1.7%; ≥1,000 ac 0.1% vs 0.2%. The medians are removed from the headline.
3. **Without WV/NY:** 8.0% of acres (19.9% if the two largest are also excluded). WV/NY are now excluded by default, with a visible toggle.

**Revised F2:** "Holiday-week fires are more often tiny: 65% are under a quarter acre, against 52% the rest of the year. Their share of acres burned swings widely from year to year (from under 1% to about two-thirds) depending on a few large fires, so we show counts and acres separately, by year, with large fires named."

## F3: Where
1. **Ranking by minimum size** (WV/NY excluded):

   | Minimum size | Top five states | SD's rank |
   |---|---|---|
   | All fires | SD 997, MT 845, CO 621, WY 566, WA 441 | 1 |
   | 0.25 ac or more | WY 345, MT 228, SD 208, WA 198, ND 190 | 3 |
   | 1 ac or more | WY 257, ND 137, WA 117, MT 113, CO 107 | 6 |
   | 10 ac or more | WA 28, ID 26, WY 20, MT 16, NC 16 | 6 |

   79% of SD records are under 0.25 ac, against 51% outside the six focus states. Your concern holds: the ranking is largely about the recording of tiny fires. **Revised wording:** "most *reported* fireworks fires". The state view gets a minimum-size filter, and there is no risk ranking.
2. **Reporting agency.** You are right that we don't know it. What we can show: 97% of the 1,490 missing-FIPS records come from WFMI, the Interior Department system covering BIA, BLM, BOR and NPS, retired in 2020. In 2015–2020, all 493 missing-FIPS SD records and 370 of 384 MT records are WFMI. For 2021–2024 every record is InFORM, which carries NWCG_REPORTING_AGENCY, but we did not download that field. **County rankings are removed from the default view** until that field is shown beside each county.
3. **Per-year stability** (July 1–7 fires in 2021 / 2022 / 2023 / 2024):

   | County | 2021 | 2022 | 2023 | 2024 |
   |---|---|---|---|---|
   | Oglala Lakota | 30 | 12 | 0 | 11 |
   | Todd | 27 | 15 | 1 | 2 |
   | Lyman | 32 | 2 | 3 | 2 |
   | Flathead | 16 | 5 | 24 | 2 |

   The counts are concentrated in a single year (2021 for the SD counties). The dashboard will show county counts per year, not four-year totals alone.
4. **FIPS meaning.** Per the FPA-FOD metadata, FIPS is the county "in which the fire burned (or originated), based on the nominal designation in the fire report (not from a spatial overlay)". This is now in the datasheet.

## F4: Timing by state
1. **Window:** June 25 – July 10 (16 days). n = SD 809, MT 561, ND 277, CO 397, WY 418.
2. **Bootstrap 95% intervals** (500 resamples), start → end of the shortest window holding 80%:

   | State | 2015–2024 | 2021–2024 only |
   |---|---|---|
   | SD | Jun 29 [Jun 28–30] → Jul 5 [Jul 5–6] | Jun 29 [Jun 28–30] → Jul 5 [Jul 4–5] (n=239) |
   | MT | Jun 28 [Jun 27–Jul 1] → Jul 5 [Jul 5–8] | Jun 29 [Jun 27–Jul 1] → Jul 6 [Jul 5–8] (n=209) |
   | ND | Jun 29 [Jun 28–Jul 1] → Jul 5 [Jul 5–6] | Jun 29 [Jun 28–Jul 1] → Jul 5 [Jul 4–6] (n=84) |
   | CO | Jul 3 [Jul 1–3] → Jul 6 [Jul 5–6] | Jul 3 [Jul 2–3] → Jul 5 [Jul 5–6] (n=250) |
   | WY | Jul 3 [Jul 2–3] → Jul 5 [Jul 5–5] | Jul 3 [Jul 2–4] → Jul 5 [Jul 5–6] (n=46) |

   In 2021–2024 the SD/MT/ND start intervals end before the CO/WY ones begin. Over 2015–2024, MT and CO touch at July 1. Single-year windows vary widely.
3. **Weekday and discovery delay.** Agreed; we have not modelled them.
4. **Recommendation removed.** **Revised F4:** "Reported fireworks fires begin rising earlier in SD, MT and ND (around June 28–29) than in CO and WY (around July 3). Why is not tested here; state sale periods are one possible explanation."

## F5: Drought
1. **174 vs 214.** The June–July filter applies to the assessment week (MapDate in June or July): 174 of the 214 matched fires are in scope and 40 fall in other weeks. Filtering on discovery date gives 172; three early-August fires join to late-July weeks, and one June 1 fire joins to a May 28 week.
2. **Unmatched 66:** all are 2015 records (WA 49, CA 15, TX 1, FL 1). The 2015 cells omit 61% of WA's and 38% of CA's fires. This is now noted on the panel.
3. **State × year:** done. Most cells hold 0–10 fires. CA 2015 is entirely majority-drought and CA 2024 almost entirely drought-free, so CA's "reversal" is largely a year contrast. Within 2020 it appears again, but on 18 vs 4 fires. The CA-reversal statement is dropped.
4. **and 5. Bans and fire weather:** accepted as limitations; both are in the datasheet and the drought view's note.
6. **Accepted.** **Revised F5:** "This four-state, three-year panel is too small to detect a within-state drought effect." The pooled 32.2 vs 9.8 figure now appears only in the methods note.
