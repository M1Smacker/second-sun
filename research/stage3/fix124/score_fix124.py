"""FIX 124 shared-dimming flag, scored on the saved T156 bench (event-level emulation). Claude, 13 Dec 2026.
Petrova 1.0 flags a burst only from UPSIDE-DOWN events of other stars (stage2_search.burst_n, BURST_D 0.1 d, BURST_MIN 3).
A camera-wide DIMMING makes real dips on many stars and is never flagged. Rule tested (fixed before scoring, symmetric):
an event of either arm is a burst if at least 3 OTHER stars of the same run, sector and camera have an event of the
REAL arm, or at least 3 have an event of the FLIPPED arm, within 0.1 d. Flagged events leave tier 1.
Counts come from the saved design run (all events, any tier). A planted dip is lost only if it lands on such a moment.
Second-order effects are ignored; a raw-light rerun is needed before any freeze.
Variants fixed now: W01 (0.1 d, as Petrova) and W05 (0.5 d, the window used in the G1 vet). Same adoption rule as T197."""
import json, glob, pathlib, sys
import numpy as np, pandas as pd
ROOT = pathlib.Path(r"D:\second-sun")
A = ROOT / "data" / "astra" / "033"
RUNS = {"g2": ROOT / "data/stage3_g2/r1dev_g2_seen_bcd29c7aabb0/groups", "g3": ROOT / "data/stage3_g3/r1dev_g3_seen_bcd29c7aabb0/groups"}
MIN = 3

ev, cam = [], {}
for c, d in RUNS.items():
    for p in glob.glob(str(d / "*.json")):
        x = json.load(open(p))
        for m in x["meta"]:
            cam[(c, int(x["tic"]), int(x["sector"]))] = m.get("camera")
        for e in x["events"]:
            ev.append((c, e["kind"], int(e["tic"]), int(e["sector"]), e.get("camera"), float(e["center"])))
E = pd.DataFrame(ev, columns=["camp", "kind", "tic", "sector", "camera", "center"])
idx = {k: (g.center.values, g.tic.values) for k, g in E.groupby(["camp", "sector", "camera", "kind"])}


def count(camp, sector, camera, kind, t, own, w):
    c, tics = idx.get((camp, sector, camera, kind), (np.array([]), np.array([])))
    return len(set(tics[np.abs(c - t) < w]) - {own})


out = dict(events_in_design_runs=len(E))
for name, w in (("W01", 0.1), ("W05", 0.5)):
    # background alarms
    bg_rows = []
    for camp in ("g2", "g3"):
        for e in json.load(open(A / f"baseline-planets-{camp}-V0.json"))["background"]:
            if not e["options"][0]:
                continue
            cm = e.get("camera")
            rn = count(camp, e["sector"], cm, "real", e["center"], e["tic"], w)
            fn = count(camp, e["sector"], cm, "flip", e["center"], e["tic"], w)
            old = count(camp, e["sector"], cm, "flip", e["center"], e["tic"], 0.1) >= MIN
            bg_rows.append(dict(kind=e["kind"], gone=(max(rn, fn) >= MIN) and not old))
    B = pd.DataFrame(bg_rows)
    # T156 plants
    rows, nocam = [], 0
    for camp in ("g2", "g3"):
        base = json.load(open(A / f"baseline-T156-{camp}-V0.json"))
        rec = {r["trial"]: r for r in json.load(open(A / "records" / f"T156_old-{camp}.json"))}
        for r in base["rows"]:
            d = rec.get(r["trial"])
            if d is None or d["star"] != r["star"]:
                raise SystemExit("trial mismatch " + str(r["trial"]))
            cm = cam.get((camp, int(d["star"]), int(d["sector"])))
            if cm is None:
                nocam += 1
            rn = count(camp, d["sector"], cm, "real", d["time"], d["star"], w)
            fn = count(camp, d["sector"], cm, "flip", d["time"], d["star"], w)
            old = count(camp, d["sector"], cm, "flip", d["time"], d["star"], 0.1) >= MIN
            rows.append(dict(bin=r["bin"], real=r["real"][0], flip=r["flip"][0], gone=(max(rn, fn) >= MIN) and not old))
    R = pd.DataFrame(rows)
    rate = lambda df, col: 20 * sum(df[df.bin == b][col].mean() for b in range(5))
    R["rn"] = R.real & ~R.gone
    out[name] = dict(trials=len(R), trials_no_camera=nocam, plants_on_burst_moments=int(R.gone.sum()), caught_lost=int((R.real & R.gone).sum()),
                     R_baseline=round(rate(R, "real"), 2), R_fix124=round(rate(R, "rn"), 2),
                     bg_real=int((B.kind == "real").sum()), bg_real_fix124=int(((B.kind == "real") & ~B.gone).sum()),
                     bg_flip=int((B.kind == "flip").sum()), bg_flip_fix124=int(((B.kind == "flip") & ~B.gone).sum()))

    P_rows = []
    for camp in ("g2", "g3"):
        base = json.load(open(A / f"baseline-planets-{camp}-V0.json"))["rows"]
        rec = {r["trial"]: r for r in json.load(open(A / "records" / f"choosing-{camp}.json"))}
        for r in base:
            d = rec[r["trial"]]; assert d["star"] == r["star"]
            g = []
            for (tt, _w) in d["observed"]:
                sec = next((s for s in d["sectors"] if cam.get((camp, int(d["star"]), int(s))) is not None), None)
                hit = False
                for s in d["sectors"]:
                    cm = cam.get((camp, int(d["star"]), int(s)))
                    rn = count(camp, s, cm, "real", tt, d["star"], w); fn = count(camp, s, cm, "flip", tt, d["star"], w)
                    old = count(camp, s, cm, "flip", tt, d["star"], 0.1) >= MIN
                    hit |= (max(rn, fn) >= MIN) and not old
                g.append(hit)
            g = np.array(g, bool)
            P_rows.append(dict(bin=r["bin"], real=r["real"][0], any_gone=bool(g.any()), all_gone=bool(len(g) and g.all())))
    PR = pd.DataFrame(P_rows); PR["low"] = PR.real & ~PR.any_gone; PR["high"] = PR.real & ~PR.all_gone
    out[name].update(P_baseline=round(rate(PR, "real"), 2), P_worst=round(rate(PR, "low"), 2), P_best=round(rate(PR, "high"), 2))
pass
print(json.dumps(out, indent=1))
(ROOT / "data" / "t197").mkdir(exist_ok=True)
(ROOT / "data" / "t197" / "fix124-score.json").write_text(json.dumps(out, indent=1))
