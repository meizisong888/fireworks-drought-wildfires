# Round 3, Part 1: Persona 3, Dr. Helen Okafor (skeptical domain expert)

**Group:** Xiangxin Tang, Meizi Song, Ziliang Chen

**Shared:** `round3_briefing.md` (the five findings as worded for the dashboard, plus the datasheet summary), the full cleaning log (`round3_cleaning_log_shared.csv`), and Charts 03, 04, R2 and R7.

**Interviewer:**
> Dr. Okafor, thank you for reviewing this. The briefing lists our five strongest findings, worded as we intend to put them on the dashboard, with the evidence and our full cleaning log. Please challenge each finding. For each one, tell us the specific ways it could be wrong given how FPA-FOD and USDM data are produced, and what exact number, check or rewording you would need to see before you'd accept it. We'll answer with our data in the next message.

**Dr. Okafor (LLM persona):**

Thank you. I have read the briefing, the cleaning log and the four figures. Your log is more candid than most I review, and that helps. But some of these sentences still claim more than the data can support. My challenges follow.

**F1: Holiday concentration**

1. Labelling circularity. Cause is reported, not verified. In general, an investigator who finds a fire on July 4 is more likely to write "Fireworks" than one who finds the same fire in October. Part of your spike could come from how fires get labelled, not from how they start. Please reword to "reported as fireworks-caused." For a check, show me the share of *all-cause* fires discovered July 1–7. You said the all-cause count is available server-side.
2. Denominator. The 7,467 includes the 335 WV/NY records you have flagged. Give me the 49.7% with and without them, and with and without the 25 cross-system duplicate groups.
3. Small baselines. In several years the neighbouring weeks hold only about 25–35 fires, so 5.9× to 12.5× is a ratio of a large number to a small one, and the small one is unstable. Show the yearly counts behind each ratio. I'd prefer "roughly 6 to 12 times" to the decimals.
4. "July 4 was the single busiest day in every year." Show the per-year table, with the runner-up day and its count. Discovery is not ignition, so fires found on the morning of July 5 belong to the same event.
5. Did the 2020–2021 change from IRWIN to InFORM alter how small holiday fires were captured? The 2020 and 2024 peaks need that disclosed before anyone reads the bars as a trend.

**F2: Many but small**

1. On your own numbers, the two largest records come to 95,479 acres, about 54% of the 176,447 total. Your log also says one of them, the Sawmill Fire, was an exploding target, not fireworks. So "7% of acres" mostly reflects two events, and one is mis-categorised. Report the share without those two records. My arithmetic gives about 16%. Please confirm it.
2. Heaping. 3,289 records are exactly 0.1 acre, so "0.1 vs 0.2" may be a rounding convention. It may also reflect which agencies report tiny fires, and those differ between the holiday week and the rest of the year. Show the NWCG size-class distributions side by side, not two medians.
3. The WV records (median 4 acres) sit almost entirely in the "rest of year" group. Recompute without WV and NY.

**F3: Where**

1. These are raw counts with no exposure measure, and state reporting practices differ. That does not resolve itself. A state that records every 0.01-acre fire will "lead" the ranking. Reword to "the most *reported*." Without population, area or fireworks-sales data, drop any implied ranking of risk.
2. Oglala Lakota and Todd counties are largely tribal land. As general knowledge, BIA units report fires through Interior systems, and your log ties the missing FIPS to WFMI. Before 2021 those fires could not be placed in counties. After the change to InFORM they can. Those county rankings may therefore reflect where BIA reports thoroughly. You did not download the reporting-agency field, so I don't know which agencies these are, and neither do you. Download it and break out each top county by reporting agency.
3. Per-year stability. Is Oglala Lakota's n=53 spread across all four years, or concentrated in one? Show the county-by-year counts.
4. Is FIPS the county of origin or the reporting unit's home county? I can't tell from your materials.

**F4: Timing by state**

1. Define "late-June to mid-July" exactly, and give the number of fires per state inside that window.
2. "June 28–29" is an interval endpoint estimated from a pooled distribution. Give bootstrap confidence intervals for each endpoint. Show whether the SD/MT/ND vs CO/WY difference holds up across years and within 2021–2024 alone.
3. July 4 falls on a different weekday each year, and discovery lags ignition. Patrol and detection practices differ by agency, so discovery delay alone could stretch the tail.
4. The staffing recommendation is outside what discovery-date counts can support. As general knowledge, legal sale periods differ by state, which is a plausible mechanism, but you haven't tested it. Remove the recommendation, or put it forward as a hypothesis.

**F5: Drought**

1. Reconcile the counts. The n labels in R7 sum to 174, but 214 fires matched. Where are the other 40? Is it the June–July filter?
2. Which states and years do the 66 unmatched fires (24%) come from? If they cluster in WA or CA in 2015 or 2020, the within-state rates are biased.
3. Within a state, the drought band is largely a proxy for year. CA was in severe drought in 2015 and largely out of it by 2024, for example. So CA's apparent "reversal" may be another mix effect. Stratify by state and year.
4. Policy confounding. As general knowledge, burn bans and fireworks restrictions tend to be imposed during drought, which could suppress reported fires exactly where drought is worst.
5. The USDM describes long-term moisture deficit, not July 4 fire weather, and county-wide percentages hide large variation inside western counties.
6. With 0–47 fires per cell, "no consistent association" is absence of evidence, not evidence of absence. Reword to: "This four-state, three-year panel is too small to detect a within-state drought effect." Drop the pooled 32.2 vs 9.8 figure from the headline, since its chart has been withdrawn.

I'll judge each finding on your answers.
