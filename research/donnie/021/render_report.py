"""Render the Task 021 report from its finalized aggregate JSON."""
from pathlib import Path
import json
import sys
W=Path(__file__).resolve().parent
x=json.loads((W/"aggregate.json").read_bytes())
assert x["flux_ok"] and x["locked"]>=x["time_ok"]>=x["flux_ok"]
def ci(v): return f"[{v[0]:+.3f}, {v[1]:+.3f}]"
def change(a,k):
    return "undefined" if a[k] is None else f"{100*(a[k]-1):+.1f}%"
g=x["abs_gain_pp"]; c=x["gain_ci_95"]; a=x["near"]; bg=x["bg"]
v=("PASS for a full-tier shadow test only." if x["passed"] else "DO NOT build this ranking into Petrova: it missed the preregistered visit-recovery gate." if x["assessable"] else "NOT TESTED to the preregistered decision standard: the assessment floor did not clear.")
txt=f"""{v}

# Task 021 | Do better-picked TESS visits actually reveal faint dips?

## UTC work log

- 4 December 2026, 13:53–13:55: reread mailbox rules; wrote the fixed sampling, scoring and pass rule in `../work/021/PLAN.md` before FITS access.
- 13:56–13:57: hash-locked a fresh roster and both two-visit choices using only FITS TIME/QUALITY plus catalogue eclipse windows; no flux used for any selection.
- 13:57 onward: independently injected each sign and ran the fixed mask and box detector on Ahmed's PC, one Python worker; flushed paired truth and outcomes after each host.
- Run receipt: first/last completed host timestamps from the console or file checkpoint, and exact saved hashes, can be checked against the local logs and locks. No datasets downloaded; read existing archive files only.

## CONFIRMED | denominator, test and verdict

{ x['eligible']} fresh eligible, {x['locked']} hash-selected, {x['time_ok']} timing-assessable ({x['time_errors']} errors), {x['flux_ok']} flux-assessable ({x['flux_errors']} errors). All {x['prior']} prior Free 02 selected TICs excluded. The two policies differed on {x['choices_differ']} assessable hosts. The same two additional-visit budget applied regardless of product or cadence; it is equal visit count, not equal compute cost. Existing visits were used for ranking geometry only, not searched or counted as detected baselines.

| Outcome | Ranked | Recent | Ranked minus recent |
|---|---:|---:|---:|
| Near-threshold dips recovered | {a[0][0]} | {a[1][0]} | {g[0]:+.3f} pp, 95% {ci(c[0])}; {change(x['ratios'],0)} relative |
| Near-threshold bumps recovered | {a[0][1]} | {a[1][1]} | {g[1]:+.3f} pp, 95% {ci(c[1])}; {change(x['ratios'],1)} relative |
| Untouched real detector alerts | {bg[0][0]} | {bg[1][0]} | {bg[0][0]-bg[1][0]:+d} |
| Untouched flipped detector alerts | {bg[0][1]} | {bg[1][1]} | {bg[0][1]-bg[1][1]:+d} |

Near-threshold denominator: {2*x['chance_trials_per_depth']} world-depth pairs **per sign, per policy**, including phases missed by both. Gate: relative real gain ≥15%, paired 95% lower bound >0, no loss on planted bumps, and no increase in either unplanted count, with ≥30 assessable hosts and ≥25 recent near-threshold real recoveries. The 95% intervals resample whole hosts (10,000 draws), not repetitions as if independent. This is a detector-level count before vetting. Unplanted real alerts can include astrophysical signals; we do not classify them or call them planets.

| Depth | Ranked dips / bumps | Recent dips / bumps | Two additional visits recovered, real ranked / recent |
|---|---:|---:|---:|
"""
for d,y in zip((1250,2250,4500),x["trials_by_depth_order_policy_sign_1or2"]):
    txt+=f"| {d} ppm | {y[0][0][0]} / {y[0][1][0]} | {y[1][0][0]} / {y[1][1][0]} | {y[0][0][1]} / {y[1][0][1]} |\n"
txt+=f"""
## CONFIRMED | where the comparison changes

Near-threshold by Tmag group, with [ranked dip, ranked bump, recent dip, recent bump] counts and 96 world-depth pairs per host:

"""
for name,n in x["brightness_host_counts"].items():
    txt+=f"- {name} ({n} hosts): {x['brightness_near_counts'][name]}.\n"
