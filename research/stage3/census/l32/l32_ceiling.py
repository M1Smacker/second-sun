"""L32 ceiling (Claude, 21 Dec 2026): Census 2 primary events seen in SAP only, SNR >= 7, with pdc_snr < 3 (the PDC check holds them), by kind and tier."""
import sys, glob, os, json, pandas as pd
sys.path.insert(0, r"D:\second-sun\research\stage3\census_runner\pinned_p18")
rows = []
for k in [int(sys.argv[1])]:
    S = f"c_census{k}"; os.environ["SS_SET"] = S
    runs = sorted(glob.glob(rf"D:\second-sun\data\census\b{k}\runs\{S}_pinned_*"))
    if not runs: continue
    run = runs[-1]; os.environ["VESPER_OPTS"] = json.load(open(os.path.join(run, "settings.json")))["opts"]
    import stage3_report as R
    A, _ = R.load(os.path.join(run, "groups"))
    if "seen_by" not in A.columns or "pdc_snr" not in A.columns: continue
    m = (A.seen_by == "SAP only"); print(k, len(A), int(m.sum()), flush=True)
    rows.append(A[m][["kind", "tic", "sector", "center", "snr", "pdc_snr", "tier", "primary"]].assign(b=k))
D = pd.concat(rows) if rows else pd.DataFrame()
print("SAP-only primary events:", len(D)); print(D.groupby(["kind", "tier"]).size().to_string() if len(D) else "")
print("SNR>=7 and pdc_snr<3:"); E=D[(D.snr>=7)&(D.pdc_snr<3)]; print(E.groupby(["kind","tier"]).size().to_string() if len(E) else 0)
print("pdc_snr NaN:", int(D.pdc_snr.isna().sum()), "snr quartiles", D.snr.quantile([.25,.5,.75]).round(1).tolist() if len(D) else "")
D.to_csv(rf"D:\second-sun\data\census\l32\ceiling_b{sys.argv[1]}_PRIVATE.csv", index=False)
