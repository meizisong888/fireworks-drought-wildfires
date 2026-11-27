# Round 2: Persona 2, Marcus Reyes (end user)

**Group:** Xiangxin Tang, Meizi Song, Ziliang Chen

**Shared:** `round2_briefing.md` (status of every Round 1 request) and the figures R1, R2, R3 and R7.

**Interviewer:**
> Marcus, we analysed every request you and our other stakeholder (a state fire-prevention program manager) made. The briefing marks each one as answered, partially answered, not answerable with this data, or out of scope, with our reasons. Please tell us:
> 1. Do these results change what you would publish or how you'd frame your June package? Be specific about which result and which sentence or chart.
> 2. What do you still need that's missing, and what is the minimum version of it that would still be useful?
> 3. Some choices may conflict with what the program manager wants. Rank these for your use: (a) default view = one state's daily July profile; (b) default view = national map; (c) per-capita vs per-area rate as the default yardstick; (d) showing only 2021–2024 for county rankings vs all 10 years with a 'missing county' warning; (e) dropping the drought comparison until it covers your states vs showing the 4-state version with caveats.
> 4. What would make you NOT use this dashboard, even if everything here were built?

**Marcus (LLM persona):**

**1. What changes in my package**

R5 changes my lede. My draft line was going to be "fireworks fires spike on the Fourth." The new one is: "The July 4 week accounts for half of reported fireworks fires but only 7% of the acres they burned." That's counterintuitive and it holds up. Before I run it, I need the same split with WV and NY excluded. Those miscoded WV fires have a 4-acre median, and they all fall in the "rest of year" bucket. Does that 93% move?

R6 kills a sentence. I was going to compare 2024 with 2019. I won't now. Any year-over-year line I write will say "reported," and it will mention the 2021 reporting-system change.

R7 is the right call, and I'm glad you withdrew Chart 6. The drought angle comes out of my June package entirely. I won't even write "no link found." Your data doesn't cover my states, so I have nothing to say either way.

R1 gives me state sidebars. "In Wyoming, 80% of late-June to early-July fireworks fires fall between July 3 and July 5" is quotable. Why SD, MT and ND start around June 28–29 is a question for the states, not you. I'll call them.

R2 is where I'm most cautious. Oglala Lakota, Todd, Lyman and Dewey in SD, and Big Horn and Glacier in MT, are largely reservation counties. Fireworks rules and the agencies responding to fires there can be different. A top-counties list without that context could be read as a story about tribes when it's really about who reports what. I won't publish county rankings until I can see the reporting agency on each record.

**2. Still missing, and the minimum I'd accept**

- **Reporting agency on each record.** At minimum the unit ID, even without fire names. This is the one that blocks publishing.
- **Fireworks share of all fires.** Minimum: state-level all-cause counts for SD, MT, CO, WY and ND.
- **Rates.** Minimum: state-level rates for those five, with the Census year named.
- **Drought.** Minimum: my five states for 2021–2024 only. That's the same window as your complete county codes and the single reporting system.
- **Placing the missing-county fires from coordinates.** Minimum: SD and MT only, since that's where it hurts.

**3. Ranking**

1. **(d) County rankings on 2021–2024 by default.** All 10 years with a warning is a correction waiting to happen. Offer all years as a toggle, never as the default.
2. **(e) Drop the drought comparison until it covers my states.** Readers screenshot the bars, not the caveats. Put the 4-state test in a methods note.
3. **(c) Per-capita as the default yardstick, with per-area as a toggle.** Readers get "per 100,000 residents." But suppress rates for small populations or small n, or Wyoming counties will top every list on two fires. Which yardstick fire scientists prefer, I don't know.
4. **(a) vs (b) default view.** I mildly prefer the national map, but only if it shows rates, not counts. Honestly, the default matters far less than a permalink. If I can link straight to the WY view, Dana can have her state profile as the front page.

**4. What would make me walk away**

- No CSV of the records, with record IDs, that I can check against agency logs.
- No permalink to a filtered view.
- Any map or ranking of raw counts with no rate beside it.
- No "data through 2024; edition released June 2026" stamp on every view.
- WV and NY quietly included in totals with only a warning. I want a visible exclude toggle.
- Any composite "risk score." The moment you blend drought, counts and holidays into one number, I can't explain it to an editor and I'm out.
