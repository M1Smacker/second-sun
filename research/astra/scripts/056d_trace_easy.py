"""Trace one already-open 056 DEV easy plant through the pinned stock steps.

Run with the project venv as: python.exe -I -B research/astra/scripts/056d_trace_easy.py
Private trace output is confined to data/astra/056/diagnostic/.
"""
import hashlib
import importlib
import json
import math
import os
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
OUT = ROOT / "data" / "astra" / "056"
ENGINE = HERE / "056_engine"
sys.path.insert(0, str(HERE))


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def median_at(t, f, center, half):
    k = np.abs(t - center) <= half
    return float(np.nanmedian(f[k])) if k.any() else None, int(k.sum())


def main():
    os.environ.update(NUMBA_NUM_THREADS="2", OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")
    from astropy.io import fits

    checks = read(OUT / "easy-checks.json")
    native_check = next(x for x in checks if x["sign"] == "native")
    token = native_check["host"]
    scope = read(OUT / "scope.json")["hosts"][token]
    plan = read(OUT / "easy-plans" / f"{token}.json")["events"][0]
    truth_path = OUT / "runs" / "DEV" / token / "easy_native" / "result.json"
    result = read(truth_path)
    planted = next(e for e in result["truth"] if e["key"] == "easy")
    rec = next(r for r in scope["plan"]["early"] if int(r["sector"]) == int(plan["sector"]))
    path = Path(rec["path"])

    pins = read(OUT / "source-pins.json")
    for name in ("detect_v2", "petrova_mask"):
        if sha(ENGINE / f"{name}.py") != pins[f"{name}.py"]["copy_sha256"]:
            raise RuntimeError("pinned stock copy changed")
    sys.path.insert(0, str(ENGINE))
    S = importlib.import_module("scoped_stock_047")
    S.load_pinned({n: pins[n + ".py"]["copy_sha256"] for n in S.WRAPPERS})
    S.FROZEN["petrova_mask"].ROOT = ROOT

    t0, f0, _, info = S.FROZEN["detect_v2"].load(path, info=True)
    if int(info["sector"]) != int(rec["sector"]) or info["product"] != rec["author"]:
        raise PermissionError("scoped loader identity mismatch")
    with fits.open(path, memmap=True) as hdus:
        h = hdus[1].header
        tic = int(h.get("TICID", hdus[0].header.get("TICID")))
        sector = int(h.get("SECTOR", hdus[0].header.get("SECTOR")))
    if str(tic) != token or sector != int(rec["sector"]):
        raise PermissionError("FITS identity mismatch")
    t0 = np.asarray(t0, float)
    f0 = np.asarray(f0, float)
    t = t0.copy()
    if rec["timepixr"] is not None and rec["timepixr"] != .5:
        t += (.5 - rec["timepixr"]) * rec["exposure"]
    width = float(plan["width_h"]) / 48
    amp = float(planted["amplitude"])
    center = float(plan["center"])
    use = np.abs(t - center) <= width
    if not use.any():
        raise RuntimeError("planted window has no loaded cadences")

    base = f0.copy()
    variants = {}
    for name, direction in (("native_dip", -1), ("flipped_bump", 1)):
        f = f0.copy()
        f[use] += direction * amp
        prepared = S.normalized((t, f), scope["host"]["clock"], [scope["host"]["pb"]], rec["windows"])
        baseline = S.normalized((t, base), scope["host"]["clock"], [scope["host"]["pb"]], rec["windows"])
        if prepared is None or baseline is None:
            variants[name] = {"normalized": None, "measures": None, "anchors": None, "vets": None}
            continue
        pt, pf = prepared
        bt, bf = baseline
        pm, pn = median_at(pt, pf, center, width)
        bm, bn = median_at(bt, bf, center, width)
        measures = {}
        anchors = {}
        for sign in S.SIGNS:
            box = S.measures(pt, pf, sign)
            measures[sign] = S.fixed_measurement(box, center, float(plan["width_h"]))
            found = S.anchors(box, rec["sector"], weak=False)
            anchors[sign] = [{"z": a["z"], "center": a["center"], "dur_h": a["dur_h"]} for a in found
                             if abs(a["center"] - center) <= float(plan["width_h"]) / 24]
        variants[name] = {
            "raw_window": {"median": float(np.median(f[use])), "cadences": int(use.sum()), "amplitude": amp},
            "normalized_window": {"median": pm, "cadences": pn, "baseline_median": bm, "baseline_cadences": bn},
            "measures": measures,
            "anchors": anchors,
            "vets": {sign: {"score_ge_7_anchor_count": len(anchors[sign])} for sign in S.SIGNS},
        }

    output = {
        "source_hashes": {
            "adapter": sha(ENGINE / "scoped_stock_047.py"),
            "copied_detect": sha(ENGINE / "detect_v2.py"),
            "production_detect": sha(ROOT / "pipeline" / "detect_v2.py"),
            "copied_mask": sha(ENGINE / "petrova_mask.py"),
            "production_mask": sha(ROOT / "pipeline" / "petrova_mask.py"),
            "frozen_mask_manifest": read(ROOT / "research" / "stage3" / "SETTINGS_FROZEN_P100.json")["settings"]["code"]["petrova_mask.py"],
        },
        "load": {"cadences": len(t0), "product_matches_scope": True},
        "timepixr_shift": {"applied": rec["timepixr"] is not None and rec["timepixr"] != .5,
                            "cadences_in_window": int(use.sum())},
        "post_plant_variants": variants,
    }
    outdir = OUT / "diagnostic"
    outdir.mkdir(exist_ok=True)
    outpath = outdir / "056d-trace.json"
    outpath.write_text(json.dumps(output, indent=2, sort_keys=True, allow_nan=False), encoding="utf-8")
    print("trace_saved=1")
    print(f"loaded_cadences={len(t0)} window_cadences={int(use.sum())}")
    print(f"native_kept_window_cadences={variants['native_dip'].get('normalized_window', {}).get('cadences', 0)}")
    print(f"flipped_kept_window_cadences={variants['flipped_bump'].get('normalized_window', {}).get('cadences', 0)}")
    print("frozen_mask_hash_match=" + str(output["source_hashes"]["copied_mask"] == output["source_hashes"]["frozen_mask_manifest"]))
    print("copied_vs_production_mask_byte_match=" + str(output["source_hashes"]["copied_mask"] == output["source_hashes"]["production_mask"]))
    for name, row in variants.items():
        print(name + " native_score=" + str((row.get("measures") or {}).get("native", {}).get("z")))


if __name__ == "__main__":
    main()
