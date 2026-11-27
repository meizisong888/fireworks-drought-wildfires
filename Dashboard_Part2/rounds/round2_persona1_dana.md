# Round 2: Persona 1, Dana Whitcomb (decision-maker)

**Group:** Xiangxin Tang, Meizi Song, Ziliang Chen

**Shared:** `round2_briefing.md` (status of every Round 1 request) and the figures R1, R2, R3 and R7.

**Interviewer:**
> Dana, we analysed every request you and our other stakeholder (a regional data reporter) made. The briefing marks each one as answered, partially answered, not answerable with this data, or out of scope, with our reasons. Please tell us:
> 1. Do these results change anything you would decide: patrol dates, which counties get staging, or whether you'd recommend a restriction? Be specific about which result and which decision.
> 2. What do you still need that's missing, and what is the minimum version of it that would still be useful?
> 3. Some choices may conflict with what the reporter wants. Rank these for your use: (a) default view = your state's daily July profile; (b) default view = national map; (c) per-capita vs per-area rate as the default yardstick; (d) showing only 2021–2024 for county rankings vs all 10 years with a 'missing county' warning; (e) dropping the drought comparison until it covers your states vs showing the 4-state version with caveats.
> 4. What would make you NOT use this dashboard, even if everything here were built?

**Dana (LLM persona):**

This round is a lot more useful. Taking your questions in order:

**1. Does this change my decisions?**

**Patrol dates: yes.** Your state profiles show SD, MT and ND starting around June 28–29, while CO and WY are packed into July 3–6. So in the Plains I'd bring seasonal staff on by about June 28 and release them after July 5. Holding people through July 6 and beyond doesn't look justified.

**New Year's: yes.** Under one fire a year per state means I won't use fireworks data to justify New Year's staging. That frees some budget.

**County staging: partly.** Oglala Lakota, Todd and Dewey in SD, and Big Horn and Glacier in MT, are largely reservation counties. That's tribal land. My agency doesn't patrol it the way we do state and private land, and a county commission can't put a restriction on it. So the answer there is to coordinate with the tribal fire programs, not to stage my engines. I'd also want to know who reported those fires before I accept the ranking. Getting that agency field matters to me.

**Restriction recommendation: no change.** You withdrew the drought chart, so I have nothing on drought to bring to commissioners. The acres table actually hurts me: a vendor will say the July 4 week burns about 7% of acres. My argument has to be about the number of fires my crews respond to, not acres, and I'd like the dashboard to say it that way.

**2. What's still missing, and the minimum useful version**

- **Drought in my states.** Minimum: SD, MT, ND and WY, July 1–7 only, 2021–2024 only. Within each state, compare fires in counties mostly in drought with counties that weren't. If it comes out flat, tell me. That matters too.
- **The full county list, including zeros.** Without it I can't say a county is above normal.
- **The reporting agency on each record.** Minimum: just a flag for federal/tribal vs. state/local.
- **Placing the missing-county fires.** Minimum: just the SD and MT July-week fires.
- **2025.** I can live without it, as long as every chart says "reported fires, through 2024."

**3. Ranking for my use**

1. **(a) My state's daily profile as the default.** That's my decision.
2. **(d) 2021–2024 for county rankings.** I'd rather defend four solid years than ten with holes. Put the 10-year view behind a toggle with the warning.
3. **(e) Drop the drought comparison until it covers my states.** A chart you've already withdrawn, sitting there with caveats, is exactly what a vendor screenshots against me.
4. **(c) Per-capita as the default rate**, but only for comparing states. It's what commissioners understand. At county level, show counts with the n, like you did. Rates on a county of a few thousand people will swing wildly.
5. **(b) National map as the default.** Last. That's the reporter's view, not mine.

**4. What would make me stop using it**

- If a commissioner finds one wrong number I didn't know about. The West Virginia problem in my state would end it for me, so flag suspect cause-coding prominently.
- If the drought chart or the 2017-to-2019 drop gets presented as a trend or a finding.
- If it opens on the national view, or takes more than a couple of clicks to reach my counties.
- If I can't print or export a single chart with its caveat attached for a meeting packet.
- If it needs one of you to explain it.
