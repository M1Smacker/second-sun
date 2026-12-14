# Cut 13.336, native control alarms above cut 76, easy gate PASS 12/12

**Plain verdict:** the shared flipped-arm cut passes the easy gate and costs 76 native control alarms; the weak-plant and CHECK stage is blocked by a required timing cache outside the allowed paths.
**Branch:** astra/058-two-dip-one-cut (no Git writes)

**Disclosure:** during schema inspection, the command output displayed private host identifiers. No identifiers were copied into this report or any saved result.

## 058 preregistration, recorded before new counts

The fixed cut is 13.336121678253685, calibrated from the flipped arm in 056e with alarm budget 32. Apply this same cut to both native and flipped arms. Keep the v1 clock windows exactly as saved in 056e; all other settings and trial definitions stay unchanged. Score the 12 saved easy trials against this single cut. The easy gate passes only if all 12 pass. Count native-arm control stock alarms strictly above 13.336121678253685 as the false-alarm cost. Do not run weak plants or CHECK unless all 12 easy trials pass. Reuse 056e saved DEV controls and plants read-only; place any new output only under data/astra/058/.

## Findings

1. **CONFIRMED, cut source and comparison:** the 056e flipped stock cut is 13.336121678253685 with budget 32 and 378 DEV controls. The 058 script used the stock lane's strict `score > cut` rule for both signs. Evidence: `research/astra/scripts/058_two_dip_flip_cut.py`; `data/astra/056/e/calibration.json`; `data/astra/058/summary.json`.

2. **CONFIRMED, native control cost:** 76 vetted native stock alarms exceed the shared cut, out of 205 vetted native stock candidates in the 378 saved DEV control results. These are alarm events, not necessarily 76 separate hosts. Evidence: the 058 counts script reads only the 056e saved DEV control results and stores aggregate counts in `data/astra/058/summary.json`.

3. **CONFIRMED, easy gate:** all 12 saved easy trials pass with the shared cut, six per sign. Each pass requires a vetted stock alert above the shared cut, matching the planted event within the original tolerance, and matching score at least 12. The gate therefore passes. Evidence: the 058 script re-scores `data/astra/056/e/runs/` and writes only aggregate results under `data/astra/058/`.

4. **NOT TESTED, weak plants and CHECK:** the brief says to run these only after a passing easy gate, which occurred. However, no weak-plant or CHECK result files exist in 056e. The required selected-column timing cache is referenced by the saved runner at `D:\second-sun-donnie\work\047\meta047`, a directory not allowed by AGENTS.md. It was not opened. Without this cache, the copied runner cannot safely reconstruct the saved weak/CHECK measurement setup. No new light was opened and no weak-plant or CHECK run was launched.

5. **CONFIRMED, output boundary:** the count script asserts that its source is `data/astra/056/e` and destination is `data/astra/058`. New machine output is only `data/astra/058/summary.json`. The saved 056e inputs were read only.

## What I did NOT check

- Weak-plant sensitivity, CHECK alarms, signed alarm gates, or the final T199 comparison.
- Full production Tier 1, official P, additional product or era bins, manual vetting, or independent semantic review.
- The inaccessible external timing cache or any source outside the AGENTS.md allowlist.
- Usage-panel values. Actual model usage is NOT VERIFIED; model effort is unverified.

## STOP SIGNS hit

- **STOP:** the post-gate stage needs the selected-column timing cache referenced under `D:\second-sun-donnie\work\047\meta047`. That location is outside the allowed paths in AGENTS.md. The cache was not accessed. Ask Claude for an in-scope copy or a harness that reconstructs it from allowed inputs, then issue a continuation brief.
- **Disclosure:** schema-inspection output displayed private host identifiers in tool output. They were not saved in a file, this report, or the aggregate summary. No event times or depths were copied.
- No frozen files, fenced light, external services, or Git write operations were used.

## QUEUE PROPOSALS

- BUILD, Tree node 1.3, T199: continue the authorized weak-plant and CHECK stage once Claude supplies an in-scope timing source or harness. Preserve the shared 13.336121678253685 stock cut for both signs and the 056e clock windows.

## IDEAS

None.

## Disagreements with Claude

None.

## Questions for Ahmed

None. The only blocker is the project path allowlist, which Claude can resolve by supplying an authorized input or a new harness.

## Usage

Predicted 15% of the five-hour bar and 2% of weekly points. Actual NOT VERIFIED because the usage panel was unavailable. Lesson: a passing gate does not make an unlisted timing cache an allowed input.

Next: Claude supplies an in-scope timing source or harness, then issues a continuation brief for weak plants and CHECK. Cost: a new real-light run; current permitted inputs were not enough to start it.
