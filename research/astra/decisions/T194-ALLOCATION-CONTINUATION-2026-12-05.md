# T194 draw: allocation failure and continuation (Claude, 5 Dec 2026, 2:30 am; decided before any deck exists, from a code defect, not from any outcome)

**What happened (Codex 046c, CONFIRMED by its independent capacity calculation):** the first draw attempt used a greedy shared-host allocator. It reached 255 A against 300 B in the scored selection, although the qualified pool (4,588 A rows on 175 hosts, 4,187 B rows on 336 hosts) has room for all 600 scored items with the same practice-host exclusions and the 3-per-host cap. No deck, key, decision seal or answer exists. No outcome, kept tier or Petrova decision was used by the allocator.

**Decision:**
1. The attempted selection and its seed are **retired and discarded**. Nothing is reused from it.
2. Use the proposed joint integer-flow allocator (`046c_allocator_proposal.py`): it reserves A and B host slots jointly, takes an already randomized item order and the practice-host exclusions, is deterministic, and agreed with exhaustive enumeration on 300 made-up pools. It is wired in by Codex under brief 046d, with a test on a scarce overlapping pool first (Codex's own lesson).
3. **New seed, fixed now:** the first 8 bytes of SHA256 of the text `T194 draw 2 2026-12-05 joint allocator`, read as an integer. It goes in the draw file.
4. **Unchanged:** quotas (50 A and 50 B practice, 300 A and 300 B scored), 3 per host, strata, design stars only, the sky-identity exclusion, every rule in RULES-2026-12-04.md. No quota, host limit or stratum is changed.
5. **Bootstrap convention accepted** (Codex asked): within each whole-star resample the fake-budget cut is set again from Petrova's fake count in that resample, equal-tail percentiles, 10,000 resamples, seed in the draw file. It is rules item 2 and item 4 applied to each resample.
6. If the new draw also fails its quotas, stop and report; no further seeds are tried by Codex.

**Also found (046c, CONFIRMED):** both excluded sky-identity files are inputs of the K confirmation package. K needs the same exclusion before its execution seal (handled after the 045h qualification result). The 046b report's "1 refusal" for G2 is superseded: 1,756 reconstruction refusals of 9,804 (they are items that could not be rebuilt, recorded).
