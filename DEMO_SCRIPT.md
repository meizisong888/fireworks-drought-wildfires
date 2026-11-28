# Three-minute live demo — Fireworks, Drought, and Wildfires

**Team:** Xiangxin Tang, Meizi Song, Ziliang Chen  
**Format:** approximately 180 seconds within the eight-minute presentation. No slides are included in this deliverable.

**Persona:** Dana Whitcomb, the existing simulated Fire Prevention and Education Program Manager in `Dashboard_Part2/personas/personas.md`. Her task is to inspect her state’s holiday timing and county reporting context before considering prevention-resource decisions. South Dakota is a documented focus state, not an invented assignment of Dana to a particular agency.

**Before starting:** run the local server from README, open the site at 1280×800 or wider, click Reset, close any open details panels, and return to the top. Defaults: SD; 2021–2024; all fire sizes; WV/NY excluded; county window July 1–7; coordinate placements included. The first-screen finding always describes the full study, separately from these controls.

| Time | Action | Suggested English narration |
|---|---|---|
| **0:00–0:25** · 25 s | Begin at the first screen. Point to 52% and the three equal-window bars. | “Our strongest finding is about timing: 3,707 of 7,132 fires reported as fireworks-caused were discovered July 1–7. That is 52%, across 2015–2024, excluding the flagged West Virginia and New York records. These are reported fires, not a measure of risk, and discovery is not ignition.” |
| **0:25–0:55** · 30 s | Scroll to **Find the timing**. Keep the SD recent-period default. Hover July 4. Briefly open the yearly comparison table. | “Dana asked for her state’s daily profile, not just a national map. South Dakota has 310 records in 2021–2024. Of those, 178 fall in July 1–7, while July 4 alone has 48. The bars average each calendar date over four years. The table compares equal seven-day windows and shows the counts behind the ratio.” |
| **0:55–1:30** · 35 s | Close the timing details. Scroll to **Where were fires reported?** Click **Oglala Lakota**. Scroll to its annual history, then open **Inspect and download matching fire records**. Click CSV download if time permits. | “The county view adds the reporting agency Dana and Marcus requested. Oglala Lakota has 53 July-week records, all BIA-reported in this period. But its annual counts are 30, 12, zero and 11, so the total hides a strong concentration in 2021. A recorded zero is not proof of no fires. We can inspect the actual IDs and agencies and download the matching records.” |
| **1:30–1:55** · 25 s | Return to shared filters; select **2015–2024**. Return to the county chart with Oglala Lakota still selected. Uncheck, then recheck **Include coordinate-placed counties**. | “The full decade adds older records with missing county codes. Oglala Lakota now has 208 July-week records, including 98 placed from coordinates. Turning those off leaves 110. State totals keep records without a usable county. The placement rule and exclusions stay visible.” |
| **1:55–2:20** · 25 s | Scroll to **More reported fires in dry years?** Choose **Buffalo County** in this section’s independent County menu. Keep 2015–2024; hover the two bars, then point to the annual table. | “Compare the same county: Buffalo has 20 records across three dry years, averaging 6.67 per July week, versus 12 across seven other years, averaging 1.71. The table shows every classification and zero count. Dry means conditions around July 4, not the entire year. This is descriptive; weather, restrictions, fireworks use and reporting may also differ.” |
| **2:20–2:45** · 25 s | Return to geography; choose **Compare states**, **Full calendar year**, and population rate. Hover SD, then switch to area rate. | “Raw counts alone were not a fair comparison. With the stated Census denominator, South Dakota averages 10.99 reported fires per 100,000 residents per year over the full decade. With land area, it is 1.32 per 1,000 square miles per year. Neither is risk per firework, and reporting practices still differ.” |
| **2:45–3:00** · 15 s | Scroll to methods and source links. Finish with Reset. Mention the share link and chart export without waiting for downloads. | “Definitions, sources and missingness are visible here. Filtered URLs can be shared; PNG exports carry the scope and caveats. Reset returns us to Dana’s recent South Dakota view. The dashboard helps ask defensible questions without claiming policy effects.” |

Total: **180 seconds**. If a download dialog interrupts the route, skip the optional download and continue; it has already been tested. Do not add a tour of every state or every control to the live demo.

## Verified facts behind the route

| Claim | Evidence |
|---|---|
| 3,707 / 7,132 = 52.0% | Cleaned records, WV/NY excluded; final F1 in `clean/revisions_round3.csv`; build assertion |
| SD recent: 310 all-year; 178 July-week; 48 July 4 | Independent source aggregation in `artifacts/data-validation.json`; actual rendered values in browser test |
| Oglala Lakota: 53; years 30/12/0/11; all 53 BIA | Notebook E1 and Round 3 response; source records; county/CSV browser checks |
| Oglala Lakota full period: 208, including 98 placed | Notebook E2; checked against persisted `fips_best`/`fips_source`; actual placement-toggle test |
| Buffalo County, SD, full decade: Dry 20/3 = 6.67; Other 12/7 = 1.71 | Direct county-year counts from the cleaned source and July 4 USDM assessment rows; `artifacts/data-validation.json` and the new drought browser tests |
| SD full-calendar rates 10.99 and 1.32 | Notebook E5; denominator reconstruction; actual chart-tooltip checks |

The optional `scripts/record_demo.py` follows this route in an actual browser and produces `artifacts/demo-backup.webm`. It includes captions and no voice recording. Use the narration above live or record your own audio. No slides, human user test or current risk forecast are implied. The live dashboard link is in README.

## California comparison check (optional, outside the three-minute route)

Choose California, 2021–2024, and Imperial County. The 2021/2022 D1+ percentages are 100/100 with 0/1 records; 2023/2024 are 0/0 with 0/1 records. Both groups contain two years and one record, so both bars are 0.5. The county menu includes Alameda, where both groups have covered years but zero matching records. Oglala Lakota in South Dakota has only Other years in 2021–2024, so the missing Dry group is marked “No comparison years.”
