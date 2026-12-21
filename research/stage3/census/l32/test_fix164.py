"""FIX 164 test (Claude, 21 Dec 2026): rerun the PDC pass of the TIC 172900988 control with a pin; the known transit at BTJD 1888.32 must not be tier 3.
Usage: test_fix164.py <pin dir>. Works on a copy of the batch-398 SAP groups. Exit 1 on failure."""
import sys, os, glob, json, shutil, pathlib


def main():
    pin = sys.argv[1]; os.environ["SS_SET"] = "c_census398"; sys.path.insert(0, pin)
    run = pathlib.Path(glob.glob(r"D:\second-sun\data\census\b398\runs\*")[0]); os.environ["VESPER_OPTS"] = json.load(open(run / "settings.json"))["opts"]
    tmp = pathlib.Path(r"D:\second-sun\data\census\l32\t164_" + pathlib.Path(pin).name); shutil.rmtree(tmp, ignore_errors=True); shutil.copytree(run, tmp)
    for f in (tmp / "groups_sap").glob("*.json"):
        g = json.load(open(f)); g.pop("pdc_check", None); json.dump(g, open(f, "w"))
    import stage3 as S3
    S3.pdc_pass(str(tmp), r"D:\second-sun\data\census\b398\stars.csv", 1)
    import stage3_report as R
    A, _ = R.load(str(tmp / "groups")); r = A[(abs(A.center - 1888.318) < 0.01)]
    print(r[["center", "snr", "tier"]].to_string(), "pdc_sap_noise" in A.columns and A.pdc_sap_noise.dropna().round(2).tolist())
    sys.exit(0 if len(r) and str(r.tier.iloc[0]) != "3" else 1)


if __name__ == "__main__":
    main()
