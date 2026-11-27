# Dashboard Project Part 2: fireworks, drought and wildfires

**Group:** Xiangxin Tang, Meizi Song, Ziliang Chen

Run `Part2_cleaning_and_analysis.ipynb` from this folder. It needs only pandas, numpy and matplotlib, and reads two folders:

- `verification/`: the Phase 1 downloads, unchanged.
- `phase3_data/`: the data downloaded after Round 3. To download it again, run `python3 fetch_phase3_data.py`.

| Path | Contents |
|---|---|
| `Part2_cleaning_and_analysis.ipynb` | Step 0: cleaning, checks, spot check, briefing charts. Parts B-D: analysis for each round. Part E: the gaps closed with the new data |
| `clean/` | Cleaned tables; `cleaning_log.csv`, `request_register.csv`, `revisions_round3.csv`, `robustness_matrix.csv`, `state_rates.csv`, `spot_check_20_rows.csv` |
| `figures/` | Briefing pack (01-06), round charts (R1-R7, D2) and Part E charts (E1, E3, E4) |
| `personas/personas.md` | The three persona prompts |
| `rounds/` | The briefing shared in each round and the full persona transcripts |
| `fetch_phase3_data.py`, `phase3_data/` | The downloader, plus the raw downloads and `manifest.json` (SHA-256 for each file) |
| `verification/` | The Phase 1 evidence folder |

The requirements document (Step 3) and the round summaries are in the group's Claude doc, which can be exported as Word or PDF.
