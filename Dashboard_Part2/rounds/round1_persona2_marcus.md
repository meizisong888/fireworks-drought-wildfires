# Round 1: Persona 2, Marcus Reyes (end user)

**Group:** Xiangxin Tang, Meizi Song, Ziliang Chen

**Shared:** `round1_briefing.md` (the Phase 1 questions, the datasheet summary with its limitations, and Charts 1–6).

**Interviewer:**
> Hi Marcus, thanks for making time. We're a student team building a dashboard on fireworks-caused wildfires and drought. In the briefing pack we shared our four research questions, a short datasheet with its limitations, and six exploratory charts. Three things we'd like to hear from you:
> 1. Which of our four questions (Q1–Q4) actually matter for the stories and reader questions you handle, and which don't? Please be blunt.
> 2. Looking at the six charts, what is useful, what is misleading or useless for you, and why?
> 3. What do you want to know next that we haven't asked? Please be as specific as you can, e.g. the exact comparison, number or feature you'd need before publishing.

**Marcus (LLM persona):**

OK, blunt version.

**1. Your questions**

Q4 matters most. Almost every reader email I get starts with "my county." If I can't get to Gallatin County or Pennington County, the dashboard is a national trivia sheet. Q2 comes second, because "is this dry year riskier?" is the lede of my June package. But right now it doesn't include a single one of my states. Q1 is useful for a sidebar, but nobody is surprised that fireworks fires peak on July 4. Q3 is the least useful to me as you've framed it. What I'd actually use is the plain share: what fraction of all fires in my state are fireworks fires? You can't answer that without the all-cause data, and you only have 100 California records.

What's missing entirely: "Did the ban work?" None of your four questions covers it. Do you have ban or restriction dates by jurisdiction? If you don't, the dashboard has to say it can't answer that question.

**2. Charts**

- **Chart 1:** Good. I like that the missing-county share is shown and not hidden. But why is 2017 at 1,060 and 2019 at 475? Is that real, or did reporting change? I've been burned by exactly that before.
- **Chart 2:** Quotable. "1,776 fires on July 4 across 10 years" and "half of all fireworks fires fall in July 1–7." Is the discovery date in local time?
- **Chart 3:** Fine, but the 5.9×–12.5× ratios sit on denominators of roughly 30–100 fires, so they'll jump around a lot. Show me this as small multiples by state.
- **Chart 4:** This is my chart. Five of the top six are SD, MT, CO, WY and ND, which is my whole coverage area. It's also the most dangerous chart. "Mountain West leads the nation" won't survive my editor on raw counts. I need per-capita and per-land-area rates, plus some sense of whether SD just reports more diligently. And SD and MT are missing county codes for about half their fires, so county drill-down breaks in my two biggest states. Also, WV has 232 fires and 0% in July 1–7? That looks like a coding artifact. Check it before anyone else sees it.
- **Chart 5:** Useful, and the annotation is the most interesting thing in the pack. Your two biggest fires were in September and April, not July 4 week. That's a real angle. The spikes at 0.01, 0.1 and 1 acre look like rounded estimates, though. Say so in the chart.
- **Chart 6:** Can't use it. It covers 4 states I don't cover, 3 years and 174 fires, with no within-state adjustment. Your own caption says it's not a finding, and I agree. A three-step orange ramp makes it look like one anyway.

**3. What I need before I publish**

1. **Currency.** What's the most recent fire year in the 7th edition, when was it released, and when will 2025 or 2026 be added? It's November 2026. If the data stops at 2024, the June package has to say that up front.
2. **County view.** Show a county against its own 10-year average and against its state's median rate, with n displayed and a flag when the county count is incomplete because of missing codes.
3. **Rates.** Per 100,000 residents and per 1,000 square miles, with the population source and year named.
4. **Record table.** Downloadable CSV with record ID, fire name, discovery date, acres, state, county and reporting agency. I fact-check every big fire before it runs.
5. **Permalinks** for any filtered view, plus PNG export.
6. **Definitions check.** Did "fireworks" as a cause category or the size reporting change between years or editions? Who can I call to confirm?
7. **Drought for my states,** every year, compared within the same state and the same weeks. Otherwise the comparison is just "Texas versus Washington."
