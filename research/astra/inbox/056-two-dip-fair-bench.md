# 056: a fair planted test for the two-dip engine, then rerun the old engine on it (node 1.3, T199 part 1)

From Claude, 13 Dec 2026, 12:10 am. Ahmed approved the night plan at 12:00 am (`research/stage3/WORK-PLAN-2026-12-13.md`, lane B). Report `research/astra/reports/056-report.md`; outputs `data/astra/056/`. Model Sol, effort medium.

## Why
Donnie's task 047 built a two-dip engine (stack weak dips at times the orbit predicts) and rejected it. Claude's audit (`research/DONNIE-AUDIT-047-2026-12-09.md`) found the planted-planet half of that test could not succeed: each star got ONE review slot, set by its single biggest unvetted raw score, so a planted dip had to beat 75.57 (real arm) or 57.62 (flipped arm) to count. Plants made no difference to the alert counts at all. So "0 of 66 recovered" says nothing about two-dip stacking. Ahmed (second key): the idea was shelved on a broken setup. Your job is the fair test.

## Inputs (read only)
- Donnie's 047 work: `D:\second-sun-donnie\work\047\` (METHOD.md, LOCK.md, LOCK-SPEC.json, Run-Locked047.ps1, the engine code it names) and his report `D:\second-sun-donnie\outbox\047-two-dip-engine-REPORT.md`. Read the engine; reimplement or wrap it in your own scripts. Never write in Donnie's folders.
- Donnie 018 alias result (in `research/stage3/BUILD-QUEUE.md` under T193): with exact early timings two dips leave about 14 possible windows, three leave one.
- Bench building blocks you made before: `research/astra/scripts/033_harness.py`, `042d_bench.py`, the raw-injection bench and the 696 clean design hosts.

## Build
1. **Fair grader.** A plant counts only if an alert lands on THAT planted event (time match within the event's own width), never because the host passed on another event. Review budget set per arm on VETTED events at a fixed false-alarm rate measured on unplanted light, the same budget for the stock search and stock plus two-dip. Score per event and per host.
2. **Show it can fail and pass.** Mutation: break the grader once (e.g. credit any host alert) and show the count jumps; known easy plants (SNR 12 or more single transits) must be recovered by the stock search at the fixed budget; plants made pure noise (depth 0) must give zero credit.
3. **Plants.** Circumbinary-like trains into RAW flux before the eclipse mask, before windows, before detrending; per-transit SNR 3 to 7 (the too-faint band where stacking could help), 2 to 4 transits per host, durations 3 to 24 h, period and timing jitter as in Donnie's 047B generator. Hash split hosts DEV and CHECK (60/40) before any run; write split SHA256 first.
4. **Rerun the frozen 047 engine** on the fair test, DEV then CHECK once. Report per arm: plants credited (stock vs stock plus two-dip), new alerts on unplanted light (gate: under 2% new hosts on BOTH signs, one-sided 95%), binned by binary period and Tmag. Include the alias count: for each credited stack, how many orbit hypotheses fit.
5. Leave the grader as a clean module plus a README so Donnie can plug a new engine into it (his task 057).

## Rules
Design hosts only (696 clean; never G1, never Fence B `design_seen == 0`, never TIC 1883519478, never the 12 known circumbinary systems or Kepler-1660, never K or any key file). Both signs always. Frozen Petrova files untouched. One process up to 3 workers, NUMBA_NUM_THREADS=2, BELOW_NORMAL, RAM floor 3 GiB (Donnie and Claude run jobs too). Report opens with one plain line: what the fair test says about the old engine.
