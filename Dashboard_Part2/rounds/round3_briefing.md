# Round 3 briefing: our strongest findings, for expert challenge

**Group:** Xiangxin Tang, Meizi Song, Ziliang Chen

*Shared with Persona 3 (Dr. Helen Okafor). Also shared: the full cleaning log (`round3_cleaning_log_shared.csv`) and the datasheet summary below.*

## Datasheet summary

- **Fires:** FPA-FOD 7th edition (U.S. Forest Service; compiled from federal, state and local reporting systems; released June 2026; covers 1992–2024). We downloaded all 7,467 records with NWCG general cause = "Fireworks" for the 48 states + DC, 2015–2024, using these fields: IDs, discovery date, cause classification and general cause, final fire size (acres), state, county and FIPS. Not downloaded: coordinates, reporting agency/unit, fire name, other causes (the server-side all-cause count is 803,537).
- **Drought:** U.S. Drought Monitor county statistics (cumulative D0–D4 % of area, weekly Tuesday assessments). Downloaded for CA, TX, FL and WA in 2015, 2020 and 2024 only (66,880 county-weeks).
- **Join:** a fire is matched to the latest assessment for its county dated on or before its discovery date, at most 6 days old. 214 of 280 panel fires matched; all 66 unmatched lack FIPS. Every unmatched fire is kept with an exclusion status.
- **Known limitations:** reported fires only; 1,490 fires (20%) lack a county code; cause is reported, not verified; drought is weekly and county-wide; no exposure measure (fireworks use, population); the reporting systems change in 2020–2021.

## Findings, as currently worded for the dashboard

**Finding 1: Holiday concentration.** "About half of reported fireworks-caused wildfires (49.7%; 3,710 of 7,467) were discovered between July 1 and July 7. July 4 was the single busiest day in every year from 2015 to 2024, and the July 1–7 count was 5.9× to 12.5× the average of the week before and the week after in every year."
- Evidence: Charts 2 and 3; small multiples by state (R3). The spike appears in every state with many records except WV.

**Finding 2: Holiday fires are many but small.** "The July 4 week produces half the fires but only 7% of the acres burned (12,768 of 176,447 acres). The median holiday-week fire is 0.1 acre, compared with 0.2 acres for the rest of the year."
- Evidence: table R5. The two largest records, 48,488 acres (OR, 2017-09-02) and 46,991 acres (AZ, 2017-04-23), fall outside the window.

**Finding 3: Where.** "Four states, SD, MT, CO and WY, account for 41% of reported fireworks fires (3,029 of 7,467). Within South Dakota, Oglala Lakota, Todd and Lyman counties had the most July 1–7 fires in 2021–2024 (53, 45 and 39). In Montana it was Flathead (47)."
- Evidence: Chart 4; R2 rankings, which use 2021–2024 only because county codes are complete in those years.

**Finding 4: Timing differs by state.** "In SD, MT and ND, 80% of late-June to mid-July fireworks fires fall between June 28–29 and July 5. In CO and WY they are compressed into July 3–5/6. Prevention staffing windows should differ accordingly."
- Evidence: R1 profiles (averaged over 2015–2024).

**Finding 5: Drought.** "In a four-state test panel (CA, TX, FL, WA; 2015, 2020, 2024), there was no consistent association between county drought and June–July fireworks fire rates within a state. The pooled gap (32.2 vs 9.8 fires per 1,000 county-weeks) is mostly a mix effect between states."
- Evidence: Chart 6 (withdrawn) and R7 (within-state rates, 0–47 fires per cell).

## Notes the analysts have on file
- Cleaning log entries F1–F10, D1–D6, J1–J2 and F4b (see the CSV).
- Reporting systems by year: legacy SFO (state) and W (WFMI, Interior Department agencies) in 2015–2019, IRWIN in 2020, InFORM from 2021 onward. 97% of missing-FIPS records come from WFMI.
- WV and NY records are flagged as a cause-timing anomaly (F10).
