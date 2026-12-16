# Petrova lessons register (made 15 Dec 2026, 3:20 pm, after Ahmed: "you always tell me what it taught Petrova, but I never see results")

**Rule (ever-standing):** every lesson goes here the same hour with a status. Within 24 h, or before the next hunt batch (whichever comes first), it is TESTED and then ADOPTED or REJECTED with numbers:
- real vs upside-down tier-1 on seen dev sets;
- the known planet kept (HD 191939 c, 6/6; Kepler-953 b);
- the harm on random-time transits.

Before reporting any lesson, check this table. A lesson that is already here gets tested, not re-filed. Status replies report changes in this table, never new filings alone.

Statuses: FILED (not yet tested) | TESTING | ADOPTED (where, which commit) | REJECTED (numbers) | BLOCKED (on what).

| # | Date | Mechanism seen | Fix | Status | Numbers / where |
|---|---|---|---|---|---|
| L1 | 15 Dec | Real eclipses on a wrong or unknown period pass as tier-1 (38 of 122 real tier-1 in Re-search 2 + G1; Census 2 real 53 vs upside-down 7) | Own-phase eclipse vet: OTHER light >= 1,000 ppm at the event's phase on the light period | ADOPTED as a DEMOTE label (3:22 pm) | Removes 38/122 real tier-1 (31%), all eclipses. Harm: 7.9% of random-time transits on 146 seen dev stars (P<3 d 5.6%, 3-7 d 3.0%, 7-15 d 9.1%, >15 d 9.9%). HD 191939 c kept 6/6. Demoted events stay listed in trace files, not deleted. In run_batch auto triage since 2:25 pm. Next: cut harm on long periods |
| L2 | 15 Dec | Tier-1 events within 1.5 d of a deep eclipse (10 of 50 unexplained) | Better detrending next to eclipses (a plain veto is rejected: it kills transits on short binaries) | FILED | needs a bench run |
| L3 | 15 Dec | Refused clock + wrong catalogue period let the secondary eclipse through (TIC 92872537) | Coverage period solver (period_by_coverage.py) then a fixed-phase test of each tier-1 event | FILED | worked on 1 star (32.8165 d, secondary forecast confirmed) |
| L4 | 15 Dec | Second eclipse family invisible to periodic_vet (only harmonics of the main period) (TIC 286779918) | Two-family vet | FILED | Donnie 064 will measure |
| L5 | 15 Dec | Published signals reached lead work before a literature check | lit_check.py + ephem_match.py on every survivor | ADOPTED (workflow) | run_batch.sh 2:25 pm; positive controls: TIC 286779918 found in Kostov 2026, HD 191939 c matched 6/6 |
| L6 | 15 Dec | Tier-2 events on a lead star never looked at | Show all tiers on every lead star | FILED | |
| L7 | 15 Dec | Fallback clock distorted by detrended light | FIX 131c raw-light fallback (Codex 061) | BLOCKED | Codex reference binary fails; not merged |
| L8 | 15 Dec | Summary printout crash killed a set's search | run_set.py: summary non-fatal | ADOPTED | commit b9a80a88; set 17 rerun |
| L9 | before 15 Dec | Close-binary quadrature humps (batch 8 upside-down tier-1 5 of 5) | T205 hump guard (wp > 0.15) | FILED | BUILD-QUEUE |
| L10 | before 15 Dec | Camera dips vs real transits in SYS_RM_FLUX | 'SYS_RM keeps X%' check | FILED | BUILD-QUEUE |
| L11 | 16 Dec | Spacecraft-wide dips pass as tier-1 when the stars sit in different batches: Census 2 Sector 34 BTJD 2247.3 to 2247.9 has events on 29 stars in 23 batches, Sector 36 2299.7 on 9 stars; 7 tier-1 leads; the in-batch shared-time flag saw 0 other stars each time | Hunt-wide shared-time flag: >= 3 OTHER stars, either kind, within 0.1 d, same sector and camera, pooled over all batches of the hunt (research/stage3/census/l11/) | ADOPTED as a DEMOTE label (16 Dec, 4:08 pm) for lead triage | Census 2 batches 101-139 (13,704 events, 1,388 stars): flags 15/298 real tier-1 vs 5/54 upside-down (5% vs 9%). Harm: 2.92% of random times in flagged moments. Variants: same camera N>=4 11/3, 1.36%; any camera N>=5 26/6, 3.85%. Catches 6 of the 7 shared-time leads (the 7th is on camera 3 with 2 same-camera neighbours, 24 on any camera). T156 bench not rerun (bench plants are single-star, flag cannot fire there except by chance = the random-time harm). |
| L12 | 16 Dec | Published quadruple's SECOND binary eclipses pass as leads: TIC 466310009 (Kostov 2026 TGV, binary B 16.6039 d, eclipses every 8.30 d) gave 7 'no repeat' survivor events, all on Kostov's listed B times | ephem_match: read Kostov PerA/T0A and PerB/T0B and the second (times) table (FIX 113) | BENCHED by Ahmed 15 Dec 5:23 pm; second false lead from it on 16 Dec; asking him to unbench | Test when unbenched: TIC 466310009 all 7 matched; TIC 286779918 matched; no other survivor changes. |
| L13 | 16 Dec | Dips within about 1 d of a deep eclipse, just outside the eclipse mask, reach tier-1 (6 of 29 Census 2 lead stars, pictures) | Eclipse-adjacency demote label (distance to nearest deep eclipse in REAL light, same for both arms) | FILED, test due by 17 Dec 4 pm | research/stage3/census/LEADS-29-CHECK-2026-12-16.md |
