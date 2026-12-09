# G1 amendment G1-A1: the G1 hunt with frozen Petrova 1.0.0 (written 10 Dec 2026, about 3:00 am Kuwait, BEFORE any G1 light is read by Petrova or by Donnie)

Ahmed's go, 10 Dec 2026 (chat): "Go ... Prep everything and then start." He chose: Petrova runs on G1 in parallel with Donnie's own blind G1 search (task 054); Petrova's output stays sealed from Donnie; Donnie's report is shared with Ahmed as soon as it is done. K and Donnie's T53 are NOT waited for; they feed the next hunt.

## 1. What runs
- `pipeline/r1_run.py run unseen N` with `SS_SET=g1 VESPER_OPTS=c6,p1`. The only code change is in the runner (outside the hashed list): it now accepts SS_SET g1, unseen stratum only, with its own go file `research/stage3/R1-GO-g1-unseen.txt`. Its guard still refuses unless the rules-and-code hash equals frozen Petrova 1.0.0 (`bcd29c7aabb0`, `SETTINGS_FROZEN_P100.json`) and the extra inputs match.
- `check unseen` on 10 Dec, 2:57 am: guard ok, hash equal; 549 of 549 stars downloaded, 8,100 files, 8,100 audit rows with 0 errors, 5,064 star-sectors in the best-product table; 39 of 549 stars have a catalogue ephemeris and eclipse width (TESS EB catalogue, Prsa et al. 2022, BJD0 in BTJD, the same source and code path as G2), the others use the repeat lane alone.
- Output: `data/stage3/r1_g1_unseen_bcd29c7aabb0/`. Sealed: Donnie never opens `data\stage3\` (his standing rule) and is told so again in task 054.

## 2. What the result can and cannot say (fixed now)
- The pre-run gates (a) to (c) of `R1-PREREGISTRATION.md` were measured on G2 and G3 seen stars only. G1 has no seen stratum, so they are NOT measured on G1 (section 8 of the preregistration named this). Therefore **G1 gives no statistical verdict**. The S1 test is printed for the record only, labelled "not a verdict: gates not measured on G1".
- **S2** (upside-down tier-1 events per 1,000 star-sectors, star-level interval) is reported as the false-alarm level of this run.
- **G1 is a lead hunt.** Leads = real-arm tier-1 events (1A, 1L, 1B) after all flags, primary product, SNR 7 or more, in recovered light OR in light both masks keep (G1's older runs used other code; this is a new search, so both count as lead sources, each labelled which). The same list is made for the upside-down arm and its count is reported beside the real count, per binary-period bin, so a reader sees how many real leads noise alone would give.
- Plain verdict first: found nothing, or N leads under check.

## 3. Lead checks (fixed now)
1. Claude: second-product rule, binary-phase duration key, momentum dumps, sector edges, same-time dips on other stars of the camera.
2. Donnie (independent, his own G1 search done blind first, task 054), then his pixel vet on each Petrova lead without seeing Claude's verdict.
3. Codex (if the subscription allows): independent recount of totals and per-bin counts from the group files.
4. Ahmed sees every lead marked "not checked yet". Nothing leaves the PC without two keys and his yes.

## 4. Fence A
Fence A is lifted for G1 by this amendment and Ahmed's go: Petrova (once, this run) and Donnie (task 054, under its rules) may read G1 light. The 12 known circumbinary systems stay closed to Donnie.
