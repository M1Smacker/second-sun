"""Vesper study switches (VESPER-STUDY-PLAN.md phase C). Set VESPER_OPTS in the environment, e.g. VESPER_OPTS=c1b,c2 (comma or plus separated). EVERY switch defaults OFF: with VESPER_OPTS unset the code is
exactly Vesper 0.7.1 (proved by zero_diff.py). The set is read at import, so worker processes inherit it. Switches:
  c1b  step test measured on a curve re-smoothed around each event: event masked (centre +- 0.75 x box), biweight window 3 x box (at least 0.5 d), trend interpolated across the mask; depth re-measured on it
  c1a  search each box length on its own curve: biweight window 3 x the box (at least 0.5 d) instead of one 2 d window for all boxes (wotan guidance, H7); the step test keeps the 2 d curve
  c1c  only the long boxes (those whose 5 x box exceeds 2 d: 10, 12, 15, 20 h) get their own curve: biweight window 5 x box; boxes up to 8 h keep the 2 d curve unchanged (window length set from a synthetic depth-kept curve, plan section 7)
  bf4  box floor: the 3 h box is dropped from the grid (4 to 20 h remain); a physical floor, plan section 8 (C5a)
  c6   orbit-locked flag (v8 candidate, plan section 7, variant C): a tier-1 event with a tier-1 partner of the same kind on the same star, in another sector, at a whole number of
       catalogue binary periods, with matched box length (x1.6) and depth (x2), goes to tier 2; applied on the union in stage3_report.apply_v7
  dg   (v9 candidate, 2 Nov 2026, task T31) depth guard: an event deeper than 30% of the flux, or with a depth that is not a finite number, goes to tier 2 (flag too_deep)
  nd   (v9 candidate, task T32, re-scoped) an unphysical event (the dg test) is left out of the dominance comparison, so a broken light curve's absurd SNR cannot mark real events as dominated
  fl   (v9 candidate, task T33) flare-shape check: the asymmetry of the dip, (late third - early third) / depth in the search's orientation, is stored for every event (asym) and an event above 1.0 goes to tier 2 (flag flare)
  c2   step test without its data-cover rule (that duplicates the gap rule; phase A showed every 8 h step flag came from it); a side with no data is not judged
  p1   Petrova 1.0 (Re-search 1, research/stage3/R1-PREREGISTRATION.md): the data-driven eclipse mask is replaced by pipeline/petrova_mask.py (catalogue windows in time, a within-sector repeat lane,
       and an event-stage cross-sector phase veto for binaries of 13 d or more, flagged to tier 2); each event also records whether it lies in recovered light. Run as VESPER_OPTS=c6,p1
"""
import os

ON = frozenset(x for x in os.environ.get("VESPER_OPTS", "").replace("+", ",").split(",") if x)
ON = ON | {"dg", "qd", "rp", "lp", "sb", "dp", "rw", "of", "oa"}   # Petrova 1.8 DRAFT (20 Dec 2026): oa = OAE dominated rule in the hunt (FIX 157)   # Petrova 1.7 (20 Dec 2026): L24 repeat-test witness (rw), L25 period-free own-eclipse offset test (of)
#   # Petrova 1.6 adds L22 deep-dip period second-eclipse test (bench 0 of 551 top tier lost); Census Petrova 1.4: 1.3 (Ahmed's yes 17 Dec 2026, 9:04 pm) plus L18 light-period repeat test (Ahmed's yes 18 Dec 2026, 3:40 am); Petrova 1.5 adds L19 second-binary repeat (bench cost 0)
KNOWN = {"bf4", "c1a", "c1b", "c1c", "c2", "c6", "dg", "nd", "fl", "p1", "qd", "rp", "lp", "sb", "dp", "rw", "of", "oa"}
assert ON <= KNOWN, f"unknown VESPER_OPTS switch: {sorted(ON - KNOWN)}"
