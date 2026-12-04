# K confirmation lock, amendment 4 (Claude, 4 Dec 2026, 8:15 pm; written BEFORE any confirmation seed exists)

Source: Codex 045f report (branch astra/045f-k-driver). G3 reproduced all 354 choosing trials under amendments 2 and 3. G2 stopped at trial 23: an untouched event's `sap_burst_n` fell 7 to 6 because the planted host left the SAP-flip same-moment pool (independent recount, `pipeline/stage3_report.py:35-42`). Same mechanism as amendments 2 and 3, through a second cross-star count.

To stop meeting this one field at a time, Claude listed every cross-star same-moment count in the frozen code (grep of `pipeline/`):
- `common_n` (sets `common`): `stage3_core.common_moment_n`, 0.1 d, other stars, same sector and camera.
- `sap_burst_n` (can set `burst` and re-tier): `stage3_report.merge_sap`, 0.1 d, SAP-flip events of other stars, same sector and camera.
- `burst_n` (sets `burst`): the Stage 2 burst list, other stars' upside-down events at the same moment.

**Amendment 2 item 1 now reads, for all three counts together:** a difference on an untouched star is explained only if (a) restoring ALL its old cross-star counts (`common_n`, `sap_burst_n`, `burst_n`) and rerunning the existing flag, tier and acceptance code reproduces the whole old record, AND (b) for every count that changed, a recount by the frozen code's own window and pool, before and after, reproduces both saved values and shows the planted host as the only host whose membership changed (added, removed or both). Anything else stops scoring. Zero-injection identity stays exact. Explained changes are counted and reported per field, trial, recipe and sign, and the changed events count in the alarm gates as they come out.

If the build finds a fourth cross-star count not listed here, it STOPS and reports it; it is not added silently.

Nothing else changes.