txt+="\nNear-threshold event diagnostics pool 1,250 and 2,250 ppm; entries are recoveries / in-visit centers and are not planet-level intervals. A center in a gap is still counted. Product and era rows overlap. Full depth/product/era cells, including zero or missing slices, are in the JSON.\n\n"
txt+="| Policy | Visit slice | Centers | ≥80% input coverage | Dip recovery | Bump recovery |\n|---|---|---:|---:|---:|---:|\n"
sc={}
for k,vv in x["near_event_trials_by_policy_product_or_era_depth"].items():
    key,slice_,d=k.split("|")
    if "/" in slice_:continue
    out=sc.setdefault((key,slice_),[0]*4)
    for i,val in enumerate(vv):out[i]+=val
for (k,b),v0 in sorted(sc.items()):
    txt+=f"| {k} | {b} | {v0[0]} | {v0[1]} | {v0[2]} / {v0[0]} | {v0[3]} / {v0[0]} |\n"
txt+="\nPer-visit fixed 8 h box noise (median ppm, quartiles in JSON):\n"
for k,(n,lo,mid,hi) in x["noise_8h_ppm"].items():
    txt+=f"- {k.replace('|',' ')}: {mid:.1f} ppm (IQR {lo:.1f}–{hi:.1f}, {n} visits).\n"
txt+=f"""
## CONFIRMED | audit trail and limits

- Files: `../work/021/PLAN.md`, `depth_test.py`, `summarize.py`, `aggregate.json` in the same work folder. Host roster, visit lock and result/truth JSONL stay privately there; the scripts and report can be reviewed without their contents. Reuse `../work/free-02/catalogue_inventory.py`, `time_geometry.py` guarded reader, and timing grid/greedy definitions in `visit_portfolio.py`. Existing manifest bytes represented: {x['bytes_roster']:,} across roster archive entries and {x['bytes_science']:,} for the flux-assessable visit unions; these are file sizes, not actual disk read volumes.
- Fences: 549 G1, 803 sealed G2/G3, eight quarantined inputs plus explicit fenced alias excluded, design only, 687 cleared after both Gaia identities and 500 arcsec margin. Before opening any light file double-checked catalogue, campaign, expected parent/filename, manifest sizes, no reparse links/hard links, then confirmed TIC and sector, TDB time origin and ≤2 arcsec header-position agreement before use. No fences or blind material opened; no downloads, posts, pipeline edits or claims.
- Timing ranking trains on ratios 5.6, 7, 8, circular periodic geometry and hard quality; tests draw fresh modeled moving-primary crossing times at ratios 6.1, 6.7, 7.4, 7.9, 6/8/12 h durations. The tested distribution is a defined scenario, not measured occurrence/geometry or a planet posterior.
- `pipeline/detect_v2.py:35-75,173-243` (normalize/quality and SAP fill, detrend, adaptive bin, scan and merge); `pipeline/petrova_mask.py:139-175` (repeat and catalogue mask). The box depth is integrated over surrogate cadence exposures and inserted before the mask/detrend but after mission processing and loader. Does not reprocess raw pixels or estimate losses in PDC itself. A qualifying new candidate must match truth and not an unplanted event. No Stage 3 context/veto or T156 threshold claim. No Tier 1 claim. QLP was deliberately not included. Reported trial losses include gaps and unobserved visits. The post-mask real and flip search is paired, not an assertion that the complete eclipse fitter has identical physics for both signs.
- **UNCERTAIN | true planets gained:** not identifiable. Illustrative conditional scale only: if a host sample contained an expected one planet distributed as our drawn geometries and depths, and the real difference transferred without vetting losses, the expected additional detected planets would be {g[0]/100:+.5f}; multiply by the actual expected number in that scenario, not by the number of hosts or candidates. It does not price total project discoveries.
- **Decision/change and cheapest next kill:** don't change Petrova from this test alone. If this comparison clears the bar, use a small disjoint end-to-end tier/shadow test with a frozen background alarm budget. If it doesn't, recency is the simpler default for a blind two-visit detection sweep; use geometry manually where a *specific* orbit window would answer a candidate question. A predeclared visit quality+phase selection rule would be a separate experiment, not a rescue retune on these 40 hosts. Cost if pursued: a few hours to lock and run the small tier test plus new-event review, not measured.

## Basically

The fair comparison gave each method the same two visits and planted the same pretend planets in both. The result above tells us whether coverage ranking found more of those faint signals without also creating more detector work. It does not tell us that any real planet was found.
"""
print(txt)

