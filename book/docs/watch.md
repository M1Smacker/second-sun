# Search window

<div id="ss-watch" class="sw">Loading...</div>

<style>
.sw { max-width: 760px; }
.sw-light { display: flex; gap: 14px; align-items: center; padding: 14px 16px; border-radius: var(--ss-radius); border: 1px solid var(--ss-line); background: var(--ss-surface); font-size: 17px; }
.sw-light small { color: var(--ss-text-2); font-size: 14px; }
.sw-dot { width: 18px; height: 18px; border-radius: 50%; flex: none; background: var(--ss-text-3); }
.sw-l-live .sw-dot { background: #3ecf6e; animation: sw-pulse 1.6s infinite; }
.sw-l-warn .sw-dot { background: #eebf6a; }
.sw-l-stale .sw-dot { background: #e5584f; }
.sw-l-done .sw-dot { background: var(--ss-accent); }
.sw-l-ready .sw-dot { background: transparent; border: 3px solid var(--ss-accent); box-sizing: border-box; }
@keyframes sw-pulse { 0% { box-shadow: 0 0 0 0 rgba(62, 207, 110, .6); } 70% { box-shadow: 0 0 0 12px rgba(62, 207, 110, 0); } 100% { box-shadow: 0 0 0 0 rgba(62, 207, 110, 0); } }
.sw-upd, .sw-small { color: var(--ss-text-2); font-size: 14px; }
.sw-now { font-size: 17px; margin: .4em 0; }
.sw-note { background: var(--ss-surface); border-left: 4px solid var(--ss-accent); padding: 8px 14px; border-radius: var(--ss-radius); }
.sw-blind { background: var(--ss-surface); border-left: 4px solid var(--ss-accent); padding: 10px 14px; border-radius: var(--ss-radius); }
.sw h3 { margin-top: 1.6em; }
.sw-verdict { font-size: 18px; font-weight: 600; margin: .4em 0 .8em; }
.sw-checks { list-style: none; padding: 0; margin: 8px 0; }
.sw-checks li { position: relative; padding-left: 1.5em; margin: 2px 0; }
.sw-checks li::before { position: absolute; left: 0; color: var(--ss-text-3); }
.sw-c-done::before { content: "\2713"; color: var(--ss-accent); }
.sw-c-pending::before { content: "\25CB"; }
.sw-c-notbuilt::before { content: "\2715"; }
.sw-c-info::before { content: "\2022"; }
.sw-row, .sw-flag { margin: 10px 0; }
.sw-lab { display: flex; justify-content: space-between; gap: 12px; font-size: 15px; }
.sw-bar { background: var(--ss-surface); border: 1px solid var(--ss-line); border-radius: 4px; height: 12px; overflow: hidden; }
.sw-bar i { display: block; height: 100%; background: var(--ss-text-3); transition: width .6s; }
.sw-bar.sw-keep i, .sw-row .sw-bar i { background: var(--ss-accent); }
.sw-flow { display: flex; flex-direction: column; align-items: stretch; gap: 4px; }
.sw-stage { border: 1px solid var(--ss-line); border-radius: var(--ss-radius); padding: 10px 14px; background: var(--ss-surface); display: grid; gap: 2px; }
.sw-stage small { color: var(--ss-text-3); }
.sw-stage span { color: var(--ss-text-2); font-size: 14px; }
.sw-stage.sw-active { border-color: var(--ss-accent); animation: sw-glow 2s infinite; }
.sw-arrow { text-align: center; color: var(--ss-text-3); line-height: 1; }
@keyframes sw-glow { 0%, 100% { box-shadow: 0 0 0 0 transparent; } 50% { box-shadow: 0 0 10px 1px var(--ss-accent); } }
.sw-chart { width: 100%; max-width: 420px; height: auto; display: block; background: var(--ss-surface); border: 1px solid var(--ss-line); border-radius: 4px; }
.sw h4 { margin: 1.2em 0 .4em; }
.sw-cards { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(280px, 100%), 1fr)); gap: 14px; }
.sw-card { margin: 0; min-width: 0; border: 1px solid var(--ss-line); border-radius: var(--ss-radius); background: var(--ss-surface); padding: 8px; }
.sw-card figcaption { font-size: 14px; color: var(--ss-text-2); margin-top: 6px; }
.sw-pic { width: 100%; height: auto; display: block; }
.sw-dots circle { fill: var(--ss-text-2); }
.sw-box { fill: var(--ss-accent); opacity: .22; }
.sw-gap { stroke: var(--ss-text-3); stroke-dasharray: 3 3; }
.sw-zero { stroke: var(--ss-line); }
.sw-ax text { fill: var(--ss-text-3); font-size: 9px; }
.sw-tick { width: 100%; font-size: 14px; border-collapse: collapse; }
.sw-tick th, .sw-tick td { text-align: left; padding: 4px 8px; border-bottom: 1px solid var(--ss-line); }
.sw-tech { margin-top: 1.6em; border: 1px solid var(--ss-line); border-radius: var(--ss-radius); padding: 8px 14px; }
.sw-tech summary { cursor: pointer; font-weight: 600; min-height: var(--ss-tap); display: flex; align-items: center; }
@media (prefers-reduced-motion: reduce) { .sw-l-live .sw-dot, .sw-stage.sw-active { animation: none; } }
</style>

## Notes

- The light at the top is green and pulsing when numbers are arriving and search processes are running. Amber: the exporter is up but no search process is found. Red: no new numbers for a few minutes. A ring with no fill: a campaign is prepared and has not started; nothing is running and nothing moves until Ahmed gives the word.
- **Now: the G1 hunt** (started 10 Dec 2026, about 3:00 am). Frozen Petrova 1.0.0 searches all 549 Kepler-field binaries (G1) for the first time with the new mask. It is a lead hunt, not a statistical test: G1 has no stars that were looked at while the filter was designed, so the excess test is printed for the record only. Blind and counts only while it runs. Donnie searches the same stars on his own, blind, with real and upside-down light mixed, and neither sees the other's results until both are written down. Rules: G1 amendment of 10 Dec. The finished Re-search 1 card: [open the finished Re-search 1 run](?src=../assets/data/watch-r1.json).
- Earlier campaigns. **Re-search 1** (Petrova 1.0.0) searches the light that the old Vesper filter threw away in slow binary stars (5 days or longer). It uses only stars that were not looked at while the new filter was designed: 803 stars from the G2 and G3 lists, in two parts. It ran on 11 Nov 2026 (about 25 minutes) and is finished and scored: result NO EXCESS, no leads; the numbers are in the [11 Nov field note](field-notes/2026-11-11.md). It was blind: real and upside-down dips were pooled, and no pictures or star lists are shown. **G3** (Vesper 0.8.1, 612 stars) ran on 4 Nov 2026 and is finished and scored (result NO EXCESS; the numbers are in the [4 Nov field note](field-notes/2026-11-04.md)): [open the finished G3 run](?src=../assets/data/watch-g3.json). The page shows it counts only, with no pictures and no star list. **G2 sealed** (Vesper 0.8.0, 594 stars, scored 30 Oct 2026, result NO EXCESS) is kept as it was published: [open the finished G2 sealed run](?src=../assets/data/watch-g2-sealed.json). That copy includes its pictures and the star details Ahmed allowed on 30 Oct.
- "What the search found" sits right under the light. It starts with one plain verdict, then a funnel from all dips to leads, real beside upside-down. A lead is a star with a confirmed real dip and no known planet, one card per star, with the checks done, the checks waiting, and the next one. The rules were written before any sealed result was read (LEADS-RULES.md in the project).
- Every star goes through the same path. The step that is working glows.
- Every dip is tested against all the safety checks. The page lists eight of them and files each dip under the first listed one that fired, so the rows add up and are not independent counts. Most dips are filed under the spacecraft-settling check, because that is where TESS data is worst. Two further checks (burst, and orbit-locked in the final report) are not listed yet.
- Tier 1 is the group we keep: dips with no known innocent cause. It is a list to study, not a list of planets.
- The self-test pastes fake planets into every star-sector and checks that the machine still sees them.

!!! plain "In plain words"
    This page shows the search while it runs: how many stars are done, what each safety check stopped, pictures of real dips as they are found (not in the blind G3 run), and a self-test with fake planets. The pictures are real TESS light, there so you can learn what a stopped dip and a kept dip look like. I do not look at each star by eye; every star goes through exactly the same checks, and this page lets you watch them work.
