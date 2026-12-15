# Petrova lessons register (made 15 Dec 2026, 3:20 pm, after Ahmed: "you always tell me what it taught Petrova, but I never see results")

**Rule (ever-standing):** every lesson goes here the same hour with a status. Within 24 h, or before the next hunt batch (whichever comes first), it is TESTED and then ADOPTED or REJECTED with numbers:
- real vs upside-down tier-1 on seen dev sets;
- the known planet kept (HD 191939 c, 6/6; Kepler-953 b);
- the harm on random-time transits.

Before reporting any lesson, check this table. A lesson that is already here gets tested, not re-filed. Status replies report changes in this table, never new filings alone.

Statuses: FILED (not yet tested) | TESTING | ADOPTED (where, which commit) | REJECTED (numbers) | BLOCKED (on what).

| # | Date | Mechanism seen | Fix | Status | Numbers / where |
|---|---|---|---|---|---|
| L1 | 15 Dec | Real eclipses on a wrong or unknown period pass as tier-1 (38 of 122 real tier-1 in Re-search 2 + G1; Census 2 real 53 vs upside-down 7) | Own-phase eclipse vet: OTHER light >= 1,000 ppm at the event's phase on the light period | TESTING | harm test vet_harm_test.py running; workflow already applies it since 2:25 pm (run_batch auto triage) |
| L2 | 15 Dec | Tier-1 events within 1.5 d of a deep eclipse (10 of 50 unexplained) | Better detrending next to eclipses (a plain veto is rejected: it kills transits on short binaries) | FILED | needs a bench run |
| L3 | 15 Dec | Refused clock + wrong catalogue period let the secondary eclipse through (TIC 92872537) | Coverage period solver (period_by_coverage.py) then a fixed-phase test of each tier-1 event | FILED | worked on 1 star (32.8165 d, secondary forecast confirmed) |
| L4 | 15 Dec | Second eclipse family invisible to periodic_vet (only harmonics of the main period) (TIC 286779918) | Two-family vet | FILED | Donnie 064 will measure |
| L5 | 15 Dec | Published signals reached lead work before a literature check | lit_check.py + ephem_match.py on every survivor | ADOPTED (workflow) | run_batch.sh 2:25 pm; positive controls: TIC 286779918 found in Kostov 2026, HD 191939 c matched 6/6 |
| L6 | 15 Dec | Tier-2 events on a lead star never looked at | Show all tiers on every lead star | FILED | |
| L7 | 15 Dec | Fallback clock distorted by detrended light | FIX 131c raw-light fallback (Codex 061) | BLOCKED | Codex reference binary fails; not merged |
| L8 | 15 Dec | Summary printout crash killed a set's search | run_set.py: summary non-fatal | ADOPTED | commit b9a80a88; set 17 rerun |
| L9 | before 15 Dec | Close-binary quadrature humps (batch 8 upside-down tier-1 5 of 5) | T205 hump guard (wp > 0.15) | FILED | BUILD-QUEUE |
| L10 | before 15 Dec | Camera dips vs real transits in SYS_RM_FLUX | 'SYS_RM keeps X%' check | FILED | BUILD-QUEUE |
