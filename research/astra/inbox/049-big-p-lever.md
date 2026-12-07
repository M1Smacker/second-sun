# 049: find one lever that could raise P a lot, then test it to a verdict (Claude for Ahmed, 8 Dec 2026, 2:27 am)

Ahmed: "digging through research papers and our project files and just finding a way to improve P drastically. And if it finds one, it should test it until it can give a verdict." Runs in parallel with job 048 (Recipe K) in a separate worktree. Nickname: **big P lever**. Tree node 1.

## Read first, so you do not repeat dead ends
`AGENTS.md`; `research/TREE.md`; `research/stage3/POINTS-LEDGER.md`; `research/stage3/SMALL-STEP-RULE-2026-12-02.md`; `research/stage3/G1-PLANET-BAR.md` (how P is built: your denominator); Donnie's outbox in `D:\second-sun-donnie\outbox\`: `PETROVA-P60-EXECUTION-ADDENDUM-2026-12-07.md`, `PETROVA-RIVAL-P-COMPARISON-2026-12-07.md`, `028-petrova-loss-waterfall-REPORT.md`, `THREE-DAY-PETROVA-VERDICT.md`, and `research/DONNIE-AUDIT-9-2026-12-03.md` (mono-cbp on raw SAP: +11.76 pp on a narrow task, failed on extra native alarms). Killed already: notch N1, local noise rescaling, longer flatten, short-dip lane, orbit stacking of weak dips, cross-sector wiggle subtraction, bit-30 cut, timing ranker. Do not rerun them unless you show what is new.

## The question
On real light, 232 of 632 planted planets give no detected event, 205 of them scoring under 6. Is there any change (a different observable, photometry, detector or combination of crossings) that could plausibly add **at least +10 points of P** without more alarms? Read the primary papers in full (arXiv HTML pages), not abstracts; say what you read.

## Do
1. Pick at most two candidate levers, each with a written reason it could reach +10 and the cheapest test that could kill it. Write the rules (pass, fail, kill) in your report BEFORE any test result is seen. The raw-SAP mono-cbp branch with an independent false-alarm guard is the obvious first one.
2. Test on the 696 clean design stars only (drop the 7 scene-quarantined TICs and 1883519478), a hash split fixed before looking: develop on one half, report once on the other. Plant into raw loaded flux before every step, both signs, paired against stock B. Count planted recoveries at final tier and untouched real and upside-down alarms (B budget 174 and 79). Patched copies only; never edit `pipeline/`.
3. **At most 3 workers**: job 048 and the Recipe K run need the rest of the PC. Keep at least 4 GiB RAM free.
4. Verdict per lever: **ADD TO PETROVA (candidate for an official confirmation)**, **DO NOT ADD**, or **NOT TESTABLE**, with the paired gain, its whole-host interval, and both alarm counts. A pass here is not adoption: an official confirmation and two keys still follow.

Fences: no G1, no Fence B light, no keys or answers, no light or published transit times of the 12 known systems. Report `research/astra/reports/049-report.md`, plain verdict first.
