Verification evidence for the fireworks, drought and wildfire proposal
Verified on 29 October 2026

The main deliverable is ../Fireworks(1).docx. Its original is preserved at
backup/Fireworks_before_verification.docx. Group members remain blank.

What was actually downloaded
1. All 7,467 fireworks events in the specified study area and 2015-2024.
2. A separate 100-record California all-cause sample, ordered by objectid.
3. All county drought assessments for CA, TX, FL and WA in 2015, 2020 and
   2024: 66,880 unique county-assessment rows, including boundary assessments.
4. Two smaller drought checks: California June-July 2024 and Modoc 2015-2024.
5. NOAA's complete USW00023232 station file and station inventory. The
   analysis selects TMAX, TMIN, PRCP and AWND for 2015-2024.

All-cause nationwide study size (803,537) is a server-side count. The full
all-cause dataset has not been downloaded. The retained wildfire and drought
extracts alone total 74,347 distinct raw records; expanded daily NOAA rows
and repeated validation samples are not included in that total.

Reproduction
From the project folder, using Python 3 (standard library only):
  python verification/scripts/verify_sources.py --offline

This verifies SHA-256 hashes in manifest.json and recomputes derived outputs
without network access. Omit --offline to fetch missing inputs. Existing
verified inputs are reused rather than refreshed, to preserve the snapshot.
For a new live verification, copy the script to a new evidence directory and
run there; never silently mix versions. The current-edition Forest Service
service can be updated by its publisher while retaining the same URL.

Important results
- Study count: 803,537; fireworks: 7,467; missing county FIPS: 1,490 (19.95%).
- Expanded join: all 280 fireworks in four selected states and three years.
  66 have no FIPS; all 214 eligible fires matched (100% of eligible; 76.43%
  of all test records). This is not a national match-rate estimate.
- FIPS missingness is strongly concentrated in early years. A matched-only
  time series needs exclusions by year and a 2021-2024 sensitivity view.
- No drought duplicate keys, missing cells, invalid percentages or missing
  county-assessment combinations in the tested state-year extracts.
- The two long gaps in the combined drought date sequence are intentional
  gaps between 2015, 2020 and 2024; no internal weekly gaps were found.
- NOAA: 480 selected raw month-variable lines, 3,653 station-days; TMAX/TMIN
  complete, PRCP/AWND each missing on 3 days, 172 trace precipitation flags,
  and no nonblank quality flags in the selected variables.

File guide
manifest.json: exact requests, timestamps, content types, sizes and hashes.
sources/: official source snapshots; NOAA policy browser-review record.
raw/: unchanged downloaded responses and station files.
derived/audit_summary.json: machine-readable source and sample checks.
derived/fireworks_2015_2024.csv: complete filtered fireworks extract.
derived/fireworks_join_panel.csv: all 280 test fires, including exclusions.
derived/join_summary.csv: state/year denominators and match rates.
derived/fireworks_missingness_by_year.csv and by_state.csv: all-fireworks
  completeness, not just the four-state join panel.
scripts/update_proposal.py: document-editing recipe using python-docx.

Interpretation and limits
These checks establish data access and join feasibility, not holiday peaks,
drought effects, causal effects, policy effectiveness or reporting coverage.
Zero records cannot establish absence of actual fires. County drought is not
point weather. A missing county code cannot be assigned merely from its name.

The exact geographic allowlist is in the script and audit summary. The
proposal's former count of 803,538 was replaced by the observed 803,537 for
this explicit filter. The reason for the one-record difference cannot be
determined from the old proposal alone; its original query was not supplied.

Source and reuse checks
The proposal's Appendix B links to primary sources and supplies credits.
The Forest Service permits use with its requested citation; NDMC permits
attributed reuse of its credited materials. Reproduced official USDM maps
require the current prescribed map credit. NOAA reuse guidance was read
through web browsing; its policy page returned HTTP 403 to direct urllib.
sources/noaa_policy_review.json records that exception. No messages were sent
to publishers and no data or document was published externally.

No third-party package installation is required for the data verification.
The Word update script requires python-docx, available in the bundled runtime.
