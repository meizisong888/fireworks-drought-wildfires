# Round 1 briefing pack: Fireworks, drought and wildfires (2015–2024)

**Group:** Xiangxin Tang, Meizi Song, Ziliang Chen

*Shared with Persona 1 (Dana Whitcomb) and Persona 2 (Marcus Reyes).*

## A. Our Phase 1 questions

* **Q1. Holiday timing.** Do fireworks-related wildfires peak around July 4, and is the pattern consistent across years? We compare July 1–7 with June 24–30 and July 8–14.
* **Q2. Drought association.** Within comparable places and seasons, are drier county conditions associated with more fireworks fires, or with larger ones? The unit is the county-week. The drought measures are the percentage of the county in moderate drought or worse (USDM "D1") and the Drought Severity and Coverage Index (DSCI, 0–500).
* **Q3. Cause comparison.** Under similar drought conditions, how does burned area differ between fireworks fires, other human-caused fires and natural-cause fires?
* **Q4. Drill-down.** Do the overall holiday and drought patterns hold when you move from the national view to individual states and counties?

## B. Datasheet summary

| | Wildfire records | Drought conditions |
|---|---|---|
| Source | U.S. Forest Service, Fire Program Analysis Fire-Occurrence Database (FPA-FOD), 7th edition | U.S. Drought Monitor (USDM) county statistics |
| What one row is | One reported wildfire: discovery date, reported cause, final size in acres, state, county code | One county in one weekly assessment: % of county area in each drought level, D0 (abnormally dry) to D4 (exceptional) |
| What we have | All 7,467 fires with cause "Fireworks" in the 48 states + DC, 2015–2024 | Every county in CA, TX, FL and WA for 2015, 2020 and 2024 (66,880 county-weeks), used as a join test |
| How it is collected | Administrative reports from federal, state and local agencies, compiled and de-duplicated by the Forest Service | Weekly expert assessment combining climate, water and impact data |

**Limitations that matter for these charts**

1. **Reported fires only.** A fire that nobody reported is absent, and a zero means "none recorded", not "none happened". Reporting practices differ between states and agencies.
2. **Missing county codes.** 1,490 of the 7,467 fires (20%) have no county code. The gap is 43–47% in 2015–2017, 3% in 2020 and 0% from 2021. These fires still count in national and state views, but they cannot be linked to county drought.
3. **Cause is reported, not verified.** "Fireworks" is the cause the reporting agency recorded.
4. **Drought ≠ fire weather.** USDM measures long-term dryness for a whole county once a week. It does not capture the wind or humidity on the day of a fire.
5. **Drought data so far covers only 4 states × 3 years.** The drought chart (Chart 6) is therefore a feasibility test, not a national result.
6. **No measure of exposure.** We do not know how many fireworks were set off, by whom or where, so we cannot calculate a "risk per firework". Counts are not population- or area-adjusted.
7. **All-cause comparison data are not yet downloaded.** For Q3, so far we have only a 100-record California sample of other causes.

## C. Exploratory charts
Chart images are in `figures/`.

1. `01_overview_by_year.png`. **Reported fireworks-caused wildfires per year, 2015–2024.** *7,467 fires in total. Yearly counts range from 475 to 1,060. 45% of 2015–2017 records lack a county code, against 0% from 2021, so county-level views are incomplete in the early years.*
2. `02_daily_around_july4.png`. **Fireworks fires by calendar day, June 14 – July 24 (10 years combined).** *July 4 (1,776 fires) and July 5 (659) are the two busiest days. The July 1–7 window holds 50% of all fireworks fires but is 2% of the calendar.*
3. `03_july4_week_by_year.png`. **The July 4 week compared with the week before and after, by year.** *The July 1–7 peak appears in every year, at 5.9× to 12.5× the average of the neighbouring weeks.*
4. `04_top_states.png`. **The 15 states with the most reported fireworks fires.** *SD, MT and CO account for 33% of records. SD and MT are also missing county codes for nearly half their fires. These are raw counts, not rates.*
5. `05_size_distribution.png`. **Fire size distribution (log scale).** *The median fire is 0.1 acre and 75% are under 1 acre, yet the two largest fires (Eagle Creek, OR, and Sawmill, AZ, both 2017) account for 54% of the 176,447 acres burned.*
6. `06_drought_rate_panel.png`. **June–July fires per 1,000 county-weeks by county drought (CA, TX, FL, WA; 2015, 2020, 2024 only).** *32.2 in majority-drought county-weeks against 9.8 with no D1 drought. This rests on only 174 fires and is not adjusted for state, so it is a prompt for discussion, not a finding.*
